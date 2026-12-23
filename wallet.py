# Contains machine-generated lines (marked with # artificial; written by Gemini; see README.md).
import json
import os

from rsa_crypto import generate_keys

DEFAULT_WALLET_FILE = "wallet.json"
FAUCET_AMOUNT = 100


def public_key_to_address(public_key):
    e, n = public_key
    return f"{e:x}:{n:x}"


def address_to_public_key(address):
    parts = address.split(":")
    if len(parts) != 2:
        raise ValueError("Invalid public key address format")
    return int(parts[0], 16), int(parts[1], 16)


def create_empty_wallet():
    return {"accounts": []}


def get_account_by_name(wallet_data, name):
    for acc in wallet_data.get("accounts", []):
        if acc["name"] == name:
            return acc
    return None


def get_account_by_address(wallet_data, address):
    for acc in wallet_data.get("accounts", []):
        if acc["address"] == address:
            return acc
    return None


def get_public_key(account):
    e, n = account["public_key"]
    return int(e), int(n)


def get_private_key(account):
    d, n = account["private_key"]
    return int(d), int(n)


def create_account(wallet_data, name, bits=512):
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("Account name cannot be empty")
    if get_account_by_name(wallet_data, cleaned) is not None:
        raise ValueError(f"Account '{cleaned}' already exists in this wallet")

    pub_key, priv_key = generate_keys(bits=bits)
    address = public_key_to_address(pub_key)
    account = {
        "name": cleaned,
        "address": address,
        "public_key": [pub_key[0], pub_key[1]],
        "private_key": [priv_key[0], priv_key[1]],
    }
    wallet_data["accounts"].append(account)
    return account


def calculate_balance(address, utxo_set):
    available = 0
    locked = 0
    for output in utxo_set.values():
        if output["address"] == address:
            if output.get("locked", False):
                locked += output["amount"]
            else:
                available += output["amount"]
    return available, locked


def save_wallet_artificial(wallet_data_artificial, path_artificial=DEFAULT_WALLET_FILE):  # artificial
    temp_path_artificial = path_artificial + ".tmp"  # artificial
    with open(temp_path_artificial, "w", encoding="utf-8") as file_artificial:  # artificial
        json.dump(wallet_data_artificial, file_artificial, indent=2)  # artificial
    os.replace(temp_path_artificial, path_artificial)  # artificial


def load_wallet_artificial(path_artificial=DEFAULT_WALLET_FILE):  # artificial
    if not os.path.exists(path_artificial):  # artificial
        fresh_wallet_artificial = create_empty_wallet()  # artificial
        save_wallet_artificial(fresh_wallet_artificial, path_artificial)  # artificial
        return fresh_wallet_artificial  # artificial
    with open(path_artificial, "r", encoding="utf-8") as file_artificial:  # artificial
        return json.load(file_artificial)  # artificial


def format_short_address_artificial(address_artificial):  # artificial
    parts_artificial = address_artificial.split(":")  # artificial
    body_artificial = parts_artificial[-1]  # artificial
    if len(body_artificial) <= 10:  # artificial
        return body_artificial  # artificial
    return f"{body_artificial[:4]}...{body_artificial[-4:]}"  # artificial
