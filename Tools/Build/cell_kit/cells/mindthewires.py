"""Paper warriors as big as houses, lit up from inside, being pushed through the streets of a town at night.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindthewires"
SEED = 4185
NAME = "Mind His Sword on the Wires"
DESCRIPTION = "It takes them a whole year to make one. First they do it all in wire, every finger, and then they put a thousand light bulbs inside, and then they stick the paper on, a little piece at a time, and paint his eyebrows. He is very cross about something. He only goes out for one week, in August. Thirty people push him from underneath, and a man with a fan tells them to go left, and they tip him right over to get his sword under the telephone wires. There are drums on wheels behind, and everybody is hopping. On the last night they put him on a boat. Go down the street under his arm, and look back up at his face."
ORIGIN = {
    "maker": "a town, and a very cross warrior",
    "today": "wire, light bulbs, paper, and thirty people underneath",
    "needs": "the man with the fan to say left a bit",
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


LEAD = 0.5


def warrior(w, b, col, sash, k, lean, side):
    """he is lit from inside, and he is very cross about something"""
    p, u, f, s = seat(b, 0.0)
    f = -f                                                        # he looks back up the street
    s = -s
    v = W.unit(u + s * lean)
    x = np.cross(v, f)
    c = p + u * 34
    for i in range(5):                                            # the cart, and who is underneath it
        for m in (-1, 1):
            w.part = "cart"
            w.plate(p + u * 27 + s * (i - 2) * 38 * k + f * m * 38 * k, u, s, (68 * k, 9, 36 * k), W.BLUE if i % 2 else B)
            w.part = "feet"
            w.plate(p + u * 11 + s * (i - 2) * 38 * k + f * m * 40 * k, f, u, (14, 9, 22), A if i % 2 else C)
    for j in range(9):                                            # waves, or possibly clouds
        g = math.tau * j / 9
        o = f * math.cos(g) * 58 * k + s * math.sin(g) * 88 * k
        w.part = "wave"
        w.plate(c + o + u * 16, W.unit(W.unit(o) + u * 0.6), W.unit(np.cross(u, o)), (34 * k, 7, 46 * k), W.BLUE if j % 2 else sash)
    for h in range(5):                                            # his coat
        r = (66, 60, 52, 56, 62)[h] * k
        w.part = "coat"
        hoop(w, c + v * (32 + 29 * h) * k, v, f, r, 9, 27 * k, 8, (col, col, sash) if h != 2 else (sash,), 0.0, 0.5 * (h % 2), 1.35)
    q = c + v * 178 * k
    for m in (-1, 1):                                             # shoulders
        for h in range(3):
            w.part = "plate"
            w.plate(q + x * m * (82 + 11 * h) * k - v * (4 + 22 * h) * k, W.unit(x * m + v * (0.9 - 0.4 * h)), f, (25 * k, 8, 62 * k), sash if h % 2 else W.BLUE)
    hd = q + v * 52 * k + f * 16 * k
    for h in range(4):
        w.part = "head"
        hoop(w, hd + v * (h - 1.5) * 23 * k, v, f, (34, 42, 42, 33)[h] * k, 8, 22 * k, 8, (W.BLUE,), 0.0, 0.0 if h % 2 else 0.5)
    for m in (-1, 1):                                             # his eyebrows took a week
        e = hd + f * 46 * k + x * m * 17 * k
        w.part = "eye"
        w.plate(e + v * 7 * k, f, x, (13 * k, 6, 20 * k), A)
        w.plate(e + v * 7 * k + f * 5 - x * m * 3 * k, f, x, (8 * k, 5, 8 * k), B)
        w.plate(e + v * 23 * k + f * 3, f, W.unit(x * m + v * 0.75), (10 * k, 9, 33 * k), sash)
        w.plate(e - v * 29 * k + f * 1, f, W.unit(x * m - v * 0.5), (7 * k, 7, 28 * k), sash)
    w.part = "eye"
    w.plate(hd + f * 52 * k - v * 6 * k, f, v, (15 * k, 13, 19 * k), col)
    w.plate(hd + f * 46 * k - v * 26 * k, f, x, (13 * k, 6, 30 * k), C if col is not C else A)
    for j in range(7):                                            # and his hat, and what is on his hat
        g = math.pi * (j - 3) / 6.6
        o = v * math.cos(g) + x * math.sin(g)
        w.part = "crest"
        w.plate(hd + o * 74 * k, f, o, (19 * k, 7, 50 * k), sash if j % 2 else col)
    m = side
    a = q + x * m * 100 * k                                       # the sword arm
    d1 = W.unit(x * m * 0.9 + v * 0.5 + f * 0.4)
    d2 = W.unit(v * 1.0 - x * m * 0.25 + f * 0.35)
    for i, (z, dd) in enumerate(((22, d1), (58, d1), (22, d2), (54, d2))):
        c0 = a + (dd * z if i < 2 else d1 * 78 + dd * z) * k
        w.part = "arm"
        hoop(w, c0, dd, f, 21 * k, 5, 33 * k, 8, (col, sash) if i % 2 else (col,))
    g = a + (d1 * 78 + d2 * 84) * k
    d3 = W.unit(-x * m * 1.0 + v * 0.42 + f * 0.3)
    w.part = "sword"
    w.plate(g, d2, d3, (30 * k, 16, 30 * k), W.BLUE)
    for i in range(6):
        w.plate(g + d3 * (32 + 37 * i) * k, W.unit(np.cross(d3, f)), d3, ((19 - 2 * i) * k + 3, 5, 36 * k), A)
    a = q - x * m * 96 * k                                        # and the other hand, telling you to stop
    d1 = W.unit(-x * m * 0.8 + f * 0.9 - v * 0.2)
    for z in (22, 56):
        w.part = "arm"
        hoop(w, a + d1 * z * k, d1, v, 20 * k, 5, 33 * k, 8, (col,))
    for i in range(5):
        w.plate(a + d1 * 92 * k + x * (i - 2) * 11 * k + v * 6 * k, d1, W.unit(v + x * (i - 2) * 0.22), (10 * k, 10, 40 * k), W.BLUE)


def parade(w):
    looks = ((C, A), (A, C), (B, A), (C, B), (A, B))
    for i in range(5):
        warrior(w, LEAD + math.tau * i / 5, *looks[i], 1.12, 0.10 * (-1) ** i, (-1) ** i)
    for i in range(5):                                            # drums, and everybody hopping
        b0 = LEAD + math.tau * (i + 0.44) / 5
        p, u, f, s = seat(b0, 0.0)
        for j in range(3):
            w.part = "drum"
            hoop(w, p + u * 62 + f * (j - 1) * 66, s, u, 31, 9, 62, 7, (C, W.BLUE))
            for m in (-1, 1):
                w.part = "man"
                w.plate(p + u * 25 + f * (j - 1) * 66 + s * m * 56, s, u, (18, 12, 40), B)
                w.plate(p + u * 57 + f * (j - 1) * 66 + s * m * 58, s, u, (14, 14, 18), W.BLUE)
                w.part = "stick"
                w.plate(p + u * 76 + f * (j - 1) * 66 + s * m * 48, f, W.unit(u - s * m * 0.8), (5, 5, 38), A)
        for j in range(12):
            b = b0 + 0.21 + 0.055 * (j // 3) - (0.62 if j > 8 else 0)
            y = (j % 3 - 1) * 0.095
            q, u, f, s = seat(b, y)
            hop = 15 if (j + j // 3) % 2 else 2
            person(w, q + u * hop, u, f, (A, C, B)[j % 3], (C, A, C)[j % 3], (2.6, 0.6) if j % 2 else (0.6, 2.6), 0.66)


def street(w):
    n = 42
    for i in range(n):
        for m in (-1, 1):
            b = LEAD + math.tau * i / n
            d = at(b, m * 0.40)
            f = turned(d, -UP * m)
            s = np.cross(d, f)
            c = d * R
            H = 2 + (i * 5 + (m > 0)) % 3
            for h in range(H):
                w.part = "house"
                w.plate(c + d * (22 + 42 * h) + f * 21, f, s, (40, 8, 62), (W.BLUE, B, W.BLUE)[(i + h) % 3])
                w.part = "window"
                for q in (-1, 1):
                    w.plate(c + d * (24 + 42 * h) + f * 27 + s * q * 15, f, s, (20, 4, 18), A if (i + h + q) % 3 else C)
            w.part = "roof"
            w.plate(c + d * (42 * H + 8) + f * 12, W.unit(d + f * 0.4), s, (54, 8, 66), B)
            if i % 3 == 0:                                        # telephone poles
                e = at(b + 0.07, m * 0.295)
                g = turned(e, UP)
                for h in range(6):
                    w.part = "pole"
                    w.plate(e * (R + 22 + 42 * h), g, e, (10, 10, 40), W.BLUE)
                w.plate(e * (R + 252), e, g, (10, 8, 58), W.BLUE)
        if i % 3 == 0:
            for j in range(7):
                y = 0.295 * (j - 3) / 3.5
                d = at(LEAD + math.tau * i / n + 0.07, y)
                k = turned(d, UP)
                w.part = "wire"
                w.plate(d * (R + 252 + 34 * (y / 0.295) ** 2 - 20), d, k, (4, 4, 40), W.BLUE)
    for i in range(60):                                           # come and look
        b = LEAD + math.tau * i / 60
        m = 1 if i % 2 else -1
        d = at(b, m * 0.265)
        f = turned(d, -UP * m)
        w.part = "man"
        w.plate(d * (R + 21), f, d, (23, 15, 38), (A, B, C)[i % 3])
        w.plate(d * (R + 48), f, d, (14, 14, 14), W.BLUE)


def ground_(w):
    def paint(e, i, h):
        q = abs(lat(e))
        if q < 0.31:
            return ("road", W.BLUE, False, 0)
        return ("town", (B, W.BLUE, A, W.BLUE)[(i // 2 + h) % 4], q > 0.52 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)
    for i in range(44):
        for m in (-1, 1):
            d = at(LEAD + math.tau * i / 44, m * (0.72 + 0.17 * (i % 3)))
            f = turned(d, UP)
            s = np.cross(d, f)
            for e in (-1, 1):
                w.part = "roof"
                w.plate(d * (R + 38) + f * e * 17, W.unit(d + f * e * 0.7), s, (42, 8, 58), (B, C)[i % 2])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    parade(w)
    street(w)
    ground_(w)
    core(w)
    air.fill(w, "lantern", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="lamp")
    land.first(w, "eye", "sword", "stick", "feet", "man", "arm", "crest", "plate", "head", "wave", "coat", "drum", "cart", "window", "wire", "pole", "house", "roof", "road", "town", "core")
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
    "whole": look(at(LEAD - 0.45, 0.42, 1130), at(LEAD, 0.0, 590), 104, at(LEAD)),
    "street": look(at(LEAD - 0.50, 0.19, 590), at(LEAD, 0.0, 640), 104, at(LEAD - 0.3)),
    "face": look(at(LEAD - 0.36, 0.04, 660), at(LEAD, 0.0, 690), 104, at(LEAD - 0.1)),
    "sword": look(at(LEAD - 0.22, -0.30, 850), at(LEAD, 0.0, 700), 104, at(LEAD)),
    "drums": look(at(LEAD + 0.86, 0.10, 610), at(LEAD + 0.52, 0.0, 530), 104, at(LEAD + 0.7)),
    "far": look(at(LEAD + 1.9, -0.5, 1130), at(LEAD + 1.9, 0.0, 560), 104, at(LEAD + 1.4)),
}
PARTS = {"nucleus": "Paperlamps", "membrane": "Highstreet", "cytoplasm": ("Procession", "streams"), "sky": "Pylons"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Orthocone", "Mass", 4), ("Whale", "Space", 2), ("WeaverBird", "Time", 4), ("Pipa", "Charge", 4), ("Opabinia", "Mass", 4))]
HIVES = []
