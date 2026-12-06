"""
VERNAM CIPHER (XOR version)
    Encryption:  c = p XOR k
    Decryption:  p = c XOR k
The key must be as long as the message. It is a true one-time pad only if
the key is random and never reused. The ciphertext is written in hex.
"""

from ciphers.trace import make_step


def vernam(text, key, decrypt=False):
    """
    Encrypts text to hex, or decrypts hex back to text.

    In simple words:
        - Turn the message and the key into bytes.
        - XOR them byte by byte.
    """
    data = bytes.fromhex(text) if decrypt else text.encode("utf-8")
    key_bytes = key.encode("utf-8")
    if len(key_bytes) != len(data):
        raise ValueError(f"The key must be exactly {len(data)} bytes long")

    output = []
    steps = []
    for i, (d, k) in enumerate(zip(data, key_bytes), 1):
        x = d ^ k
        output.append(x)
        steps.append(make_step(
            f"Byte {i}", f"{d:08b} XOR {k:08b} = {x:08b}", "bits",
            {"input": f"{d:08b}", "key": f"{k:08b}", "output": f"{x:08b}"},
            [f"Message byte: {d} in decimal is {d:08b} in binary",
             f"Key byte: {k} is {k:08b}",
             "Compare bit by bit: equal bits give 0, different bits give 1",
             f"Result: {x:08b}, which is {x:02X} in hex"]))

    if decrypt:
        result = bytes(output).decode("utf-8", errors="replace")
    else:
        result = bytes(output).hex().upper()
    return result, steps


# --- Try it out ---
if __name__ == "__main__":
    encrypted = vernam("HELLO", "XMCKL")[0]
    print("ciphertext (hex):", encrypted)
    print("decrypted text:", vernam(encrypted, "XMCKL", decrypt=True)[0])
