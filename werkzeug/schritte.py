#!/usr/bin/env python3
"""Zeichnet Schritt-für-Schritt-Bilder (SVG) und Animationen (GIF) der Grundtechniken.

Aufruf:  python3 werkzeug/schritte.py      (braucht cairosvg und Pillow für die GIFs)
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "bilder", "schritte")
os.makedirs(OUT, exist_ok=True)

W, H = 560, 380
FONT = "font-family='Helvetica, Arial, sans-serif'"
NEEDLE = "#c8a165"; NEEDLE_D = "#8a6a38"
OLD = "#6b6b2a"     # Garn (Olivgrün)
NEW = "#7a1f35"     # neue Masche / neue Farbe (Burgunder)
BEIGE = "#e8dcc0"
ARROW = "#d0402a"


def shade(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f < 1:
        r, g, b = (int(c * f) for c in (r, g, b))
    else:
        r, g, b = (int(c + (255 - c) * (f - 1)) for c in (r, g, b))
    return "#%02x%02x%02x" % (r, g, b)


class F:
    """Ein Bild (Frame) mit Ebenen: back < mid < front < top."""
    def __init__(self, title, step, total, text):
        self.title, self.step, self.total, self.text = title, step, total, text
        self.L = {"back": [], "mid": [], "front": [], "top": []}

    def add(self, layer, s):
        self.L[layer].append(s)

    def svg(self):
        lines = wrap(self.text, 62)
        h = H + 22 * len(lines) + 20
        out = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{h}' viewBox='0 0 {W} {h}' {FONT}>",
               "<defs><marker id='ah' markerUnits='userSpaceOnUse' markerWidth='16' markerHeight='16' refX='12' refY='8' orient='auto'>"
               f"<path d='M0,0 L16,8 L0,16 z' fill='{ARROW}'/></marker></defs>",
               f"<rect width='{W}' height='{h}' fill='#fffdf8'/>",
               f"<text x='18' y='30' font-size='18' font-weight='bold' fill='#2f4a35'>{self.title}</text>",
               f"<text x='{W-18}' y='30' font-size='15' text-anchor='end' fill='#888'>Schritt {self.step}/{self.total}</text>"]
        for k in ("back", "mid", "front", "top"):
            out += self.L[k]
        out.append(f"<rect x='0' y='{H}' width='{W}' height='{h-H}' fill='#f3ecdc'/>")
        for i, ln in enumerate(lines):
            out.append(f"<text x='18' y='{H + 28 + i*22}' font-size='16' fill='#222'>{esc(ln)}</text>")
        out.append("</svg>")
        return "\n".join(out)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def wrap(t, n):
    words, lines, cur = t.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


# ------------------------------------------------------------ Grundformen
def needle(f, x1, y1, x2, y2, layer="mid"):
    """Nadel von (x1,y1) (Ende mit Knopf) zur Spitze (x2,y2)."""
    dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    nx, ny = -uy, ux; r = 6
    bx, by = x2 - ux * 22, y2 - uy * 22
    pts = [(x1 + nx * r, y1 + ny * r), (bx + nx * r, by + ny * r), (x2, y2),
           (bx - nx * r, by - ny * r), (x1 - nx * r, y1 - ny * r)]
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts) + " Z"
    f.add(layer, f"<path d='{d}' fill='{NEEDLE}' stroke='{NEEDLE_D}' stroke-width='1.5' stroke-linejoin='round'/>")
    f.add(layer, f"<circle cx='{x1}' cy='{y1}' r='10' fill='{NEEDLE_D}'/>")


def loop(f, cx, cy, color=OLD, front_leg=True, rx=11, ry=20, tail=34):
    """Masche, die über einer waagrechten Nadel auf Höhe cy hängt."""
    d = shade(color, 0.65)
    # Ganze Schlinge hinter der Nadel
    f.add("back", f"<ellipse cx='{cx}' cy='{cy+ry*0.55}' rx='{rx}' ry='{ry}' fill='none' stroke='{color}' stroke-width='6'/>")
    # Beine nach unten ins Gestrick
    f.add("back", f"<path d='M{cx-rx},{cy+ry*0.7} Q{cx-rx+2},{cy+ry+tail*0.6} {cx-3},{cy+ry+tail}' fill='none' stroke='{color}' stroke-width='6' stroke-linecap='round'/>")
    f.add("back", f"<path d='M{cx+rx},{cy+ry*0.7} Q{cx+rx-2},{cy+ry+tail*0.6} {cx+3},{cy+ry+tail}' fill='none' stroke='{color}' stroke-width='6' stroke-linecap='round'/>")
    if front_leg:  # vorderes Bein vor der Nadel
        f.add("front", f"<path d='M{cx+rx*0.2},{cy-ry*0.45} Q{cx+rx+1},{cy-ry*0.1} {cx+rx},{cy+ry*0.6}' fill='none' stroke='{color}' stroke-width='6' stroke-linecap='round'/>")
        f.add("front", f"<path d='M{cx+rx*0.2},{cy-ry*0.45} Q{cx+rx+1},{cy-ry*0.1} {cx+rx},{cy+ry*0.6}' fill='none' stroke='{shade(color,1.3)}' stroke-width='2' stroke-linecap='round'/>")


def fabric(f, x0, x1, y0, rows=3, color=BEIGE, colors=None, step=22):
    """Ein paar Reihen Gestrick (V-Maschen) unter den Nadeln."""
    for r in range(rows):
        y = y0 + r * 18
        c = colors[r] if colors else color
        for x in range(x0, x1, step):
            f.add("back", f"<path d='M{x},{y} Q{x+3},{y+14} {x+step/2},{y+20} Q{x+step/2-1},{y+8} {x},{y} Z' fill='{shade(c,1.1)}' stroke='{shade(c,0.7)}'/>")
            f.add("back", f"<path d='M{x+step},{y} Q{x+step-3},{y+14} {x+step/2},{y+20} Q{x+step/2+1},{y+8} {x+step},{y} Z' fill='{c}' stroke='{shade(c,0.7)}'/>")


def yarn(f, d, color=OLD, layer="front", w=6):
    f.add(layer, f"<path d='{d}' fill='none' stroke='{color}' stroke-width='{w}' stroke-linecap='round' stroke-linejoin='round'/>")
    f.add(layer, f"<path d='{d}' fill='none' stroke='{shade(color,1.35)}' stroke-width='1.5' stroke-linecap='round' opacity='0.7'/>")


def ball(f, x, y, color=OLD):
    f.add("back", f"<circle cx='{x}' cy='{y}' r='22' fill='{color}' stroke='{shade(color,0.6)}' stroke-width='2'/>")
    for a in (-30, 10, 50):
        f.add("back", f"<path d='M{x-18},{y+a/6} Q{x},{y-16+a/3} {x+18},{y+a/5}' fill='none' stroke='{shade(color,1.3)}' stroke-width='1.5'/>")


def arrow(f, d):
    f.add("top", f"<path d='{d}' fill='none' stroke='{ARROW}' stroke-width='3.5' stroke-dasharray='8,5' marker-end='url(#ah)'/>")


def label(f, x, y, t, anchor="start", size=14, color="#333"):
    f.add("top", f"<text x='{x}' y='{y}' font-size='{size}' fill='{color}' text-anchor='{anchor}' "
                 f">{esc(t)}</text>")


# ------------------------------------------------------------ Szenen
NY = 150           # Höhe der Nadeln
LXS = [70, 105, 140, 175, 210]   # Maschen auf linker Nadel (210 = erste, an der Spitze)
RXS = [440, 475]                 # schon gestrickte Maschen auf rechter Nadel


def base(f, left_n=5, right_extra=(), drop_first=False, yarn_front=False, right_needle=True):
    fabric(f, 50, 510, NY + 62)
    needle(f, 20, NY, 270, NY)
    xs = LXS[:left_n] if not drop_first else LXS[:left_n - 1]
    for x in xs:
        loop(f, x, NY)
    if right_needle:
        needle(f, 540, NY, 300, NY)
    for x in RXS:
        loop(f, x, NY)
    for x, c in right_extra:
        loop(f, x, NY, color=c)
    label(f, 30, NY - 40, "linke Nadel")
    label(f, 530, NY - 40, "rechte Nadel", anchor="end")


def rechte_masche():
    T = "Rechte Masche"; N = 5; fr = []
    f = F(T, 1, N, "Ausgangslage: Die Maschen sitzen auf der linken Nadel. Der Arbeitsfaden hängt HINTER der Arbeit (von dir weg).")
    base(f)
    yarn(f, f"M475,{NY+30} C490,{NY+90} 520,{NY+120} 515,{NY+170}", layer="back"); ball(f, 515, NY+190)
    label(f, 380, NY + 145, "Faden hinten")
    fr.append(f)

    f = F(T, 2, N, "Einstechen: Mit der rechten Nadel von links nach rechts (von vorne nach hinten) in die erste Masche der linken Nadel stechen.")
    fabric(f, 50, 510, NY + 62)
    needle(f, 20, NY, 270, NY)
    for x in LXS: loop(f, x, NY)
    needle(f, 470, NY - 60, 190, NY + 14, layer="back")   # liegt hinter der linken Nadel
    for x in RXS: loop(f, x - 10, NY - 60 + (x - 440) * 0.0, front_leg=False, tail=60)
    yarn(f, f"M465,{NY+10} C490,{NY+90} 520,{NY+120} 515,{NY+170}", layer="back"); ball(f, 515, NY+190)
    arrow(f, f"M320,{NY-20} Q260,{NY-30} 220,{NY}")
    label(f, 330, NY - 75, "rechte Nadel geht hinter die linke")
    fr.append(f)

    f = F(T, 3, N, "Umschlagen: Den Arbeitsfaden von hinten gegen den Uhrzeigersinn um die Spitze der rechten Nadel legen.")
    fabric(f, 50, 510, NY + 62)
    needle(f, 20, NY, 270, NY)
    for x in LXS: loop(f, x, NY)
    needle(f, 470, NY - 60, 190, NY + 14, layer="back")
    for x in RXS: loop(f, x - 10, NY - 60, front_leg=False, tail=60)
    yarn(f, f"M465,{NY+10} C460,{NY+40} 300,{NY+40} 235,{NY+28} C215,{NY+24} 205,{NY+40} 212,{NY+52}", color=NEW, layer="top", w=5)
    yarn(f, f"M465,{NY+10} C490,{NY+90} 520,{NY+120} 515,{NY+170}", layer="back"); ball(f, 515, NY+190)
    arrow(f, f"M250,{NY+75} Q200,{NY+70} 205,{NY+30}")
    label(f, 260, NY + 105, "Faden um die Nadelspitze")
    fr.append(f)

    f = F(T, 4, N, "Durchholen: Die rechte Nadel mit dem umgelegten Faden durch die Masche nach vorne ziehen. Das ist die neue Masche!")
    fabric(f, 50, 510, NY + 62)
    needle(f, 20, NY, 270, NY)
    for x in LXS: loop(f, x, NY)
    needle(f, 540, NY - 20, 230, NY - 30, layer="front")
    loop(f, 300, NY - 28, color=NEW, tail=10, ry=16)
    for x in RXS: loop(f, x, NY - 22)
    yarn(f, f"M300,{NY-12} C330,{NY+40} 500,{NY+90} 515,{NY+170}", color=OLD, layer="back"); ball(f, 515, NY+190)
    arrow(f, f"M215,{NY-20} Q250,{NY-70} 300,{NY-60}")
    label(f, 230, NY - 85, "neue Masche nach vorne holen")
    fr.append(f)

    f = F(T, 5, N, "Abgleiten lassen: Die alte Masche von der linken Nadel rutschen lassen. Eine rechte Masche ist fertig. Weiter mit Schritt 2!")
    base(f, drop_first=True, right_extra=[(405, NEW)])
    yarn(f, f"M405,{NY+30} C430,{NY+90} 500,{NY+120} 515,{NY+170}", layer="back"); ball(f, 515, NY+190)
    arrow(f, f"M240,{NY+10} Q240,{NY+45} 215,{NY+55}")
    label(f, 250, NY + 40, "alte Masche fällt runter")
    fr.append(f)
    return "rechte-masche", fr


def linke_masche():
    T = "Linke Masche"; N = 5; fr = []
    f = F(T, 1, N, "Ausgangslage: Der Arbeitsfaden liegt VOR der Arbeit (zu dir hin).")
    base(f)
    yarn(f, f"M475,{NY+30} C470,{NY+90} 500,{NY+140} 515,{NY+170}", layer="top"); ball(f, 515, NY+190)
    label(f, 380, NY + 145, "Faden vorne")
    fr.append(f)

    f = F(T, 2, N, "Einstechen: Mit der rechten Nadel von rechts nach links, VOR der linken Nadel, in die erste Masche stechen.")
    fabric(f, 50, 510, NY + 62)
    needle(f, 20, NY, 270, NY)
    for x in LXS: loop(f, x, NY)
    needle(f, 470, NY + 40, 190, NY - 14, layer="top")   # liegt vor der linken Nadel
    for x in RXS: loop(f, x - 10, NY + 40, front_leg=True, tail=10, ry=14)
    yarn(f, f"M455,{NY+52} C470,{NY+110} 500,{NY+140} 515,{NY+170}", layer="top"); ball(f, 515, NY+190)
    arrow(f, f"M300,{NY-40} Q240,{NY-50} 200,{NY-20}")
    label(f, 280, NY - 70, "rechte Nadel geht vor die linke")
    fr.append(f)

    f = F(T, 3, N, "Umschlagen: Den Faden von vorne gegen den Uhrzeigersinn um die Spitze der rechten Nadel legen.")
    fabric(f, 50, 510, NY + 62)
    needle(f, 20, NY, 270, NY)
    for x in LXS: loop(f, x, NY)
    needle(f, 470, NY + 40, 190, NY - 14, layer="top")
    for x in RXS: loop(f, x - 10, NY + 40, front_leg=True, tail=10, ry=14)
    yarn(f, f"M455,{NY+52} C420,{NY+70} 260,{NY+20} 225,{NY-30} C215,{NY-44} 200,{NY-30} 214,{NY-12}", color=NEW, layer="top", w=5)
    yarn(f, f"M455,{NY+52} C470,{NY+110} 500,{NY+140} 515,{NY+170}", layer="top"); ball(f, 515, NY+190)
    arrow(f, f"M180,{NY-60} Q200,{NY-75} 230,{NY-55}")
    label(f, 60, NY - 70, "Faden um die Spitze")
    fr.append(f)

    f = F(T, 4, N, "Durchholen: Die rechte Nadel mit dem Faden nach hinten durch die Masche schieben.")
    fabric(f, 50, 510, NY + 62)
    needle(f, 20, NY, 270, NY)
    for x in LXS: loop(f, x, NY)
    needle(f, 540, NY - 40, 230, NY - 30, layer="back")
    loop(f, 300, NY - 34, color=NEW, tail=10, ry=16, front_leg=False)
    for x in RXS: loop(f, x, NY - 38, front_leg=False, tail=50)
    yarn(f, f"M300,{NY-18} C330,{NY+40} 480,{NY+110} 515,{NY+170}", layer="top"); ball(f, 515, NY+190)
    arrow(f, f"M215,{NY+10} Q240,{NY-80} 300,{NY-70}")
    label(f, 320, NY - 75, "nach hinten durchschieben")
    fr.append(f)

    f = F(T, 5, N, "Abgleiten lassen: Alte Masche von der linken Nadel rutschen lassen. Die linke Masche ist fertig. Faden bleibt vorne.")
    base(f, drop_first=True, right_extra=[(405, NEW)])
    yarn(f, f"M405,{NY+30} C420,{NY+100} 500,{NY+140} 515,{NY+170}", layer="top"); ball(f, 515, NY+190)
    label(f, 250, NY + 40, "fertig!")
    fr.append(f)
    return "linke-masche", fr


def abketten():
    T = "Abketten"; N = 5; fr = []

    def scene(f, rights, lifted=None, cut=False):
        fabric(f, 50, 510, NY + 62)
        needle(f, 20, NY, 250, NY)
        for x in LXS[:4]: loop(f, x, NY)
        needle(f, 540, NY, 290, NY)
        for x, c in rights: loop(f, x, NY, color=c)
        label(f, 30, NY - 40, "linke Nadel"); label(f, 530, NY - 40, "rechte Nadel", anchor="end")

    f = F(T, 1, N, "Am Reihenanfang 2 Maschen ganz normal stricken (rechts). Jetzt sind 2 Maschen auf der rechten Nadel.")
    scene(f, [(330, NEW), (370, OLD)])
    label(f, 350, NY + 50, "2 gestrickte Maschen", anchor="middle")
    fr.append(f)

    f = F(T, 2, N, "Mit der linken Nadel von vorne in die hintere (rechte) Masche stechen, also in die zuerst gestrickte.")
    scene(f, [(330, NEW), (370, OLD)])
    needle(f, 120, NY - 70, 380, NY + 6, layer="top")
    arrow(f, f"M300,{NY-80} Q360,{NY-70} 372,{NY-20}")
    label(f, 200, NY - 95, "linke Nadel in die rechte Masche")
    fr.append(f)

    f = F(T, 3, N, "Diese Masche über die vordere Masche und über die Nadelspitze heben und fallen lassen.")
    scene(f, [(330, NEW)])
    yarn(f, f"M300,{NY+10} C300,{NY-50} 350,{NY-60} 365,{NY+40}", color=OLD, layer="top")
    arrow(f, f"M380,{NY-60} Q330,{NY-100} 290,{NY-40}")
    label(f, 250, NY - 95, "drüberheben")
    fr.append(f)

    f = F(T, 4, N, "Eine Masche ist abgekettet, eine bleibt auf der rechten Nadel. Nächste Masche stricken, wieder drüberheben, und so weiter.")
    scene(f, [(330, OLD), (370, NEW)])
    f.add("back", f"<path d='M380,{NY+60} q12,-8 24,0 q12,-8 24,0 q12,-8 24,0 q12,-8 24,0' fill='none' stroke='{OLD}' stroke-width='7'/>")
    label(f, 440, NY + 95, "Abkettkante", anchor="middle")
    fr.append(f)

    f = F(T, 5, N, "Am Ende: Faden ca. 15 cm lang abschneiden und durch die letzte Masche ziehen. Fest anziehen, fertig!")
    fabric(f, 60, 500, NY + 40)
    f.add("back", f"<path d='M60,{NY+38} " + " ".join(f"q11,-8 22,0" for _ in range(20)) + f"' fill='none' stroke='{OLD}' stroke-width='7'/>")
    yarn(f, f"M500,{NY+38} C520,{NY+20} 520,{NY-10} 540,{NY-40}", layer="top")
    loop(f, 488, NY + 18, color=OLD, ry=10, tail=0)
    arrow(f, f"M520,{NY-60} Q540,{NY-20} 530,{NY+0}")
    label(f, 420, NY - 50, "Faden durchziehen")
    fr.append(f)
    return "abketten", fr


def kreuzanschlag():
    T = "Kreuzanschlag (Daumenanschlag)"; N = 6; fr = []
    TH, IX, PALM = (150, 270), (390, 230), (280, 340)

    def hand(f):
        f.add("back", f"<ellipse cx='{TH[0]}' cy='{TH[1]}' rx='26' ry='34' fill='#f1c9a5' stroke='#b88a66' stroke-width='2'/>")
        f.add("back", f"<ellipse cx='{IX[0]}' cy='{IX[1]}' rx='24' ry='38' fill='#f1c9a5' stroke='#b88a66' stroke-width='2'/>")
        label(f, TH[0], TH[1] + 4, "Daumen", anchor="middle", size=12)
        label(f, IX[0], IX[1] + 4, "Zeigefinger", anchor="middle", size=12)

    def sticks(f, n, xs0=230):
        needle(f, 40, 120, 340, 120)
        for i in range(n):
            loop(f, xs0 - i * 34, 120, tail=6, ry=14)

    f = F(T, 1, N, "Fadenende abmessen: etwa 3- bis 4-mal so lang wie das Strickstück breit wird. Dort eine Schlinge machen und auf die Nadel legen.")
    needle(f, 40, 120, 340, 120)
    loop(f, 230, 120, tail=6, ry=14)
    yarn(f, "M226,154 C200,220 120,240 60,300", layer="back"); label(f, 40, 330, "Fadenende (lang)")
    yarn(f, "M234,154 C260,220 400,250 470,300", layer="back"); ball(f, 490, 315)
    label(f, 420, 360, "zum Knäuel", anchor="middle")
    fr.append(f)

    f = F(T, 2, N, "Steinschleuder-Griff: Fadenende über den Daumen, Knäuelfaden über den Zeigefinger. Beide Fäden in der Handfläche festhalten.")
    hand(f); sticks(f, 1)
    yarn(f, f"M226,154 C200,200 120,215 {TH[0]-30},{TH[1]-10} C{TH[0]-40},{TH[1]+40} {TH[0]+30},{TH[1]+40} {PALM[0]},{PALM[1]}", layer="front")
    yarn(f, f"M234,154 C280,170 {IX[0]-10},{IX[1]-60} {IX[0]+20},{IX[1]-30} C{IX[0]+40},{IX[1]+20} {IX[0]},{IX[1]+70} {PALM[0]},{PALM[1]}", layer="front")
    f.add("top", f"<circle cx='{PALM[0]}' cy='{PALM[1]}' r='9' fill='#f1c9a5' stroke='#b88a66'/>")
    label(f, PALM[0] + 14, PALM[1] + 6, "festhalten")
    fr.append(f)

    f = F(T, 3, N, "Mit der Nadel von unten in die Schlinge um den Daumen stechen.")
    hand(f)
    needle(f, 40, 160, 210, 250, layer="top")
    loop(f, 110, 182, tail=6, ry=14)
    yarn(f, f"M106,212 C110,240 100,260 {TH[0]-30},{TH[1]-10} C{TH[0]-40},{TH[1]+40} {TH[0]+30},{TH[1]+40} {PALM[0]},{PALM[1]}", layer="back")
    yarn(f, f"M114,212 C220,200 {IX[0]-10},{IX[1]-60} {IX[0]+20},{IX[1]-30} C{IX[0]+40},{IX[1]+20} {IX[0]},{IX[1]+70} {PALM[0]},{PALM[1]}", layer="back")
    arrow(f, f"M110,330 Q150,320 185,262")
    label(f, 30, 360, "von unten in die Daumenschlinge")
    fr.append(f)

    f = F(T, 4, N, "Mit der Nadelspitze den Faden vom Zeigefinger von oben holen.")
    hand(f)
    needle(f, 40, 160, 330, 210, layer="top")
    loop(f, 110, 172, tail=6, ry=14)
    yarn(f, f"M106,202 C110,240 100,260 {TH[0]-30},{TH[1]-10} C{TH[0]-40},{TH[1]+40} {TH[0]+30},{TH[1]+40} {PALM[0]},{PALM[1]}", layer="back")
    yarn(f, f"M114,202 C200,190 300,190 315,215 C330,230 {IX[0]-10},{IX[1]-60} {IX[0]+20},{IX[1]-30} C{IX[0]+40},{IX[1]+20} {IX[0]},{IX[1]+70} {PALM[0]},{PALM[1]}", color=NEW, layer="top", w=5)
    arrow(f, f"M330,160 Q360,170 340,200")
    label(f, 300, 145, "Zeigefinger-Faden holen")
    fr.append(f)

    f = F(T, 5, N, "Mit dem geholten Faden zurück durch die Daumenschlinge nach unten/vorne ziehen.")
    hand(f)
    needle(f, 40, 140, 230, 230, layer="top")
    loop(f, 110, 158, tail=6, ry=14)
    loop(f, 200, 205, color=NEW, tail=4, ry=12)
    yarn(f, f"M196,229 C190,260 {TH[0]-10},{TH[1]-20} {TH[0]-30},{TH[1]-10} C{TH[0]-40},{TH[1]+40} {TH[0]+30},{TH[1]+40} {PALM[0]},{PALM[1]}", layer="back")
    yarn(f, f"M204,229 C260,230 {IX[0]-10},{IX[1]-60} {IX[0]+20},{IX[1]-30} C{IX[0]+40},{IX[1]+20} {IX[0]},{IX[1]+70} {PALM[0]},{PALM[1]}", layer="back")
    arrow(f, f"M260,180 Q240,230 230,255")
    label(f, 270, 175, "zurück durch die Daumenschlinge")
    fr.append(f)

    f = F(T, 6, N, "Daumen aus der Schlinge nehmen und den Faden sanft anziehen. Neue Masche! Ab Schritt 2 wiederholen, bis genug Maschen da sind.")
    hand(f); sticks(f, 2)
    yarn(f, f"M192,154 C200,200 120,215 {TH[0]-30},{TH[1]-10} C{TH[0]-40},{TH[1]+40} {TH[0]+30},{TH[1]+40} {PALM[0]},{PALM[1]}", layer="front")
    yarn(f, f"M234,154 C280,170 {IX[0]-10},{IX[1]-60} {IX[0]+20},{IX[1]-30} C{IX[0]+40},{IX[1]+20} {IX[0]},{IX[1]+70} {PALM[0]},{PALM[1]}", layer="front")
    label(f, 200, 85, "2 Maschen", anchor="middle")
    fr.append(f)
    return "kreuzanschlag", fr


def farbwechsel():
    T = "Farbwechsel bei Streifen"; N = 4; fr = []
    A, B = "#6b4226", BEIGE

    def cloth(f, cols):
        fabric(f, 120, 450, 330 - len(cols) * 18, rows=len(cols), colors=cols[::-1])

    f = F(T, 1, N, "Am Anfang einer Hinreihe: Neue Farbe neben die alte legen. Beide Fadenenden ca. 15 cm hängen lassen.")
    cloth(f, [A] * 6)
    yarn(f, "M120,222 C100,230 90,260 80,300", color=A, layer="top")
    yarn(f, "M122,214 C90,190 70,160 60,120", color=B, layer="top")
    label(f, 50, 105, "neue Farbe"); label(f, 40, 320, "alter Faden")
    fr.append(f)

    f = F(T, 2, N, "Mit der neuen Farbe einfach weiterstricken. Die ersten Maschen locker halten, später zieht man die Enden zurecht.")
    cloth(f, [B, B] + [A] * 6)
    yarn(f, "M120,186 C100,200 95,230 85,260", color=B, layer="top")
    yarn(f, "M120,222 C100,230 90,260 80,300", color=A, layer="top")
    label(f, 300, 160, "2 Reihen neue Farbe", anchor="middle")
    fr.append(f)

    f = F(T, 3, N, "Schmale Streifen (alle 2 Reihen Wechsel): Den Faden nicht abschneiden, sondern am Rand locker nach oben mitführen.")
    cloth(f, [A, A, B, B, A, A, B, B])
    yarn(f, "M118,186 C108,170 108,150 118,186", color=A, layer="top")
    yarn(f, "M118,186 C104,200 104,240 118,258 C104,270 104,300 116,316", color=A, layer="top", w=4)
    yarn(f, "M118,222 C106,240 106,270 118,290", color=B, layer="top", w=4)
    arrow(f, "M80,300 Q70,240 95,190")
    label(f, 20, 330, "Faden am Rand mitführen")
    fr.append(f)

    f = F(T, 4, N, "Zum Schluss: Fadenenden auf der Rückseite mit der Wollnadel durch Maschen der GLEICHEN Farbe fädeln (ca. 5 cm), dann abschneiden.")
    cloth(f, [A, A, B, B, B, B])
    f.add("top", "<line x1='140' y1='250' x2='290' y2='200' stroke='#999' stroke-width='5' stroke-linecap='round'/>")
    f.add("top", "<ellipse cx='150' cy='247' rx='6' ry='3' fill='#fffdf8' stroke='#999' stroke-width='1.5' transform='rotate(-18 150 247)'/>")
    yarn(f, "M150,247 C130,260 110,250 110,230", color=A, layer="top", w=4)
    label(f, 320, 190, "Wollnadel (Rückseite)")
    fr.append(f)
    return "farbwechsel", fr


# ------------------------------------------------------------ Ausgabe
def main():
    try:
        import cairosvg
        from PIL import Image
        import io
        can_gif = True
    except ImportError:
        can_gif = False
        print("cairosvg/Pillow fehlt: erzeuge nur SVGs")
    for fn in (kreuzanschlag, rechte_masche, linke_masche, abketten, farbwechsel):
        name, frames = fn()
        imgs = []
        for i, fr in enumerate(frames, 1):
            svg = fr.svg()
            p = os.path.join(OUT, f"{name}-{i}.svg")
            open(p, "w").write(svg)
            if can_gif:
                png = cairosvg.svg2png(bytestring=svg.encode(), output_width=W)
                imgs.append(Image.open(io.BytesIO(png)).convert("RGB"))
        if can_gif and imgs:
            size = (W, max(im.height for im in imgs))
            fixed = []
            for im in imgs:
                c = Image.new("RGB", size, (243, 236, 220)); c.paste(im, (0, 0)); fixed.append(c.quantize(colors=128))
            fixed[0].save(os.path.join(OUT, f"{name}.gif"), save_all=True, append_images=fixed[1:],
                          duration=[2600] * (len(fixed) - 1) + [3600], loop=0, optimize=True)
        print(name, len(frames))


if __name__ == "__main__":
    main()
