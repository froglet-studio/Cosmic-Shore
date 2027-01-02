"""Liverworts, the first plants to come out of the water: flat green roads that fork, and little umbrellas over them.

The plant itself is the road: a ribbon paved with chambers, that forks evenly and lies down on whatever there is. When it
is ready it lifts parasols, some cut into fingers and some into scallops, and along the road it leaves cups of green
discs, waiting for a raindrop to knock them out.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "liverworts"
SEED = 479
NAME = "Liverworts"
DESCRIPTION = "Forking green roads wrap the core, shaded by parasols on stalks, some fingered like palms, some scalloped like coins. Skim the roads, then weave up through the ribs."
ORIGIN = {
    "maker": "living plants with no roots, no veins and no stems, only a road that keeps forking",
    "today": "plants here stand up; none lies down and covers ground",
    "needs": "a plant that paves: it claims floor, and the team that holds more floor holds the cell",
}
FEET = T.spread(16, 137, jitter=0.3)
DOMS = T.share([1 + 0.002 * k for k in range(16)])


def road(w, d, k, dom):
    """An evenly forking ribbon over the shore: two rows of six-sided chambers each side of a sunk midrib."""
    taken = []
    out = []
    todo = [(d, T.round_about(d, k * 1.7 + i * math.tau / 3), 0) for i in range(3)]
    while todo:
        c, g, n = todo.pop(0)
        L = (4, 4, 3)[n]
        for i in range(L):
            g = W.unit(g - c * np.dot(g, c))
            q = W.unit(c * T.FLOOR + g * 40)
            s = np.cross(q, g)
            if any(float(q @ t) > math.cos(0.068) for t in taken[:-1]) or (FEET @ q).max() > float(d @ q) + 1e-9:
                break
            taken.append(q)
            out.append((q, g))
            w.part = "road"
            for z in (-1, 1):
                for r in range(2):
                    x = 13 + 23 * r
                    w.plate(q * (T.FLOOR + 14 + 7 * r) + s * z * x + g * (10 if r else 0), W.unit(q - s * z * 0.30), g, (21, 6, 35), W.BLUE if (len(taken) * 2 + r + (z > 0)) % 23 == 0 else dom)
            c = q
        else:
            if n < 2:
                s = np.cross(c, g)
                todo += [(c, W.unit(g + s * z * 0.62), n + 1) for z in (-1, 1)]
    return out


def parasol(w, d, foot, h, R, kind, dom, k):
    lean = T.round_about(d, k * 2.4)
    up = W.unit(d + lean * 0.18)
    at = lambda t: foot + d * h * t + lean * h * 0.11 * t * t
    w.part = "stalk"
    w.rod([at(t) for t in np.linspace(0, 1, 10)], 19, 17, 36, dom, normal=lean, fill=0.94, taper=lambda t: 0.9 + 0.7 * math.exp(-t * 9) + 0.3 * t ** 6)
    c = at(1.0) + up * 8
    if kind == "finger":                                        # nine fingers, arched over, each a hollow gutter
        for i in range(9):
            o = T.round_about(up, i * math.tau / 9 + k)
            s = np.cross(up, o)
            p = lambda t: c + o * R * (0.10 + 0.98 * math.sin(t * 1.35)) + up * R * (0.24 * math.sin(math.pi * t * 0.8) - 0.62 * t ** 2.4)
            w.part = "finger"
            for z in (-0.5, 0.5):
                w.rod([p(t) + s * z * R * 0.115 * (0.6 + t) - up * abs(z) * 7 for t in np.linspace(0.06, 1, 9)], R * 0.108, 5, R * 0.23, W.BLUE if z > 0 and i % 3 == 0 else dom, normal=up, taper=lambda t: 0.80 + 0.6 * t)
        w.part = "seed"                                         # yellow capsules hung between the fingers
        for i in range(9):
            o = T.round_about(up, (i + 0.5) * math.tau / 9 + k)
            b = c + o * R * 0.46 - up * R * 0.16
            for z in range(3):
                g = T.round_about(up, z * math.tau / 3 + i)
                w.plate(b + g * 6, g, up, (12, 5, 24), T.after(dom))
    else:                                                       # a coin with eight scallops, dished to catch rain
        w.part = "coin"
        rows = 5
        for j in range(rows):
            r = R * (0.12 + 0.88 * (j + 0.4) / rows)
            n = max(5, round(math.tau * r / 31))
            for i in range(n):
                a = (i + 0.5 * (j % 2)) * math.tau / n
                o = T.round_about(up, a + k)
                rim = 1 + (0.10 * math.cos(8 * a) if j >= rows - 2 else 0)
                w.plate(c + o * r * rim + up * R * 0.22 * (r / R) ** 2, up - o * 0.42 * r / R, o, (math.tau * r / n * 0.84, 6, R * 0.165), T.after(dom) if j == rows - 1 and i % 3 == 0 else dom)
        w.part = "rib"
        for i in range(8):
            o = T.round_about(up, i * math.tau / 8 + k)
            w.rod([c + o * R * t - up * (11 - 8 * t * t) for t in np.linspace(0.08, 0.9, 5)], 8, 8, R * 0.24, dom, normal=up)
    w.sow(at(0.55) + lean * 14, lean, W.CLIMB)


def cup(w, q, g, dom, k):
    """A splash cup, toothed, with its discs ready inside."""
    w.part = "cup"
    c = q * (T.FLOOR + 24)
    for i in range(10):
        o = T.round_about(q, i * math.tau / 10)
        for j in range(2):
            w.plate(c + o * (21 + 13 * j) + q * (10 + 23 * j), W.unit(o - q * 0.55), W.unit(q + o * 0.55), (14 + 5 * j, 4, 26 - 6 * j), dom)
    w.part = "disc"
    for i in range(4):
        o = T.round_about(q, i * 1.9 + k)
        e = W.unit(q + o * 0.8)
        w.plate(c + q * (20 + 12 * i) + o * 7, e, np.cross(e, o), (19, 5, 19), T.after(dom, 2))


def build(w):
    for k, d in enumerate(FEET):
        dom = DOMS[k]
        way = road(w, d, k, dom)
        heights = (520, 330, 640, 410, 250)
        seats = [0, len(way) // 5 + 1, 2 * len(way) // 5 + 1, 3 * len(way) // 5 + 1, 4 * len(way) // 5 + 1]
        for i, j in enumerate(seats):
            if j >= len(way):
                continue
            q, g = way[j]
            parasol(w, q, q * (T.FLOOR + 17), heights[(i + k) % 5], (128, 96, 140, 112, 84)[(i + k) % 5], "finger" if (i + k) % 2 else "coin", dom, k * 5 + i)
        for i, (q, g) in enumerate(way):
            if i % 4 == 2 and i not in seats:
                cup(w, q, g, dom, i)
            if i % 5 == 1:
                b = W.unit(q * T.FLOOR + np.cross(q, g) * 66) * (T.FLOOR + 2)
                w.sow(b, b, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, coin=W.TEAMS[0], road=W.TEAMS[0], cup=W.TEAMS[0], stalk=W.TEAMS[1], rib=W.TEAMS[1], finger=W.TEAMS[2], seed=W.TEAMS[2], disc=W.TEAMS[2])


D0 = FEET[3]
O0 = T.round_about(D0, 1.4)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "parasol": {"pos": (D0 * 780 + O0 * 380).tolist(), "target": (D0 * 780).tolist(), "fov": 90},
    "road": {"pos": (W.unit(D0 + O0 * 0.42) * 560).tolist(), "target": (D0 * 480 - O0 * 120).tolist(), "fov": 92},
    "under": {"pos": (D0 * 610 + O0 * 210).tolist(), "target": (D0 * 960 - O0 * 40).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Bessiewentfirst", "membrane": "Swimmingbaths", "cytoplasm": ("Rain", "even"), "sky": "Umbrellas"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 20, "cap": 28, "sites": W.BED, "scale": 0.8},
    {"species": "Fiddlehead", "element": "Space", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "Flytrap", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 10, "cap": 15, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Time"), ("TreeFrog", "Mass"), ("Gecko", "Time"), ("LeafInsect", "Charge"), ("StagBeetle", "Mass"), ("Horsefly", "Space"), ("Firefly", "Time"))]
HIVES = [("Bee Hive", "Time")]
