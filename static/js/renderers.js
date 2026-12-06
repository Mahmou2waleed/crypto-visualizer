// DRAWING: one function for each "visual" type sent by Python.

const ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";

// Small helper: creates an element. textContent keeps user input safe.
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function box(className, children) {
  const node = el("div", className);
  node.append(...children);
  return node;
}

function tile(letter, role, note) {
  const node = el("div", "tile pop " + role, letter);
  if (note !== undefined) node.append(el("small", "", note));
  return node;
}

const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

// MOTION: a copy of a letter travels from one element to another.
function fly(from, to, text, delay = 0) {
  if (calm() || !from || !to) return;
  const a = from.getBoundingClientRect();
  const b = to.getBoundingClientRect();
  if (!a.width || !b.width) return;
  const ghost = el("div", "ghost", text);
  ghost.style.left = `${a.left + a.width / 2 - 17}px`;
  ghost.style.top = `${a.top + a.height / 2 - 17}px`;
  document.body.append(ghost);
  to.classList.add("waiting");
  const x = b.left + b.width / 2 - a.left - a.width / 2;
  const y = b.top + b.height / 2 - a.top - a.height / 2;
  const done = () => { ghost.remove(); to.classList.remove("waiting"); };
  ghost.animate([
    { transform: "translate(0, 0) scale(1.2)" },
    { transform: `translate(${x / 2}px, ${y / 2 - 45}px) scale(1.4)`, offset: .5 },
    { transform: `translate(${x}px, ${y}px) scale(.8)` }
  ], { duration: 550, delay, easing: "ease-in-out", fill: "both" }).finished.then(done, done);
}

function flyAll(sources, targets) {
  if (!sources.length) return;
  targets.forEach((target, i) =>
    fly(sources[Math.min(i, sources.length - 1)], target, target.textContent, i * 60));
}

function svg(tag, attributes = {}, text) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
  if (text !== undefined) node.textContent = text;
  return node;
}

// THE CIPHER WHEEL: outer ring = input, inner ring = output. The inner ring turns.
function makeWheel() {
  const root = svg("svg", { viewBox: "-200 -200 400 400", class: "wheel", role: "img", "aria-label": "Cipher wheel" });
  const inner = svg("g", { class: "turn" });
  const pointer = svg("g", { class: "turn" });
  inner.append(svg("circle", { r: 140, class: "disc-inner" }));
  const outerLetters = [], innerLetters = [];
  root.append(svg("circle", { r: 196, class: "disc-outer" }));
  [...ABC].forEach((letter, i) => {
    const angle = `rotate(${i * 360 / 26})`;
    const o = svg("text", { transform: angle, y: -162, class: "outer" }, letter);
    const n = svg("text", { transform: angle, y: -115, class: "inner" }, letter);
    outerLetters.push(o); innerLetters.push(n);
    root.append(o); inner.append(n);
  });
  pointer.append(svg("rect", { x: -17, y: -186, width: 34, height: 92, rx: 17, class: "window" }));
  const middle = svg("text", { y: 12, class: "hub-text" });
  root.append(inner, pointer, svg("circle", { r: 82, class: "hub" }), middle);

  let ring = 0, hand = 0;
  const nearest = (from, to) => from + ((((to - from) % 360) + 540) % 360) - 180;   // shortest turn
  return {
    node: root,
    set(input, shift, label) {
      const x = ABC.indexOf(input);
      const y = ((x + shift) % 26 + 26) % 26;
      ring = nearest(ring, -shift * 360 / 26);
      hand = nearest(hand, x * 360 / 26);
      inner.style.transform = `rotate(${ring}deg)`;
      pointer.style.transform = `rotate(${hand}deg)`;
      outerLetters.forEach((t, i) => t.classList.toggle("on", i === x));
      innerLetters.forEach((t, i) => t.classList.toggle("on", i === y));
      middle.textContent = label;
    }
  };
}

