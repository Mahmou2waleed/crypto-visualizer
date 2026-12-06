"""
CRYPTO VISUALIZER - Flask app
Run:   python app.py      then open  http://127.0.0.1:5000
"""

from flask import Flask, abort, jsonify, render_template, request

from ciphers.vigenere import vigenere
from ciphers.affine import affine
from ciphers.monoalphabetic import monoalphabetic
from ciphers.vernam import vernam
from ciphers.rail_fence import rail_fence
from ciphers.row_transposition import row_transposition
from ciphers.hill import hill
from ciphers.playfair import playfair
from ciphers.des import des

app = Flask(__name__)
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0      # browser always loads the newest CSS/JS
MAX_LENGTH = 60      # long messages would create too many step cards


def read_number(value, name):
    """Turns form text into a whole number, with a clear error message."""
    try:
        return int(value)
    except ValueError:
        raise ValueError(f"{name} must be a whole number")


def read_matrix(value):
    """'3 3; 2 5'  ->  [[3, 3], [2, 5]]   (rows are separated by ;)"""
    return [[read_number(v, "Every matrix value") for v in row.split()]
            for row in value.split(";") if row.strip()]


def field(name, label, default):
    return {"name": name, "label": label, "default": default}


# Everything the pages need to know about each cipher.
# "run" receives (text, form values, decrypt) and returns (result, steps).
ALGORITHMS = {
    "vigenere": {
        "name": "Vigenère", "family": "Substitution",
        "about": "A keyword gives a different shift to each letter.",
        "formula": "c = (p + k) mod 26",
        "sample": "We are discovered",
        "fields": [field("key", "Keyword", "KEY")],
        "run": lambda t, f, d: vigenere(t, f["key"], d),
    },
    "affine": {
        "name": "Affine", "family": "Substitution",
        "about": "Each letter's number is multiplied by a, then shifted by b.",
        "formula": "c = (a·p + b) mod 26",
        "sample": "Hello",
        "fields": [field("a", "a (coprime with 26)", "5"), field("b", "b", "8")],
        "run": lambda t, f, d: affine(t, read_number(f["a"], "a"),
                                      read_number(f["b"], "b"), d),
    },
    "monoalphabetic": {
        "name": "Monoalphabetic", "family": "Substitution",
        "about": "A scrambled alphabet gives every letter one fixed replacement.",
        "formula": "c = table[p]",
        "sample": "Hello world",
        "fields": [field("key", "Cipher alphabet (26 letters)", "QWERTYUIOPASDFGHJKLZXCVBNM")],
        "run": lambda t, f, d: monoalphabetic(t, f["key"], d),
    },
    "hill": {
        "name": "Hill", "family": "Substitution",
        "about": "Blocks of letters are multiplied by a key matrix.",
        "formula": "C = K·P mod 26",
        "sample": "ACTCATDOG",
        "fields": [field("matrix", "Key matrix (rows separated by ;)", "6 24 1; 13 16 10; 20 17 15")],
        "run": lambda t, f, d: hill(t, read_matrix(f["matrix"]), d),
    },
    "playfair": {
        "name": "Playfair", "family": "Digraph substitution",
        "about": "Letters are encrypted in pairs using a 5x5 key square.",
        "formula": "row, column or rectangle rule",
        "sample": "instruments",
        "fields": [field("key", "Keyword", "Monarchy")],
        "run": lambda t, f, d: playfair(t, f["key"], d),
    },
    "vernam": {
        "name": "Vernam", "family": "Stream",
        "about": "Every byte of the message is XORed with a byte of the key.",
        "formula": "c = p XOR k",
        "sample": "HELLO",
        "fields": [field("key", "Key (same length as the message)", "XMCKL")],
        "run": lambda t, f, d: vernam(t, f["key"], d),
    },
    "rail-fence": {
        "name": "Rail Fence", "family": "Transposition",
        "about": "Letters are written in a zigzag and read rail by rail.",
        "formula": "write zigzag, read rows",
        "sample": "WEAREDISCOVERED",
        "fields": [field("rails", "Number of rails (2 to 10)", "3")],
        "run": lambda t, f, d: rail_fence(t, read_number(f["rails"], "Rails"), d),
    },
    "row-transposition": {
        "name": "Row Transposition", "family": "Transposition",
        "about": "Letters are written in rows and read by columns in key order.",
        "formula": "write rows, read columns",
        "sample": "ATTACKPOSTPONEDUNTILTWOAM",
        "fields": [field("key", "Column order", "4312567")],
        "run": lambda t, f, d: row_transposition(t, f["key"].strip(), d),
    },
    "des": {
        "name": "DES", "family": "Block (Feistel)",
        "about": "A 64-bit block goes through 16 Feistel rounds with S-boxes.",
        "formula": "Rᵢ = Lᵢ₋₁ ⊕ f(Rᵢ₋₁, Kᵢ)",
        "sample": "Hello",
        "fields": [field("key", "Key: 16 hex digits or up to 8 characters", "secret12")],
        "run": lambda t, f, d: des(t, f["key"], d),
    },
}


