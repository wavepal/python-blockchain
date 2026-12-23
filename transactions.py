# Contains machine-generated lines (marked with # generated; written by Gemini; see README.md).
import json

from sha256 import sha256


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
