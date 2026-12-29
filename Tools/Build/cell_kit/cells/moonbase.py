"""One small step. Then a rather larger one, because of the gravity, and then he was over there.
"""
import math

import numpy as np

import land
import world as W

KEY = "moonbase"
SEED = 2003
NAME = "Back by Tuesday"
DESCRIPTION = "A base on a small grey moon, with home hanging in the sky and nobody in much of a hurry. There are gardens under glass domes joined up by tunnels, a lander on its thin gold legs, two rovers and the tracks they came by, and people crossing the craters in long slow bounds. Slip into a dome between the ribs, round the trees, and out along a tunnel."
ORIGIN = {
    "maker": "eleven people and a great many boxes marked this way up",
    "today": "the core is where everything begins, and nobody has moved in on one",
    "needs": "a world with no air of its own, and something that keeps a little inside a skin",
}
G0 = 482.0
H = W.frame([0.24, 0.90, 0.36], [0.93, -0.22, -0.1])
DIR = lambda v: W.unit(H @ np.array(v, float))
#       where, how wide in radians, how deep
CRATERS = [(DIR(v), a, h) for v, a, h in (((0.9, -0.55, 0.3), 0.36, 40), ((-0.5, 0.35, 0.95), 0.30, 36), ((-0.9, -0.6, -0.2), 0.40, 42), ((0.3, 0.6, -0.9), 0.32, 38), ((0.1, -0.9, -0.75), 0.24, 30),
           ((0.95, 0.6, -0.35), 0.17, 24), ((-0.35, -0.75, 0.75), 0.20, 26), ((-0.8, 0.5, -0.65), 0.15, 20), ((0.55, 0.1, 1.0), 0.13, 18), ((0.6, -0.35, -0.95), 0.12, 16))]
DOMES = ((DIR((0.15, 1, 0.1)), 158, True), (DIR((0.78, 0.8, 0.42)), 108, False), (DIR((-0.62, 0.95, -0.05)), 118, True), (DIR((0.05, 0.75, 0.85)), 96, False))
HOME = DIR((0.35, 0.28, 0.95)) * 965


def height(d):
    h = 0.0
    for c, a, deep in CRATERS:
        q = math.acos(max(-1, min(1, float(d @ c)))) / a
        if q < 1.6:
            h += deep * (min(1, 1.25 * q * q) - 1 if q < 0.9 else 0) + deep * 0.55 * math.exp(-((q - 1.0) / 0.20) ** 2)
    return h


def ground(w):
    """Grey, and grey, and every crater with its rim thrown up round it."""
    for i, d in enumerate(W.fibonacci(1900)):
        if any(d @ c > math.cos(r / G0 * 0.93) for c, r, _ in DOMES):
            continue
        a, b = W.tangent_pair(d)
        h = height(d)
        n = W.unit(d - a * (height(W.unit(d + a * 0.03)) - h) / (0.03 * G0) - b * (height(W.unit(d + b * 0.03)) - h) / (0.03 * G0))
        q = min(((math.acos(max(-1, min(1, float(d @ c)))) / r), k) for k, (c, r, _) in enumerate(CRATERS))
        w.part = "rim" if 0.86 < q[0] < 1.16 else "ground"
        hue = W.TEAMS[2 * (q[1] % 2)] if 0.84 < q[0] < 1.12 else W.TEAMS[1] if q[0] < 0.70 else W.BLUE
        w.plate(d * (G0 + h - 8), n, a, (34, 8, 34), hue)
        if i % 27 == 5 and q[0] > 1.2:
            w.sow(d * (G0 + h), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 27) % 3])


