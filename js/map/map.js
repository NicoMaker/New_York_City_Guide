// ==========================================================================
// map.js — cartina di ogni giornata con le tappe numerate.
// Lo sfondo (distretti di New York) è locale e si vede anche se le tessere
// di OpenStreetMap non si caricano.
// ==========================================================================
import { esc, noFlag } from "../core/utils.js";

let base;

export async function addDayMap(section, day) {
  const L = window.L;
  if (!L) return;
  const box = document.createElement("div");
  box.className = "day-map";
  section.querySelector(".timeline").before(box);

  const map = L.map(box, { scrollWheelZoom: false });
  map.createPane("base").style.zIndex = 150; // sotto le tessere

  // tappe nello stesso punto: un solo segnaposto con più numeri
  const places = new Map();
  const path = [];
  day.stops.forEach((s, i) => {
    if (s.lat == null) return;
    path.push([s.lat, s.lon]);
    const key = `${s.lat},${s.lon}`;
    if (!places.has(key)) places.set(key, []);
    places.get(key).push({ n: i + 1, stop: s });
  });

  // JFK è lontano: l'inquadratura parte sulle tappe in città
  const inCity = path.filter(([, lon]) => lon < -73.85);
  map.fitBounds(inCity.length ? inCity : path, {
    padding: [30, 30],
    maxZoom: 15,
  });
  L.polyline(path, { color: "#bf0a30", weight: 3, dashArray: "6 8" }).addTo(
    map,
  );

  for (const list of places.values()) {
    const { stop } = list[0];
    const label = list.map((x) => x.n).join("·");
    L.marker([stop.lat, stop.lon], {
      icon: L.divIcon({
        className: "pin",
        html: `<span>${label}</span>`,
        iconSize: [30, 30],
      }),
    })
      .bindPopup(
        list
          .map(
            (x) =>
              `<b>${x.n}. ${esc(noFlag(x.stop.title))}</b><br>${esc(x.stop.time)}`,
          )
          .join("<br>"),
      )
      .addTo(map);
  }

  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: "© OpenStreetMap",
  }).addTo(map);

  base ??= fetch("data/map/nyc.geojson").then((r) => r.json());
  L.geoJSON(await base, {
    pane: "base",
    interactive: false,
    style: {
      color: "#8fa3c4",
      weight: 1,
      fillColor: "#f4efe2",
      fillOpacity: 1,
    },
  }).addTo(map);
}
