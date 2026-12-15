import os
import tempfile
import unittest

from blocks import (
    GENESIS_MESSAGE,
    GENESIS_PREV_HASH,
    add_waiting_record,
    load_chain_suggested,
    save_chain_suggested,
)
from mining import DIFFICULTY_PREFIX, mine_block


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


if __name__ == "__main__":
    unittest.main()
