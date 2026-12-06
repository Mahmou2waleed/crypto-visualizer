"""
des_core.py - DES (Data Encryption Standard) with full step-by-step tracing.

Based on the user's DES.py (same tables and logic), reorganised so that every
intermediate value is *returned* (instead of printed). The Streamlit app uses
these traces to draw the key schedule, IP, the 16 rounds and the final
permutation.

Block flow:
  64-bit block -> IP -> 16 Feistel rounds -> swap (R16 L16) -> FP -> 64-bit block
Decryption = the same code with the round keys used in reverse order.
"""

# ===============================================================
# 1. TABLES (numbers start at 1: "output bit n = input bit TABLE[n]")
# ===============================================================
IP = [58,50,42,34,26,18,10,2, 60,52,44,36,28,20,12,4,
      62,54,46,38,30,22,14,6, 64,56,48,40,32,24,16,8,
      57,49,41,33,25,17,9,1,  59,51,43,35,27,19,11,3,
      61,53,45,37,29,21,13,5, 63,55,47,39,31,23,15,7]

FP = [40,8,48,16,56,24,64,32, 39,7,47,15,55,23,63,31,
      38,6,46,14,54,22,62,30, 37,5,45,13,53,21,61,29,
      36,4,44,12,52,20,60,28, 35,3,43,11,51,19,59,27,
      34,2,42,10,50,18,58,26, 33,1,41,9,49,17,57,25]

E = [32,1,2,3,4,5, 4,5,6,7,8,9, 8,9,10,11,12,13, 12,13,14,15,16,17,
     16,17,18,19,20,21, 20,21,22,23,24,25, 24,25,26,27,28,29, 28,29,30,31,32,1]

P = [16,7,20,21, 29,12,28,17, 1,15,23,26, 5,18,31,10,
     2,8,24,14, 32,27,3,9, 19,13,30,6, 22,11,4,25]

PC1 = [57,49,41,33,25,17,9, 1,58,50,42,34,26,18, 10,2,59,51,43,35,27,
       19,11,3,60,52,44,36, 63,55,47,39,31,23,15, 7,62,54,46,38,30,22,
       14,6,61,53,45,37,29, 21,13,5,28,20,12,4]

PC2 = [14,17,11,24,1,5, 3,28,15,6,21,10, 23,19,12,4,26,8, 16,7,27,20,13,2,
       41,52,31,37,47,55, 30,40,51,45,33,48, 44,49,39,56,34,53, 46,42,50,36,29,32]

SHIFTS = [1,1,2,2,2,2,2,2,1,2,2,2,2,2,2,1]

SBOX = [
 [[14,4,13,1,2,15,11,8,3,10,6,12,5,9,0,7],[0,15,7,4,14,2,13,1,10,6,12,11,9,5,3,8],
  [4,1,14,8,13,6,2,11,15,12,9,7,3,10,5,0],[15,12,8,2,4,9,1,7,5,11,3,14,10,0,6,13]],
 [[15,1,8,14,6,11,3,4,9,7,2,13,12,0,5,10],[3,13,4,7,15,2,8,14,12,0,1,10,6,9,11,5],
  [0,14,7,11,10,4,13,1,5,8,12,6,9,3,2,15],[13,8,10,1,3,15,4,2,11,6,7,12,0,5,14,9]],
 [[10,0,9,14,6,3,15,5,1,13,12,7,11,4,2,8],[13,7,0,9,3,4,6,10,2,8,5,14,12,11,15,1],
  [13,6,4,9,8,15,3,0,11,1,2,12,5,10,14,7],[1,10,13,0,6,9,8,7,4,15,14,3,11,5,2,12]],
 [[7,13,14,3,0,6,9,10,1,2,8,5,11,12,4,15],[13,8,11,5,6,15,0,3,4,7,2,12,1,10,14,9],
  [10,6,9,0,12,11,7,13,15,1,3,14,5,2,8,4],[3,15,0,6,10,1,13,8,9,4,5,11,12,7,2,14]],
 [[2,12,4,1,7,10,11,6,8,5,3,15,13,0,14,9],[14,11,2,12,4,7,13,1,5,0,15,10,3,9,8,6],
  [4,2,1,11,10,13,7,8,15,9,12,5,6,3,0,14],[11,8,12,7,1,14,2,13,6,15,0,9,10,4,5,3]],
 [[12,1,10,15,9,2,6,8,0,13,3,4,14,7,5,11],[10,15,4,2,7,12,9,5,6,1,13,14,0,11,3,8],
  [9,14,15,5,2,8,12,3,7,0,4,10,1,13,11,6],[4,3,2,12,9,5,15,10,11,14,1,7,6,0,8,13]],
 [[4,11,2,14,15,0,8,13,3,12,9,7,5,10,6,1],[13,0,11,7,4,9,1,10,14,3,5,12,2,15,8,6],
  [1,4,11,13,12,3,7,14,10,15,6,8,0,5,9,2],[6,11,13,8,1,4,10,7,9,5,0,15,14,2,3,12]],
 [[13,2,8,4,6,15,11,1,10,9,3,14,5,0,12,7],[1,15,13,8,10,3,7,4,12,5,6,11,0,14,9,2],
  [7,11,4,1,9,12,14,2,0,6,10,13,15,3,5,8],[2,1,14,7,4,10,8,13,15,12,9,0,3,5,6,11]],
]


