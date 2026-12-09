#!/usr/bin/env python3
"""Rev 184 - rarity as a colour set: the effect inside the card, the theme outside (Shombith, 2026-12-09, on Rev 183:
"D I find somewhat cool, bro you can do so much better inside the card with the theme outside the card come on look at
our color set rule and make it like that, I am not down with this").

The colour set rule (Docs/VesselModels/colour_sets.json, .claude/skills/colour-set): every domain is a RIM pigment (the
edge, the glow, the name) and a FACE pigment (the body). Here a rarity is a domain of the player's own colour set:

    Common     Blue's face, a quiet steel line       (Blue holds every grey)
    Rare       Blue   rim over Blue's face: cold     (frost creeping in from the edges)
    Epic       Jade   rim over Jade's face: freezing (ice growing from the corners, cracks)
    Legendary  Fire   rim over Fire's face, Gold's rim for the hottest tips: fire (molten veins, flames, embers)

The rarity lives INSIDE the card (the face and what moves on it) and in the band round it (Rev 183 D, Fracture, the one
he liked). The title's family theme moves OUTSIDE: a halo plate behind the card in the family's motif and glow.
Every colour is a pigment of a shipped colour set, so the card follows the set the player wears (Profile > Colour sets).
Four sets drawn: Nocturne (the default), Neon Noir, Ukiyo-e, Nacre.

    python3 r185_rarity_sets.py <out project dir>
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
from r174_titles import RAR, at, heading, lab, motif, notes_board, rgba, sea, txt  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
import json  # noqa: E402

SETS_JSON = json.load(open(os.path.join(REPO, "Docs", "VesselModels", "colour_sets.json"), encoding="utf-8"))["sets"]
R = 184
DOMAIN_OF = {0: "blue", 1: "blue", 2: "jade", 3: "fire"}


def pig(setkey):
    """The set's pigments by rarity: (rim, face, hot) swatches. Common's rim is the set's Blue face lifted to a grey line."""
    d = SETS_JSON[setkey]["domains"]
    out = {}
    for r, dom in DOMAIN_OF.items():
        rim, face = d[dom]["rim"]["swatch"], d[dom]["face"]["swatch"]
        out[r] = dict(rim=rim, face=face, hot=d["gold"]["rim"]["swatch"], rimname=d[dom]["rim"]["name"], facename=d[dom]["face"]["name"])
    out[0]["rim"] = "#8D95C8"
    out[0]["rimname"] = "Steel"
    return out


def branch(rng, x, y, ang, ln, depth, out, spread=38, shrink=.68):
    """A branching line (ice dendrites, lava veins): segments (x0, y0, x1, y1, depth)."""
    if depth == 0 or ln < 3:
        return
    a = math.radians(ang + (rng.random() - .5) * 18)
    x1, y1 = x + math.cos(a) * ln, y + math.sin(a) * ln
    out.append((x, y, x1, y1, depth))
    branch(rng, x1, y1, ang + (rng.random() - .5) * 12, ln * (shrink + .1), depth - 1, out, spread, shrink)
    if rng.random() < .75:
        branch(rng, x1, y1, ang + spread * (1 if rng.random() < .5 else -1), ln * shrink, depth - 1, out, spread, shrink)


def segs_svg(segs, col, sw, op=1, cls=""):
    return "".join(f'<line class="{cls}" x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="{col}" stroke-width="{max(.5, sw * (k / 6 + .3)):.2f}" stroke-opacity="{op}" stroke-linecap="round"/>'
                   for a, b, c, d, k in segs)


