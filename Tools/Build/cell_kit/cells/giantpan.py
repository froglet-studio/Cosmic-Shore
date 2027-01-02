"""A pan of rice as wide as a street, stirred with an oar.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "giantpan"
SEED = 3979
NAME = "It Needs a Bit More of Something"
DESCRIPTION = "A pan as wide as a street with prawns, lemons and rice, stirred by men on ladders with oars."
ORIGIN = {
    "maker": "a wedding, and then everybody else",
    "today": "lunch, about as wide as the square",
    "needs": "salt? No. Lemon? No",
}
G0 = 456.0
H = W.frame([0.94, 0.33, 0.10], [-0.34, 0.94, 0.05])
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


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)

WIDE = 330.0
HIGH = 640.0


def rise(d):
    return 466 + 2 * math.sin(6 * (d @ X) + 2 * (d @ Y))


def ring(a):
    return X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)


def pan(w):
    for h, (r, z, tilt, wide) in enumerate(((WIDE + 10, HIGH - 6, 0.9, 46), (WIDE + 36, HIGH + 30, 0.35, 44), (WIDE + 48, HIGH + 64, 0.0, 24))):
        n = 44
        for i in range(n):
            o, s = ring(math.tau * (i + 0.5 * (h % 2)) / n)
            w.part = "pan"
            w.plate(Z * z + o * r, W.unit(o - Z * tilt) if h < 2 else Z, s, (wide, 13, math.tau * r / n * 0.95), W.BLUE if h < 2 else A)
    for r, n in ((290, 32), (228, 25), (166, 18), (104, 11), (42, 5)):
        for i in range(n):
            o, s = ring(math.tau * i / n)
            w.part = "bottom"
            w.plate(Z * (HIGH - 24) + o * r, Z, o, (math.tau * r / n * 0.95, 11, 59), W.BLUE)
    for s in (-1, 1):                                             # handles. It takes about sixty people
        for t in (-1, 1):
            for i in range(11):
                a = math.pi * (i + 0.5) / 11
                e = W.unit(X * s + Y * t)
                g = np.cross(Z, e)
                w.part = "handle"
                w.plate(Z * (HIGH + 40) + e * (WIDE + 46 + 60 * math.sin(a)) + g * 62 * math.cos(a), W.unit(e * math.sin(a) + g * math.cos(a)), W.unit(e * math.cos(a) * 60 - g * math.sin(a) * 62), (20, 17, 17), C)


def surface(x, y):
    return HIGH + 14 + 7 * math.sin(x / 38) * math.cos(y / 45)


def rice(w):
    """A quarter of a ton of it, and a man who says he can do it by eye."""
    n = 330
    for i in range(n):
        r = 312 * math.sqrt((i + 0.5) / n)
        a = 2.39996 * i
        o, s = ring(a)
        if (r < 210 and abs(math.sin(a - 1.0)) < 0.13 and math.cos(a - 1.0) > 0):
            continue                                              # somebody has had some already
        x, y = r * math.cos(a), r * math.sin(a)
        u = W.unit(Z + X * 0.2 * math.sin(3 * i) + Y * 0.2 * math.cos(5 * i))
        w.part = "rice"
        w.plate(Z * surface(x, y) + X * x + Y * y, u, W.unit(np.cross(u, ring(1.7 * i)[0])), (27, 13, 29), C if i % 5 else W.BLUE)
    for k in range(11):                                           # prawns, and every one of them is looking at you
        a = math.tau * k / 11 + 0.1
        o, s = ring(a)
        c = Z * (surface(0, 0) + 25) + o * 246
        for i in range(8):
            b = -1.7 + 0.46 * i
            e = o * math.cos(b) + s * math.sin(b)
            w.part = "prawn"
            w.plate(c + e * 37 + Z * 3 * (i % 2), W.unit(Z + e * 0.2), W.unit(np.cross(Z, e)), ((13, 24, 28, 28, 25, 21, 16, 26)[i], 17, 16), B)
        e = o * math.cos(-1.9) + s * math.sin(-1.9)
        for g in (-1, 1):
            w.part = "whisker"
            w.plate(c + e * 62 + Z * 14 + np.cross(Z, e) * g * 9, Z, W.unit(e + np.cross(Z, e) * g * 0.4 + Z * 0.5), (4, 4, 48), B)
            w.part = "eye"
            w.plate(c + e * 40 + Z * 15 + np.cross(Z, e) * g * 9, Z, e, (8, 9, 8), W.BLUE)
    for k in range(12):                                           # lemons
        a = math.tau * k / 12 + 0.3
        o, s = ring(a)
        c = Z * (HIGH + 57) + o * 306
        for i in range(7):
            b = math.tau * i / 7
            e = Z * math.cos(b) + s * math.sin(b)
            w.part = "lemon"
            w.plate(c + e * 21, W.unit(e), W.unit(np.cross(o, e)), (15, 15, 17), A)
            w.plate(c + e * 9, o, e, (6, 11, 15), A if i % 2 else W.BLUE)
    for k in range(17):
        a = 2.39996 * k + 0.7
        r = 46 + 150 * math.sqrt(k / 17)
        o, s = ring(a)
        c = Z * (surface(0, 0) + 21) + o * r
        w.part = "mussel"
        t = ring(3.1 * k)[0]
        for g in (-1, 1):
            w.plate(c + np.cross(Z, t) * g * 12 + Z * 9, W.unit(np.cross(Z, t) * g - Z * 0.7), t, (25, 6, 46), B)
        w.plate(c, Z, t, (12, 9, 26), C)


def cooks(w):
    """They have oars, because of the size. One of them has got a boat in there somewhere."""
    for k in range(7):
        a = math.tau * k / 7 + 0.4
        o, s = ring(a)
        c = Z * (HIGH - 20) + o * (WIDE + 118)
        z0 = math.sqrt(max(0, 468 ** 2 - (WIDE + 118) ** 2))
        for g in (-1, 1):
            w.part = "steps"
            bar(w, Z * z0 + o * (WIDE + 118) + s * g * 34, c + s * g * 34, 6, 12, C, B)
        w.plate(c + Z * 6, Z, o, (92, 11, 70), W.BLUE)
        w.part = "people"
        person(w, c + Z * 13 - o * 10, Z, -o, W.BLUE, (A, C, B)[k % 3], (1.7, 1.7), 1.0)
        w.part = "hat"
        for h in range(2):
            w.plate(c + Z * (134 + 20 * h) - o * 8, Z, o, (32 + 8 * h, 19, 32 + 8 * h), W.BLUE)
        w.part = "oar"
        p, q = c + Z * 118 + o * 16 + s * 20, Z * (HIGH + 40) + o * (208 - 22 * (k % 3)) + s * (60 if k % 2 else -50)
        bar(w, p, q, 6, 11, C)
        v = W.unit(q - p)
        w.plate(q + v * 26, W.unit(Z - v * (Z @ v)), v, (38, 8, 62), C)


def fire(w):
    """It wants to be hot all the way across and it never is."""
    n = 40
    for i in range(n):
        a = 2.39996 * i
        r = 40 + 235 * math.sqrt((i + 0.5) / n)
        o, s = ring(a)
        z0 = math.sqrt(468 ** 2 - r * r)
        H = min(HIGH - 42 - z0, 175) * (0.65 + 0.3 * math.sin(3 * i))
        for h in range(3):
            v = W.unit(Z + ring(5 * i)[0] * 0.25 * (h - 1))
            w.part = "fire"
            w.plate(Z * (z0 + 6 + H * (h + 0.5) / 3) + o * r, W.tangent_pair(v)[0], v, ((23, 30, 14)[h], 11, H / 3 * 0.94), C if h < 2 else A)
        if i % 3 == 0:
            w.part = "log"
            w.plate(Z * (z0 + 10) + o * r + s * 38, Z, W.unit(o - Z * r / z0), (17, 17, 72), B)
    for k in range(6):
        o, s = ring(math.tau * k / 6 + 0.1)
        r = 300
        z0 = math.sqrt(468 ** 2 - r * r)
        w.part = "leg"
        bar(w, Z * z0 + o * r, Z * (HIGH - 34) + o * r, 4, 24, B, W.BLUE)


def steam(w):
    for k in range(6):
        o, s = ring(1.05 * k)
        for i in range(7):
            p = Z * (HIGH + 120 + 44 * i) + o * (90 + 14 * math.sin(i + k) + 17 * (k % 3) * 2) + s * 34 * math.sin(0.9 * i + 2 * k)
            if np.linalg.norm(p) > 1130:
                continue
            w.part = "steam"
            w.plate(p, o, W.unit(Z + s * 0.6 * math.cos(0.9 * i + 2 * k)), (15 + 2 * i, 6, 41), W.BLUE if i % 2 else A)


def queue(w):
    """Bring a plate. Bring two, because of your mother."""
    for k in range(30):
        a = 0.25 * k
        z = 0.62 - 0.050 * k
        m = math.sqrt(1 - z * z)
        o, s = ring(a)
        d = o * m + Z * z
        if z > 0.55:
            continue
        f = turned(d, -s * m + Z * 0.05)
        c = d * (rise(d) + 4)
        w.part = "people"
        person(w, c, d, f, (B, A, C, B)[k % 4], (C, B, A, A)[k % 4], ((1.5, 0.5), (0.4, 1.5), (1.5, 1.5))[k % 3], (0.98, 0.7, 0.98, 0.9)[k % 4])
        w.part = "plate"
        w.plate(c + d * 66 + f * 46, W.unit(d + f * 0.4), f, (36, 5, 36), W.BLUE if k % 2 else A)
    for i, d in enumerate(W.fibonacci(170)):
        if d @ Z > 0.1:
            continue
        near = min(np.linalg.norm(d - (ring(0.25 * k)[0] * math.sqrt(1 - (0.62 - 0.05 * k) ** 2) + Z * (0.62 - 0.05 * k))) for k in range(30))
        if near < 0.24:
            continue
        if i % 3 == 0:
            w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
        elif i % 3 == 1:
            round_tree(w, d * (rise(d) + 3), d, 1.0, B if i % 2 else A)


def floor(w):
    def paint(d, i, h):
        return ("square", (B, W.BLUE, A, W.BLUE)[(i // 2 + h) % 4], False, 0)
    ground(w, rise, 28, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    cooks(w)
    rice(w)
    pan(w)
    fire(w)
    steam(w)
    queue(w)
    floor(w)
    core(w)
    air.fill(w, "pumpkin", "flags", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="spoon")
    land.first(w, "people", "hat", "oar", "whisker", "eye", "prawn", "lemon", "mussel", "rice", "plate", "steam", "steps", "handle", "pan", "bottom", "leg", "fire", "log", "trunk", "leaf", "square", "core")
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
    "whole": look(X * 760 + Z * 1000 - Y * 260, Z * 560, 106, Z),
    "in": look(Z * 850 + X * 420 + Y * 60, Z * 660 - X * 60, 106, Z),
    "prawn": look(Z * 830 - X * 60 - Y * 90, Z * 670 + ring(0.67)[0] * 246, 104, Z),
    "under": look(Z * 520 + X * 400 - Y * 260, Z * 580, 110, Z),
    "queue": look(-X * 620 + Y * 540 + Z * 120, -X * 300 + Y * 330, 106, Z),
    "far": look(-X * 860 - Y * 420 + Z * 560, Z * 330, 108, Z),
}
PARTS = {"nucleus": "Feast", "membrane": "Giantskitchen", "cytoplasm": ("Bakery", "funnel"), "sky": "Notontheboilnow"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Time", 4), ("WeaverBird", "Charge", 4), ("Corgi", "Mass", 4), ("Earwig", "Space", 4), ("Dryocopus", "Space", 4))]
HIVES = []
