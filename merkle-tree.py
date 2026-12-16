from sha256 import sha256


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
