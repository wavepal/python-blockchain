from blocks import GENESIS_PREV_HASH, get_merkle_root
from pos import calculate_pos_header_hash, choose_validator
from signature import verify
from transactions import (
    BLOCK_REWARD_AMOUNT,
    GENESIS_STAKE_AMOUNT,
    apply_tx_to_utxo,
    validate_transaction,
)
from wallet import FAUCET_AMOUNT, address_to_public_key


def check_block_order_and_prev_hash(blocks, index):
    block = blocks[index]
    header = block["header"]
    if header.get("number") != index:
        return f"Block {index}: wrong block number"
    if index == 0:
        if header.get("previous_hash") != GENESIS_PREV_HASH:
            return f"Block 0: wrong genesis previous hash"
    else:
        if header.get("previous_hash") != blocks[index - 1]["hash"]:
            return f"Block {index}: wrong previous block hash"
    return None


def check_genesis_transactions(block, utxo_set):
    txs = block.get("transactions", [])
    if len(txs) != 1:
        return "Block 0: genesis block must contain exactly one genesis transaction"
    gtx = txs[0]
    if gtx.get("type") != "genesis":
        return "Block 0: first transaction must be of type genesis"
    ok, reason = validate_transaction(gtx, utxo_set, allow_system=True)
    if not ok:
        return f"Block 0: invalid genesis transaction ({reason})"
    outs = gtx.get("outputs", [])
    if len(outs) != 1 or outs[0]["amount"] != GENESIS_STAKE_AMOUNT or not outs[0].get("locked", False):
        return f"Block 0: genesis transaction must lock exactly {GENESIS_STAKE_AMOUNT} coins"
    if outs[0]["address"] != block["header"]["validator"]:
        return "Block 0: genesis stake must belong to starting validator"
    apply_tx_to_utxo(utxo_set, gtx)
    return None


def check_pos_validator_turn(block, index, prev_hash, utxo_before):
    try:
        expected_validator = choose_validator(prev_hash, index, utxo_before)
    except ValueError as exc:
        return f"Block {index}: cannot select validator ({exc})"
    if block["header"].get("validator") != expected_validator:
        return f"Block {index}: wrong validator selected for this block"
    return None


def replay_block_transactions(block, index, utxo_set, faucet_accounts, starting_validator):
    txs = block.get("transactions", [])
    validator_addr = block["header"]["validator"]
    reward_count = 0

    for tx in txs:
        tx_type = tx.get("type")
        if tx_type == "genesis":
            return f"Block {index}: genesis transaction is only allowed in block 0"

        if tx_type == "reward":
            ok, reason = validate_transaction(tx, utxo_set, allow_system=True)
            if not ok:
                return f"Block {index}: invalid reward transaction ({reason})"
            outs = tx.get("outputs", [])
            if len(outs) != 1 or outs[0]["amount"] != BLOCK_REWARD_AMOUNT or outs[0].get("locked", False):
                return f"Block {index}: reward must be exactly {BLOCK_REWARD_AMOUNT} unlocked coins"
            if outs[0]["address"] != validator_addr:
                return f"Block {index}: reward must go to the block validator"
            reward_count += 1
            apply_tx_to_utxo(utxo_set, tx)
            continue

        if tx_type == "faucet":
            ok, reason = validate_transaction(tx, utxo_set, allow_system=True)
            if not ok:
                return f"Block {index}: invalid faucet transaction ({reason})"
            outs = tx.get("outputs", [])
            if len(outs) != 1 or outs[0]["amount"] != FAUCET_AMOUNT or outs[0].get("locked", False):
                return f"Block {index}: faucet must be exactly {FAUCET_AMOUNT} unlocked coins"
            receiver = outs[0]["address"]
            if receiver == starting_validator:
                return f"Block {index}: starting validator cannot receive faucet coins"
            if receiver in faucet_accounts:
                return f"Block {index}: duplicate faucet transaction for account"
            faucet_accounts.add(receiver)
            apply_tx_to_utxo(utxo_set, tx)
            continue

        ok, reason = validate_transaction(tx, utxo_set, allow_system=False)
        if not ok:
            return f"Block {index}: {reason}"
        apply_tx_to_utxo(utxo_set, tx)

    if reward_count != 1:
        return f"Block {index}: expected exactly 1 reward transaction, found {reward_count}"
    return None


def check_total_supply(utxo_set, created_accounts_count, blocks_after_genesis):
    actual_total = sum(out["amount"] for out in utxo_set.values())
    expected_total = (
        GENESIS_STAKE_AMOUNT
        + FAUCET_AMOUNT * created_accounts_count
        + BLOCK_REWARD_AMOUNT * blocks_after_genesis
    )
    if actual_total != expected_total:
        return (
            f"Block {blocks_after_genesis}: total coins mismatch "
            f"(actual={actual_total}, expected={expected_total})"
        )
    return None


def verify_pos_chain(chain_data):
    blocks = chain_data.get("blocks", [])
    if not blocks:
        return False, "Block 0: blockchain has no blocks"

    utxo_set = {}
    faucet_accounts = set()
    starting_validator = blocks[0]["header"].get("validator")

    for i, block in enumerate(blocks):
        err = check_block_order_and_prev_hash(blocks, i)
        if err:
            return False, err

        if i == 0:
            err = check_genesis_transactions(block, utxo_set)
            if err:
                return False, err
            continue

        err = check_pos_validator_turn(block, i, blocks[i - 1]["hash"], utxo_set)
        if err:
            return False, err

        err = replay_block_transactions(block, i, utxo_set, faucet_accounts, starting_validator)
        if err:
            return False, err

    err = check_total_supply(utxo_set, len(faucet_accounts), len(blocks) - 1)
    if err:
        return False, err

    return True, "Blockchain is valid"
