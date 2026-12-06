"""
DES (Data Encryption Standard) - the tables and the cipher are in des_core.py
(your DES file). This file turns one 64-bit block into steps for the web page.
Only the FIRST block is drawn, but every block is encrypted (ECB mode).
"""

import ciphers.des_core as core
from ciphers.trace import make_step


def bits(hex_text, group=None):
    return [int(b) for b in core.bits_to_str(core.hex_to_bits(hex_text), 1).replace(" ", "")]


def des(text, key, decrypt=False):
    """
    Text -> ciphertext hex, or ciphertext hex -> text.

    In simple words:
        - The key is 16 hex digits, or a text of at most 8 characters.
        - Text is padded (PKCS#7) and cut into 64-bit blocks.
    """
    key = key.strip()
    is_hex = len(key) == 16 and all(c in "0123456789abcdefABCDEF" for c in key)
    key_hex = core.parse_key(key, "hex" if is_hex else "text")

    if decrypt:
        blocks = core.parse_hex_blocks(text)
    else:
        blocks = core.bytes_to_blocks(core.pad_pkcs7(text.encode("utf-8")))

    mode = "decrypt" if decrypt else "encrypt"
    trace = core.des_block_trace(blocks[0], key_hex, mode)
    out_hex = "".join(core.des_block(b, key_hex, mode) for b in blocks)

    if decrypt:
        raw = bytes.fromhex(out_hex)
        plain = core.unpad_pkcs7(raw)
        if plain is None:
            raise ValueError("Wrong key, or this hex was not made with this key")
        result = plain.decode("utf-8", errors="replace")
    else:
        result = out_hex

    hx = core.bits_to_hex
    ks = trace["key_schedule"]
    note = f" (block 1 of {len(blocks)} is shown; the others follow the same steps)" if len(blocks) > 1 else ""

    steps = [
        make_step("Key schedule", "64-bit key -> PC-1 -> rotate halves -> PC-2 -> 16 round keys", "des",
                  {"kind": "keys", "key": key_hex, "keys": [hx(r["key"]) for r in ks["rounds"]]},
                  ["PC-1 drops the 8 parity bits and reorders the key to 56 bits",
                   "The 56 bits are split into two halves, C and D",
                   "Each round rotates both halves left by 1 or 2 bits",
                   "PC-2 picks 48 bits: that is the round key"
                   + ("; decryption uses them in reverse order" if decrypt else "")]),
        make_step("Initial permutation", f"The 64-bit block is shuffled once and split into L0 and R0{note}", "des",
                  {"kind": "ip", "input": trace["input_bits"], "ip": trace["ip"]},
                  [f"Input block: {blocks[0]}", f"After IP: {hx(trace['ip'])}",
                   f"L0 = {hx(trace['ip'][:32])} (left half), R0 = {hx(trace['ip'][32:])} (right half)"]),
    ]
    for rd in trace["rounds"]:
        n, f = rd["round"], rd["f"]
        steps.append(make_step(
            f"Round {n}", f"L{n} = R{n - 1},  R{n} = L{n - 1} XOR f(R{n - 1}, K{rd['key_index']})", "des",
            {"kind": "round", "n": n, "key_index": rd["key_index"], "L_in": rd["L_in"], "R_in": rd["R_in"],
             "key": rd["key"], "expanded": f["expanded"], "xored": f["xored"],
             "boxes": [{"bits": b["bits"], "row": b["row"], "col": b["col"], "value": b["value"], "out": b["out"]}
                       for b in f["boxes"]],
             "p_out": f["p_out"], "L_out": rd["L_out"], "R_out": rd["R_out"]},
            [f"Expand R{n - 1} from 32 to 48 bits, then XOR with round key K{rd['key_index']}",
             "Eight S-boxes turn each 6-bit group into 4 bits (outer bits pick the row, middle bits the column)",
             "The P-box shuffles the 32 result bits",
             f"XOR that with L{n - 1} to get the new right half R{n} = {hx(rd['R_out'])}"]))
    steps.append(make_step(
        "Swap and final permutation", "Swap the halves (R16 L16), then apply FP, the inverse of IP", "des",
        {"kind": "final", "pre": trace["pre_output"], "out": trace["out_bits"]},
        [f"R16 | L16 = {hx(trace['pre_output'])}", f"After FP: {trace['out_hex']}",
         "This is the output block" + (" (the same algorithm with reversed keys undid the encryption)" if decrypt else "")]))
    return result, steps


# --- Try it out ---
if __name__ == "__main__":
    encrypted = des("Hello", "secret12")[0]
    print("ciphertext:", encrypted)
    print("decrypted text:", des(encrypted, "secret12", decrypt=True)[0])
