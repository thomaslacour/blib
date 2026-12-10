/* Festival BLIB: small enhancements. The page works without them. */

/* ---- Responsive nav: inline when it fits, popover otherwise ---- */
const header = document.querySelector(".site-header");
const inner = header.querySelector(".header-inner");
const menu = document.getElementById("site-menu");
let lastWidth = 0;
function layoutNav() {
  const width = inner.clientWidth;
  if (!header.classList.contains("is-wide") && width <= lastWidth) return;
  lastWidth = width;
  const wasOpen = menu.matches(":popover-open");
  header.classList.add("is-wide", "is-measuring");
  menu.removeAttribute("popover");
  if (inner.scrollWidth > inner.clientWidth) {
    header.classList.remove("is-wide");
    menu.setAttribute("popover", "auto");
    if (wasOpen) menu.showPopover();
  }
  requestAnimationFrame(() => header.classList.remove("is-measuring"));
}
new ResizeObserver(layoutNav).observe(inner);
menu.addEventListener("click", e => {
  if (e.target.closest("a") && menu.matches(":popover-open")) menu.hidePopover();
});

/* ---- Countdown to params.start ---- */
const countdown = document.getElementById("countdown");
if (countdown) {
  const days = Math.ceil((new Date(countdown.dataset.start) - Date.now()) / 864e5);
  const out = countdown.querySelector("b");
  if (days > 0) {
    out.textContent = days;
    countdown.hidden = false;
  }
}

/* ---- Programme filters ----
   Each row: everything selected by default ("Tous").
   From "Tous", a click keeps only that chip; then clicks add or remove chips;
   removing the last one, or clicking "Tous", selects everything again. */
const filters = document.getElementById("filters");
if (filters) {
  const list = document.getElementById("events");
  const count = document.getElementById("result-count");
  const apply = () => {
    const data = new FormData(filters);
    const days = data.getAll("day");
    const types = data.getAll("type");
    let n = 0;
    for (const li of list.children) {
      const show = days.includes(li.dataset.day) && types.includes(li.dataset.type);
      li.hidden = !show;
      if (show) n++;
    }
    count.textContent = n === 0 ? count.dataset.none : `${n} ${n > 1 ? count.dataset.many : count.dataset.one}`;
  };
  for (const fieldset of filters.querySelectorAll("fieldset")) {
    const boxes = [...fieldset.querySelectorAll("input")];
    const all = fieldset.querySelector(".chip-all");
    const setAll = on => {
      fieldset.toggleAttribute("data-all", on);
      all.ariaPressed = String(on);
      if (on) boxes.forEach(b => (b.checked = true));
    };
    setAll(true);
    all.addEventListener("click", () => { setAll(true); apply(); });
    fieldset.addEventListener("change", e => {
      if (fieldset.hasAttribute("data-all")) {
        boxes.forEach(b => (b.checked = b === e.target));
        setAll(false);
      } else if (!boxes.some(b => b.checked)) {
        setAll(true);
      }
    });
  }
  filters.addEventListener("change", apply);
  filters.hidden = false;
  apply();
}

/* ---- Random pick of past exhibitors: <ul data-pick="N"> shows N of its items ---- */
for (const list of document.querySelectorAll("[data-pick]")) {
  const items = [...list.children];
  const keep = new Set(items.map(i => [Math.random(), i]).sort((a, b) => a[0] - b[0])
    .slice(0, Number(list.dataset.pick)).map(([, i]) => i));
  for (const item of items) item.hidden = !keep.has(item);
}

/* ---- Age gate: once per visitor; ?noage skips it (tests, previews) ---- */
const gate = document.getElementById("age-gate");
if (gate) {
  let ok = false;
  try { ok = localStorage.getItem("blib-age") === "ok"; } catch {}
  if (!ok && !new URLSearchParams(location.search).has("noage")) gate.showModal();
  gate.addEventListener("cancel", e => e.preventDefault());
  gate.addEventListener("close", () => {
    const answer = gate.returnValue;
    gate.returnValue = "";
    if (answer === "yes") { try { localStorage.setItem("blib-age", "ok"); } catch {} return; }
    document.getElementById("age-refused").hidden = false;
    gate.querySelector("form").hidden = true;
    gate.showModal();
  });
}
