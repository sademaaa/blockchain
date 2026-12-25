import json
from merkle import merkle_proof, verify_proof
from blockchain import load, save
from mining import mining
from verification import verify
from signature import verify as verify_signature
from wallet import create_account, load_wallet, balance

def auto_proof_artificial(data):
    num = int(input("Enter block number: "))
    if num < 0 or num >= len(data["blocks"]):
        print("Block not found")
        return
    block = data["blocks"][num]
    records = block["records"]
    for i in range(len(records)):
        print(i, records[i])
    index = int(input("Please choose a record: "))
    if index < 0 or index>= len(records):
        print(("Invalid record index"))
        return
    proof = merkle_proof(records, index)
    root = block["header"]["merkle_root"]
    print("Merkle proof: ", proof)
    print("Valid: ", verify_proof(records[index], proof,root))

miner = input("Miner's name: ")



while True:
    data = load(miner)
    print("\n=== My Blockchain ===")
    print("Author: Adema | Interface: automatic")
    print(f"Miner: {miner} | File: data.json | Blocks: {len(data['blocks'])}")

    print("\n1) Add a record")
    print("2) Show waiting records")
    print("3) Mine")
    print("4) Verify")
    print("5) Show blocks and block details")
    print("6) Check a record with a Merkle proof")
    print("7) Create an account")
    print("8) Show accounts and balances")
    print("0) Exit")

    choice = input("Choose an option: ")

    data = load(miner)

    if choice == "1":
        record = input("Enter record: ")
        data["pending_records"].append(record)
        save(data)
        print("Record was added")

    elif choice == "2":
        for record in data["pending_records"]:
            print(record)
    elif choice == "3":
        mining(miner)
    elif choice == "4":
        verify(miner)
    elif choice == "5":
        print(json.dumps(data["blocks"], indent=4))
    elif choice == "6":
        auto_proof_artificial(data)
    elif choice == "7":
        name = input("Account name: ")
        try:
            print("Address:", create_account(name, miner))
            print("100 coins will arrive after mining")
        except ValueError as error:
            print(error)
    elif choice == "8":
        for name, account in load_wallet().items():
            print(name, "-", balance(account["address"], miner), "coins")
            print("Address:", account["address"])
    elif choice == "0":
        break
    else:
        print("Please choose correct option")
