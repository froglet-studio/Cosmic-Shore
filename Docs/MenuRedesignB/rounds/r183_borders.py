#!/usr/bin/env python3
"""Rev 183 - rarity borders with effects on card A (Shombith, 2026-12-09: "Do something with the borders bro like fiery
for legendary etc cold vibes freezing effects effects as well. Draw these first").

The ladder runs cold to hot: Common a clean line, Rare cold (frost breath), Epic freezing (ice), Legendary fire. Four
ways to draw it (A-D). Colours are palette steps only (Docs/UI/froglet-tokens.json): ice from blue-84 / blue-76 /
jade-92 and the light ink, fire from fire-44 to gold-92. Effects are inline SVG (turbulence filters, SMIL) and CSS
keyframes, so the board animates as the game would.

    python3 r184_borders.py <out project dir>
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

from r174_titles import RAR, at, heading, lab, notes_board, pips, sea, txt, write  # noqa: E402

INK = "#E6E9FF"
ICE = ["#B9C9FA", "#96ACFC", "#7BFEF3"]          # blue-84, blue-76, jade-92
FIRE = ["#9E0101", "#EF0B06", "#FE5645", "#FB8E7E", "#EF9D06", "#FFBC5D", "#FEE297"]  # fire-44..fire-76, gold-76..92
R = 183
_n = [0]


def uid(p):
    _n[0] += 1
    return f"{p}{_n[0]}"


def edge_pts(w, h, step, rng, corners_only=False, top_only=False):
    """Points round the card's edge with their outward normals: (x, y, angle in degrees, 0 at up)."""
    out = []
    sides = [((0, 0), (w, 0), 0)] if top_only else [((0, 0), (w, 0), 0), ((w, 0), (w, h), 90), ((w, h), (0, h), 180), ((0, h), (0, 0), 270)]
    for (x0, y0), (x1, y1), ang in sides:
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(2, int(L / step))
        for i in range(n + 1):
            t = i / n
            if corners_only and .24 < t < .76:
                continue
            j = (rng.random() - .5) * step * .6
            tt = min(1, max(0, t + j / L))
            out.append((x0 + (x1 - x0) * tt, y0 + (y1 - y0) * tt, ang, min(tt, 1 - tt)))
    return out


def outline(w, h, m, cut=9):
    return f"{m + cut},{m} {m + w},{m} {m + w},{m + h - cut} {m + w - cut},{m + h} {m},{m + h} {m},{m + cut}"


def svg(w, h, m, inner, defs=""):
    return (f'<svg aria-hidden="true" width="{w + 2 * m}" height="{h + 2 * m}" viewBox="0 0 {w + 2 * m} {h + 2 * m}" '
            f'style="position:absolute;left:{-m}px;top:{-m}px;overflow:visible;pointer-events:none"><defs>{defs}</defs>{inner}</svg>')


# ------------------------------------------------------------------------------------------------ pieces
def line(w, h, m, col, sw, op=1, extra=""):
    return f'<polygon points="{outline(w, h, m)}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-opacity="{op}" {extra}/>'


def flames(w, h, m, s, rng, pts, length, width, fid, grad):
    """Flame tongues standing out from the edge, flickering, wavered by a moving turbulence."""
    tongues = []
    for (x, y, ang, edge) in pts:
        L = length * (.55 + rng.random() * .75) * (.6 if edge < .02 else 1)
        W = width * (.7 + rng.random() * .6)
        d = f"M{-W / 2:.1f},0 C{-W / 2:.1f},{-L * .45:.1f} {-W * .1:.1f},{-L * .6:.1f} 0,{-L:.1f} C{W * .1:.1f},{-L * .6:.1f} {W / 2:.1f},{-L * .45:.1f} {W / 2:.1f},0 Z"
        dl = rng.random() * .9
        du = .45 + rng.random() * .4
        tongues.append(f'<g transform="translate({x + m:.1f},{y + m:.1f}) rotate({ang})"><path class="fl" d="{d}" fill="url(#{grad})" style="animation-duration:{du:.2f}s;animation-delay:-{dl:.2f}s"/></g>')
    defs = (f'<linearGradient id="{grad}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{FIRE[1]}"/><stop offset=".45" stop-color="{FIRE[4]}"/>'
            f'<stop offset=".85" stop-color="{FIRE[6]}"/><stop offset="1" stop-color="{FIRE[6]}" stop-opacity="0"/></linearGradient>'
            f'<filter id="{fid}" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency="0.035 0.09" numOctaves="2" seed="4">'
            f'<animate attributeName="baseFrequency" dur="2.4s" values="0.035 0.09;0.04 0.13;0.035 0.09" repeatCount="indefinite"/></feTurbulence>'
            f'<feDisplacementMap in="SourceGraphic" scale="{max(4, 10 * s):.0f}"/><feGaussianBlur stdDeviation="{max(.4, .7 * s):.1f}"/></filter>')
    return defs, f'<g filter="url(#{fid})" style="mix-blend-mode:screen">{"".join(tongues)}</g>'


