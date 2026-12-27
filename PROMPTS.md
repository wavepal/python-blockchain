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

## Assignment 2 Prompts
8. "Explain in simple terms how RSA key generation, modular exponentiation, extended Euclidean algorithm, and the Miller-Rabin primality test work, and provide pseudocode." - Used as a conceptual reference to implement `rsa_crypto.py` and `signature.py` from scratch without copying generated code.
9. "Help write JSON save/load persistence helpers and a short public-key address formatter for the wallet file." - Received `save_wallet_artificial`, `load_wallet_artificial`, and `format_short_address_artificial` (marked `# artificial` in `wallet.py`) and integrated them with account creation and UTXO balance calculation.
10. "Generate helper functions for deterministic transaction payload serialization, transaction ID hashing, and UTXO selection." - Received `gen_serialize_tx_payload`, `gen_compute_tx_id`, and `gen_select_utxos` (marked `# generated` in `transactions.py`), while the transaction constructors and all 8 UTXO validation rules were implemented separately.
11. "Write JSON persistence helpers for the PoS blockchain file and a 120-block stake proportion experiment with stakes 50, 30, and 20." - Received `save_pos_chain_bot`, `load_pos_chain_bot`, and `run_stake_experiment_bot` (marked `# bot` in `pos.py`), keeping `choose_validator` and block creation separate.
12. "Write a verification check for block Merkle roots, header hashes, and validator signatures, plus a demo of the 4 attacks on chain copies." - Received `check_header_merkle_and_sigs_llm` and `run_four_attacks_demo_llm` (marked `# llm` in `verify_pos.py`) and integrated them with the UTXO replay and supply checks.
13. "Create console menu, account history, block explorer, transaction ID search, and Merkle proof view helpers for the PoS client." - Received the `va_*` display functions (marked `# assistant` in `client_pos.py`, labeled `View: virtual assistant`).
14. "Add integration tests for the 8 UTXO rejection rules, PoS verification, 4 attacks, 100-block experiment, and CLI scenario, and update README.md for Assignment 2." - Received the `# [AI]` / `_artificial` tests in `test_pos_blockchain.py` and the updated `README.md`.


