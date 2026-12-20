import json
from hash_func import hash
from blockchain import load, save, block_artificial_suggested

def mining(miner):
    data = load(miner)
    records = [f"reward - {miner}: 50"]
    records += data["pending_records"]

    prev_block = data["blocks"][-1]
    num = prev_block["header"]["number"] + 1

    block = block_artificial_suggested(
        num,
        records,
        prev_block["hash"],
        miner
    )

    while not block["hash"].startswith("00"):
        block["header"]["nonce"] += 1
        block["hash"] = hash(json.dumps(block["header"], sort_keys=True))

    data["blocks"].append(block)
    data["pending_records"].clear()

    save(data)

    print("Block number: ", num)
    print("Number of records: ", len(records))
    print("Merkle root: ", block["header"]["merkle_root"])
    print("Nonce: ", block["header"]["nonce"])
    print("Block hash: ", block["hash"])