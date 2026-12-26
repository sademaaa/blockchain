import json

from rsa import generate_keys

wallet_file = "wallet.json"


def use_wallet(filename):
    global wallet_file
    wallet_file = filename


def load_wallet():
    try:
        with open(wallet_file, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


def save_wallet(wallet):
    with open(wallet_file, "w") as file:
        json.dump(wallet, file, indent=4)


def make_address(public_key):
    e, n = public_key
    return f"{e:x}:{n:x}"


def read_address(address):
    e, n = address.split(":")
    return int(e, 16), int(n, 16)


def new_account(name):
    wallet = load_wallet()
    if name in wallet:
        return wallet[name]["address"]
    public_key, private_key = generate_keys()
    address = make_address(public_key)
    wallet[name] = {"address": address, "private_key": private_key}
    save_wallet(wallet)
    return address


def find_private_key(address):
    for account in load_wallet().values():
        if account["address"] == address:
            return account["private_key"]
    return None