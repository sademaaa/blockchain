import json
import time

from hash_func import hash
from signature import sign, verify
from accounts import read_address

USER_TYPES = ["transfer", "stake", "unstake"]
FAUCET = 100
REWARD = 10
GENESIS_STAKE = 50


def make_output(address, amount, locked=False):
    return {"address": address, "amount": amount, "locked": locked}


def signed_text(transaction):
    """All fields except the id and the signatures."""
    body = {
        "type": transaction["type"],
        "inputs": [[item["txid"], item["index"]] for item in transaction["inputs"]],
        "outputs": transaction["outputs"],
        "note": transaction["note"],
        "timestamp": transaction["timestamp"]
    }
    return json.dumps(body, sort_keys=True)


def make_transaction(kind, references, outputs, note, private_key=None):
    """references is a list of (transaction id, output number)."""
    transaction = {
        "type": kind,
        "inputs": [{"txid": txid, "index": index} for txid, index in references],
        "outputs": outputs,
        "note": note,
        "timestamp": time.time()
    }
    text = signed_text(transaction)
    transaction["id"] = hash(text)

    if references:
        signature = sign(text, private_key)
        for item in transaction["inputs"]:
            item["signature"] = signature
    return transaction


def to_record(transaction):
    return json.dumps(transaction, sort_keys=True)


# These three are created only by the program.
# The note of faucet and genesis keeps the account name.
def faucet_transaction(address, name):
    return make_transaction("faucet", [], [make_output(address, FAUCET)], name)


def genesis_transaction(address, name):
    return make_transaction("genesis", [], [make_output(address, GENESIS_STAKE, True)], name)


def reward_transaction(address, number):
    return make_transaction("reward", [], [make_output(address, REWARD)], f"block {number}")


def read_transaction(record):
    """Ordinary text records are not transactions, so return None for them."""
    try:
        transaction = json.loads(record)
    except ValueError:
        return None
    if isinstance(transaction, dict) and "id" in transaction:
        return transaction
    return None


def read_transactions(records):
    result = []
    for record in records:
        transaction = read_transaction(record)
        if transaction is not None:
            result.append(transaction)
    return result


def apply_transaction(utxo, transaction):
    """Remove the spent outputs and add the new ones."""
    for item in transaction["inputs"]:
        utxo.pop((item["txid"], item["index"]), None)
    for index, output in enumerate(transaction["outputs"]):
        utxo[(transaction["id"], index)] = output


def get_utxo(blocks):
    """UTXO set: all outputs that were created but not spent yet."""
    utxo = {}
    for block in blocks:
        for transaction in read_transactions(block["records"]):
            apply_transaction(utxo, transaction)
    return utxo


def add_name(names, transaction):
    if transaction["type"] in ("faucet", "genesis"):
        names[transaction["outputs"][0]["address"]] = transaction["note"]


def get_names(blocks):
    """Address -> account name."""
    names = {}
    for block in blocks:
        for transaction in read_transactions(block["records"]):
            add_name(names, transaction)
    return names


def used_references(waiting):
    """Outputs that are already used by waiting transactions."""
    return {(item["txid"], item["index"])
            for transaction in waiting for item in transaction["inputs"]}


def check_id(transaction):
    if transaction["id"] != hash(signed_text(transaction)):
        raise ValueError("wrong transaction id")


def check_system(transaction, kind, outputs):
    """Check a transaction created by the program."""
    check_id(transaction)
    if (transaction["type"] != kind or transaction["inputs"]
            or transaction["outputs"] != outputs):
        raise ValueError(f"wrong {kind} transaction")


def check_transaction(transaction, sender, utxo, waiting):
    """Raise ValueError with the reason if a user transaction is not valid."""
    kind = transaction["type"]
    if kind not in USER_TYPES:
        raise ValueError(f"a user cannot create a {kind} transaction")
    check_id(transaction)

    # rule 5
    for output in transaction["outputs"]:
        if type(output["amount"]) is not int or output["amount"] <= 0:
            raise ValueError("amount must be a positive whole number")
        if output["locked"] and kind == "transfer":
            raise ValueError("a transfer cannot create a locked output")

    if not transaction["inputs"]:
        raise ValueError("transaction has no inputs")

    text = signed_text(transaction)
    in_waiting = used_references(waiting)
    used = set()
    total = 0

    for item in transaction["inputs"]:
        reference = (item["txid"], item["index"])

        # rule 1
        if reference not in utxo:
            raise ValueError("input does not exist or is already spent")
        # rule 2
        if reference in used:
            raise ValueError("the same output is used twice in one transaction")
        if reference in in_waiting:
            raise ValueError("output is already used by a waiting transaction")
        used.add(reference)

        output = utxo[reference]
        if sender is None:  # when a block is checked, the first owner is the sender
            sender = output["address"]
        # rule 3
        if output["address"] != sender:
            raise ValueError("input does not belong to the sender")
        # rule 4
        if not verify(text, item["signature"], read_address(sender)):
            raise ValueError("wrong signature")
        # rule 7
        if output["locked"] and kind in ("transfer", "stake"):
            raise ValueError(f"a {kind} cannot spend a locked output")
        total += output["amount"]

    # rule 6
    if total != sum(output["amount"] for output in transaction["outputs"]):
        raise ValueError("sum of inputs is not equal to sum of outputs")

    # rule 8
    if kind == "unstake":
        after = dict(utxo)
        for other in waiting + [transaction]:
            apply_transaction(after, other)
        if not any(output["locked"] for output in after.values()):
            raise ValueError("unstake would leave no locked coins in the system")


def check_records(records, utxo, names):
    """Check the records of one block in order. Return (good records, errors)."""
    good = []
    errors = []
    waiting = []
    names = dict(names)
    for record in records:
        try:
            transaction = read_transaction(record)
            if transaction is not None:
                if transaction["type"] == "faucet":
                    address = transaction["outputs"][0]["address"]
                    if address in names:
                        raise ValueError("this account already received its coins")
                    check_system(transaction, "faucet", [make_output(address, FAUCET)])
                else:
                    check_transaction(transaction, None, utxo, waiting)
                add_name(names, transaction)
                for output in transaction["outputs"]:
                    if output["address"] not in names:
                        raise ValueError("receiver has no account")
                waiting.append(transaction)
            good.append(record)
        except (ValueError, KeyError, TypeError, IndexError) as error:
            errors.append(str(error))
    return good, errors