def embers(w, h, m, s, rng, n, top_bias=False):
    out = []
    for _ in range(n):
        if top_bias or rng.random() < .5:
            x, y = rng.random() * w, 0
        else:
            x, y = (0 if rng.random() < .5 else w), rng.random() * h
        r = max(.8, (1 + rng.random() * 1.6) * s)
        col = FIRE[4 + rng.randrange(3)]
        out.append(f'<circle class="em" cx="{x + m:.1f}" cy="{y + m:.1f}" r="{r:.1f}" fill="{col}" style="--rise:{-(30 + rng.random() * 70) * s:.0f}px;--dx:{(rng.random() - .5) * 30 * s:.0f}px;'
                   f'animation-duration:{1.6 + rng.random() * 1.8:.2f}s;animation-delay:-{rng.random() * 3:.2f}s"/>')
    return "".join(out)


def shards(w, h, m, s, rng, pts, length, width, grad):
    out = []
    for (x, y, ang, edge) in pts:
        L = length * (.35 + rng.random() * .9) * (.5 if edge < .02 else 1)
        W = width * (.6 + rng.random() * .7)
        tilt = ang + (rng.random() - .5) * 34
        out.append(f'<g transform="translate({x + m:.1f},{y + m:.1f}) rotate({tilt:.1f})"><polygon points="{-W / 2:.1f},2 {W / 2:.1f},2 {W * .08:.1f},{-L:.1f}" fill="url(#{grad})" stroke="{INK}" stroke-width=".6" stroke-opacity=".7"/></g>')
    defs = (f'<linearGradient id="{grad}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{ICE[1]}" stop-opacity=".95"/>'
            f'<stop offset=".6" stop-color="{ICE[0]}" stop-opacity=".8"/><stop offset="1" stop-color="{INK}" stop-opacity=".95"/></linearGradient>')
    return defs, "".join(out)


def sparkles(w, h, m, s, rng, n, inside=False):
    out = []
    for _ in range(n):
        if inside:
            x, y = rng.random() * w, rng.random() * h * .25
        else:
            side = rng.randrange(4)
            t = rng.random()
            x, y = [(t * w, 0), (w, t * h), (t * w, h), (0, t * h)][side]
        r = (2.5 + rng.random() * 3.5) * s
        out.append(f'<g class="tw" style="animation-delay:-{rng.random() * 3:.2f}s;animation-duration:{2 + rng.random() * 2:.2f}s;transform-origin:{x + m:.1f}px {y + m:.1f}px">'
                   f'<path d="M{x + m:.1f},{y + m - r:.1f} L{x + m + r * .22:.1f},{y + m:.1f} L{x + m:.1f},{y + m + r:.1f} L{x + m - r * .22:.1f},{y + m:.1f} Z '
                   f'M{x + m - r:.1f},{y + m:.1f} L{x + m:.1f},{y + m + r * .22:.1f} L{x + m + r:.1f},{y + m:.1f} L{x + m:.1f},{y + m - r * .22:.1f} Z" fill="{INK}"/></g>')
    return "".join(out)


def frost_filter(fid, s, freq=".9", scale=3):
    return (f'<filter id="{fid}" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="2" seed="7"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="{max(2, scale * s):.0f}"/></filter>')


def mist(w, h, m, col, op, blur, fid):
    return (f'<filter id="{fid}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{blur}"/></filter>',
            f'<polygon class="breath" points="{outline(w, h, m)}" fill="none" stroke="{col}" stroke-width="{blur * 2.2:.0f}" stroke-opacity="{op}" filter="url(#{fid})"/>')