def domes(w):
    """Rings and ribs, and something growing."""
    for k, (d, R, wood) in enumerate(DOMES):
        a, b = W.tangent_pair(d)
        A, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        base = d * (G0 - 6)
        P = lambda e, t: base + (a * math.cos(e) + b * math.sin(e)) * R * math.cos(t) + d * R * math.sin(t)
        m, rows = 12, 5
        w.part = "dome"
        for j in range(rows):
            t0, t1 = 0.5 * math.pi * j / rows * 0.94, 0.5 * math.pi * (j + 1) / rows * 0.94
            for i in range(m):
                e0, e1, em = (math.tau * (i + x + 0.5 * (j % 2)) / m for x in (0, 1, 0.5))
                for p, q in ((P(e0, t0), P(e1, t0)), (P(e0, t0), P(em, t1)), (P(e1, t0), P(em, t1))):
                    o = W.unit((p + q) / 2 - base)
                    w.plate((p + q) / 2, o, q - p, (8, 8, np.linalg.norm(q - p) * 0.90), A if (p is not q and j % 2 == 0) else W.BLUE)
        for i in range(8):
            e = math.tau * (i + 0.5) / 8
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(base + d * R * 0.995 + o * R * 0.10, d, np.cross(d, o), (9, 9, R * 0.075), C)
        w.part = "floor"
        for ring in range(4):
            n = 1 if ring == 0 else 7 * ring
            for i in range(n):
                e = math.tau * i / n
                o = a * math.cos(e) + b * math.sin(e)
                r = R * 0.235 * ring
                w.plate(base + o * r, d, np.cross(d, o), (R * 0.21, 7, R * 0.21 if ring == 0 else math.tau * r / n * 0.94), C if ring % 2 else W.BLUE)
        w.part = "garden"
        for i in range(5 if wood else 7):
            e = math.tau * i / (5 if wood else 7) + k
            o = (a * math.cos(e) + b * math.sin(e)) * R * 0.52
            tall = R * (0.42 if wood else 0.16)
            for h in range(3):
                w.plate(base + o + d * (8 + tall * (h + 0.5) / 3), a, d, (8, 8, tall / 3 * 0.95), W.TEAMS[1])
            for q in W.fibonacci(12 if wood else 8):
                w.plate(base + o + d * (8 + tall + R * 0.10) + q * R * (0.14 if wood else 0.10), q, W.tangent_pair(q)[0], (R * 0.125, 5, R * 0.125), W.TEAMS[0] if q[0] > -0.4 else W.TEAMS[2])
    w.part = "tunnel"
    c0 = DOMES[0][0]
    for d, R, _ in DOMES[1:]:
        ang = math.acos(float(c0 @ d))
        side = W.unit(np.cross(c0, d))
        t0, t1 = DOMES[0][1] / G0 * 1.02, ang - R / G0 * 1.02
        n = max(2, round((t1 - t0) * G0 / 27))
        for i in range(n):
            t = t0 + (t1 - t0) * (i + 0.5) / n
            u = W.unit(c0 * math.sin(ang - t) + d * math.sin(t))
            for j in range(7):
                e = math.pi * (j + 0.5) / 7
                o = side * math.cos(e) + u * math.sin(e)
                w.plate(u * (G0 - 4) + o * 36, o, np.cross(side, u), (16, 6, 24), W.TEAMS[2] if i % 3 == 1 else W.BLUE)


