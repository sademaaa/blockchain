from hash_func import hash

def merkle(records):
    if len(records) == 0:
        raise ValueError("There is no record")

    hashes = []

    for record in records:
        hashes.append(hash.record)
    while len(hashes) > 1:
        if len(hashes) % 2 !=0:
            hashes.append(hashes[-1])

        new_hashes = []

        for i in range(0, len(hashes), 2):
            new_hashes.append(hash(hashes[i] + hashes[i+1]))

        hashes = new_hashes
    return hashes[0]
