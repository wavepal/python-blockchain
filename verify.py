# Contains machine-generated lines (marked with # neural; see README.md).
from blocks import (
    DEFAULT_CHAIN_FILE,
    GENESIS_PREV_HASH,
    calculate_header_hash_suggested,
    get_merkle_root,
    load_chain_suggested,
)
from mining import DIFFICULTY_PREFIX


def check_block_order_and_link(blocks, index):
    block = blocks[index]
    header = block["header"]

    if header["number"] != index:
        return f"Block {index}: wrong block number"

    if index == 0:
        if header["previous_hash"] != GENESIS_PREV_HASH:
            return f"Block {index}: wrong genesis previous hash"
    else:
        prev_hash = blocks[index - 1]["hash"]
        if header["previous_hash"] != prev_hash:
            return f"Block {index}: wrong previous block hash"

    return None


def check_pow_prefix(block, index):
    if index == 0:
        return None
    if not block["hash"].startswith(DIFFICULTY_PREFIX):
        return f"Block {index}: hash does not start with {DIFFICULTY_PREFIX}"
    return None


def check_merkle_and_hash_neural(block, index):  # neural
    header = block["header"]  # neural
    recalculated_root = get_merkle_root(block["records"])  # neural
    if recalculated_root != header["merkle_root"]:  # neural
        return f"Block {index}: wrong Merkle root (neural)"  # neural
    recalculated_hash = calculate_header_hash_suggested(header)  # neural
    if recalculated_hash != block["hash"]:  # neural
        return f"Block {index}: wrong block hash (neural)"  # neural
    return None  # neural


def verify_chain(chain_data):
    blocks = chain_data.get("blocks", [])
    if not blocks:
        return False, "Block 0: blockchain has no blocks"

    for i, block in enumerate(blocks):
        err = check_block_order_and_link(blocks, i)
        if err:
            return False, err

        err = check_merkle_and_hash_neural(block, i)
        if err:
            return False, err

        err = check_pow_prefix(block, i)
        if err:
            return False, err

    return True, "Blockchain is valid"


def verify_blockchain_file(path=DEFAULT_CHAIN_FILE, print_result=True):
    chain_data = load_chain_suggested(path)
    valid, message = verify_chain(chain_data)
    if print_result:
        print(message)
    return valid, message
