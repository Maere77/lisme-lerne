#!/usr/bin/env python3
"""Erzeugt alle SVG-Bilder für das Repo lisme-lerne."""
import os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bilder")
os.makedirs(OUT, exist_ok=True)

PAL = {
    "oliv":  ("#6b6b2a", "Olivgrün"),
    "braun": ("#6b4226", "Schokobraun"),
    "gruen": ("#2f4a35", "Tannengrün"),
    "burg":  ("#7a1f35", "Burgunder"),
    "beige": ("#e8dcc0", "Hellbeige"),
}
FONT = "font-family='Helvetica, Arial, sans-serif'"


def shade(hexc, f):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f < 1:
        r, g, b = (int(c * f) for c in (r, g, b))
    else:
        r, g, b = (int(c + (255 - c) * (f - 1)) for c in (r, g, b))
    return "#%02x%02x%02x" % (r, g, b)


def save(name, w, h, body):
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' "
           f"viewBox='0 0 {w} {h}' {FONT}>\n<rect width='{w}' height='{h}' fill='#fffdf8'/>\n"
           + body + "\n</svg>\n")
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)


# ---------------------------------------------------------------- Muster
# Reihen von unten nach oben, jede Reihe als Liste in Ansicht von der
# Vorderseite, von LINKS nach RECHTS.
# k = rechte Masche, p = linke Masche, sb = abheben (Faden hinten, unsichtbar),
# sf = abheben, Faden liegt vorne sichtbar, C = Zopf-Start (4 M), x = Teil des Zopfs

def rep(seq, n):
    return (seq * n)[:n]

W = 12
PATTERNS = {
    "glatt-rechts": dict(title="Glatt rechts", rows=[["k"] * W] * 6),
    "kraus-rechts": dict(title="Kraus rechts", rows=[["k"] * W, ["p"] * W] * 3),
    "perlmuster": dict(title="Perlmuster", rows=[rep(["p", "k"], W), rep(["k", "p"], W)] * 3),
    "rippen-1-1": dict(title="Rippen 1 re / 1 li", rows=[rep(["p", "k"], W)] * 6),
    "rippen-2-2": dict(title="Rippen 2 re / 2 li", rows=[rep(["p", "p", "k", "k"], W)] * 6),
    "korbmuster": dict(title="Korbmuster", rows=[rep(["p"] * 4 + ["k"] * 4, 16)] * 4
                       + [rep(["k"] * 4 + ["p"] * 4, 16)] * 4),
    "waffelmuster": dict(title="Waffelmuster",
                         rows=[rep(["k", "p", "p"], 13)] * 3 + [["p"] * 13]
                         + [rep(["k", "p", "p"], 13)] * 3 + [["p"] * 13]),
    "leinenstich": dict(title="Leinenstich (2 Farben)",
                        rows=[rep(["sf", "k"], W), rep(["k", "sf"], W)] * 4,
                        colors=["braun", "braun", "beige", "beige"] * 2, base="beige"),
    "ziegelmuster": dict(title="Ziegelmuster (Hebemaschen)",
                         rows=[["k"] * 12, ["k"] * 12,
                               rep(["k", "k", "sb", "k"], 12), rep(["k", "k", "sb", "k"], 12),
                               ["k"] * 12, ["k"] * 12,
                               rep(["sb", "k", "k", "k"], 12), rep(["sb", "k", "k", "k"], 12)] ,
                         colors=["burg", "burg", "beige", "beige"] * 2, base="beige"),
    "zopf": dict(title="Einfacher Zopf (4 M nach links)",
                 rows=[["p", "p", "k", "k", "k", "k", "p", "p"]] * 2
                 + [["p", "p", "C", "x", "x", "x", "p", "p"]]
                 + [["p", "p", "k", "k", "k", "k", "p", "p"]] * 5
                 + [["p", "p", "C", "x", "x", "x", "p", "p"]]
                 + [["p", "p", "k", "k", "k", "k", "p", "p"]]),
}
# Zopf: Kreuzung in Reihe 3 und 7 -> Reihen 1-4 Rapport, korrigiere:
PATTERNS["zopf"]["rows"] = ([["p", "p", "k", "k", "k", "k", "p", "p"]] * 2
                            + [["p", "p", "C", "x", "x", "x", "p", "p"]]
                            + [["p", "p", "k", "k", "k", "k", "p", "p"]]) * 2

