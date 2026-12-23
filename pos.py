import json
import os

from blocks import GENESIS_PREV_HASH, get_merkle_proof, get_merkle_root, verify_merkle_proof
from sha256 import sha256
from signature import sign
from transactions import (
    BLOCK_REWARD_AMOUNT,
    GENESIS_STAKE_AMOUNT,
    apply_tx_to_utxo,
    build_utxo_set,
    create_genesis_tx,
    create_reward_tx,
    current_timestamp,
    validate_transaction,
)
from wallet import (
    create_account,
    format_short_address_artificial,
    get_account_by_address,
    get_account_by_name,
    get_private_key,
)

DEFAULT_POS_CHAIN_FILE = "chain_pos.json"
DEFAULT_VALIDATOR_NAME = "Victor_bot"


def calculate_pos_header_hash(header):
    unsigned_header = {
        "number": header["number"],
        "time": header["time"],
        "previous_hash": header["previous_hash"],
        "merkle_root": header["merkle_root"],
        "validator": header["validator"],
    }
    serialized = json.dumps(unsigned_header, sort_keys=True, separators=(",", ":"))
    return sha256(serialized)


def get_validator_stakes(utxo_set):
    stakes = {}
    for out in utxo_set.values():
        if out.get("locked", False) and out["amount"] > 0:
            addr = out["address"]
            stakes[addr] = stakes.get(addr, 0) + out["amount"]
    return stakes


def choose_validator(previous_hash, block_number, utxo_set):
    stakes = get_validator_stakes(utxo_set)
    total_stake = sum(stakes.values())
    if total_stake <= 0:
        raise ValueError("No locked stake available to select a validator")

    seed = int(sha256(previous_hash + str(block_number)), 16)
    ticket = seed % total_stake

    running_total = 0
    for address in sorted(stakes.keys()):
        running_total += stakes[address]
        if running_total > ticket:
            return address

    return sorted(stakes.keys())[-1]


def create_pos_genesis_block(validator_address):
    genesis_tx = create_genesis_tx(validator_address, amount=GENESIS_STAKE_AMOUNT)
    transactions = [genesis_tx]
    merkle_root = get_merkle_root([tx["id"] for tx in transactions])
    header = {
        "number": 0,
        "time": current_timestamp(),
        "previous_hash": GENESIS_PREV_HASH,
        "merkle_root": merkle_root,
        "validator": validator_address,
        "signature": "",
    }
    block_hash = calculate_pos_header_hash(header)
    return {
        "header": header,
        "hash": block_hash,
        "transactions": transactions,
    }


def create_initial_pos_chain(wallet_data, starting_validator_name=DEFAULT_VALIDATOR_NAME, key_bits=512):
    validator_acc = get_account_by_name(wallet_data, starting_validator_name)
    if validator_acc is None:
        validator_acc = create_account(wallet_data, starting_validator_name, bits=key_bits)

    genesis = create_pos_genesis_block(validator_acc["address"])
    return {
        "blocks": [genesis],
        "waiting_transactions": [],
        "known_accounts": {validator_acc["address"]: validator_acc["name"]},
        "starting_validator": validator_acc["address"],
    }


def create_pos_block(chain_data, wallet_data):
    blocks = chain_data["blocks"]
    last_block = blocks[-1]
    next_number = last_block["header"]["number"] + 1
    utxo_before = build_utxo_set(blocks)

    chosen_address = choose_validator(last_block["hash"], next_number, utxo_before)
    known = chain_data.get("known_accounts", {})
    chosen_name = known.get(chosen_address, format_short_address_artificial(chosen_address))

    validator_acc = get_account_by_address(wallet_data, chosen_address)
    if validator_acc is None:
        return None, (
            f"Cannot create block #{next_number}: it is {chosen_name}'s turn "
            f"({format_short_address_artificial(chosen_address)}), private key not in this wallet."
        )

    # Re-validate waiting transactions sequentially against current UTXO state
    working_utxo = dict(utxo_before)
    reward_tx = create_reward_tx(chosen_address, amount=BLOCK_REWARD_AMOUNT)
    apply_tx_to_utxo(working_utxo, reward_tx)
    included_txs = [reward_tx]

    for tx in chain_data.get("waiting_transactions", []):
        allow_sys = tx.get("type") == "faucet"
        ok, _ = validate_transaction(tx, working_utxo, allow_system=allow_sys)
        if ok:
            apply_tx_to_utxo(working_utxo, tx)
            included_txs.append(tx)

    merkle_root = get_merkle_root([tx["id"] for tx in included_txs])
    header = {
        "number": next_number,
        "time": current_timestamp(),
        "previous_hash": last_block["hash"],
        "merkle_root": merkle_root,
        "validator": chosen_address,
    }
    block_hash = calculate_pos_header_hash(header)
    header["signature"] = sign(block_hash, get_private_key(validator_acc))

    new_block = {
        "header": header,
        "hash": block_hash,
        "transactions": included_txs,
    }
    chain_data["blocks"].append(new_block)
    chain_data["waiting_transactions"] = []
    return new_block, f"Block #{next_number} created by {chosen_name} (reward +{BLOCK_REWARD_AMOUNT} coins)."
