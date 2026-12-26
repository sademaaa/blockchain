import os
import tempfile

from accounts import load_wallet
from staking import create_block
from verification import verify
from wallet import create_account, send

BLOCKS = 100
STAKES = {"Alice": 50, "Bob": 30, "Carol": 20}


old_path = os.getcwd()
with tempfile.TemporaryDirectory() as folder:
    os.chdir(folder)
    try:
        create_account("Bob", "Alice")
        create_account("Carol", "Alice")
        create_block("Alice")
        send("stake", "Bob", None, 30, "", "Alice")
        send("stake", "Carol", None, 20, "", "Alice")
        create_block("Alice")


        names = {account["address"]: name for name, account in load_wallet().items()}
        count = {name: 0 for name in STAKES}
        for i in range(BLOCKS):
            block = create_block("Alice")
            count[names[block["header"]["validator"]]] += 1

        print("Blocks:", BLOCKS)
        print("Validator | Stake | Blocks | Share of blocks")
        for name, stake in STAKES.items():
            print(f"{name:9} | {stake:4}% | {count[name]:6} | {count[name] / BLOCKS:.1%}")
        verify("Alice")
    finally:
        os.chdir(old_path)