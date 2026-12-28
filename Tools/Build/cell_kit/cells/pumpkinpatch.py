"""A pumpkin patch at the size of a field mouse, at the end of October, when something has already been at them.

Each is a hall with a ribbed roof. Mice gnaw a door, eat the seeds that hang in curtains from the walls, and move in. The
vine that made them ran the whole round of the core in a summer, a leaf like a parasol at every joint and a spring at every
leaf, and has now died back to rope.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "pumpkinpatch"
SEED = 733
NAME = "Pumpkin Patch"
DESCRIPTION = "Pumpkins the size of halls, ribbed outside and hung inside with curtains of seed, on a vine that has run right round the core. Go in by the holes the mice made, under parasol leaves."
ORIGIN = {
    "maker": "a living vine in one summer, and then a family of mice",
    "today": "a hollow thing is hollow from the start",
    "needs": "a fruit that is solid until creatures eat their way into it, and then is a room",
}
SKIN, PULP = W.TEAMS[2], W.TEAMS[1]                             # one team to the fruit, one to what is in it and holds it
N = 13
RIBS = 12


def pumpkin(w, c, up, R, flat, dom, pulp, k, doors):
    """Ribbed globe, dimpled at both ends, with round holes eaten in it and seeds on strings inside."""
    x, y = W.tangent_pair(up)
    o_ = lambda a: x * math.cos(a) + y * math.sin(a)

    def f(a, b):                                                # a round, b pole to pole 0..1
        lob = abs(math.sin(RIBS * a / 2)) ** 0.55
        q = math.pi * (0.035 + 0.93 * b)
        r = R * math.sin(q) ** 0.80 * (0.86 + 0.14 * lob)
        h = R * flat * math.cos(q) * (1 - 0.34 * math.exp(-((min(b, 1 - b)) / 0.12) ** 2))
        return c + o_(a + k) * r + up * h
    us = np.linspace(0, math.tau, RIBS * 2 + 1)
    vs = np.linspace(0, 1, 12)
    holes = [f(a, b) for a, b, _r in doors]

    def gone(i, j):
        p = f((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)
        return any(np.linalg.norm(p - h) < r * R for h, (_a, _b, r) in zip(holes, doors))
    w.part = "skin"
    T.sheet(w, f, us, vs, dom, skip=gone, thick=8, fill=0.94)
    w.part = "stalk"
    T.stem(w, [f(0, 0) * 0 + c + up * (R * flat * 0.60 + z) + x * 0.006 * z * z for z in np.linspace(0, R * 0.62, 6)], lambda t: R * (0.13 - 0.05 * t + 0.08 * math.exp(-6 * t)), 5, R * 0.2, pulp, thick=7, twist=1.0)
    w.part = "seed"
    for i in range(RIBS):                                       # curtains: strings from the roof, seeds set along them
        a = (i + 0.5) * math.tau / RIBS
        o = o_(a + k)
        for z in range(5):
            b = 0.24 + 0.115 * z
            p = c + (f(a, b) - c) * (0.72 - 0.05 * math.sin(z + i))
            if min((np.linalg.norm(p - h) - r * R for h, (_a, _b, r) in zip(holes, doors)), default=99) < 0:
                continue
            s = np.cross(up, o)
            w.plate(p, o, W.unit(up + s * 0.5 * (1 if z % 2 else -1)), (R * 0.085, 5, R * 0.16), W.BLUE if (i * 5 + z) % 13 == 0 else pulp)
            w.plate(p - up * R * 0.10 * flat + o * R * 0.05, s, up, (4, 4, R * 0.08), pulp)


def parasol(w, a, c, up, R, dom, k):
    """A leaf on a bristly stalk: five blunt lobes, dished, with its slit."""
    x, y = W.tangent_pair(up)
    w.part = "stem"
    w.rod([a + (c - a) * t + W.unit(a) * 0 for t in np.linspace(0, 0.97, 7)], 10, 10, 30, dom, normal=x)
    f = lambda q, r: c + (x * math.cos(q + k) + y * math.sin(q + k)) * R * r * (0.86 + 0.14 * math.cos(5 * q)) + up * R * (0.24 * r * r - 0.10 * r ** 4 + 0.05 * math.cos(5 * q) * r)
    w.part = "leaf"
    T.sheet(w, f, np.linspace(0.20, math.tau - 0.20, 21), (0.12, 0.56, 1.0), dom, thick=4)


def build(w):
    axis = W.unit(np.array([0.3, 0.85, -0.42]))
    u, v = W.tangent_pair(axis)
    turns = 3.5

    def vine(t):
        """The way the vine ran: pole to pole and two and a half times round, on the ground, looping over itself."""
        b = -1.18 + 2.36 * t
        a = turns * math.tau * t + 0.22 * math.sin(23 * t)
        d = W.unit((u * math.cos(a) + v * math.sin(a)) * math.cos(b) + axis * math.sin(b + 0.05 * math.sin(31 * t)))
        return d * (T.FLOOR + 22 + 26 * max(0, math.sin(37 * t)) ** 2)
    path = W.resample([vine(t) for t in np.linspace(0, 1, 900)], 30)
    n = len(path)
    seat = [int((j + 0.5) / N * n) for j in range(N)]
    k = 0
    spots = []
    for j, i in enumerate(seat):                                # first the pumpkins, to one side and the other
        p, g = path[i], W.unit(path[min(n - 1, i + 1)] - path[i - 1])
        d = W.unit(p)
        s = np.cross(d, g) * (1 if j % 2 else -1)
        R = (172, 122, 146, 98, 158)[j % 5]
        flat = (0.80, 0.98, 0.70, 0.86, 1.10)[j % 5]
        c0 = W.unit(d * 470 + s * (R + 34))
        c = c0 * (T.FLOOR + R * flat + 6)
        for _ in range(30):                                     # make room
            for q, r in spots:
                gap = np.linalg.norm(c - q) - (R + r + 16)
                if gap < 0:
                    c = c + W.unit(c - q) * -gap * 0.6
            c = W.unit(c) * (T.FLOOR + R * flat + 6)
        spots.append((c, R))
        up = W.unit(W.unit(c) + T.round_about(W.unit(c), j * 2.2) * 0.42 * (j % 3 != 0))
        doors = [(j * 1.3, 0.62, 0.42), (j * 1.3 + 2.7, 0.42, 0.34)] + ([(j * 1.3 + 4.4, 0.55, 0.25)] if R > 130 else [])
        pumpkin(w, c, up, R, flat, SKIN, PULP, j, doors)
    for j, d in enumerate(T.spread(9, 737, jitter=0.4)):          # some climbed: they hang from the roof on ropes of vine
        R = (104, 132, 88)[j % 3]
        c = d * (1000 - R * 0.9 - 40 * (j % 2))
        if any(np.linalg.norm(c - q) < R + r + 30 for q, r in spots):
            c = W.unit(d + T.round_about(d, j) * 0.35) * np.linalg.norm(c)
            if any(np.linalg.norm(c - q) < R + r + 20 for q, r in spots):
                continue
        spots.append((c, R))
        d = W.unit(c)
        dom = W.TEAMS[(j + 1) % 3]
        pumpkin(w, c, d, R, 1.05, SKIN, PULP, j + 20, [(j * 1.7, 0.66, 0.44), (j * 1.7 + 3, 0.45, 0.36)])
        for q in range(3):                                      # and the vine that holds each runs on under the roof
            o = T.round_about(d, q * math.tau / 3 + j)
            top = c + d * R * 1.32
            pts = [W.unit(top + o * 520 * t) * (np.linalg.norm(top) + (1112 - np.linalg.norm(top)) * min(1, 3 * t) ** 0.6 - 26 * math.sin(9 * t + q) ** 2) for t in np.linspace(0, 1, 26)]
            w.part = "rope"
            w.rod(pts, 15, 13, 30, dom, normal=W.unit, taper=lambda t: 1.2 - 0.6 * t)
            for z in (7, 13, 19, 25):
                p = np.array(pts[z])
                u = W.unit(p)
                e = p - u * (62 + 18 * math.sin(z + q)) + np.cross(u, o) * 30 * (1 if z % 4 == 1 else -1)
                if all(np.linalg.norm(e - a) > r + 66 for a, r in spots):
                    parasol(w, p - u * 12, e, W.unit(u + o * 0.4), 72, dom, z + q)
    w.part = "vine"
    clear = lambda p, m: all(np.linalg.norm(p - c) > r + m for c, r in spots)
    for i in range(n - 1):
        m = (path[i] + path[i + 1]) / 2
        if clear(m, 8):
            w.plate(m, W.unit(m), path[i + 1] - path[i], (19, 17, np.linalg.norm(path[i + 1] - path[i]) * 0.92), W.TEAMS[(i // 40) % 3])
    for i in range(6, n - 4, 7):                                # a leaf at every joint, and a spring
        p, g = path[i], W.unit(path[i + 1] - path[i - 1])
        d = W.unit(p)
        s = np.cross(d, g) * (1 if k % 2 else -1)
        dom = W.TEAMS[(i // 40) % 3]
        H = 150 + 60 * math.sin(k * 1.9) + 130 * (k % 3 == 0)
        c = p + d * H + s * (46 + 14 * math.sin(k))
        R = 84 + 12 * math.sin(k * 2.7)
        if clear(c, R * 0.8) and clear(p + d * H * 0.5 + s * 23, 12):
            parasol(w, p + d * 12, c, W.unit(d + s * 0.45 + g * 0.3 * math.sin(k)), R, dom, k)
        h = W.unit(-s + d * 0.7 + g * 0.3)
        if clear(p + h * 70, 60) and k % 2:
            x, y = W.tangent_pair(h)
            w.part = "tendril"
            w.rod([p + h * (14 + 105 * t) + (x * math.cos(16 * t) + y * math.sin(16 * t)) * 15 * (0.3 + t) for t in np.linspace(0, 1, 34)], 6, 5, 14, dom, normal=h, taper=lambda t: 1.2 - 0.6 * t)
        for z in (58, -84):
            b = T.ground(d, -s, z, 2)
            if clear(b, 26):
                w.sow(b, b, W.BED)
        k += 1
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, leaf=W.TEAMS[0], vine=W.TEAMS[0], tendril=W.TEAMS[0], rope=PULP, stem=PULP)


SHOTS = {"whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48}}


def _shots():
    """Aim at the pumpkins where they came to rest."""
    rec = []
    real = globals()["pumpkin"]
    globals()["pumpkin"] = lambda w, c, up, R, flat, dom, pulp, k, doors: rec.append((c, up, R, flat, k, doors))
    try:
        build(W.World(1))
    finally:
        globals()["pumpkin"] = real
    c, up, R, flat, k, doors = rec[5]
    x, y = W.tangent_pair(up)
    a, b, _r = doors[0]
    q = math.pi * (0.035 + 0.93 * b)
    out = W.unit((x * math.cos(a + k) + y * math.sin(a + k)) * math.sin(q) + up * flat * math.cos(q))
    d = W.unit(c)
    out2 = W.unit(out + d * 0.55)
    SHOTS["hall"] = {"pos": (c + out2 * R * 2.3).tolist(), "target": c.tolist(), "fov": 80}
    SHOTS["inside"] = {"pos": (c - out * R * 0.35).tolist(), "target": (c + out * R * 1.5).tolist(), "fov": 100}
    SHOTS["patch"] = {"pos": (d * 800 + T.round_about(d, 1.0) * 430).tolist(), "target": (d * 520 - T.round_about(d, 1.0) * 60).tolist(), "fov": 92}


_shots()
PARTS = {"nucleus": "Midnightcoach", "membrane": "Hauntedhouse", "cytoplasm": ("Harvest", "clumps"), "sky": "Hamlet"}
FLORA = [
    {"species": "Poppy", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 1.0},
    {"species": "Thistledown", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Time"), ("Rootvole", "Mass"), ("Hare", "Space"), ("Owl", "Time"), ("Ladybird", "Mass"), ("Flittermouse", "Charge"), ("Raccoon", "Mass"))]
HIVES = [("Bee Hive", "Time")]
