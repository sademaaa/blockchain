import json
from blockchain import load, save
from mining import mining
from verification import verify

miner = input("Miner's name: ")

while True:
    print("\n1) Add record")
    print("2) Show pending records")
    print("3) Show blockchain")
    print("4) Mine")
    print("5) Verification")
    print("6) Exit")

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
        print(json.dumps(data["blocks"], indent=4))
    elif choice == "4":
        mining(miner)
    elif choice == "5":
        verify(miner)
    elif choice == "6":
        break
    else:
        print("Please choose correct option")
