import json
import time

from hash_func import hash
from merkle import merkle

def block_artificial_suggested(number, records, prev_hash, miner):
    header = {
        "number": number,
        "time": time.time(),
        "previous_hash": prev_hash,
        "merkle_root": merkle(records),
        "miner": miner,
        "nonce" : 0
    }
    block = {
        "header": header,
        "records": records,
        "hash": hash(json.dumps(header, sort_keys=True))
    }
    return block

def genesis(miner):
    return block_artificial_suggested(
        0,
        ["hiii"],
        None,
        miner
    )

def save(data):
    with open("data.json", "w") as file:
        json.dump(data, file, indent=4)

def load(miner):
    try:
        with open("data.json", "r") as file:
            return json.load(file)

    except FileNotFoundError: #suggested
        data = {
            "blocks": [genesis(miner)],
            "pending_records": []
        }
        save(data)
        return data

def adding(record, miner):
    data = load(miner)
    data["pending_records"].append(record)
    save(data)


if __name__ == "__main__":
    adding("Adema received 1000 tenge", "Adema")

    print(json.dumps(load("Adema"), indent=4))