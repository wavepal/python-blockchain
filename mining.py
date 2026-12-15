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
