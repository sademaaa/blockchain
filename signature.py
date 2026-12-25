from pyexpat.errors import messages

from hash_func import hash
from rsa import generate_keys, mod_pow

def sign(message, private_key):
    d,n = private_key
    h = int(hash(message), 16)
    return mod_pow(h,d,n)

def verify_signature(message, signature, public_key):
    e,n = public_key
    if not 0 <= signature < n:
        return False
    h = int(hash(message), 16)
    return mod_pow(signature, e, n) == h

if __name__ == "__main__":
    public_key, private_key = generate_keys()
    message = "Adema sent Bob 5 tenge"
    signature = sign(message, private_key)

    print(hex(signature))
    print(verify_signature(message, signature, public_key))
    print(verify_signature("Adema sent Bob 5 tenge", signature, public_key))