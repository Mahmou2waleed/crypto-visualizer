"""
HILL CIPHER
    Encryption:  C = K * P mod 26
    Decryption:  P = K_inv * C mod 26
Supports 2x2 and 3x3 keys. Plain Python lists are used, so every
calculation can be shown on the page.
"""

from math import gcd
from ciphers.trace import make_step


def determinant(m):
    """Determinant of a square matrix (expanding along the first row)."""
    if len(m) == 1:
        return m[0][0]
    total = 0
    for j in range(len(m)):
        total += (-1) ** j * m[0][j] * determinant(minor(m, 0, j))
    return total


def minor(m, row, col):
    """The matrix without one row and one column."""
    return [[v for j, v in enumerate(r) if j != col]
            for i, r in enumerate(m) if i != row]


def inverse_matrix(m):
    """
    Inverse of the key matrix mod 26.

    In simple words:
        K_inv = det_inv * adjugate mod 26
    """
    det = determinant(m) % 26
    if gcd(det, 26) != 1:
        raise ValueError(f"This key cannot be inverted (determinant mod 26 = {det})")
    det_inv = pow(det, -1, 26)
    n = len(m)
    # note minor(m, j, i): rows and columns are swapped for the adjugate
    return [[(det_inv * (-1) ** (i + j) * determinant(minor(m, j, i))) % 26
             for j in range(n)] for i in range(n)]


def hill(text, key_matrix, decrypt=False):
    """
    Encrypts or decrypts a message and records every step.

    In simple words:
        - Cut the text into blocks as long as the matrix size.
        - Multiply the matrix by each block, then take mod 26.
    """
    n = len(key_matrix)
    if n not in (2, 3) or any(len(row) != n for row in key_matrix):
        raise ValueError("The key must be a 2x2 or 3x3 matrix")

    inverse = inverse_matrix(key_matrix)      # also checks that the key is valid
    matrix = inverse if decrypt else key_matrix

    text = "".join(c for c in text.upper() if c.isascii() and c.isalpha())
    if len(text) % n != 0:
        if decrypt:
            raise ValueError("Ciphertext length must be a multiple of the matrix size")
        text += "Z" * (n - len(text) % n)

    steps = []
    if decrypt:
        steps.append(make_step("Invert the key", "K_inv = det_inv * adjugate mod 26",
                               "matrix", {"key": key_matrix, "inverse": inverse},
                               [f"Determinant mod 26 = {determinant(key_matrix) % 26}",
                                "Find its inverse mod 26 (det_inv)",
                                "Multiply det_inv by the adjugate matrix, then mod 26"]))
    result = ""
    for i in range(0, len(text), n):
        block = text[i:i + n]
        vector = [ord(c) - ord('A') for c in block]
        output = [sum(a * b for a, b in zip(row, vector)) % 26 for row in matrix]
        new_block = "".join(chr(v + ord('A')) for v in output)
        steps.append(make_step(
            f"{block} -> {new_block}", f"matrix * {vector} mod 26 = {output}",
            "matrix", {"matrix": matrix, "vector": vector, "output": output},
            [f"Turn the block {block} into numbers: {vector}",
             "Multiply each matrix row by those numbers and add",
             f"Take every total mod 26: {output}",
             f"Turn the numbers back into letters: {new_block}"]))
        result += new_block

    return result, steps


# --- Try it out ---
if __name__ == "__main__":
    K = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
    encrypted = hill("ACT", K)[0]
    print("ciphertext:", encrypted)           # POH
    print("decrypted text:", hill(encrypted, K, decrypt=True)[0])
