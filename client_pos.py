import sys

from blocks import get_merkle_proof, verify_merkle_proof
from pos import (
    DEFAULT_POS_CHAIN_FILE,
    DEFAULT_VALIDATOR_NAME,
    create_pos_block,
    load_pos_chain_bot,
    run_stake_experiment_bot,
    save_pos_chain_bot,
)
from transactions import (
    build_utxo_set,
    create_faucet_tx,
    create_stake_tx,
    create_transfer_tx,
    create_unstake_tx,
    validate_transaction,
)
from verify_pos import run_four_attacks_demo_llm, verify_pos_chain
from wallet import (
    DEFAULT_WALLET_FILE,
    calculate_balance,
    create_account,
    format_short_address_artificial,
    get_account_by_name,
    load_wallet_artificial,
    save_wallet_artificial,
)

AUTHOR_NAME = "Wave"


def resolve_address(chain_data, wallet_data, name_or_addr):
    query = name_or_addr.strip()
    acc = get_account_by_name(wallet_data, query)
    if acc is not None:
        return acc["address"]
    for addr, label in chain_data.get("known_accounts", {}).items():
        if label == query or addr == query:
            return addr
    return query


def parse_int_amount(prompt):
    raw = input(prompt).strip()
    try:
        return int(raw)
    except ValueError:
        return None


def handle_create_account(wallet_file, chain_file):
    name = input("New account name: ").strip()
    if not name:
        print("Account name cannot be empty.")
        return
    wallet_data = load_wallet_artificial(wallet_file)
    chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)
    try:
        acc = create_account(wallet_data, name)
    except ValueError as exc:
        print(f"Rejected: {exc}")
        return
    save_wallet_artificial(wallet_data, wallet_file)
    chain_data.setdefault("known_accounts", {})[acc["address"]] = acc["name"]
    faucet_tx = create_faucet_tx(acc["address"])
    chain_data["waiting_transactions"].append(faucet_tx)
    save_pos_chain_bot(chain_data, chain_file)
    short_addr = format_short_address_artificial(acc["address"])
    print(f"Created account {acc['name']} ({short_addr}). Faucet tx (+100 coins) added to waiting list.")


def handle_send_coins(wallet_file, chain_file):
    wallet_data = load_wallet_artificial(wallet_file)
    chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)
    sender_name = input("Sender account name: ").strip()
    sender_acc = get_account_by_name(wallet_data, sender_name)
    if sender_acc is None:
        print(f"Rejected: account '{sender_name}' not found in this wallet.")
        return
    receiver_input = input("Receiver name or address: ").strip()
    receiver_addr = resolve_address(chain_data, wallet_data, receiver_input)
    amount = parse_int_amount("Amount (whole number): ")
    if amount is None:
        print("Rejected: amount must be a positive whole number.")
        return
    note = input("Note (Enter for 'machine-made'): ").strip() or "machine-made"
    utxo_set = build_utxo_set(chain_data["blocks"])
    try:
        tx = create_transfer_tx(
            sender_acc,
            receiver_addr,
            amount,
            utxo_set,
            note=note,
            waiting_txs=chain_data["waiting_transactions"],
        )
    except ValueError as exc:
        print(f"Rejected: {exc}")
        return
    ok, reason = validate_transaction(
        tx,
        utxo_set,
        waiting_txs=chain_data["waiting_transactions"],
        sender_address=sender_acc["address"],
    )
    if not ok:
        print(f"Rejected: {reason}")
        return
    chain_data["waiting_transactions"].append(tx)
    save_pos_chain_bot(chain_data, chain_file)
    print(f"Transfer accepted and queued (tx_id: {tx['id'][:16]}...).")


