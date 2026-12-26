## Blockchain Technologies Assignment 1

- Author - Adema Seifullina
- Group - SE-2503

## Project
This project is a simple blockchain implemented in Python language. 
It demonstrates hashing, Merkle trees, mining, Proof of Work, 
blockchain verification and comunication between multiple clients
through a shared JSON file

## Implemented Features
- SHA-256 implementation without hashlib library
- Merkle tree and merkle root
- Merkle proof generation and verification
- Genesis Block creation
- Block headers and records
- Shared JSON file
- Mining with Proof of Work
- Blockchain verification
- Console interface

## Project Structure
- hash_func.py - SHA-256 hashing
- merkle.py - Merkle Tree and Merkle proof
- blockchain.py - block cretion, saving and loading data
- main.py - console interface
- data.json - blockchain and waiting records
- PROMPTS.md - AI assistance documentation

## How to Run
No external packages are required
Run the following command: python main.py

Enter the miner's name and choose an option in menu

## Menu
1. Add a record
2. Show waiting records
3. Mine
4. Verify
5. Show blocks and block details
6. Check a record with a Merkle proof
0. Exit

## Hash function
The project implements the SHA-256 algorithm from scratch
without using hashlib.

The implementation includes:

- Bitwise rotation
- Message padding
- Message expansion
- Compression rounds
- Hexadecimal output

The standard constants are taken from NIST FIPS 180-4

## Mining 
Mining starts with a nonce 0 and increases it untion the block
hash begins with two hex zeros

The miner receives a reward of 50 units
The reward is the first record in the mined block

## Shared file
All client use the same data.json file

## AI usage
ChatGPT was used to explain algorithms and for debugging
The prompts are documented in PROMPTS.md

## Known limits
- This blockchain was designed for educational purposes
- Records are simple test messages without digital signatures
- Account balances are not checked
- Mining difficulty is fixed at two lading hex zeros
- Clients communicate through a shared JSON file
- Simultaneous mining ny several clients is not supported
- The project does not use Peer-to-peer network
- The program expects a valid JSON file and valid console input

 
## Refernces
- NIST FIPS 180-4: Secure Hash Standard
  https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf

- Python Documentation
  https://docs.python.org/3/