def person(w, base, u, f, tall, hue, stride=0.3, reach=(0.4, 0.4)):
    """Somebody in a suit: everything rounder, a big helmet and a pack."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 55), f, u, (30 * q, 20 * q, 32 * q), W.BLUE)
    w.plate(P(0, 0, 84), f, u, (25 * q, 24 * q, 23 * q), W.BLUE)
    w.plate(P(0, 13.5, 85), f, u, (18 * q, 3 * q, 14 * q), W.TEAMS[2])
    w.plate(P(0, -16, 62), f, u, (25 * q, 11 * q, 34 * q), hue)
    w.plate(P(0, 11.5, 57), f, s, (9 * q, 3 * q, 18 * q), hue)
    for x, z in ((8, 1), (-8, -1)):
        a = stride * z
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 39) - v * 17 * q, np.cross(v, s), v, (13 * q, 13 * q, 33 * q), W.BLUE)
        w.plate(P(x, 3, 39) - v * 37 * q, v, f, (13 * q, 7 * q, 20 * q), hue)
    for x, a in ((21, reach[0]), (-21, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 69) + v * 14 * q, np.cross(v, s), v, (11 * q, 11 * q, 29 * q), W.BLUE)
    return P


def bounds(w):
    """Each of them, all the way across."""
    for k, (v, turn, n) in enumerate((((0.95, 0.05, 0.05), 0.6, 9), ((-1, 0.0, 0.35), 2.0, 8), ((0.0, -0.35, 1), 1.2, 8), ((-0.2, -0.1, -1), 2.9, 9))):
        c = DIR(v)
        a, b = W.tangent_pair(c)
        f0 = a * math.cos(turn) + b * math.sin(turn)
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.155
            u = c * math.cos(x) + f0 * math.sin(x)
            f = f0 * math.cos(x) - c * math.sin(x)
            hop = abs(math.sin(math.pi * (i + 0.5) / 3))
            real = i == n // 2
            w.part = "person" if real else "ghost"
            lean = W.unit(u + f * 0.18)
            person(w, u * (G0 + height(u) + 6 + 112 * hop), lean, W.unit(f - lean * (f @ lean)), 122 if real else 80, W.TEAMS[k % 3], 0.65 * math.cos(math.pi * (i + 0.5) / 3) + 0.15, (1.0 + 0.5 * hop, 0.8 + 0.7 * hop))


def lander(w):
    d = DIR((-1, 0.42, 0.30))
    a, b = W.tangent_pair(d)
    base = d * (G0 + height(d))
    w.part = "lander"
    for i in range(4):
        e = math.tau * (i + 0.5) / 4
        o = a * math.cos(e) + b * math.sin(e)
        p, q = base + o * 74 + d * 84, base + o * 138 + d * 9
        for h in range(3):
            w.plate(p + (q - p) * (h + 0.5) / 3, np.cross(d, o), q - p, (9, 9, np.linalg.norm(q - p) / 3 * 0.95), W.TEAMS[2])
        for z in (-1, 1):
            r = base + o * 70 + np.cross(d, o) * 46 * z + d * 46
            w.plate((r + q + d * 24) / 2, d, q + d * 24 - r, (5, 5, np.linalg.norm(q + d * 24 - r) * 0.92), W.TEAMS[2])
        w.plate(q - d * 3, d, o, (42, 7, 42), W.TEAMS[2])
    for i in range(8):                                           # the gold part, and the part that goes home
        e = math.tau * (i + 0.5) / 8
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(base + d * 76 + o * 72, o, d, (56, 8, 58), W.TEAMS[2])
        w.plate(base + d * 146 + o * 52, W.unit(o + d * 0.15 * (-1) ** i), d, (40, 8, 66), W.BLUE if i % 2 else W.TEAMS[1])
        w.plate(base + d * 193 + o * 35, W.unit(d + o * 0.6), np.cross(d, o), (38, 8, 28), W.TEAMS[1] if i % 2 else W.BLUE)
        w.plate(base + d * 32 + o * 24, W.unit(o + d * 0.5), np.cross(d, o), (34, 5, 18), W.TEAMS[1])
    for i in range(2):
        w.plate(base + d * (162) + W.unit(a + b * (0.55 if i else -0.55)) * 57, W.unit(a + b * (0.55 if i else -0.55)), d, (17, 6, 20), W.TEAMS[0])
    for h in range(5):                                           # the ladder
        w.plate(base + a * (84 + 9 * (4 - h)) + d * (20 + 20 * h), a, b, (5, 6, 30), W.BLUE)
    w.part = "dish"
    dish(w, base + d * 232, W.unit(HOME - base), 34)


def dish(w, c, n, R):
    """Always turned toward home."""
    x, _ = W.tangent_pair(n)
    y = np.cross(n, x)
    for ring, (r, h, m) in enumerate(((0.35, 0.05, 7), (0.68, 0.17, 11), (0.95, 0.36, 15))):
        for i in range(m):
            e = math.tau * (i + 0.5 * (ring % 2)) / m
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(c + (o * r + n * h) * R, W.unit(n - o * r * 0.8), np.cross(n, o), (R * 0.32, 4, math.tau * r * R / m * 0.93), W.TEAMS[0] if ring == 2 else W.BLUE)
    w.plate(c + n * R * 0.45, x, n, (4, 4, R * 0.7), W.TEAMS[2])
    w.plate(c + n * R * 0.86, n, x, (10, 10, 10), W.TEAMS[2])


def rovers(w):
    for k, (v, turn) in enumerate((((0.55, -0.15, -1), 0.4), ((0.35, -1, 0.35), 2.2))):
        c = DIR(v)
        a, b = W.tangent_pair(c)
        f0 = a * math.cos(turn) + b * math.sin(turn)
        s0 = np.cross(c, f0)
        A, C = W.TEAMS[k * 2], W.TEAMS[1]

        def at(x, y, z, bend=0.0):
            g = W.unit(c + (f0 * x + s0 * (y + bend)) / G0)
            return g * (G0 + height(g) + z)
        w.part = "track"
        for i in range(34):
            x = -78 - 21 * i
            bend = 60 * math.sin(i / 7.0) * min(1, i / 7)
            for z in (-1, 1):
                p, q = at(x, 40 * z, 3, bend), at(x - 21, 40 * z, 3, 60 * math.sin((i + 1) / 7.0) * min(1, (i + 1) / 7))
                w.plate((p + q) / 2, W.unit(p), np.cross(W.unit(p), q - p), (12, 6, 24), W.TEAMS[1] if i % 2 else A)
        w.part = "rover"
        u, f, s = c, f0, s0
        base = u * (G0 + height(u))
        for x in (-58, 0, 58):
            for z in (-1, 1):
                m = base + f * x + s * 48 * z + u * 24
                for i in range(8):
                    e = math.tau * (i + 0.5) / 8
                    o = f * math.cos(e) + u * math.sin(e)
                    w.plate(m + o * 21, o, np.cross(s, o), (20, 6, 15.5), C if i % 2 else W.BLUE)
                w.plate(m, s, f, (17, 8, 17), A)
        for i in range(4):
            w.plate(base + f * (-54 + 36 * i) + u * 50, u, f, (74, 10, 34), A if i % 2 else W.BLUE)
        for z in (-1, 1):
            w.plate(base - f * 14 + s * 18 * z + u * 63, u, f, (24, 8, 28), C)
            w.plate(base - f * 30 + s * 18 * z + u * 82, f, u, (24, 7, 34), C)
        dish(w, base + f * 52 + u * 116, W.unit(HOME - base), 26)
        w.plate(base + f * 52 + u * 82, f, u, (6, 6, 52), W.BLUE)
        w.part = "person"
        p = base - f * 12 + s * 18 + u * 68
        w.plate(p + u * 24, f, u, (26, 18, 30), W.BLUE)
        w.plate(p + u * 50, f, u, (22, 22, 21), W.BLUE)
        w.plate(p + u * 51 + f * 12, f, u, (16, 4, 13), W.TEAMS[2])


def home(w):
    """You can cover it with your thumb. Everybody has tried."""
    n = H[:, 1]
    x = H[:, 0]
    y = np.cross(n, x)
    R = 150
    m = 15
    w.part = "home"
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        k = max(3, round(math.tau * R * math.cos(lat) / 31))
        for i in range(k):
            e = math.tau * (i + 0.5 * (j % 2)) / k
            o = (x * math.cos(e) + y * math.sin(e)) * math.cos(lat) + n * math.sin(lat)
            lands = math.sin(2.1 * e + 1.7 * lat) + math.sin(3.3 * lat - 1.4 * e + 1.0)
            hue = W.BLUE if abs(lat) > 1.2 else W.TEAMS[2] if lands > 0.75 else W.TEAMS[0]
            w.plate(HOME + o * R, o, np.cross(n, o), (math.pi * R / m * 0.94, 7, math.tau * R * math.cos(lat) / k * 0.94), hue)
    for i in range(20):                                          # weather
        e = 0.31 * i
        lat = 0.5 * math.sin(0.45 * i) + (0.35 if i % 2 else -0.4)
        o = (x * math.cos(e) + y * math.sin(e)) * math.cos(lat) + n * math.sin(lat)
        w.plate(HOME + o * (R + 13), o, W.unit(np.cross(n, o) + n * 0.3), (11, 4, 44), W.BLUE)


def flags(w):
    d = DIR((-0.95, 0.20, -0.45))
    a, b = W.tangent_pair(d)
    base = d * (G0 + height(d))
    w.part = "flag"
    v = W.unit(d + a * 0.16)
    for h in range(5):
        w.plate(base + v * (18 + 36 * h), a, v, (6, 6, 34), W.BLUE)
    for i in range(7):                                           # held out by a wire, since there is no wind to do it
        for j in range(3):
            w.plate(base + v * (174 - 25 * j) + b * (14 + 21 * i) + a * 6 * math.sin(1.1 * i), W.unit(a - b * 0.3 * math.cos(1.1 * i)), b, (23, 4, 20), W.TEAMS[(i + j) % 3] if (i + j) % 2 else W.BLUE)
    w.part = "person"
    p = base - b * 74
    person(w, d * (np.linalg.norm(p) + 0), d, W.unit(b + a * 0.2 - d * (a @ d)), 112, W.TEAMS[1], 0.05, (2.5, 0.2))


def build(w):
    lander(w)
    rovers(w)
    flags(w)
    domes(w)
    bounds(w)
    home(w)
    ground(w)
    land.first(w, "person", "lander", "rover", "flag", "dish", "home", "garden", "tunnel", "dome", "ghost", "floor", "track", "rim", "ground")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def by(d, away, turn, h, th, fov=82):
    a, b = W.tangent_pair(d)
    return look(d * (G0 + h) + (a * math.cos(turn) + b * math.sin(turn)) * away, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 205, "elevation": 24, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "domes": by(DOMES[0][0], 480, 1.0, 330, 70),
    "garden": by(DOMES[0][0], 235, 2.6, 130, 60, 88),
    "lander": by(DIR((-1, 0.42, 0.30)), 380, 2.0, 200, 110),
    "bound": by(DIR((0.95, 0.05, 0.05)), 400, 2.17, 210, 90),
    "home": look(DIR((0.2, -0.25, 1)) * 660, HOME, 84),
}
PARTS = {"nucleus": "Rockets", "membrane": "Crazing", "cytoplasm": ("Skyrocket", "streams"), "sky": "Mindyourheads"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "AirPlant", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 5), ("Beetle", "Mass", 4), ("Jerboa", "Space", 4), ("Silkmoth", "Time", 5))]
HIVES = []
