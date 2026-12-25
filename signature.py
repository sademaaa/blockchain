from hash_func import hash
from rsa import generate_keys, encrypt_int, decrypt_int


def sign(message, private_key):
    h = int(hash(message), 16)
    return decrypt_int(h, private_key)


def verify(message, signature, public_key):
    n = public_key[1]
    if not 0 <= signature < n:
        return False
    h = int(hash(message), 16)
    return encrypt_int(signature, public_key) == h


if __name__ == "__main__":
    public_key, private_key = generate_keys()
    wrong_public_key, _ = generate_keys()

    message = "Adema sent Bob 5 tenge"
    changed_message = "Adema sent Bob 500 tenge"
    signature = sign(message, private_key)

    print("Valid signature: ", verify(message, signature, public_key))
    print("Changed message: ", verify(changed_message, signature, public_key))
    print("Wrong public key:", verify(message, signature, wrong_public_key))