// WIRES: used by Affine and Monoalphabetic.
function wires(input, output, table) {
  const root = svg("svg", { viewBox: "0 0 520 150", class: "wires" });
  const at = i => 10 + i * 20;
  const path = (a, b, cls) => svg("path", { d: `M${at(a)} 34 C ${at(a)} 90, ${at(b)} 60, ${at(b)} 116`, class: cls, pathLength: 1 });
  if (table) for (const [from, to] of Object.entries(table)) root.append(path(ABC.indexOf(from), ABC.indexOf(to), "faint"));
  const x = ABC.indexOf(input), y = ABC.indexOf(output);
  if (input) root.append(path(x, y, "live"));
  [...ABC].forEach((letter, i) => {
    root.append(svg("circle", { cx: at(i), cy: 34, r: 4, class: i === x ? "plug in" : "plug" }),
                svg("circle", { cx: at(i), cy: 116, r: 4, class: i === y ? "plug out" : "plug" }),
                svg("text", { x: at(i), y: 20, class: i === x ? "in" : "" }, letter),
                svg("text", { x: at(i), y: 138, class: i === y ? "out" : "" }, letter));
  });
  return root;
}

function lampboard(lit) {
  return box("lamps", ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"].map(row =>
    box("lamp-row", [...row].map(l => el("span", l === lit ? "lit" : "", l)))));
}

function drawLetters(data) {
  if (data.table) {
    return [wires("", "", data.table), el("p", "work", "Each top letter is wired to one bottom letter.")];
  }
  if (data.a_inv !== undefined) {
    return [box("flow", [tile(data.a, "key", "a"), el("span", "op", "×"),
                         tile(data.a_inv, "key", "inverse"), el("span", "op", "≡ 1 (mod 26)")])];
  }
  const input = data.input.toUpperCase(), output = data.output.toUpperCase();
  const out = tile(data.output, "cipher src", data.y);
  return [box("flow", [tile(data.input, "plain", data.x), el("span", "op", "→"), out]),
          wires(input, output), lampboard(output)];
}

// Vigenère keeps the same wheel on screen so that it can really turn.
let wheelScene = null;
function drawWheel(target, data) {
  if (!wheelScene || !target.contains(wheelScene.node)) {
    const wheel = makeWheel();
    const cards = el("div", "flow");
    wheelScene = { wheel, cards, node: box("scene", [cards, wheel.node]) };
    target.replaceChildren(wheelScene.node);
    wheel.node.getBoundingClientRect();        // lets the first turn animate
  }
  const { wheel, cards } = wheelScene;
  wheel.set(data.input.toUpperCase(), data.signed_shift, `key ${data.key}`);
  cards.replaceChildren(tile(data.input, "plain", data.x), el("span", "op", `shift ${data.shift}`),
                        tile(data.output, "cipher src"));
}

function drawBits(data) {
  const rows = [["Input", data.input, "plain"], ["Key", data.key, "key"], ["XOR", data.output, "cipher"]];
  const cells = [];
  for (const [label, bits, role] of rows) {
    cells.push(el("span", role, label));
    [...bits].forEach((bit, i) => {
      const cell = el("b", `drop ${role}${bit === "1" ? " one" : ""}${role === "cipher" ? " src" : ""}`, bit);
      cell.style.animationDelay = `${(role === "plain" ? 0 : role === "key" ? 250 : 600) + i * 45}ms`;
      cells.push(cell);
    });
  }
  return [box("bits", cells), el("p", "work", "Same bits give 0. Different bits give 1.")];
}

function gridBox(rows, cols, content) {
  const grid = el("div", "grid");
  grid.style.gridTemplateColumns = `repeat(${cols}, 36px)`;
  for (let r = 0; r < rows; r++)
    for (let c = 0; c < cols; c++) grid.append(content(r, c));
  return box("scroller", [grid]);
}

