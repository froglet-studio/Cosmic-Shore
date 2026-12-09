#!/usr/bin/env python3
"""Rev 185 - better Common and Rare, and an upgraded ground for every tier (Shombith, 2026-12-09, on Rev 184: "I like
A for the epic and legendary make the common and rare better too not just a green background I guess, the colored
backgrounds for all can have a updgrade").

Rev 184 A (Nocturne) is kept for Epic and Legendary. Common and Rare leave Nocturne's Blue face (Spruce, a green: the
"green background") for the Blue family's own voice (rule 6, "family": Blue holds every grey and the deep blues), so
Common is a steel grey-navy and Rare a deep cold blue. Every tier's flat face gets a ground, three ways:

    A Lantern  the rim's light pours in from the top, a vignette and a fine grain; Common brushed steel with a sheen,
               Rare cold breath drifting over frost
    B Depth    slow caustic light moving through the face, motes rising; Common calm water, Rare water freezing at
               the edges
    C Etched   a pattern etched into each tier's face: a hex plate, frost flowers, ice facets, ember scales

    python3 r185_grounds.py <out project dir>
"""
import math
import os
import random
import sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = [sys.argv[0], OUT]
import r182_cards as C  # noqa: E402
import r183_borders as BD  # noqa: E402
import r184_rarity_sets as RS  # noqa: E402
from r174_titles import at, heading, lab, notes_board, rgba, sea, txt  # noqa: E402

R = 185
FACE_COMMON = "#141A33"   # Blue family, a steel grey-navy (voice: family)
FACE_RARE = "#0A1A4F"     # Blue family, deep cold blue (voice: family)

BD.EXTRA_CSS += """
@keyframes drift{0%{transform:translateX(-12%)}100%{transform:translateX(12%)}}
.drift{animation:drift 9s ease-in-out infinite alternate}
@keyframes drift2{0%{transform:translate(8%,0)}100%{transform:translate(-8%,-4%)}}
.drift2{animation:drift2 12s ease-in-out infinite alternate}
@keyframes sweep{0%,60%{transform:translateX(-140%) skewX(-20deg)}100%{transform:translateX(360%) skewX(-20deg)}}
.sweep{position:absolute;top:0;bottom:0;width:38%;animation:sweep 6s ease-in-out infinite}
@keyframes mote{0%{transform:translateY(0);opacity:0}20%{opacity:.8}100%{transform:translateY(var(--rise));opacity:0}}
.mote{animation:mote 6s linear infinite}
"""


def pig():
    P = RS.pig("nocturne")
    P[0]["face"], P[0]["facename"] = FACE_COMMON, "Steel navy (Blue family)"
    P[1]["face"], P[1]["facename"] = FACE_RARE, "Deep blue (Blue family)"
    return P


def svgwrap(w, h, defs, art):
    return f'<svg aria-hidden="true" width="{w}" height="{h}" style="position:absolute;left:0;top:0;pointer-events:none"><defs>{defs}</defs>{art}</svg>'


def grain(w, h, s):
    fid = BD.uid("gr")
    return svgwrap(w, h, f'<filter id="{fid}"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/><feColorMatrix type="saturate" values="0"/></filter>',
                   f'<rect width="{w}" height="{h}" filter="url(#{fid})" opacity=".09" style="mix-blend-mode:overlay"/>')


def caustics(w, h, s, rng, col, op=.18, n=5):
    lines = []
    for k in range(n):
        y0 = h * (.08 + k * .16)
        pts = " ".join(f"{x:.0f},{y0 + 10 * s * math.sin(x / (38 * s + 6) + k * 1.7) + 6 * s * math.sin(x / (13 * s + 3) + k):.1f}" for x in range(-int(w * .2), int(w * 1.2), 6))
        lines.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{max(1, 3 * s):.1f}"/>')
    fid = BD.uid("cb")
    return svgwrap(w, h, f'<filter id="{fid}"><feGaussianBlur stdDeviation="{max(.8, 2.2 * s):.1f}"/></filter>',
                   f'<g class="drift" filter="url(#{fid})">{"".join(lines)}</g>')


