// ==========================================================================
// interactions.js — comportamenti dopo il rendering: apertura/chiusura
// delle tappe, progresso checklist bagaglio, pulsante "torna su".
// ==========================================================================

/** Apre o chiude una tappa; la mappa viene caricata solo alla prima apertura */
export function openStop(stop, open) {
  stop.classList.toggle("open", open);
  stop.querySelector(".stop-head").setAttribute("aria-expanded", String(open));
  const map = open && stop.querySelector("iframe[data-src]");
  if (map) {
    map.src = map.dataset.src;
    map.removeAttribute("data-src");
  }
}

export function bindStopToggles(root) {
  root.querySelectorAll(".stop-head").forEach((head) => {
    head.addEventListener("click", () => {
      const stop = head.parentElement;
      openStop(stop, !stop.classList.contains("open"));
    });
  });
}

const PACKING_KEY = "nyc-packing";

export function bindPackingChecklist() {
  const list = document.getElementById("packingList");
  const bar = document.getElementById("packingBar");
  if (!list || !bar) return;

  const items = [...list.querySelectorAll("button")];
  let saved = [];
  try {
    saved = JSON.parse(localStorage.getItem(PACKING_KEY)) || [];
  } catch {}

  function update() {
    const done = items.filter((b) => b.classList.contains("checked"));
    bar.style.width = `${(done.length / items.length) * 100}%`;
    items.forEach((b) =>
      b.setAttribute("aria-pressed", String(b.classList.contains("checked"))),
    );
    try {
      localStorage.setItem(
        PACKING_KEY,
        JSON.stringify(done.map((b) => b.textContent.trim())),
      );
    } catch {}
  }

  items.forEach((b) => {
    b.classList.toggle("checked", saved.includes(b.textContent.trim()));
    b.addEventListener("click", () => {
      b.classList.toggle("checked");
      update();
    });
  });

  update();
}

export function bindTopButton() {
  const btn = document.getElementById("topBtn");
  if (!btn) return;

  window.addEventListener(
    "scroll",
    () => {
      btn.classList.toggle("show", window.scrollY > 600);
    },
    { passive: true },
  );

  btn.addEventListener("click", () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
}
