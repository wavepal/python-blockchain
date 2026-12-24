import random

SMALL_PRIMES = [
    3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73,
    79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157,
    163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233, 239,
    241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313, 317, 331,
    337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409, 419, 421,
    431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499,
]


def mod_pow(base, exp, mod):
    if mod == 1:
        return 0
    result = 1
    base = base % mod
    while exp > 0:
        if exp & 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp >>= 1
    return result


def gcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a


def extended_gcd(a, b):
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    return old_r, old_s, old_t


def mod_inverse(a, m):
    g, x, _ = extended_gcd(a, m)
    if g != 1:
        raise ValueError("Modular inverse does not exist")
    return x % m


def is_probable_prime(n, k=10):
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False

    for sp in SMALL_PRIMES:
        if n == sp:
            return True
        if n % sp == 0:
            return False

    # Write n - 1 as 2^s * d with d odd
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    for _ in range(k):
        a = random.randrange(2, n - 1)
        x = mod_pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        composite = True
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                composite = False
                break
        if composite:
            return False
    return True


def generate_prime(bits):
    if bits < 8:
        raise ValueError("Prime bit size too small")
    while True:
        candidate = random.getrandbits(bits)
        # Ensure exact bit length and odd number
        candidate |= (1 << (bits - 1)) | 1
        if is_probable_prime(candidate):
            return candidate


def generate_keys(bits=512):
    if bits < 64:
        raise ValueError("Key size must be at least 64 bits")
    p_bits = bits // 2 + 1
    q_bits = bits - p_bits + 1
    e = 65537

    while True:
        p = generate_prime(p_bits)
        q = generate_prime(q_bits)
        if p == q:
            continue
        n = p * q
        if n.bit_length() < bits:
            continue
        phi = (p - 1) * (q - 1)
        if gcd(e, phi) == 1:
            d = mod_inverse(e, phi)
            return (e, n), (d, n)


def encrypt(message, public_key):
    e, n = public_key
    data = message.encode("utf-8") if isinstance(message, str) else bytes(message)
    # Leave 1 byte for a non-zero 0x01 prefix so leading zero bytes are preserved
    max_chunk = (n.bit_length() - 1) // 8 - 1
    if max_chunk < 1:
        raise ValueError("Modulus n is too small for byte-chunk encryption")

    if not data:
        m = int.from_bytes(b"\x01", "big")
        return [mod_pow(m, e, n)]

    chunks = []
    for pos in range(0, len(data), max_chunk):
        piece = b"\x01" + data[pos:pos + max_chunk]
        m = int.from_bytes(piece, "big")
        chunks.append(mod_pow(m, e, n))
    return chunks


def decrypt(ciphertext, private_key):
    d, n = private_key
    output = bytearray()
    for c in ciphertext:
        m = mod_pow(c, d, n)
        byte_len = max(1, (m.bit_length() + 7) // 8)
        raw = m.to_bytes(byte_len, "big")
        if raw.startswith(b"\x01"):
            output.extend(raw[1:])
        else:
            output.extend(raw)
    return output.decode("utf-8", errors="replace")


if __name__ == "__main__":
    # Textbook small example: p=61, q=53, n=3233, e=17, d=2753
    p, q = 61, 53
    n = p * q
    phi = (p - 1) * (q - 1)
    e = 17
    d = mod_inverse(e, phi)
    enc = mod_pow(65, e, n)
    dec = mod_pow(enc, d, n)
    print(f"Small RSA: n={n}, e={e}, d={d}, enc(65)={enc}, dec({enc})={dec}")

    pub1, priv1 = generate_keys(512)
    pub2, priv2 = generate_keys(512)
    print(f"Generated 512-bit key: n_bits={pub1[1].bit_length()}, e={pub1[0]}")

    short_msg = "Hello Blockchain!"
    ct_short = encrypt(short_msg, pub1)
    print("Short match:", decrypt(ct_short, priv1) == short_msg)
    print("Wrong key match:", decrypt(ct_short, priv2) == short_msg)

    long_msg = "Assignment 2 RSA multi-chunk encryption test! " * 6
    ct_long = encrypt(long_msg, pub1)
    print(f"Long chunks={len(ct_long)}, match={decrypt(ct_long, priv1) == long_msg}")