# ===============================================================
# 2. BIT HELPERS
# ===============================================================
def hex_to_bits(h):
    """'0F' -> [0,0,0,0,1,1,1,1]"""
    return [int(b) for b in bin(int(h, 16))[2:].zfill(len(h) * 4)]


def bits_to_hex(bits):
    """[0,0,0,0,1,1,1,1] -> '0F'"""
    return hex(int("".join(map(str, bits)), 2))[2:].zfill(len(bits) // 4).upper()


def bits_to_str(bits, group=4):
    """'11001100...' -> '1100 1100 ...' for easy reading."""
    s = "".join(map(str, bits))
    return " ".join(s[i:i + group] for i in range(0, len(s), group))


def permute(bits, table):
    """Output bit n = input bit table[n] (tables count from 1)."""
    return [bits[i - 1] for i in table]


def xor(a, b):
    return [x ^ y for x, y in zip(a, b)]


def hamming(a, b):
    """Number of positions where two bit lists differ."""
    return sum(x != y for x, y in zip(a, b))


# ===============================================================
# 3. INPUT / OUTPUT HELPERS (text <-> blocks)
# ===============================================================
def parse_key(text, fmt):
    """Return the key as 16 hex digits. fmt = 'text' (<= 8 chars) or 'hex'."""
    if fmt == "hex":
        h = "".join(text.split())
        if len(h) != 16 or any(c not in "0123456789abcdefABCDEF" for c in h):
            raise ValueError("A hex key must be exactly 16 hex digits (0-9, A-F) = 64 bits.")
        return h.upper()
    raw = text.encode("utf-8")
    if len(raw) == 0:
        raise ValueError("The key is empty.")
    if len(raw) > 8:
        raise ValueError(f"A text key can be at most 8 bytes (yours is {len(raw)}). "
                         "DES uses a 64-bit key.")
    return raw.ljust(8, b"\x00").hex().upper()


def pad_pkcs7(data):
    n = 8 - len(data) % 8
    return data + bytes([n]) * n


def unpad_pkcs7(data):
    """Return unpadded bytes, or None if the padding is not valid."""
    if not data:
        return None
    n = data[-1]
    if 1 <= n <= 8 and data[-n:] == bytes([n]) * n:
        return data[:-n]
    return None


def bytes_to_blocks(data):
    h = data.hex().upper()
    return [h[i:i + 16] for i in range(0, len(h), 16)]


def parse_hex_blocks(text):
    h = "".join(text.split())
    if not h or len(h) % 16 != 0 or any(c not in "0123456789abcdefABCDEF" for c in h):
        raise ValueError("Ciphertext must be hex digits, a multiple of 16 digits (64-bit blocks).")
    return [h[i:i + 16].upper() for i in range(0, len(h), 16)]


# ===============================================================
# 4. KEY SCHEDULE (with trace)
# ===============================================================
def key_schedule_trace(key_hex):
    key_bits = hex_to_bits(key_hex)
    k56 = permute(key_bits, PC1)
    c, d = k56[:28], k56[28:]
    c0, d0 = c, d
    rows = []
    for i, s in enumerate(SHIFTS, 1):
        c = c[s:] + c[:s]
        d = d[s:] + d[:s]
        rows.append({"round": i, "shift": s, "C": c, "D": d,
                     "key": permute(c + d, PC2)})
    return {"key_bits": key_bits, "k56": k56, "C0": c0, "D0": d0, "rounds": rows}


def make_subkeys(key_hex):
    return [r["key"] for r in key_schedule_trace(key_hex)["rounds"]]


# ===============================================================
# 5. ROUND FUNCTION f(R, K) (with trace)
# ===============================================================
def f_trace(r, k):
    expanded = permute(r, E)
    x = xor(expanded, k)
    boxes, out = [], []
    for i in range(8):
        b = x[i * 6:(i + 1) * 6]
        row = b[0] * 2 + b[5]
        col = b[1] * 8 + b[2] * 4 + b[3] * 2 + b[4]
        v = SBOX[i][row][col]
        ob = [int(ch) for ch in format(v, "04b")]
        boxes.append({"box": i + 1, "bits": b, "row": row, "col": col,
                      "value": v, "out": ob})
        out += ob
    return {"r": r, "key": k, "expanded": expanded, "xored": x,
            "boxes": boxes, "sbox_out": out, "p_out": permute(out, P)}


# ===============================================================
# 6. ONE 64-BIT BLOCK (with trace)
# ===============================================================
def des_block_trace(block_hex, key_hex, mode="encrypt"):
    ks = key_schedule_trace(key_hex)
    keys = [row["key"] for row in ks["rounds"]]
    order = list(range(16)) if mode == "encrypt" else list(range(15, -1, -1))

    in_bits = hex_to_bits(block_hex)
    ip = permute(in_bits, IP)
    l, r = ip[:32], ip[32:]

    rounds = []
    for n, idx in enumerate(order, 1):
        ft = f_trace(r, keys[idx])
        new_r = xor(l, ft["p_out"])
        rounds.append({"round": n, "key_index": idx + 1, "key": keys[idx],
                       "L_in": l, "R_in": r, "f": ft,
                       "L_out": r, "R_out": new_r})
        l, r = r, new_r

    pre_output = r + l                      # undo the last swap
    out_bits = permute(pre_output, FP)
    return {"mode": mode, "key_schedule": ks, "input_bits": in_bits, "ip": ip,
            "rounds": rounds, "pre_output": pre_output, "out_bits": out_bits,
            "out_hex": bits_to_hex(out_bits)}


def des_block(block_hex, key_hex, mode="encrypt"):
    return des_block_trace(block_hex, key_hex, mode)["out_hex"]


def encrypt_bytes(data, key_hex):
    """ECB + PKCS#7 padding -> ciphertext hex."""
    return "".join(des_block(b, key_hex, "encrypt") for b in bytes_to_blocks(pad_pkcs7(data)))


def decrypt_blocks(cipher_blocks, key_hex):
    """List of ciphertext hex blocks -> raw plaintext bytes (still padded)."""
    return bytes.fromhex("".join(des_block(b, key_hex, "decrypt") for b in cipher_blocks))


# ---------------------------------------------------------------
# Self-test: python des_core.py
# ---------------------------------------------------------------
if __name__ == "__main__":
    key, plain = "133457799BBCDFF1", "0123456789ABCDEF"
    c = des_block(plain, key, "encrypt")
    assert c == "85E813540F0AB405", c
    assert des_block(c, key, "decrypt") == plain
    print("OK - matches the standard DES test vector:", c)