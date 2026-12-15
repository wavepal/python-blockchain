import importlib.util
import json
import os
from datetime import datetime, timezone

from sha256 import sha256

DEFAULT_CHAIN_FILE = "chain.json"
GENESIS_MESSAGE = "Blockchain Genesis Block"
GENESIS_PREV_HASH = "0" * 64


def load_merkle_module():
    module_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "merkle-tree.py")
    spec = importlib.util.spec_from_file_location("merkle_tree", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_merkle = load_merkle_module()
get_merkle_root = _merkle.get_merkle_root
get_merkle_proof = _merkle.get_merkle_proof
verify_merkle_proof = _merkle.verify_merkle_proof


def current_timestamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def make_header(number, timestamp, previous_hash, merkle_root, miner, nonce):
    return {
        "number": number,
        "time": timestamp,
        "previous_hash": previous_hash,
        "merkle_root": merkle_root,
        "miner": miner,
        "nonce": nonce,
    }


def make_block(header, records, block_hash):
    return {
        "header": header,
        "hash": block_hash,
        "records": list(records),
    }


def create_genesis_block(miner="Genesis"):
    records = [GENESIS_MESSAGE]
    merkle_root = get_merkle_root(records)
    header = make_header(
        number=0,
        timestamp=current_timestamp(),
        previous_hash=GENESIS_PREV_HASH,
        merkle_root=merkle_root,
        miner=miner,
        nonce=0,
    )
    raw = f"{header['number']}|{header['time']}|{header['previous_hash']}|{header['merkle_root']}|{header['miner']}|{header['nonce']}"
    block_hash = sha256(raw)
    return make_block(header, records, block_hash)


def create_initial_chain(miner="Genesis"):
    genesis = create_genesis_block(miner)
    return {
        "blocks": [genesis],
        "waiting_records": [],
    }


def add_waiting_record(chain_data, record):
    cleaned = record.strip()
    if not cleaned:
        raise ValueError("Record cannot be empty")
    chain_data["waiting_records"].append(cleaned)
    return cleaned


def get_last_block(chain_data):
    return chain_data["blocks"][-1]
