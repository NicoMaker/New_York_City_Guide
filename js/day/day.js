// ==========================================================================
// render-day.js — assembla l'intera sezione di una giornata:
// intestazione, banner, riepilogo, galleria scrollabile, timeline con
// tappe e connettori "come arrivare" tra una tappa e l'altra.
// ==========================================================================
import { artFor } from "../core/foto.js";
import { esc, noFlag } from "../core/utils.js";
import { renderDayGallery } from "../gallery/gallery.js";
import { renderStop, renderConnector } from "../stop/stop.js";

export function renderDaySection(day, lineColorMap) {
  const section = document.createElement("section");
  section.className = "day-section";
  section.id = day.id;
  section.style.setProperty("--line-color", day.color);

  const linksByFromIndex = {};
  (day.links || []).forEach((l, i) => {
    linksByFromIndex[i] = l;
  });

  const stopsHTML = day.stops
    .map((stop, i) => {
      const stopHTML = renderStop(stop, i, lineColorMap);
      const isLast = i === day.stops.length - 1;
      const connectorHTML = isLast
        ? ""
        : renderConnector(linksByFromIndex[i], lineColorMap);
      return stopHTML + connectorHTML;
    })
    .join("");

  section.innerHTML = `
    <div class="day-head">
      <div class="street-sign"><h2>${esc(noFlag(day.title))}</h2></div>
      <div class="day-date">${esc(day.date)}</div>
    </div>
    <div class="day-banner-wrap">
      <img src="${artFor(day.title)}" data-title="${esc(day.title)}" data-photo="${esc(day.banner.src)}" alt="${esc(day.banner.alt)}" loading="lazy">
    </div>
    <p class="day-summary">${esc(day.summary)}</p>
    ${renderDayGallery(day)}
    <div class="timeline">${day.start ? renderConnector({ ...day.start, mode: "metro", note: "" }, lineColorMap) : ""}${stopsHTML}</div>
  `;

  return section;
}