def snow(w, h, s, rng, n):
    flakes = []
    for _ in range(n):
        x = rng.random() * w
        r = max(.8, (.8 + rng.random() * 1.6) * s)
        flakes.append(f'<circle class="sn" cx="{x:.1f}" cy="-6" r="{r:.1f}" fill="{INK}" style="--fall:{h + 12}px;--dx:{(rng.random() - .5) * 40 * s:.0f}px;'
                      f'animation-duration:{5 + rng.random() * 5:.1f}s;animation-delay:-{rng.random() * 9:.1f}s"/>')
    return (f'<svg aria-hidden="true" width="{w}" height="{h}" style="position:absolute;left:0;top:0;pointer-events:none;overflow:hidden">{"".join(flakes)}</svg>')


# ------------------------------------------------------------------------------------------------ the four ways
def way_a(w, h, rar, g):
    """A Living edge: the effect runs the whole way round the card."""
    s = w / 400
    rng = random.Random(rar * 31 + w)
    m = int(70 * s) + 8
    if rar == 0:
        return "", svg(w, h, m, line(w, h, m, "#5A6399", 1.5))
    if rar == 1:
        md, mi = mist(w, h, m, ICE[1], .55, max(3, 9 * s), uid("mi"))
        fid = uid("fr")
        inner = mi + line(w, h, m, ICE[1], max(1.5, 2 * s), 1, f'filter="url(#{fid})"') + sparkles(w, h, m, s, rng, 6)
        return "", svg(w, h, m, inner, md + frost_filter(fid, s))
    if rar == 2:
        gid, fid = uid("ig"), uid("fr")
        md, mi = mist(w, h, m, ICE[2], .5, max(3, 10 * s), uid("mi"))
        sd, sh = shards(w, h, m, s, rng, edge_pts(w, h, 15 * s + 4, rng), 26 * s + 3, 9 * s + 2, gid)
        inner = mi + sh + line(w, h, m, INK, max(1.5, 2.2 * s), 1, f'filter="url(#{fid})"') + sparkles(w, h, m, s, rng, 10)
        return "", svg(w, h, m, inner, md + sd + frost_filter(fid, s, ".6", 4))
    fid, gid = uid("ff"), uid("fg")
    fd, fl = flames(w, h, m, s, rng, edge_pts(w, h, 13 * s + 3, rng), 50 * s + 4, 24 * s + 4, fid, gid)
    hid = uid("ht")
    heat = (f'<filter id="{hid}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{max(4, 14 * s):.0f}"/></filter>')
    glow = f'<polygon points="{outline(w, h, m)}" fill="none" stroke="{FIRE[2]}" stroke-width="{max(6, 22 * s):.0f}" stroke-opacity=".55" filter="url(#{hid})"/>'
    inner = glow + fl + line(w, h, m, FIRE[6], max(1.5, 2.2 * s)) + embers(w, h, m, s, rng, int(26 * max(.5, s)))
    return "", svg(w, h, m, inner, fd + heat)


