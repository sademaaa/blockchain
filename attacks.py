import json
import os
import shutil
import tempfile

from accounts import load_wallet
from blockchain import header_hash
from merkle import merkle
from signature import sign
from staking import create_block
from transactions import make_output, make_transaction, read_transaction, to_record
from verification import find_error
from wallet import create_account, send


def build_chain():
    create_account("Bob", "Alice")
    create_account("Carol", "Alice")

    create_block("Alice")

    send("stake", "Bob", None, 40, "Stake", "Alice")

    create_block("Alice")

    send("transfer", "Bob", "Carol", 30, "Transfer", "Alice")

    create_block("Alice")
    create_block("Alice")


def private_key_of(address):
    for account in load_wallet().values():
        if account["address"] == address:
            return account["private_key"]

    raise ValueError("Private key not found")


def rebuild(block, validator=None):
    header = block["header"]

    if validator is not None:
        header["validator"] = validator

    header["merkle_root"] = merkle(block["records"])

    block["hash"] = header_hash(header)

    header["signature"] = sign(
        block["hash"],
        private_key_of(header["validator"])
    )


# Attack 1: Changed transaction amount

def changed_amount(blocks):
    transaction = read_transaction(blocks[3]["records"][1])

    transaction["outputs"][0]["amount"] = 60

    blocks[3]["records"][1] = to_record(transaction)


# Attack 2: Double spending

def double_spend(blocks):
    wallet = load_wallet()

    old = read_transaction(blocks[3]["records"][1])

    references = [
        (item["txid"], item["index"])
        for item in old["inputs"]
    ]

    amount = sum(
        output["amount"]
        for output in old["outputs"]
    )

    transaction = make_transaction(
        "transfer",
        references,
        [make_output(wallet["Alice"]["address"], amount)],
        "Transfer",
        wallet["Bob"]["private_key"]
    )

    blocks[-1]["records"].append(to_record(transaction))

    rebuild(blocks[-1])


# Attack 3: Forged signature

def forged_signature(blocks):
    wallet = load_wallet()

    old = read_transaction(blocks[3]["records"][1])

    change = old["outputs"][1]

    transaction = make_transaction(
        "transfer",
        [(old["id"], 1)],
        [make_output(wallet["Carol"]["address"], change["amount"])],
        "Transfer",
        wallet["Carol"]["private_key"]
    )

    blocks[-1]["records"].append(to_record(transaction))

    rebuild(blocks[-1])


# Attack 4: Wrong validator

def wrong_validator(blocks):
    wallet = load_wallet()

    rebuild(blocks[-1], wallet["Carol"]["address"])


ATTACKS = [
    changed_amount,
    double_spend,
    forged_signature,
    wrong_validator
]


def show_attacks(folder):
    folder = os.path.abspath(folder)

    os.makedirs(folder, exist_ok=True)

    results = {}

    old_path = os.getcwd()

    with tempfile.TemporaryDirectory() as temp:
        os.chdir(temp)

        try:
            build_chain()

            with open("data.json", "r", encoding="utf-8") as file:
                data = json.load(file)

            original_error = find_error(data["blocks"])

            if original_error:
                raise ValueError(
                    "Original chain is invalid: " + str(original_error)
                )

            print("Original chain: verified")

            for attack in ATTACKS:
                filename = os.path.join(
                    folder,
                    attack.__name__ + ".json"
                )

                shutil.copy("data.json", filename)

                with open(filename, "r", encoding="utf-8") as file:
                    data = json.load(file)

                attack(data["blocks"])

                with open(filename, "w", encoding="utf-8") as file:
                    json.dump(data, file, indent=4)

                with open(filename, "r", encoding="utf-8") as file:
                    modified_data = json.load(file)

                error = find_error(modified_data["blocks"])

                results[attack.__name__] = error

                if error:
                    print(f"{attack.__name__}: {error}")
                else:
                    print(f"{attack.__name__}: Attack was not detected")

        finally:
            os.chdir(old_path)

    return results


if __name__ == "__main__":
    show_attacks("attacks")