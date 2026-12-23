import random

SMALL_PRIMES = [
    3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
    53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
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


def is_probable_prime(n, k=20):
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

    pub, priv = generate_keys(512)
    print(f"Generated 512-bit key: n_bits={pub[1].bit_length()}, e={pub[0]}")
