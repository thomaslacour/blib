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
/* The header is fixed: the page keeps room for its exact height */
new ResizeObserver(() => document.documentElement.style.setProperty("--header-h", `${header.offsetHeight}px`)).observe(header);
menu.addEventListener("click", e => {
  if (e.target.closest("a") && menu.matches(":popover-open")) menu.hidePopover();
});

/* ---- iPhone: the body scrolls (head.html), keep the place on back/forward ---- */
if (document.documentElement.classList.contains("iphone")) {
  const key = `scroll:${location.pathname}`;
  const nav = performance.getEntriesByType("navigation")[0];
  if (nav?.type === "back_forward" && !location.hash) document.body.scrollTop = Number(sessionStorage.getItem(key)) || 0;
  addEventListener("pagehide", () => sessionStorage.setItem(key, document.body.scrollTop));
}

/* ---- Partners: the hovered logo's name replaces the title ---- */
const partnerList = document.querySelector(".partners");
/* Touch screens show the names under the logos instead (main.css) */
if (partnerList?.querySelector(".partner--logo") && matchMedia("(hover: hover)").matches) {
  const sec = partnerList.closest("section");
  const title = sec.querySelector("h2");
  const eyebrow = sec.querySelector(".eyebrow");
  const base = { title: title.textContent, eyebrow: eyebrow?.textContent };
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const show = name => {
    const text = name || base.title;
    if (title.textContent === text) return;
    title.textContent = text;
    if (eyebrow) eyebrow.textContent = (name && sec.dataset.eyebrowHover) || base.eyebrow;
    if (!still.matches) title.animate([{ translate: "0 .15em", opacity: .3 }, { translate: "0 0", opacity: 1 }],
      { duration: 250, easing: "cubic-bezier(.3, 1.6, .5, 1)" });
  };
  const nameOf = e => e.target.closest(".partner--logo")?.querySelector("img")?.alt;
  partnerList.addEventListener("pointerover", e => { const n = nameOf(e); if (n) show(n); });
  partnerList.addEventListener("pointerleave", () => show());
  partnerList.addEventListener("focusin", e => show(nameOf(e)));
  partnerList.addEventListener("focusout", () => show());
}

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
    list.dispatchEvent(new Event("filtered"));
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

/* ---- List / Map toggle (#view). The map (#map, data-places from ui/map.html)
   loads Leaflet and the OpenStreetMap tiles only the first time it is shown,
   then follows the filters. ---- */
const view = document.getElementById("view");
const mapBox = document.getElementById("map");
if (view && mapBox) {
  const LEAFLET = "https://unpkg.com/leaflet@1.9.4/dist/";
  const list = document.getElementById("events");
  const cards = [...list.querySelectorAll("[data-pin]")];
  const load = (tag, attrs) => new Promise((ok, ko) => {
    const el = Object.assign(document.createElement(tag), attrs, { crossOrigin: "", onload: ok, onerror: ko });
    document.head.append(el);
  });
  let follow = null;
  const draw = () => {
    const map = L.map(mapBox, { scrollWheelZoom: false });
    mapBox.querySelector("p")?.remove();
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);
    const markers = JSON.parse(mapBox.dataset.places).map(p => {
      const icon = L.divIcon({ className: "", iconSize: [34, 34], iconAnchor: [17, 17], popupAnchor: [0, -14],
        html: `<span class="pin${p.final ? " pin--final" : ""}">${p.pin}</span>` });
      // Popup built with textContent: names come from the data files
      const box = document.createElement("div");
      box.appendChild(document.createElement("strong")).textContent = p.name;
      if (p.address) box.appendChild(document.createElement("small")).textContent = p.address;
      const ul = box.appendChild(document.createElement("ul"));
      for (const e of p.events) ul.appendChild(document.createElement("li")).textContent = `${e.d} ${e.n} · ${e.t}${e.h ? ` · ${e.h}` : ""}`;
      const a = box.appendChild(document.createElement("a"));
      a.href = p.map || `https://www.google.com/maps/dir/?api=1&destination=${p.lat},${p.lon}`;
      a.textContent = "Itinéraire ↗";
      const marker = L.marker([p.lat, p.lon], { icon, title: p.name, alt: p.name, riseOnHover: true })
        .bindPopup(box, { className: "pin-popup" }).addTo(map);
      marker.pin = p.pin;
      return marker;
    });
    // Only the places of the events the filters keep, and the map frames them
    follow = () => {
      map.invalidateSize();
      const shown = new Set(cards.filter(c => !c.hidden).map(c => c.dataset.pin));
      const kept = markers.filter(m => shown.has(m.pin));
      markers.forEach(m => (shown.has(m.pin) ? m.addTo(map) : m.remove()));
      map.fitBounds(L.featureGroup(kept.length ? kept : markers).getBounds(), { padding: [40, 40], maxZoom: 15 });
    };
    list.addEventListener("filtered", () => mapBox.hidden || follow());
    follow();
  };
  const show = asMap => {
    for (const b of view.querySelectorAll("button")) b.ariaPressed = String((b.dataset.view === "map") === asMap);
    list.hidden = asMap;
    mapBox.closest(".map-wrap").hidden = !asMap;
    if (!asMap) return;
    if (follow) return follow();
    Promise.all([
      load("link", { rel: "stylesheet", href: LEAFLET + "leaflet.css", integrity: "sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" }),
      load("script", { src: LEAFLET + "leaflet.js", integrity: "sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" }),
    ]).then(draw, () => { mapBox.querySelector("p").textContent = "La carte n'a pas pu se charger."; });
  };
  view.addEventListener("click", e => { const b = e.target.closest("button"); if (b) show(b.dataset.view === "map"); });
  view.hidden = false;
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
