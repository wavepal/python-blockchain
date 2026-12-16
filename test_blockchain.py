# Contains machine-generated lines (marked with # [AI]; see README.md).
import copy
import os
import subprocess
import sys
import tempfile
import unittest

from blocks import (
    GENESIS_MESSAGE,
    GENESIS_PREV_HASH,
    add_waiting_record,
    get_merkle_proof,
    get_merkle_root,
    load_chain_suggested,
    save_chain_suggested,
    verify_merkle_proof,
)
from mining import DIFFICULTY_PREFIX, mine_block
from sha256 import sha256
from verify import verify_blockchain_file, verify_chain


class TestBlockchainCore(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.chain_path = os.path.join(self.temp_dir.name, "chain.json")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_sha256_known_vectors_and_avalanche(self):
        self.assertEqual(
            sha256(""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        )
        self.assertEqual(
            sha256("abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )
        x = int(sha256("abc"), 16)
        y = int(sha256("abd"), 16)
        changed_bits = bin(x ^ y).count("1")
        self.assertGreater(changed_bits, 80)

    def test_merkle_tree_known_roots(self):
        self.assertEqual(
            get_merkle_root(["a", "b"]),
            "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da",
        )
        self.assertEqual(
            get_merkle_root(["a", "b", "c"]),
            "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38",
        )
        self.assertEqual(get_merkle_root(["a"]), sha256("a"))

    def test_genesis_block_and_shared_file(self):
        chain_data = load_chain_suggested(self.chain_path)
        self.assertTrue(os.path.exists(self.chain_path))
        self.assertEqual(len(chain_data["blocks"]), 1)

        genesis = chain_data["blocks"][0]
        self.assertEqual(genesis["header"]["number"], 0)
        self.assertEqual(genesis["header"]["previous_hash"], GENESIS_PREV_HASH)
        self.assertEqual(genesis["records"], [GENESIS_MESSAGE])

        add_waiting_record(chain_data, "Alice -> Bob: 30")
        save_chain_suggested(chain_data, self.chain_path)

        reloaded = load_chain_suggested(self.chain_path)
        self.assertEqual(reloaded["waiting_records"], ["Alice -> Bob: 30"])

    def test_mining_pow_and_reward_record(self):
        chain_data = load_chain_suggested(self.chain_path)
        add_waiting_record(chain_data, "Alice -> Bob: 30")
        save_chain_suggested(chain_data, self.chain_path)

        mined = mine_block("Miner1", self.chain_path, print_report=False)
        self.assertEqual(mined["header"]["number"], 1)
        self.assertTrue(mined["hash"].startswith(DIFFICULTY_PREFIX))
        self.assertEqual(mined["records"][0], "reward (generated) -> Miner1: 50")
        self.assertEqual(mined["records"][1], "Alice -> Bob: 30")

        reloaded = load_chain_suggested(self.chain_path)
        self.assertEqual(len(reloaded["blocks"]), 2)
        self.assertEqual(reloaded["waiting_records"], [])

    def test_mining_with_no_waiting_records(self):
        mined = mine_block("Miner2", self.chain_path, print_report=False)
        self.assertEqual(mined["records"], ["reward (generated) -> Miner2: 50"])
        self.assertTrue(mined["hash"].startswith(DIFFICULTY_PREFIX))

    def test_verify_valid_chain_artificial(self):  # [AI]
        chain_artificial = load_chain_suggested(self.chain_path)  # [AI]
        add_waiting_record(chain_artificial, "Alice -> Bob: 15")  # [AI]
        save_chain_suggested(chain_artificial, self.chain_path)  # [AI]
        mine_block("Miner1", self.chain_path, print_report=False)  # [AI]
        mine_block("Miner2", self.chain_path, print_report=False)  # [AI]
        ok_artificial, msg_artificial = verify_blockchain_file(self.chain_path, print_result=False)  # [AI]
        self.assertTrue(ok_artificial)  # [AI]
        self.assertEqual(msg_artificial, "Blockchain is valid")  # [AI]

    def test_verify_detects_tampering_artificial(self):  # [AI]
        chain_artificial = load_chain_suggested(self.chain_path)  # [AI]
        add_waiting_record(chain_artificial, "Bob -> Carol: 20")  # [AI]
        save_chain_suggested(chain_artificial, self.chain_path)  # [AI]
        mine_block("Miner1", self.chain_path, print_report=False)  # [AI]
        loaded_artificial = load_chain_suggested(self.chain_path)  # [AI]

        bad_merkle_artificial = copy.deepcopy(loaded_artificial)  # [AI]
        bad_merkle_artificial["blocks"][1]["records"][1] = "Bob -> Carol: 9999"  # [AI]
        ok1_artificial, msg1_artificial = verify_chain(bad_merkle_artificial)  # [AI]
        self.assertFalse(ok1_artificial)  # [AI]
        self.assertEqual(msg1_artificial, "Block 1: wrong Merkle root (neural)")  # [AI]

        bad_hash_artificial = copy.deepcopy(loaded_artificial)  # [AI]
        bad_hash_artificial["blocks"][1]["hash"] = "00" + "a" * 62  # [AI]
        ok2_artificial, msg2_artificial = verify_chain(bad_hash_artificial)  # [AI]
        self.assertFalse(ok2_artificial)  # [AI]
        self.assertEqual(msg2_artificial, "Block 1: wrong block hash (neural)")  # [AI]

        bad_link_artificial = copy.deepcopy(loaded_artificial)  # [AI]
        bad_link_artificial["blocks"][1]["header"]["previous_hash"] = "1" * 64  # [AI]
        ok3_artificial, msg3_artificial = verify_chain(bad_link_artificial)  # [AI]
        self.assertFalse(ok3_artificial)  # [AI]
        self.assertEqual(msg3_artificial, "Block 1: wrong previous block hash")  # [AI]

        bad_num_artificial = copy.deepcopy(loaded_artificial)  # [AI]
        bad_num_artificial["blocks"][1]["header"]["number"] = 5  # [AI]
        ok4_artificial, msg4_artificial = verify_chain(bad_num_artificial)  # [AI]
        self.assertFalse(ok4_artificial)  # [AI]
        self.assertEqual(msg4_artificial, "Block 1: wrong block number")  # [AI]

    def test_merkle_proof_for_mined_block_artificial(self):  # [AI]
        chain_artificial = load_chain_suggested(self.chain_path)  # [AI]
        add_waiting_record(chain_artificial, "Alice -> Bob: 10")  # [AI]
        add_waiting_record(chain_artificial, "Carol -> Dave: 25")  # [AI]
        save_chain_suggested(chain_artificial, self.chain_path)  # [AI]
        block_artificial = mine_block("Miner1", self.chain_path, print_report=False)  # [AI]
        proof_artificial = get_merkle_proof(block_artificial["records"], 2)  # [AI]
        root_artificial = block_artificial["header"]["merkle_root"]  # [AI]
        self.assertTrue(verify_merkle_proof("Carol -> Dave: 25", proof_artificial, root_artificial))  # [AI]
        self.assertFalse(verify_merkle_proof("Carol -> Dave: 99", proof_artificial, root_artificial))  # [AI]

    def test_console_client_end_to_end_artificial(self):  # [AI]
        input_artificial = "1\nAlice -> Bob: 42\n2\n3\n4\n5\n1\n6\n1\n1\n\n0\n"  # [AI]
        proc_artificial = subprocess.run(  # [AI]
            [sys.executable, "client.py", "Miner1", self.chain_path],  # [AI]
            input=input_artificial,  # [AI]
            text=True,  # [AI]
            capture_output=True,  # [AI]
            check=True,  # [AI]
        )  # [AI]
        self.assertIn("interface: automatic", proc_artificial.stdout)  # [AI]
        self.assertIn("Blockchain is valid", proc_artificial.stdout)  # [AI]
        self.assertIn("Merkle proof valid: True", proc_artificial.stdout)  # [AI]


if __name__ == "__main__":
    unittest.main()
