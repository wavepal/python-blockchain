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
