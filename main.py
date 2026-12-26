import json
from merkle import merkle_proof, verify_proof
from blockchain import load, save
from staking import create_block, show_validators
from verification import verify
from accounts import load_wallet, use_wallet
from wallet import create_account, balance, send
from transactions import read_transaction, get_names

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

def new_transaction(kind):
    name = input("Your account: ")
    receiver = input("Receiver (name or address): ") if kind == "transfer" else None
    try:
        amount = int(input("Amount: "))
    except ValueError:
        print("Rejected: amount must be a positive whole number")
        return
    note = input("Note: ") or "machine-made"
    try:
        print("Added to the waiting list:", send(kind, name, receiver, amount, note, user))
    except ValueError as error:
        print("Rejected:", error)

def new_block():
    try:
        block = create_block(user)
    except ValueError as error:
        print("Block was not created:", error)
        return
    header = block["header"]
    names = get_names(load(user)["blocks"])
    print("Block number: ", header["number"])
    print("Validator: ", names[header["validator"]])
    print("Number of records: ", len(block["records"]))
    print("Merkle root: ", header["merkle_root"])
    print("Block hash: ", block["hash"])

user = input("Your name: ")
use_wallet(input("Wallet file (Enter = wallet.json): ") or "wallet.json")



while True:
    data = load(user)
    print("\n=== My Blockchain ===")
    print("Author: Adema | Interface: automatic")
    print(f"User: {user} | File: data.json | Blocks: {len(data['blocks'])}")

    print("\n1) Add a record")
    print("2) Show waiting records")
    print("3) Create block")
    print("4) Verify")
    print("5) Show blocks and block details")
    print("6) Check a record with a Merkle proof")
    print("7) Create an account")
    print("8) Show accounts and balances")
    print("9) Transfer")
    print("10) Stake")
    print("11) Unstake")
    print("12) Show validators")
    print("0) Exit")

    choice = input("Choose an option: ")

    data = load(user)

    if choice == "1":
        record = input("Enter record: ")
        if read_transaction(record) is not None:
            print("Rejected: use the menu to create transactions")
        else:
            data["pending_records"].append(record)
            save(data)
            print("Record was added")

    elif choice == "2":
        for record in data["pending_records"]:
            print(record)
    elif choice == "3":
        new_block()
    elif choice == "4":
        verify(user)
    elif choice == "5":
        print(json.dumps(data["blocks"], indent=4))
    elif choice == "6":
        auto_proof_artificial(data)
    elif choice == "7":
        name = input("Account name: ")
        try:
            print("Address:", create_account(name, user))
            print("100 coins will arrive with the next block")
        except ValueError as error:
            print(error)
    elif choice == "8":
        for name, account in load_wallet().items():
            address = account["address"]
            print(name, "- free:", balance(address, user), "locked:", balance(address, user, locked=True))
            print("Address:", account["address"])
    elif choice == "9":
        new_transaction("transfer")
    elif choice == "10":
        new_transaction("stake")
    elif choice == "11":
        new_transaction("unstake")
    elif choice == "12":
        show_validators(data)
    elif choice == "0":
        break
    else:
        print("Please choose correct option")