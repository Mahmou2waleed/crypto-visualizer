"""
VIGENERE CIPHER
    Encryption:  c = (p + k) mod 26
    Decryption:  p = (c - k) mod 26
The keyword letters give the shifts, repeated again and again.
"""

from ciphers.trace import make_step


def vigenere(text, keyword, decrypt=False):
    """
    Encrypts or decrypts a message and records every step.

    In simple words:
        - Turn each keyword letter into a shift (A=0 ... Z=25).
        - Add the shift to each letter (subtract it when decrypting).
        - The key moves forward on letters only.
    """
    if not (keyword.isascii() and keyword.isalpha()):
        raise ValueError("The keyword must contain English letters only")

    shifts = [ord(c) - ord('A') for c in keyword.upper()]
    result = ""
    steps = []
    key_index = 0

    for char in text:
        if char.isascii() and char.isalpha():
            base = ord('A') if char.isupper() else ord('a')
            x = ord(char) - base                      # letter -> number 0-25
            k = shifts[key_index % len(shifts)]       # current key shift
            sign = -1 if decrypt else 1
            y = (x + sign * k) % 26                   # the formula
            new_char = chr(y + base)                  # number -> letter
            key_letter = keyword[key_index % len(keyword)].upper()
            op = "-" if decrypt else "+"

            steps.append(make_step(
                f"{char} -> {new_char}",
                f"({x} {op} {k}) mod 26 = {y}, using key letter {key_letter}",
                "letters",
                {"input": char, "key": key_letter, "shift": k,
                 "signed_shift": sign * k, "x": x, "output": new_char},
                [f"The letter {char} is number {x} (A is 0)",
                 f"The key letter {key_letter} means a shift of {k}",
                 f"{'Go back' if decrypt else 'Go forward'} {k}: {x} {op} {k} = {x + sign * k}",
                 f"Wrap around the 26 letters: {y}, which is {new_char}"]))

            result += new_char
            key_index += 1
        else:
            result += char                            # keep spaces/punctuation

    return result, steps


# --- Try it out ---   (run with: python -m ciphers.vigenere)
if __name__ == "__main__":
    encrypted, steps = vigenere("We are", "KEY")
    print("ciphertext:", encrypted)
    print("decrypted text:", vigenere(encrypted, "KEY", decrypt=True)[0])
