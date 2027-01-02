"""A mountain covered in fat white monsters, which are trees that have been snowed on sideways.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "dressedassomebody"
SEED = 4200
NAME = "They Were Trees on Tuesday"
DESCRIPTION = "The wind comes in over the sea with a lot of very cold wet in it, and goes up the mountain, and everything it touches it sticks to. It sticks on the side that the wind comes from. So all of them are growing noses. By January there is not any tree to be seen, there are only fat white people, thousands of them, leaning into the wind with their arms down, and they have got no faces but you can tell which way they are looking. At night somebody turns coloured lamps on them. A cable car goes over the top and nobody inside it speaks. In March their hats fall off, and then their heads, and there is a fir tree, rather embarrassed. Ski down between them, and do not ask any of them the way."
ORIGIN = {
    "maker": "fir trees, and a very cold wet wind",
    "today": "everything that the wind touched, it stuck to",
    "needs": "somebody who will say which way it is",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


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


def rise(d):
    r = math.acos(max(-1.0, min(1.0, d @ UP)))
    a = math.atan2(d @ S, d @ F)
    return R - 6 + 176 * math.exp(-(r / 0.62) ** 2) * (1 + 0.16 * math.cos(3 * a + 1)) + 20 * math.sin(3 * r + 2 * a)


def wind(d):
    return turned(d, F + UP * 0.05 if abs(d @ F) < 0.97 else S)


def lamp(d):
    """at night somebody turns coloured lamps on them"""
    a = (math.atan2(d @ S, d @ F) + 1.1 * math.acos(max(-1.0, min(1.0, d @ UP)))) % math.tau
    return (A, B, C)[int(a / (math.tau / 3)) % 3]


def monster(w, d, k, n):
    f = wind(d)
    s = np.cross(d, f)
    u = W.unit(d + f * (0.16 + 0.10 * math.sin(n)) + s * 0.10 * math.sin(2.3 * n))
    c = d * (rise(d) - 4)
    col = lamp(d)
    w.part = "monster"
    rows = ((38, 24), (42, 62), (35, 99), (28, 132), (25, 162), (15, 186))
    for h, (r, y) in enumerate(rows[:6 if n % 4 else 5]):
        hoop(w, c + u * y * k + f * 3 * h * k, u, f, r * k * (1 + 0.07 * math.sin(3 * h + n)), max(5, round(r / 5.2)), 37 * k, 11, (W.BLUE, col, col) if h < 3 else (col, W.BLUE, col), (0.15, -0.05, -0.30, -0.1, -0.35, -0.9)[h], 0.5 * (h % 2))
    w.plate(c + u * (200 if n % 4 else 180) * k + f * 14 * k, W.unit(u + f * 0.2), f, (22 * k, 9, 22 * k), W.BLUE)
    for i in range(3):                                            # all of them are growing noses
        w.plate(c + u * (156 - 7 * i) * k + f * (42 + 19 * i) * k, s, W.unit(f - u * 0.35 * i), ((17 - 4 * i) * k, (17 - 4 * i) * k, 19 * k), col)
    for m in (-1, 1):                                             # with their arms down
        for i in range(3):
            w.plate(c + u * (112 - 25 * i) * k + s * m * (44 + 5 * i) * k + f * 6 * i * k, W.unit(s * m + u * 0.3), W.unit(-u + s * m * 0.25), (22 * k, 13 * k, 25 * k), W.BLUE if i == 2 else col)
    if n % 3 == 0:
        for i in range(3):                                        # and a beard
            w.plate(c + u * (98 - 21 * i) * k + f * (45 + 4 * i) * k, f, u, ((22 - 5 * i) * k, 9, 20 * k), W.BLUE)


def march(w, d):
    """a fir tree, rather embarrassed"""
    f = wind(d)
    c = d * (rise(d) - 2)
    w.part = "fir"
    w.plate(c + d * 14, f, d, (12, 12, 32), B)
    for h in range(5):
        hoop(w, c + d * (42 + 31 * h), d, f, 40 - 7 * h, 8 - h, 34, 7, (A,), 0.6, 0.5 * (h % 2))
    w.part = "monster"
    e = W.unit(c + f * 88)
    hoop(w, e * (rise(e) + 20), W.unit(e + f), f, 25, 7, 34, 11, (W.BLUE,), 0.2)


def crowd(w):
    PUT.clear()
    n = 0
    for k in range(3000):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(d @ F) < 0.13 and d @ UP > -0.5 or any(d @ q > math.cos(0.262) for q in PUT):
            continue
        PUT.append(d)
        n += 1
        if d @ UP < -0.72:
            march(w, d)
        else:
            monster(w, d, 0.82 + 0.40 * ((n * 0.618) % 1.0) ** 2, n)


PUT = []


def cars(w):
    """nobody inside it speaks"""
    def line(b):
        return (UP * math.cos(b) + S * math.sin(b)) * (R + 420 - 105 * b * b)
    for z in (-1, 1):
        for i in range(56):
            b = -1.75 + 3.5 * (i + 0.5) / 56
            p, q = line(b - 0.031), line(b + 0.031)
            w.part = "rope"
            w.plate((p + q) / 2 + F * z * 34, F, W.unit(q - p), (6, 6, np.linalg.norm(q - p) * 0.95), W.BLUE)
    for b, z in ((-1.25, 1), (-0.52, -1), (0.16, 1), (0.86, -1), (1.45, 1)):
        c = line(b) + F * z * 34
        d = W.unit(line(b))
        t = np.cross(F, d)
        w.part = "car"
        w.plate(c - d * 26, F, d, (8, 8, 44), W.BLUE)
        for m in (-1, 1):
            w.plate(c - d * 88 + F * m * 28, F, t, (28, 7, 84), C)
            w.plate(c - d * 55 + F * m * 28, F, t, (9, 7, 84), C)
            w.plate(c - d * 82 + t * m * 44, t, F, (66, 7, 48), C)
        w.plate(c - d * 48, d, t, (56, 8, 88), B)
        w.plate(c - d * 106, d, t, (56, 8, 88), B)
        for i in range(3):
            w.plate(c - d * 84 + t * (i - 1) * 24, F, d, (13, 13, 30), W.BLUE)
            w.plate(c - d * 62 + t * (i - 1) * 24, F, d, (11, 11, 11), A)
    for b in (-1.75, -0.9, 0.5, 1.2, 1.75):
        d = W.unit(line(b))
        t = np.cross(F, d)
        top = np.linalg.norm(line(b)) + 6
        low = rise(d)
        m = max(2, round((top - low) / 58))
        for h in range(m):
            for z in (-1, 1):
                w.part = "pylon"
                w.plate(d * (low + (top - low) * (h + 0.5) / m) + F * z * (22 - 10 * (h + 0.5) / m) , W.unit(F + d * 0.01), d, (13, 13, (top - low) / m * 0.95), B)
        w.plate(d * (top + 10), d, F, (17, 9, 88), B)


def skiers(w):
    """and do not ask any of them the way"""
    for i in range(18):
        r = 0.22 + 0.075 * i
        a = 1.9 + 0.30 * math.sin(1.3 * i) + (math.pi if i % 2 else 0.0)
        d = spot(a, r)
        if d @ UP < -0.4:
            continue
        f = turned(d, -UP + 0.5 * math.cos(1.3 * i) * np.cross(d, UP))
        s = np.cross(d, f)
        c = d * (rise(d) + 10)
        person(w, c, d, f, (C, A, B)[i % 3], (A, B, C)[i % 3], (0.9, 0.9), 0.56)
        for m in (-1, 1):
            w.part = "man"
            w.plate(c + s * m * 9 - d * 3, d, f, (7, 4, 62), W.BLUE)


def country(w):
    def paint(d, i, h):
        return ("snow", W.BLUE if (i // 2 + h) % 4 else lamp(d), (i + 2 * h) % 4 == 0, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    crowd(w)
    cars(w)
    skiers(w)
    country(w)
    core(w)
    air.fill(w, "flake", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "man", "rope", "car", "pylon", "fir", "monster", "snow", "core")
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
    "whole": look(F * 820 + S * 460 + UP * 780, UP * 460, 104, UP),
    "faces": look(spot(0.35, 0.62) * 740, spot(0.9, 0.42) * 690, 104, UP),
    "run": look(spot(1.75, 0.42) * 700, spot(1.95, 0.95) * 600, 104, UP),
    "car": look(UP * 850 - S * 120 + F * 190, UP * 800 + S * 90, 104, UP),
    "low": look(spot(3.6, 1.15) * 560, spot(3.1, 0.7) * 640, 104, UP),
    "far": look(-F * 960 - S * 420 + UP * 420, UP * 180, 104, UP),
}
PARTS = {"nucleus": "Snowpeople", "membrane": "Skimountain", "cytoplasm": ("Snowmen", "streams"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OakSprig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Mass", 2), ("Dynastes", "Charge", 4), ("Stag", "Time", 2), ("Rootvole", "Time", 3), ("Nyctosaurus", "Space", 4))]
HIVES = []
