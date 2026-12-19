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

if __name__ == "__main__":
    records = ["Adema received 1000 tenge",
               "Adema got 100 points",
               "Adema is Seifullina",
               "Adema studies in AITU"]

    for record in records:
        print(record, "is", hash(record))

    print(merkle(records))