import json
from hash_func import hash
from merkle import merkle
from blockchain import load

def verify(miner):
    data = load(miner)
    blocks = data["blocks"]

    for i in range(len(blocks)):
        block = blocks[i]
        header = block["header"]

        if header["number"] != i:
            print("Block 0: wrong previous hash")
            return False
        if i==0:
            if header["previous_hash"] is not None:
                print("Block 0: wrong previous hash")
                return False


        else:
            if header["previous_hash"] != blocks[i-1]["hash"]:
                print("Block", i, "wrong previous hash")
        if header["merkle_root"] != merkle(block["records"]):
            print("Block", i, "wrong merkle root")
            return False

        if block["hash"] != hash(json.dumps(header, sort_keys=True)):
            print("Block", i, "wrong Proof of work")
            return False
    print("Blockchain verified")
    return True

