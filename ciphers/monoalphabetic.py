"""
MONOALPHABETIC SUBSTITUTION CIPHER
Every plaintext letter is replaced by ONE fixed cipher letter.
"""

from ciphers.trace import make_step

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def invert_key(key):
    """Flips the key: {'A': 'Q'} becomes {'Q': 'A'}."""
    return {cipher: plain for plain, cipher in key.items()}


def monoalphabetic(text, cipher_alphabet, decrypt=False):
    """
    Encrypts or decrypts a message and records every step.

    In simple words:
        - Build the key table with zip().
        - Flip it when decrypting.
        - Replace every letter using the table.
    """
    cipher_alphabet = cipher_alphabet.upper()
    if sorted(cipher_alphabet) != list(ALPHABET):
        raise ValueError("The key must contain each of the 26 letters exactly once")

    key = dict(zip(ALPHABET, cipher_alphabet))
    if decrypt:
        key = invert_key(key)

    steps = [make_step("Build the key table",
                       "Each letter gets one fixed replacement",
                       "letters", {"table": key},
                       ["The key is the alphabet in a scrambled order",
                        "Decrypting uses the same table flipped" if decrypt
                        else "Pair A with the first key letter, B with the second, and so on"])]
    result = ""

    for char in text.upper():
        if char in key:
            steps.append(make_step(
                f"{char} -> {key[char]}", f"Look up {char} in the table",
                "letters", {"input": char, "output": key[char]},
                [f"Find {char} in the table", f"Follow its wire to {key[char]}",
                 f"Every {char} in this message becomes {key[char]}"]))
            result += key[char]
        else:
            result += char

    return result, steps


# --- Try it out ---
if __name__ == "__main__":
    print(monoalphabetic("HELLO WORLD", "QWERTYUIOPASDFGHJKLZXCVBNM")[0])
