#!/usr/bin/env python3
"""Rigenera la guida PDF dai file JSON.

Uso (dalla cartella del progetto):  python3 scripts/genera_pdf.py
Richiede: pip install playwright pypdf && playwright install chromium
"""
import html, io, json, math, re
from pathlib import Path
from urllib.parse import quote
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "Guida_New_York_2027_USA.pdf"
load = lambda p: json.loads((ROOT / "data" / p).read_text(encoding="utf-8"))
e = lambda s: html.escape(str(s or "").replace("\U0001F1FA\U0001F1F8", "").strip())

days = [load(f"days/{d['id']}.json") for d in load("days-index.json")]
transit, practical = load("transit.json"), load("practical.json")
geo = load("map/nyc.geojson")
colors = {c: l["color"] for l in transit["lines"] for c in l["codes"]}

# stesse regole del sito per scegliere l'illustrazione
js = (ROOT / "js/core/foto.js").read_text(encoding="utf-8")
ART = re.findall(r'\["([^"]*)", "([^"]*)"\]', js.split("const ART = [")[1].split("\n];")[0])
art = lambda t: (ROOT / "img/art" / (next(v for k, v in ART if re.search(k, t, re.I)) + ".svg")).as_uri()


def chips(line):
    codes = [c for c in re.split(r"[/,\s]+", line or "") if c in colors]
    return "".join(f'<i class="chip" style="background:{colors[c]}">{c}</i>' for c in codes)


