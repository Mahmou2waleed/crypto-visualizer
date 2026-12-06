// HOME DEMO: the wheel encrypts your word one letter at a time (a Caesar shift).

const wheel = makeWheel();
const lamps = document.createElement("div");
document.getElementById("demo").append(wheel.node, lamps);

const word = document.getElementById("word");
const dial = document.getElementById("shift");
const tape = document.getElementById("demo-tape");
let position = 0;

function tick() {
  const letters = word.value.toUpperCase().replace(/[^A-Z]/g, "") || "A";
  const shift = Number(dial.value);
  document.getElementById("shift-value").textContent = shift;
  position = position % letters.length;
  const input = letters[position];
  const output = ABC[(ABC.indexOf(input) + shift) % 26];
  wheel.set(input, shift, `${input} → ${output}`);
  lamps.replaceChildren(lampboard(output));
  tape.replaceChildren(...[...letters].map((l, i) =>
    el("span", i === position ? "on" : "", i <= position ? ABC[(ABC.indexOf(l) + shift) % 26] : "")));
}

word.addEventListener("input", () => { position = 0; tick(); });
dial.addEventListener("input", tick);
tick();
if (!calm()) setInterval(() => { position++; tick(); }, 1400);
