from datetime import datetime

from staking import get_stakes, next_validator
from transactions import get_utxo, read_transaction, read_transactions
from wallet import all_names


def short(address):
    """First and last 4 symbols of the key, for example 3f9a...c21e."""
    key = address.split(":")[-1]
    return key[:4] + "..." + key[-4:]


def show_time(timestamp):
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")


def account_name(address, names):
    return names.get(address, "unknown") + " (" + short(address) + ")"


def all_transactions(data):
    """List of (block number, transaction). The number is None for waiting ones."""
    result = []
    for block in data["blocks"]:
        for transaction in read_transactions(block["records"]):
            result.append((block["header"]["number"], transaction))
    for transaction in read_transactions(data["pending_records"]):
        result.append((None, transaction))
    return result


def all_outputs(data):
    """Every output that ever existed, spent or not."""
    outputs = {}
    for number, transaction in all_transactions(data):
        for index, output in enumerate(transaction["outputs"]):
            outputs[(transaction["id"], index)] = output
    return outputs


def find_transaction(data, text):
    """Search by the full ID or by its beginning."""
    if not text:
        raise ValueError("transaction ID is empty")
    found = [item for item in all_transactions(data) if item[1]["id"].startswith(text)]
    if not found:
        raise ValueError("transaction not found")
    if len(found) > 1:
        raise ValueError("several transactions start like this, enter more symbols")
    return found[0]


def find_account(data, text):
    """Search by name or address."""
    for address, name in all_names(data).items():
        if text in (name, address):
            return address
    raise ValueError("account not found")


def history(data, address):
    """Rows (block number, type, from / to, amount) for one account."""
    names = all_names(data)
    outputs = all_outputs(data)
    rows = []

    for number, transaction in all_transactions(data):
        kind = transaction["type"]
        owner = None  # who spends the inputs
        if transaction["inputs"]:
            first = transaction["inputs"][0]
            owner = outputs[(first["txid"], first["index"])]["address"]

        received = [output for output in transaction["outputs"] if output["address"] == address]
        others = [output for output in transaction["outputs"] if output["address"] != owner]
        if owner != address and not received:
            continue

        if kind == "genesis":
            row = "locked", received[0]["amount"]
        elif kind in ("faucet", "reward"):
            row = "-", received[0]["amount"]
        elif kind == "stake":
            row = "to locked", -sum(o["amount"] for o in received if o["locked"])
        elif kind == "unstake":
            row = "from locked", sum(o["amount"] for o in received if not o["locked"])
        elif owner != address:
            row = "from " + names[owner], sum(o["amount"] for o in received)
        elif others:
            row = "to " + names[others[0]["address"]], -sum(o["amount"] for o in others)
        else:
            row = "to myself", 0
        rows.append((number, kind) + row)
    return rows


def coins(data, address):
    """Return (available, locked)."""
    result = [0, 0]
    for output in get_utxo(data["blocks"]).values():
        if output["address"] == address:
            result[output["locked"]] += output["amount"]
    return tuple(result)


def show_record(record, names):
    transaction = read_transaction(record)
    if transaction is None:
        print("  text:", record)
        return
    print(f"  {transaction['type']} {transaction['id']}")
    for output in transaction["outputs"]:
        locked = " locked" if output["locked"] else ""
        print(f"      {output['amount']}{locked} -> {account_name(output['address'], names)}")


def show_waiting(data):
    if not data["pending_records"]:
        print("The waiting list is empty")
    for record in data["pending_records"]:
        show_record(record, all_names(data))


def show_block(data, number):
    if number < 0 or number >= len(data["blocks"]):
        raise ValueError("block not found")
    block = data["blocks"][number]
    header = block["header"]
    names = all_names(data)
    validator = header["validator"]

    print("Block number: ", header["number"])
    print("Time:         ", show_time(header["time"]))
    print("Hash:         ", block["hash"])
    print("Previous hash:", header["previous_hash"] or "-")
    print("Merkle root:  ", header["merkle_root"])
    print("Validator:    ", account_name(validator, names) if validator else "- (genesis)")
    print("Transactions: ", len(block["records"]))
    for record in block["records"]:
        show_record(record, names)


def show_transaction(data, text):
    number, transaction = find_transaction(data, text)
    names = all_names(data)
    outputs = all_outputs(data)

    print("ID:    ", transaction["id"])
    print("Type:  ", transaction["type"])
    print("Status:", "waiting" if number is None else "confirmed")
    print("Block: ", "-" if number is None else number)
    print("Time:  ", show_time(transaction["timestamp"]))
    print("Note:  ", transaction["note"])

    print("Inputs:")
    if not transaction["inputs"]:
        print("  no inputs")
    for item in transaction["inputs"]:
        output = outputs[(item["txid"], item["index"])]
        print(f"  {output['amount']} from {account_name(output['address'], names)}")
        print(f"      output {item['index']} of {item['txid']}")

    print("Outputs:")
    for index, output in enumerate(transaction["outputs"]):
        locked = " locked" if output["locked"] else ""
        print(f"  {index}: {output['amount']}{locked} -> {account_name(output['address'], names)}")


def show_accounts(data):
    print(f"{'Account':26}{'Available':>10}{'Locked':>10}")
    for address in all_names(data):
        available, locked = coins(data, address)
        print(f"{account_name(address, all_names(data)):26}{available:>10}{locked:>10}")


def show_account(data, text):
    address = find_account(data, text)
    available, locked = coins(data, address)
    print(f"Account: {account_name(address, all_names(data))}"
          f"     Available: {available}     Locked: {locked}\n")
    print(f"{'Block':9}{'Type':10}{'From / To':18}{'Amount':>8}")
    for number, kind, other, amount in history(data, address):
        block = "waiting" if number is None else number
        print(f"{block:<9}{kind:10}{other:18}{amount:>+8}")


def show_validators(data):
    names = all_names(data)
    stakes = get_stakes(get_utxo(data["blocks"]))
    total = sum(stakes.values())
    if total == 0:
        print("There are no validators")
        return
    for address, stake in stakes.items():
        print(f"{account_name(address, names)} - stake: {stake} ({stake / total:.0%})")
    print("Next block:", names[next_validator(data)])