// MAIN: send the form to Python, then build the page from the answer.

const $ = id => document.getElementById(id);
const form = $("form");
const slug = form.dataset.slug;
let scroller = null;
let timer = null;
let redraw = null;      // draws the current step again (after the screen size changes)

const presenting = () => document.body.classList.contains("present");

function stopPlaying() {
  clearInterval(timer);
  timer = null;
  $("play").textContent = "Play";
}

async function run(event) {
  if (event) event.preventDefault();
  stopPlaying();
  const values = Object.fromEntries(new FormData(form));
  values.decrypt = values.mode === "decrypt";

  let answer;
  try {
    const response = await fetch(`/api/${slug}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(values)
    });
    answer = await response.json();
  } catch {
    answer = { error: "Could not reach the server. Check that app.py is still running." };
  }

  $("error").hidden = !answer.error;
  $("lab").hidden = Boolean(answer.error);
  if (answer.error) { $("error").textContent = answer.error; return; }
  show(answer, values);
  if (event) $("lab").scrollIntoView();
}

function show({ result, steps }, values) {
  if (scroller) scroller.stop();

  $("steps").replaceChildren(...steps.map((step, number) => {
    const card = el("li");
    card.tabIndex = 0;
    const details = el("ul");
    details.append(...step.details.map(line => el("li", "", line)));
    const heading = el("h3", "", step.title);
    heading.prepend(el("span", "number", `${number + 1}. `));
    card.append(heading, details, el("p", "formula-line", step.explanation));
    card.addEventListener("keydown", e => { if (e.key === "Enter") card.click(); });
    return card;
  }));
  $("result").textContent = result;
  $("reverse").textContent = values.decrypt ? "Encrypt this result" : "Decrypt this result";
  $("reverse").onclick = () => {
    form.elements.text.value = result;
    form.elements.mode.value = values.decrypt ? "encrypt" : "decrypt";
    form.scrollIntoView();
    run();
  };

  // the paper tape: one slot for every character of the result
  const slots = [...result].map(() => el("span"));
  $("tape").replaceChildren(...slots);
  let before = new Set();

  const render = index => {
    const view = messageView(slug, steps, index, values);
    $("source").replaceChildren(...view.units.map((unit, i) =>
      el("span", view.on.has(i) ? "on" : "", unit === " " ? "␣" : unit)));
    const first = $("source").querySelector(".on");
    if (first) $("source").scrollLeft += first.getBoundingClientRect().left
      - $("source").getBoundingClientRect().left - $("source").clientWidth / 2;
    draw($("visual"), steps, index, values, presenting() ? 1.8 : 1);
    const known = revealed(slug, result, steps, index, values);
    slots.forEach((slot, i) => {
      const text = known.has(i) ? (result[i] === " " ? "␣" : result[i]) : "";
      slot.textContent = text;
    });
    // new letters fly from the machine down onto the tape
    const fresh = [...known].filter(i => !before.has(i) && result[i] !== " ");
    if (fresh.length <= 12) flyAll($("visual").querySelectorAll(".src"), fresh.map(i => slots[i]));
    before = known;
    $("counter").textContent = `Step ${index + 1} of ${steps.length}`;
    $("progress").value = (index + 1) / steps.length;
  };
  scroller = watchScroll($("steps"), render);
  redraw = () => { before = new Set([...Array(result.length).keys()]); render(scroller.index); };
}

$("prev").onclick = () => { stopPlaying(); scroller.goTo(scroller.index - 1); };
$("next").onclick = () => { stopPlaying(); scroller.goTo(scroller.index + 1); };
$("play").onclick = () => {
  if (timer) return stopPlaying();
  if (scroller.index === scroller.length - 1) scroller.goTo(0);
  else scroller.goTo(scroller.index);
  let target = scroller.index;
  $("play").textContent = "Pause";
  timer = setInterval(() => {
    if (target >= scroller.length - 1) return stopPlaying();
    scroller.goTo(++target);
  }, Number($("speed").value));
};
window.addEventListener("wheel", stopPlaying, { passive: true });
window.addEventListener("touchstart", e => { if (!e.target.closest(".controls")) stopPlaying(); }, { passive: true });

if ($("random")) {
  $("random").onclick = () => {
    // a new random key with the same length as the message
    const length = form.elements.mode.value === "decrypt"
      ? Math.floor(form.elements.text.value.length / 2)
      : new TextEncoder().encode(form.elements.text.value).length;
    const numbers = crypto.getRandomValues(new Uint32Array(length));
    form.elements.key.value = [...numbers].map(n => ABC[n % 26]).join("");
  };
}

// PRESENTATION MODE: the machine fills the screen and the keyboard moves the steps.
function setPresent(on) {
  if (on === presenting()) return;
  const index = scroller.index;
  document.body.classList.toggle("present", on);
  $("present").textContent = on ? "Exit" : "Present";
  $("present").blur();
  if (on) document.documentElement.requestFullscreen?.().catch(() => {});
  else {
    if (document.fullscreenElement) document.exitFullscreen();
    scroller.goTo(index, true);
  }
  redraw();
}
$("present").onclick = () => setPresent(!presenting());
document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) setPresent(false); });
document.addEventListener("keydown", event => {
  if (!presenting()) return;
  const moves = { ArrowRight: 1, ArrowDown: 1, PageDown: 1, ArrowLeft: -1, ArrowUp: -1, PageUp: -1 };
  if (event.key === "Escape") setPresent(false);
  else if (event.key === " ") $("play").click();
  else if (event.key in moves) { stopPlaying(); scroller.goTo(scroller.index + moves[event.key]); }
  else return;
  event.preventDefault();
});
let resizing = null;
window.addEventListener("resize", () => { clearTimeout(resizing); resizing = setTimeout(() => redraw && redraw(), 150); });

form.addEventListener("submit", run);
run();