def way_b(w, h, rar, g):
    """B Corners: the line stays clean; the effect gathers at the four corners, so the card reads at any size."""
    s = w / 400
    rng = random.Random(rar * 17 + w)
    m = int(80 * s) + 8
    base = {0: line(w, h, m, "#5A6399", 1.5), 1: line(w, h, m, ICE[1], max(1.5, 2 * s)), 2: line(w, h, m, INK, max(1.5, 2.2 * s)),
            3: line(w, h, m, FIRE[5], max(1.5, 2.4 * s))}[rar]
    if rar == 0:
        cs = 22 * s + 6
        ticks = "".join(f'<polyline points="{a}" fill="none" stroke="{INK}" stroke-width="{max(1.5, 2 * s):.1f}"/>' for a in [
            f"{m},{m + cs} {m},{m} {m + cs},{m}", f"{m + w - cs},{m} {m + w},{m} {m + w},{m + cs}",
            f"{m + w},{m + h - cs} {m + w},{m + h} {m + w - cs},{m + h}", f"{m + cs},{m + h} {m},{m + h} {m},{m + h - cs}"])
        return "", svg(w, h, m, base + ticks)
    pts = edge_pts(w, h, 9 * s + 3, rng, corners_only=True)
    if rar == 1:
        md, mi = mist(w, h, m, ICE[1], .45, max(3, 8 * s), uid("mi"))
        sd, sh = shards(w, h, m, s, rng, pts[::2], 14 * s + 2, 6 * s + 2, uid("ig"))
        return "", svg(w, h, m, mi + sh + base + sparkles(w, h, m, s, rng, 4), md + sd)
    if rar == 2:
        sd, sh = shards(w, h, m, s, rng, pts, 40 * s + 4, 11 * s + 2, uid("ig"))
        md, mi = mist(w, h, m, ICE[2], .5, max(3, 10 * s), uid("mi"))
        return "", svg(w, h, m, mi + sh + base + sparkles(w, h, m, s, rng, 8), md + sd)
    fid, gid = uid("ff"), uid("fg")
    fd, fl = flames(w, h, m, s, rng, pts, 64 * s + 5, 18 * s + 3, fid, gid)
    return "", svg(w, h, m, fl + base + embers(w, h, m, s, rng, int(18 * max(.5, s))), fd)


def way_c(w, h, rar, g):
    """C Aura: the effect lives in the air round the card and over its face: heat and rising flame, cold mist and snow."""
    s = w / 400
    rng = random.Random(rar * 7 + w)
    m = int(110 * s) + 8
    if rar == 0:
        return "", svg(w, h, m, line(w, h, m, "#5A6399", 1.5))
    if rar in (1, 2):
        col = ICE[1] if rar == 1 else ICE[2]
        md, mi = mist(w, h, m, col, .6 if rar == 2 else .4, max(5, (18 if rar == 2 else 12) * s), uid("mi"))
        front = ""
        if rar == 2:
            front = (f'<div class="abs sls" style="inset:0;pointer-events:none;background:radial-gradient(140% 90% at 50% 50%,rgba(185,201,250,0) 62%,rgba(185,201,250,.38) 100%)"></div>'
                     + snow(w, h, s, rng, int(34 * max(.4, s))))
        else:
            front = snow(w, h, s, rng, int(12 * max(.4, s)))
        return "", svg(w, h, m, mi + line(w, h, m, col if rar == 1 else INK, max(1.5, 2 * s)) + sparkles(w, h, m, s, rng, 6 if rar == 2 else 3), md) + front
    fid, gid = uid("ff"), uid("fg")
    fd, fl = flames(w, h, m, s, rng, edge_pts(w, h, 8 * s + 3, rng, top_only=True), 110 * s + 6, 26 * s + 4, fid, gid)
    hid = uid("ht")
    defs = fd + f'<filter id="{hid}" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="{max(6, 26 * s):.0f}"/></filter>'
    glow = f'<polygon class="breath" points="{outline(w, h, m)}" fill="none" stroke="{FIRE[2]}" stroke-width="{max(8, 40 * s):.0f}" stroke-opacity=".5" filter="url(#{hid})"/>'
    front = f'<div class="abs sls" style="inset:0;pointer-events:none;background:linear-gradient(0deg,rgba(254,86,69,.22),rgba(254,86,69,0) 30%)"></div>'
    return svg(w, h, m, glow, defs), svg(w, h, m, fl + line(w, h, m, FIRE[6], max(1.5, 2.2 * s)) + embers(w, h, m, s, rng, int(30 * max(.5, s)), top_bias=True)) + front


def cracks(w, h, m, s, rng, n, col, sw, cls=""):
    out = []
    pts = edge_pts(w, h, max(20, 60 * s), rng)
    for (x, y, ang, edge) in pts[:n]:
        a = math.radians(ang)
        nx, ny = math.sin(a), -math.cos(a)
        tx, ty = -ny, nx
        seg = [(x + m, y + m)]
        for k in range(rng.randrange(3, 6)):
            d = (k + 1) * 5 * s
            seg.append((x + m + tx * (rng.random() - .5) * 16 * s + nx * (rng.random() - .5) * 10 * s + tx * d * (1 if rng.random() < .5 else -1) * .6,
                        y + m + ty * (rng.random() - .5) * 16 * s + ny * (rng.random() - .5) * 10 * s))
        out.append(f'<polyline class="{cls}" points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in seg)}" fill="none" stroke="{col}" stroke-width="{sw:.1f}" style="animation-delay:-{rng.random() * 2:.2f}s"/>')
    return "".join(out)