HOW_IT_WORKS = {
    'vigenere': ['Write the keyword repeatedly under the message', 'Each key letter says how far to turn the wheel', 'Add the shift to encrypt, subtract it to decrypt'],
    'affine': ['Turn each letter into a number from 0 to 25', 'Multiply by a, add b, keep the remainder mod 26', 'Decrypt with the inverse of a'],
    'monoalphabetic': ['The key is a scrambled alphabet', 'Every letter is wired to one replacement', 'Letter frequencies stay visible, so it can be broken'],
    'hill': ['Cut the message into blocks of 2 or 3 letters', 'Multiply the key matrix by each block, mod 26', 'Decrypt with the inverse matrix'],
    'playfair': ['Build a 5x5 square from the keyword', 'Split the message into pairs (X between double letters)', 'Apply the row, column or rectangle rule to each pair'],
    'des': ['Make 16 round keys from the key', 'Shuffle the block, split it into left and right halves', 'Run 16 Feistel rounds, then the final permutation'],
    'vernam': ['The key is as long as the message', 'XOR each message byte with a key byte', 'XOR with the same key again to get the message back'],
    'rail-fence': ['Write the message in a zigzag over the rails', 'Read the rails from top to bottom', 'Letters keep their identity and only change place'],
    'row-transposition': ['Write the message in rows under the key', 'Read the columns in the order of the key numbers', 'X fills any empty places']}


def run_cipher(slug, text, values, decrypt):
    """Validates the input and runs one cipher."""
    if not text.strip():
        raise ValueError("Type a message first")
    limit = MAX_LENGTH * 2 if slug in ("vernam", "des") and decrypt else MAX_LENGTH
    if len(text) > limit:
        raise ValueError(f"Keep the message under {limit} characters")
    if slug == "rail-fence" and read_number(values["rails"], "Rails") > 10:
        raise ValueError("Use at most 10 rails")
    result, steps = ALGORITHMS[slug]["run"](text, values, decrypt)
    if not steps or not result:
        raise ValueError("The message has nothing this cipher can process")
    return result, steps


@app.route("/")
def index():
    cards = []
    for slug, info in ALGORITHMS.items():
        values = {f["name"]: f["default"] for f in info["fields"]}
        output = run_cipher(slug, info["sample"], values, False)[0]
        cards.append((slug, info, output))
    return render_template("index.html", cards=cards)


@app.route("/cipher/<slug>")
def visualizer(slug):
    if slug not in ALGORITHMS:
        abort(404)
    return render_template("visualizer.html", slug=slug, info=ALGORITHMS[slug],
                           algorithms=ALGORITHMS, how=HOW_IT_WORKS[slug])


@app.post("/api/<slug>")
def api(slug):
    if slug not in ALGORITHMS:
        abort(404)
    body = request.get_json(silent=True) or {}
    values = {f["name"]: str(body.get(f["name"], ""))[:200]
              for f in ALGORITHMS[slug]["fields"]}
    try:
        result, steps = run_cipher(slug, str(body.get("text", "")), values,
                                   bool(body.get("decrypt")))
    except ValueError as error:
        return jsonify(error=str(error)), 400
    return jsonify(result=result, steps=steps)


if __name__ == "__main__":
    app.run()
