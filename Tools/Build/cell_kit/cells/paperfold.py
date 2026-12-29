"""One great sheet after another, creased in the fold that opens and shuts in a single pull: flat at one end, packed tight at the other.

Six sheets stand in the room, each bent round the core and each at every stage of its folding at once. Pleated fans and lanterns hang
between them, and the core is wrapped in paper creased into stars.
"""
import math

import numpy as np

import detail
import world as W

KEY = "paperfold"
SEED = 263
NAME = "Paperfold"
DESCRIPTION = "Great creased sheets caught halfway through folding. Slalom the zigzag valleys as they close in on you, turn where the paper is packed tight, and come back over the open end."
ORIGIN = {
    "maker": "a flat sheet of mass that found a way to be small without tearing",
    "today": "mass is laid where it grows and stays there; no sheet of it bends (ECOSYSTEM 41.3.3)",
    "needs": "prisms joined edge to edge that turn about the joint, all of them at once when one is pushed",
}
TILT = W.frame([0.5, 0.7, 0.35], [-0.6, 0.5, 0.2])
A, B, LEAN = 66.0, 70.0, math.radians(58)                       # the sides of one pane, and the angle between them
#         middle of the sheet, the way it runs, how far out, how many panes along and across
SHEETS = [(TILT @ np.array(d, float), TILT @ np.array(g, float), r, 26, 11) for d, g, r in (
    ((1, 0, 0), (0, 1, 0), 830), ((0, 1, 0), (0, 0, 1), 760), ((0, 0, 1), (1, 0, 0), 890), ((-1, 0, 0), (0, -1, 0), 780), ((0, -1, 0), (0, 0, -1), 860), ((0, 0, -1), (-1, 0, 0), 740))]



def shut(t):
    """How far the sheet is folded at t along it, as the slope of its panes: nearly open to nearly shut."""
    return math.radians(30 + 44 * t ** 1.25)


def corners(rows, across):
    """The corners of the folded sheet lying flat: (rows + 1, across + 1, 3) as along, across, up."""
    P = np.zeros((rows + 1, across + 1, 3))
    x = 0.0
    for i in range(rows + 1):
        s = shut(min(1, i / rows))
        rise = A * math.sin(s) * math.sin(LEAN)                 # the fold every sheet map uses: rows of parallelograms, up and down
        half = math.sqrt(max(0, 1 - (math.sin(s) * math.sin(LEAN)) ** 2))
        step = B * math.cos(s) * math.tan(LEAN) / math.sqrt(1 + (math.cos(s) * math.tan(LEAN)) ** 2)
        shift = B / math.sqrt(1 + (math.cos(s) * math.tan(LEAN)) ** 2)
        for j in range(across + 1):
            P[i, j] = (x + (shift if j % 2 else 0), (j - across / 2) * step, rise if i % 2 else 0)
        x += A * half
    P[:, :, 0] -= x / 2
    return P


def sheets(w):
    w.part = "sheet"
    for k, (d, g, r, rows, across) in enumerate(SHEETS):
        side = np.cross(d, g)
        P = corners(rows, across)

        def place(p):                                           # bend the flat sheet round the core
            th = p[0] / r
            c = d * math.cos(th) + g * math.sin(th)
            ph = p[1] / r
            return (c * math.cos(ph) + side * math.sin(ph)) * (r + p[2] + 60 * math.sin(2.2 * th + k))

        Q = np.array([[place(P[i, j]) for j in range(across + 1)] for i in range(rows + 1)])
        for i in range(rows):
            for j in range(across):
                a, b, c, e = Q[i, j], Q[i, j + 1], Q[i + 1, j + 1], Q[i + 1, j]
                own = W.TEAMS[k % 3] if (i + j) % 2 else W.TEAMS[(k + 1) % 3]
                n = np.cross(b - a, e - a)
                slats = 3
                for q in range(slats):                          # each pane in three slats along the crease; its colour is the way it faces
                    t = (q + 0.5) / slats
                    p0, p1 = a * (1 - t) + e * t, b * (1 - t) + c * t
                    go = p1 - p0
                    tall = np.linalg.norm(np.cross(e - a, W.unit(go))) / slats
                    w.plate((p0 + p1) / 2, n, go, (tall * 0.93, 4, np.linalg.norm(go) * 0.80), own)
        for i in range(3, rows, 6):
            for j in (1, across - 2):
                p = Q[i, j]
                w.sow(p + W.unit(p) * 9, W.unit(p), W.LEDGE)
        for j in (2, 5):
            p = Q[rows - 1, j]
            w.sow(p - W.unit(p) * 10, -W.unit(p), W.BASKET)