CS = 24  # Zellgrösse Diagramm


def chart_svg(x0, y0, rows, colors):
    n = len(rows); w = len(rows[0])
    s = []
    s.append(f"<text x='{x0 + w * CS / 2}' y='{y0 - 12}' text-anchor='middle' font-size='14' fill='#444'>Strickschrift</text>")
    for ri, row in enumerate(rows):
        y = y0 + (n - 1 - ri) * CS
        for ci, t in enumerate(row):
            x = x0 + ci * CS
            if t != "x":
                s.append(f"<rect x='{x}' y='{y}' width='{CS}' height='{CS}' fill='white' stroke='#888'/>")
            cx, cy = x + CS / 2, y + CS / 2
            if t == "p":
                s.append(f"<circle cx='{cx}' cy='{cy}' r='4' fill='#222'/>")
            elif t in ("sb", "sf"):
                s.append(f"<path d='M{x+6},{y+6} L{cx},{y+CS-6} L{x+CS-6},{y+6}' fill='none' stroke='#222' stroke-width='2'/>")
                if t == "sf":
                    s.append(f"<line x1='{x+3}' y1='{y+CS-3}' x2='{x+CS-3}' y2='{y+CS-3}' stroke='#222' stroke-width='3'/>")
            elif t == "C":
                s.append(f"<rect x='{x}' y='{y}' width='{CS*4}' height='{CS}' fill='#fff3d6' stroke='#888'/>")
                s.append(f"<g transform='translate({2*x+CS*4},0) scale(-1,1)'>")
                s.append(f"<path d='M{x+4},{y+CS-4} L{x+CS*2-4},{y+4} L{x+CS*4-4},{y+4}' fill='none' stroke='#222' stroke-width='2.5'/>")
                s.append(f"<path d='M{x+CS*2+4},{y+CS-4} L{x+CS*4-4},{y+CS-4}' fill='none' stroke='#222' stroke-width='2.5'/>")
                s.append(f"<path d='M{x+4},{y+4} L{x+CS*2-6},{y+CS-8}' fill='none' stroke='#222' stroke-width='1' stroke-dasharray='3,2'/>")
                s.append('</g>')
        num = ri + 1
        if num % 2:  # Hinreihe: Nummer rechts
            s.append(f"<text x='{x0 + w*CS + 6}' y='{y + 16}' font-size='11' fill='#555'>{num}</text>")
        else:
            s.append(f"<text x='{x0 - 6}' y='{y + 16}' font-size='11' fill='#555' text-anchor='end'>{num}</text>")
        if colors:
            s.append(f"<rect x='{x0 + w*CS + 24}' y='{y+2}' width='12' height='{CS-4}' fill='{PAL[colors[ri]][0]}' stroke='#555'/>")
    return "\n".join(s)


PW, PH = 22, 16  # Zellgrösse Vorschau


