from pyexpat.errors import messages

from rsa import generate_keys, mod_inverse, encrypt_int, decrypt_int, encrypt, decrypt
from signature import sign, verify_signature

#check 1 task
d = mod_inverse(17, 60*52)
assert d == 2753
assert encrypt_int(65, (17, 3233)) == 2790
assert decrypt_int(2790,(d, 3233)) == 65

public_key, private_key = generate_keys()
other_public, other_private = generate_keys()
assert public_key != other_public
assert public_key[1].bit_length() >= 512

message = "Adema sent Bob 5 tenge"
assert decrypt(encrypt(message, public_key), private_key) == message
print("RSA works")

# check task2
signature = sign(message, private_key)
assert verify_signature(message, signature, public_key)
assert not verify_signature("Adema sent Bob 500 tenge", signature, public_key)
assert not verify_signature(message, signature +1, public_key)
assert not verify_signature(message, signature, other_public)
print("Signature works")