"""
PLAYFAIR CIPHER
Letters are encrypted in pairs (digraphs) using a 5x5 key square.
J is merged with I. Three rules:
    same row     -> take the letter to the right   (left when decrypting)
    same column  -> take the letter below          (above when decrypting)
    rectangle    -> swap the columns of the two letters
"""

from ciphers.trace import make_step

ALPHABET = "abcdefghiklmnopqrstuvwxyz"      # no J


def clean(text):
    """Lowercase letters only, J becomes I."""
    return "".join(c for c in text.lower() if c.isascii() and c.isalpha()).replace("j", "i")


def generate_key_table(key):
    """
    Builds the 5x5 key square.

    In simple words:
        key letters first (no repeats), then the rest of the alphabet.
        dict.fromkeys() removes duplicates and keeps the order.
    """
    letters = "".join(dict.fromkeys(clean(key) + ALPHABET))
    return [list(letters[i:i + 5]) for i in range(0, 25, 5)]


def prepare_text(text):
    """Splits repeated letters with X, and adds Z if the length is odd."""
    text = clean(text)
    result = ""
    i = 0
    while i < len(text):
        result += text[i]
        if i + 1 < len(text) and text[i] == text[i + 1]:
            result += "x"           # same letter twice in a pair
            i += 1
        elif i + 1 < len(text):
            result += text[i + 1]
            i += 2
        else:
            i += 1
    if len(result) % 2 != 0:
        result += "z"
    return result


def find(matrix, letter):
    """Row and column of a letter in the square."""
    for r in range(5):
        for c in range(5):
            if matrix[r][c] == letter:
                return r, c


def playfair(text, key, decrypt=False):
    """
    Encrypts or decrypts a message and records every step.
    """
    if not clean(key):
        raise ValueError("The key must contain English letters")

    matrix = generate_key_table(key)
    if decrypt:
        prepared = clean(text)
        if len(prepared) % 2 != 0:
            raise ValueError("Ciphertext must have an even number of letters")
    else:
        prepared = prepare_text(text)
    if not prepared:
        raise ValueError("The message has no letters")

    shift = -1 if decrypt else 1
    steps = [make_step(
        "Build the key square",
        "Key letters first, then the rest of the alphabet (I and J share a cell)",
        "playfair", {"matrix": matrix, "prepared": prepared},
        [f"Write the key without repeated letters: {''.join(dict.fromkeys(clean(key)))}",
         "Fill the remaining cells with the other letters in order",
         f"{'Split the ciphertext' if decrypt else 'Split the message (X between double letters, Z at the end)'} "
         f"into pairs: {' '.join(prepared[i:i + 2] for i in range(0, len(prepared), 2))}"])]

    result = ""
    for i in range(0, len(prepared), 2):
        a, b = prepared[i], prepared[i + 1]
        r1, c1 = find(matrix, a)
        r2, c2 = find(matrix, b)
        if r1 == r2:
            out = matrix[r1][(c1 + shift) % 5] + matrix[r2][(c2 + shift) % 5]
            rule = "Row rule"
            why = f"Both letters are in row {r1 + 1}: move {'left' if decrypt else 'right'} by one"
        elif c1 == c2:
            out = matrix[(r1 + shift) % 5][c1] + matrix[(r2 + shift) % 5][c2]
            rule = "Column rule"
            why = f"Both letters are in column {c1 + 1}: move {'up' if decrypt else 'down'} by one"
        else:
            out = matrix[r1][c2] + matrix[r2][c1]
            rule = "Rectangle rule"
            why = "The letters are corners of a rectangle: swap their columns"
        steps.append(make_step(
            f"{a.upper()}{b.upper()} -> {out.upper()}", f"{rule}: {a.upper()}{b.upper()} becomes {out.upper()}",
            "playfair",
            {"matrix": matrix, "pair": a + b, "out": out, "pos1": [r1, c1], "pos2": [r2, c2], "rule": rule},
            [f"{a.upper()} is at row {r1 + 1}, column {c1 + 1}; {b.upper()} is at row {r2 + 1}, column {c2 + 1}",
             why, f"The pair becomes {out.upper()}"]))
        result += out

    return result.upper(), steps


# --- Try it out ---
if __name__ == "__main__":
    encrypted = playfair("instruments", "Monarchy")[0]
    print("ciphertext:", encrypted)                  # GATLMZCLRQTX
    print("decrypted text:", playfair(encrypted, "Monarchy", decrypt=True)[0])