def preview_svg(x0, y0, rows, colors, base):
    n = len(rows); w = len(rows[0])
    col = []
    prev = [PAL[base][0] if base else "#c9b98f"] * w
    for ri, row in enumerate(rows):
        rc = PAL[colors[ri]][0] if colors else "#c9b98f"
        cur = []
        for ci, t in enumerate(row):
            cur.append(prev[ci] if t in ("sb", "sf") else rc)
        col.append(cur); prev = cur
    s = [f"<text x='{x0 + w * PW / 2}' y='{y0 - 12}' text-anchor='middle' font-size='14' fill='#444'>So ungefähr sieht's aus</text>",
         f"<rect x='{x0-4}' y='{y0-4}' width='{w*PW+8}' height='{n*PH+12}' fill='#3b3b3b' rx='4'/>"]
    for ri, row in enumerate(rows):
        y = y0 + (n - 1 - ri) * PH
        rc = PAL[colors[ri]][0] if colors else "#c9b98f"
        for ci, t in enumerate(row):
            x = x0 + ci * PW
            c = col[ri][ci]
            if t in ("k", "sb", "sf", "C", "x"):
                d, lc = shade(c, 0.75), shade(c, 1.15)
                yy = y - (PH * 0.5 if t in ("sb", "sf") else 0)
                hh = PH * (1.5 if t in ("sb", "sf") else 1) + 6
                s.append(f"<path d='M{x+1},{yy} Q{x+3},{yy+hh*0.7} {x+PW/2},{yy+hh} Q{x+PW/2-1},{yy+hh*0.4} {x+1},{yy} Z' fill='{lc}' stroke='{d}' stroke-width='0.8'/>")
                s.append(f"<path d='M{x+PW-1},{yy} Q{x+PW-3},{yy+hh*0.7} {x+PW/2},{yy+hh} Q{x+PW/2+1},{yy+hh*0.4} {x+PW-1},{yy} Z' fill='{c}' stroke='{d}' stroke-width='0.8'/>")
                if t == "sf":
                    s.append(f"<rect x='{x-2}' y='{y+PH*0.45}' width='{PW+4}' height='{PH*0.42}' rx='3' fill='{rc}' stroke='{shade(rc,0.7)}' stroke-width='0.8'/>")
            elif t == "p":
                s.append(f"<ellipse cx='{x+PW/2}' cy='{y+PH/2+2}' rx='{PW/2}' ry='{PH/2.6}' fill='{shade(c,0.92)}' stroke='{shade(c,0.65)}' stroke-width='0.8'/>")
        # Zopf-Kreuzung als Band darüber
        for ci, t in enumerate(row):
            if t == "C":
                x = x0 + ci * PW
                c = col[ri][ci]
                s.append(f"<g transform='translate({2*x+PW*4},0) scale(-1,1)'>")
                s.append(f"<path d='M{x+2},{y+PH+8} C{x+PW},{y+PH} {x+PW*2},{y} {x+PW*4-2},{y-8} L{x+PW*4-2},{y+4} C{x+PW*2.4},{y+6} {x+PW*1.6},{y+PH+6} {x+PW*2},{y+PH+8} Z' fill='{shade(c,1.2)}' stroke='{shade(c,0.6)}'/>")
                s.append('</g>')
    return "\n".join(s)


for key, p in PATTERNS.items():
    rows = p["rows"]; colors = p.get("colors"); base = p.get("base")
    n, w = len(rows), len(rows[0])
    cw = w * CS
    px0 = 50 + cw + 90
    width = px0 + w * PW + 30
    height = max(n * CS, n * PH) + 110
    body = f"<text x='20' y='28' font-size='20' font-weight='bold' fill='#2f4a35'>{p['title']}</text>\n"
    body += chart_svg(50, 70, rows, colors) + "\n" + preview_svg(px0, 70, rows, colors, base)
    save(f"muster-{key}.svg", width, height, body)

# ---------------------------------------------------------------- Legende
items = [("k", "rechte Masche (Hinreihe re, Rückreihe li)"),
         ("p", "linke Masche (Hinreihe li, Rückreihe re)"),
         ("sb", "1 M abheben, Faden liegt auf der Rückseite"),
         ("sf", "1 M abheben, Faden liegt sichtbar vorne"),
         ("C", "Zopf: 2 M auf Zopfnadel VOR die Arbeit, 2 re, dann 2 re von der Zopfnadel")]
body = "<text x='20' y='30' font-size='18' font-weight='bold' fill='#2f4a35'>Zeichenerklärung</text>"
y = 50
for t, txt in items:
    row = [t] if t != "C" else ["C", "x", "x", "x"]
    body += chart_svg(30, y + 14, [row], None).split("\n", 1)[1].replace(
        f">1</text>", "></text>")
    body += f"<text x='{30 + len(row)*CS + 16}' y='{y+31}' font-size='14' fill='#333'>{txt}</text>"
    y += 40
body += f"<text x='30' y='{y+20}' font-size='13' fill='#555'>Ungerade Reihen (Nummer rechts) = Hinreihen, von rechts nach links lesen.</text>"
body += f"<text x='30' y='{y+40}' font-size='13' fill='#555'>Gerade Reihen (Nummer links) = Rückreihen, von links nach rechts lesen.</text>"
body += f"<text x='30' y='{y+60}' font-size='13' fill='#555'>Das Diagramm zeigt immer die Vorderseite. Farbbalken rechts = Garnfarbe dieser Reihe.</text>"
save("legende.svg", 760, y + 80, body)

