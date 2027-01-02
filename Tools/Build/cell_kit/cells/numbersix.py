"""A restaurant with one small cloud in it, which has sat down over one table.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "numbersix"
SEED = 3998
NAME = "It Is Only Raining on Number Six"
DESCRIPTION = "It is raining indoors, but only on one table. The waiter has brought them an umbrella and has said that he is very sorry, and that it does seem to like fish."
ORIGIN = {
    "maker": "a cloud that came in with some people and stayed",
    "today": "rain, on one table",
    "needs": "an umbrella, and the bill",
}
G0 = 456.0
H = W.frame([0.94, 0.31, -0.10], [-0.30, 0.95, 0.09])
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


def rise(d):
    return 467


SIX = W.unit(Z)
TABLES = sorted([W.unit(v) for v in W.fibonacci(15)], key=lambda v: -float(v @ SIX))
TABLES[0] = SIX
DIGITS = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001",
          "5": "111100111001111", "6": "111100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001111"}


def number(w, c, u, f, n, K, hue):
    """f is the way it faces."""
    r = np.cross(u, -f)                                           # to the right of whoever is reading it
    t = str(n)
    for k, ch in enumerate(t):
        x0 = (k - (len(t) - 1) / 2) * 4 * K
        for i, on in enumerate(DIGITS[ch]):
            w.plate(c + r * (x0 + (i % 3 - 1) * K) + u * (2 - i // 3) * K, f, u, (K * 0.94, 7, K * 0.94), hue if on == "1" else W.BLUE)


def table(w, d, n, k):
    x = turned(d, X * math.sin(2.1 * k) + Y * math.cos(2.1 * k) + Z * 0.1)
    y = np.cross(d, x)
    c = d * 471
    hue = (A, B, C)[k % 3] if n != 6 else B
    w.part = "leg"
    w.plate(c + d * 27, x, d, (16, 16, 54), W.BLUE)
    for i in range(10):
        a = math.tau * i / 10
        o = x * math.cos(a) + y * math.sin(a)
        w.part = "cloth"
        w.plate(c + d * 57 + o * 41, d, o, (24, 8, 46), W.BLUE)
        w.plate(c + d * 45 + o * 69, W.unit(o - d * 0.12), d, (39, 5, 30), hue if i % 2 else W.BLUE)
    for z in (-1, 1):
        w.part = "people"
        look_at = -x * z if n == 6 else turned(d, SIX - d) if k % 2 and z > 0 else -x * z
        person(w, c + x * z * 98 + d * 4, d, look_at, (C, A, B)[(k + (z > 0)) % 3] if n != 6 else C, W.BLUE, (1.4, 1.4) if z > 0 else (1.5, 0.8), 1.02)
        w.part = "chair"
        w.plate(c + x * z * 122 + d * 48, x, d, (42, 7, 88), hue)
        w.part = "plate"
        w.plate(c + d * 65 + x * z * 36, d, x, (26, 5, 26), hue)
        w.part = "food"
        w.plate(c + d * 71 + x * z * 36, d, y, (9, 8, 21), C if hue != C else A)
    w.part = "sign"
    f = W.unit(y * 1.0)
    number(w, c + d * 84, d, f, n, 8, hue)
    if n != 6:                                                    # everybody else has got a lamp
        w.part = "cord"
        bar(w, d * 640, d * 1060, 5, 4, W.BLUE)
        for i in range(8):
            a = math.tau * i / 8
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "shade"
            w.plate(d * 626 + o * 35, W.unit(o + d * 0.75), W.unit(np.cross(d, o)), (36, 6, 23), hue)
        w.part = "bulb"
        w.plate(d * 612, d, x, (19, 21, 19), C)


def tables(w):
    names = [6, 5, 7, 4, 8, 3, 9, 2, 10, 1, 11, 12, 14, 15, 16]
    for k, d in enumerate(TABLES):
        table(w, d, names[k], k)


def cloud(w):
    """It came in with a party of four, and they went, and it did not."""
    k = 0
    for cx, cy, cz, r in ((0, 0, 0, 92), (96, 24, -12, 68), (-104, -8, -8, 74), (28, 92, -14, 62), (-34, -88, -18, 64), (52, -58, 34, 58), (-46, 48, 44, 62), (165, -10, -24, 44), (-172, 24, -22, 46)):
        m = SIX * (850 + cz) + X * cx + Y * cy
        n = round(r * r / 150)
        for v in W.fibonacci(n):
            k += 1
            q = m + v * r
            if any(np.linalg.norm(q - (SIX * (850 + c2) + X * a2 + Y * b2)) < r2 * 0.92 for a2, b2, c2, r2 in ((0, 0, 0, 92), (96, 24, -12, 68), (-104, -8, -8, 74), (28, 92, -14, 62), (-34, -88, -18, 64), (52, -58, 34, 58), (-46, 48, 44, 62)) if (a2, b2) != (cx, cy)):
                continue
            w.part = "cloud"
            w.plate(q, v, W.tangent_pair(v)[0], (31, 11, 31), A if v @ SIX < -0.35 else W.BLUE)
    w.part = "bolt"
    p = SIX * 742 + X * 128 - Y * 30
    for i in range(5):
        v = W.unit(-SIX + X * (0.75 if i % 2 else -0.75))
        w.plate(p + v * 21, Y, v, (15 - 2 * i, 9, 46), C)
        p = p + v * 43


def rain(w):
    for i in range(110):
        r = 175 * math.sqrt((i + 0.5) / 110)
        a = 2.39996 * i
        o = X * math.cos(a) + Y * math.sin(a)
        top = 705 if r < 96 else 735
        z = (705 + 48 * ((i * 7) % 3)) if r < 96 else 520 + 75 * ((i * 7) % 4)
        w.part = "rain"
        w.plate(SIX * z + o * r, o, SIX, (6, 5, 37), A if i % 3 else W.BLUE)


def umbrella(w):
    """The waiter is very sorry. He says that it does seem to like the fish."""
    d = W.unit(SIX * 470 + Y * 118 - X * 40)
    f = turned(d, SIX - d)
    c = d * 471
    w.part = "people"
    person(w, c, d, f, W.BLUE, A, (2.3, 0.5), 1.2)
    top = SIX * 668 + Y * 12
    w.part = "stick"
    bar(w, c + d * 112 + f * 22, top, 3, 7, C)
    for i in range(10):
        a = math.tau * i / 10
        o = X * math.cos(a) + Y * math.sin(a)
        for h in range(2):
            w.part = "umbrella"
            w.plate(top + o * (32 + 47 * h) - SIX * (4 + 25 * h), W.unit(SIX + o * (0.35 + 0.5 * h)), W.unit(o - SIX * (0.35 + 0.5 * h)), ((22, 48)[h], 6, 47), B if i % 2 else W.BLUE)


def puddle(w):
    for i in range(12):
        a = math.tau * i / 12
        o = X * math.cos(a) + Y * math.sin(a)
        d = W.unit(SIX * 470 + o * (168 + 17 * math.sin(3 * a)))
        w.part = "puddle"
        w.plate(d * 477, d, turned(d, np.cross(d, SIX)), (62, 6, 84), A)
    for k, a in enumerate((0.8, 2.9, 4.6)):                       # there is somebody doing the floor, and it is not getting any drier
        o = X * math.cos(a) + Y * math.sin(a)
        d = W.unit(SIX * 470 + o * 250)
        f = turned(d, SIX - d)
        w.part = "people"
        person(w, d * 471, W.unit(d + f * 0.2), f, (A, W.BLUE, C)[k], B, (1.2, 1.2), 1.05)
        w.part = "mop"
        bar(w, d * 555 + f * 34, d * 480 + f * 78, 3, 6, C)
        w.plate(d * 480 + f * 84, d, f, (31, 13, 27), W.BLUE)


def waiters(w):
    for i, d in enumerate(W.fibonacci(46)):
        if max(float(d @ t) for t in TABLES) > 0.925 or d @ SIX > 0.78:
            continue
        f = turned(d, SIX * 0.6 + X * math.sin(i) + Y * math.cos(i))
        if i % 2:
            w.sow(d * 474, d, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])
            continue
        w.part = "people"
        person(w, d * 471, d, f, (B, C, A)[i // 2 % 3], W.BLUE, (0.4, 2.2), 1.0)
        w.part = "tray"
        g = np.cross(d, f)
        w.plate(d * 576 + g * 24 + f * 22, d, f, (47, 6, 47), C if i // 2 % 3 != 1 else B)
        for j in range(3):
            w.plate(d * 590 + g * (10 + 14 * j) + f * (12 + 9 * j), f, d, (9, 9, 21), W.BLUE)
    for i, d in enumerate(W.fibonacci(60)):
        if i % 3 == 0 and max(float(d @ t) for t in TABLES) < 0.93:
            w.sow(d * 474, d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])


def tiles(w):
    def paint(d, i, h):
        return ("tile", (B if h % 4 else C) if (i + h) % 2 else W.BLUE, False, 0)
    ground(w, rise, 28, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    umbrella(w)
    tables(w)
    cloud(w)
    rain(w)
    puddle(w)
    waiters(w)
    tiles(w)
    core(w)
    air.fill(w, "chair", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cloud")
    land.first(w, "people", "food", "plate", "stick", "sign", "bulb", "bolt", "mop", "tray", "leg", "cloth", "chair", "umbrella", "shade", "cord", "cloud", "rain", "puddle", "tile", "core")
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
    "whole": look(Z * 900 + X * 620 - Y * 520, Z * 620, 104, Z),
    "six": look(Z * 590 - Y * 330 + X * 130, Z * 580, 102, Z),
    "up": look(Z * 540 - X * 160 - Y * 60, Z * 820, 110, Y),
    "cloud": look(Z * 840 + X * 480 + Y * 160, Z * 800, 102, Z),
    "room": look(TABLES[4] * 640 + turned(TABLES[4], Z) * 260, TABLES[4] * 540, 106, TABLES[4]),
    "far": look(-X * 780 + Y * 560 - Z * 480, Z * 100, 108, Z),
}
PARTS = {"nucleus": "Feast", "membrane": "Rainclouds", "cytoplasm": ("Burr", "even"), "sky": "Twittwoisfour"}
FLORA = [
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Birch", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Archaeopteryx", "Space", 4), ("Chlamydoselachus", "Time", 4), ("Anteater", "Mass", 4), ("Quetzalcoatlus", "Charge", 2), ("Nyctosaurus", "Mass", 4))]
HIVES = []
