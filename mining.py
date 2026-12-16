# Contains machine-generated lines (marked with # generated; see README.md).
from blocks import (
    DEFAULT_CHAIN_FILE,
    calculate_header_hash_suggested,
    current_timestamp,
    get_last_block,
    get_merkle_root,
    load_chain_suggested,
    make_block,
    make_header,
    save_chain_suggested,
)

DIFFICULTY_PREFIX = "00"


def gen_prepare_records(gen_waiting_records, gen_miner_name):  # generated
    gen_reward_record = f"reward (generated) -> {gen_miner_name}: 50"  # generated
    gen_all_records = [gen_reward_record] + list(gen_waiting_records)  # generated
    return gen_all_records  # generated


def gen_format_mining_report(gen_block):  # generated
    gen_header = gen_block["header"]  # generated
    gen_lines = [  # generated
        f"Block number: {gen_header['number']}",  # generated
        f"Records count: {len(gen_block['records'])}",  # generated
        f"Merkle root: {gen_header['merkle_root']}",  # generated
        f"Nonce found: {gen_header['nonce']}",  # generated
        f"Block hash: {gen_block['hash']}",  # generated
    ]  # generated
    return "\n".join(gen_lines)  # generated


def find_valid_nonce(number, timestamp, previous_hash, merkle_root, miner_name):
    nonce = 0
    while True:
        header = make_header(
            number=number,
            timestamp=timestamp,
            previous_hash=previous_hash,
            merkle_root=merkle_root,
            miner=miner_name,
            nonce=nonce,
        )
        block_hash = calculate_header_hash_suggested(header)
        if block_hash.startswith(DIFFICULTY_PREFIX):
            return header, block_hash
        nonce += 1


def mine_block(miner_name, path=DEFAULT_CHAIN_FILE, print_report=True):
    chain_data = load_chain_suggested(path)
    last_block = get_last_block(chain_data)

    records = gen_prepare_records(chain_data["waiting_records"], miner_name)
    merkle_root = get_merkle_root(records)
    next_number = last_block["header"]["number"] + 1
    timestamp = current_timestamp()

    header, block_hash = find_valid_nonce(
        number=next_number,
        timestamp=timestamp,
        previous_hash=last_block["hash"],
        merkle_root=merkle_root,
        miner_name=miner_name,
    )

    new_block = make_block(header, records, block_hash)
    chain_data["blocks"].append(new_block)
    chain_data["waiting_records"] = []
    save_chain_suggested(chain_data, path)

    if print_report:
        print(gen_format_mining_report(new_block))

    return new_block
