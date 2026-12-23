# Python Blockchain (Assignment 1 & Assignment 2)

A simplified console blockchain in Python.
- **Branch `assignment-1`:** From-scratch SHA-256, Merkle tree & proofs, Proof of Work (`00`) mining, verification, and multi-client console interface.
- **Branch `assignment-2`:** Extends Assignment 1 (importing `sha256.py` and `merkle-tree.py` directly without rewriting them) with from-scratch **RSA (>=512-bit)** asymmetric encryption, **digital signatures**, **accounts & wallets**, **UTXO transactions**, **Proof of Stake**, **full UTXO replay verification**, and an **explorer console client**.

> **Warning (Learning project only):**
> Your keys are small (512-bit RSA) and this code has not been audited. Never use it for real data or real money.

### Modules containing automatically written code (Assignment 2)
Each module below also has a notice in its first line and inline comments on every AI-generated line:
- `wallet.py` — written partially by **Gemini** (`# artificial`, `_artificial`)
- `transactions.py` — written partially by **Gemini** (`# generated`, `gen_`)
- `pos.py` — written partially by **Gemini** (`# bot`, `_bot`)
- `verify_pos.py` — written partially by **Gemini** (`# llm`, `check_..._llm`)
- `client_pos.py` — written partially by **Gemini** (`# assistant`, `va_`, `View: virtual assistant`)
- `test_pos_blockchain.py` — written partially by **Gemini** (`# [AI]`, `_artificial`)
- *(Assignment 1 modules with Gemini-assisted lines: `blocks.py`, `mining.py`, `verify.py`, `client.py`, `test_blockchain.py`)*

`sha256.py`, `merkle-tree.py`, `rsa_crypto.py`, and `signature.py` contain **0%** machine-generated lines.

## Cryptographic Algorithms & Known Limitations
- **Hash function:** Standard **SHA-256** implemented from scratch in `sha256.py`.
- **Asymmetric encryption & signatures:** **RSA** implemented from scratch in `rsa_crypto.py` (with custom square-and-multiply `mod_pow`, Euclidean `gcd`/`mod_inverse`, and Miller-Rabin `is_probable_prime`; no `pow(a, b, m)` or `math.gcd`). Key modulus `n` is at least **512 bits**. `signature.py` imports `sha256` and `rsa_crypto` directly.
- **Why `h mod n` is weaker when `hash > n`:** If the RSA modulus `n` is smaller than the 256-bit SHA-256 output (for example in a 64-bit implementation), reducing `h mod n` collapses multiple distinct 256-bit hashes into the same remainder modulo `n`. That dramatically shrinks the effective hash space to at most `n` values, making collision and forgery attacks far easier (by the birthday bound, roughly $\sqrt{n}$ attempts instead of $2^{128}$). With a 512-bit modulus `n`, `h < n` always holds.
- **Known limitations:**
  - 512-bit RSA without OAEP/PSS padding is suitable only for educational use, not production security.
  - Shared local JSON file (`chain_pos.json`) with no P2P networking or concurrent write locking.
  - Private keys are stored in a local JSON wallet file (`wallet.json`, ignored by `.gitignore`) without password encryption.

## Assignment 2 Project Structure
- `rsa_crypto.py` — Task 1: from-scratch RSA (`mod_pow`, `gcd`, `extended_gcd`, `mod_inverse`, Miller-Rabin `is_probable_prime`, `generate_keys`, chunked `encrypt`/`decrypt`).
- `signature.py` — Task 2: `sign` and `verify` importing `sha256.py` and `rsa_crypto.py`.
- `wallet.py` — Task 3: account keypairs, public-key addresses, UTXO balance calculation (`available`/`locked`), and `_artificial` wallet file persistence & short-address helpers.
- `transactions.py` — Task 4: UTXO set builder, transaction constructors (`genesis`, `faucet`, `reward`, `transfer`, `stake`, `unstake`), all 8 validation rules, and `gen_` serialization/UTXO selection helpers.
- `pos.py` — Task 5: deterministic Proof of Stake validator selection (`choose_validator`), block creation & signing, 10-coin block reward, and `_bot` persistence & 120-block stake experiment.
- `verify_pos.py` — Task 6: full UTXO replay verification, supply formula check (`50 + 100*accounts + 10*blocks`), `check_header_merkle_and_sigs_llm`, and 4-attack demo (`changed amount`, `double spend`, `forged signature`, `wrong validator`).
- `client_pos.py` — Task 7: multi-client PoS console interface and explorer (`va_` display functions, `View: virtual assistant`).
- `test_pos_blockchain.py` — Unit and integration tests for Tasks 1–7.

## How to Run (Assignment 2)

### PoS Console Client & Explorer
Start one or two clients sharing the same blockchain file (`chain_pos.json`) with separate or shared wallet files:
```bash
python client_pos.py wallet1.json chain_pos.json
python client_pos.py wallet2.json chain_pos.json
```
Or with default files (`wallet.json`, `chain_pos.json`):
```bash
python client_pos.py
```

### Run Tests
```bash
python -m unittest -v test_pos_blockchain.py
python -m unittest -v test_blockchain.py
```

### Standalone Module Checks
```bash
python rsa_crypto.py
python signature.py
```
