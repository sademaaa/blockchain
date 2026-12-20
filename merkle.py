import json

from hash_func import hash

def merkle(records):
    if len(records) == 0:
        raise ValueError("There is no record")

    hashes = []

    for record in records:
        hashes.append(hash(record))

    while len(hashes) > 1:
        if len(hashes) % 2 !=0:
            hashes.append(hashes[-1])

        new_hashes = []

        for i in range(0, len(hashes), 2):
            new_hashes.append(hash(hashes[i] + hashes[i+1]))

        hashes = new_hashes
    return hashes[0]

def merkle_proof(records, index):
    if index < 0 or index >= len(records):
        raise ValueError("Invalid record indec")
    hashes = []
    proof = []

    for record in records:
        hashes.append(hash(record))

    while len(hashes) > 1:
        if len(hashes) %2 != 0:
            hashes.append(hashes[-1])
        if index %2 == 0:
            proof.append(("right", hashes[index+1]))
        else:
            proof.append(("left", hashes[index-1]))
        new_hashes = []

        for i in range(0, len(hashes), 2):
            new_hashes.append(hash(hashes[i]+hashes[i+1]))
        hashes = new_hashes
        index = index//2
    return proof
def verify_proof(record, proof, root):
    current = hash(record)

    for side, neighbour in proof:
        if side == "left":
            current = hash(neighbour+current)
        elif side == "right":
            current = hash(current+neighbour)
        else:
            return False

    return current == root


if __name__ == "__main__":
    records = ["Adema received 1000 tenge",
               "Adema got 100 points",
               "Adema is Seifullina",
               "Adema studies in AITU"]

    for record in records:
        print(record, "is", hash(record))

    root = merkle(records)
    proof = merkle_proof(records, 0)

    print(root)
    print(proof)
    print(verify_proof(records[0], proof, root))