def way_d(w, h, rar, g):
    """D Fracture: the frame is a thick band of material: steel, frosted steel, ice, then cooling lava with live cracks."""
    s = w / 400
    rng = random.Random(rar * 13 + w)
    m = int(40 * s) + 8
    band = max(5, 16 * s)
    if rar == 0:
        return "", svg(w, h, m, line(w, h, m, "#434C89", band, .9) + line(w, h, m, "#747BAD", 1))
    if rar == 1:
        fid = uid("fr")
        return "", svg(w, h, m, line(w, h, m, "#434C89", band, .9) + f'<g filter="url(#{fid})">{line(w, h, m, ICE[0], band * .55, .55)}</g>' + line(w, h, m, ICE[1], 1.2),
                       frost_filter(fid, s, "1.4", 3))
    if rar == 2:
        fid = uid("fr")
        md, mi = mist(w, h, m, ICE[2], .45, max(3, 9 * s), uid("mi"))
        inner = (mi + line(w, h, m, ICE[1], band, .55) + f'<g filter="url(#{fid})">{line(w, h, m, ICE[0], band * .6, .7)}</g>'
                 + cracks(w, h, m, s, rng, 26, INK, max(.8, 1.4 * s)) + line(w, h, m, INK, 1.2) + sparkles(w, h, m, s, rng, 8))
        return "", svg(w, h, m, inner, md + frost_filter(fid, s, ".5", 6))
    hid = uid("ht")
    defs = f'<filter id="{hid}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{max(3, 10 * s):.0f}"/></filter>'
    inner = (f'<polygon class="breath" points="{outline(w, h, m)}" fill="none" stroke="{FIRE[1]}" stroke-width="{band * 1.8:.0f}" stroke-opacity=".6" filter="url(#{hid})"/>'
             + line(w, h, m, "#1A0A08", band, 1) + cracks(w, h, m, s, rng, 60, FIRE[5], max(1.2, 3 * s), "lava") + cracks(w, h, m, s, rng, 30, FIRE[6], max(.8, 1.4 * s), "lava")
             + line(w, h, m, FIRE[4], 1.2) + embers(w, h, m, s, rng, int(16 * max(.5, s))))
    return "", svg(w, h, m, inner, defs)


WAYS = {"A": way_a, "B": way_b, "C": way_c, "D": way_d}
EXTRA_CSS = """
@keyframes flick{0%{transform:scaleY(.78) scaleX(1.05)}50%{transform:scaleY(1.08) scaleX(.94)}100%{transform:scaleY(.9) scaleX(1)}}
.fl{transform-box:fill-box;transform-origin:50% 100%;animation:flick .6s ease-in-out infinite alternate}
@keyframes ember{0%{transform:translate(0,0);opacity:0}15%{opacity:1}100%{transform:translate(var(--dx),var(--rise));opacity:0}}
.em{animation:ember 2.4s linear infinite}
@keyframes twinkle{0%,100%{transform:scale(.2);opacity:0}50%{transform:scale(1);opacity:.95}}
.tw{animation:twinkle 3s ease-in-out infinite}
@keyframes breath{0%,100%{opacity:.55}50%{opacity:1}}
.breath{animation:breath 3.2s ease-in-out infinite}
@keyframes fall{0%{transform:translate(0,0);opacity:0}10%{opacity:.9}100%{transform:translate(var(--dx),var(--fall));opacity:.2}}
.sn{animation:fall 7s linear infinite}
@keyframes lava{0%,100%{stroke-opacity:.55}50%{stroke-opacity:1}}
.lava{animation:lava 1.8s ease-in-out infinite}
"""


def write_fx(name, title, body, w=1920, h=1080):
    import r174_titles as K
    css0 = K.CSS
    K.CSS = css0 + EXTRA_CSS
    try:
        write(name, title, body, w, h)
    finally:
        K.CSS = css0