def handle_stake(wallet_file, chain_file):
    wallet_data = load_wallet_artificial(wallet_file)
    chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)
    name = input("Account name to stake from: ").strip()
    acc = get_account_by_name(wallet_data, name)
    if acc is None:
        print(f"Rejected: account '{name}' not found in this wallet.")
        return
    amount = parse_int_amount("Stake amount: ")
    if amount is None:
        print("Rejected: amount must be a positive whole number.")
        return
    utxo_set = build_utxo_set(chain_data["blocks"])
    try:
        tx = create_stake_tx(acc, amount, utxo_set, waiting_txs=chain_data["waiting_transactions"])
    except ValueError as exc:
        print(f"Rejected: {exc}")
        return
    ok, reason = validate_transaction(tx, utxo_set, waiting_txs=chain_data["waiting_transactions"], sender_address=acc["address"])
    if not ok:
        print(f"Rejected: {reason}")
        return
    chain_data["waiting_transactions"].append(tx)
    save_pos_chain_bot(chain_data, chain_file)
    print(f"Stake of {amount} coins queued (tx_id: {tx['id'][:16]}...).")


def handle_unstake(wallet_file, chain_file):
    wallet_data = load_wallet_artificial(wallet_file)
    chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)
    name = input("Account name to unstake from: ").strip()
    acc = get_account_by_name(wallet_data, name)
    if acc is None:
        print(f"Rejected: account '{name}' not found in this wallet.")
        return
    amount = parse_int_amount("Unstake amount: ")
    if amount is None:
        print("Rejected: amount must be a positive whole number.")
        return
    utxo_set = build_utxo_set(chain_data["blocks"])
    try:
        tx = create_unstake_tx(acc, amount, utxo_set, waiting_txs=chain_data["waiting_transactions"])
    except ValueError as exc:
        print(f"Rejected: {exc}")
        return
    ok, reason = validate_transaction(tx, utxo_set, waiting_txs=chain_data["waiting_transactions"], sender_address=acc["address"])
    if not ok:
        print(f"Rejected: {reason}")
        return
    chain_data["waiting_transactions"].append(tx)
    save_pos_chain_bot(chain_data, chain_file)
    print(f"Unstake of {amount} coins queued (tx_id: {tx['id'][:16]}...).")


def handle_create_block(wallet_file, chain_file):
    wallet_data = load_wallet_artificial(wallet_file)
    chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)
    blk, msg = create_pos_block(chain_data, wallet_data)
    if blk is not None:
        save_pos_chain_bot(chain_data, chain_file)
    print(msg)


def handle_verify(wallet_file, chain_file):
    wallet_data = load_wallet_artificial(wallet_file)
    chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)
    _, msg = verify_pos_chain(chain_data)
    print(msg)


def handle_run_attacks(wallet_file, chain_file):
    wallet_data = load_wallet_artificial(wallet_file)
    chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)
    print("Running 4 attacks on copies of the blockchain:")
    res = run_four_attacks_demo_llm(chain_data, print_output=True)
    if not res:
        print("Create at least 1 block after genesis before running attacks.")


def handle_run_experiment():
    run_stake_experiment_bot(num_blocks_bot=120, key_bits_bot=512, print_output_bot=True)


def run_pos_client(wallet_file=DEFAULT_WALLET_FILE, chain_file=DEFAULT_POS_CHAIN_FILE):
    while True:
        wallet_data = load_wallet_artificial(wallet_file)
        chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)
        print(f"\n=== My PoS Blockchain ===   blocks: {len(chain_data['blocks'])}   waiting: {len(chain_data['waiting_transactions'])}")
        choice = input("Choose option (1=CreateAcc, 3=Send, 4=Stake, 5=Unstake, 6=CreateBlock, 7=Verify, 0=Exit): ").strip()
        if choice == "1":
            handle_create_account(wallet_file, chain_file)
        elif choice == "3":
            handle_send_coins(wallet_file, chain_file)
        elif choice == "4":
            handle_stake(wallet_file, chain_file)
        elif choice == "5":
            handle_unstake(wallet_file, chain_file)
        elif choice == "6":
            handle_create_block(wallet_file, chain_file)
        elif choice == "7":
            handle_verify(wallet_file, chain_file)
        elif choice == "11":
            handle_run_attacks(wallet_file, chain_file)
        elif choice == "12":
            handle_run_experiment()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Unknown option.")


if __name__ == "__main__":
    w_arg = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_WALLET_FILE
    c_arg = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_POS_CHAIN_FILE
    run_pos_client(w_arg, c_arg)
