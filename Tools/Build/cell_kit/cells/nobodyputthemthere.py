"""A thin island made of nothing but sand, in the middle of the sea, with wild horses on it and wrecks all the way round.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodyputthemthere"
SEED = 4196
NAME = "Three Hundred and Fifty Ships Have Found It by Accident"
DESCRIPTION = "It is twenty six miles long and you can throw a stone across it. It is the shape of a smile, and it is only sand, and it moves a little bit to the east every year. It does not show up in fog, and there is always fog. So there is a ring of ships all round it, with their ribs sticking out. The horses came off one of those. They swam. Nobody has ever combed them, and they have hair down to their knees, and they dig for water with their feet. One person lives there, who counts them, and who has got one tree, which has been growing since nineteen sixty and is as high as your waist. Gallop along the top of the island with them, go in through the side of a ship, and come out over the surf."
ORIGIN = {
    "maker": "sand, fog, and other people's bad luck",
    "today": "a very small island that will not keep still",
    "needs": "one more tree",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.03, 0.39])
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
S1, S2 = X, Z
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def stick(w, p, q, a, b, t, k=0.97):
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else S1
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


LONG = 1.75                                                       # half of twenty six miles


def off(b):
    return (b + math.pi) % math.tau - math.pi


def bearing(e):
    return math.atan2(e @ np.cross(UP, at(0.0)), e @ at(0.0))


def mid(b):
    """it is the shape of a smile"""
    return -0.16 + 0.17 * b * b / 2


def sand(e):
    b, y = off(bearing(e)), lat(e)
    if abs(b) > LONG + 0.12:
        return 0.0
    t = max(0.0, 1 - (b / (LONG + 0.05)) ** 2)
    k = abs(y - mid(b)) / (0.05 + 0.23 * math.sqrt(t))
    if k > 1:
        return 0.0
    h = (24 + 70 * t) * (1 - k * k)
    return h + 15 * t * math.sin(9 * b + 11 * y) * (1 - k)


def swell(e):
    q = 0.0
    b, y = off(bearing(e)), lat(e)
    return 15 * math.sin(16 * y + 1.6 * math.sin(3 * b)) + 6 * math.sin(7 * b)


def rise(e):
    z = sand(e)
    return R - 8 + (16 + z if z > 0 else swell(e))


def horse(w, p, u, f, k, n):
    """nobody has ever combed them"""
    s = np.cross(u, f)
    g = 0.9 * n
    p = p + u * k * (5 + 5 * math.sin(g))
    w.part = "horse"
    for i, r in enumerate((15, 17, 15)):
        hoop(w, p + (u * 58 + f * (i - 1) * 25) * k, f, u, r * k, 6, 24 * k, 7 * k, (C,), 0.0, 0.5 * (i % 2))
    stick(w, p + (u * 66 + f * 38) * k, p + (u * 96 + f * 64) * k, 17 * k, 14 * k, C)
    stick(w, p + (u * 104 + f * 62) * k, p + (u * 88 + f * 96) * k, 14 * k, 13 * k, C)
    for m in (-1, 1):
        w.plate(p + (u * 115 + f * 62 + s * m * 6) * k, f, u, (5 * k, 5 * k, 12 * k), C)
        a = 0.75 * math.sin(g + 0.5 * m)
        b = 0.75 * math.sin(g + 2.2 + 0.5 * m)
        for x, t in ((32, a), (-32, b)):
            v = W.unit(-u + f * t)
            q = p + (u * 45 + f * x + s * m * 10) * k
            stick(w, q, q + v * 24 * k, 10 * k, 9 * k, C)
            stick(w, q + v * 25 * k, q + v * 25 * k + W.unit(-u + f * (t - 0.6)) * 22 * k, 7 * k, 7 * k, W.BLUE)
    w.part = "mane"
    for i in range(4):
        w.plate(p + (u * (78 + 10 * i) + f * (36 + 8 * i)) * k + u * 10 * k - f * 9 * k, W.unit(u - f), W.unit(-f * 0.9 - u * 0.2 + s * 0.3 * (-1) ** i), (13 * k, 5 * k, 24 * k), W.BLUE)
    for i in range(2):
        w.plate(p + (u * (60 - 9 * i) - f * (52 + 20 * i)) * k, u, W.unit(-f - u * 0.4), (12 * k, 7 * k, 21 * k), W.BLUE)


def herd(w):
    for n in range(17):                                           # along the top
        b = -0.95 + 0.115 * n + 0.02 * math.sin(3 * n)
        y = mid(b) + 0.055 * math.sin(2.4 * n)
        e = at(b, y)
        f = turned(e, at(b + 0.05, mid(b + 0.05)) - e)
        horse(w, e * (rise(e) + 7), e, f, 0.86 + 0.16 * (n % 3 == 0), n)
    for n, b in enumerate((1.25, 1.33)):                          # digging for a drink
        e = at(b, mid(b) + 0.03 * (-1) ** n)
        horse(w, e * (rise(e) + 7), e, turned(e, at(1.29, mid(1.29) + 0.1 * (0.5 - n)) - e), 0.8, 1)


def house(w):
    b = -1.22
    e = at(b, mid(b))
    f = turned(e, at(0.0, 0.0))
    s = np.cross(e, f)
    c = e * (rise(e) + 4)
    for h in range(2):
        for m in (-1, 1):
            w.part = "house"
            w.plate(c + s * m * 42 + e * (22 + 40 * h), s, f, (38, 8, 92), B)
            w.plate(c + f * m * 48 + e * (22 + 40 * h) + s * 20, f, e, (36, 8, 38), B)
            w.plate(c + f * m * 48 + e * (22 + 40 * h) - s * 20, f, e, (36, 8, 38), W.BLUE if h else B)
    for m in (-1, 1):
        w.part = "roof"
        w.plate(c + e * 108 + s * m * 27, W.unit(e + s * m * 0.8), f, (68, 8, 112), C)
    d = at(b + 0.17, mid(b + 0.17))
    c = d * (rise(d) + 5)                                         # it is doing very well
    w.part = "tree"
    w.plate(c + d * 12, f, d, (7, 7, 24), B)
    for h in range(2):
        hoop(w, c + d * (30 + 15 * h), d, f, 13 - 6 * h, 6 - h, 17, 5, (A,), 0.6)
    q = at(b + 0.17, mid(b + 0.17) + 0.075)
    person(w, q * (rise(q) + 6), q, turned(q, d - q), A, W.BLUE, (0.6, 1.5), 0.78)


def wreck(w, p, u, f, n):
    """with its ribs sticking out"""
    s = np.cross(u, f)
    u = W.unit(u + s * 0.32 * math.sin(2.2 * n) + f * 0.22 * math.cos(1.7 * n))
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    long = 9 + n % 3
    c = p - u * 6
    for i in range(long):
        x = (i - (long - 1) / 2) / (long / 2)
        k = math.sqrt(max(0.08, 1 - x ** 2 * 0.9))
        o = c + f * x * long * 14 + u * 22 * x * x
        w.part = "keel"
        w.plate(o, u, f, (15, 13, 26), B)
        for m in (-1, 1):
            tall = 4 if (i * 3 + n + m) % 4 else 2
            last = o + s * m * 9 * k
            for h in range(1, tall):
                g = 0.62 * h
                q = o + s * m * 62 * k * math.sin(min(1.5, g * 1.05)) + u * 58 * (1 - math.cos(min(2.0, g * 1.0)))
                w.part = "rib"
                stick(w, last, q, 11, 11, B, 0.92)
                if m > 0 and i < long - 1 and h < 3 and (i + n) % 5:
                    w.part = "plank"
                    w.plate((last + q) / 2 + s * m * 9 + f * 14, W.unit(np.cross(f, q - last)), f, (np.linalg.norm(q - last) * 0.80, 5, 26), W.BLUE if h % 2 else B)
                last = q
    w.part = "mast"
    v = W.unit(u + f * 0.35 * math.cos(n) + s * 0.2)
    for h in range(4 + n % 3):
        w.plate(c + u * 14 + v * (24 + 37 * h), s, v, (11, 11, 35), W.BLUE)
    w.plate(c + u * 14 + v * 128, v, W.unit(np.cross(v, f)), (9, 9, 92), W.BLUE)


def ships(w):
    n = 0
    for m in (-1, 1):
        for i in range(8):
            b = -1.72 + 0.49 * i + 0.1 * m
            t = math.sqrt(max(0.0, 1 - (b / (LONG + 0.05)) ** 2))
            y = mid(b) + m * (0.05 + 0.23 * t + 0.115)
            e = at(b, y)
            n += 1
            wreck(w, e * (R + 6), e, turned(e, at(b + 0.1, y) - e + 0.8 * (at(b, mid(b)) - e) * (-1) ** n), n)


def surf(w):
    for m in (-1, 1):
        for j in range(2):
            for i in range(64):
                b = -LONG - 0.02 + (2 * LONG + 0.04) * (i + 0.5) / 64
                t = math.sqrt(max(0.0, 1 - (b / (LONG + 0.05)) ** 2))
                y = mid(b) + m * (0.05 + 0.23 * t + 0.02 + 0.05 * j + 0.009 * math.sin(5 * b + 2 * j))
                e = at(b, y)
                o = turned(e, at(b, mid(b)) - e)
                f = np.cross(e, o)
                for k in range(2):
                    g = 0.8 + 0.9 * k
                    z = e * math.sin(g) - o * math.cos(g)
                    w.part = "surf"
                    w.plate(e * (R + 5) + z * 13, z, f, (13, 5, 27), W.BLUE if j == 0 or k else A)


def country(w):
    def paint(e, i, h):
        if sand(e) > 0:
            return ("sand", W.BLUE if (i + h) % 2 else C, (i + 2 * h) % 3 == 0, 0)
        return ("sea", A if swell(e) > 2 else B if swell(e) < -9 else W.BLUE, (i + 2 * h) % 9 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    herd(w)
    house(w)
    ships(w)
    surf(w)
    country(w)
    core(w)
    air.fill(w, "palm", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="shell")
    land.first(w, "man", "tree", "horse", "mane", "rib", "plank", "mast", "keel", "roof", "house", "surf", "sand", "sea", "core")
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
    "whole": look(at(-0.35, 0.75, 1080), at(0.0, 0.0, 540), 104, at(0.0)),
    "gallop": look(at(1.02, mid(1.02) + 0.06, 610), at(0.5, mid(0.5), 590), 104, at(0.8)),
    "ribs": look(at(-0.30, mid(-0.3) - 0.62, 560), at(-0.62, mid(-0.62) - 0.36, 520), 104, at(-0.5, -0.4)),
    "house": look(at(-0.80, mid(-0.8) - 0.13, 640), at(-1.2, mid(-1.2), 590), 104, at(-1.0)),
    "side": look(at(0.0, -0.95, 700), at(0.0, -0.1, 560), 104, at(0.0, -0.4)),
    "far": look(at(2.3, 0.7, 1130), at(1.4, 0.1, 540), 104, at(1.8)),
}
PARTS = {"nucleus": "Palms", "membrane": "Treasuremap", "cytoplasm": ("Gallop", "layers"), "sky": "Moonroad"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hapalochlaena", "Time", 4), ("EagleRay", "Space", 2), ("HorseshoeCrab", "Mass", 4), ("AngelShark", "Charge", 4), ("Torpedo", "Time", 4))]
HIVES = []
