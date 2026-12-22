// ==========================================================================
// render-practical.js — griglia info pratiche
// ==========================================================================
import { esc, noFlag } from "../core/utils.js";

export function renderPractical(practical) {
  const el = document.getElementById("practicalSection");

  const cardsHTML = practical.cards
    .map(
      (c) => `
    <div class="info-card">
      <h3>${esc(noFlag(c.title))}</h3>
      <p>${esc(c.text)}</p>
    </div>`,
    )
    .join("");

  el.innerHTML = `
    <h2 class="section-title">${esc(noFlag(practical.title))}</h2>
    <p class="section-lead">${esc(practical.lead)}</p>
    <div class="info-grid">${cardsHTML}</div>
  `;
}
