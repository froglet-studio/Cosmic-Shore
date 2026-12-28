"""One night in the year the orchard is hung with paper.

Each lantern is a cage of hoops with a skin over it, open top and bottom so that the flame can breathe, which also makes it a
door. The long ones turn. The round ones only nod.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "lanternnight"
SEED = 1131
NAME = "Lantern Night"
DESCRIPTION = "One night in the year they hang the old orchard with paper lanterns, round ones and long ones and ones like stars. Go up through a lantern from the bottom, past the flame, and out at the top. The trees are bare. For tonight, this is their fruit."
ORIGIN = {
    "maker": "people, for one night, and trees that put up with it",
    "today": "a cell is lit by its sun",
    "needs": "a small light that hangs from a flora, that goes out when it is hit and is lit again at dusk",
}
N = 14


def lantern(w, c, d, R, kind, dom, fire, k):
    """Hung at c from above (d is up). Paper in gores between hoops, a cap, a foot, a flame and a tassel."""
    x, y = W.tangent_pair(d)
    w.part = "paper"
    if kind == 0:                                               # round, flattened, ribbed across
        prof = lambda v: (R * math.sin(math.pi * (0.15 + 0.70 * v)) ** 0.8 * (1 + 0.045 * math.cos(math.tau * 7 * v)), R * 0.86 * (2 * v - 1) * (1 - 0.1 * abs(2 * v - 1)))
        T.turned(w, c, d, prof, 12, 7, lambda i, j: dom if j not in (0, 6) else fire, thick=6, k=k)
        h = R * 0.80
    elif kind == 1:                                             # long, eight sided, a window in every other side
        H = R * 1.35
        prof = lambda v: (R * (0.60 if v in (0.0, 1.0) else 0.74), H * (2 * v - 1))
        T.turned(w, c, d, prof, 8, 7, lambda i, j: dom if j not in (0, 6) else fire, thick=6, k=k, skip=lambda i, j: i % 2 == 0 and 2 <= j <= 4)
        h = H
    else:                                                       # a star, all points, hollow
        for j in range(12):
            z = 1 - 2 * (j + 0.5) / 12
            a = j * W.GOLDEN + k
            g = W.unit(d * z + (x * math.cos(a) + y * math.sin(a)) * math.sqrt(1 - z * z))
            if abs(z) > 0.9:
                continue
            u, v = W.tangent_pair(g)
            for q in range(4):
                b = q * math.pi / 2
                o = u * math.cos(b) + v * math.sin(b)
                foot = c + g * R * 0.52 + o * R * 0.20
                tip = c + g * R * 1.36
                e = tip - foot
                for m in range(3):
                    p = foot + e * (m + 0.5) / 3
                    w.plate(p, W.unit(o * 0.9 + g * 0.22), e, (R * 0.33 * (1 - 0.29 * m), 6, R * 0.27), dom if m else fire)
        h = R * 0.66
    w.part = "hoop"
    for z in (-1, 1):
        w.rod([c + d * z * (h + 7) + (x * math.cos(b) + y * math.sin(b)) * R * 0.50 for b in np.linspace(0, math.tau, 13)[:-1]], 13, 11, R * 0.24, fire, normal=lambda p: p - c, closed=True)
    w.part = "flame"
    for j in range(6):
        a = j * math.tau / 6
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(c - d * R * 0.10 + o * R * 0.11, o, W.unit(d - o * 0.22), (R * 0.12, 7, R * 0.42), fire)
    w.part = "tassel"
    for j in range(7):
        a = j * W.GOLDEN + k
        o = x * math.cos(a) + y * math.sin(a)
        w.rod([c - d * (h + 26 + 30 * t) + o * (R * 0.28 * (1 - 0.6 * min(1, t)) + 5 * t) for t in (0, 1, 2)], 7, 6, 30, fire)
    w.part = "cord"
    return c + d * h


def build(w):
    rng = np.random.default_rng(SEED)
    feet = T.spread(N, SEED, jitter=0.3)
    hung = []
    for i, d in enumerate(feet):                                # old fruit trees, broad and low, pruned into a cup
        dom = W.TEAMS[i % 3]
        goals = []
        for j in range(30):
            a = j * W.GOLDEN
            s = 90 + 260 * math.sqrt((j + 0.5) / 30)
            goals.append(W.unit(d * 860 + T.round_about(d, a) * s) * (800 + 0.72 * s + rng.uniform(-30, 40)))
        lean = T.round_about(d, i * 2.0) * 50
        trunk = [d * (T.FLOOR + 4 + 190 * t) + lean * math.sin(3 * t) for t in np.linspace(0, 1, 6)]
        wood = T.reach(rng, trunk, goals, 38, kill=1.2, hold=0.55)
        w.part = "tree"
        T.limbs(w, wood, lambda load: 11 * load ** 0.47, dom)
        ends = [p for p, _g in T.ends(wood)]
        for j in range(5):                                      # under the boughs
            p = ends[(j * 11 + 4) % len(ends)]
            hung.append((p, dom, i * 5 + j))
        b = T.ground(d, T.round_about(d, i + 1.0), 160, 2)
        w.sow(b, b, W.BED)
        b = T.ground(d, T.round_about(d, i + 3.6), 150, 2)
        w.sow(b, b, W.BED)
    put = []
    for p, dom, k in hung:
        d = W.unit(p)
        kind = k % 3
        R = (98, 84, 80)[kind]
        drop = 128 + 34 * (k % 3) + 0.6 * R
        c = d * (np.linalg.norm(p) - drop)
        if np.linalg.norm(c) < 416 + 3.1 * R or any(np.linalg.norm(c - q) < R + s + 26 for q, s in put):
            continue
        put.append((c, R * (1.4 if kind == 2 else 1.0)))
        paper = T.after(dom, 1 + k % 2)
        top = lantern(w, c, d, R, kind, paper, T.after(paper) if T.after(paper) != dom else T.after(paper, 1), k)
        w.rod(W.resample([top + d * 20, p - d * 10], 30), 6, 6, 30, dom)
    # and strings of small ones, slung from tree to tree
    for i in range(N):
        a = feet[i]
        b = min((feet[j] for j in range(N) if j != i), key=lambda q: -(q @ a) + 0.35 * abs(i % 2 - 0.5))
        s, e = a * 1010 + T.round_about(a, i) * 30, b * 1010 - T.round_about(b, i) * 30
        line = lambda t: W.unit(s + (e - s) * t) * (1040 - 150 * math.sin(math.pi * t))
        w.part = "string"
        w.rod(W.resample([line(t) for t in np.linspace(0.05, 0.95, 40)], 34), 6, 6, 34, W.TEAMS[i % 3])
        w.part = "small"
        for t in np.linspace(0.14, 0.86, 7):
            p = line(t)
            d = W.unit(p)
            T.turned(w, p - d * 40, d, lambda v: (25 * math.sin(math.pi * (0.16 + 0.68 * v)), 23 * (2 * v - 1)), 7, 3, W.TEAMS[(i + round(t * 9)) % 3], thick=5)


def _look():
    w = W.World(SEED)
    build(w)
    c = np.array(w.c)
    tag = np.array(w.tag)
    f = c[tag == "flame"].reshape(-1, 6, 3).mean(1)
    return f


C = _look()
P0, P1 = C[0], C[4]
D0, D1 = W.unit(P0), W.unit(P1)
SHOTS = {
    "whole": {"azimuth": 75, "elevation": 8, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 60},
    "lantern": {"pos": (P0 - D0 * 60 + T.round_about(D0, 1.2) * 330).tolist(), "target": P0.tolist(), "fov": 84},
    "through": {"pos": (P1 - D1 * 200).tolist(), "target": (P1 + D1 * 100).tolist(), "fov": 92},
    "under": {"pos": (D0 * 520 + T.round_about(D0, 3.4) * 420).tolist(), "target": (P0 + D0 * 60).tolist(), "fov": 100},
}
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Heisstandingin", "cytoplasm": ("Orchard", "streams"), "sky": "Armsfolded"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "FallFern", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Charge"), ("Wisp", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Time"), ("LeafInsect", "Charge"))]
HIVES = []
