# Contains machine-generated lines (marked with # assistant; written by Gemini; see README.md).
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


def va_label_address(chain_data, addr):  # assistant
    name = chain_data.get("known_accounts", {}).get(addr, "Unknown")  # assistant
    return f"{name} ({format_short_address_artificial(addr)})"  # assistant


def va_print_menu(wallet_file, chain_file, blocks_count, waiting_count):  # assistant
    print("")  # assistant
    print(f"=== My PoS Blockchain ===   author: {AUTHOR_NAME}")  # assistant
    print(f"wallet: {wallet_file:<16} file: {chain_file:<16} blocks: {blocks_count}  waiting: {waiting_count}")  # assistant
    print("1. Create an account (+100 faucet)")  # assistant
    print("2. Show accounts, balances, and account history")  # assistant
    print("3. Send coins (transfer)")  # assistant
    print("4. Stake coins")  # assistant
    print("5. Unstake coins")  # assistant
    print("6. Create block (Proof of Stake)")  # assistant
    print("7. Verify blockchain")  # assistant
    print("8. Explorer: show blocks and block details")  # assistant
    print("9. Explorer: search transaction by ID")  # assistant
    print("10. Check a transaction with a Merkle proof")  # assistant
    print("11. Run 4 verification attacks demo")  # assistant
    print("12. Run 100+ block PoS stake experiment")  # assistant
    print("0. Exit")  # assistant
    print("View: virtual assistant")  # assistant


def va_show_accounts_and_history(wallet_file, chain_file):  # assistant
    wallet_data = load_wallet_artificial(wallet_file)  # assistant
    chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)  # assistant
    utxo_set = build_utxo_set(chain_data["blocks"])  # assistant
    known = chain_data.get("known_accounts", {})  # assistant
    print("\nAccounts and balances:")  # assistant
    for addr, name in known.items():  # assistant
        avail, locked = calculate_balance(addr, utxo_set)  # assistant
        in_wallet = " [in wallet]" if any(a["address"] == addr for a in wallet_data.get("accounts", [])) else ""  # assistant
        print(f"  {name:<12} ({format_short_address_artificial(addr)})  Available: {avail:<5} Locked: {locked}{in_wallet}")  # assistant
    target = input("Enter account name for transaction history (or Enter to skip): ").strip()  # assistant
    if target:  # assistant
        addr = resolve_address(chain_data, wallet_data, target)  # assistant
        avail, locked = calculate_balance(addr, utxo_set)  # assistant
        print(f"\nAccount: {va_label_address(chain_data, addr)}   Available: {avail}   Locked: {locked}")  # assistant
        print(f"{'Block':<7}{'Type':<11}{'From / To':<22}{'Amount'}")  # assistant
        tx_map = {tx["id"]: tx for blk in chain_data["blocks"] for tx in blk["transactions"]}  # assistant
        for blk in chain_data["blocks"]:  # assistant
            bnum = blk["header"]["number"]  # assistant
            for tx in blk["transactions"]:  # assistant
                ttype = tx["type"]  # assistant
                in_addrs = {tx_map[i["tx_id"]]["outputs"][i["output_index"]]["address"] for i in tx["inputs"] if i["tx_id"] in tx_map}  # assistant
                out_to_me = sum(o["amount"] for o in tx["outputs"] if o["address"] == addr)  # assistant
                out_to_others = [o for o in tx["outputs"] if o["address"] != addr]  # assistant
                if ttype in ("genesis", "faucet", "reward") and out_to_me > 0:  # assistant
                    print(f"{bnum:<7}{ttype:<11}{'-':<22}+{out_to_me}")  # assistant
                elif addr in in_addrs and ttype == "transfer":  # assistant
                    for o in out_to_others:  # assistant
                        rname = known.get(o["address"], format_short_address_artificial(o["address"]))  # assistant
                        print(f"{bnum:<7}{ttype:<11}{('to ' + rname):<22}-{o['amount']}")  # assistant
                elif out_to_me > 0 and ttype == "transfer":  # assistant
                    sname = known.get(next(iter(in_addrs), ""), "unknown")  # assistant
                    print(f"{bnum:<7}{ttype:<11}{('from ' + sname):<22}+{out_to_me}")  # assistant
                elif addr in in_addrs and ttype in ("stake", "unstake"):  # assistant
                    amt = tx["outputs"][0]["amount"]  # assistant
                    print(f"{bnum:<7}{ttype:<11}{'-':<22}{amt}")  # assistant
    print("\nView: virtual assistant")  # assistant


