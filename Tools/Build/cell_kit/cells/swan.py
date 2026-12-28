"""A swan carrying the core on its back between two raised wings, as it would carry a cygnet.

The wings are the room: three rows of feathers each, laid over one another and cupped round the light. The neck goes up in front in one
long S and looks back down at what it is carrying. The water it swims on is only its rings, and the grown cygnets follow in a line.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "swan"
SEED = 137
NAME = "The Swan"
DESCRIPTION = "A great swan carries the core between its raised wings. Fly up the long neck, slip between two feathers into the bright cup, and follow the cygnets round the water."
PARTS = {"nucleus": "Halfanhourround", "membrane": "Viewfromuphere", "cytoplasm": ("Swanlake", "clumps"), "sky": "Stillwater"}
ORIGIN = {
    "maker": "a living swan that took the core for one of its young and lifted it out of the cold",
    "today": "a creature never carries anything but its own heart",
    "needs": "a creature that picks up what it finds, carries it, and guards it with its body",
}
Y = W.unit(np.array([0.16, 0.96, 0.22]))
Z = W.unit(np.array([0.80, 0.0, 0.60]) - Y * (np.array([0.80, 0.0, 0.60]) @ Y))      # the way it swims
X = np.cross(Y, Z)
DOWN, COVERT, QUILL = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]


def P3(x, y, z):
    return X * x + Y * y + Z * z


def along(pts):
    C = B.bezier(pts, 90)
    n = len(C) - 1
    return lambda s: C[min(n, int(s * n))] + (C[min(n, int(s * n) + 1)] - C[min(n, int(s * n))]) * ((s * n) % 1)


HULL = B.Body(along([P3(0, -430, -900), P3(0, -760, -520), P3(0, -900, 60), P3(0, -640, 640), P3(0, -240, 700)]),
              [(0, 40), (0.12, 130), (0.34, 236), (0.60, 246), (0.82, 172), (1, 96)],
              [(0, 24), (0.12, 66), (0.34, 128), (0.60, 146), (0.82, 128), (1, 90)], back=Y * 0.8 + Z * -0.6)
NECK = B.Body(along([P3(0, -250, 690), P3(0, 100, 1180), P3(0, 330, 900), P3(0, 640, 380), P3(0, 980, 420), P3(0, 760, 700)]),
              [(0, 96), (0.18, 72), (0.5, 52), (0.86, 48), (1, 54)], back=X)


def swan(w):
    w.part = "down"
    HULL.lay(w, 30, 54, lambda s, f, i, k: W.BLUE if i % 7 == 6 and k % 2 else DOWN, thick=10, stagger=0.5)
    NECK.lay(w, 44, 41, lambda s, f, i, k: W.BLUE if i % 9 == 8 else DOWN, thick=9, stagger=0.5)
    w.part = "head"
    c, z, _o, _b = NECK.frame(1.0)
    fwd = W.unit(z * 0.65 + Z * 0.5 - Y * 0.35)
    up = W.unit(Y - fwd * (Y @ fwd))
    head = B.Body(lambda s: c + fwd * (-30 + 300 * s) - up * 34 * s, [(0, 52), (0.18, 74), (0.36, 62), (0.48, 37), (0.80, 35), (0.95, 28), (1, 16)],
                  [(0, 52), (0.18, 70), (0.36, 56), (0.48, 34), (0.80, 20), (1, 11)], back=up)
    head.lay(w, 17, 33, lambda s, f, i, k: DOWN if s < 0.36 else (W.BLUE if s < 0.50 or s > 0.94 else QUILL), thick=9, stagger=0.5)
    for m in (-1, 1):
        w.part = "eye"
        p, n = head.at(0.27, m * 1.12, 7), head.out(0.27, m * 1.12)
        w.ring(p, n, 15, 12, 10, 7, W.BLUE, face="axis")
        w.part = "tail"
    for k in range(7):                                   # the short tail, spread, every other feather a step higher
        a = (k - 3) * 0.24
        g = W.unit(-Z * math.cos(a) + X * math.sin(a) + Y * 0.42)
        feather(w, [HULL.at(0.05, 0) + g * 260 * t + Y * (30 * t * t + 17 * (k % 2)) for t in np.linspace(0.22, 1, 6)], 34, lambda p: Y, DOWN, 40)


def feather(w, P, wide, face, team, step, split=True):
    """A quill with a vane on either side of it; the vanes lean outward and the tip is round."""
    P = W.resample(np.array(P), step)
    n = len(P) - 1
    for i in range(n):
        c, g = (P[i] + P[i + 1]) / 2, W.unit(P[i + 1] - P[i])
        o = face(c)
        s = W.unit(np.cross(g, o))
        o = np.cross(s, g)
        t = (i + 0.5) / n
        half = wide * (0.62 + 0.55 * math.sin(math.pi * min(1, 0.12 + 0.80 * t))) * (1 if t < 0.86 else 0.68)
        L = np.linalg.norm(P[i + 1] - P[i])
        if not split:
            w.plate(c, o, g, (half * 1.8, 8, L * 0.88), team)
            continue
        for m in (-1, 1):
            w.plate(c + s * m * half * 0.52, o + s * m * 0.16, g + s * m * 0.16, (half * 0.94, 10 if team == COVERT else 7, L * 0.88), W.BLUE if i == n - 1 else team)


def cup(m, a, h, r):
    """A point of a raised wing: a from the front round to the back of the swan, h its height, r how far off the core."""
    flat = math.sqrt(max(0.0, 1 - h * h))
    return (X * m * math.sin(a) + Z * math.cos(a)) * flat * r + Y * h * r


def wings(w):
    for m in (-1, 1):
        for name, n, a0, a1, low, high, r0, r1, wide, team, step in (
                ("quill", 13, 0.92, 2.90, -0.42, 0.86, 700, 985, 56, QUILL, 58),
                ("covert", 11, 0.80, 2.70, -0.62, 0.36, 745, 930, 62, COVERT, 52),
                ("scapular", 9, 0.74, 2.46, -0.78, -0.12, 790, 905, 64, DOWN, 46)):
            w.part = name
            for k in range(n):
                q = k / (n - 1)
                a = a0 + (a1 - a0) * q
                top = high * (0.74 + 0.30 * math.sin(math.pi * (0.18 + 0.66 * q)))
                P = []
                for t in np.linspace(0, 1, 16):
                    h = low + (top - low) * t
                    P.append(cup(m, a + (0.30 * q + 0.05) * t * t, h, r0 + (r1 - r0) * t ** 1.6))
                feather(w, P, wide, W.unit, team, step)
                if name == "quill" and k % 3 == 1:
                    w.sow(P[-1] * 1.02, W.unit(P[-1]), W.LEDGE)
        w.part = "wrist"                                 # the leading edge, a thick arm that all the quills hang on
        P = [cup(m, 0.80 - 0.16 * math.sin(math.pi * t), -0.74 + 1.42 * t, 750 + 150 * t ** 1.5) for t in np.linspace(0, 1, 30)]
        arm = B.Body(along(P), [(0, 72), (0.5, 60), (1, 26)], [(0, 46), (0.5, 40), (1, 20)])
        arm.lay(w, 17, 44, lambda s, f, i, k: W.BLUE if i % 5 == 4 else COVERT, thick=9, stagger=0.5)


def water(w):
    """Rings on the water it sits in, broken where the wake runs."""
    w.part = "ripple"
    for j in range(5):
        a, b = 420 + 118 * j, 620 + 104 * j
        h = -668 + 8 * j
        n = int(math.tau * (a + b) / 2 / 62)
        for i in range(n):
            f = (i + 0.5) * math.tau / n
            p = P3(a * math.sin(f), h, b * math.cos(f))
            if np.linalg.norm(p) > 1120 or math.sin(3 * f + 2.1 * j) > 0.62:
                continue
            g = P3(a * math.cos(f), 0, -b * math.sin(f))
            w.plate(p, Y + W.unit(p) * -0.2, g, (30 - 3 * j, 8, 52), W.BLUE if i % 8 == 0 else (COVERT if j % 2 else QUILL))
            if j % 2 and i % 9 == 4:
                w.sow(p + Y * 10, Y, W.CLIMB)


def cygnet(w, d, go, G, team):
    """One of the young: a round body, stubby wings held up and a short neck."""
    up = -d
    z = W.unit(go - d * (go @ d))
    b = np.cross(up, z)
    at = lambda f, s, h: d * 985 + (z * f + b * s + up * h) * G
    t = W.TEAMS[team]
    w.part = "cygnet"
    hull = B.Body(lambda s: at(-78 + 150 * s, 0, 10 * (2 * s - 1) ** 2 + 26 * max(0, s - 0.7)), [(0, 8 * G), (0.2, 34 * G), (0.5, 46 * G), (0.8, 36 * G), (1, 18 * G)], back=up)
    hull.lay(w, 7, 27 * G, t, thick=7, stagger=0.5)
    w.rod([at(66, 0, 14), at(92, 0, 44), at(84, 0, 80), at(74, 0, 106)], 23 * G, 21 * G, 21 * G, t, normal=b)
    w.rod([at(64, 0, 116), at(88, 0, 118)], 33 * G, 31 * G, 27 * G, t, normal=up)
    w.rod([at(94, 0, 114), at(120, 0, 108)], 17 * G, 10 * G, 26 * G, W.BLUE, normal=up)
    for m in (-1, 1):
        for k in range(4):
            g = W.unit(-z * (0.5 + 0.25 * k) + up * (1.0 - 0.2 * k) + b * m * 0.45)
            L = 58 + 8 * k
            w.plate(at(34 - 20 * k, 40 * m, 20) + g * L / 2 * G, b * m, g, (19 * G, 6, L * G), W.TEAMS[(team + 1) % 3] if k % 2 else t)


def build(w):
    swan(w)
    wings(w)
    water(w)
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    for k in range(260):                                  # in a line, winding round and away behind it
        a = math.pi + 0.35 + k * 0.17
        lat = -0.34 + 0.26 * k / 60 + 0.20 * math.sin(k * 0.21)
        d = W.unit((Z * math.cos(a) + X * math.sin(a)) * math.cos(lat) + Y * math.sin(lat))
        a2 = a - 0.1
        e = W.unit((Z * math.cos(a2) + X * math.sin(a2)) * math.cos(lat) + Y * math.sin(lat))
        G = 1.15 - 0.0015 * k
        if d @ Z > 0.45 or not rm.free(d * 1000, 96 * G, 8):
            continue
        cygnet(w, d, e - d, G, (2, 1, 0)[n % 3])
        rm.see()
        n += 1
        if n >= 16:
            break
    w.part = "fallen"                                    # loose feathers in the air
    for d in D.scatter(rng, 70, 0.30):
        p = d * rng.uniform(640, 1080)
        if rm.free(p, 70, 26):
            g, _ = W.tangent_pair(d)
            g = W.unit(g + rng.normal(size=3) * 0.8)
            q = W.tangent_pair(g)[0]
            feather(w, [p + g * 130 * (t - 0.5) + q * 30 * (t - 0.5) ** 2 for t in np.linspace(0, 1, 6)], 21, lambda c: q, W.TEAMS[int(rng.integers(1, 3))], 27)
    B.first(w, "eye", "tail")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.LEDGE, 6, parts=("covert", "quill"))
    B.plots(w, W.BASKET, 9, air=(640, 1050))
    B.plots(w, W.WATER, 9, air=(620, 1060))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P3(-700, 560, 860).tolist(), "target": P3(0, 40, 90).tolist(), "fov": 102},
    "front": {"pos": P3(-560, 160, 1080).tolist(), "target": P3(0, 40, 0).tolist(), "fov": 92},
    "cup": {"pos": P3(0, 700, -700).tolist(), "target": P3(0, 300, 500).tolist(), "fov": 96},
    "behind": {"pos": P3(700, 120, -1000).tolist(), "target": P3(0, -100, 0).tolist(), "fov": 92},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.9},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Snowflake", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Time"), ("Swift", "Time"), ("Dragonfly", "Time"), ("Koi", "Mass"), ("WaterStrider", "Time"), ("Tadpole", "Charge"))]
HIVES = []
