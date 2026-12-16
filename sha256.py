# 64 round constants
K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5,
    0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3,
    0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc,
    0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7,
    0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13,
    0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3,
    0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5,
    0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208,
    0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]


def r(x, n):
    # Cycle right shift of 32-bit number x by n bits where "& 0xffffffff" makes sure
    # that the result is treated as a 32-bit unsigned int
    return ((x >> n) | (x << (32 - n))) & 0xffffffff


def sha256(text):
    # Convert string into UTF-8 bytes and save original length in bits (1 byte = 8 bits)
    data = bytearray(text.encode())
    length = len(data) * 8

    # Pad message to fit 64-byte (512-bit) SHA-256 blocks
    # 128 (0x80) marks the end of the original message before padding zeros
    data.append(128)

    # Pad with zeros until length % 64 == 56 so the last 8 bytes store the bit length
    while len(data) % 64 != 56:
        data.append(0)

    # Append 64-bit message length in big-endian format
    data += length.to_bytes(8, 'big')

    # Starting hash values: 8 words of 32 bits = 256 bits
    h = [
        0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
        0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
    ]

    # Process data in 64-byte (512-bit) blocks, gradually updating h
    for pos in range(0, len(data), 64):
        block = data[pos:pos + 64]

        # First 16 words of the schedule: split 64-byte block into 16 32-bit ints
        w = []
        for i in range(0, 64, 4):
            w.append(int.from_bytes(block[i:i + 4], 'big'))

        # Extend schedule to 64 words by mixing earlier words with shifts and XORs
        for i in range(16, 64):
            s0 = r(w[i - 15], 7) ^ r(w[i - 15], 18) ^ (w[i - 15] >> 3)
            s1 = r(w[i - 2], 17) ^ r(w[i - 2], 19) ^ (w[i - 2] >> 10)
            w.append((w[i - 16] + s0 + w[i - 7] + s1) & 0xffffffff)

        # Working variables for 64 rounds (hh avoids overwriting h)
        a, b, c, d, e, f, g, hh = h

        # 64 compression rounds
        for i in range(64):
            # Standard SHA-256 rotation constants (6, 11, 25) for diffusion
            s1 = r(e, 6) ^ r(e, 11) ^ r(e, 25)

            # Choose function: if bit in e is 1 take bit from f, else from g
            ch = (e & f) ^ (~e & g)

            # Temporary sum with 32-bit overflow mask
            t1 = (hh + s1 + ch + K[i] + w[i]) & 0xffffffff

            # Majority function across a, b, c for each bit
            s0 = r(a, 2) ^ r(a, 13) ^ r(a, 22)
            maj = (a & b) ^ (a & c) ^ (b & c)
            t2 = (s0 + maj) & 0xffffffff

            # Shift working registers down the chain with 32-bit limit
            a, b, c, d, e, f, g, hh = (
                (t1 + t2) & 0xffffffff, a, b, c,
                (d + t1) & 0xffffffff, e, f, g
            )

        # Add compressed block back to current hash state
        h = [(h[i] + [a, b, c, d, e, f, g, hh][i]) & 0xffffffff for i in range(8)]

    # Combine 8 32-bit words into a 64-char lowercase hex string
    result = ''
    for x in h:
        result += format(x, '08x')

    return result


if __name__ == "__main__":
    # Test
    print(sha256(""))
    print(sha256("abc"))

    # Avalanche effect test
    x = int(sha256("abc"), 16)
    y = int(sha256("abd"), 16)

    print("Changed bits:", bin(x ^ y).count("1"))
