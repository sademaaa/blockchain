from merkle import merkle
from blockchain import load, header_hash
from accounts import read_address
from signature import verify as verify_signature
from staking import get_stakes, choose_validator
from transactions import (read_transaction, read_transactions, apply_transaction, add_name,
                          check_system, check_records, make_output,
                          GENESIS_STAKE, FAUCET, REWARD)

def find_error(blocks):
    if not blocks:
        return "Blockchain is empty"

    utxo = {}
    names = {}
    prev_hash = None

def check_genesis(block):
    if len(block["records"]) != 1:
        raise ValueError("genesis must have one transaction")
    transaction = read_transaction(block["records"][0])
    if transaction is None:
        raise ValueError("wrong genesis transaction")
    address = transaction["outputs"][0]["address"]
    check_system(transaction, "genesis", [make_output(address, GENESIS_STAKE, True)])

def check_block(block, i, prev_hash, utxo, names):
    """utxo and names describe the system before this block."""
    header = block["header"]

    # the same checks as in Assignment 1
    if header["number"] != i:
        raise ValueError("wrong number")
    if header["previous_hash"] != prev_hash:
        raise ValueError("wrong previous hash")
    if header["merkle_root"] != merkle(block["records"]):
        raise ValueError("wrong merkle root")
    if block["hash"] != header_hash(header):
        raise ValueError("wrong block hash")

    if i == 0:
        check_genesis(block)
        return

    # check 3: the right validator and its signature
    validator = choose_validator(get_stakes(utxo), prev_hash, i)
    if header["validator"] != validator:
        raise ValueError("wrong validator")
    if not verify_signature(block["hash"], header["signature"], read_address(validator)):
        raise ValueError("wrong block signature")

    # check 4: the first record is the only reward
    reward = read_transaction(block["records"][0])
    if reward is None:
        raise ValueError("wrong reward transaction")
    check_system(reward, "reward", [make_output(validator, REWARD)])

    # checks 1, 2 and 4: signatures, owners, double spending, locked coins, faucets
    good, errors = check_records(block["records"][1:], utxo, names)
    if errors:
        raise ValueError(errors[0])

def check_total(i, utxo, names):
    """Check 5: no coins appeared or disappeared."""
    accounts = len(names) - 1  # the starting validator has no faucet
    expected = GENESIS_STAKE + FAUCET * accounts + REWARD * i
    total = sum(output["amount"] for output in utxo.values())
    if total != expected:
        raise ValueError(f"wrong total coins: {total}, expected {expected}")

def find_error(blocks):
    """Repeat the whole history. Return the first error or None."""
    utxo = {}
    names = {}
    prev_hash = None

    for i, block in enumerate(blocks):
        try:
            check_block(block, i, prev_hash, utxo, names)
            for transaction in read_transactions(block["records"]):
                apply_transaction(utxo, transaction)
                add_name(names, transaction)
            check_total(i, utxo, names)
        except ValueError as error:
            return f"Block {i}: {error}"
        except (KeyError, TypeError, IndexError, AttributeError):
            return f"Block {i}: damaged data"
        prev_hash = block["hash"]
    return None

def verify(user):
    error = find_error(load(user)["blocks"])
    if error:
        print(error)
        return False
    print("Blockchain verified")
    return True