def motes(w, h, s, rng, col, n):
    return svgwrap(w, h, "", "".join(
        f'<circle class="mote" cx="{rng.random() * w:.1f}" cy="{h * (.4 + rng.random() * .6):.1f}" r="{max(.6, (.6 + rng.random() * 1.2) * s):.1f}" fill="{col}" '
        f'style="--rise:{-(60 + rng.random() * 160) * s:.0f}px;animation-delay:-{rng.random() * 6:.1f}s;animation-duration:{5 + rng.random() * 4:.1f}s"/>' for _ in range(n)))


def snowflake(cx, cy, r, col, op, sw):
    arms = []
    for k in range(6):
        a = math.radians(k * 60 - 90)
        x1, y1 = cx + math.cos(a) * r, cy + math.sin(a) * r
        arms.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"/>')
        for t, l in [(.45, .32), (.72, .22)]:
            bx, by = cx + math.cos(a) * r * t, cy + math.sin(a) * r * t
            for d in (-1, 1):
                b = a + d * math.radians(50)
                arms.append(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx + math.cos(b) * r * l:.1f}" y2="{by + math.sin(b) * r * l:.1f}"/>')
    return f'<g stroke="{col}" stroke-opacity="{op}" stroke-width="{sw:.1f}" stroke-linecap="round">{"".join(arms)}</g>'


def etch(w, h, s, rar, col, rng):
    pid = BD.uid("pt")
    if rar == 0:
        c = 22 * s + 6
        hx = c * math.sqrt(3)
        pat = (f'<pattern id="{pid}" width="{hx:.1f}" height="{c * 3:.1f}" patternUnits="userSpaceOnUse">'
               f'<path d="M{hx / 2:.1f},0 L{hx:.1f},{c / 2:.1f} L{hx:.1f},{c * 1.5:.1f} L{hx / 2:.1f},{c * 2:.1f} L0,{c * 1.5:.1f} L0,{c / 2:.1f} Z M{hx / 2:.1f},{c * 2:.1f} L{hx / 2:.1f},{c * 3:.1f}" '
               f'fill="none" stroke="{col}" stroke-opacity=".3" stroke-width="1.2"/></pattern>')
        return svgwrap(w, h, pat, f'<rect width="{w}" height="{h}" fill="url(#{pid})"/>')
    if rar == 1:
        art = "".join(snowflake(rng.random() * w, rng.random() * h * .9, (26 + rng.random() * 40) * s + 6, col, .26 + rng.random() * .14, max(.8, 1.5 * s)) for _ in range(7))
        return svgwrap(w, h, "", art)
    if rar == 2:
        pts = [(rng.random() * w, rng.random() * h) for _ in range(16)]
        art = "".join(f'<polygon points="{x:.0f},{y:.0f} {x + (rng.random() - .5) * 120 * s:.0f},{y + (rng.random() - .5) * 120 * s:.0f} {x + (rng.random() - .5) * 120 * s:.0f},{y + (rng.random() - .5) * 120 * s:.0f}" '
                      f'fill="{col}" fill-opacity=".05" stroke="{col}" stroke-opacity=".3" stroke-width="1"/>' for x, y in pts)
        return svgwrap(w, h, "", art)
    c = 18 * s + 5
    pat = (f'<pattern id="{pid}" width="{c * 2:.1f}" height="{c * 1.4:.1f}" patternUnits="userSpaceOnUse">'
           f'<path d="M0,{c * 1.4:.1f} Q{c:.1f},0 {c * 2:.1f},{c * 1.4:.1f}" fill="none" stroke="{col}" stroke-opacity=".18" stroke-width="1"/>'
           f'<path d="M{-c:.1f},{c * .7:.1f} Q0,{-c * .7:.1f} {c:.1f},{c * .7:.1f} M{c:.1f},{c * .7:.1f} Q{c * 2:.1f},{-c * .7:.1f} {c * 3:.1f},{c * .7:.1f}" fill="none" stroke="{col}" stroke-opacity=".12" stroke-width="1"/></pattern>')
    return svgwrap(w, h, pat, f'<rect width="{w}" height="{h}" fill="url(#{pid})"/>')


