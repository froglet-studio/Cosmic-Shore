"""Seven geese coming over the core in a V, on the second night of a journey that takes six.

Each one rides in the air the one ahead has already broken. The front is the worst place, so they take turns, and there is a gap on the left.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "skein"
SEED = 467
NAME = "Room for One More"
DESCRIPTION = "Seven geese are coming over the core in a V, with one place empty on the left. Fly the line from wing tip to wing tip, take the empty place, or drop down to the rivers and look up at them."
PARTS = {"nucleus": "Holdmyscarf", "membrane": "Swans", "cytoplasm": ("Swanlake", "streams"), "sky": "Knewhewouldcome"}
ORIGIN = {
    "maker": "eight living geese, one of which stopped to rest",
    "today": "creatures that travel together gain nothing by the shape they fly in",
    "needs": "a skein: a line of flyers in which each is quicker for the one ahead, that closes its gaps, changes its leader, and lets a stranger in",
}
Y = W.unit(np.array([-0.08, 0.99, -0.06]))
Z = W.unit(np.array([0.30, 0.0, 0.95]) - Y * (np.array([0.30, 0.0, 0.95]) @ Y))        # the way they are flying
X = np.cross(Y, Z)
BODY, WING, LAND = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def goose(w, c, z, y, k, beat, seed):
    """At `c`, flying along `z`, its back to `y`. `beat` is where the wings are, from -1 (down) to 1 (up)."""
    z = W.unit(z - y * (z @ y))
    x = np.cross(y, z)
    p = lambda a, b, d: c + (x * a + y * b + z * d) * k
    tint = lambda s, f, i, q: W.BLUE if (3 * i + q) % 9 == 0 else BODY
    trunk = B.Body(B.path([p(0, 6, -190), p(0, 0, -60), p(0, -4, 70), p(0, 8, 150)], 30), [(0, 26 * k), (0.4, 84 * k), (0.75, 78 * k), (1, 40 * k)], [(0, 22 * k), (0.4, 78 * k), (0.75, 74 * k), (1, 38 * k)], back=y)
    neck = B.Body(B.path([p(0, 8, 140), p(0, 24, 270), p(0, 16, 410)], 26), [(0, 42 * k), (0.4, 27 * k), (1, 25 * k)])
    h = p(0, 18, 446)
    w.part = "goose head"
    for i, (d, r) in enumerate(((-22, 33), (8, 39), (38, 30))):
        w.ring(h + z * d * k, z, r * k, 28 * k, 15, 7, BODY)
    for m in (-1, 1):                                                       # the white cheek
        w.plate(h + (x * m * 45 + z * 2) * k, x * m, z, (44 * k, 12, 50 * k), W.BLUE)
    w.part = "goose bill"
    for i in range(3):
        w.ring(h + z * (66 + 25 * i) * k - y * 5 * k, z, (20 - 5 * i) * k, 23 * k, 13, 5, WING)
    for m in (-1, 1):
        w.part = "wing"
        a0, a1 = 0.50 * beat, 0.95 * beat - 0.16                            # inner and outer wing, each at its own angle
        s = p(m * 62, 34, 70)
        elbow = s + (x * m * math.cos(a0) + y * math.sin(a0) + z * 0.16) * 178 * k
        wrist = elbow + (x * m * math.cos(a1) + y * math.sin(a1) - z * 0.10) * 135 * k
        lead = W.resample(np.array([s, elbow, wrist]), 31 * k)
        for i, q in enumerate(lead):
            t = i / max(1, len(lead) - 1)
            a = a0 + (a1 - a0) * min(1, t * 1.3)
            n = -x * m * math.sin(a) + y * math.cos(a)
            chord = (238 - 50 * t) * k
            back = W.unit(-z + x * m * 0.30 * t)
            for r in range(3):
                w.plate(q + back * chord * (r + 0.5) / 3, W.unit(n - z * 0.12), back, (29 * k, 14, chord / 3 * 0.93), W.BLUE if r == 1 and i % 2 else WING)
        tipn = -x * m * math.sin(a1) + y * math.cos(a1)
        for j in range(6):                                                  # the primaries, spread like fingers
            b = 0.25 + 0.27 * j
            d = W.unit((x * m * math.cos(a1) + y * math.sin(a1)) * math.cos(b) - z * math.sin(b))
            L = (215 - 13 * j) * k
            w.rod([hold(wrist + d * e, 480, 1130) for e in np.linspace(12, L, 5)], 26 * k, 12, L / 4 * 0.94, WING, normal=tipn, taper=lambda u: 1.1 - 0.4 * u)
    w.part = "goose tail"
    for j in range(5):
        d = W.unit(-z + x * (j - 2) * 0.20)
        w.rod([p((j - 2) * 24, 6, -196) + d * e * k for e in (14, 60, 106)], 24 * k, 12, 38 * k, W.BLUE if j % 2 else BODY, normal=y)
    w.part = "goose neck"
    B.tufts(w, neck, 7, 27, lambda *_: BODY, along=1, out=0.03, long=1.15, thick=14, seed=seed)
    w.part = "goose body"
    B.tufts(w, trunk, 9, 34, tint, along=-1, out=0.06, long=1.4, thick=14, seed=seed + 1)


def skein(w):
    n = 0
    up, on = W.unit(Y * 0.62 - Z * 0.78), W.unit(Y * 0.78 + Z * 0.62)          # behind the core, flying up and over it, bellies to the pilot
    for m in (-1, 1):
        for k in range(0 if m > 0 else 1, 5 if m > 0 else 4):
            if m < 0 and k == 2:                                            # yours
                continue
            a = m * 0.50 * k
            back = 0.80 - 0.30 * k
            d = W.unit((up * math.cos(a) + X * math.sin(a)) * math.cos(back) + on * math.sin(back))
            c = d * (815 + 14 * math.sin(k * 2.1))
            goose(w, c, on, d, 0.84 if k else 0.92, math.sin(0.95 * k + (0.4 if m > 0 else 1.1)), 11 * k + (3 if m > 0 else 7))
            n += 1
            if k % 2 == 0:
                w.sow(c - d * 190, -d, W.LEDGE)


def land(w):
    """An estuary from high up: rivers that join and join again, with everything between them ploughed one way."""
    rm = D.Room(w)
    w.part = "land"
    n = 0
    for d in W.fibonacci(6200):
        if d @ Y > -0.34 + 0.04 * math.sin(7 * math.atan2(d @ X, d @ Z)):
            continue
        x, z = d @ X, d @ Z
        river = 9.0
        for (amp, f, off, lean) in ((0.16, 5.0, 0.02, 0.10), (0.10, 7.0, 0.42, 0.62), (0.11, 6.0, -0.44, -0.55), (0.07, 9.0, 0.80, 0.95), (0.08, 8.0, -0.82, -0.75)):
            if off and z > 0.55 - 0.2 * abs(off):
                continue
            river = min(river, abs(x - (off * (1 - max(0, z + 0.35)) + lean * 0.12 * z + amp * math.sin(f * z + 9 * off))))
        if river < 0.034:
            continue
        field = math.floor(x * 5.2 + 0.6 * math.sin(3 * z)) + 3 * math.floor(z * 4.1 + 0.5 * math.sin(4 * x))
        p = d * (1136 - (10 if river < 0.07 else 0) - 9 * (field % 3))
        if not rm.free(p, 20, 3):
            continue
        a = field * 1.3
        g = X * math.cos(a) + Z * math.sin(a)
        g = W.unit(g - d * (g @ d))
        w.plate(p, -d, g, (30, 14, 50), W.BLUE if river < 0.07 or field % 7 == 0 else LAND)
        if n % 80 == 0:
            w.sow(p - d * 22, -d, W.CLIMB)
        n += 1


def build(w):
    skein(w)
    land(w)
    B.first(w, "goose head", "goose bill", "wing", "goose neck", "goose tail", "goose body")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 150, 1130).tolist(), "target": at(0, 150, 0).tolist(), "fov": 108},
    "place": {"pos": at(-900, 60, 620).tolist(), "target": at(-420, 260, -300).tolist(), "fov": 100},
    "under": {"pos": at(420, 200, 1000).tolist(), "target": at(60, 520, -200).tolist(), "fov": 108},
    "land": {"pos": at(-250, 1080, 260).tolist(), "target": at(60, -200, -160).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cattail", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Iris", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swan", "Time"), ("Starling", "Mass"), ("Dragonfly", "Charge"), ("Mayfly", "Space"))]
HIVES = []
