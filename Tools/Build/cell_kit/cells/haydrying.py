"""Hay hung to dry on long wooden racks and on poles that look like a crowd of shaggy people in a field.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "haydrying"
SEED = 3984
NAME = "Good Evening, Everyone"
DESCRIPTION = "The hay is hung on poles to dry, and after dark there are two hundred shaggy people standing in the field, all facing the road."
ORIGIN = {
    "maker": "grass, and a pole for each heap of it",
    "today": "a field with two hundred people in it who are not",
    "needs": "you not to count them twice",
}
G0 = 456.0
H = W.frame([0.93, -0.30, 0.20], [0.31, 0.95, 0.02])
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

def road(d):
    """How far off the road you are."""
    return d @ Y - 0.10 * math.sin(3 * math.atan2(d @ Z, d @ X) + 0.6)


def rise(d):
    q = min(1.0, abs(road(d)) / 0.22)
    return 466 + q * q * (18 + 9 * math.sin(6 * (d @ X) + 1) * math.sin(5 * (d @ Z)))


def on_road(a):
    b = 0.10 * math.sin(3 * a + 0.6)
    for _ in range(3):
        d = (X * math.cos(a) + Z * math.sin(a)) * math.sqrt(1 - b * b) + Y * b
        b -= road(d)
    return W.unit((X * math.cos(a) + Z * math.sin(a)) * math.sqrt(max(0, 1 - b * b)) + Y * b)


RACKS = ((0.7, 0.56), (2.6, -0.58), (4.4, 0.60), (5.5, -0.56))


def racked(d):
    return any(d @ dirn(q, t) > 0.955 for q, t in RACKS)


def heap(w, d, f, K, k):
    """There is a pole up the middle of it. There is only a pole up the middle of it."""
    s = np.cross(d, f)
    sway = 0.10 * math.sin(2.3 * k)
    u = W.unit(d + s * sway + f * 0.07)
    c = d * (rise(d) + 6)
    w.part = "pole"
    w.plate(c + u * 14 * K, f, u, (9 * K, 9 * K, 30 * K), A)
    w.plate(c + u * 178 * K, f, u, (7 * K, 7 * K, 26 * K), A)
    for h, (z, r, L, tilt) in enumerate(((42, 34, 44, 0.42), (76, 29, 42, 0.46), (106, 22, 36, 0.50))):
        n = 7
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e = f * math.cos(a) + s * math.sin(a)
            v = W.unit(u - e * tilt)
            w.part = "hay"
            w.plate(c + u * (z + 5 * math.sin(5 * i + k)) * K + e * r * K, np.cross(v, np.cross(e, u)), v, (math.tau * r / n * K * 0.98, 13 * K, L * K), W.BLUE if (i * 3 + h + k) % 11 == 0 else C)
    m = c + u * 139 * K + f * 7 * K
    w.part = "head"
    for i in range(5):
        a = math.tau * (i + 0.5) / 5
        e = f * math.cos(a) + s * math.sin(a)
        w.plate(m + e * 13 * K, W.unit(e + u * 0.35), u, (17 * K, 11 * K, 31 * K), C)
    for z in (-1, 1):                                             # those are only where it was tied
        w.part = "arm"
        for j in range(2):
            v = W.unit(s * z - u * (0.45 + 0.55 * j))
            w.plate(c + u * (113 - 19 * j) * K + s * z * (32 + 23 * j) * K + f * 9 * K, f, v, (17 * K, 12 * K, 29 * K), C if j else B)


def heaps(w):
    k = 0
    for i, d in enumerate(W.fibonacci(170)):
        if abs(road(d)) < 0.17 or racked(d) or d @ HOUSE > 0.90:
            continue
        k += 1
        if k % 6 == 0:
            w.sow(d * (rise(d) + 8), d, (W.BED, W.CLIMB, W.LEDGE)[k // 6 % 3])
            continue
        a = math.atan2(d @ Z, d @ X)
        f = turned(d, on_road(a) - d)
        if k % 17 == 3:                                           # that one is looking at you
            f = -f
        heap(w, d, f, 0.80 + 0.22 * abs(math.sin(1.9 * k)), k)


HOUSE = dirn(1.65, 0.62)


def racks(w):
    """The long sort. It has a roof on, for the hay, which is more than some people have."""
    for q, t in RACKS:
        d = dirn(q, t)
        f = turned(d, on_road(q) - d)
        s = np.cross(d, f)
        for i in range(7):
            o = W.unit(d * 470 + s * (-198 + 66 * i))
            c = d * (rise(d) - 6 - 0.0009 * (-198 + 66 * i) ** 2) + s * (-198 + 66 * i)
            w.part = "post"
            w.plate(c + d * 84, s, d, (22, 13, 170), A)
            for z in (-1, 1):
                w.part = "shingle"
                w.plate(c + d * 187 + f * z * 23, W.unit(d + f * z * 0.75), s, (56, 8, 64), B if i % 2 else A)
            if i < 6:
                for h in range(4):
                    w.part = "hung"
                    if (i * 5 + h * 3 + round(q * 10)) % 13:
                        w.plate(c + s * 33 + d * (44 + 36 * h) + f * 5 * math.sin(3 * i + h), W.unit(f + d * 0.22), s, (35, 21, 45), C if (i + h) % 7 else W.BLUE)


def walker(w):
    """He is not running. He is just walking the way you do when you would rather not run."""
    for a, hue, arms in ((1.10, B, (0.4, 1.6)), (3.9, A, (1.2, 0.3))):
        d = on_road(a)
        f = turned(d, on_road(a + 0.05) - d)
        s = np.cross(d, f)
        c = d * (rise(d) + 6)
        w.part = "people"
        person(w, c, W.unit(d + f * 0.22), f, hue, C, arms, 1.25)
        m = c + s * 34 + f * 34 + d * 62
        w.part = "lamp"
        for i in range(4):
            e = f * math.cos(math.tau * i / 4) + s * math.sin(math.tau * i / 4)
            w.plate(m + e * 12, e, d, (17, 5, 28), W.BLUE)
        w.plate(m + d * 22, d, f, (27, 8, 27), C)


def cart(w):
    d = on_road(5.2)
    f = turned(d, on_road(5.26) - d)
    s = np.cross(d, f)
    c = d * (rise(d) + 5)
    for z in (-1, 1):
        for i in range(12):
            o = f * math.cos(math.tau * i / 12) + d * math.sin(math.tau * i / 12)
            w.part = "wheel"
            w.plate(c + s * z * 56 + d * 50 + o * 40, o, s, (12, 10, 20), B if i % 2 else W.BLUE)
    for i in range(4):
        w.part = "cart"
        w.plate(c + d * 74 + f * (-66 + 44 * i), d, s, (41, 11, 88), A)
    for h in range(4):
        for i in range(4 - h // 2):
            for z in (-1, 1):
                w.part = "load"
                w.plate(c + d * (97 + 27 * h) + f * (-60 + 40 * i + 20 * (h // 2)) + s * z * (27 - 5 * h), W.unit(d + s * z * (0.2 + 0.2 * h)), f, (43 - 5 * h, 21, 37), C)
    w.part = "people"
    person(w, c + d * 210 - f * 10, d, f, B, A, (0.5, 0.5), 0.95)
    for z in (-1, 1):
        w.part = "shaft"
        bar(w, c + d * 70 + s * z * 26 + f * 90, c + d * 66 + s * z * 22 + f * 190, 2, 8, A)


def house(w):
    d = HOUSE
    f = turned(d, on_road(1.65) - d)
    w.part = "house"
    cottage(w, d * (rise(d) + 4), d, f, 1.9, B, A)
    s = np.cross(d, f)
    for i in range(5):
        p = W.unit(d * 470 + f * 150 + s * (-110 + 55 * i))
        w.part = "fence"
        w.plate(p * (rise(p) + 24), f, p, (12, 7, 46), W.BLUE)
        w.plate(p * (rise(p) + 32) + s * 26, f, s, (9, 6, 44), A)


def field(w):
    def paint(d, i, h):
        q = abs(road(d))
        if q < 0.12:
            return ("road", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("stubble", (B if int(q * 13) % 2 else W.BLUE), False, 0)
    ground(w, rise, 32, paint, Y)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    walker(w)
    cart(w)
    racks(w)
    heaps(w)
    house(w)
    field(w)
    core(w)
    air.fill(w, "broom", "fence", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "lamp", "head", "arm", "pole", "hay", "wheel", "shaft", "cart", "load", "post", "shingle", "hung", "fence", "roof", "house", "road", "stubble", "core")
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
    "whole": look(Y * 780 + X * 640 - Z * 520, Y * 0, 106, Y),
    "road": look(on_road(0.75) * 600, on_road(1.25) * 540, 106, on_road(1.0)),
    "among": look(dirn(3.3, 0.42) * 640, dirn(3.9, 0.50) * 560, 106, dirn(3.5, 0.46)),
    "rack": look(dirn(0.7, 0.10) * 720, dirn(0.7, 0.56) * 560, 104, dirn(0.7, 0.4)),
    "cart": look(on_road(5.2) * 760 + Y * 260, on_road(5.25) * 540, 102, on_road(5.2)),
    "far": look(-X * 900 - Y * 460 + Z * 400, Y * 0, 108, Y),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Watchers", "cytoplasm": ("Threshing", "layers"), "sky": "Storyontopofstory"}
FLORA = [
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoleCricket", "Charge", 4), ("Dynastes", "Time", 4), ("SwordBill", "Space", 4), ("Mantid", "Mass", 4), ("Shieldbug", "Charge", 4))]
HIVES = []
