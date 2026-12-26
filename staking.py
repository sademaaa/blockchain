from hash_func import hash
from signature import sign
from accounts import find_private_key
from blockchain import load, save, block_artificial_suggested
from transactions import (get_utxo, get_names, check_records, reward_transaction, to_record)


def get_stakes(utxo):
    stakes = {}
    for output in utxo.values():
        if output["locked"]:
            address = output["address"]
            stakes[address] = stakes.get(address, 0) + output["amount"]
    return stakes


def choose_validator(stakes, prev_hash, number):
    total = sum(stakes.values())
    if total == 0:
        raise ValueError("there are no locked coins, nobody can create a block")
    point = int(hash(prev_hash + str(number)), 16) % total
    for address in sorted(stakes):
        if point < stakes[address]:
            return address
        point -= stakes[address]


def next_validator(data):
    last = data["blocks"][-1]
    stakes = get_stakes(get_utxo(data["blocks"]))
    return choose_validator(stakes, last["hash"], last["header"]["number"] + 1)


def create_block(user):
    data = load(user)
    blocks = data["blocks"]
    number = blocks[-1]["header"]["number"] + 1
    names = get_names(blocks)

    validator = next_validator(data)
    private_key = find_private_key(validator)
    if private_key is None:
        raise ValueError(f"this wallet has no key, it is the turn of {names[validator]}")


    good, errors = check_records(data["pending_records"], get_utxo(blocks), names)
    for error in errors:
        print("Rejected:", error)

    records = [to_record(reward_transaction(validator, number))] + good
    block = block_artificial_suggested(number, records, blocks[-1]["hash"], validator)
    block["header"]["signature"] = sign(block["hash"], private_key)

    blocks.append(block)
    data["pending_records"].clear()
    save(data)
    return block


def show_validators(data):
    names = get_names(data["blocks"])
    stakes = get_stakes(get_utxo(data["blocks"]))
    total = sum(stakes.values())
    if total == 0:
        print("There are no validators")
        return
    for address, stake in stakes.items():
        print(f"{names[address]} - stake: {stake} ({stake / total:.0%})")
    print("Next block:", names[next_validator(data)])