def face_fn(P, way):
    old = RS.face_fn(P)

    def face(w, h, rar, g, f):
        s = w / 400
        rng = random.Random(rar * 211 + w + ord(way))
        p = P[rar]
        rim, fc = p["rim"], p["face"]
        ground = f'<div class="abs" style="inset:0;background:linear-gradient(180deg,{rgba(fc, .9)} 0,{fc} 50%,#00010A 100%)"></div>'
        light = (f'<div class="abs" style="inset:0;background:radial-gradient(90% 55% at 50% 0%,{rgba(rim, .45 if rar < 2 else .24)} 0,{rgba(rim, 0)} 100%)"></div>'
                 f'<div class="abs" style="inset:0;background:radial-gradient(120% 95% at 50% 40%,rgba(0,1,10,0) 55%,rgba(0,1,10,.62) 100%)"></div>')
        if way == "A":
            ground += light + grain(w, h, s)
        elif way == "B":
            ground += light + caustics(w, h, s, rng, rim, .32 if rar < 2 else .16, 7)
        else:
            ground += light + etch(w, h, s, rar, rim if rar else "#B9C0EE", rng)
        if rar >= 2:
            # Rev 184 A's Epic and Legendary, over the upgraded ground: swap its flat base for the ground
            html = old(w, h, rar, g, f)
            i = html.index("</div>") + len("</div>")
            return ground + html[i:]
        hz = int(h * .6)
        scrim = f'<div class="abs" style="left:0;right:0;top:{hz}px;bottom:0;background:linear-gradient(180deg,rgba(0,1,10,.45),rgba(0,1,10,.66) 30%,rgba(0,1,10,.45) 100%)"></div>'
        if rar == 0:
            if way == "A":
                art = (svgwrap(w, h, "", "".join(f'<line x1="0" y1="{y:.1f}" x2="{w}" y2="{y + 3 * s:.1f}" stroke="#E6E9FF" stroke-opacity=".09" stroke-width="1"/>'
                                                 for y in [i * 4 * s + 2 for i in range(int(h / (4 * s + 2)))]))
                       + '<div class="abs" style="inset:0;overflow:hidden"><div class="sweep" style="background:linear-gradient(90deg,rgba(230,233,255,0),rgba(230,233,255,.2),rgba(230,233,255,0))"></div></div>')
            elif way == "B":
                art = motes(w, h, s, rng, "#B9C0EE", int(10 * max(.5, s)))
            else:
                art = '<div class="abs" style="inset:0;box-shadow:inset 0 0 0 1px rgba(230,233,255,.08),inset 0 2px 0 rgba(230,233,255,.12)"></div>'
            return ground + art + scrim
        # Rare: cold
        fz = RS.face_fn(P)(w, h, 1, g, f)
        i = fz.index("</div>") + len("</div>")
        frost = fz[i:fz.rindex('<div class="abs" style="left:0;right:0;top:')]
        if way == "A":
            fid = BD.uid("fb")
            clouds = "".join(f'<ellipse cx="{rng.random() * w:.0f}" cy="{h * (.15 + rng.random() * .7):.0f}" rx="{(70 + rng.random() * 90) * s:.0f}" ry="{(22 + rng.random() * 26) * s:.0f}" fill="{rim}" fill-opacity="{.14 + rng.random() * .1:.2f}"/>' for _ in range(6))
            art = (frost + svgwrap(w, h, f'<filter id="{fid}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{max(4, 14 * s):.0f}"/></filter>',
                                   f'<g class="drift2" filter="url(#{fid})">{clouds}</g>')
                   + svgwrap(w, h, "", "".join(f'<circle class="sn" cx="{rng.random() * w:.1f}" cy="-6" r="{max(.6, (.6 + rng.random()) * s):.1f}" fill="#E6E9FF" style="--fall:{h + 12}px;--dx:{(rng.random() - .5) * 30 * s:.0f}px;animation-duration:{7 + rng.random() * 5:.1f}s;animation-delay:-{rng.random() * 10:.1f}s"/>' for _ in range(int(14 * max(.5, s))))))
        elif way == "B":
            art = frost + motes(w, h, s, rng, rim, int(14 * max(.5, s)))
        else:
            art = frost
        return ground + art + scrim
    return face


