import json
import time

from hash_func import hash
from merkle import merkle
from accounts import new_account
from transactions import genesis_transaction, to_record

def header_hash(header):
    unsigned = {key: value for key, value in header.items() if key != "signature"}
    return hash(json.dumps(unsigned, sort_keys=True))

def block_artificial_suggested(number, records, prev_hash, validator):
    header = {
        "number": number,
        "time": time.time(),
        "previous_hash": prev_hash,
        "merkle_root": merkle(records),
        "validator": validator
    }
    block = {
        "header": header,
        "records": records,
        "hash": header_hash(header)
    }
    return block

def genesis(name):
    address = new_account(name)
    return block_artificial_suggested(
        0,
        [to_record(genesis_transaction(address, name))],
        None,
        None
    )

def save(data):
    with open("data.json", "w") as file:
        json.dump(data, file, indent=4)

def load(name):
    try:
        with open("data.json", "r") as file:
            return json.load(file)

    except FileNotFoundError: #suggested
        data = {
            "blocks": [genesis(name)],
            "pending_records": []
        }
        save(data)
        return data

def adding(record, name):
    data = load(name)
    data["pending_records"].append(record)
    save(data)