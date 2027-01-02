"""A very large field, twenty thousand large birds, and three soldiers with one lorry.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thebirdswon"
SEED = 4120
NAME = "The Birds Won"
DESCRIPTION = "Huge running birds going in every direction over a wheat field, with a broken fence, and a small army lorry bouncing along behind them."
ORIGIN = {
    "maker": "a farm, right on the edge of a very big desert",
    "today": "twenty thousand birds who had heard about the wheat",
    "needs": "somebody to say sorry to the birds",
}
G0 = 456.0
H = W.frame([0.23, 0.95, 0.21], [0.92, 0.05, 0.40])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


UP = Y
R = 466.0


def emu(w, d, f, k, K):
    """They do not run together. That was the whole trouble."""
    s = np.cross(d, f)
    col = (B, B, C)[k % 3]
    c = d * (R + 86 * K) + d * 5 * math.sin(k)
    w.part = "bird"
    for i in range(3):                                            # a haystack
        for m in (-1, 1):
            w.plate(c + f * (i - 1) * 27 * K + s * m * (19 - 3 * abs(i - 1)) * K + d * (4 - 2 * i) * K, W.unit(s * m + d * 0.55), W.unit(f - d * 0.15), ((44, 50, 40)[i] * K, 11 * K, 30 * K), col)
        w.plate(c + f * (i - 1) * 27 * K + d * (30 - 3 * abs(i - 1)) * K, d, f, (31 * K, 9 * K, 26 * K), col)
    for j in range(3):
        w.plate(c - f * (47 + 7 * j) * K - d * (2 + 12 * j) * K, W.unit(f + d * 0.8), W.unit(d - f * 0.6), ((34 - 6 * j) * K, 6 * K, 27 * K), col)
    n = W.unit(d + f * 0.42)
    for j in range(4):
        w.part = "neck"
        w.plate(c + f * 41 * K + d * 14 * K + n * (13 + 22 * j) * K, f, n, ((17 - 2 * j) * K, (17 - 2 * j) * K, 21 * K), W.BLUE if j > 1 else col)
    h = c + f * 41 * K + d * 14 * K + n * 101 * K
    w.plate(h + f * 7 * K, d, f, (17 * K, 18 * K, 29 * K), col)
    w.plate(h + f * 30 * K - d * 3 * K, d, f, (9 * K, 7 * K, 19 * K), A)
    for m in (-1, 1):
        w.plate(h + f * 10 * K + s * m * 11 * K + d * 2 * K, s, f, (8 * K, 5 * K, 8 * K), A)
        g = 0.85 * m * (1 if k % 2 else -1)                       # one long leg in front and one behind
        t = W.unit(-d + f * g * 0.62)
        w.part = "leg"
        w.plate(c + s * m * 13 * K - d * 18 * K + t * 17 * K, s, t, (15 * K, 12 * K, 34 * K), col)
        kn = c + s * m * 13 * K - d * 18 * K + t * 35 * K
        t2 = W.unit(-d - f * (0.15 if g > 0 else 0.95))
        w.plate(kn + t2 * 21 * K, s, t2, (7 * K, 7 * K, 41 * K), W.BLUE)
        w.plate(kn + t2 * 43 * K + f * 9 * K, W.unit(d + f * (0 if g > 0 else 0.7)), f, (15 * K, 5 * K, 25 * K), W.BLUE)


def flock(w):
    k = 0
    AT.clear()
    for i in range(90):
        z = 0.97 - 1.94 * ((i * 0.7549) % 1.0)
        a = math.tau * ((i * 0.5698) % 1.0)
        d = UP * z + (X * math.cos(a) + Z * math.sin(a)) * math.sqrt(1 - z * z)
        K = 1.35 + 0.35 * (k % 3) / 2
        if d @ LORRY > math.cos(0.43) or any(d @ e > math.cos(0.43) for e in AT) or len(AT) > 27:
            continue
        AT.append(d)
        g = 2.4 * k
        f = turned(d, turned(d, UP + X * 0.1) * math.cos(g) + np.cross(d, turned(d, UP + X * 0.1)) * math.sin(g))
        emu(w, d, f, k, K)
        for j in range(5):                                        # dust
            q = W.unit(d * R - f * (72 + 28 * j) * K)
            w.part = "dust"
            w.plate(q * (R + 13 + 7 * j) + np.cross(d, f) * 9 * math.sin(2 * j + k), W.unit(q + f * math.sin(j)), f, (20 + 5 * j, 13, 21 + 5 * j), W.BLUE)
        k += 1


AT = []
LORRY = W.unit(UP * 0.86 + X * 0.26 + Z * 0.44)


def lorry(w):
    """It can go at twenty. They can go at thirty."""
    d = LORRY
    f = turned(d, X * 0.8 + UP * 0.3 - Z * 0.4)
    s = np.cross(d, f)
    u = W.unit(d + f * 0.24 + s * 0.10)                           # it has just met a bump
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    c = d * (R + 26)
    K = 1.2
    w.part = "lorry"
    for i in range(3):
        w.plate(c + f * (i - 2) * 38 * K + u * 34 * K, u, f, (74 * K, 9 * K, 36 * K), A)
        for m in (-1, 1):
            w.plate(c + f * (i - 2) * 38 * K + s * m * 36 * K + u * 51 * K, s, f, (24 * K, 6 * K, 36 * K), A)
    w.plate(c - f * 96 * K + u * 51 * K, f, s, (24 * K, 6 * K, 66 * K), A)
    for m in (-1, 1):
        w.plate(c + f * 38 * K + s * m * 30 * K + u * 52 * K, s, f, (46 * K, 7 * K, 38 * K), A)
        w.plate(c + f * 80 * K + s * m * 19 * K + u * 42 * K, s, f, (30 * K, 6 * K, 42 * K), A)
        w.plate(c + f * 106 * K + s * m * 25 * K + u * 50 * K, f, u, (17 * K, 13 * K, 17 * K), C)
        for e in (-68, 74):
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(c + f * e * K + s * m * 38 * K + u * 16 * K, s, f * math.cos(g) + u * math.sin(g), (43 * K, 13 * K, 43 * K), B)
        w.part = "lorry"
    w.plate(c + f * 80 * K + u * 60 * K, u, f, (44 * K, 6 * K, 42 * K), A)
    w.plate(c + f * 38 * K + u * 104 * K, u, f, (74 * K, 7 * K, 46 * K), A)
    w.plate(c + f * 58 * K + u * 84 * K, f, s, (26 * K, 4 * K, 58 * K), W.BLUE)
    w.plate(c + f * 103 * K + u * 41 * K, f, s, (30 * K, 5 * K, 32 * K), W.BLUE)
    for k, (x, z) in enumerate(((-20, 15), (-52, -16), (-80, 12))):
        w.part = "soldier"
        person(w, c + f * x * K + s * z * K + u * (40 + 9 * (k == 2)) * K, W.unit(u - f * 0.25 * (k - 1)), W.unit(f + s * 0.5 * (k - 1)), C, C, ((2.8, 0.5), (2.7, 2.6), (0.3, 2.9))[k], 0.86)
    for j in range(8):
        q = W.unit(d * R - f * (130 + 34 * j))
        w.part = "dust"
        for m in (-1, 1):
            w.plate(q * (R + 16 + 9 * j) + s * m * (24 + 5 * j), W.unit(q + s * m * 0.5), f, (30 + 6 * j, 17, 30 + 5 * j), W.BLUE)


def farm(w):
    n = 74
    for i in range(n):                                            # a fence. It was a good fence
        g = math.tau * i / n
        d = W.unit(X * math.cos(g) + Z * math.sin(g) + UP * (0.10 + 0.07 * math.sin(3 * g)))
        d1 = W.unit(X * math.cos(g + math.tau / n) + Z * math.sin(g + math.tau / n) + UP * (0.10 + 0.07 * math.sin(3 * g + 3 * math.tau / n)))
        if any(d @ e > math.cos(0.15) for e in AT):
            continue
        t = 0.6 * (1 if i % 2 else -1) if i % 6 == 2 else 0.0
        f = W.unit(d1 - d)
        w.part = "fence"
        v = W.unit(d + f * t)
        w.plate(d * R + v * 33, np.cross(v, f), v, (11, 11, 66), C)
        if i % 6 not in (1, 2):
            for h in range(3):
                w.plate((d + d1) / 2 * R + d * (18 + 19 * h), np.cross(d, f), f, (4.5, 4.5, math.tau * R / n * 0.86), W.BLUE)
    for k in range(110):                                          # what is left of the wheat
        z = 1 - 0.86 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (X * math.cos(a) + Z * math.sin(a)) * math.sqrt(1 - z * z)
        if d @ LORRY > math.cos(0.30) or any(d @ e > math.cos(0.17) for e in AT):
            continue
        f = turned(d, X + Z * math.sin(k))
        s = np.cross(d, f)
        for j in range(3):
            b = d * R + f * (j - 1) * 17 + s * 8 * math.sin(3 * j + k)
            v = W.unit(d + f * 0.25 * math.sin(k + j))
            w.part = "wheat"
            w.plate(b + v * 20, s, v, (5, 5, 40), A)
            w.plate(b + v * 52, s, v, (12, 9, 24), C)
    for k in range(3):
        d = W.unit(-UP * 0.75 + (X * math.cos(2.1 * k) + Z * math.sin(2.1 * k)) * 0.65)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * R
        for m in (-1, 1):
            w.part = "barn"
            w.plate(c + s * m * 50 + d * 36, s, f, (72, 9, 116), (C, W.BLUE, C)[k])
            w.plate(c + f * m * 60 + d * 36, f, s, (72, 9, 92), (C, W.BLUE, C)[k])
            for h in range(2):
                w.part = "barnroof"
                w.plate(c + s * m * (47 - 28 * h) + d * (82 + 25 * h), W.unit(d * (0.7 + 0.8 * h) + s * m), f, (36, 8, 132), B)
        e = W.unit(d + f * 0.42)
        for h in range(5):
            w.part = "windpump"
            w.plate(e * (R + 24 + 46 * h), f, e, (15 - 2 * h, 15 - 2 * h, 44), W.BLUE)
        for j in range(8):
            g = math.tau * j / 8
            o = e * math.cos(g) + s * math.sin(g)
            w.plate(e * (R + 250) + f * 14 + o * 34, W.unit(f + np.cross(f, o) * 0.5), o, (17, 5, 38), A)

    def paint(d, i, h):
        up = d @ UP - 0.10 - 0.07 * math.sin(3 * math.atan2(d @ Z, d @ X))
        if up > 0:
            return ("field", A if (i // 2) % 2 else W.BLUE, (i + 2 * h) % 5 == 0, 0)
        return ("desert", (C, W.BLUE, B)[(i // 2 + h // 3) % 3], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 4 + (0 if d @ UP > 0 else 10 * math.sin(9 * (d @ X)) * -(d @ UP)), 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lorry(w)
    flock(w)
    farm(w)
    core(w)
    air.fill(w, "feather", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="wheel")
    land.first(w, "soldier", "lorry", "wheel", "neck", "leg", "bird", "barn", "windpump", "barnroof", "fence", "wheat", "dust", "field", "desert", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




SHOTS = {
    "whole": look(W.unit(UP * 0.8 + Z * 0.55 + X * 0.3) * 1080, UP * 420, 104, X),
    "lorry": look(LORRY * 640 + turned(LORRY, X * 0.8 + UP * 0.3 - Z * 0.4) * 300 + turned(LORRY, UP) * 60, LORRY * 540, 104, LORRY),
    "birds": look(W.unit(UP + X * -0.55) * 640, W.unit(UP + X * 0.3 + Z * 0.1) * 530, 104, UP),
    "low": look(W.unit(UP * 0.5 - Z) * 580, W.unit(UP - Z * 0.55) * 540, 104, W.unit(UP * 0.8 - Z)),
    "fence": look(W.unit(X + UP * 0.24 + Z * 0.5) * 640, W.unit(X + UP * 0.2 - Z * 0.3) * 520, 104, X),
    "far": look(X * -900 + UP * 560 + Z * 380, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Harvesthome", "cytoplasm": ("Migration", "layers"), "sky": "Cowherd"}
FLORA = [
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panorpa", "Charge", 4), ("MoleCricket", "Time", 4), ("Spirobranchus", "Space", 4), ("Alucita", "Mass", 4), ("SwordBill", "Charge", 4))]
HIVES = []
