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
            s1 = r(e, 6) ^ r(e, 11) ^ r(e, 25)
            ch = (e & f) ^ (~e & g)
            t1 = (hh + s1 + ch + K[i] + w[i]) & 0xffffffff

            s0 = r(a, 2) ^ r(a, 13) ^ r(a, 22)
            maj = (a & b) ^ (a & c) ^ (b & c)
            t2 = (s0 + maj) & 0xffffffff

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


def build_merkle_tree(records):
    # If there are no records, return empty list
    if not records:
        return []

    # Leaves are hashes of each record inside the block
    level = [sha256(rec) for rec in records]
    levels = [level]

    # Repeat pairing and hashing until only one root hash remains
    while len(level) > 1:
        # If level has an odd number of hashes, duplicate the last one
        if len(level) % 2 == 1:
            level = level + [level[-1]]

        next_level = []
        # Join hashes in pairs left + right as lowercase hex text and hash each pair
        for i in range(0, len(level), 2):
            pair_hash = sha256(level[i] + level[i + 1])
            next_level.append(pair_hash)

        level = next_level
        levels.append(level)

    return levels


def get_merkle_root(records):
    # Top of the tree is a single hash saved in the block header
    levels = build_merkle_tree(records)
    if not levels:
        return ""
    return levels[-1][0]


def get_merkle_proof(records, index):
    # Build all tree levels from leaves up to the root
    levels = build_merkle_tree(records)
    if not levels:
        return []

    proof = []
    idx = index

    # Move from bottom level up to the level right before the root
    for level in levels[:-1]:
        # Keep level length even by duplicating the last hash if it's odd
        if len(level) % 2 == 1:
            level = level + [level[-1]]

        # If idx is even, sibling is on the right (idx + 1); if odd, on the left (idx - 1)
        if idx % 2 == 0:
            sibling_hash = level[idx + 1]
            position = "right"
        else:
            sibling_hash = level[idx - 1]
            position = "left"

        proof.append((sibling_hash, position))
        # Move index to parent node on the next level
        idx //= 2

    return proof


def verify_merkle_proof(record, proof, expected_root):
    # Start from hash of the record without reading other records
    current_hash = sha256(record)

    # Combine current hash with each sibling hash in proof in the right order
    for sibling_hash, position in proof:
        if position == "right":
            current_hash = sha256(current_hash + sibling_hash)
        else:
            current_hash = sha256(sibling_hash + current_hash)

    # Valid if computed root matches the Merkle root stored in the block header
    return current_hash == expected_root


if __name__ == "__main__":
    # Tests
    root_ab = get_merkle_root(["a", "b"])
    root_abc = get_merkle_root(["a", "b", "c"])
    root_single = get_merkle_root(["a"])

    print("")
    print("Root [a, b]:", root_ab)
    print("Expected [a, b]:", "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da")
    print("Match [a, b]:", root_ab == "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da")

    print("")
    print("Root [a, b, c]:", root_abc)
    print("Expected [a, b, c]:", "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38")
    print("Match [a, b, c]:", root_abc == "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38")

    print("")
    print("Root [a]:", root_single)
    print("Match single [a]:", root_single == sha256("a"))

    # Merkle proof test
    records = ["a", "b", "c", "d"]
    merkle_root = get_merkle_root(records)
    # proof for record "c"
    proof_c = get_merkle_proof(records, 2)

    print("")
    print("Merkle proof for c in [a, b, c, d]:", proof_c)

    print("")
    print("Valid proof for c:", verify_merkle_proof("c", proof_c, merkle_root))

    print("")
    print("Invalid proof for wrong record 'x':", verify_merkle_proof("x", proof_c, merkle_root))
