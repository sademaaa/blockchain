import os
import tempfile
from pkgutil import read_code

from hash_func import hash
from merkle import merkle_proof, merkle, verify_proof
from blockchain import load, save
from mining import mining
from verification import verify

#check 1 task
assert hash("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
assert hash("abc") != hash("Abc")
print("Hashing works")

#check 2 task
records = ["A", "B", "C"]
root = merkle(records)
proof = merkle_proof(records, 2)

assert verify_proof("C", proof, root)
assert not verify_proof("D", proof,root)
assert merkle(["A"]) == hash("A")
print("Merkle works")

old_path = os.getcwd()
with tempfile.TemporaryDirectory() as folder:
    os.chdir(folder)

    try:
        mining("Adema") #check 4 task
        data = load("Adema")
        assert data["blocks"][-1]["hash"].startswith("00")
        print("Mining works")

        #check 5 task
        assert verify("Adema")

        data["blocks"][-1]["records"][0] = "Changed record"
        save(data)

        assert not verify("Adema")
        print("Verification works")

    finally:
        os.chdir(old_path)
print("Tests passed")

