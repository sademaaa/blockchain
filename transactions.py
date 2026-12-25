import json
import time

from hash_func import hash

def faucet_transaction(address):
    transaction = {
        "type": "faucet",
        "time": time.time(),
        "inputs": [],
        "outputs": [{"address": address, "amount": 100}]
    }
    return json.dumps(transaction, sort_keys=True)

def read_transaction(record):
    try:
        transaction = json.loads(record)
    except ValueError:
        return None
    if isinstance(transaction, dict) and "inputs" in transaction and "output" in transaction:
        return transaction
    return None

def get_utxo(blocks):
    utxo = {}
    for block in blocks:
        for record in block["records"]:
            transaction = read_transaction(record)
            if transaction is None:
                continue
            for item in transaction["inputs"]:
                utxo.pop((item["txid"], item["index"]), None)
            txid = hash(record)
            for index, output in enumerate(transaction["outputs"]):
                utxo[(txid, index)] = output
    return utxo