def va_show_blocks(wallet_file, chain_file):  # assistant
    wallet_data = load_wallet_artificial(wallet_file)  # assistant
    chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)  # assistant
    blocks = chain_data["blocks"]  # assistant
    for blk in blocks:  # assistant
        hdr = blk["header"]  # assistant
        vlabel = va_label_address(chain_data, hdr["validator"])  # assistant
        print(f"Block #{hdr['number']} | validator={vlabel} | txs={len(blk['transactions'])} | hash={blk['hash'][:16]}...")  # assistant
    raw = input("Enter block number for details (or Enter to skip): ").strip()  # assistant
    if raw.isdigit() and int(raw) < len(blocks):  # assistant
        blk = blocks[int(raw)]  # assistant
        hdr = blk["header"]  # assistant
        print(f"\n--- Block #{hdr['number']} ---")  # assistant
        print(f"Time:          {hdr['time']}")  # assistant
        print(f"Block hash:    {blk['hash']}")  # assistant
        print(f"Previous hash: {hdr['previous_hash']}")  # assistant
        print(f"Merkle root:   {hdr['merkle_root']}")  # assistant
        print(f"Validator:     {va_label_address(chain_data, hdr['validator'])}")  # assistant
        print("Transactions:")  # assistant
        for idx, tx in enumerate(blk["transactions"]):  # assistant
            outs = ", ".join(f"{va_label_address(chain_data, o['address'])}:{o['amount']}{'(locked)' if o.get('locked') else ''}" for o in tx["outputs"])  # assistant
            print(f"  [{idx}] {tx['id'][:16]}... | {tx['type']} | {outs} | note={tx.get('note', '')}")  # assistant
    print("\nView: virtual assistant")  # assistant


def va_search_tx_by_id(wallet_file, chain_file):  # assistant
    wallet_data = load_wallet_artificial(wallet_file)  # assistant
    chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)  # assistant
    query = input("Enter full or prefix transaction ID: ").strip()  # assistant
    found = None  # assistant
    status = ""  # assistant
    block_num = None  # assistant
    for blk in chain_data["blocks"]:  # assistant
        for tx in blk["transactions"]:  # assistant
            if tx["id"] == query or (query and tx["id"].startswith(query)):  # assistant
                found, status, block_num = tx, "confirmed", blk["header"]["number"]  # assistant
                break  # assistant
    if found is None:  # assistant
        for tx in chain_data.get("waiting_transactions", []):  # assistant
            if tx["id"] == query or (query and tx["id"].startswith(query)):  # assistant
                found, status, block_num = tx, "waiting", None  # assistant
                break  # assistant
    if found is None:  # assistant
        print("Transaction not found.")  # assistant
    else:  # assistant
        print(f"TX ID:   {found['id']}")  # assistant
        print(f"Type:    {found['type']} | Status: {status} | Block: {block_num if block_num is not None else '-'}")  # assistant
        print(f"Inputs:  {[(i['tx_id'][:12] + '...', i['output_index']) for i in found['inputs']]}")  # assistant
        print(f"Outputs: {[(va_label_address(chain_data, o['address']), o['amount'], o.get('locked', False)) for o in found['outputs']]}")  # assistant
    print("\nView: virtual assistant")  # assistant


def va_check_merkle_proof(wallet_file, chain_file):  # assistant
    wallet_data = load_wallet_artificial(wallet_file)  # assistant
    chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)  # assistant
    blocks = chain_data["blocks"]  # assistant
    raw_blk = input(f"Block number (0..{len(blocks) - 1}): ").strip()  # assistant
    if not raw_blk.isdigit() or int(raw_blk) >= len(blocks):  # assistant
        print("Invalid block number.")  # assistant
        print("\nView: virtual assistant")  # assistant
        return  # assistant
    blk = blocks[int(raw_blk)]  # assistant
    tx_ids = [tx["id"] for tx in blk["transactions"]]  # assistant
    for idx, tx in enumerate(blk["transactions"]):  # assistant
        print(f"  [{idx}] {tx['id'][:20]}... ({tx['type']})")  # assistant
    raw_idx = input(f"Transaction index (0..{len(tx_ids) - 1}): ").strip()  # assistant
    if not raw_idx.isdigit() or int(raw_idx) >= len(tx_ids):  # assistant
        print("Invalid transaction index.")  # assistant
        print("\nView: virtual assistant")  # assistant
        return  # assistant
    tidx = int(raw_idx)  # assistant
    proof = get_merkle_proof(tx_ids, tidx)  # assistant
    valid = verify_merkle_proof(tx_ids[tidx], proof, blk["header"]["merkle_root"])  # assistant
    print(f"Proof steps: {proof}")  # assistant
    print(f"Merkle proof valid: {valid}")  # assistant
    print("\nView: virtual assistant")  # assistant


def run_pos_client(wallet_file=DEFAULT_WALLET_FILE, chain_file=DEFAULT_POS_CHAIN_FILE):
    while True:
        wallet_data = load_wallet_artificial(wallet_file)
        chain_data = load_pos_chain_bot(wallet_data, wallet_file, chain_file)
        va_print_menu(wallet_file, chain_file, len(chain_data["blocks"]), len(chain_data["waiting_transactions"]))
        choice = input("Choose option: ").strip()
        if choice == "1":
            handle_create_account(wallet_file, chain_file)
        elif choice == "2":
            va_show_accounts_and_history(wallet_file, chain_file)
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
        elif choice == "8":
            va_show_blocks(wallet_file, chain_file)
        elif choice == "9":
            va_search_tx_by_id(wallet_file, chain_file)
        elif choice == "10":
            va_check_merkle_proof(wallet_file, chain_file)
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
