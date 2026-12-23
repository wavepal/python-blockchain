# Contains machine-generated lines (marked with # [AI]; written by Gemini; see README.md).
import copy
import os
import subprocess
import sys
import tempfile
import unittest

from pos import (
    DEFAULT_VALIDATOR_NAME,
    create_initial_pos_chain,
    create_pos_block,
    run_stake_experiment_bot,
)
from rsa_crypto import decrypt, encrypt, generate_keys, mod_inverse, mod_pow
from signature import sign, verify
from transactions import (
    apply_tx_to_utxo,
    build_utxo_set,
    create_faucet_tx,
    create_genesis_tx,
    create_stake_tx,
    create_transfer_tx,
    create_unstake_tx,
    validate_transaction,
)
from verify_pos import run_four_attacks_demo_llm, verify_pos_chain
from wallet import (
    address_to_public_key,
    calculate_balance,
    create_account,
    create_empty_wallet,
    load_wallet_artificial,
    public_key_to_address,
    save_wallet_artificial,
)


class TestAssignment2Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pub1, cls.priv1 = generate_keys(512)
        cls.pub2, cls.priv2 = generate_keys(512)

    def test_rsa_textbook_example(self):
        p, q = 61, 53
        n = p * q
        phi = (p - 1) * (q - 1)
        e = 17
        d = mod_inverse(e, phi)
        self.assertEqual(n, 3233)
        self.assertEqual(d, 2753)
        ct = mod_pow(65, e, n)
        self.assertEqual(ct, 2790)
        self.assertEqual(mod_pow(ct, d, n), 65)

    def test_rsa_512bit_encrypt_decrypt_and_wrong_key(self):
        self.assertGreaterEqual(self.pub1[1].bit_length(), 512)
        self.assertNotEqual(self.pub1, self.pub2)

        msg = "Hello Assignment 2!"
        ct = encrypt(msg, self.pub1)
        self.assertEqual(decrypt(ct, self.priv1), msg)
        self.assertNotEqual(decrypt(ct, self.priv2), msg)

        long_msg = "Long UTF-8 message for multi-chunk RSA test. " * 6
        ct_long = encrypt(long_msg, self.pub1)
        self.assertGreater(len(ct_long), 1)
        self.assertEqual(decrypt(ct_long, self.priv1), long_msg)

    def test_digital_signature_three_cases(self):
        msg = "Alice -> Bob: 30"
        sig = sign(msg, self.priv1)
        self.assertTrue(verify(msg, sig, self.pub1))
        self.assertFalse(verify(msg + " tampered", sig, self.pub1))
        self.assertFalse(verify(msg, sig, self.pub2))

    def test_wallet_persistence_and_utxo_balance(self):
        with tempfile.TemporaryDirectory() as tmp:
            wpath = os.path.join(tmp, "wallet.json")
            w = load_wallet_artificial(wpath)
            alice = create_account(w, "Alice", bits=512)
            save_wallet_artificial(w, wpath)

            reloaded = load_wallet_artificial(wpath)
            self.assertEqual(len(reloaded["accounts"]), 1)
            self.assertEqual(address_to_public_key(alice["address"]), tuple(alice["public_key"]))

            utxo = {
                ("tx1", 0): {"address": alice["address"], "amount": 70, "locked": False},
                ("tx2", 0): {"address": alice["address"], "amount": 30, "locked": True},
            }
            self.assertEqual(calculate_balance(alice["address"], utxo), (70, 30))

    def test_transfer_with_change_and_stake(self):
        w = create_empty_wallet()
        alice = create_account(w, "Alice", bits=512)
        bob = create_account(w, "Bob", bits=512)
        utxo = {}
        apply_tx_to_utxo(utxo, create_faucet_tx(alice["address"], 100))

        tr = create_transfer_tx(alice, bob["address"], 30, utxo)
        ok, reason = validate_transaction(tr, utxo)
        self.assertTrue(ok, reason)
        self.assertEqual(tr["note"], "machine-made")
        apply_tx_to_utxo(utxo, tr)
        self.assertEqual(calculate_balance(alice["address"], utxo), (70, 0))
        self.assertEqual(calculate_balance(bob["address"], utxo), (30, 0))

        st = create_stake_tx(alice, 50, utxo)
        ok_st, reason_st = validate_transaction(st, utxo)
        self.assertTrue(ok_st, reason_st)
        apply_tx_to_utxo(utxo, st)
        self.assertEqual(calculate_balance(alice["address"], utxo), (20, 50))

    def test_tx_rejection_rules_artificial(self):  # [AI]
        wallet_artificial = create_empty_wallet()  # [AI]
        alice_artificial = create_account(wallet_artificial, "Alice", bits=512)  # [AI]
        bob_artificial = create_account(wallet_artificial, "Bob", bits=512)  # [AI]
        utxo_artificial = {}  # [AI]
        apply_tx_to_utxo(utxo_artificial, create_genesis_tx(alice_artificial["address"], 50))  # [AI]
        apply_tx_to_utxo(utxo_artificial, create_faucet_tx(bob_artificial["address"], 100))  # [AI]
        tr_artificial = create_transfer_tx(bob_artificial, alice_artificial["address"], 40, utxo_artificial)  # [AI]
        bad_sig_artificial = copy.deepcopy(tr_artificial)  # [AI]
        bad_sig_artificial["inputs"][0]["signature"] = "deadbeef"  # [AI]
        self.assertFalse(validate_transaction(bad_sig_artificial, utxo_artificial)[0])  # [AI]
        dup_pool_artificial = [copy.deepcopy(tr_artificial) | {"id": "other"}]  # [AI]
        self.assertFalse(validate_transaction(tr_artificial, utxo_artificial, waiting_txs=dup_pool_artificial)[0])  # [AI]
        self.assertFalse(validate_transaction(tr_artificial, utxo_artificial, sender_address=alice_artificial["address"])[0])  # [AI]
        un_artificial = create_unstake_tx(alice_artificial, 50, utxo_artificial)  # [AI]
        ok_un_artificial, msg_un_artificial = validate_transaction(un_artificial, utxo_artificial)  # [AI]
        self.assertFalse(ok_un_artificial)  # [AI]
        self.assertIn("no locked coins", msg_un_artificial)  # [AI]

    def test_pos_verification_and_four_attacks_artificial(self):  # [AI]
        wallet_artificial = create_empty_wallet()  # [AI]
        chain_artificial = create_initial_pos_chain(wallet_artificial, DEFAULT_VALIDATOR_NAME, key_bits=512)  # [AI]
        alice_artificial = create_account(wallet_artificial, "Alice", bits=512)  # [AI]
        bob_artificial = create_account(wallet_artificial, "Bob", bits=512)  # [AI]
        chain_artificial["known_accounts"][alice_artificial["address"]] = "Alice"  # [AI]
        chain_artificial["known_accounts"][bob_artificial["address"]] = "Bob"  # [AI]
        chain_artificial["waiting_transactions"].append(create_faucet_tx(alice_artificial["address"]))  # [AI]
        chain_artificial["waiting_transactions"].append(create_faucet_tx(bob_artificial["address"]))  # [AI]
        create_pos_block(chain_artificial, wallet_artificial)  # [AI]
        utxo_artificial = build_utxo_set(chain_artificial["blocks"])  # [AI]
        chain_artificial["waiting_transactions"].append(create_transfer_tx(alice_artificial, bob_artificial["address"], 30, utxo_artificial))  # [AI]
        create_pos_block(chain_artificial, wallet_artificial)  # [AI]
        ok_artificial, msg_artificial = verify_pos_chain(chain_artificial)  # [AI]
        self.assertTrue(ok_artificial, msg_artificial)  # [AI]
        attacks_artificial = run_four_attacks_demo_llm(chain_artificial, print_output=False)  # [AI]
        self.assertEqual(len(attacks_artificial), 4)  # [AI]
        for _, (atk_ok_artificial, _) in attacks_artificial:  # [AI]
            self.assertFalse(atk_ok_artificial)  # [AI]

    def test_pos_100_block_experiment_artificial(self):  # [AI]
        counts_artificial = run_stake_experiment_bot(num_blocks_bot=100, key_bits_bot=512, print_output_bot=False)  # [AI]
        self.assertEqual(sum(counts_artificial.values()), 100)  # [AI]
        self.assertGreater(counts_artificial[DEFAULT_VALIDATOR_NAME], counts_artificial["Bob_bot"])  # [AI]

    def test_pos_cli_demo_scenario_artificial(self):  # [AI]
        with tempfile.TemporaryDirectory() as tmp_artificial:  # [AI]
            wpath_artificial = os.path.join(tmp_artificial, "w.json")  # [AI]
            cpath_artificial = os.path.join(tmp_artificial, "c.json")  # [AI]
            inp_artificial = "\n".join([  # [AI]
                "1", "Alice", "1", "Bob", "6",  # [AI]
                "3", "Alice", "Bob", "30", "", "6",  # [AI]
                "3", "Alice", "Bob", "500", "",  # [AI]
                "4", "Bob", "50", "6",  # [AI]
                "3", "Bob", "Alice", "130", "",  # [AI]
                "7", "11", "0",  # [AI]
            ]) + "\n"  # [AI]
            proc_artificial = subprocess.run(  # [AI]
                [sys.executable, "client_pos.py", wpath_artificial, cpath_artificial],  # [AI]
                input=inp_artificial, text=True, capture_output=True, check=True,  # [AI]
            )  # [AI]
            self.assertIn("View: virtual assistant", proc_artificial.stdout)  # [AI]
            self.assertIn("Blockchain is valid", proc_artificial.stdout)  # [AI]
            self.assertIn("Rejected: Insufficient available balance", proc_artificial.stdout)  # [AI]


if __name__ == "__main__":
    unittest.main()
