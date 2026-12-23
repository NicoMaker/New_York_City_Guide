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

  const stops = [];
  day.stops.forEach((s, i) => {
    if (s.lat != null) stops.push({ n: i + 1, stop: s });
  });
  const path = stops.map(({ stop }) => [stop.lat, stop.lon]);

  // inquadra tutte le tappe, JFK compreso
  map.fitBounds(path, { padding: [30, 30], maxZoom: 15 });
  L.polyline(path, { color: "#bf0a30", weight: 3, dashArray: "6 8" }).addTo(
    map,
  );

  // tappe troppo vicine allo zoom attuale: un solo segnaposto con più numeri
  const pins = L.layerGroup().addTo(map);
  const drawPins = () => {
    pins.clearLayers();
    const groups = [];
    for (const item of stops) {
      const at = [item.stop.lat, item.stop.lon];
      const point = map.latLngToLayerPoint(at);
      const near = groups.find((g) => g.point.distanceTo(point) < 32);
      if (near) near.list.push(item);
      else groups.push({ at, point, list: [item] });
    }
    for (const { at, list } of groups) {
      const label = list.map((x) => x.n).join("·");
      const width = Math.max(30, label.length * 7 + 14);
      L.marker(at, {
        icon: L.divIcon({
          className: "pin",
          html: `<span>${label}</span>`,
          iconSize: [width, 30],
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
        .addTo(pins);
    }
  };
  drawPins();
  map.on("zoomend", drawPins);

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
