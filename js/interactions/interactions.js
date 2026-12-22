// ==========================================================================
// interactions.js — comportamenti dopo il rendering: apertura/chiusura
// delle tappe, pulsante "torna su".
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
