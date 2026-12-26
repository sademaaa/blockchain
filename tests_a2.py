import os
import tempfile

from rsa import generate_keys, mod_inverse, encrypt_int, decrypt_int, encrypt, decrypt
from signature import sign, verify as verify_signature
from accounts import load_wallet, save_wallet
from blockchain import load, save, header_hash
from staking import create_block, get_stakes, choose_validator
from verification import verify
from transactions import make_output, make_transaction, get_utxo
from wallet import create_account, balance, send, submit
from attacks import show_attacks
from explorer import history, find_transaction


# check task 1

d = mod_inverse(17, 60 * 52)

assert d == 2753
assert encrypt_int(65, (17, 3233)) == 2790
assert decrypt_int(2790, (d, 3233)) == 65

public_key, private_key = generate_keys()
other_public, other_private = generate_keys()

assert public_key != other_public
assert public_key[1].bit_length() >= 512

message = "Adema sent Bob 5 tenge"

assert decrypt(encrypt(message, public_key), private_key) == message

print("RSA works")


# check task 2

signature = sign(message, private_key)

assert verify_signature(message, signature, public_key)
assert not verify_signature("Adema sent Bob 500 tenge", signature, public_key)
assert not verify_signature(message, signature + 1, public_key)
assert not verify_signature(message, signature, other_public)

print("Signature works")


# check tasks 3, 4 and 5

def rejected(reason, function, *args):
    try:
        function(*args)

    except ValueError as error:
        assert reason in str(error), error
        print("Rejected:", error)
        return

    raise AssertionError("Transaction was not rejected: " + reason)


def coin(address, locked=False):
    for reference, output in get_utxo(load("Adema")["blocks"]).items():
        if output["address"] == address and output["locked"] == locked:
            return reference

    raise AssertionError("Coin not found")


old_path = os.getcwd()