def face_fn(P):
    def face(w, h, rar, g, f):
        s = w / 400
        rng = random.Random(rar * 101 + w)
        p = P[rar]
        rim, fc, hot = p["rim"], p["face"], p["hot"]
        base = f'<div class="abs" style="inset:0;background:linear-gradient(180deg,{rgba(fc, .92)} 0,{fc} 55%,#00010A 100%)"></div>'
        defs, art, front = "", "", ""
        if rar == 0:
            art = "".join(f'<line x1="0" y1="{y:.1f}" x2="{w}" y2="{y + 6 * s:.1f}" stroke="{rim}" stroke-opacity=".07" stroke-width="1"/>' for y in [i * 7 * s + 3 for i in range(int(h / (7 * s + 3)))])
        elif rar == 1:
            fid, mid = BD.uid("fz"), BD.uid("fm")
            r_, g_, b_ = (int(rim[i:i + 2], 16) / 255 for i in (1, 3, 5))
            defs = (f'<filter id="{fid}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="{.05 / max(.4, s):.3f}" numOctaves="3" seed="11"/>'
                    f'<feColorMatrix type="matrix" values="0 0 0 0 {r_:.3f} 0 0 0 0 {g_:.3f} 0 0 0 0 {b_:.3f} 2.7 0 0 0 -1.2"/></filter>'
                    f'<radialGradient id="{mid}g" cx="50%" cy="45%" r="70%"><stop offset=".5" stop-color="#000"/><stop offset="1" stop-color="#fff"/></radialGradient>'
                    f'<mask id="{mid}"><rect width="{w}" height="{h}" fill="url(#{mid}g)"/></mask>')
            art = (f'<rect width="{w}" height="{h}" filter="url(#{fid})" mask="url(#{mid})" opacity=".7"/>'
                   + f'<rect class="breath" width="{w}" height="{h}" fill="url(#{mid}g)" opacity=".12" style="mix-blend-mode:screen"/>'
                   + BD.sparkles(w, h, 0, s, rng, 6).replace(BD.INK, rim))
        elif rar == 2:
            segs = []
            for (x, y, ang) in [(0, 0, 45), (w, 0, 135), (w, h, 225), (0, h, 315), (w * .5, 0, 90), (0, h * .45, 0), (w, h * .5, 180)]:
                branch(rng, x, y, ang, 46 * s + 6, 6, segs, 40, .64)
            fid, mid = BD.uid("fz"), BD.uid("fm")
            r_, g_, b_ = (int(rim[i:i + 2], 16) / 255 for i in (1, 3, 5))
            defs = (f'<filter id="{fid}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="{.09 / max(.4, s):.3f}" numOctaves="2" seed="5"/>'
                    f'<feColorMatrix type="matrix" values="0 0 0 0 {r_:.3f} 0 0 0 0 {g_:.3f} 0 0 0 0 {b_:.3f} 2.2 0 0 0 -1.2"/></filter>'
                    f'<radialGradient id="{mid}g" cx="50%" cy="45%" r="72%"><stop offset=".3" stop-color="#000"/><stop offset="1" stop-color="#fff"/></radialGradient>'
                    f'<mask id="{mid}"><rect width="{w}" height="{h}" fill="url(#{mid}g)"/></mask>'
                    f'<filter id="{fid}b"><feGaussianBlur stdDeviation="{max(.6, 1.6 * s):.1f}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
            art = (f'<rect width="{w}" height="{h}" filter="url(#{fid})" mask="url(#{mid})"/>'
                   f'<g filter="url(#{fid}b)">{segs_svg(segs, rim, 1.8 * s + .5, .85)}</g>'
                   + BD.cracks(w, h, 0, s, rng, 10, BD.INK, max(.6, 1 * s)) + BD.sparkles(w, h, 0, s, rng, 12, inside=True))
        else:
            segs = []
            for i in range(5):
                branch(rng, w * (.1 + .2 * i + (rng.random() - .5) * .1), h * .6, -90 + (rng.random() - .5) * 30, 44 * s + 5, 5, segs, 34, .7)
            gid, fid = BD.uid("lg"), BD.uid("lv")
            defs = (f'<linearGradient id="{gid}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{rim}" stop-opacity=".75"/><stop offset=".5" stop-color="{rim}" stop-opacity=".12"/><stop offset="1" stop-color="{rim}" stop-opacity="0"/></linearGradient>'
                    f'<filter id="{fid}"><feGaussianBlur stdDeviation="{max(1, 3 * s):.1f}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
                    f'<linearGradient id="{gid}f" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{rim}"/><stop offset=".6" stop-color="{hot}"/><stop offset="1" stop-color="{hot}" stop-opacity="0"/></linearGradient>')
            tongues = []
            for k in range(int(9 + 6 * s)):
                x = (k + rng.random() * .6) * w / (8 + 6 * s)
                L = (18 + rng.random() * 30) * s + 5
                W = (18 + rng.random() * 14) * s + 4
                d = f"M{-W / 2:.1f},0 C{-W / 2:.1f},{-L * .45:.1f} {-W * .1:.1f},{-L * .6:.1f} 0,{-L:.1f} C{W * .1:.1f},{-L * .6:.1f} {W / 2:.1f},{-L * .45:.1f} {W / 2:.1f},0 Z"
                tongues.append(f'<g transform="translate({x:.1f},{h + 2})"><path class="fl" d="{d}" fill="url(#{gid}f)" style="animation-duration:{.45 + rng.random() * .4:.2f}s;animation-delay:-{rng.random():.2f}s"/></g>')
            ff = BD.uid("ff")
            defs += (f'<filter id="{ff}" x="-20%" y="-40%" width="140%" height="160%"><feTurbulence type="fractalNoise" baseFrequency="0.035 0.09" numOctaves="2" seed="4">'
                     f'<animate attributeName="baseFrequency" dur="2.4s" values="0.035 0.09;0.04 0.13;0.035 0.09" repeatCount="indefinite"/></feTurbulence>'
                     f'<feDisplacementMap in="SourceGraphic" scale="{max(4, 10 * s):.0f}"/></filter>')
            em = "".join(f'<circle class="em" cx="{rng.random() * w:.1f}" cy="{h - rng.random() * h * .3:.1f}" r="{max(.8, (1 + rng.random() * 1.6) * s):.1f}" fill="{hot if rng.random() < .5 else rim}" '
                         f'style="--rise:{-(80 + rng.random() * 200) * s:.0f}px;--dx:{(rng.random() - .5) * 40 * s:.0f}px;animation-duration:{2 + rng.random() * 2.5:.2f}s;animation-delay:-{rng.random() * 4:.2f}s"/>' for _ in range(int(30 * max(.5, s))))
            art = (f'<rect width="{w}" height="{h}" fill="url(#{gid})"/>'
                   f'<g filter="url(#{fid})">{segs_svg(segs, hot, 2 * s + .5, .9, "lava")}</g>')
            front = f'<g filter="url(#{ff})" style="mix-blend-mode:screen" opacity=".7">{"".join(tongues)}</g>{em}'
        hz = int(h * .6)
        scrim = f'<div class="abs" style="left:0;right:0;top:{hz}px;bottom:0;background:linear-gradient(180deg,rgba(0,1,10,.55),rgba(0,1,10,.72) 30%,rgba(0,1,10,.5) 100%)"></div>'
        return base + f'<svg aria-hidden="true" width="{w}" height="{h}" style="position:absolute;left:0;top:0;pointer-events:none"><defs>{defs}</defs>{art}</svg>' + scrim + (f'<svg aria-hidden="true" width="{w}" height="{h}" style="position:absolute;left:0;top:0;pointer-events:none"><defs>{defs}</defs>{front}</svg>' if front else "")
    return face


def border_fn(P):
    def border(w, h, rar, g):
        """Outside: the family's theme as a halo plate. The band: rim pigment over the face (Rev 183 D's material band)."""
        s = w / 400
        f = [v for v in C.FAM.values() if v["glow"] == g]
        mot = f[0]["motif"] if f else "facets"
        hm = int(26 * s) + 6
        halo = (f'<div class="abs sl" style="inset:-{hm}px;overflow:hidden;background:radial-gradient(90% 70% at 50% 50%,{rgba(g, .42)} 0,{rgba(g, .16)} 62%,rgba(0,4,31,0) 100%)">'
                f'{motif(mot, w + 2 * hm, h + 2 * hm, g, .85)}</div>'
                f'<div class="abs sl" style="inset:-{hm}px;box-shadow:inset 0 0 0 1px {rgba(g, .55)}"></div>')
        p = P[rar]
        rim = p["rim"]
        m = int(30 * s) + 8
        band = max(4, 11 * s)
        outl = BD.outline(w, h, m)
        inner = f'<polygon points="{outl}" fill="none" stroke="{p["face"]}" stroke-width="{band:.1f}"/>'
        if rar == 0:
            inner += BD.line(w, h, m, rim, max(1, 1.4 * s))
        elif rar == 1:
            fid = BD.uid("fr")
            inner += f'<g filter="url(#{fid})">{BD.line(w, h, m, rim, band * .6, .75)}</g>' + BD.line(w, h, m, rim, 1.2)
            return halo, BD.svg(w, h, m, inner, BD.frost_filter(fid, s, "1.2", 3))
        elif rar == 2:
            fid = BD.uid("fr")
            md, mi = BD.mist(w, h, m, rim, .5, max(3, 9 * s), BD.uid("mi"))
            inner = (mi + inner + f'<g filter="url(#{fid})">{BD.line(w, h, m, rim, band * .7, .85)}</g>'
                     + BD.cracks(w, h, m, s, random.Random(w), 24, BD.INK, max(.8, 1.3 * s)) + BD.line(w, h, m, BD.INK, 1.2))
            return halo, BD.svg(w, h, m, inner, md + BD.frost_filter(fid, s, ".5", 6))
        else:
            hid = BD.uid("ht")
            defs = f'<filter id="{hid}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{max(3, 10 * s):.0f}"/></filter>'
            inner = (f'<polygon class="breath" points="{outl}" fill="none" stroke="{rim}" stroke-width="{band * 1.8:.0f}" stroke-opacity=".65" filter="url(#{hid})"/>'
                     + inner + BD.cracks(w, h, m, s, random.Random(w), 60, p["hot"], max(1.2, 3 * s), "lava")
                     + BD.cracks(w, h, m, s, random.Random(w + 1), 30, rim, max(.8, 1.4 * s), "lava") + BD.line(w, h, m, p["hot"], 1.2))
            return halo, BD.svg(w, h, m, inner, defs)
        return halo, BD.svg(w, h, m, inner)
    return border


SETS = [("A", "nocturne", "Nocturne (recommended)"), ("B", "neon_noir", "Neon Noir"), ("C", "ukiyo_e", "Ukiyo-e"), ("D", "nacre", "Nacre")]
TIERS = ["Common", "Rare &#183; cold", "Epic &#183; freezing", "Legendary &#183; fire"]


def use(setkey):
    P = pig(setkey)
    C.FACE = face_fn(P)
    C.BORDER = border_fn(P)
    return P


def option(key, setkey, name):
    P = use(setkey)
    s = SETS_JSON[setkey]
    b = [sea(), heading(f"Rev {R} {key}", f"{name}: the rarity inside, the theme outside",
                        f"The card wears the {s['name']} colour set. Each rarity is a domain of it: the rim pigment is the edge and what moves on the face, the face pigment is the card's body. The title's family theme is the halo outside.")]
    for r in range(4):
        x = 110 + r * 450
        p = P[r]
        b.append(lab(x, 214, TIERS[r], "#E6E9FF", 15))
        b.append(lab(x, 238, f'{p["rimname"]} over {p["facename"]}', "#8D95C8", 12))
        b.append(at(x, 312, C.card_a("Kestrel", 330, 535, rar=r)))
    b.append(at(110, 916, '<div class="row" style="gap:44px">' + "".join(C.card_a(n, 84, 136, rar=r) for r, n in enumerate(["Sable", "Marlo", "Vey", "Tamsin"])) + '</div>'))
    b.append(txt(700, 960, "Small: the face and band carry the rarity; the halo carries the family. Pick a colour set in Profile and every card follows it.", 14, "#8D95C8", 900))
    BD.write_fx(f"R{R}{key}.dc.html", f"Rev {R} {key} - {name}: rarity as a colour set", "".join(b))


def compare():
    b = [sea(), heading(f"Rev {R}", "One card, four colour sets", "The same Legendary and Epic cards in each set. The rarity is inside (the face) and on the band; the theme (Combat for Kestrel, Collector for Vey) is outside.")]
    for i, (k, sk, name) in enumerate(SETS):
        use(sk)
        x = 110 + i * 450
        b.append(lab(x, 220, f"{k} {name}", "#E6E9FF", 15))
        b.append(at(x + 10, 280, C.card_a("Kestrel", 300, 486, rar=3)))
        b.append(at(x + 10, 830, C.card_a("Vey", 120, 194, rar=2)))
        b.append(at(x + 170, 830, C.card_a("Marlo", 120, 194, rar=1)))
    BD.write_fx(f"R{R}Compare.dc.html", f"Rev {R} - one card, four colour sets", "".join(b))


def notes():
    C.FACE = C.BORDER = None
    notes_board(f"R{R}Notes.dc.html", f"Rev {R} - notes: the colour set rule on the card", [
        ("Asked", ["“D I find somewhat cool, bro you can do so much better inside the card with the theme outside the card come on look at our color set rule and make it like that”",
                   "So this round keeps D's band, puts the rarity inside the card and the family theme outside it, and paints both by the colour set rule."]),
        ("The rule, on a card", ["A colour set gives every domain a rim (the edge, the glow, the name) and a face (the body). A rarity is a domain: Common steel over Blue's face, Rare the Blue rim (cold), Epic the Jade rim (freezing), Legendary the Fire rim with Gold's rim at the hottest tips (fire).",
                                 "The face is the set's own face pigment, so Nocturne's fire burns over Indigo, Ukiyo-e's over vermilion printed deep, Nacre's over shell pink. Every colour is a shipped set's pigment: nothing new.",
                                 "The card follows the colour set the player wears, as prisms and the HUD already do."]),
        ("Inside, outside", ["Inside: frost creeping in from the edges (Rare), ice growing from the corners with cracks (Epic), molten veins, flames from the foot and embers (Legendary).",
                             "Outside: the title's family theme is a halo plate behind the card, its motif and glow. So the family and the rarity no longer fight over one ground."]),
        ("To pick", ["The four boards are the same design in four sets; pick the design (and whether the card follows the player's set, or always wears one). A (Nocturne) is recommended: it is the default set and its lantern rims read strongest on a dark face."]),
    ])


if __name__ == "__main__":
    compare()
    for k, sk, name in SETS:
        option(k, sk, name)
    notes()
