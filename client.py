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
        print(f"\n=== My Blockchain ===   author: {AUTHOR_NAME}   blocks: {blocks_count}")
        choice = input("Choose option (1=Add, 3=Mine, 4=Verify, 0=Exit): ").strip()

        if choice == "1":
            handle_add_record(chain_file)
        elif choice == "3":
            handle_mine(miner_name, chain_file)
        elif choice == "4":
            handle_verify(chain_file)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Unknown option.")


if __name__ == "__main__":
    miner_arg = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MINER
    file_arg = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_CHAIN_FILE
    run_client(miner_arg, file_arg)
