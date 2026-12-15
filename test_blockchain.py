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
    load_chain_suggested,
    save_chain_suggested,
    verify_merkle_proof,
)
from mining import DIFFICULTY_PREFIX, mine_block
from verify import verify_blockchain_file, verify_chain


class TestBlockchainCore(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.chain_path = os.path.join(self.temp_dir.name, "chain.json")

    def tearDown(self):
        self.temp_dir.cleanup()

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

    def test_gen_verify_valid_chain(self):  # generated
        gen_chain = load_chain_suggested(self.chain_path)  # generated
        add_waiting_record(gen_chain, "Alice -> Bob: 15")  # generated
        save_chain_suggested(gen_chain, self.chain_path)  # generated
        mine_block("Miner1", self.chain_path, print_report=False)  # generated
        mine_block("Miner2", self.chain_path, print_report=False)  # generated
        gen_ok, gen_msg = verify_blockchain_file(self.chain_path, print_result=False)  # generated
        self.assertTrue(gen_ok)  # generated
        self.assertEqual(gen_msg, "Blockchain is valid")  # generated

    def test_gen_verify_detects_tampering(self):  # generated
        gen_chain = load_chain_suggested(self.chain_path)  # generated
        add_waiting_record(gen_chain, "Bob -> Carol: 20")  # generated
        save_chain_suggested(gen_chain, self.chain_path)  # generated
        mine_block("Miner1", self.chain_path, print_report=False)  # generated
        gen_loaded = load_chain_suggested(self.chain_path)  # generated

        gen_bad_merkle = copy.deepcopy(gen_loaded)  # generated
        gen_bad_merkle["blocks"][1]["records"][1] = "Bob -> Carol: 9999"  # generated
        gen_ok1, gen_msg1 = verify_chain(gen_bad_merkle)  # generated
        self.assertFalse(gen_ok1)  # generated
        self.assertEqual(gen_msg1, "Block 1: wrong Merkle root (neural)")  # generated

        gen_bad_hash = copy.deepcopy(gen_loaded)  # generated
        gen_bad_hash["blocks"][1]["hash"] = "00" + "a" * 62  # generated
        gen_ok2, gen_msg2 = verify_chain(gen_bad_hash)  # generated
        self.assertFalse(gen_ok2)  # generated
        self.assertEqual(gen_msg2, "Block 1: wrong block hash (neural)")  # generated

        gen_bad_link = copy.deepcopy(gen_loaded)  # generated
        gen_bad_link["blocks"][1]["header"]["previous_hash"] = "1" * 64  # generated
        gen_ok3, gen_msg3 = verify_chain(gen_bad_link)  # generated
        self.assertFalse(gen_ok3)  # generated
        self.assertEqual(gen_msg3, "Block 1: wrong previous block hash")  # generated

        gen_bad_num = copy.deepcopy(gen_loaded)  # generated
        gen_bad_num["blocks"][1]["header"]["number"] = 5  # generated
        gen_ok4, gen_msg4 = verify_chain(gen_bad_num)  # generated
        self.assertFalse(gen_ok4)  # generated
        self.assertEqual(gen_msg4, "Block 1: wrong block number")  # generated

    def test_gen_merkle_proof_for_mined_block(self):  # generated
        gen_chain = load_chain_suggested(self.chain_path)  # generated
        add_waiting_record(gen_chain, "Alice -> Bob: 10")  # generated
        add_waiting_record(gen_chain, "Carol -> Dave: 25")  # generated
        save_chain_suggested(gen_chain, self.chain_path)  # generated
        gen_block = mine_block("Miner1", self.chain_path, print_report=False)  # generated
        gen_proof = get_merkle_proof(gen_block["records"], 2)  # generated
        gen_root = gen_block["header"]["merkle_root"]  # generated
        self.assertTrue(verify_merkle_proof("Carol -> Dave: 25", gen_proof, gen_root))  # generated
        self.assertFalse(verify_merkle_proof("Carol -> Dave: 99", gen_proof, gen_root))  # generated

    def test_gen_console_client_end_to_end(self):  # generated
        gen_input = "1\nAlice -> Bob: 42\n2\n3\n4\n5\n1\n6\n1\n1\n\n0\n"  # generated
        gen_proc = subprocess.run(  # generated
            [sys.executable, "client.py", "Miner1", self.chain_path],  # generated
            input=gen_input,  # generated
            text=True,  # generated
            capture_output=True,  # generated
            check=True,  # generated
        )  # generated
        self.assertIn("interface: automatic", gen_proc.stdout)  # generated
        self.assertIn("Blockchain is valid", gen_proc.stdout)  # generated
        self.assertIn("Merkle proof valid: True", gen_proc.stdout)  # generated


if __name__ == "__main__":
    unittest.main()
