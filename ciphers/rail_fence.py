"""
RAIL FENCE CIPHER
Write the message in a zigzag over several rails, then read rail by rail.
Spaces are kept as normal characters.
"""

from ciphers.trace import make_step


def zigzag(length, rails):
    """Returns the rail number of every position: 0,1,2,1,0,1,2 ..."""
    pattern = []
    row, direction = 0, 1
    for _ in range(length):
        pattern.append(row)
        if row == 0:
            direction = 1
        elif row == rails - 1:
            direction = -1
        row += direction
    return pattern


def rail_fence(text, rails, decrypt=False):
    """
    Encrypts or decrypts a message and records every step.

    In simple words:
        - `order` lists the positions rail by rail.
        - Encrypting reads the letters in that order.
        - Decrypting puts the letters back into those positions.
    """
    if rails < 2:
        raise ValueError("Use at least 2 rails")

    pattern = zigzag(len(text), rails)
    order = sorted(range(len(text)), key=lambda i: pattern[i])
    output = [""] * len(text)
    steps = []

    for new_pos, old_pos in enumerate(order):
        source = new_pos if decrypt else old_pos
        target = old_pos if decrypt else new_pos
        output[target] = text[source]
        steps.append(make_step(
            f"Place '{text[source]}'",
            f"Rail {pattern[old_pos] + 1}, zigzag column {old_pos + 1}",
            "grid",
            {"char": text[source], "row": pattern[old_pos], "col": old_pos,
             "rows": rails, "cols": len(text), "output_index": target,
             "source_index": source},
            [f"Take character {source + 1} of the input",
             f"It belongs on rail {pattern[old_pos] + 1} of the zigzag",
             f"It becomes character {target + 1} of the result"]))

    return "".join(output), steps


# --- Try it out ---
if __name__ == "__main__":
    encrypted = rail_fence("WEAREDISCOVERED", 3)[0]
    print("ciphertext:", encrypted)
    print("decrypted text:", rail_fence(encrypted, 3, decrypt=True)[0])