NAMES = {"A": "A Living edge (recommended)", "B": "B Corners", "C": "C Aura", "D": "D Fracture"}
LINES = {"A": "The effect runs the whole way round: frost breath, then ice shards, then flames licking out of the edge with embers.",
         "B": "The line stays clean and the effect gathers at the four corners. Strongest at small sizes, quietest on the profile.",
         "C": "The effect lives in the air and over the card's face: cold mist and falling snow, then heat glow and flames rising off the top.",
         "D": "The frame becomes a band of material: steel, frosted steel, cracked ice, then cooling lava with glowing cracks."}
TIERS = ["Common &#183; a clean line", "Rare &#183; cold", "Epic &#183; freezing", "Legendary &#183; fire"]


def option(key):
    C.BORDER = WAYS[key]
    b = [sea(), heading(f"Rev {R} {key}", NAMES[key], LINES[key])]
    for r in range(4):
        x = 100 + r * 450
        b.append(lab(x, 214, TIERS[r], "#E6E9FF", 15))
        b.append(at(x, 336, C.card_a("Kestrel", 340, 551, rar=r)))
    b.append(at(100, 912, '<div class="row" style="gap:30px">' + "".join(f'<div class="row" style="gap:14px">{C.card_a(n, 90, 146, rar=r)}</div>'
                                                                         for r, n in enumerate(["Sable", "Marlo", "Vey", "Tamsin"])) + '</div>'))
    b.append(txt(700, 980, "At 90 px wide: a friends row or a six-pilot intro. Every effect is drawn at the card's scale.", 14, "#8D95C8", 600))
    write_fx(f"R{R}{key}.dc.html", f"Rev {R} {key} - {NAMES[key]}", "".join(b))


def compare():
    b = [sea(), heading(f"Rev {R}", "Rarity borders, four ways: cold to fire", "The two loudest tiers side by side: Epic freezing (top) and Legendary fire (bottom), the same card each time.")]
    for i, k in enumerate("ABCD"):
        C.BORDER = WAYS[k]
        x = 120 + i * 450
        b.append(lab(x, 220, NAMES[k], "#E6E9FF", 15))
        b.append(at(x, 262, C.card_a("Vey", 230, 373, rar=2)))
        b.append(at(x, 700, C.card_a("Kestrel", 170, 276, rar=3)))
        b.append(at(x + 212, 700, C.card_a("Tamsin", 110, 178, rar=3)))
    b.append(txt(120, 1036, "Colours are palette steps: ice from blue-84, blue-76 and jade-92; fire from fire-60 to gold-92. Rarity is no longer told by the frame alone: the effect is the rarity.", 14, "#8D95C8", 1600))
    write_fx(f"R{R}Compare.dc.html", f"Rev {R} - Epic and Legendary borders side by side, all four ways", "".join(b))


def notes():
    C.BORDER = None
    notes_board(f"R{R}Notes.dc.html", f"Rev {R} - notes: the effects, the colours, what to pick", [
        ("Asked", ["“Do something with the borders bro like fiery for legendary etc cold vibes freezing effects effects as well. Draw these first”",
                   "So the rarity ladder runs cold to hot: Common a clean line, Rare cold, Epic freezing, Legendary on fire. The five screens wait for this pick."]),
        ("The four ways", ["A Living edge (recommended): the whole border is alive, so the rarity reads from across the room, and the flames read as fire, not glow.",
                           "B Corners: the quietest. Best where many cards sit together (intro, faction roster).",
                           "C Aura: the most dramatic on the profile and the reward reveal; the snow and heat cross the card's face.",
                           "D Fracture: a material frame, closest to a physical card. The ice and lava cracks are the effect."]),
        ("Colours", ["Ice: blue-84, blue-76, jade-92 and the light ink. Fire: fire-44 to fire-76, gold-76 to gold-92. No new colour.",
                     "This changes one earlier rule of the round: rarity was told without colour. Now Rare and Epic are cold blues and Legendary is fire. Queued as a design feedback row so the style guide can follow."]),
        ("In Unity", ["A shader on the card's frame: a scrolling noise for flames and embers (a particle strip), a frost noise and shard sprites for ice. Small cards turn particle counts down."]),
    ])


if __name__ == "__main__":
    compare()
    for k in "ABCD":
        option(k)
    notes()
