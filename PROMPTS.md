## Tool used
- Gemini
- Claude

## Prompts
1. "Explain in simple terms how SHA-256 works, and provide a plan for implementing it, 
including an example in the form of pseudocode." - A general plan for implementing the SHA-256 function was obtained, and the code was written from scratch using pseudocode. This GitHub repository was used as a reference. Code wasn't copied or used straight from it.
https://github.com/keanemind/python-sha-256
2. "Explain in simple terms how Merkle-tree works, and provide a plan for implementing it, 
including an example in the form of pseudocode. Explain how to use my SHA-256 implementation in it." - A general plan 
for implementing the Merkle-tree function was obtained, and the code was written from scratch using pseudocode. 
3. "Help write deterministic JSON header hashing and atomic save/load helpers for a shared chain.json file." - Received the helper functions `calculate_header_hash_suggested`, `save_chain_suggested`, and `load_chain_suggested` (marked `# suggested` in `blocks.py`) and integrated them with the block structure, genesis block and waiting records queue.
4. "Generate helper functions to prepend a mining reward record and format the mined block summary." - Received `gen_prepare_records` and `gen_format_mining_report` (marked `# generated` in `mining.py`), while the Proof of Work search loop (`find_valid_nonce`) and `mine_block` flow were kept separate.
5. "Write a verification check that recalculates the Merkle root and block header hash and returns an error message on mismatch." - Received `check_merkle_and_hash_neural` (marked `# neural` in `verify.py`) and integrated it alongside the block order, previous-hash link and `00` prefix checks.
6. "Create console menu display and inspection helpers for showing waiting records, block details and interactive Merkle proof verification." - Received `auto_print_menu`, `auto_show_waiting_records`, `auto_show_blocks`, and `auto_check_merkle_proof` (marked `# auto` in `client.py`, with `interface: automatic`).
7. "Add unit and integration tests for verification, tamper detection, Merkle proofs and end-to-end CLI execution and prepare README.md" - Received the `# [AI]` / `_artificial` test methods in `test_blockchain.py` and `README.md` documentation.