# ---------------------------------------------------------------- Palette
body = "<text x='20' y='32' font-size='20' font-weight='bold' fill='#2f4a35'>Farbpalette</text>"
for i, (k, (hx, name)) in enumerate(PAL.items()):
    x = 20 + i * 150
    body += f"<rect x='{x}' y='50' width='130' height='110' rx='10' fill='{hx}' stroke='#555'/>"
    body += f"<text x='{x+65}' y='182' text-anchor='middle' font-size='15' fill='#222'>{name}</text>"
    body += f"<text x='{x+65}' y='200' text-anchor='middle' font-size='12' fill='#777'>{hx}</text>"
save("farbpalette.svg", 780, 220, body)

# ---------------------------------------------------------------- Schal
SCARF = [("Kraus rechts", "oliv"), ("Glatt rechts", "braun"), ("Perlmuster", "beige"),
         ("Rippen 1/1", "gruen"), ("Rippen 2/2", "burg"), ("Korbmuster", "beige"),
         ("Waffelmuster", "oliv"), ("Leinenstich", "braun+beige"),
         ("Ziegelmuster", "burg+beige"), ("Zöpfe", "gruen")]
bw, bh = 82, 150
body = "<text x='20' y='30' font-size='20' font-weight='bold' fill='#2f4a35'>Übungsschal: 10 Streifen, je ca. 15 cm</text>"
body += "<text x='20' y='52' font-size='13' fill='#666'>(hier quer gezeichnet; gestrickt wird von Feld 1 nach Feld 10)</text>"
x = 20
for i, (name, c) in enumerate(SCARF):
    cs = c.split("+")
    if len(cs) == 1:
        body += f"<rect x='{x}' y='70' width='{bw}' height='{bh}' fill='{PAL[cs[0]][0]}'/>"
    else:
        for j in range(0, bw, 8):
            body += f"<rect x='{x+j}' y='70' width='{min(8,bw-j)}' height='{bh}' fill='{PAL[cs[(j//8)%2]][0]}'/>"
    tc = "#333" if cs[0] == "beige" else "#fff"
    body += f"<text x='{x+bw/2}' y='{70+bh/2}' text-anchor='middle' font-size='26' font-weight='bold' fill='{tc}' opacity='0.85'>{i+1}</text>"
    body += f"<text x='{x+bw/2}' y='{70+bh+20}' text-anchor='middle' font-size='12' fill='#333'>{name}</text>"
    x += bw
body += f"<rect x='20' y='70' width='{bw*10}' height='{bh}' fill='none' stroke='#333' stroke-width='2'/>"
save("uebungsschal.svg", bw * 10 + 40, 70 + bh + 40, body)

# ---------------------------------------------------------------- Pulli
P = [PAL[k][0] for k in ("oliv", "braun", "gruen", "burg", "beige")]
body = "<defs><marker id='ar' markerWidth='10' markerHeight='10' refX='8' refY='5' orient='auto'><path d='M0,0 L10,5 L0,10 z' fill='#7a1f35'/></marker></defs>"
body += "<text x='20' y='32' font-size='20' font-weight='bold' fill='#2f4a35'>Seitwärts gestrickt: von Ärmel zu Ärmel</text>"
# flaches Teil: Ärmel links 40..260, Körper 260..560, Ärmel rechts 560..780; Schulterlinie y=260
oy = 260
stripes_x = list(range(40, 780, 20))
def stripe_fill(x0, x1, y0, y1):
    out = ""
    for i, sx in enumerate(range(40, 780, 20)):
        a, b = max(sx, x0), min(sx + 20, x1)
        if a < b:
            out += f"<rect x='{a}' y='{y0}' width='{b-a}' height='{y1-y0}' fill='{P[(i*3)%5]}'/>"
    return out
