"""A raked stone garden on a band with one side: follow it once round and you are under where you began, twice and you are back.

The gravel is raked in lines that run the length of the band and break into rings round every stone. The stones stand through it, so
each is a boulder on both faces. Round gates stand across the way, and stepping stones cross the open middle from one reach of the
band to another. The core wears the old pattern of waves, scale over scale.
"""
import math

import numpy as np

import detail
import world as W

KEY = "garden"
SEED = 239
NAME = "Raked Garden"
DESCRIPTION = "A stone garden on one endless twisted band. Skim the raked gravel, weave between the boulders and fly the round gates. After one lap you are on the underside, after two you are home."
ORIGIN = {
    "maker": "something patient that combed loose mass into lines, and combed it again each time a passing wing disturbed it",
    "today": "no creature arranges mass that is not its own body (ECOSYSTEM 41.3.3)",
    "needs": "a creature that rakes: it moves loose prisms into rows, and rows into rings where something stands in the way",
}
FRAME = W.frame([0.35, 0.85, 0.4], [0.8, -0.2, -0.4])
MID, HALF, TWISTS = 765.0, 205.0, 3                             # half turns in one lap: odd, so the band has one side


def band(s, x, up=0.0):
    """A place on the garden: s radians along it, x units across, `up` units off its face."""
    out = FRAME @ np.array([math.cos(s), 0.0, math.sin(s)])
    pole = FRAME[:, 1]
    middle = out * (MID + 45 * math.sin(2 * s + 1)) + pole * 95 * math.sin(3 * s)
    a = TWISTS * s / 2 + 0.6
    across = out * math.cos(a) + pole * math.sin(a)
    along = np.cross(pole, out)
    along = W.unit(-along)
    return middle + across * x + np.cross(across, along) * up


def lie(s, x):
    """The way the band runs at a place, and the way its face looks."""
    p = band(s, x)
    go = W.unit(band(s + 0.004, x) - band(s - 0.004, x))
    across = W.unit(band(s, x + 1) - p)
    return p, go, across, W.unit(np.cross(across, go))


#          along, across, how far the stone's rings reach, how tall, how broad
STONES = [(0.25, -60, 118, 92, 44), (0.62, 105, 74, 50, 30), (1.05, 40, 96, 120, 34), (1.48, -110, 82, 46, 38), (1.92, 70, 122, 84, 52), (2.42, -75, 100, 110, 36),
          (2.86, 95, 80, 56, 32), (3.28, -30, 128, 130, 46), (3.80, 110, 76, 44, 34), (4.12, -105, 84, 70, 32), (4.55, 45, 110, 96, 42), (5.02, -85, 96, 60, 40),
          (5.42, 90, 92, 116, 34), (5.88, -20, 104, 74, 46)]


def gap(s, x):
    """How far a place lies outside the nearest stone's rings; negative inside them."""
    best = 1e9
    for t, y, reach, _h, _b in STONES:
        for turn in (0, math.tau):                              # past the seam the band has turned over, and across is its mirror
            for d, side in ((s - t, 1), (s - t - turn, -1), (s - t + turn, -1)):
                if turn == 0 and side == -1:
                    continue
                best = min(best, math.hypot(d * MID, x - side * y) - reach)
    return best


