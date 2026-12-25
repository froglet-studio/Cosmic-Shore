"""A burr in a sheep's wool, from close enough to see how it holds on.

There is no glue in it. Every spine of a burr ends in a hook, and wool is all loops. A man once picked these out of his dog, looked at one under a lens, and
went home and invented a fastener. The plant had the idea first, and all it wanted was a lift.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "hitchingaride"
SEED = 947
NAME = "Hitching a Ride"
DESCRIPTION = "A burr with the core for its heart has caught hold of a sheep. Every spine ends in a hook, and nearly every hook has a loop of wool in it. Fly from loop to loop as through gates, dive between the spines, and see the seeds waiting where the burr has split."
ORIGIN = {
    "maker": "a burdock that cannot walk, and a sheep that was going that way anyway",
    "today": "a plant spreads its young round itself, only as far as it can reach",
    "needs": "a seed that catches on whatever flies past, a ship too, and is planted wherever it falls off",
}
WOOL, BURR, GOLD = W.TEAMS
SPLIT = W.unit(np.array([0.62, -0.30, -0.72]))                            # where the burr has opened
GAP = 0.62


def spines():
    """Where each spine stands, how tall it is, and which way its hook turns."""
    rng = np.random.default_rng(SEED)
    out = []
    for k, d in enumerate(W.fibonacci(118)):
        if math.acos(np.clip(d @ SPLIT, -1, 1)) < GAP:
            continue
        x, y = W.tangent_pair(d)
        a = 2.39996 * k + rng.normal() * 0.4
        t = x * math.cos(a) + y * math.sin(a)
        out.append((W.unit(d + t * 0.05), t, 300 + 90 * ((k * 7) % 5) / 4, 46 + 14 * ((k * 3) % 4) / 3))
    return out


SPINES = spines()


def bow(d, t, tall, rho):
    """The middle of the hook, and its curve: up from the spine, over, and back down on itself."""
    h = d * (430 + tall) + t * rho
    return h, [h + rho * (-math.cos(q) * t + math.sin(q) * d) * (1 - 0.10 * q / math.pi) for q in np.linspace(0, 1.32 * math.pi, 12)]


def spine(w, d, t, tall, rho, k):
    n = np.cross(d, t)
    w.part = "spine"
    sides = 5
    z = np.linspace(0, 1, 8)
    r = lambda u: 27 - 14 * u + 13 * math.exp(-u / 0.10)
    for j in range(7):
        for i in range(sides):
            a = math.tau * (i + 0.5) / sides
            o = t * math.cos(a) + n * math.sin(a)
            lo, hi = d * (428 + tall * z[j]) + o * r(z[j]), d * (428 + tall * z[j + 1]) + o * r(z[j + 1])
            w.plate((lo + hi) / 2, o, hi - lo, (math.tau * r((z[j] + z[j + 1]) / 2) / sides * 0.94, 5, np.linalg.norm(hi - lo) * 0.93), W.BLUE if i == 0 and j % 2 else BURR)
    w.part = "hook"
    w.rod(bow(d, t, tall, rho)[1], 23, 21, 21, GOLD, normal=n, taper=lambda u: 1.08 - 0.72 * u)
    w.part = "bract"                                                      # the scale the spine grew out of
    for i in range(3):
        a = math.tau * i / 3 + k
        o = t * math.cos(a) + n * math.sin(a)
        w.plate(d * 440 + o * 56, W.unit(d + o * 0.35), o - d * 0.35, (44, 6, 50), GOLD)


def strand(w, pts, thick, k):
    """A hair of wool is not smooth: it is a pile of cups, each standing in the last, with a pale lip here and there."""
    p = W.resample(np.array(pts), 26)
    for i in range(len(p) - 1):
        g = p[i + 1] - p[i]
        o = W.unit(np.cross(g, W.unit(p[i])) + 1e-6)
        lip = (i + k) % 9 == 0
        s = thick * (1.0 + 0.16 * ((i % 3) - 1))
        w.plate((p[i] + p[i + 1]) / 2, np.cross(o, g), g, (s, s * 0.72, np.linalg.norm(g) * 0.93), W.BLUE if lip else WOOL)


def loop(h, n, d, wide, high, turn=0.0):
    """A teardrop of wool: both ends in the fleece, the round end down in the hook."""
    u = np.linspace(-1, 1, 60)
    e = np.cross(n, d)
    return [h + n * wide * math.sin(math.pi * v) * (1 - 0.15 * abs(v)) + d * high * abs(v) ** 1.7 + e * turn * v * abs(v) for v in u]


def seed(w, d, k):
    """A ribbed seed as long as a ship, blunt at the top, with a frill of short bristles."""
    x, y = W.tangent_pair(d)
    L, R = 190 + 26 * math.sin(k * 2.1), 41
    c = d * 432
    w.part = "seed"
    z = np.linspace(0, 1, 7)
    r = lambda u: R * (0.42 + 0.62 * math.sin(math.pi * min(1, 0.16 + 0.62 * u)))
    for j in range(6):
        for i in range(8):
            a = math.tau * i / 8 + k
            o = x * math.cos(a) + y * math.sin(a)
            lo, hi = c + d * L * z[j] + o * r(z[j]), c + d * L * z[j + 1] + o * r(z[j + 1])
            w.plate((lo + hi) / 2, o, hi - lo, (math.tau * r((z[j] + z[j + 1]) / 2) / 8 * 0.92, 6, np.linalg.norm(hi - lo) * 0.93), W.BLUE if i % 4 == 0 else GOLD)
    w.part = "bristle"
    for i in range(12):
        a = math.tau * i / 12 + k
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(c + d * (L + 22) + o * (r(1) + 9), o, d + o * 0.45, (4, 4, 40), WOOL)


def build(w):
    rng = w.rng
    for k, (d, t, tall, rho) in enumerate(SPINES):
        spine(w, d, t, tall, rho, k)
        h, _c = bow(d, t, tall, rho)
        if k % 9 == 4:                                                    # one in nine has caught nothing yet
            continue
        w.part = "wool"
        reach = 1172 - np.linalg.norm(h)
        strand(w, loop(h + d * 4, np.cross(d, t), W.unit(h), 92 + 34 * (k * 5 % 4) / 3, reach, 60 * math.sin(k * 1.7)), 19, k)
    w.part = "fleece"                                                     # and all the loops that nothing has hold of
    for k, d in enumerate(W.fibonacci(46)):
        d = W.unit(d + 0.12 * rng.normal(size=3))
        x, y = W.tangent_pair(d)
        a = 2.4 * k
        low = 905 + 70 * rng.random()
        strand(w, loop(d * low, x * math.cos(a) + y * math.sin(a), d, 120 + 50 * rng.random(), 1172 - low, 90 * math.sin(k)), 16, k)
    x, y = W.tangent_pair(SPLIT)
    for k in range(13):
        r, a = 0.50 * math.sqrt((k + 0.4) / 13), 2.39996 * k
        seed(w, W.unit(SPLIT + (x * math.cos(a) + y * math.sin(a)) * r), k)
    for k in range(24):
        d, t, tall, rho = SPINES[(k * 4 + 1) % len(SPINES)]
        g = W.unit(d + t * 0.17)
        w.sow(g * 440, g, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
    land.first(w, "hook", "bristle", "wool", "seed")
    room.open_starts(w)


def eye(p, q, fov=92, up=None):
    s = {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov}
    if up is not None:
        s["up"] = np.asarray(up, float).round(3).tolist()
    return s


_D, _T, _L, _R = SPINES[40]
_H = bow(_D, _T, _L, _R)[0]
_N = np.cross(_D, _T)
_X, _Y = W.tangent_pair(SPLIT)
SHOTS = {
    "whole": eye(W.unit(SPLIT * 0.52 + _X + _Y * 0.25) * 1130, SPLIT * 120, 100, SPLIT),
    "caught": eye(_H + _T * 330 + _D * 40, _H + _D * 30, 84, _D),
    "gates": eye(_H + _T * 190 + _D * 120 + _N * 20, _H - _T * 300 + _D * 90, 100, _D),
    "between": eye(_D * 610 + _T * 120 + _N * 75, _D * 540 - _T * 260 - _N * 40, 100, _D),
    "seeds": eye(W.unit(SPLIT + _X * 0.62) * 900, SPLIT * 520, 88, SPLIT),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Cilia", "cytoplasm": ("Barb", "even"), "sky": "River"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Wisp", "Space"), ("Spore", "Charge"), ("Plume", "Time"), ("Glasscud", "Time"))]
HIVES = []
