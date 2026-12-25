import secrets

small_primes = [2,3,5,7,11,13,17,19,23,29,31,37]

def mod_pow(base, exp, mod):
    result = 1
    base %= mod
    while exp > 0:
        if exp & 1:
            result = result * base % mod
        base = base * base % mod
        exp >>= 1
    return result

def extended_gcd(a,b):
    x0, y0, x1, y1 = 1, 0, 0, 1
    while b:
        q = a // b
        a, b = b, a-q*b
        x0, x1 = x1, x0-q*x1
        y0, y1 = y1, y0-q*y1
    return a, x0, y0

def mod_inverse(a,m):
    g,x, _ = extended_gcd(a,m)
    if g != 1:
        raise ValueError("There is no inverse element")
    return x % m

def is_prime(n, rounds=40):
    if n<2:
        return False
    for p in small_primes:
        if n%p == 0:
            return n == p

    d,s = n-1, 0
    while d%2 == 0:
        d //=2
        s+=1

    for _ in range(rounds):
        a = secrets.randbelow(n-3) + 2
        x = mod_pow(a,d,n)
        if x ==1 or x== n-1:
            continue
        for _ in range(s-1):
            x = x*x%n
            if x == n-1:
                break
        else:
            return False
    return True

def generate_prime(bits):
    while True:
        n = secrets.randbits(bits) | (0b11 << (bits-2)) | 1
        if is_prime(n):
            return n

def generate_keys(bits=1024):
    if bits < 512 or bits % 2:
        raise ValueError("Key lenght: even number, not less than 512 bit")
    e = 65537
    while True:
        p = generate_prime(bits//2)
        q = generate_prime(bits//2)
        phi = (p-1)*(q-1)

        if p != q and phi % e != 0:
            n = p*q
            return (e,n), (mod_inverse(e, phi), n)

def encrypt_int(m, public_key):
    """c = m^e mod n"""
    e, n = public_key
    if not 0<=m<n:
        raise ValueError("Value of m must be more or equal to zero and less than n")
    return mod_pow(m, e,n)

def decrypt_int(c, private_key):
    """m = c^d mod n"""
    d,n = private_key
    if not 0<=c<n:
        raise ValueError("Value of c must be more or equal to zero and less than n")
    return mod_pow(c,d,n)

def encrypt(text, public_key):
    n = public_key[1]
    k = (n.bit_length()+7) //8
    size = k-11
    data = text.encode("utf-8")
    result = b""
    for i in range(0, max(len(data), 1), size):
        chunk = data[i:i+size]
        pad = bytes(secrets.randbelow(255)+1 for _ in range(k-3-len(chunk)))
        block = b"\x00\x02" + pad + b"\x00" + chunk
        c = encrypt_int(int.from_bytes(block, "big"), public_key)
        result += c.to_bytes(k, "big")
    return result

def decrypt(ciphertext, private_key):
    n = private_key[1]
    k = (n.bit_length()+7)//8
    if not ciphertext or len(ciphertext)%k:
        raise ValueError("Invalid ciphertext")
    data = b""
    for i in range(0,len(ciphertext), k):
        c = int.from_bytes(ciphertext[i:i+k], "big")
        block = decrypt_int(c,private_key).to_bytes(k,"big")
        end = block.find(b"\x00", 2)
        if block[:2] != b"\x00\x02" or end < 10:
            raise ValueError("Invalid key of damaged data")
        data += block[end+1:]
    return data.decode("utf-8")

if __name__ == "__main__":
    p, q, e = 61,53,17
    n = p*q
    d = mod_inverse(e, (p-1)*(q-1))
    assert (n,d) == (3233, 2753)
    assert encrypt_int(65, (e,n)) == 2790
    assert decrypt_int(2790, (d,n)) == 65
    print("task was tested")

    public_key, private_key = generate_keys()
    print("n length:", public_key[1].bit_length(), "bit")

    message = "Hello!"
    encrypted = encrypt(message, public_key)
    decrypted = decrypt(encrypted, private_key)
    print(message)
    print(encrypted.hex())
    print(decrypted)
    assert decrypted == message