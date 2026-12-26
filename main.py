from merkle import merkle_proof, verify_proof
from blockchain import load, save
from staking import create_block
from verification import verify
from accounts import use_wallet
from wallet import create_account, send
from transactions import read_transaction
from explorer import (show_waiting, show_block, show_transaction, show_accounts,
                      show_account, show_validators, short)

LAST_LINE = "View: own work"

def read_number(text, reason="please enter a whole number"):
    try:
        return int(input(text))
    except ValueError:
        raise ValueError(reason)

def auto_proof_artificial(data):
    num = read_number("Enter block number: ")
    if num < 0 or num >= len(data["blocks"]):
        print("Block not found")
        return
    block = data["blocks"][num]
    records = block["records"]
    for i in range(len(records)):
        print(i, records[i])
    index = read_number("Please choose a record: ")
    if index < 0 or index>= len(records):
        print(("Invalid record index"))
        return
    proof = merkle_proof(records, index)
    root = block["header"]["merkle_root"]
    print("Merkle proof: ", proof)
    print("Valid: ", verify_proof(records[index], proof,root))

def add_record(data):
    record = input("Enter record: ")
    if read_transaction(record) is not None:
        raise ValueError("use the menu to create transactions")
    data["pending_records"].append(record)
    save(data)
    print("Record was added")

def new_account():
    address = create_account(input("Account name: "), user)
    print("Account was created:", short(address))
    print("Address:", address)
    print("100 coins will arrive with the next block")

def new_transaction(kind):
    name = input("Your account: ")
    receiver = input("Receiver (name or address): ") if kind == "transfer" else None
    amount = read_number("Amount: ", "amount must be a positive whole number")
    note = input("Note: ")
    print("Added to the waiting list:", send(kind, name, receiver, amount, note, user))

def new_block():
    block = create_block(user)
    show_block(load(user), block["header"]["number"])

def show_menu(data):
    print("\n=== My Blockchain ===")
    print("Author: Adema | Interface: automatic")
    print(f"User: {user} | File: data.json | Blocks: {len(data['blocks'])}")

    print("\n1) Add a record")
    print("2) Show waiting records")
    print("3) Create block")
    print("4) Verify")
    print("5) Show a block")
    print("6) Check a record with a Merkle proof")
    print("7) Create an account")
    print("8) Show accounts and balances")
    print("9) Send coins")
    print("10) Stake")
    print("11) Unstake")
    print("12) Show validators")
    print("13) Show transactions of one account")
    print("14) Find a transaction by ID")
    print("0) Exit")
    print("\nChoose an option and press Enter")
    print(LAST_LINE)

def run(choice, data):
    if choice == "1":
        add_record(data)
    elif choice == "2":
        show_waiting(data)
    elif choice == "3":
        new_block()
    elif choice == "4":
        verify(user)
    elif choice == "5":
        show_block(data, read_number(f"Block number (0-{len(data['blocks']) - 1}): "))
    elif choice == "6":
        auto_proof_artificial(data)
    elif choice == "7":
        new_account()
    elif choice == "8":
        show_accounts(data)
    elif choice == "9":
        new_transaction("transfer")
    elif choice == "10":
        new_transaction("stake")
    elif choice == "11":
        new_transaction("unstake")
    elif choice == "12":
        show_validators(data)
    elif choice == "13":
        show_account(data, input("Account name or address: "))
    elif choice == "14":
        show_transaction(data, input("Transaction ID: ").strip())
    elif choice == "0":
        print("Goodbye")
    else:
        print("Please choose correct option")

user = input("Your name: ")
use_wallet(input("Wallet file (Enter = wallet.json): ") or "wallet.json")

while True:
    show_menu(load(user))
    choice = input().strip()
    print()

    try:
        run(choice, load(user))
    except ValueError as error:
        print("Rejected:", error)

    # the last line of every screen
    print(LAST_LINE)
    if choice == "0":
        break
    input()  # press Enter to return to the menu