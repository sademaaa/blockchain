from accounts import load_wallet, new_account
from blockchain import load, save, adding
from transactions import (make_output, make_transaction, to_record, faucet_transaction,
                          get_utxo, get_names, read_transactions, add_name,
                          used_references, check_transaction)


def all_names(data):
    """Names from the blocks and from the waiting list."""
    names = get_names(data["blocks"])
    for transaction in read_transactions(data["pending_records"]):
        add_name(names, transaction)
    return names


def create_account(name, user):
    if not name:
        raise ValueError("name is empty")
    if name in load_wallet() or name in all_names(load(user)).values():
        raise ValueError("account already exists")
    address = new_account(name)

    # faucet waits for the next block like any other transaction
    adding(to_record(faucet_transaction(address, name)), user)
    return address


def balance(address, user, locked=False):
    """Free coins, or locked coins if locked=True."""
    utxo = get_utxo(load(user)["blocks"])
    return sum(output["amount"] for output in utxo.values()
               if output["address"] == address and output["locked"] == locked)


def find_address(receiver, data):
    """The receiver can be an account name or an address."""
    for address, name in all_names(data).items():
        if receiver in (name, address):
            return address
    raise ValueError("unknown receiver")


def choose_outputs(address, amount, locked, data):
    """Collect unspent outputs until there are enough coins."""
    waiting = used_references(read_transactions(data["pending_records"]))
    references = []
    total = 0
    for reference, output in get_utxo(data["blocks"]).items():
        if total >= amount:
            break
        if (output["address"] == address and output["locked"] == locked
                and reference not in waiting):
            references.append(reference)
            total += output["amount"]
    if total < amount:
        raise ValueError(f"not enough coins: available {total}, needed {amount}")
    return references, total


def submit(transaction, sender, user):
    """Check the transaction and only then add it to the waiting list."""
    data = load(user)
    waiting = read_transactions(data["pending_records"])
    check_transaction(transaction, sender, get_utxo(data["blocks"]), waiting)
    data["pending_records"].append(to_record(transaction))
    save(data)


def send(kind, name, receiver, amount, note, user):
    """kind is transfer, stake or unstake."""
    wallet = load_wallet()
    if name not in wallet:
        raise ValueError("account is not in the wallet")
    if amount <= 0:
        raise ValueError("amount must be a positive whole number")
    sender = wallet[name]["address"]
    data = load(user)

    # stake and unstake keep the coins at the same address
    target = find_address(receiver, data) if kind == "transfer" else sender

    # only unstake spends locked coins
    spend_locked = kind == "unstake"
    references, total = choose_outputs(sender, amount, spend_locked, data)

    outputs = [make_output(target, amount, locked=(kind == "stake"))]
    if total > amount:
        outputs.append(make_output(sender, total - amount, locked=spend_locked))  # change

    transaction = make_transaction(kind, references, outputs, note, wallet[name]["private_key"])
    submit(transaction, sender, user)
    return transaction["id"]