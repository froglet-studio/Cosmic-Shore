"""They used to be joined on.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "seastacks"
SEED = 2749
NAME = "What the Sea Left Standing"
DESCRIPTION = "There was a cliff here once. The sea has been taking it away for ten thousand years, and it has had the soft parts and left the hard ones, so now there are only pillars, standing in the water by themselves with the old layers still running through them, all at the same height, from one to the next. Two have a hole right through them. Two still have a bridge across the top. One came down last winter and lies in blocks. The surf goes round the foot of every one, and the seabirds have taken all the ledges. Fly through the arch and in and out between the pillars, low, where the spray is."
ORIGIN = {
    "maker": "the tide, twice a day",
    "today": "the core is round and smooth and nothing has ever been worn away",
    "needs": "a cliff in layers, a cold sea, and no hurry",
}
G0 = 456.0
H = W.frame([0.54, -0.52, 0.66], [-0.20, 0.68, 0.70])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
SPOTS = [X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(17)]
TALL = (470, 330, 540, 260, 410, 520, 300, 450, 0, 380, 560, 280, 430, 350, 500, 250, 400)
# the layers, from the water up: how thick, how hard, which rock
BEDS = ((34, 0.90, B), (30, 1.08, W.BLUE), (36, 0.98, C), (28, 0.84, B), (32, 1.06, W.BLUE), (34, 1.00, A), (30, 0.86, B), (34, 1.05, C), (28, 0.94, W.BLUE), (36, 1.03, B),
        (32, 0.86, A), (32, 1.02, W.BLUE), (30, 0.96, C), (34, 1.04, B), (32, 0.90, W.BLUE), (30, 1.0, A), (30, 0.95, B), (30, 1.0, C))


def stack(w, k, d, tall, hole=False):
    s, f = W.tangent_pair(d)
    w.part = "stack"
    base = 74 + 20 * math.sin(2.1 * k)
    h = 0.0
    for b, (thick, hard, rock) in enumerate(BEDS):
        if h + thick > tall:
            break
        t = h / tall
        r = base * (1.18 - 0.42 * t + 0.30 * max(0, t - 0.82)) * hard * (0.80 if b == 1 else 1.0)
        m = max(7, round(math.tau * r / 40))
        for j in range(m):
            a = math.tau * (j + 0.5 * (b % 2)) / m
            q = s * math.cos(a) + f * math.sin(a)
            if hole and 60 < h < 60 + 170 and abs(q @ f) > math.cos(0.62 * math.sin(math.pi * (h - 44) / 200)):
                continue
            x = r * (1 + 0.13 * math.sin(3 * a + 0.8 * k) + 0.07 * math.sin(7 * a + b))
            w.plate(d * (G0 + h + thick / 2) + q * x, W.unit(q + d * 0.10), d, (math.tau * x / m * 0.92, 13, thick * 0.90), rock)
        h += thick
    w.part = "top"                                               # grass that nobody has been able to eat
    r = base * 0.92
    for j in range(16):
        a, x = 2.39996 * j, r * math.sqrt((j + 0.5) / 16) * 0.92
        q = s * math.cos(a) + f * math.sin(a)
        w.plate(d * (G0 + h + 8 + 5 * math.sin(3 * j)) + q * x, W.unit(d + q * 0.2), q, (24, 13, 27), A)
    w.part = "bird"                                              # on the ledges, and one just leaving
    for j in range(7):
        a = 0.9 * j + k
        q = s * math.cos(a) + f * math.sin(a)
        y = h * (0.35 + 0.085 * j)
        c = d * (G0 + y) + q * (base * 1.42 + (42 if j == 3 else 0))
        t = np.cross(d, q)
        w.plate(c, d, q, (9, 9, 20), W.BLUE)
        for z in (-1, 1):
            w.plate(c + t * z * 13 + d * 4, W.unit(d + t * z * 0.4), W.unit(t * z + d * 0.4), (10, 4, 21), W.BLUE)
    return h


def surf(w):
    for k, d in enumerate(SPOTS):
        s, f = W.tangent_pair(d)
        for i, r in enumerate((128, 164, 206)):
            n = round(math.tau * r / 36)
            w.part = "surf"
            for j in range(n):
                a = math.tau * (j + 0.5 * i) / n
                if math.sin(5 * a + k + i) > 0.62 + 0.1 * i:
                    continue
                q = s * math.cos(a) + f * math.sin(a)
                e = W.unit(d * G0 + q * r * (1 + 0.05 * math.sin(4 * a + k)))
                w.plate(e * (G0 + 9 - i), W.unit(e + q * 0.4), f * math.cos(a) - s * math.sin(a), (15 - 3 * i, 11, 31), A if i else W.BLUE)
        w.part = "spray"                                         # on the side the weather comes from
        g = W.unit(X - d * (X @ d) + Z * 0.2)
        for j in range(9):
            a = (j - 4) / 4
            v = W.unit(d * 1.2 + np.cross(d, g) * a * 0.8 + g * 0.35)
            c = d * G0 + g * 126 + np.cross(d, g) * a * 70
            for i in range(3):
                w.plate(c + v * (22 + 36 * i) - g * 7 * i * i, np.cross(v, d + g * 0.2), v, (12 - 2 * i, 8, 29), A)


def bridge(w):
    """Between two of them, right at the top."""
    a, b = SPOTS[5], SPOTS[PAIR]
    w.part = "bridge"
    top = min(LEVEL[5], LEVEL[PAIR])
    n = 11
    ang = math.acos(np.clip(a @ b, -1, 1))
    for i in range(n):
        t = (i + 0.5) / n
        d = W.unit(a * math.sin(ang * (1 - t)) + b * math.sin(ang * t))
        v = W.unit(b - a - d * ((b - a) @ d))
        s = np.cross(d, v)
        arch = 46 * (2 * t - 1) ** 2
        long = ang * (G0 + top) / n
        for l, (h, thick, rock) in enumerate(((0, 30, A), (-32, 30, B), (-62 , 28, C))):
            if l == 2 and abs(2 * t - 1) < 0.45:
                continue
            for z in (-1, 1):
                w.plate(d * (G0 + top + h - 16 - arch * 0.4 * l) + s * z * (34 - 4 * l), W.unit(s * z + d * 0.1), v, (thick, 13, long * 0.95), rock)
            w.plate(d * (G0 + top + h - 2 - arch * 0.4 * l), d, v, (54 - 6 * l, 10, long * 0.95), rock)


def fallen(w):
    """Last winter."""
    w.part = "fallen"
    d = SPOTS[8]
    s, f = W.tangent_pair(d)
    for i in range(13):
        q = s * (-190 + 34 * i) + f * 40 * math.sin(2.7 * i)
        e = W.unit(d * G0 + q)
        big = 44 - 1.6 * i + 8 * math.sin(3 * i)
        n1 = W.unit(e + s * 0.6 * math.sin(2 * i) + f * 0.5 * math.cos(3 * i))
        a, b = W.tangent_pair(n1)
        rock = (B, C, W.BLUE, A)[i % 4]
        c = e * (G0 + big * 0.62)
        for n, u in ((n1, a), (a, b), (b, n1)):
            for z in (-1, 1):
                w.plate(c + n * z * big * 0.5, n, u, (big * 0.86, 9, big * 0.86), rock)


LEVEL = {}
for _k, _t in enumerate(TALL):
    _h = 0
    for _b in BEDS:
        if _h + _b[0] > _t:
            break
        _h += _b[0]
    LEVEL[_k] = _h
PAIR = max((k for k in range(17) if k not in (5, 8)), key=lambda k: SPOTS[k] @ SPOTS[5])
LEVEL[PAIR] = LEVEL[5]


def stacks(w):
    for k, d in enumerate(SPOTS):
        if k != 8:
            stack(w, k, d, TALL[5] if k == PAIR else TALL[k], k in (2, 14))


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


def core(w):
    """The sea, with its lines all going the one way."""
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    stacks(w)
    bridge(w)
    fallen(w)
    surf(w)
    core(w)
    land.first(w, "bridge", "stack", "top", "fallen", "bird", "spray", "surf", "core")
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


def by(k, a, b, h, th=150, fov=94):
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    return look(d * (G0 + h) + f * a + s * b, d * (G0 + th), fov, d)


MID = W.unit(SPOTS[5] + SPOTS[PAIR])
SHOTS = {
    "whole": look(W.unit(MID + W.tangent_pair(MID)[0] * 0.9) * 1110, X * 0, 92, MID),
    "arch": by(2, 420, 0, 170, 150, 92),
    "bridge": look(MID * 720 + W.unit(np.cross(SPOTS[5], SPOTS[PAIR])) * 470, MID * 820, 96, MID),
    "low": by(10, 380, 210, 70, 190, 100),
    "fallen": by(8, 330, 130, 210, 40),
    "between": look(W.unit(SPOTS[1] + SPOTS[4]) * 610, W.unit(SPOTS[7] + SPOTS[4] * 0.4) * 640, 100, W.unit(SPOTS[1] + SPOTS[4])),
}
PARTS = {"nucleus": "Splash", "membrane": "Ammonites", "cytoplasm": ("Gull", "streams"), "sky": "Trench"}
FLORA = [
    {"species": "SeaPen", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "GiantKelp", "element": "Mass", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 7), ("Spoonbill", "Time", 3), ("Firefly", "Charge", 4), ("Ray", "Mass", 3))]
HIVES = []
