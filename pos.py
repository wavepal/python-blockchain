# Contains machine-generated lines (marked with # bot; written by Gemini; see README.md).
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
    create_faucet_tx,
    create_genesis_tx,
    create_reward_tx,
    create_stake_tx,
    current_timestamp,
    validate_transaction,
)
from wallet import (
    create_account,
    create_empty_wallet,
    format_short_address_artificial,
    get_account_by_address,
    get_account_by_name,
    get_private_key,
    save_wallet_artificial,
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
    reward_tx = create_reward_tx(chosen_address, amount=BLOCK_REWARD_AMOUNT, block_number=next_number)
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


def save_pos_chain_bot(chain_data_bot, path_bot=DEFAULT_POS_CHAIN_FILE):  # bot
    temp_path_bot = path_bot + ".tmp"  # bot
    with open(temp_path_bot, "w", encoding="utf-8") as file_bot:  # bot
        json.dump(chain_data_bot, file_bot, indent=2)  # bot
    os.replace(temp_path_bot, path_bot)  # bot


def load_pos_chain_bot(wallet_data_bot, wallet_path_bot, path_bot=DEFAULT_POS_CHAIN_FILE, validator_name_bot=DEFAULT_VALIDATOR_NAME):  # bot
    if not os.path.exists(path_bot):  # bot
        fresh_bot = create_initial_pos_chain(wallet_data_bot, starting_validator_name=validator_name_bot)  # bot
        save_wallet_artificial(wallet_data_bot, wallet_path_bot)  # bot
        save_pos_chain_bot(fresh_bot, path_bot)  # bot
        return fresh_bot  # bot
    with open(path_bot, "r", encoding="utf-8") as file_bot:  # bot
        return json.load(file_bot)  # bot


def run_stake_experiment_bot(num_blocks_bot=120, key_bits_bot=512, print_output_bot=True):  # bot
    wallet_bot = create_empty_wallet()  # bot
    chain_bot = create_initial_pos_chain(wallet_bot, starting_validator_name=DEFAULT_VALIDATOR_NAME, key_bits=key_bits_bot)  # bot
    alice_bot = create_account(wallet_bot, "Alice_bot", bits=key_bits_bot)  # bot
    bob_bot = create_account(wallet_bot, "Bob_bot", bits=key_bits_bot)  # bot
    chain_bot["known_accounts"][alice_bot["address"]] = alice_bot["name"]  # bot
    chain_bot["known_accounts"][bob_bot["address"]] = bob_bot["name"]  # bot
    chain_bot["waiting_transactions"].append(create_faucet_tx(alice_bot["address"]))  # bot
    chain_bot["waiting_transactions"].append(create_faucet_tx(bob_bot["address"]))  # bot
    create_pos_block(chain_bot, wallet_bot)  # bot
    utxo_bot = build_utxo_set(chain_bot["blocks"])  # bot
    chain_bot["waiting_transactions"].append(create_stake_tx(alice_bot, 30, utxo_bot))  # bot
    chain_bot["waiting_transactions"].append(create_stake_tx(bob_bot, 20, utxo_bot))  # bot
    create_pos_block(chain_bot, wallet_bot)  # bot
    counts_bot = {DEFAULT_VALIDATOR_NAME: 0, "Alice_bot": 0, "Bob_bot": 0}  # bot
    for _ in range(num_blocks_bot):  # bot
        blk_bot, _ = create_pos_block(chain_bot, wallet_bot)  # bot
        name_bot = chain_bot["known_accounts"][blk_bot["header"]["validator"]]  # bot
        counts_bot[name_bot] = counts_bot.get(name_bot, 0) + 1  # bot
    expected_bot = {DEFAULT_VALIDATOR_NAME: 50.0, "Alice_bot": 30.0, "Bob_bot": 20.0}  # bot
    if print_output_bot:  # bot
        print(f"PoS Experiment ({num_blocks_bot} blocks, stakes 50 / 30 / 20):")  # bot
        for vname_bot, stake_pct_bot in expected_bot.items():  # bot
            actual_pct_bot = counts_bot[vname_bot] * 100.0 / num_blocks_bot  # bot
            print(f"  {vname_bot:<12} stake={stake_pct_bot:4.1f}% | blocks={counts_bot[vname_bot]:3d}/{num_blocks_bot} ({actual_pct_bot:5.1f}%)")  # bot
    return counts_bot  # bot
