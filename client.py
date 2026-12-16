# Contains machine-generated lines (marked with # auto; see README.md).
import sys

from blocks import (
    DEFAULT_CHAIN_FILE,
    add_waiting_record,
    get_merkle_proof,
    load_chain_suggested,
    save_chain_suggested,
    verify_merkle_proof,
)
from mining import mine_block
from verify import verify_blockchain_file

AUTHOR_NAME = "Wave"
DEFAULT_MINER = "Miner1"


def auto_print_menu(miner_name, chain_file, blocks_count):  # auto
    print("")  # auto
    print(f"=== My Blockchain ===   author: {AUTHOR_NAME}   interface: automatic")  # auto
    print(f"Miner: {miner_name:<16} file: {chain_file:<15} blocks: {blocks_count}")  # auto
    print("1. Add a record")  # auto
    print("2. Show waiting records")  # auto
    print("3. Mine")  # auto
    print("4. Verify")  # auto
    print("5. Show blocks and block details")  # auto
    print("6. Check a record with a Merkle proof")  # auto
    print("0. Exit")  # auto


def auto_show_waiting_records(chain_file):  # auto
    chain_data = load_chain_suggested(chain_file)  # auto
    waiting = chain_data["waiting_records"]  # auto
    if not waiting:  # auto
        print("No waiting records.")  # auto
        return  # auto
    print("Waiting records:")  # auto
    for idx, rec in enumerate(waiting):  # auto
        print(f"  [{idx}] {rec}")  # auto


def auto_show_blocks(chain_file):  # auto
    chain_data = load_chain_suggested(chain_file)  # auto
    blocks = chain_data["blocks"]  # auto
    for blk in blocks:  # auto
        hdr = blk["header"]  # auto
        print(f"Block #{hdr['number']} | miner={hdr['miner']} | records={len(blk['records'])} | hash={blk['hash'][:16]}...")  # auto
    raw = input("Enter block number for details (or Enter to skip): ").strip()  # auto
    if not raw:  # auto
        return  # auto
    if not raw.isdigit() or int(raw) >= len(blocks):  # auto
        print("Invalid block number.")  # auto
        return  # auto
    blk = blocks[int(raw)]  # auto
    hdr = blk["header"]  # auto
    print(f"\n--- Block #{hdr['number']} ---")  # auto
    print(f"Time:          {hdr['time']}")  # auto
    print(f"Previous hash: {hdr['previous_hash']}")  # auto
    print(f"Merkle root:   {hdr['merkle_root']}")  # auto
    print(f"Miner:         {hdr['miner']}")  # auto
    print(f"Nonce:         {hdr['nonce']}")  # auto
    print(f"Block hash:    {blk['hash']}")  # auto
    print("Records:")  # auto
    for idx, rec in enumerate(blk["records"]):  # auto
        print(f"  [{idx}] {rec}")  # auto


def auto_check_merkle_proof(chain_file):  # auto
    chain_data = load_chain_suggested(chain_file)  # auto
    blocks = chain_data["blocks"]  # auto
    raw_blk = input(f"Block number (0..{len(blocks) - 1}): ").strip()  # auto
    if not raw_blk.isdigit() or int(raw_blk) >= len(blocks):  # auto
        print("Invalid block number.")  # auto
        return  # auto
    blk = blocks[int(raw_blk)]  # auto
    records = blk["records"]  # auto
    for idx, rec in enumerate(records):  # auto
        print(f"  [{idx}] {rec}")  # auto
    raw_idx = input(f"Record index (0..{len(records) - 1}): ").strip()  # auto
    if not raw_idx.isdigit() or int(raw_idx) >= len(records):  # auto
        print("Invalid record index.")  # auto
        return  # auto
    rec_idx = int(raw_idx)  # auto
    text = input("Record text to verify (Enter for stored record): ").strip() or records[rec_idx]  # auto
    proof = get_merkle_proof(records, rec_idx)  # auto
    valid = verify_merkle_proof(text, proof, blk["header"]["merkle_root"])  # auto
    print(f"Proof steps: {proof}")  # auto
    print(f"Merkle proof valid: {valid}")  # auto


def handle_add_record(chain_file):
    record = input("Enter record (e.g. Alice -> Bob: 30): ").strip()
    if not record:
        print("Empty record ignored.")
        return
    chain_data = load_chain_suggested(chain_file)
    add_waiting_record(chain_data, record)
    save_chain_suggested(chain_data, chain_file)
    print("Record added to waiting list.")


def handle_mine(miner_name, chain_file):
    mine_block(miner_name, chain_file, print_report=True)


def handle_verify(chain_file):
    verify_blockchain_file(chain_file, print_result=True)


def run_client(miner_name=DEFAULT_MINER, chain_file=DEFAULT_CHAIN_FILE):
    while True:
        chain_data = load_chain_suggested(chain_file)
        blocks_count = len(chain_data["blocks"])
        auto_print_menu(miner_name, chain_file, blocks_count)
        choice = input("Choose option: ").strip()

        if choice == "1":
            handle_add_record(chain_file)
        elif choice == "2":
            auto_show_waiting_records(chain_file)
        elif choice == "3":
            handle_mine(miner_name, chain_file)
        elif choice == "4":
            handle_verify(chain_file)
        elif choice == "5":
            auto_show_blocks(chain_file)
        elif choice == "6":
            auto_check_merkle_proof(chain_file)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Unknown option.")


if __name__ == "__main__":
    miner_arg = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MINER
    file_arg = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_CHAIN_FILE
    run_client(miner_arg, file_arg)