# Ärmel als Trapez via clipPath
body += "<clipPath id='cut'><path d='M40,225 L260,195 L260,95 L560,95 L560,195 L780,225 L780,295 L560,325 L560,425 L260,425 L260,325 L40,295 Z'/></clipPath>"
body += "<g clip-path='url(#cut)'>" + stripe_fill(40, 780, 90, 430) + "</g>"
body += "<path d='M40,225 L260,195 L260,95 L560,95 L560,195 L780,225 L780,295 L560,325 L560,425 L260,425 L260,325 L40,295 Z' fill='none' stroke='#222' stroke-width='2.5'/>"
# Schulterlinie & Halsschlitz
body += f"<line x1='30' y1='{oy}' x2='790' y2='{oy}' stroke='#222' stroke-dasharray='6,5'/>"
body += f"<rect x='360' y='{oy-6}' width='100' height='12' rx='6' fill='#fffdf8' stroke='#222' stroke-width='2'/>"
body += f"<text x='795' y='{oy-8}' font-size='12' fill='#222'>Schulterlinie</text><text x='795' y='{oy+8}' font-size='12' fill='#222'>(Falz)</text>"
body += "<text x='410' y='88' text-anchor='middle' font-size='13' fill='#222'>Vorderteil</text>"
body += "<text x='410' y='443' text-anchor='middle' font-size='13' fill='#222'>Rückenteil</text>"
body += f"<text x='410' y='{oy+26}' text-anchor='middle' font-size='12' fill='#222' font-weight='bold'>Halsschlitz</text>"
body += "<line x1='60' y1='470' x2='760' y2='470' stroke='#7a1f35' stroke-width='3' marker-end='url(#ar)'/>"
body += "<text x='410' y='492' text-anchor='middle' font-size='14' fill='#7a1f35'>Strickrichtung: jede Reihe läuft senkrecht → die Streifen stehen später senkrecht</text>"
lab = [(70, 260, "1"), (170, 230, "2"), (275, 140, "3"), (410, 230, "4"), (545, 140, "5"), (650, 230, "6"), (750, 260, "7")]
for x, y, t in lab:
    body += f"<circle cx='{x}' cy='{y}' r='13' fill='#fffdf8' stroke='#222' stroke-width='2'/><text x='{x}' y='{y+5}' text-anchor='middle' font-size='14' font-weight='bold' fill='#222'>{t}</text>"
steps = ["1 Start am linken Ärmelende", "2 Ärmel: regelmässig zunehmen", "3 Vorder- und Rückenteil-M dazu anschlagen",
         "4 Mitte: Halsschlitz abketten und wieder anschlagen", "5 Körper-M beidseitig abketten", "6 Ärmel: spiegelbildlich abnehmen", "7 Ende am rechten Ärmelende"]
for i, t in enumerate(steps):
    body += f"<text x='{40 + (i%2)*380}' y='{525 + (i//2)*20}' font-size='13' fill='#222'>{t}</text>"
# Kleine Ansicht getragen
gx, gy = 930, 110
body += f"<text x='{gx+110}' y='{gy-12}' text-anchor='middle' font-size='14' fill='#222'>Fertig (Vorderansicht)</text>"
shape = (f"M{gx+60},{gy} L{gx+90},{gy} Q{gx+110},{gy+18} {gx+130},{gy} L{gx+160},{gy} L{gx+220},{gy+30} "
         f"L{gx+235},{gy+150} L{gx+205},{gy+152} L{gx+190},{gy+60} L{gx+190},{gy+230} L{gx+30},{gy+230} "
         f"L{gx+30},{gy+60} L{gx+15},{gy+152} L{gx-15},{gy+150} L{gx},{gy+30} Z")
body += f"<clipPath id='w'><path d='{shape}'/></clipPath><g clip-path='url(#w)'>"
for i, sx in enumerate(range(gx - 20, gx + 240, 12)):
    body += f"<rect x='{sx}' y='{gy}' width='12' height='240' fill='{P[(i*3)%5]}'/>"
body += "</g>"
body += f"<path d='{shape}' fill='none' stroke='#222' stroke-width='2'/>"
body += f"<rect x='{gx+30}' y='{gy+214}' width='160' height='16' fill='#2f4a35' opacity='0.85'/>"
body += f"<text x='{gx+110}' y='{gy+252}' text-anchor='middle' font-size='11' fill='#444'>Bündchen &amp; Halsblende am Schluss</text>"
body += f"<text x='{gx+110}' y='{gy+267}' text-anchor='middle' font-size='11' fill='#444'>auffassen und in Rippen stricken</text>"
save("pulli-konstruktion.svg", 1190, 600, body)
print("ok")