def fans(w):
    """Pleated fans, opened all the way round, and lanterns of the same pleats closed at both ends."""
    rng = np.random.default_rng(SEED + 2)
    room = detail.Room(w)
    laid = 0
    for _ in range(3000):
        if laid >= 24:
            break
        d = W.unit(rng.normal(size=3))
        c = d * rng.uniform(560, 1050)
        size = rng.uniform(56, 88)
        if not room.free(c, size + 16, 20):
            continue
        axis = W.unit(rng.normal(size=3) + d)
        u, v = W.tangent_pair(axis)
        own, other = W.TEAMS[laid % 3], W.TEAMS[(laid + 1) % 3]
        pleats = 18
        if laid % 2 == 0:
            w.part = "fan"
            for i in range(pleats * 2):
                a = math.tau * (i + 0.5) / (pleats * 2)
                g = u * math.cos(a) + v * math.sin(a)
                n = W.unit(axis + np.cross(axis, g) * 0.75 * (-1) ** i)
                for lo, hi, team in ((0.26, 0.58, other), (0.62, 0.98, own)):
                    mid = (lo + hi) / 2 * size
                    w.plate(c + g * mid, n, g, (math.tau * mid / (pleats * 2) * 1.02, 4, (hi - lo) * size), team if i % 2 else W.BLUE if lo > 0.5 else own)
        else:
            w.part = "lantern"
            for i in range(15):
                a = math.tau * i / 15
                pts = [c + axis * size * 1.15 * math.cos(p) + (u * math.cos(a + 0.35 * math.sin(2 * p)) + v * math.sin(a + 0.35 * math.sin(2 * p))) * size * 0.8 * math.sin(p) for p in np.linspace(0.28, math.pi - 0.28, 24)]
                w.rod(pts, 12, 5, size * 0.30, own if i % 3 else W.BLUE, normal=lambda q, c=c, a=a: q - c)
        room.see()
        laid += 1


def stars(w):
    """The core's wrapping: a star of six long panes and six short at every point, their creases meeting between."""
    w.part = "star"
    P = W.fibonacci(92)
    for i, d in enumerate(P):
        gap = np.sort(np.arccos(np.clip(P @ d, -1, 1)))[1:7]
        order = np.argsort(np.arccos(np.clip(P @ d, -1, 1)))[1:7]
        own = W.TEAMS[i % 3]
        for q, (g, o) in enumerate(zip(gap, order)):
            way = W.unit(P[o] - d * (P[o] @ d))
            side = np.cross(d, way)
            for s in (-1, 1):                                   # two panes that lean together into a ridge towards each neighbour
                c = W.unit(d * math.cos(g * 0.27) + (way + side * 0.17 * s) * math.sin(g * 0.27))
                w.plate(c * 458, W.unit(d + side * 0.8 * s), way, (17, 5, g * 446 * 0.36), own if s > 0 else W.BLUE)
        w.plate(d * 470, d, W.tangent_pair(d)[0], (15, 6, 15), W.TEAMS[(i + 1) % 3])
        if i % 3 == 0:
            w.sow(d * 478, d, W.BED if i % 2 else W.CLIMB)


def build(w):
    sheets(w)
    stars(w)
    fans(w)


def view(k, x, y, up, x2, y2, up2, fov=84):
    d, g, r, _a, _b = SHEETS[k]
    side = np.cross(d, g)

    def at(x, y, up):
        c = d * math.cos(x) + g * math.sin(x)
        return (c * math.cos(y) + side * math.sin(y)) * (r + up)
    p = at(x, y, up)
    return {"pos": p.tolist(), "target": at(x2, y2, up2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 28, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "open": view(0, -0.75, 0.0, 150, -0.1, 0, 0),
    "tight": view(2, 0.75, -0.15, 130, 0.35, 0, 20),
    "under": view(3, 0.1, 0.1, -150, 0.55, 0, 20, 90),
    "between": view(1, 0.0, -0.75, 40, 0.3, 0, 60, 88),
}
PARTS = {"nucleus": "Puzzlecube", "membrane": "Houseofcards", "cytoplasm": ("Dart", "even"), "sky": "Patchwork"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 9, "cap": 13, "sites": W.BED, "scale": 0.9},
    {"species": "Lotus", "element": "Mass", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Snowflake", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("Dragonfly", "Space"), ("Swift", "Charge"), ("Tern", "Time"), ("Beetle", "Mass"), ("Ray", "Mass"))]
HIVES = []