def mappa(day):
    W, H = 680, 360
    pts = [(n, s["lon"], s["lat"]) for n, s in enumerate(day["stops"], 1) if "lat" in s]
    merc = lambda lon, lat: (math.radians(lon), math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))
    xy = [merc(lon, lat) for _, lon, lat in pts]
    xs, ys = [p[0] for p in xy], [p[1] for p in xy]
    minimo = math.radians(0.012)  # zoom massimo
    k = min((W - 90) / max(max(xs) - min(xs), minimo), (H - 70) / max(max(ys) - min(ys), minimo * .6))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    pr = lambda x, y: (W / 2 + (x - cx) * k, H / 2 - (y - cy) * k)
    out = [f'<svg class="map" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#cfe0f5"/>']
    for f in geo["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        d = "".join("M" + "L".join("%.1f %.1f" % pr(*merc(*c[:2])) for c in r) + "Z" for p in polys for r in p)
        out.append(f'<path d="{d}" fill="#f3f3f0" stroke="#c9ccd4" stroke-width=".7"/>')
    scr = [(n, pr(*p)) for (n, _, _), p in zip(pts, xy)]
    out.append('<polyline fill="none" stroke="#ff4d5a" stroke-width="2.5" stroke-dasharray="6 6" points="%s"/>'
               % " ".join("%.1f,%.1f" % p for _, p in scr))
    groups = []  # segnaposti vicini uniti: nessun numero resta nascosto
    for n, p in scr:
        g = next((g for g in groups if math.dist(g[0], p) < 24), None)
        g[1].append(n) if g else groups.append((p, [n]))
    for (x, y), ns in groups:
        label = "·".join(map(str, ns))
        w = max(20, len(label) * 6.3 + 10)
        x, y = min(max(x, w / 2 + 3), W - w / 2 - 3), min(max(y, 13), H - 13)
        out.append(f'<rect x="{x-w/2:.1f}" y="{y-10:.1f}" width="{w:.1f}" height="20" rx="10" fill="#111318" stroke="#fff" stroke-width="2"/>'
                   f'<text x="{x:.1f}" y="{y+3.8:.1f}" text-anchor="middle">{label}</text>')
    return "".join(out) + "</svg>"


def tappa(n, s):
    q = s.get("mapQuery") or s.get("address")
    via = f'<div class="via"><b>VIA:</b> {e(s.get("address"))} · <a href="https://maps.google.com/?q={quote(q)}">Apri in Maps</a></div>' if q else ""
    lungo = " piccolo" if len(s["time"]) > 4 and ":" not in s["time"] else ""
    return (f'<div class="stop"><div class="when{lungo}">{e(s["time"].upper())}<span>{n}</span></div>'
            f'<div class="body"><h3>{e(s["title"])}</h3><em>{e(s.get("tag"))}</em><p>{e(s["text"])}</p>{via}</div>'
            f'<div class="art" style="background-image:url({art(s["title"])})"></div></div>')


def tratta(l):
    if not l:
        return ""
    ch = chips(l.get("line"))
    extra = f' · {e(l["line"])}' if l.get("line") and not ch else ""
    det = f'<div class="det">{e(l["detail"])}</div>' if l.get("detail") else ""
    return f'<div class="link">{e(l["mode"].upper())} {ch}{extra} · {l["distanceKm"]:.1f} km · circa {l["minutes"]} min{det}</div>'


def giorno(day):
    links = day.get("links", [])
    stops = day["stops"]
    body = "".join(tappa(i + 1, s) + (tratta(links[i]) if i < len(stops) - 1 and i < len(links) else "")
                   for i, s in enumerate(stops))
    start = day.get("start")
    return (f'<section><div class="banner" style="background-image:linear-gradient(#0c0e1422,#0c0e14dd),url({art(day["title"])})">'
            f'<span>GIORNO {day["num"]}</span><h2>{e(day["title"])}</h2><div>{e(day["date"])}</div></div>'
            f'<p class="summary">{e(day["summary"])}</p>{mappa(day)}'
            '<small>I numeri sulla cartina corrispondono alle tappe (cartina schematica).</small>'
            f'{tratta(start)}{body}</section>')


BREVI = {"Edge": "Edge", "Top of": "Top of the Rock", "11 Settembre": "11 Settembre 9/11 Museum",
         "Museo Intrepid": "Intrepid", "Empire": "Empire State"}
tickets = ""
for d in days:
    g, mese = d["date"].split()[1:3]
    mese = "01" if mese == "Gennaio" else "12"
    for s in d["stops"]:
        if s.get("tag") == "PRENOTATO CITYPASS":
            nome = next((v for k, v in BREVI.items() if s["title"].startswith(k)), s["title"])
            tickets += f'<div class="ticket"><h3>{e(nome)} {int(g):02}/{mese} {s["time"]}</h3>CityPASS</div>'

settimana = "".join(
    f'<div class="row"><div class="thumb" style="background-image:url({art(d["title"])})"></div>'
    f'<b>GIORNO {d["num"]}</b><div><strong>{e(d["title"])}</strong><br>{e(d["date"])}</div></div>' for d in days)

compra = ["Volo in elicottero (02/01, ore 16:00)", "Spettacolo a Broadway (02/01)",
          "Tour del Concorde (04/01)", "Verificare gli orari del 01/01"]

font = lambda f, w, n: f"@font-face{{font-family:'{n}';font-weight:{w};src:url({(ROOT/'vendor/fonts'/f).as_uri()})}}"
CSS = ("".join(font(f"inter-latin-{w}-normal.woff2", w, "InterG") for w in (400, 600, 700)) + """
@page{size:A4;margin:11mm}
@page cover{margin:0}
*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:9.2pt/1.5 InterG,sans-serif;color:#111318}
h1,h2,h3{margin:0;letter-spacing:-.025em;font-weight:700}
section{break-before:page}section:first-child{break-before:auto}
.cover{page:cover;height:297mm;width:210mm;background:linear-gradient(160deg,#2b3fa8,#0c0e14 55%);color:#fff;padding:22mm 18mm;position:relative}
.cover h1{font-size:74pt;line-height:.9;letter-spacing:-.06em;margin:42mm 0 8mm}
.cover .sub{font-size:17pt;font-weight:600;color:#ffc83d}.cover .lead{font-size:11pt;color:#c5c9d6;max-width:140mm}
.flights{position:absolute;left:18mm;right:18mm;bottom:22mm;display:grid;grid-template-columns:1fr 1fr;gap:5mm}
.flight{border:1px solid #ffffff30;background:#ffffff14;border-radius:16px;padding:14px 16px}
.flight b{display:block;font-size:30pt;letter-spacing:-.04em}.flight small{color:#c5c9d6;display:block}
.title{font-size:20pt;margin:0 0 10px}
.banner{height:58mm;border-radius:18px;background-size:cover;background-position:center;color:#fff;padding:14px 18px;display:flex;flex-direction:column;justify-content:flex-end;align-items:flex-start}
.banner span{background:#fff;color:#111318;border-radius:99px;padding:2px 10px;font-weight:700;font-size:8pt;margin-bottom:auto}
.banner h2{font-size:20pt;line-height:1.1;margin-bottom:2px}
.summary{font-size:10pt;color:#4b505c}
.map{display:block;width:100%;border-radius:16px}
.map text{font:700 11px InterG;fill:#fff}small{color:#61656f;font-size:7pt}
.stop{display:flex;gap:10px;border:1px solid #e4e4e1;border-radius:14px;padding:8px;margin:6px 0;break-inside:avoid}
.when{flex:0 0 15mm;text-align:center;font-weight:700;font-size:10pt;background:#eeeeeb;border-radius:10px;padding-top:7px}
.when.piccolo{font-size:9pt}
.when span{display:block;width:20px;height:20px;margin:6px auto;border-radius:50%;background:#111318;color:#fff;font:700 8pt/20px InterG}
.body{flex:1}.body h3{font-size:10.8pt;line-height:1.3;margin-bottom:2px}
.body em{font:700 6.5pt InterG;letter-spacing:.05em;color:#3457f5}.body p{margin:3px 0}
.via{font-size:7pt;color:#61656f}a{color:#3457f5;text-decoration:none;font-weight:600}
.art{flex:0 0 33mm;background-size:cover;background-position:center;border-radius:10px}
.link{font-size:7.5pt;color:#61656f;margin-left:9mm;padding:1px 0 1px 10px;border-left:2px solid #e4e4e1;break-inside:avoid}
.det{background:#f3f3f0;border-radius:8px;padding:4px 8px;color:#111318;margin-top:2px}
.chip{display:inline-block;width:13px;height:13px;border-radius:50%;color:#fff;font:700 7pt/13px InterG;text-align:center;margin-right:2px}
.row{display:flex;gap:12px;align-items:center;border:1px solid #e4e4e1;border-radius:14px;padding:6px;margin:6px 0}
.thumb{width:24mm;height:16mm;border-radius:9px;background-size:cover;background-position:center}.row b{color:#3457f5;width:21mm}
.tickets{display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px}
.ticket{background:#eeeeeb;border-radius:12px;padding:8px 10px;font-size:7.5pt;color:#61656f}.ticket h3{font-size:9.5pt;color:#111318}
.card{background:#f3f3f0;border-radius:14px;padding:8px 12px;margin:7px 0;break-inside:avoid}.card h3{font-size:10.5pt}.card p{margin:2px 0}
""")

trip = load("trip.json")
voli = "".join(f'<div class="flight"><small>{e(f["label"])}</small><b>{e(f["time"])}</b>{e(f["route"])}<small>{e(f["date"])}</small></div>' for f in trip["flights"])
copertina = (f'<section class="cover"><h1>{"<br>".join(map(e, trip["titleLines"]))}</h1><p class="sub">{e(trip["sub"])}</p>'
             f'<p class="lead">{e(trip["lead"])}</p><div class="flights">{voli}</div></section>')

pages = [f'<section><h2 class="title">LA NOSTRA SETTIMANA</h2>{settimana}<h2 class="title" style="margin-top:12px">BIGLIETTI PRENOTATI</h2>'
         f'<div class="tickets">{tickets}</div><div class="card"><h3>DA COMPRARE SUBITO</h3>' + "".join(f"☐ {c}<br>" for c in compra) + "</div></section>"]
pages.insert(0, copertina)
pages += [giorno(d) for d in days]
pages.append(f'<section><h2 class="title">COME MUOVERSI IN METRO</h2><p class="summary">{e(transit["intro"])} {e(transit["fare"])}</p>'
             + "".join(f'<div class="card">{chips(" ".join(l["codes"]))} <h3 style="display:inline">{e(l["name"])}</h3><p>{e(l["note"])}</p></div>' for l in transit["lines"]) + "</section>")
pages.append('<section><h2 class="title">INFO PRATICHE</h2>'
             + "".join(f'<div class="card"><h3>{e(c["title"])}</h3><p>{e(c["text"])}</p></div>' for c in practical["cards"])
             + "<small>Distanze e tempi sono stime. Orari indicati al 23/12/2026: ricontrolla sui siti ufficiali. Cartine: confini dei distretti di New York City.</small></section>")

tmp = ROOT / "scripts/_stampa.html"
tmp.write_text(f'<!doctype html><meta charset="utf-8"><title>New York City 2027</title><style>{CSS}</style>' + "".join(pages), encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page()
    page.goto(tmp.as_uri(), wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    body = page.pdf(prefer_css_page_size=True, print_background=True)
    b.close()
tmp.unlink()

PDF.write_bytes(body)
print("Creato", PDF.name, len(PdfReader(io.BytesIO(body)).pages), "pagine")
