"""Under the water, nobody is smiling at all.
"""
import math

import numpy as np

import land
import world as W

KEY = "swimmers"
SEED = 2069
NAME = "Noses Pinched, and Smile"
DESCRIPTION = "Six round pools stand about the core, and in every one of them the swimmers have made a different flower. There is a star, a wheel, a ring of legs with nobody attached, and a tower with one of them flying off the top. In between, long lines of them leap from one pool right over into the next. Fly along a leap, then hang above a pool and look straight down."
ORIGIN = {
    "maker": "forty-odd people with one nose clip each, and one tune",
    "today": "flowers here are grown by plants",
    "needs": "a flower that has to hold its breath",
}
G0 = 456.0
H = W.frame([0.34, 0.86, 0.38], [0.91, -0.38, 0.05])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0.05, 0.06), (0.06, 1, 0.05), (0.05, 0.06, 1), (-1, 0.06, 0.05), (0.05, -1, 0.06), (0.06, 0.05, -1))]
TOP = G0 + 74                                                    # of the water
R = 238.0


def swimmer(w, c, v, n, size, hue, arms=(0.0, 0.0), legs=(0.0, 0.0), trim=None, up=0.0):
    """Somebody lying along v (the head end) with their front to n. arms: angle of each away from overhead. legs: away from straight, sideways."""
    v = W.unit(v)
    n = W.unit(n - v * (n @ v))
    s = np.cross(v, n)
    q = size / 100.0
    trim = W.TEAMS[(W.TEAMS.index(hue) + 1) % 3] if trim is None else trim
    P = lambda x, y, z=0.0: c + (s * x + v * y + n * z) * q
    w.part = "swimmer"
    w.plate(P(0, 17), n, v, (18 * q, 10 * q, 20 * q), hue)
    w.plate(P(0, 0), n, v, (15 * q, 10 * q, 13 * q), hue)
    w.plate(P(0, 35), n, v, (11.5 * q, 12 * q, 13 * q), W.BLUE)
    w.plate(P(0, 41), W.unit(v + n * 0.1), s, (13.5 * q, 7 * q, 13.5 * q), trim)
    w.part = "limb"
    for z, a in ((1, arms[0]), (-1, arms[1])):
        g = v * math.cos(a) + s * z * math.sin(a)
        w.plate(P(z * 11, 26) + g * 19 * q, n, g, (9 * q, 8 * q, 36 * q), hue)
    for z, a in ((1, legs[0]), (-1, legs[1])):
        g = -v * math.cos(a) + (s * z * math.sin(a) if up == 0 else n * math.sin(a))
        for j in range(2):
            w.plate(P(z * 5.6, -8) + g * (12 + 23 * j) * q, n, g, ((10 - 2 * j) * q, (9 - 1.6 * j) * q, 21.5 * q), hue)
        w.plate(P(z * 5.6, -8) + g * 52 * q, n, g, (7 * q, 7 * q, 11 * q), trim)


