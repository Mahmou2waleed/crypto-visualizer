"""
ROW TRANSPOSITION CIPHER
Write the message row by row under the key, then read the columns in key order.
Example key: 4312567  (the column numbered 1 is read first)
"""

from ciphers.trace import make_step


def row_transposition(text, key, decrypt=False):
    """
    Encrypts or decrypts a message and records every step.

    In simple words:
        - Remove spaces; pad with X to fill the last row (when encrypting).
        - Each column is a slice of the text: positions col, col+n, col+2n ...
        - The key digits say which column comes first.
    """
    n = len(key)
    if n < 2 or n > 9 or sorted(key) != list("123456789"[:n]):
        raise ValueError("The key must use each digit 1..n once, for example 4312567")

    text = text.replace(" ", "").upper()
    if len(text) % n != 0:
        if decrypt:
            raise ValueError("Ciphertext length must be a multiple of the key length")
        text += "X" * (n - len(text) % n)

    rows = len(text) // n
    order = [key.index(str(i)) for i in range(1, n + 1)]
    output = [""] * len(text)
    steps = []

    for turn, col in enumerate(order):
        positions = list(range(col, len(text), n))     # places in the plaintext
        block = range(turn * rows, (turn + 1) * rows)  # places in the ciphertext
        for plain_pos, cipher_pos in zip(positions, block):
            if decrypt:
                output[plain_pos] = text[cipher_pos]
            else:
                output[cipher_pos] = text[plain_pos]
        source = text[turn * rows:(turn + 1) * rows] if decrypt else text[col::n]
        steps.append(make_step(
            f"Column {col + 1} (key number {turn + 1})",
            f"{'Fill' if decrypt else 'Read'} this column: {source}",
            "grid",
            {"column": col, "letters": source, "rows": rows, "cols": n},
            [f"Look for key number {turn + 1}: it is above column {col + 1}",
             f"{'Pour the next' if decrypt else 'Read'} {rows} letters "
             f"{'down' if decrypt else 'from top to bottom in'} that column",
             f"{'Letters placed' if decrypt else 'Add to the result'}: {source}"]))

    return "".join(output), steps


# --- Try it out ---
if __name__ == "__main__":
    encrypted = row_transposition("ATTACKPOSTPONEDUNTILTWOAM", "4312567")[0]
    print("ciphertext:", encrypted)
    print("decrypted text:", row_transposition(encrypted, "4312567", decrypt=True)[0])
