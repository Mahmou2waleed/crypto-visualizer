// SCROLLING: the step card at the "reading point" is the active one.

function watchScroll(list, onChange) {
  const cards = [...list.children];
  let active = -1;
  let waiting = false;

  const lab = list.parentElement;
  const GAP = 16;                      // same as the "top" of the sticky machine

  const middle = card => { const r = card.getBoundingClientRect(); return r.top + r.height / 2; };
  // positions measured from the top of the animation section
  const place = card => middle(card) - lab.getBoundingClientRect().top;
  const usualLine = () => Math.max(window.innerHeight * (window.innerWidth <= 800 ? 0.8 : 0.5), place(cards[0]));
  // how far we have scrolled after the machine became fully visible
  const passed = () => Math.max(0, GAP - lab.getBoundingClientRect().top);

  // THE READING POINT starts on step 1 and slides down to the middle of the screen,
  // so step 1 stays active until you scroll past the full machine.
  const reading = s => s + Math.min(usualLine(), place(cards[0]) + s / 2);

  function activate(index) {
    if (index === active) return;
    if (active >= 0) cards[active].classList.remove("active");
    active = index;
    cards[active].classList.add("active");
    onChange(active);
  }

  function update() {
    waiting = false;
    if (document.body.classList.contains("present")) return;   // keys control the steps there
    const point = reading(passed());
    let best = 0;
    cards.forEach((card, i) => {
      if (Math.abs(place(card) - point) < Math.abs(place(cards[best]) - point)) best = i;
    });
    activate(best);
  }

  function onScroll() {
    if (!waiting) { waiting = true; requestAnimationFrame(update); }
  }

  function goTo(index, instant) {
    const i = Math.max(0, Math.min(cards.length - 1, index));
    if (document.body.classList.contains("present")) return activate(i);
    const target = place(cards[i]);
    const first = place(cards[0]);
    // the opposite of reading(): how far to scroll so that the point lands on this card
    let amount = (target - first) / 1.5;
    if (first + amount / 2 > usualLine()) amount = target - usualLine();
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollBy({ top: lab.getBoundingClientRect().top - GAP + amount, behavior: calm || instant ? "instant" : "smooth" });
    activate(i);
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  cards.forEach((card, i) => card.addEventListener("click", () => goTo(i)));
  activate(0);

  return {
    goTo,
    get index() { return active; },
    get length() { return cards.length; },
    stop() {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
    }
  };
}