def pools(w):
    for k, d in enumerate(SPOTS):
        a, b = W.tangent_pair(d)
        A, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        w.part = "water"
        for j in range(8):
            r = 15 + 29.5 * j
            m = max(5, round(math.tau * r / 42))
            for i in range(m):
                e = math.tau * (i + 0.5 * (j % 2)) / m
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * (TOP - 12 + 2.5 * math.sin(1.4 * j + 3 * e)) + o * r, W.unit(d + o * 0.10 * math.cos(1.4 * j)), np.cross(d, o), (27, 6, math.tau * r / m * 0.93), W.BLUE)
        w.part = "rim"
        m = 40
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (TOP + 1) + o * (R + 16), d, np.cross(d, o), (25, 12, math.tau * (R + 16) / m * 0.93), A if i % 2 else W.BLUE)
            for h in range(3):
                w.plate(d * (TOP - 24 - 34 * h) + o * (R + 25), o, d, (math.tau * (R + 25) / m * 0.93, 7, 31), C if (i + h) % 4 == 0 else W.BLUE)
            if i % 5 == 2:
                w.sow(d * (TOP + 8) + o * (R + 18), d, (W.LEDGE, W.CLIMB, W.BED)[(i // 5) % 3])
        for z in (-1, 1):                                        # the steps
            o, t = a * z, b
            for y in (-1, 1):
                w.plate(d * (TOP + 26) + o * (R + 8) + t * 17 * y, o, d, (6, 6, 52), C)
                w.plate(d * (TOP + 50) + o * (R + 26) + t * 17 * y, d, o, (6, 6, 34), C)


def flowers(w):
    for k, d in enumerate(SPOTS):
        a, b = W.tangent_pair(d)
        A, B, C = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3], W.TEAMS[k % 3]
        O = lambda e: a * math.cos(e) + b * math.sin(e)
        flat = d * (TOP + 5)
        if k == 0:                                               # a star: feet together, arms wide, hand to hand
            for i in range(9):
                o = O(math.tau * i / 9)
                swimmer(w, flat + o * 118, o, d, 146, (A, B, C)[i % 3], (1.02, 1.02))
        elif k == 1:                                             # legs, and nobody attached
            for ring, (r, m, h) in enumerate(((58, 6, 112), (132, 12, 84), (196, 18, 60))):
                for i in range(m):
                    o = O(math.tau * (i + 0.5 * ring) / m)
                    lean = W.unit(d + o * 0.24 * ring)
                    w.part = "limb"
                    hue = (A, B, C)[ring]
                    for j in range(3):
                        w.plate(flat + o * r + lean * h * (j + 0.5) / 3, o, lean, (17 - 3 * j, 17 - 3 * j, h / 3 * 0.95), hue if j else W.BLUE)
                    w.plate(flat + o * r + lean * (h + 9), o, lean, (8, 8, 20), hue)
                    w.part = "splash"
                    for j in range(5):
                        q = o * math.cos(math.tau * j / 5) + np.cross(d, o) * math.sin(math.tau * j / 5)
                        w.plate(flat + o * r + q * 19 + d * 3, W.unit(d - q * 0.5), np.cross(d, q), (6, 4, 18), W.BLUE)
        elif k == 2:                                             # a wheel: every one holding the next one's ankles
            m = 7
            for i in range(m):
                e = math.tau * i / m
                o, t = O(e), np.cross(d, O(e))
                swimmer(w, flat + o * 158, W.unit(t + o * 0.05), d, 142, (A, B, C)[i % 3], (0.10, 0.10), (0.06, 0.06))
            for i in range(5):
                o = O(math.tau * i / 5)
                swimmer(w, flat + o * 66, -o, d, 104, (B, C, A)[i % 3], (0.5, 0.5), (0.5, 0.5))
        elif k == 3:                                             # a tower, and the one who has left it
            for i in range(8):
                o = O(math.tau * i / 8)
                swimmer(w, flat + o * 72 + d * 40, W.unit(d + o * 0.05), -o, 112, A, (0.7, 0.7))
            for i in range(4):
                o = O(math.tau * (i + 0.5) / 4)
                swimmer(w, flat + o * 34 + d * 152, W.unit(d - o * 0.05), o, 112, B, (0.35, 0.35))
            swimmer(w, flat + d * 330 + a * 24, W.unit(d * 0.55 + a), W.unit(d - a * 0.4), 158, C, (1.25, 1.25), (0.55, 0.55))
            for i in range(12):
                o = O(math.tau * i / 12)
                swimmer(w, flat + o * 184, -o, d, 100, C if i % 2 else B, (0.35, 0.35), (0.12, 0.12)) if i % 2 == 0 else None
        elif k == 4:                                             # two rings of petals, one closing
            for ring, (r, m, size, lift) in enumerate(((62, 6, 118, 0.62), (166, 12, 124, 0.10))):
                for i in range(m):
                    o = O(math.tau * (i + 0.5 * ring) / m)
                    v = W.unit(o + d * lift)
                    swimmer(w, flat + o * r + d * (8 + 70 * lift), v, W.unit(d - o * lift), size, (A, C)[ring] if i % 2 else B, (0.22, 0.22), (0.05, 0.05))
        else:                                                    # a fan, one knee up each
            for i in range(11):
                e = -1.45 + 2.9 * i / 10
                o = O(e)
                swimmer(w, flat - a * 128 + o * 182, o, d, 138, (A, B, C)[i % 3], (0.12, 0.12), (0.75, 0.0), None, 1.0)
            for i in range(5):
                o = O(math.pi + 0.45 * (i - 2))
                w.part = "limb"
                w.plate(flat + o * 178 + d * 32, o, d, (14, 14, 60), W.BLUE)
                w.plate(flat + o * 178 + d * 72, o, d, (9, 9, 20), A)


def leaps(w):
    """The same swimmer nine times over, or nine of them. It is hard to tell with the hats on."""
    for n, (x, y) in enumerate(((0, 1), (1, 3), (3, 4), (4, 0), (0, 2), (2, 3), (1, 5), (4, 5))):
        p, q = SPOTS[x], SPOTS[y]
        ang = math.acos(float(p @ q))
        m = 5
        for i in range(m):
            t = 0.17 + 0.66 * (i + 0.5) / m
            H_ = lambda t: 640 + 330 * math.sin(math.pi * (t - 0.12) / 0.76)
            at = lambda t: (p * math.sin((1 - t) * ang) + q * math.sin(t * ang)) / math.sin(ang) * H_(t)
            c = at(t)
            v = W.unit(at(t + 0.01) - at(t - 0.01))
            swimmer(w, c, v, W.unit(c) * (1 if n % 2 else -1), 122, W.TEAMS[n % 3] if i % 2 else W.TEAMS[(n + 1) % 3], (0.0, 0.0), (0.0, 0.0), W.TEAMS[(n + 2) % 3])


def deck(w):
    w.part = "deck"
    m = 34
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, 4 * round(math.tau * r / 45 / 4))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d = H[:, 1] * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            if any(math.hypot(np.linalg.norm(d * G0 - s * (d @ s) * G0), 0) < R + 4 and d @ s > 0 for s in SPOTS):
                continue
            w.plate(d * (G0 - 14), d, g, (math.pi * G0 / m * 0.93, 8, math.tau * r / n * 0.93), W.TEAMS[1] if (i + 2 * j) % 7 == 0 else W.BLUE)
            if (3 * i + 5 * j) % 11 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB)[(i + j) % 2])


def build(w):
    flowers(w)
    leaps(w)
    pools(w)
    deck(w)
    land.first(w, "swimmer", "limb", "rim", "splash", "water", "deck")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def over(k, away, turn, h, th=80, fov=84):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    o = a * math.cos(turn) + b * math.sin(turn)
    return look(d * (G0 + h) + o * away, d * (G0 + th), fov, d if away > h - th else -o)


SHOTS = {
    "whole": {"azimuth": 40, "elevation": 30, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "star": over(0, 190, 1.0, 430),
    "legs": over(1, 330, 2.0, 250, 120),
    "wheel": over(2, 170, 0.6, 430),
    "tower": over(3, 420, 1.3, 330, 230),
    "petals": over(4, 210, 2.5, 420),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Bigtank", "cytoplasm": ("Bubbles", "streams"), "sky": "Onlyuptoyourknees"}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Time", 6), ("Hummingbird", "Space", 5), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