with tempfile.TemporaryDirectory() as folder:
    os.chdir(folder)

    try:

        # check task 3

        alice = create_account("Alice", "Adema")
        bob = create_account("Bob", "Adema")

        assert balance(alice, "Adema") == 0

        create_block("Adema")

        assert balance(alice, "Adema") == 100
        assert balance(bob, "Adema") == 100

        print("Wallet works")


        # check task 4

        alice_key = load_wallet()["Alice"]["private_key"]
        bob_key = load_wallet()["Bob"]["private_key"]

        def attempt(kind, references, outputs, key=alice_key):
            transaction = make_transaction(
                kind, references, outputs, kind, key
            )

            submit(transaction, alice, "Adema")

        first = coin(alice)


        # rule 1: input does not exist

        rejected(
            "does not exist", attempt, "transfer",
            [("abc", 0)], [make_output(bob, 100)]
        )


        # rule 2: duplicate input

        rejected(
            "twice", attempt, "transfer",
            [first, first], [make_output(bob, 200)]
        )


        # rule 3: spending another user's output

        rejected(
            "belong", attempt, "transfer",
            [coin(bob)], [make_output(alice, 100)]
        )


        # rule 4: invalid signature

        rejected(
            "signature", attempt, "transfer",
            [first], [make_output(bob, 100)], bob_key
        )

        changed = make_transaction(
            "transfer", [first],
            [make_output(bob, 100)], "Transfer", alice_key
        )

        changed["outputs"][0]["address"] = alice

        rejected(
            "transaction id", submit, changed, alice, "Adema"
        )


        # rule 5: invalid amount

        for amount in (0, -5, 1.5):
            rejected(
                "whole number", attempt, "transfer",
                [first], [make_output(bob, amount)]
            )


        # rule 6: input and output amounts

        rejected(
            "sum of inputs", attempt, "transfer",
            [first], [make_output(bob, 30)]
        )


        # only the program can create faucet transactions

        rejected(
            "user cannot", attempt, "faucet",
            [], [make_output(alice, 100)]
        )

        assert load("Adema")["pending_records"] == []


        # transfer 30 coins to Bob

        send("transfer", "Alice", "Bob", 30, "Transfer", "Adema")


        # rule 2: duplicate pending transaction

        rejected(
            "waiting", attempt, "transfer",
            [first], [make_output(bob, 100)]
        )

        create_block("Adema")

        assert balance(alice, "Adema") == 70
        assert balance(bob, "Adema") == 130


        # rule 1: already spent output

        rejected(
            "already spent", attempt, "transfer",
            [first], [make_output(bob, 100)]
        )


        # rule 8: invalid unstake

        rejected(
            "no locked coins", send,
            "unstake", "Adema", None, 50, "Unstake", "Adema"
        )


        # rule 7: stake and locked outputs

        send("stake", "Alice", None, 50, "Stake", "Adema")

        create_block("Adema")

        assert balance(alice, "Adema") == 20
        assert balance(alice, "Adema", locked=True) == 50

        locked = coin(alice, locked=True)

        rejected(
            "locked output", attempt, "transfer",
            [locked], [make_output(bob, 50)]
        )

        rejected(
            "locked output", attempt, "stake",
            [locked], [make_output(alice, 50, True)]
        )


        # unstake 20 coins

        send("unstake", "Alice", None, 20, "Unstake", "Adema")

        create_block("Adema")

        last_block = load("Adema")["blocks"][-1]

        reward = 10 if last_block["header"]["validator"] == alice else 0

        assert balance(alice, "Adema") == 40 + reward
        assert balance(alice, "Adema", locked=True) == 30

        assert verify("Adema")

        print("Transactions work")


        # check task 5

        stakes = {"A": 50, "B": 30, "C": 20}

        validator1 = choose_validator(stakes, "abc", 1)
        validator2 = choose_validator(stakes, "abc", 1)

        assert validator1 == validator2
        assert validator1 in stakes


        # check stakes

        data = load("Adema")

        stakes = get_stakes(get_utxo(data["blocks"]))

        adema = load_wallet()["Adema"]["address"]

        assert stakes == {adema: 50, alice: 30}


        # check first block

        first_block = data["blocks"][1]

        assert first_block["header"]["validator"] == adema
        assert '"type": "reward"' in first_block["records"][0]


        # check block hash and signature

        last = data["blocks"][-1]

        assert last["hash"] == header_hash(last["header"])

        last["header"]["signature"] += 1

        assert last["hash"] == header_hash(last["header"])

        save(data)

        assert not verify("Adema")


        # restore original signature

        last["header"]["signature"] -= 1

        save(data)

        assert verify("Adema")


        # check wrong validator

        original_validator = last["header"]["validator"]
        original_hash = last["hash"]
        original_signature = last["header"]["signature"]

        last["header"]["validator"] = bob
        last["hash"] = header_hash(last["header"])
        last["header"]["signature"] = sign(last["hash"], bob_key)

        save(data)

        assert not verify("Adema")


        # restore original block

        last["header"]["validator"] = original_validator
        last["hash"] = original_hash
        last["header"]["signature"] = original_signature

        save(data)

        assert verify("Adema")


        # check task 6: total number of coins

        total = sum(
            output["amount"]
            for output in get_utxo(data["blocks"]).values()
        )

        assert total == 50 + 100 * 2 + 10 * (len(data["blocks"]) - 1)


        # check task 6: detect all four attacks

        results = show_attacks("attacks")

        assert "merkle root" in results["changed_amount"]
        assert "already spent" in results["double_spend"]
        assert "wrong signature" in results["forged_signature"]
        assert "wrong validator" in results["wrong_validator"]

        assert verify("Adema")

        print("Full verification works")


        # check task 7: account history and transaction search

        rows = history(data, alice)

        assert (1, "faucet", "-", 100) in rows
        assert (2, "transfer", "to Bob", -30) in rows
        assert (3, "stake", "to locked", -50) in rows
        assert (4, "unstake", "from locked", 20) in rows

        assert (2, "transfer", "from Alice", 30) in history(data, bob)


        # check available balance

        assert sum(row[3] for row in rows) == balance(alice, "Adema")


        # check pending transaction

        txid = send("transfer", "Alice", "Bob", 5, "Transfer", "Adema")

        assert find_transaction(load("Adema"), txid)[0] is None


        # check confirmed transaction

        create_block("Adema")

        assert find_transaction(load("Adema"), txid)[0] == 5


        # check nonexistent transaction

        rejected(
            "not found", find_transaction,
            load("Adema"), "abc123xyz"
        )

        print("Explorer works")


        # check wallet without validator key

        save_wallet({})

        rejected(
            "it is the turn of", create_block, "Adema"
        )

        print("Proof of Stake works")

    finally:
        os.chdir(old_path)


print("Tests passed")