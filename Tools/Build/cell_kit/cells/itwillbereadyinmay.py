"""A long room full of towers as tall as a house, and all of them are made of soap.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itwillbereadyinmay"
SEED = 4322
NAME = "It Will Be Ready in May"
DESCRIPTION = "They boil it for eight days in a pot as big as a room, and then they pour it out over the whole floor upstairs, and four men in socks walk across it with a rake and cut it into squares. Then comes the clever part. One man builds it up, round and round, one piece on two pieces with a gap between, until he is standing on a box and it is over his head. It has to dry for a year. Nobody runs in here. There are forty thousand in that one. Fly between the towers, up the inside of one where the light comes through all the gaps, and low over the wet floor behind the men in socks"
ORIGIN = {
    "maker": "a man on a box",
    "today": "oil, eight days of boiling, and a year of waiting",
    "needs": "somebody in very clean socks",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 6


def wet(d):
    x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
    return x > 210 and x < 660 and abs(z) < 300


def tower(w, d, f, r, rows, hue, k, cut=0.0):
    # one piece on two pieces, with a gap between
    s = np.cross(d, f)
    c = d * (R + 10)
    n = max(7, int(math.tau * r / 31))
    for h in range(rows):
        q = r * (1 - 0.52 * (h / 17) ** 1.7)
        m = n if q > 0.70 * r else max(6, int(n * 0.72))
        for i in range(m):
            a = math.tau * (i + 0.5 * (h % 2)) / m
            if cut and abs(math.atan2(math.sin(a), math.cos(a))) < cut:
                continue
            o = f * math.cos(a) + s * math.sin(a)
            w.part = "soap"
            w.plate(c + d * (9 + 19 * h) + o * q, d, np.cross(d, o), (27, 15.5, math.tau * q / m * 0.62), hue if h % 6 else W.BLUE)


def towers(w):
    made = []
    d = W.unit(UP - F * 0.10)
    tower(w, d, turned(d, -F), 118, 20, C, 0, 0.42)
    made.append((d, 0.27))
    k = 0
    for i in range(900):
        d = spot(2.399963 * i, math.acos(1 - 1.92 * (i + 0.5) / 900))
        r = (52, 40, 62, 46)[k % 4]
        if wet(d) or wet(W.unit(d - F * 0.12)) or any(math.acos(max(-1.0, min(1.0, float(d @ e)))) < g + r / R + 0.225 for e, g in made):
            continue
        made.append((d, r / R))
        k += 1
        if k % 9 == 4:
            making(w, d, r)
            continue
        tower(w, d, turned(d, UP), r * 1.12, 14 + 3 * (k % 2) if r > 41 else 12, (C, B, C, A)[k % 4], k)


def making(w, d, r):
    # until he is standing on a box and it is over his head
    f = turned(d, UP + F * 0.3)
    s = np.cross(d, f)
    tower(w, d, f, r * 0.8, 6, C, 0)
    c = d * (R + 10) - f * (r * 0.8 + 34)
    w.part = "box"
    w.plate(c + d * 15, d, s, (34, 29, 40), B)
    person(w, c + d * 31, W.unit(d + f * 0.10), f, W.BLUE, A, (1.7, 1.9), 0.86)
    w.part = "soap"
    w.plate(c + d * 100 + f * 34, d, s, (13, 13, 25), C)
    w.part = "barrow"
    b = d * (R + 10) + s * (r + 30)
    w.plate(b + d * 20, d, f, (30, 7, 52), B)
    for h in range(2):
        for g in range(3 - h):
            w.plate(b + d * (31 + 15 * h) + f * (17 * g - 17 + 8 * h), d, s, (13, 12, 25), C)


def floor(w):
    # four men in socks walk across it with a rake
    m, n = 15, 18
    for i in range(m):
        for j in range(n):
            x, z = 224 + 29.5 * i, 33.0 * (j - (n - 1) / 2)
            d, f, s = axes(x, z)
            lift = 10
            if i > 9:                                             # not cut yet
                if i % 2 or j % 2:
                    continue
                d, f, s = axes(x + 14, z + 16)
                w.part = "slab"
                w.plate(at(x + 14, z + 16, lift), d, f, (62 * math.cos(z / 520), 11, 56), C)
            else:
                w.part = "square"
                w.plate(at(x, z, lift), d, f, (28 * math.cos(z / 520), 11, 25), C)
    for i in range(4):
        x, z = 236 + 62 * i, -190 + 122 * i
        d, f, s = axes(x + 40, z)
        c = at(x + 40, z, 17)
        person(w, c, W.unit(d - s * 0.15), -s, (A, B)[i % 2], W.BLUE, (0.9, 1.2), 0.98)
        w.part = "rake"
        a, b = c + d * 64 - s * 26, c + s * 62 + d * 6
        w.plate((a + b) / 2, f, W.unit(b - a), (6, 6, float(np.linalg.norm(b - a))), B)
        w.plate(b, d, f, (9, 9, 62), B)
        for g in range(4):
            w.plate(b + f * (17 * g - 25) - d * 1 + s * 9, f, s, (5, 5, 12), W.BLUE)
    d, f, s = axes(770, 0)                                        # in a pot as big as a room
    c = d * (R + 10)
    w.part = "pot"
    for h in range(4):
        hoop(w, c + d * (26 + 40 * h), d, f, 128 + 9 * h, 11, 38, 20, (B, W.BLUE) if h % 2 else (B,), -0.08)
    w.part = "boil"
    for r in range(4):
        n = 5 + 7 * r
        for i in range(n):
            a = math.tau * i / n
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(c + d * (150 + 7 * math.sin(3 * i + r)) + o * (14 + 32 * r), W.unit(d + o * 0.2 * math.sin(i)), np.cross(d, o), (27, 9, 25), A)
    w.part = "steam"
    for i in range(26):
        a = 2.399963 * i
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(c + d * (185 + 12 * i) + o * (20 + 17 * math.sqrt(i)), W.unit(d + o * math.sin(i)), np.cross(d, o), (22 + i, 11, 24 + i), W.BLUE)
    for g in (-1, 1):
        q = at(770, 210 * g, 10)
        d, f, s = axes(770, 210 * g)
        w.part = "box"
        for h in range(4):
            w.plate(q + d * (14 + 28 * h), d, f, (66 - 9 * h, 26, 66 - 9 * h), W.BLUE)
        person(w, q + d * 112, d, -s * g, A, C, (1.2, 1.5), 0.95)
        w.part = "rake"
        a, b = q + d * 175 - s * g * 20, q + d * 142 - s * g * 118
        w.plate((a + b) / 2, f, W.unit(b - a), (8, 8, float(np.linalg.norm(b - a))), B)


def arches(w):
    # a long room
    for i in range(-3, 4):
        x = 172 * i - 86
        w.part = "arch"
        for j in range(15):
            a = -0.10 + (math.pi + 0.20) * (j + 0.5) / 15
            d, f, s = axes(x, 0)
            o = s * math.cos(a) + d * math.sin(a) * 0.92
            v = W.unit(s * math.cos(a) * 0.92 + d * math.sin(a))
            w.plate(d * (R + 40) + o * 500, v, W.unit(np.cross(f, v)), (38, 15, 104), B if j % 2 else W.BLUE)


def room_(w):
    def paint(d, i, h):
        return ("tile", A if (i + h) % 2 else W.BLUE, (i + 2 * h) % 4 == 1 and not wet(d) and d @ UP < 0.4, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    floor(w)
    towers(w)
    arches(w)
    room_(w)
    core(w)
    land.first(w, "hat", "head", "arm", "man", "rake", "box", "barrow", "soap", "square", "slab", "boil", "steam", "pot", "arch", "tile", "core")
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
    "whole": look(-F * 640 + S * 420 + UP * 700, UP * 480, 104, UP),
    "between": look(at(-420, 40, 170), at(-60, 0, 170), 104, UP),
    "inside": look(at(-52, 6, 60), at(-46, 0, 420), 104, F),
    "wet": look(at(130, 230, 190), at(430, -40, 20), 104, UP),
    "pot": look(at(500, 90, 270), at(770, 0, 160), 104, UP),
    "far": look(F * 960 + S * 420 + UP * 520, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Bismuth", "membrane": "Flats", "cytoplasm": ("Bathtime", "even"), "sky": "Nave"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Quetzal", "Mass", 4), ("Peafowl", "Charge", 4), ("Cassida", "Mass", 3), ("Casuarius", "Time", 2), ("Pseudobiceros", "Space", 4))]
HIVES = []