function drawRail(steps, index, values) {
  const now = steps[index].data;
  const done = new Map(steps.slice(0, index + 1).map(s => [`${s.data.row},${s.data.col}`, s.data.char]));
  // the zigzag path: all positions, so empty places are visible
  const path = new Set(steps.map(s => `${s.data.row},${s.data.col}`));
  return [gridBox(now.rows, now.cols, (r, c) => {
    const spot = `${r},${c}`;
    const current = r === now.row && c === now.col;
    let char = done.has(spot) ? done.get(spot) : (path.has(spot) ? "·" : "");
    const cls = current ? "cell now src" : done.has(spot) ? "cell filled" : "cell";
    const cell = el("div", cls, char === " " ? "␣" : char);
    if (!path.has(spot)) cell.style.visibility = "hidden";
    return cell;
  })];
}

function drawColumns(steps, index, values) {
  const now = steps[index].data;
  const visible = values.decrypt ? steps.slice(0, index + 1) : steps;
  const columns = new Map(visible.map(s => [s.data.column, s.data.letters]));
  return [gridBox(now.rows + 1, now.cols, (r, c) => {
    if (r === 0) return el("div", "cell head-cell", values.key.trim()[c]);
    const letter = columns.has(c) ? columns.get(c)[r - 1] : "";
    const cls = c === now.column ? "cell now pop src" : letter ? "cell filled" : "cell";
    return el("div", cls, letter);
  }), el("p", "work", "The amber numbers are the key. Columns are used in the order 1, 2, 3…")];
}

function matrixBox(rows, role) {
  const node = el("div", "matrix " + role);
  node.style.gridTemplateColumns = `repeat(${rows[0].length}, auto)`;
  for (const row of rows) for (const value of row) node.append(el("span", "", value));
  return node;
}

function drawMatrix(data) {
  if (data.inverse) {
    return [el("p", "work", "Key matrix"), matrixBox(data.key, "key"),
            el("p", "work", "Inverse key mod 26"), matrixBox(data.inverse, "key")];
  }
  const column = list => list.map(v => [v]);
  const letters = list => column(list.map(v => ABC[v]));
  const work = data.matrix.map((row, i) => el("div", "",
    row.map((v, j) => `${v}×${data.vector[j]}`).join(" + ") + ` → mod 26 = ${data.output[i]}`));
  work.forEach((line, i) => { line.className = "drop"; line.style.animationDelay = `${i * 300}ms`; });
  return [
    box("flow", [matrixBox(data.matrix, "key"), el("span", "op", "×"),
                 matrixBox(column(data.vector), "plain"), el("span", "op", "="),
                 matrixBox(column(data.output), "cipher pop")]),
    box("flow", [matrixBox(letters(data.vector), "plain"), el("span", "op", "becomes"),
                 matrixBox(letters(data.output), "cipher src")]),
    box("work", work)];
}

// FIT: shrink (or enlarge) the drawing until it fits inside the machine.
function fit(target, largest = 1) {
  const scene = target.querySelector(".scene");
  if (!scene) return;
  let zoom = largest;
  scene.style.zoom = zoom;
  const wide = box => box.scrollWidth > box.clientWidth + 1;
  const tooBig = () => target.scrollHeight > target.clientHeight + 1 || wide(target)
    || (zoom > 1 && [...scene.querySelectorAll(".scroller")].some(wide));   // never enlarge into a scrollbar
  while (zoom > 0.45 && tooBig()) {
    zoom -= 0.05;
    scene.style.zoom = zoom;
  }
}

