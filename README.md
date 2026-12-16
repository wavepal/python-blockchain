# Python Blockchain (Assignment 1)

A simplified Bitcoin-style console blockchain in Python featuring a from-scratch **SHA-256** hash function, **Merkle tree** with inclusion proofs, **Proof of Work** mining (`00`), chain verification, and a multi-client shared-file console interface.

> **Warning (Learning project only):**
> This code is simplified and has not been audited. Never use it for real data or real money.

### Files containing machine-generated lines
Each of the following files has a notice in its first line and inline comments marking the AI-generated lines:
- `blocks.py` (`# suggested`, `_suggested` — header hashing & JSON persistence helpers)
- `mining.py` (`# generated`, `gen_` — reward record & report formatting helpers)
- `verify.py` (`# neural`, `check_..._neural` — Merkle root & block hash verification check)
- `client.py` (`# auto`, `auto_` — automatic console menu & display helpers)
- `test_blockchain.py` (`# [AI]`, `_artificial` — verification, Merkle proof, and CLI integration tests)

`sha256.py` contains **0%** machine-generated lines.

## Hash Algorithm & Known Limitations
- **Hash algorithm:** Standard **SHA-256**, implemented from scratch in `sha256.py` using only basic Python operations (no `hashlib` or other cryptographic libraries). All other modules import `sha256` from `sha256.py`.
- **Known limitations:**
  - Transactions are plain text records without accounts, cryptographic signatures, or balance checks.
  - Proof of Work uses a fixed 2-hex-zero prefix (`00`, ~256 attempts on average) for fast local execution.
  - Clients share a single local JSON file (`chain.json`) rather than a P2P network; concurrent writes from two miners clicking Mine at the exact same millisecond are not locked.
  - Local `Verify` checks internal consistency of `chain.json` only (re-mining an old block and all subsequent blocks produces a mathematically valid local chain).

## Project Structure
- `sha256.py` — Task 1: from-scratch SHA-256 implementation and avalanche effect check.
- `merkle-tree.py` — Task 2: Merkle tree builder, Merkle root, Merkle proof generation and verification (written by the student; imports `sha256` from `sha256.py`).
- `blocks.py` — Task 3: block header/body structure, genesis block, waiting records, and shared JSON file persistence (`_suggested` helpers for header hashing and JSON save/load).
- `mining.py` — Task 4: Proof of Work search loop (`find_valid_nonce`, written by hand) and block mining (`gen_` helpers for reward record and report output).
- `verify.py` — Task 5: full-chain verification of block order, `previous_hash` links, PoW prefix, and `check_merkle_and_hash_neural` for Merkle root and block hash checks.
- `client.py` — Task 6: console client loading/saving `chain.json` around every command, with `auto_` menu and inspection helpers (`interface: automatic`).
- `test_blockchain.py` — Unit and integration tests covering SHA-256, Merkle tree, blocks, PoW mining, verification, Merkle proofs, and the console client.
- `PROMPTS.md` — Log of prompts used with AI tools.

## How to Run

### Console client
```bash
python client.py
```
Or specify a miner name and shared chain file (you can run two clients in two terminals with the same file):
```bash
python client.py Miner1 chain.json
python client.py Miner2 chain.json
```

### Run tests
```bash
python -m unittest -v test_blockchain.py
```

### Run standalone Task 1 & Task 2 checks
```bash
python sha256.py
python merkle-tree.py
```
