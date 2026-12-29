"""Gunnera grown past all sense: round leaves you could land on, held up like umbrellas, roof over roof over roof.

From above it is a hillside of shields. From below it is a hall of ribs: five beams from every stalk, each beam forking
and forking to the rim, and the light coming through between. Every stalk and every rib has teeth.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "umbrellaleaves"
SEED = 499
NAME = "Umbrella Leaves"
DESCRIPTION = "Round leaves as wide as a playing field, held up on toothed stalks, roof over roof. Fly beneath and the ribs fan over you, then burst up between two rims."
ORIGIN = {
    "maker": "living plants that keep blue-green gardeners inside their stalks to feed them",
    "today": "a plant in the game shades nothing",
    "needs": "a leaf whose shadow matters: what stands under it grows slower, and what hides under it is hidden",
}
CROWNS = T.spread(9, 149, jitter=0.35)
DOMS = T.share([1 + 0.002 * k for k in range(9)])


def shield(w, c, up, out, R, dom, k):
    """The leaf: seven beams fork twice to a cut rim; the skin between them is puckered, so it takes the light in facets."""
    s = np.cross(up, out)
    dish = lambda r: up * R * (0.30 * (r / R) ** 2 + 0.02)
    ray = lambda a: out * math.cos(a) + s * math.sin(a)
    m = 7
    span = math.tau * 0.93 / m                                  # a gap at the back, where the stalk comes in
    rib = T.after(dom)
    for i in range(m):
        a = (i - (m - 1) / 2) * span
        w.part = "beam"
        p = lambda r, a: c + ray(a) * r + dish(r) - up * 9
        w.rod([p(R * t, a) for t in np.linspace(0.04, 0.96, 7)], 14, 13, R * 0.24, rib, normal=up, taper=lambda t: 1.3 - 0.9 * t)
        for q in (-1, 1):
            w.rod([p(R * (0.34 + 0.60 * t), a + q * span * 0.27 * t ** 0.8) for t in np.linspace(0.05, 1, 5)], 8, 8, R * 0.21, rib, normal=up, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "skin"
        for j, (r0, r1, n) in enumerate(((0.10, 0.33, 1), (0.34, 0.56, 2), (0.57, 0.79, 4), (0.80, 1.0, 4))):
            for z in range(n):
                b = a + ((z + 0.5) / n - 0.5) * span
                rm = (r0 + r1) / 2 * R
                cut = 0 if j < 3 else -0.055 * R * (1 if z in (0, 3) else 0)      # lobes at the rim
                wide = rm * span / n * (0.80 if n > 1 else 0.66)
                o = ray(b)
                f = np.cross(up, o)
                tilt = 0.24 * (1 if z % 2 else -1)
                w.plate(c + o * (rm + cut) + dish(rm) + up * 3, W.unit(up - o * 0.60 * rm / R + f * tilt), o, (wide, 4, (r1 - r0) * R * 0.93), W.BLUE if (i * 7 + j * 3 + z + k) % 47 == 0 else dom)


def crown(w, d, k, dom):
    for i in range(6):
        o = T.round_about(d, i * 2.39996 + k)
        high = i / 6
        h = 190 + 430 * high + 30 * math.sin(i * 2.7 + k)
        reach_ = 300 - 175 * high
        R = 176 - 34 * high + 14 * math.sin(i * 1.9 + k)
        path = [T.ground(d, o, 16 + 26 * t, 4 + 8 * t) for t in (0, 1)] + [d * (T.FLOOR + 12 + h * t ** 0.85) + o * (42 + (reach_ - 42) * t ** 1.5) for t in np.linspace(0.12, 1, 9)]
        w.part = "stalk"
        T.stem(w, path, lambda t: 16 - 6 * t, 5, 46, T.after(dom), thick=6, stagger=0.5, long=0.92)
        w.part = "tooth"
        for j in range(3, 11):
            g = T.round_about(W.unit(path[j] - path[j - 1]), j * 2.4)
            w.plate(path[j] + g * 21, np.cross(g, d), g, (6, 5, 17), T.after(dom, 2))
        up = W.unit(d * 1.0 + o * 0.34 * (1 - high))
        shield(w, path[-1] + d * 6, up, W.unit(o - up * np.dot(o, up)), R, dom, k * 7 + i)
        if i % 2:
            w.sow(path[-1] + d * -26 + o * 40, -d, W.LEDGE)
        else:
            w.sow(path[-1] + d * 22, d, W.LEDGE)
    w.part = "cone"                                             # the flower: a cone of a thousand small fingers
    for z in range(13):
        r = 30 * (1 - z / 14) + 4
        n = 7
        for j in range(n):
            g = T.round_about(d, (j + 0.5 * (z % 2)) * math.tau / n)
            w.plate(d * (T.FLOOR + 30 + z * 21) + g * (r + 9), T.round_about(d, (j + 0.5 * (z % 2)) * math.tau / n + 1.57), W.unit(g + d * 0.5), (8, 7, r * 0.55 + 14), T.after(dom, 2))
    for i in range(5):
        b = T.ground(d, T.round_about(d, i * math.tau / 5 + k), 190, 2)
        w.sow(b, b, W.BED)


def build(w):
    for k, d in enumerate(CROWNS):
        crown(w, d, k, DOMS[k])
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, skin=W.TEAMS[0], beam=W.TEAMS[1], stalk=W.TEAMS[2], cone=W.TEAMS[2], tooth=W.TEAMS[2])


D0 = CROWNS[3]
O0 = T.round_about(D0, 3 + 2.39996 * 2)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "under": {"pos": (D0 * 520 + O0 * 210).tolist(), "target": (D0 * 780 + O0 * 210).tolist(), "fov": 96},
    "between": {"pos": (D0 * 760 + O0 * 480).tolist(), "target": (D0 * 730).tolist(), "fov": 88},
    "over": {"pos": (D0 * 1140 + O0 * 200).tolist(), "target": (D0 * 700).tolist(), "fov": 86},
}
PARTS = {"nucleus": "Itkeepstherainoff", "membrane": "Oneumbrella", "cytoplasm": ("Jelly", "even"), "sky": "Parasol"}
FLORA = [
    {"species": "TreeFern", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.7},
    {"species": "Heliconia", "element": "Charge", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.9},
    {"species": "Haircap", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.0},
    {"species": "FrostFlower", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Time"), ("TreeFrog", "Charge"), ("Toucan", "Time"), ("Porcupine", "Mass"), ("Gecko", "Space"), ("Butterfly", "Time"), ("LeafInsect", "Mass"))]
HIVES = [("Bee Hive", "Time")]