// THE ORIGINAL MESSAGE: which characters is the current step working on?
function messageView(slug, steps, index, values) {
  const data = steps[index].data;
  let units = [...values.text];
  const on = new Set();

  if (slug === "vernam") {
    if (values.decrypt) units = values.text.replace(/\s/g, "").match(/../g) || [];
    else units = units.flatMap(c => Array(new TextEncoder().encode(c).length).fill(c));
    on.add(index);
  } else if (slug === "rail-fence") {
    on.add(data.source_index);
  } else if (slug === "row-transposition") {
    const text = values.text.replace(/ /g, "").toUpperCase();
    units = [...text.padEnd(data.rows * data.cols, "X")];
    for (let r = 0; r < data.rows; r++) on.add(values.decrypt ? index * data.rows + r : r * data.cols + data.column);
  } else if (slug === "playfair") {
    units = steps.filter(s => s.data.pair).flatMap(s => [...s.data.pair.toUpperCase()]);
    if (data.pair) { const k = steps.slice(0, index).filter(s => s.data.pair).length; on.add(2 * k); on.add(2 * k + 1); }
  } else if (slug === "des") {
    if (values.decrypt) units = values.text.replace(/\s/g, "").match(/.{1,2}/g) || [];
  } else if (slug === "hill") {
    units = [...values.text.toUpperCase().replace(/[^A-Z]/g, "")];
    const n = (steps.find(s => s.data.vector)).data.vector.length;
    while (units.length % n) units.push("Z");
    if (data.vector) {
      const block = steps.slice(0, index).filter(s => s.data.vector).length;
      for (let i = 0; i < n; i++) on.add(block * n + i);
    }
  } else if (data.input !== undefined) {
    // letter ciphers: step number k works on the k-th letter of the message
    const k = steps.slice(0, index).filter(s => s.data.input !== undefined).length;
    const letters = units.map((c, i) => /[a-z]/i.test(c) ? i : -1).filter(i => i >= 0);
    on.add(letters[k]);
  }
  return { units, on };
}

// PLAYFAIR: the 5x5 square with the two letters and their result marked.
function drawPlayfair(data) {
  const cells = [];
  data.matrix.forEach((row, r) => row.forEach((letter, c) => {
    let cls = "cell";
    if (data.pos1) {
      const mine = (r === data.pos1[0] && c === data.pos1[1]) || (r === data.pos2[0] && c === data.pos2[1]);
      if (mine) cls += " now";
      else if (data.out && data.out.includes(letter)) cls += " filled";
    }
    cells.push(el("div", cls, letter.toUpperCase()));
  }));
  const grid = el("div", "grid square");
  grid.style.gridTemplateColumns = "repeat(5, 46px)";
  grid.append(...cells);
  if (!data.pair) return [grid, el("p", "work", "I and J share one cell.")];
  const a = data.pair.toUpperCase(), o = data.out.toUpperCase();
  return [box("flow", [tile(a[0], "plain"), tile(a[1], "plain"), el("span", "op", "→"),
                       tile(o[0], "cipher src"), tile(o[1], "cipher src")]),
          grid, el("p", "work", data.rule + ": the red cells are the pair; the outlined cells are the result.")];
}

// DES: bit rows, S-box chips and the Feistel swap.
const hex = list => { let s = ""; for (let i = 0; i < list.length; i += 4) s += parseInt(list.slice(i, i + 4).join(""), 2).toString(16); return s.toUpperCase(); };

function bitRow(label, list, role, group) {
  // lines of at most 48 bits, so the cells stay big enough to read
  const lines = [];
  for (let s = 0; s < list.length; s += 48) lines.push(list.slice(s, s + 48));
  const rows = lines.map((line, k) => box("bitcells", line.map((b, i) => {
    const cell = el("b", b ? "one" : "", b);
    if (group && i % group === 0 && i) cell.style.marginLeft = "6px";
    return cell;
  })));
  return box("bitrow " + role, [
    box("bithead", [el("span", "bitlabel", label), el("span", "bithex", hex(list))]), ...rows]);
}

