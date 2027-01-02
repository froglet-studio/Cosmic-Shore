"""A game of cricket in the middle of the sea.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "halfanhourofplay"
SEED = 4277
NAME = "There Is Half an Hour of Play"
DESCRIPTION = "Once a year the tide goes out so far that a bank of sand comes up in the middle of the sea, miles from anywhere, and two teams sail out to it, put in the stumps and play. There is a tent and a tea table, all the boats are sitting on the sand, and it is always a draw because the water comes back. Fly in with the ball, past the batsman and the wicket, and then out to where it has already begun to get wet"
ORIGIN = {
    "maker": "a very low tide",
    "today": "sand, for about an hour",
    "needs": "a boat, and to keep an eye on it",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.34], [0.92, 0.22, 0.34])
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


def bank(d):
    a = math.atan2(d @ S, d @ F)
    return math.acos(max(-1.0, min(1.0, d @ UP))) - (0.74 + 0.07 * math.sin(3 * a + 0.6) + 0.04 * math.sin(5 * a))


def rise(d):
    b = bank(d)
    if b < 0:
        return R + 12 + 16 * min(1.0, -b * 2.5)
    return R + 6 + 8 * math.sin(20 * b)


def on(x, z):
    d = G(x, z)
    return d, d * (rise(d) + 3)


def G(x, z):
    return spot(math.atan2(z, x), math.hypot(x, z) / R)


def stumps(w, x):
    d, c = on(x, 0)
    f = turned(d, F)
    s = np.cross(d, f)
    w.part = "stump"
    for j in (-1, 0, 1):
        w.plate(c + s * 13 * j + d * 34, f, d, (7, 7, 66), B)
    for j in (-1, 1):
        w.plate(c + s * 7 * j + d * 71, d, s, (6, 6, 12), A)


def game(w):
    # it is always a draw
    k = 1.35
    stumps(w, 118)
    stumps(w, -118)
    d, c = on(86, -12)                                            # the one who is in
    f = turned(d, -F)
    s = np.cross(d, f)
    w.part = "bat"
    a = c + d * 52 * k + s * 30 * k
    v = W.unit(d * 0.9 + s * 0.5 - f * 0.35)
    w.plate(a + v * 60, W.unit(np.cross(v, s)), v, (27, 11, 76), C)
    w.plate(a + v * 12, np.cross(v, s), v, (9, 9, 26), B)
    for m in (-1, 1):
        w.plate(c + s * m * 13 + f * 14 + d * 20, f, d, (17, 8, 38), W.BLUE)
    person(w, c, d, W.unit(f), W.BLUE, A, (1.5, 1.2), k)
    d, c = on(-92, 14)                                            # and the one who has just let go
    f = turned(d, F)
    person(w, c, d, f, W.BLUE, B, (2.7, 0.7), k)
    d, c = on(-92, -46)
    person(w, c, d, turned(d, F), W.BLUE, A, (0.4, 0.4), k)
    d, c = on(-150, -26)
    person(w, c, d, turned(d, F), B, W.BLUE, (0.3, 0.3), k)      # he has said no to everything
    w.part = "ball"
    p = UP * (R + 128) + F * 24 - S * 8
    w.plate(p, UP, F, (22, 22, 22), C)
    for j in range(4):
        w.plate(p - F * (24 + 15 * j) + UP * 2 * j, UP, F, (6, 6, 9), W.BLUE)
    for i, (x, z) in enumerate(((158, 24), (120, 86), (60, 128), (-20, 118), (-70, -122), (30, -132), (118, -100), (-168, 92), (206, -80))):
        d, c = on(x, z)
        person(w, c, d, turned(d, F * (90 - x) - S * z), W.BLUE, B, ((1.0, 1.0), (1.4, 1.4), (0.8, 1.2))[i % 3], k)
    w.part = "pitch"
    for i in range(9):
        d, c = on(33 * (i - 4), 0)
        w.plate(c, d, turned(d, F), (58, 6, 32), W.BLUE)


def tea(w):
    c0, c = on(-30, 232)
    f = turned(c0, -S)
    s = np.cross(c0, f)
    w.part = "tent"
    for m in (-1, 1):
        for j in range(6):
            hue = B if j % 2 else W.BLUE
            w.plate(c + s * (30 * j - 75) + f * m * 26 + c0 * 116, W.unit(c0 + f * m * 0.7), s, (64, 7, 29), hue)
        for g in (-1, 1):
            stick(w, c + s * g * 88 + f * m * 48, c + s * g * 88 + f * m * 48 + c0 * 92, 8, 8, C)
    for j in range(6):
        w.plate(c + s * (30 * j - 75) - f * 50 + c0 * 46, f, c0, (29, 7, 88), B if j % 2 else W.BLUE)
    w.part = "table"
    w.plate(c + f * 8 + c0 * 42, c0, s, (34, 6, 130), W.BLUE)
    for m in (-1, 1):
        w.plate(c + f * 8 + s * m * 52 + c0 * 20, s, c0, (26, 6, 38), W.BLUE)
    for j in range(6):
        w.plate(c + f * 8 + s * (22 * j - 55) + c0 * 51, c0, f, (13, 11, 13), (C, A)[j % 2])
    for m in (-1, 1):
        person(w, c + s * m * 40 - f * 24, c0, f, A if m > 0 else B, C, (1.2, 0.5), 1.0)
    c0, c = on(-96, -236)
    f = turned(c0, S)
    s = np.cross(c0, f)
    w.part = "board"
    w.plate(c + c0 * 92, f, s, (76, 8, 118), B)
    for r in range(2):
        for j in range(3):
            w.plate(c + c0 * (108 - 32 * r) + f * 7 + s * (34 * j - 34), f, c0, (20, 5, 24), W.BLUE if (r + j) % 2 else C)
    for m in (-1, 1):
        w.plate(c + c0 * 27 + s * m * 42, f, c0, (9, 9, 54), W.BLUE)


def yacht(w, d, f, k, hue, dry):
    s = np.cross(d, f)
    u = W.unit(d + s * (0.42 if dry else 0.12))
    s = np.cross(u, f)
    c = d * (rise(d) + (18 if dry else 6))
    w.part = "yacht"
    for x in range(4):
        q = (0.75, 1.0, 0.85, 0.35)[x]
        for m in (-1, 1):
            w.plate(c + (f * (30 * x - 45) + s * m * 19 * q + u * 12) * k, W.unit(s * m - u * 0.5), W.unit(f - s * m * 0.16 * (x - 1)), (28 * k, 7 * k, 31 * k), hue)
        w.plate(c + (f * (30 * x - 45) + u * 23) * k, u, f, (36 * q * k, 6 * k, 29 * k), W.BLUE)
    w.plate(c - u * 14 * k, s, f, (24 * k, 6 * k, 46 * k), W.BLUE)
    w.part = "mast"
    stick(w, c + (f * 8 + u * 26) * k, c + (f * 8 + u * 186) * k, 7 * k, 7 * k, C)
    w.part = "sail"
    if dry:
        w.plate(c + (u * 42 - f * 32) * k, u, f, (11 * k, 12 * k, 76 * k), W.BLUE)
        return
    for r in range(4):
        t = 74 - 18 * r
        w.plate(c + (u * (54 + 34 * r) - f * t / 2) * k, W.unit(s + f * 0.15), f, (32 * k, 5 * k, t * k), hue if r % 2 else W.BLUE)
        w.plate(c + (u * (48 + 30 * r) + f * (14 + (52 - 13 * r) / 2)) * k, W.unit(s - f * 0.2), f, (28 * k, 5 * k, (52 - 13 * r) * k), W.BLUE)


def boats(w):
    made = [UP]
    for i in range(13):
        a = math.tau * (i + 0.5) / 13
        d = spot(a, 0.655 + 0.035 * math.sin(3 * a + 0.6))
        if min(d @ on(-30, 232)[0], 2) > 0.93 or d @ on(-96, -236)[0] > 0.93:
            continue
        yacht(w, d, turned(d, np.cross(UP, d) + UP * 0.5 * math.sin(i)), 1.15, (A, C)[i % 2], True)
        made.append(d)
    n = 0
    for i in range(260):
        z = 0.56 - 1.5 * (i + 0.5) / 260
        d = spot(2.399963 * i + 0.8, math.acos(z))
        if bank(d) < 0.16 or any(d @ e > 0.935 for e in made):
            continue
        made.append(d)
        n += 1
        f = turned(d, UP + 0.6 * np.cross(UP, d))
        if n % 4 == 1:
            w.part = "buoy"
            c = d * (rise(d) + 4)
            hoop(w, c + d * 16, d, f, 34, 8, 27, 9, (C,), 0.2)
            for g in range(4):
                a = math.tau * g / 4
                o = f * math.cos(a) + np.cross(d, f) * math.sin(a)
                stick(w, c + o * 24 + d * 26, c + o * 9 + d * 104, 6, 6, W.BLUE)
            w.plate(c + d * 114, d, f, (22, 22, 22), C)
        else:
            yacht(w, d, f, 1.0 + 0.2 * (n % 3), (A, B, C)[n % 3], False)


def sea(w):
    def paint(d, i, h):
        b = bank(d)
        if b < -0.03:
            return ("sand", C if b > -0.62 else W.BLUE, False, 0)
        if b < 0.07:
            return ("sand", W.BLUE, False, 0)
        v = math.sin(20 * b + 1.2 * math.sin(5 * math.atan2(d @ S, d @ F)))
        return ("sea", A if v > 0.25 else W.BLUE if v > -0.5 else B, (i + 2 * h) % 2 == 0 and b > 0.2, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    game(w)
    tea(w)
    boats(w)
    sea(w)
    core(w)
    air.fill(w, "boat", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="teapot")
    land.first(w, "ball", "bat", "stump", "hat", "man", "pitch", "table", "board", "tent", "mast", "sail", "yacht", "buoy", "sand", "sea", "core")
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
    "whole": look(F * 640 - S * 560 + UP * 960, UP * 440, 104, UP),
    "bowler": look(UP * (R + 190) - F * 300 + S * 60, UP * (R + 60) + F * 90, 104, UP),
    "bat": look(UP * (R + 150) + F * 250 - S * 130, UP * (R + 60) - F * 60, 104, UP),
    "over": look(UP * (R + 480) - F * 200 + S * 80, UP * (R + 10), 104, F),
    "boats": look(spot(0.7, 1.25) * (R + 230), spot(0.9, 0.6) * (R + 40), 104, spot(0.8, 0.9)),
    "far": look(-F * 860 + S * 560 + UP * 460, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Shattered", "membrane": "Breakers", "cytoplasm": ("Tideline", "layers"), "sky": "Inthecurl"}
FLORA = [
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Time", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Octopus", "Space", 4), ("Enhydra", "Time", 4), ("SpiderCrab", "Charge", 4), ("Penguin", "Mass", 3), ("Zalophus", "Time", 2))]
HIVES = []
