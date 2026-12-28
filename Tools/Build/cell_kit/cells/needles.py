"""The floor of a pine wood, at the size of an ant: needles long as streets, thrown down anyhow and never cleared away.

Pine needles fall in pairs, joined at the foot in a brown paper sheath, so every fallen pair is a narrow V. Nothing lies
flat, because each fell on the others. Between them stand two or three cones, open and empty, and the holes where the
ants go down.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "needles"
SEED = 577
NAME = "Fallen Needles"
DESCRIPTION = "Pine needles as long as streets, fallen in pairs and piled every way at once. Shoot the narrow end of a V, roll round a needle, and spiral up an open cone."
ORIGIN = {
    "maker": "living pines, which drop a third of themselves each autumn and forget about it",
    "today": "The Coppice stacks what is cut; nothing here piles up by itself",
    "needs": "litter: what plants shed falls inward and lies crosswise, so an old cell is thick underfoot",
}
RNG = np.random.default_rng(SEED)
CONES = T.spread(5, 191, jitter=0.4)


def gap(a0, a1, b0, b1):
    """The least distance between two straight pieces, near enough: sampled, which is all a needle needs."""
    s = np.linspace(0, 1, 15)[:, None]
    A, B = a0 + (a1 - a0) * s, b0 + (b1 - b0) * s
    return np.sqrt(((A[:, None] - B[None]) ** 2).sum(2)).min()


def pairs():
    """Pairs thrown one at a time; each stays only where it does not run through one already there."""
    laid, out = [], []
    for _ in range(9000):
        c = W.unit(RNG.normal(size=3)) * RNG.uniform(505, 1010)
        d = W.unit(c)
        g = W.unit(T.round_about(d, RNG.uniform(0, math.tau)) + d * RNG.normal() * 0.42)
        L = RNG.uniform(520, 760)
        s = W.unit(np.cross(g, d) + d * RNG.normal() * 0.3)
        s = W.unit(s - g * np.dot(s, g))
        a = c - g * L / 2
        V = 0.095 + 0.05 * RNG.random()
        tips = [a + W.unit(g + s * q * V) * L for q in (-1, 1)]
        ends = [a] + tips
        if any(not 452 < np.linalg.norm(x) < 1140 for x in ends):
            continue
        near = min(np.linalg.norm(a + (t - a) * u) for t in tips for u in np.linspace(0, 1, 21))
        if near < 446:
            continue
        if any(gap(a, t, x, y) < 47 for t in tips for x, y in laid):
            continue
        if any(np.linalg.norm(a + (t - a) * u - k * 580) < 205 for t in tips for u in np.linspace(0, 1, 9) for k in CONES):
            continue
        laid += [(a, t) for t in tips]
        out.append((a, tips, s))
        if len(out) >= 62:
            break
    return out


def needle(w, a, b, side, dom, k, q):
    """Half a round: a flat inner face and a ridged back, three long strips, drawn to a point."""
    L = np.linalg.norm(b - a)
    g = (b - a) / L
    n = round(L / 50)
    inn = W.unit(-side * q - g * np.dot(-side * q, g))
    up = np.cross(g, inn)
    bow = 15 * math.sin(k * 2.2)
    for i in range(n):
        t = (i + 0.5) / n
        f = min(1, (1 - t) * 6) * (0.80 + 0.2 * min(1, t * 8))
        c = a + (b - a) * t + up * bow * math.sin(math.pi * t)
        ln = L / n * 0.94
        w.part = "needle"
        w.add(c + inn * 5 * f, W.frame(g, inn), (25 * f, 5, ln), W.BLUE if (i * 3 + k) % 31 == 0 else dom)
        if f > 0.5:
            for z in (-1, 1):
                w.add(c - inn * 6 * f + up * z * 9 * f, W.frame(g, -inn + up * z * 0.9), (17 * f, 5, ln), dom)


def cone(w, d, k, dom):
    """An open pine cone standing on its stalk: scales in thirteens, each with a thick lip and a hook."""
    lean = T.round_about(d, k * 2.0)
    up = W.unit(d + lean * 0.22)
    H = 430
    foot = d * (T.FLOOR + 14)
    n = 78
    w.part = "core"
    w.rod([foot + up * H * t for t in np.linspace(0, 1, 9)], 26, 26, 50, T.after(dom), normal=lean, taper=lambda t: 1.2 - 0.8 * t)
    for i in range(n):
        t = (i + 0.5) / n
        o = T.round_about(up, i * 2.39996)
        L = 158 * math.sin(math.pi * (0.16 + 0.74 * t)) ** 0.85 * (1 - 0.25 * t)
        g = W.unit(o + up * (-0.10 + 0.95 * t))
        c = foot + up * H * (0.05 + 0.92 * t)
        face = W.unit(up - g * np.dot(up, g))
        s = np.cross(up, o)
        w.part = "scale"
        w.plate(c + g * (12 + L * 0.44), face, g, (L * 0.24, 6, L * 0.72), dom)
        w.part = "lip"
        w.plate(c + g * (12 + L * 0.90), W.unit(face + g * 0.3), s, (L * 0.20, 13, L * 0.40), T.after(dom, 2) if i % 13 == 0 else dom)
        if i % 9 == 4:
            w.sow(c + g * L * 0.6 + face * 9, face, W.LEDGE)


def build(w):
    P = pairs()
    teams = T.share([1.0 + 0.001 * k for k in range(len(P))])
    for k, (a, tips, s) in enumerate(P):
        for q, t in zip((-1, 1), tips):
            needle(w, a + W.unit(t - a) * 62, t, s, teams[k], k, q)
        w.part = "sheath"                                       # the paper collar that keeps the two together
        g = W.unit(tips[0] + tips[1] - 2 * a)
        T.stem(w, [a + g * x for x in np.linspace(-20, 92, 6)], lambda t: 13 + 11 * t, 6, 27, T.after(teams[k]), thick=4, stagger=0.5, long=0.80)
    for k, d in enumerate(CONES):
        cone(w, d, k, W.TEAMS[k % 3])
    w.part = "nest"                                             # ant holes: a ring of crumbs round each
    for k, d in enumerate(T.spread(26, 33, jitter=0.5)):
        if (CONES @ d).max() > math.cos(0.30):
            continue
        for j in range(3):
            for i in range(9):
                o = T.round_about(d, (i + 0.5 * j) * math.tau / 9 + k)
                w.plate(T.ground(d, o, 62 - 15 * j, 11 + 12 * j), W.unit(d + o * (0.7 - 0.6 * j)), np.cross(d, o), (17, 9, 27 - 6 * j), W.TEAMS[k % 3])
        b = T.ground(d, T.round_about(d, k), 112, 2)
        w.sow(b, b, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, needle=W.TEAMS[0], lip=W.TEAMS[2], scale=W.TEAMS[2], sheath=W.TEAMS[1], nest=W.TEAMS[1], core=W.TEAMS[1])


D0 = CONES[1]
O0 = T.round_about(D0, 1.2)
D1 = W.unit(CONES[0] + CONES[2])
O1 = T.round_about(D1, 0.6)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "cone": {"pos": (D0 * 720 + O0 * 430).tolist(), "target": (D0 * 660).tolist(), "fov": 88},
    "among": {"pos": (D1 * 800 + O1 * 300).tolist(), "target": (D1 * 720 - O1 * 100).tolist(), "fov": 92},
    "floor": {"pos": (D1 * 530 - O1 * 240).tolist(), "target": (D1 * 600 + O1 * 100).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Anddonotbreathein", "membrane": "Antnest", "cytoplasm": ("Needles", "even"), "sky": "Redwoods"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "LanternCap", "element": "Charge", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "GreatCap", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "FrostFlower", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Ant", "Mass"), ("Ant", "Charge"), ("Ladybird", "Time"), ("StagBeetle", "Space"), ("PeacockSpider", "Time"), ("Lacewing", "Mass"))]
HIVES = [("Bee Hive", "Time")]
