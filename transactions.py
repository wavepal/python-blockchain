# Contains machine-generated lines (marked with # generated; written by Gemini; see README.md).
from datetime import datetime, timezone
import json

from sha256 import sha256
from signature import sign, verify
from wallet import FAUCET_AMOUNT, address_to_public_key, get_private_key

GENESIS_STAKE_AMOUNT = 50
BLOCK_REWARD_AMOUNT = 10
SYSTEM_TX_TYPES = ("genesis", "faucet", "reward")
USER_TX_TYPES = ("transfer", "stake", "unstake")
VALID_TX_TYPES = SYSTEM_TX_TYPES + USER_TX_TYPES


def gen_serialize_tx_payload(gen_tx):  # generated
    gen_input_refs = [  # generated
        {"tx_id": gen_inp["tx_id"], "output_index": gen_inp["output_index"]}  # generated
        for gen_inp in gen_tx.get("inputs", [])  # generated
    ]  # generated
    gen_payload = {  # generated
        "type": gen_tx["type"],  # generated
        "inputs": gen_input_refs,  # generated
        "outputs": gen_tx.get("outputs", []),  # generated
        "note": gen_tx.get("note", ""),  # generated
        "timestamp": gen_tx.get("timestamp", ""),  # generated
    }  # generated
    return json.dumps(gen_payload, sort_keys=True, separators=(",", ":"))  # generated


def gen_compute_tx_id(gen_tx):  # generated
    return sha256(gen_serialize_tx_payload(gen_tx))  # generated


def gen_select_utxos(gen_utxo_set, gen_address, gen_amount, gen_locked=False):  # generated
    gen_selected = []  # generated
    gen_total = 0  # generated
    for gen_key in sorted(gen_utxo_set.keys()):  # generated
        gen_out = gen_utxo_set[gen_key]  # generated
        if gen_out["address"] == gen_address and bool(gen_out.get("locked", False)) == gen_locked:  # generated
            gen_selected.append((gen_key[0], gen_key[1], gen_out["amount"]))  # generated
            gen_total += gen_out["amount"]  # generated
            if gen_total >= gen_amount:  # generated
                return gen_selected, gen_total  # generated
    return gen_selected, gen_total  # generated


def current_timestamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def apply_tx_to_utxo(utxo_set, tx):
    for inp in tx.get("inputs", []):
        key = (inp["tx_id"], inp["output_index"])
        utxo_set.pop(key, None)
    for out_idx, out in enumerate(tx.get("outputs", [])):
        utxo_set[(tx["id"], out_idx)] = {
            "address": out["address"],
            "amount": out["amount"],
            "locked": bool(out.get("locked", False)),
        }


def build_utxo_set(blocks):
    utxo_set = {}
    for blk in blocks:
        for tx in blk.get("transactions", []):
            apply_tx_to_utxo(utxo_set, tx)
    return utxo_set


def get_available_utxo_set(utxo_set, waiting_txs=None):
    if not waiting_txs:
        return dict(utxo_set)
    spent_in_pool = set()
    for tx in waiting_txs:
        for inp in tx.get("inputs", []):
            spent_in_pool.add((inp["tx_id"], inp["output_index"]))
    return {k: v for k, v in utxo_set.items() if k not in spent_in_pool}


def get_total_locked_coins(utxo_set):
    return sum(out["amount"] for out in utxo_set.values() if out.get("locked", False))


def _finalize_system_tx(tx_type, outputs, note):
    tx = {
        "type": tx_type,
        "inputs": [],
        "outputs": outputs,
        "note": note,
        "timestamp": current_timestamp(),
    }
    tx["id"] = gen_compute_tx_id(tx)
    return tx


def create_genesis_tx(validator_address, amount=GENESIS_STAKE_AMOUNT):
    outputs = [{"address": validator_address, "amount": amount, "locked": True}]
    return _finalize_system_tx("genesis", outputs, "genesis validator stake")


def create_faucet_tx(address, amount=FAUCET_AMOUNT):
    outputs = [{"address": address, "amount": amount, "locked": False}]
    return _finalize_system_tx("faucet", outputs, "initial faucet")


def create_reward_tx(validator_address, amount=BLOCK_REWARD_AMOUNT):
    outputs = [{"address": validator_address, "amount": amount, "locked": False}]
    return _finalize_system_tx("reward", outputs, "block validator reward")


def _sign_user_tx(tx_type, selected_inputs, outputs, note, sender_account):
    raw_inputs = [
        {"tx_id": tx_id, "output_index": out_idx}
        for tx_id, out_idx, _ in selected_inputs
    ]
    tx = {
        "type": tx_type,
        "inputs": raw_inputs,
        "outputs": outputs,
        "note": note,
        "timestamp": current_timestamp(),
    }
    payload = gen_serialize_tx_payload(tx)
    priv_key = get_private_key(sender_account)
    sig_hex = sign(payload, priv_key)
    for inp in tx["inputs"]:
        inp["signature"] = sig_hex
    tx["id"] = gen_compute_tx_id(tx)
    return tx


def create_transfer_tx(sender_account, receiver_address, amount, utxo_set, note="machine-made", waiting_txs=None):
    if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
        raise ValueError("Amount must be a positive whole number")
    usable = get_available_utxo_set(utxo_set, waiting_txs)
    selected, total = gen_select_utxos(usable, sender_account["address"], amount, gen_locked=False)
    if total < amount:
        raise ValueError(f"Insufficient available balance: have {total}, need {amount}")

    outputs = [{"address": receiver_address, "amount": amount, "locked": False}]
    change = total - amount
    if change > 0:
        outputs.append({"address": sender_account["address"], "amount": change, "locked": False})
    return _sign_user_tx("transfer", selected, outputs, note, sender_account)


def create_stake_tx(sender_account, amount, utxo_set, note="stake", waiting_txs=None):
    if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
        raise ValueError("Stake amount must be a positive whole number")
    usable = get_available_utxo_set(utxo_set, waiting_txs)
    selected, total = gen_select_utxos(usable, sender_account["address"], amount, gen_locked=False)
    if total < amount:
        raise ValueError(f"Insufficient available balance to stake: have {total}, need {amount}")

    outputs = [{"address": sender_account["address"], "amount": amount, "locked": True}]
    change = total - amount
    if change > 0:
        outputs.append({"address": sender_account["address"], "amount": change, "locked": False})
    return _sign_user_tx("stake", selected, outputs, note, sender_account)


def create_unstake_tx(sender_account, amount, utxo_set, note="unstake", waiting_txs=None):
    if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
        raise ValueError("Unstake amount must be a positive whole number")
    usable = get_available_utxo_set(utxo_set, waiting_txs)
    selected, total = gen_select_utxos(usable, sender_account["address"], amount, gen_locked=True)
    if total < amount:
        raise ValueError(f"Insufficient locked balance to unstake: have {total}, need {amount}")

    outputs = [{"address": sender_account["address"], "amount": amount, "locked": False}]
    remaining_locked = total - amount
    if remaining_locked > 0:
        outputs.append({"address": sender_account["address"], "amount": remaining_locked, "locked": True})
    return _sign_user_tx("unstake", selected, outputs, note, sender_account)
