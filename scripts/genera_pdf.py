#!/usr/bin/env python3
"""Rigenera la guida PDF dai file JSON.

Uso (dalla cartella del progetto):  python3 scripts/genera_pdf.py
Richiede: pip install playwright pypdf && playwright install chromium
La copertina (pagina 1) viene ripresa dal PDF esistente.
"""
import html, io, json, math, re
from pathlib import Path
from urllib.parse import quote
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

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
    out = [f'<svg class="map" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#b9d5ef"/>']
    for f in geo["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        d = "".join("M" + "L".join("%.1f %.1f" % pr(*merc(*c[:2])) for c in r) + "Z" for p in polys for r in p)
        out.append(f'<path d="{d}" fill="#f4ecd8" stroke="#8fa3c4" stroke-width=".7"/>')
    scr = [(n, pr(*p)) for (n, _, _), p in zip(pts, xy)]
    out.append('<polyline fill="none" stroke="#bf0a30" stroke-width="2.5" stroke-dasharray="6 6" points="%s"/>'
               % " ".join("%.1f,%.1f" % p for _, p in scr))
    groups = []  # segnaposti vicini uniti: nessun numero resta nascosto
    for n, p in scr:
        g = next((g for g in groups if math.dist(g[0], p) < 24), None)
        g[1].append(n) if g else groups.append((p, [n]))
    for (x, y), ns in groups:
        label = "·".join(map(str, ns))
        w = max(20, len(label) * 6.3 + 10)
        x, y = min(max(x, w / 2 + 3), W - w / 2 - 3), min(max(y, 13), H - 13)
        out.append(f'<rect x="{x-w/2:.1f}" y="{y-10:.1f}" width="{w:.1f}" height="20" rx="10" fill="#0b1f44" stroke="#fff" stroke-width="2"/>'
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
    return (f'<section><div class="banner" style="background-image:linear-gradient(#0b1f4455,#0b1f4499),url({art(day["title"])})">'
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
CSS = (font("bebas-neue-latin-400-normal.woff2", 400, "Bebas")
       + "".join(font(f"inter-latin-{w}-normal.woff2", w, "InterG") for w in (400, 600, 700)) + """
@page{size:A4;margin:11mm}
*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
html{background:#fbf7ef}body{margin:0;font:9.4pt/1.45 InterG,sans-serif;color:#0b1f44}
h2,h3,.when,.title,.banner span,.row b{font-family:Bebas;font-weight:400;letter-spacing:.3px;margin:0}
section{break-before:page}section:first-child{break-before:auto}
.title{background:#0b1f44;color:#fff;text-align:center;font-size:19pt;border-radius:7px;padding:4px;margin:0 0 10px}
.banner{height:52mm;border-radius:12px;background-size:cover;background-position:center;color:#fff;padding:15mm 14px 0}
.banner span{background:#b22234;border-radius:6px;padding:3px 10px;font-size:12pt}
.banner h2{font-size:23pt;margin-top:6px;line-height:1.05}
.summary{border-left:3px solid #b22234;padding-left:11px;font-size:10pt}
.map{display:block;width:100%;border:1px solid #0b1f44;border-radius:10px}
.map text{font:700 11px InterG;fill:#fff}small{color:#5b6883;font-size:7pt}
.stop{display:flex;border:1px solid #0b1f44;border-radius:8px;background:#fff;overflow:hidden;margin:7px 0;break-inside:avoid}
.when{flex:0 0 17mm;background:#0b1f44;color:#fff;text-align:center;font-size:17pt;padding-top:7px}
.when.piccolo{font-size:14pt}
.when span{display:block;width:21px;height:21px;margin:5px auto;border-radius:50%;background:#f2b705;color:#0b1f44;font:700 8pt/21px InterG}
.body{flex:1;padding:6px 10px}.body h3{font-size:13.5pt;line-height:1.1}
.body em{font:700 7pt InterG;background:#f2b705;border-radius:9px;padding:1px 7px}.body p{margin:4px 0}
.via{font-size:7pt;color:#5b6883}.via b{color:#b22234}a{color:#1e5aa8;text-decoration:none;font-weight:600}
.art{flex:0 0 38mm;background-size:cover;background-position:center}
.link{font-size:7.5pt;margin:0 0 0 8mm;padding:2px 0 2px 9px;border-left:2px dashed #f2b705;break-inside:avoid}
.det{background:#fff;border:1px solid #ddd5c3;border-radius:5px;padding:4px 7px;font-weight:600;margin-top:2px}
.chip{display:inline-block;width:13px;height:13px;border-radius:50%;color:#fff;font:700 7pt/13px InterG;text-align:center;margin-right:2px}
.row{display:flex;gap:12px;align-items:center;background:#fff;border:1px solid #ddd5c3;border-radius:7px;margin:6px 0;overflow:hidden}
.thumb{width:24mm;height:17mm;background-size:cover;background-position:center}.row b{color:#b22234;font-size:14pt;width:19mm}.row>div:last-child{flex:1}
.tickets{display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px}
.ticket{border:1.5px dashed #b22234;background:#fff;border-radius:6px;padding:5px 8px;font-size:8pt}.ticket h3{font-size:11.5pt}
.card{border-top:2px solid #0b1f44;background:#fff;padding:5px 9px;margin:8px 0;break-inside:avoid}.card h3{font-size:12pt}.card p{margin:2px 0}
""")

pages = [f'<section><h2 class="title">LA NOSTRA SETTIMANA</h2>{settimana}<h2 class="title" style="margin-top:12px">BIGLIETTI PRENOTATI</h2>'
         f'<div class="tickets">{tickets}</div><div class="card"><h3>DA COMPRARE SUBITO</h3>' + "".join(f"☐ {c}<br>" for c in compra) + "</div></section>"]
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

cover = PdfReader(io.BytesIO(PDF.read_bytes())).pages[0]
out = PdfWriter()
out.add_page(cover)
for pg in PdfReader(io.BytesIO(body)).pages:
    out.add_page(pg)
out.add_metadata({"/Title": "New York City 2027"})
out.write(PDF)
print("Creato", PDF.name, len(out.pages), "pagine")
