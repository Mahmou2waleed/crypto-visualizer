"""
AFFINE CIPHER
    Encryption:  c = (a * p + b) mod 26
    Decryption:  p = a_inv * (c - b) mod 26
a must be coprime with 26.
"""

from math import gcd
from ciphers.trace import make_step


def affine(text, a, b, decrypt=False):
    """
    Encrypts or decrypts a message and records every step.

    In simple words:
        - Check that a has an inverse mod 26.
        - Apply the formula to every letter.
    """
    if gcd(a, 26) != 1:
        raise ValueError("a must be coprime with 26")

    a_inv = pow(a, -1, 26)
    result = ""
    steps = []

    if decrypt:
        steps.append(make_step(
            "Find the inverse of a",
            f"({a} * {a_inv}) mod 26 = 1, so a_inv = {a_inv}",
            "letters", {"a": a, "a_inv": a_inv},
            ["Decrypting needs to undo the multiplication by a",
             f"Look for a number that gives remainder 1 when multiplied by {a}",
             f"{a} * {a_inv} = {a * a_inv}, and {a * a_inv} mod 26 = 1"]))

    for char in text:
        if char.isascii() and char.isalpha():
            base = ord('A') if char.isupper() else ord('a')
            x = ord(char) - base
            if decrypt:
                y = (a_inv * (x - b)) % 26
                formula = f"{a_inv} * ({x} - {b}) mod 26 = {y}"
            else:
                y = (a * x + b) % 26
                formula = f"({a} * {x} + {b}) mod 26 = {y}"
            new_char = chr(y + base)
            steps.append(make_step(
                f"{char} -> {new_char}", formula, "letters",
                {"input": char, "x": x, "y": y, "output": new_char},
                [f"The letter {char} is number {x}",
                 f"Subtract b: {x} - {b} = {x - b}" if decrypt
                 else f"Multiply by a: {a} * {x} = {a * x}",
                 f"Multiply by a_inv: {a_inv} * {x - b} = {a_inv * (x - b)}" if decrypt
                 else f"Add b: {a * x} + {b} = {a * x + b}",
                 f"Take the remainder mod 26: {y}, which is {new_char}"]))
            result += new_char
        else:
            result += char

    return result, steps


# --- Try it out ---
if __name__ == "__main__":
    print(affine("Hello", 5, 8)[0])          # Rclla
