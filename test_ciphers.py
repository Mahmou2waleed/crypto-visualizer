from ciphers.vigenere import vigenere
from ciphers.affine import affine
from ciphers.monoalphabetic import monoalphabetic
from ciphers.vernam import vernam
from ciphers.rail_fence import rail_fence
from ciphers.row_transposition import row_transposition
from ciphers.hill import hill


def check(function, plain, key, expected):
    """Checks the known answer, then checks that decryption returns the message."""
    encrypted, steps = function(plain, *key)
    assert encrypted == expected, (function.__name__, encrypted)
    assert function(encrypted, *key, decrypt=True)[0] == plain
    assert steps
    print("OK", function.__name__, "->", encrypted)


check(vigenere, "We are", ("KEY",), "Gi ybi")
check(affine, "Hello", (5, 8), "Rclla")
check(monoalphabetic, "HELLO WORLD", ("QWERTYUIOPASDFGHJKLZXCVBNM",), "ITSSG VGKSR")
check(vernam, "HELLO", ("XMCKL",), "10080F0703")
check(rail_fence, "WEAREDISCOVERED", (3,), "WECRERDSOEEAIVD")
check(row_transposition, "ATTACKPOSTPONEDUNTILTWOAMXYZ", ("4312567",),
      "TTNAAPTMTSUOAODWCOIXKNLYPETZ")
check(hill, "ACT", ([[6, 24, 1], [13, 16, 10], [20, 17, 15]],), "POH")
check(hill, "HELP", ([[3, 3], [2, 5]],), "HIAT")

from ciphers.playfair import playfair
from ciphers.des import des

encrypted = playfair("instruments", "Monarchy")[0]
assert encrypted == "GATLMZCLRQTX", encrypted
assert playfair(encrypted, "Monarchy", decrypt=True)[0] == "INSTRUMENTSZ"
print("OK playfair ->", encrypted)

from ciphers.des_core import des_block
assert des_block("0123456789ABCDEF", "133457799BBCDFF1") == "85E813540F0AB405"
encrypted, steps = des("Hello, DES!", "secret12")
assert des(encrypted, "secret12", decrypt=True)[0] == "Hello, DES!" and len(steps) == 19
print("OK des ->", encrypted)