WAYS = [("A", "Lantern (recommended)", "The rim's light pours in from the top over a vignette and a fine grain. Common is brushed steel with a slow sheen; Rare is cold breath drifting over frost, with a little snow."),
        ("B", "Depth", "Slow caustic light moves through every face, like light under the sea. Common is calm water with motes; Rare is the water freezing at the edges."),
        ("C", "Etched", "A pattern is etched into each tier's face: a hex plate (Common), frost flowers (Rare), ice facets (Epic), ember scales (Legendary).")]
TIERS = ["Common &#183; steel", "Rare &#183; cold", "Epic &#183; freezing", "Legendary &#183; fire"]


def use(way):
    P = pig()
    C.FACE = face_fn(P, way)
    C.BORDER = RS.border_fn(P)
    return P


def option(key, name, line):
    P = use(key)
    b = [sea(), heading(f"Rev {R} {key}", name, line)]
    for r in range(4):
        x = 110 + r * 450
        b.append(lab(x, 214, TIERS[r], "#E6E9FF", 15))
        b.append(lab(x, 238, f'{P[r]["rimname"]} over {P[r]["facename"]}', "#8D95C8", 12))
        b.append(at(x, 312, C.card_a("Kestrel", 330, 535, rar=r)))
    b.append(at(110, 916, '<div class="row" style="gap:44px">' + "".join(C.card_a(n, 84, 136, rar=r) for r, n in enumerate(["Sable", "Marlo", "Vey", "Tamsin"])) + '</div>'))
    b.append(txt(700, 960, "Epic and Legendary are Rev 184 A, now over the same upgraded ground as Common and Rare.", 14, "#8D95C8", 900))
    BD.write_fx(f"R{R}{key}.dc.html", f"Rev {R} {key} - {name}", "".join(b))


def compare():
    b = [sea(), heading(f"Rev {R}", "Common and Rare, three ways", "Rev 184's Common and Rare on the left; the three new grounds beside them. Every face leaves the flat colour.")]
    C.FACE, C.BORDER = RS.face_fn(RS.pig("nocturne")), RS.border_fn(RS.pig("nocturne"))
    b.append(lab(110, 220, "Rev 184 A (before)", "#8D95C8", 15))
    b.append(at(110, 280, C.card_a("Sable", 240, 389, rar=0)))
    b.append(at(110, 700, C.card_a("Marlo", 200, 324, rar=1)))
    for i, (k, name, _) in enumerate(WAYS):
        use(k)
        x = 560 + i * 450
        b.append(lab(x, 220, f"{k} {name}", "#E6E9FF", 15))
        b.append(at(x, 280, C.card_a("Sable", 240, 389, rar=0)))
        b.append(at(x, 700, C.card_a("Marlo", 200, 324, rar=1)))
    BD.write_fx(f"R{R}Compare.dc.html", f"Rev {R} - Common and Rare before and after, three ways", "".join(b))


def notes():
    C.FACE = C.BORDER = None
    notes_board(f"R{R}Notes.dc.html", f"Rev {R} - notes: Common and Rare, and the ground under every tier", [
        ("Asked", ["“I like A for the epic and legendary make the common and rare better too not just a green background I guess, the colored backgrounds for all can have a updgrade”"]),
        ("What changed", ["Common and Rare leave Nocturne's Blue face (Spruce, the green) for the Blue family's own voice, which the colour set rule allows (rule 6, family): Common a steel grey-navy, Rare a deep cold blue. Epic and Legendary keep Rev 184 A.",
                          "Every face now has a ground, not a flat colour: the rim's light from the top and a vignette, plus each way's texture."]),
        ("The three ways", ["A Lantern (recommended): the quietest ground, so the pilot and the effects stay the subject; Common gets brushed steel and a sheen, Rare drifting cold breath and snow.",
                            "B Depth: the face moves like light under the sea; most alive, a little busy at small sizes.",
                            "C Etched: a pattern per tier, so even a still card says its rarity."]),
        ("Next", ["Pick a way, and the five screens (customise, intro, scoreboard, profile in Friends and factions, rewards) are published with the finished card."]),
    ])


if __name__ == "__main__":
    compare()
    for k, name, line in WAYS:
        option(k, name, line)
    notes()
