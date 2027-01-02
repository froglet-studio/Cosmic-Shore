"""Paper birches shedding: every trunk lets go of its bark in sheets that curl up into scrolls as tall as itself.

Birch bark grows round the tree, not along it, so when it dries it lets go along one edge and rolls. The young bark shows
underneath. Each scroll is a tunnel open down one side, some still held to the trunk and some already loose in the air.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "birchbark"
SEED = 271
NAME = "Birch Scrolls"
DESCRIPTION = "Giant birches peel, and their bark rolls up into scrolls big enough to fly through. Slide in along the open edge, follow the curl, and shoot out of the end."
ORIGIN = {
    "maker": "living birches that outgrow their bark every season and let the old coat go in one piece",
    "today": "a withering plant loses its prisms one at a time from the tips",
    "needs": "a plant that drops a whole outer layer at once, which keeps its shape and stays in the cell as a thing to fly",
}
TREES = T.spread(13, 41, jitter=0.35)


def scroll(w, mid, axis, open_to, R, L, dom, k, turns=1.7):
    """A rolled sheet: a spiral seen from the end. Long tiles run round it, with the dark slits birch bark has."""
    a = W.unit(axis)
    x = W.unit(open_to - a * np.dot(open_to, a))
    y = np.cross(a, x)
    n = int(turns * 16)
    rows = max(3, round(L / 40))
    r = lambda t: R * (1.22 - 0.88 * t)
    pos = lambda t, z: mid + a * z + (x * math.cos(0.35 + t * turns * math.tau) + y * math.sin(0.35 + t * turns * math.tau)) * r(t)
    for j in range(rows):
        z = (j + 0.5) / rows * L - L / 2
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            edge = 0.10 * math.sin(z * 0.045 + k) + 0.07 * math.sin(z * 0.11 + 2 * k)      # the torn edge
            if t0 < 0.08 + edge or (t0 > 0.95 + edge):
                continue
            p, q = pos(t0, z), pos(t1, z)
            mark = (i * 5 + j * 11 + k) % 17
            wide = L / rows * (0.90 if mark else 0.45)
            out = (p + q) / 2 - mid - a * z
            w.plate((p + q) / 2, out, q - p, (wide, 3.4, np.linalg.norm(q - p) * 0.90), W.BLUE if mark == 0 else dom)


def tree(w, d, k, dom):
    H = 560 + 50 * math.sin(k * 2.7)
    lean = T.round_about(d, k * 2.4)
    R = 36 + 6 * math.sin(k * 1.3)
    axis = lambda t: d * (T.FLOOR + 5 + H * t) + lean * 60 * math.sin(1.6 * t + 0.4 * math.sin(k)) * t
    w.part = "trunk"
    other = W.TEAMS[(W.TEAMS.index(dom) + 1) % 3]
    peeled = lambda j: math.sin(j * 0.55 + k) > 0.45            # bands where the coat is gone and the young bark shows
    T.stem(w, [axis(t) for t in np.linspace(0, 1, 14)], lambda t: R * (1.12 - 0.78 * t), 11, 24, lambda j, i: other if peeled(j) else W.BLUE if (i * 7 + j * 3) % 23 == 0 else dom, thick=5, stagger=0.5)
    w.part = "scroll"
    for i, (t, r, L) in enumerate(((0.18, 72, 190), (0.45, 64, 215), (0.70, 52, 150))):
        o = T.round_about(d, k * 1.9 + i * 2.3)
        g = W.unit(axis(t + 0.02) - axis(t - 0.02))
        tilt = W.unit(g + o * (0.10 + 0.16 * ((i + k) % 3)) + np.cross(g, o) * 0.12 * math.sin(k + i))
        scroll(w, axis(t) + o * (R * (1.12 - 0.78 * t) + r + 10), tilt, np.cross(g, o) * (1 if (i + k) % 2 else -1) - o * 0.4, r, L, dom, k * 3 + i)
        w.sow(axis(t) + o * (R + 2 * r + 24), o, W.LEDGE)
    w.part = "ribbon"                                           # thin strips that have come most of the way off
    for i in range(6):
        t = 0.14 + 0.13 * i
        o = T.round_about(d, k + i * 2.4 + 1.1)
        s = np.cross(d, o)
        pts = [axis(t) + o * (R * (1.12 - 0.78 * t) + 5 + 74 * u - 26 * u ** 3) + s * 60 * u * u + d * (-62 * u * u + 14 * math.sin(5 * u)) for u in np.linspace(0, 1, 12)]
        w.rod(pts, 14, 2.6, 21, W.BLUE if i % 3 == 0 else dom, normal=lambda p, o=o: o, taper=lambda u: 1.15 - 0.5 * u)
    w.part = "crown"
    top = axis(1.0)
    rng = np.random.default_rng(500 + k)
    goals = [top + T.round_about(d, a) * 165 * r ** 0.6 + d * (130 * h - 95) for a, r, h in rng.uniform((0, 0.05, 0), (math.tau, 1, 1), (56, 3))]
    wood = T.reach(rng, [axis(0.80), axis(0.86), axis(0.92)], [g for g in goals if np.linalg.norm(g) < 1120], 23, hold=0.4, pull=d * 0.10)
    T.limbs(w, wood, lambda l: 3.4 + 2.4 * l ** 0.52, other)
    for i, (tip, g) in enumerate(T.ends(wood)):                 # twigs weep a little, two small leaves to a joint
        for j in range(3):
            c = tip + g * 9 * j - d * 13 * j
            for m in (-1, 1):
                h = W.unit(np.cross(g, d) * m + g * 0.5 - d * 0.6)
                w.plate(c + h * 13, d + h * 0.5, h, (11, 2.2, 19), dom if (i + j) % 6 else W.BLUE)
    for i in range(5):
        b = T.ground(d, T.round_about(d, i * math.tau / 5 + k), 112, 2)
        w.sow(b, b, W.BED)
    w.sow(axis(0.33) + T.round_about(d, k) * (R + 6), T.round_about(d, k), W.CLIMB)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, W.TEAMS[k % 3])
    w.part = "loose"
    for k, d in enumerate(TREES):                               # scrolls that came right off, turning in the gaps
        j = np.argsort(-(TREES @ d))[1:3]
        c = W.unit(d + TREES[j].sum(0))
        g = T.round_about(c, k * 2.1)
        scroll(w, c * (560 + 90 * (k % 4)), W.unit(g + c * 0.35), c, 72, 190, W.TEAMS[(k + 1) % 3], k + 60)
        w.sow(c * (T.FLOOR + 2), c, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, scroll=W.TEAMS[2], loose=W.TEAMS[0], trunk=W.TEAMS[1], crown=W.TEAMS[0], ribbon=W.TEAMS[0])


D0 = TREES[3]
O0 = T.round_about(D0, 3 * 1.9)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "scroll": {"pos": (D0 * 830 + O0 * 180).tolist(), "target": (D0 * 560 + O0 * 105).tolist(), "fov": 82},
    "trunk": {"pos": (D0 * 640 + O0 * 330 + np.cross(D0, O0) * 150).tolist(), "target": (D0 * 680).tolist(), "fov": 84},
    "wood": {"pos": (W.unit(D0 + O0 * 0.7) * 700).tolist(), "target": (W.unit(D0 - O0 * 0.3) * 700).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Twoonasaw", "membrane": "Justthelastbit", "cytoplasm": ("Firstline", "pillars"), "sky": "Saplings"}
FLORA = [
    {"species": "GreatCap", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Time", "count": 18, "cap": 26, "sites": W.BED, "scale": 1.0},
    {"species": "PixieCup", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "ShelfStair", "element": "Mass", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Time"), ("Stag", "Space"), ("BarnOwl", "Mass"), ("Firefly", "Time"), ("Beetle", "Charge"), ("Rootvole", "Time"))]
HIVES = [("Bee Hive", "Time")]
