import json

from rsa import generate_keys
from blockchain import load, adding
from transactions import faucet_transaction, get_utxo

WALLET_FILE = "wallet.json"

def load_wallet():
    try:
        with open(WALLET_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}

def save_wallet(wallet):
    with open(WALLET_FILE, "w") as file:
        json.dump(wallet, file, indent=4)

def make_address(public_key):
    e, n = public_key
    return f"{e:x}:{n:x}"

def read_address(address):
    e, n = address.split(":")
    return int(e,16), int(n,16)

def create_account(name, miner):
    wallet = load_wallet()
    if name in wallet:
        raise ValueError("Account already exists")

    public_key, private_key = generate_keys()
    address = make_address(public_key)
    wallet[name] = {"address": address, "private_key": private_key}
    save_wallet(wallet)

    adding(faucet_transaction(address), miner)
    return address

def balance(address, miner):
    utxo = get_utxo(load(miner)["blocks"])
    return sum(output["amount"] for output in utxo.values()
               if output["address"] == address)