function drawDes(data) {
  if (data.kind === "keys") {
    return [el("p", "work", "64-bit key: " + data.key),
            box("keylist", data.keys.map((k, i) => box("pop", [el("small", "", `K${i + 1}`), el("code", "key", k)])))];
  }
  if (data.kind === "ip") {
    return [bitRow("Input", data.input, "plain", 8), el("span", "op", "IP ↓"),
            bitRow("After IP", data.ip, "key", 8),
            box("flow", [box("halves", [el("small", "", "L0"), el("b", "plain", hex(data.ip.slice(0, 32)))]),
                         box("halves", [el("small", "", "R0"), el("b", "plain", hex(data.ip.slice(32)))])])];
  }
  if (data.kind === "final") {
    return [bitRow("R16 | L16", data.pre, "plain", 8), el("span", "op", "FP ↓"), bitRow("Output", data.out, "cipher", 8)];
  }
  const n = data.n;
  const chips = data.boxes.map((b, i) => {
    const chip = el("div", "sbox pop");
    chip.style.animationDelay = `${i * 70}ms`;
    chip.append(el("small", "", `S${i + 1}`), el("code", "plain", b.bits.join("")),
                el("small", "", `row ${b.row}, col ${b.col}`), el("b", "cipher", b.out.join("")));
    return chip;
  });
  return [
    box("flow", [box("halves", [el("small", "", `L${n - 1}`), el("b", "plain", hex(data.L_in))]),
                 box("halves", [el("small", "", `R${n - 1}`), el("b", "plain", hex(data.R_in))]),
                 box("halves", [el("small", "", `K${data.key_index}`), el("b", "key", hex(data.key))])]),
    bitRow(`E(R${n - 1})`, data.expanded, "plain", 6),
    bitRow(`⊕ K${data.key_index}`, data.xored, "key", 6),
    box("sboxes", chips),
    bitRow("P-box", data.p_out, "cipher", 8),
    box("flow", [box("halves", [el("small", "", `L${n} = R${n - 1}`), el("b", "plain", hex(data.L_out))]),
                 box("halves", [el("small", "", `R${n} = L${n - 1} ⊕ f`), el("b", "cipher src", hex(data.R_out))])])];
}

// Picks the right drawing for one step.
function draw(target, steps, index, values, largest = 1) {
  const { visual, data } = steps[index];
  if (data.signed_shift !== undefined) {
    drawWheel(target, data);
    return fit(target, largest);
  }
  let parts;
  if (visual === "letters") parts = drawLetters(data);
  else if (visual === "bits") parts = drawBits(data);
  else if (visual === "matrix") parts = drawMatrix(data);
  else if (visual === "playfair") parts = drawPlayfair(data);
  else if (visual === "des") parts = drawDes(data);
  else if ("column" in data) parts = drawColumns(steps, index, values);
  else parts = drawRail(steps, index, values);
  target.replaceChildren(box("scene", parts));
  fit(target, largest);

  for (const wide of target.querySelectorAll(".scroller")) {    // keep wide drawings in view
    const current = wide.querySelector(".now");
    if (current) wide.scrollLeft += current.getBoundingClientRect().left - wide.getBoundingClientRect().left - wide.clientWidth / 2;
  }
  if (visual === "grid" && !("column" in data)) {
    fly(document.querySelector("#source .on"), target.querySelector(".cell.now"), data.char === " " ? "␣" : data.char);
  }
}

// Which characters of the final result are known after step `index`?
function revealed(slug, result, steps, index, values) {
  const done = steps.slice(0, index + 1);
  const known = new Set();
  if (index === steps.length - 1) {
    [...result].forEach((_, i) => known.add(i));
  } else if (slug === "des") {
    // the whole ciphertext appears only after the last step
  } else if (slug === "playfair") {
    const count = done.filter(s => s.data.pair).length * 2;
    for (let i = 0; i < count; i++) known.add(i);
  } else if (slug === "rail-fence") {
    done.forEach(s => known.add(s.data.output_index));
  } else if (slug === "row-transposition") {
    done.forEach((s, turn) => {
      const { rows, cols, column } = s.data;
      for (let r = 0; r < rows; r++) known.add(values.decrypt ? r * cols + column : turn * rows + r);
    });
  } else {
    let count;
    if (slug === "hill") count = done.filter(s => s.data.vector).reduce((n, s) => n + s.data.vector.length, 0);
    else if (slug === "vernam") count = done.length * (values.decrypt ? 1 : 2);
    else count = done.filter(s => s.data.input).length;
    let used = 0;
    [...result].forEach((char, i) => {
      const counts = slug === "hill" || slug === "vernam" || /[a-z]/i.test(char);
      if (counts && used < count) { known.add(i); used++; }
      else if (!counts && used < count) known.add(i);
    });
  }
  return known;
}