def gravel(w):
    w.part = "gravel"
    lines = 17
    for k in range(lines):
        x = (k - (lines - 1) / 2) * 2 * (HALF - 14) / (lines - 1)
        far = abs(k - (lines - 1) // 2)                         # counted from the middle, so that a line meets its own colour at the seam
        n = 122
        for j in range(n):
            s = math.tau * (j + 0.5) / n
            if gap(s, x) < 6:
                continue
            p, go, _across, face = lie(s, x)
            long = np.linalg.norm(band(s + math.pi / n, x) - band(s - math.pi / n, x))
            w.plate(p, face, go, (15, 6, long * 0.90), W.BLUE if far % 2 else W.TEAMS[int(3 * s / math.tau) % 3])
    w.part = "ring"
    for i, (t, y, reach, _tall, broad) in enumerate(STONES):
        rings = round((reach - broad - 12) / 23) + 1
        for q in range(rings):
            r = reach - 9 - 23 * q
            n = max(9, round(math.tau * r / 36))
            for j in range(n):
                a = math.tau * (j + 0.5 * (q % 2)) / n
                x = y + r * math.sin(a)
                if abs(x) > HALF - 12:
                    continue
                s = t + r * math.cos(a) / MID
                p, go, across, face = lie(s, x)
                w.plate(p, face, across * math.cos(a) - go * math.sin(a), (15, 6, math.tau * r / n * 0.86), W.BLUE if q % 2 else W.TEAMS[(i + 1) % 3])


def edge(w):
    """The one edge the garden has, laid in heavy kerbs."""
    w.part = "kerb"
    n = 236
    for j in range(n):
        s = 2 * math.tau * (j + 0.5) / n
        x = HALF + 4 if s < math.tau else -(HALF + 4)
        p, go, across, face = lie(s % math.tau, x)
        q = band((s + math.tau / n) % math.tau, x)
        w.plate(p, across, go, (24, 11, 2 * np.linalg.norm(q - p) * 0.90), W.TEAMS[(j // 13) % 3] if j % 13 else W.BLUE)


def boulder(w, p, go, across, up, tall, broad, i):
    """A stone in layers with a leaning head."""
    own = W.TEAMS[i % 3]
    lean = (go * math.cos(i * 2.1) + across * math.sin(i * 2.1)) * 0.20
    layers = max(3, round(tall / 17))
    for q in range(layers):
        z = (q + 0.5) / layers
        r = broad * (1 - 0.72 * z ** 2.2) * (1 + 0.10 * math.sin(3 * q + i))
        n = max(5, round(math.tau * r / 24))
        for j in range(n):
            a = math.tau * (j + 0.5 * (q % 2)) / n
            rough = 1 + 0.16 * math.sin(3 * a + i) + 0.08 * math.sin(5 * a + 2 * q)
            g = go * math.cos(a) + across * math.sin(a)
            c = p + (up + lean) * (z * tall + 5) + g * r * rough
            w.plate(c, W.unit(g + up * 0.75 * z), np.cross(up, g), (tall / layers * 0.88, 8, math.tau * r * rough / n * 0.86), W.BLUE if (q + i) % 4 == 3 else own)
    top = p + (up + lean) * (tall + 7)
    w.plate(top, W.unit(up + lean), go, (broad * 0.42, 7, broad * 0.5), W.TEAMS[(i + 1) % 3])
    w.sow(top + up * 6, up, W.LEDGE)


def stones(w):
    """Every stone stands out of both faces of the garden."""
    w.part = "stone"
    for i, (t, y, _reach, tall, broad) in enumerate(STONES):
        p, go, across, face = lie(t, y)
        boulder(w, p, go, across, face, tall, broad, i)
        boulder(w, p, go, across, -face, 0.62 * tall, broad, i)


def trays(w):
    """Small round gardens of their own over the two open sides of the band: a tray of raked lines, one stone, and its rings."""
    laid = []
    pole = FRAME[:, 1]
    for i, d in enumerate(detail.scatter(np.random.default_rng(SEED + 8), 16, 0.62, lambda d: abs(d @ pole) > 0.42)):
        high, size = 640 + 90 * ((i * 5) % 6), 84 + 13 * ((i * 3) % 4)
        up = W.unit(d + 0.35 * W.tangent_pair(d)[i % 2] * (-1) ** i)
        u, v = W.tangent_pair(up)
        c = d * high
        own, other = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
        w.part = "tray"
        n = round(math.tau * size / 32)
        w.ring(c, up, size, 13, 20, n, own)
        spot = (u * math.cos(i) + v * math.sin(i)) * size * 0.28
        for q in range(3):
            w.ring(c + spot, up, 30 + 15 * q, 10, 5, 9 + 3 * q, W.BLUE if q % 2 else other, face="axis")
        rows = round(2 * size / 17)
        for k in range(rows):
            x = (k + 0.5) / rows * 2 - 1
            half = math.sqrt(max(0, 1 - x * x)) * size - 12
            m = max(1, round(2 * half / 34))
            for j in range(m):
                y = ((j + 0.5) / m * 2 - 1) * half
                p = u * x * size + v * y
                if np.linalg.norm(p - spot) < 74:
                    continue
                w.plate(c + p, up, v, (12, 5, 2 * half / m * 0.88), W.BLUE if k % 2 else own)
        w.part = "stone"
        boulder(w, c + spot, u, v, up, 44 + 11 * (i % 4), 21, i + 1)
        laid.append((c, up))
        w.sow(c - spot * 2 + up * 6, up, W.BASKET)
    return laid


def gates(w):
    """Round gates across the way, on both faces: a full circle that the gravel runs through."""
    for i, s in enumerate((0.84, 1.70, 2.64, 3.55, 4.33, 5.22, 6.10)):
        x = (-70, 60, 10, 60, 40, 20, 80)[i]
        p, go, across, face = lie(s, x)
        own = W.TEAMS[(i + 1) % 3]
        w.part = "gate"
        w.ring(p, go, 92, 30, 10, 20, lambda j, n: W.BLUE if j % 5 == 0 else own)
        w.ring(p, go, 110, 13, 8, 26, W.TEAMS[(i + 2) % 3])


def steps(w):
    """Stepping stones over the open middle: flat, seven-sided, each a little turned."""
    w.part = "step"
    for i, (a, b) in enumerate(((0.45, 2.55), (2.2, 4.25), (4.0, 6.0), (1.3, 5.6), (3.4, 0.9))):
        p, q = band(a, 0), band(b, 0)
        n = W.unit(np.cross(p, q))
        for j in range(1, 15):
            t = j / 15
            c = W.unit(p * (1 - t) + q * t + n * 160 * math.sin(math.pi * t) * (-1) ** i)
            c = c * ((np.linalg.norm(p) * (1 - t) + np.linalg.norm(q) * t) - 120 * math.sin(math.pi * t) * (1 if i % 2 else -1.5)) + np.cross(n, c) * 22 * (-1) ** j
            up = W.unit(c)
            if np.linalg.norm(c) < 500:
                continue
            u, v = W.tangent_pair(up)
            size = 25 + 7 * math.sin(j * 2.4)
            for k in range(7):
                g = u * math.cos(math.tau * k / 7 + j) + v * math.sin(math.tau * k / 7 + j)
                w.plate(c + g * size * 0.74, up, np.cross(up, g), (size * 0.52, 8, size * 0.62), W.TEAMS[(i + j // 5) % 3])
            w.plate(c, up, u, (size * 0.55, 8, size * 0.55), W.BLUE)


def waves(w):
    """The core: rows of wave scales, each three arches deep, every row overlapping the one behind."""
    w.part = "scale"
    size, row = 0.30, 0.20
    pole, u, v = FRAME[:, 0], FRAME[:, 1], FRAME[:, 2]
    rows = []
    for k in range(int(math.pi / row)):
        th = 0.10 + k * row
        n = max(1, round(math.tau * math.sin(th) / (2 * size * 0.96)))
        rows.append([(th, math.tau * (j + 0.5 * (k % 2)) / n) for j in range(n)])
    at = lambda th, a: pole * math.cos(th) + (u * math.cos(a) + v * math.sin(a)) * math.sin(th)
    for k, line in enumerate(rows):
        ahead = np.array([at(*c) for c in rows[k + 1]]) if k + 1 < len(rows) else np.zeros((0, 3))
        for j, (th, a) in enumerate(line):
            c = at(th, a)
            back = W.unit(at(th - 0.01, a) - c)
            side = np.cross(c, back)
            for q, r in enumerate((1.0, 0.70, 0.40)):
                m = max(3, round(math.pi * size * r * 439 / 33))
                for i in range(m):
                    b = 0.05 + (math.pi - 0.10) * (i + 0.5) / m
                    g = back * math.sin(b) + side * math.cos(b)
                    d = c * math.cos(size * r) + g * math.sin(size * r)
                    if len(ahead) and (ahead @ d).max() > math.cos(size * 1.02):
                        continue
                    w.plate(d * 439, d, np.cross(d, g), (26, 6 if q else 9, math.pi * (size * r * 439 - 13) / m * 0.90), W.BLUE if q == 1 else W.TEAMS[(k // 2) % 3])
            if (j + k) % 3 == 0:
                w.sow(c * 442, c, W.BED)


def build(w):
    stones(w)
    gates(w)
    edge(w)
    gravel(w)
    waves(w)
    trays(w)
    steps(w)
    for i in range(22):
        s, x = math.tau * i / 22, (-1) ** i * 150
        if gap(s, x) > 14:
            p, _go, _across, face = lie(s, x)
            side = (-1) ** (i // 2)
            w.sow(p + face * 8 * side, face * side, W.CLIMB if i % 3 == 0 else W.BASKET)


def ride(s, x, up, s2, x2, up2, fov=82):
    _p, _go, _across, face = lie(s, x)
    return {"pos": band(s, x, up).tolist(), "target": band(s2, x2, up2).tolist(), "fov": fov, "up": (face * (1 if (band(s, x, 1) - band(s, x)) @ face * up > 0 else -1)).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 30, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "skim": ride(3.55, 60, 60, 4.05, -40, 20),
    "gate": ride(1.45, 40, 70, 1.75, 60, 0),
    "stone": ride(4.30, 150, 130, 4.58, 40, 20, 84),
    "scales": {"pos": (FRAME @ np.array([-150.0, 690, 120])).tolist(), "target": (FRAME @ np.array([60.0, 380, 0])).tolist(), "fov": 84, "up": FRAME[:, 0].tolist()},
    "under": ride(5.0, 0, -90, 5.5, 60, -20, 86),
}
PARTS = {"nucleus": "Butterflybush", "membrane": "Scrollwork", "cytoplasm": ("Butterfly", "streams"), "sky": "Gateways"}
FLORA = [
    {"species": "Conifer", "element": "Space", "count": 6, "cap": 8, "sites": W.BASKET, "scale": 1.4},
    {"species": "Haircap", "element": "Space", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lotus", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.6},
    {"species": "DragonTree", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Tern", "Space"), ("Silkmoth", "Time"), ("Beetle", "Mass"), ("Swift", "Charge"), ("Rootvole", "Mass"))]
HIVES = []
