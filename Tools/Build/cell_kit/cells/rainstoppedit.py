"""Thirteen people in white standing very far apart on a round green, and everybody else asleep in a chair.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "rainstoppedit"
SEED = 4248
NAME = "Nothing Has Happened for an Hour and It Is Very Exciting"
DESCRIPTION = "Thirteen people in white standing very far apart on a round green, and everybody else asleep in a chair. It has been going on since Thursday. Somebody runs a long way and throws a small red ball, and somebody else decides not to do anything about it. There is a lady who keeps the numbers. There is a very good tea. One cloud is coming over the church, and they are all pretending not to look at it."
ORIGIN = {
    "maker": "a village, on the only flat bit",
    "today": "white trousers, and cucumber",
    "needs": "five days with nothing in them",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.30, 0.10, 0.95])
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


def G(x, z):
    return spot(math.atan2(z, x), math.hypot(x, z) / R)


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 2 + 18 * math.sin(5 * d @ F + 4 * d @ S) * min(1.0, max(0.0, (q - 1.15) / 0.3))


def wicket(w, x, m):
    d = G(x, 0)
    f = turned(d, F * m)
    s = np.cross(d, f)
    w.part = "stump"
    for j in (-1, 0, 1):
        w.plate(d * (R + 48) + s * 17 * j, f, d, (9, 9, 88), C)
    for j in (-1, 1):
        w.plate(d * (R + 97) + s * 9 * j, d, s, (8, 7, 17), W.BLUE)


def middle(w):
    for m in (-1, 1):
        wicket(w, m * 132, -m)
    def white(x, z, look_, arms, k, hat=None, sw=0.0):
        d = G(x, z)
        f = turned(d, look_)
        person(w, d * (R + 6), d, f, W.BLUE, hat if hat is not None else W.BLUE, arms, k)
        return d, f, np.cross(d, f)
    d, f, s = white(104, 30, -F, (1.1, 1.2), 1.55, B)             # he has decided not to
    c = d * (R + 6)
    w.part = "bat"
    stick(w, c + f * 38 + d * 86 - s * 12, c + f * 44 + d * 62 - s * 22, 8, 8, W.BLUE)
    w.plate(c + f * 50 + d * 34 - s * 30, f, W.unit(d + s * 0.25), (25, 10, 58), C)
    w.part = "pad"
    for m in (-1, 1):
        w.plate(c + s * m * 13 + f * 13 + d * 32, f, d, (19, 9, 52), A)
    d, f, s = white(-150, -38, F, (3.0, 1.6), 1.5, A)             # and somebody has run a long way
    w.part = "ball"
    a, b = G(-120, -26), G(92, 14)
    for j in range(8):
        g = j / 7
        p = G(-120 + 212 * g, -26 + 40 * g)
        y = 172 - 190 * g + 80 * g * g + (0 if g < 0.8 else 90 * (g - 0.8))
        if j == 5:
            for q in range(3):
                e = (UP, F, S)[q]
                w.plate(p * (R + y), e, turned(e, F + S), (31, 31, 31) if q == 0 else (22, 34, 22), C)
        elif j < 5:
            w.plate(p * (R + y), W.unit(p + F * 0.6), F, (7 + j, 6, 17), C)
    white(196, 6, -F, (1.4, 1.4), 1.25, A)
    white(-118, 40, F, (0.5, 0.5), 1.3, B)
    d, f, s = white(-176, 34, F, (0.4, 0.4), 1.35, W.BLUE)        # a long white coat, and six stones in the pocket
    w.part = "coat"
    w.plate(d * (R + 48), f, d, (46, 34, 78), W.BLUE)
    d, f, s = white(118, -170, S, (0.4, 0.4), 1.35, W.BLUE)
    w.part = "coat"
    w.plate(d * (R + 48), f, d, (46, 34, 78), W.BLUE)
    for i, (x, z) in enumerate(((220, 62), (90, 150), (-60, 235), (-235, 180), (-290, -80), (-120, -250), (110, -285), (290, -150), (300, 170))):
        white(x, z, -F * x - S * z, (0.5, 0.5) if i % 3 else (1.3, 1.3), 1.05, (A, B)[i % 2])


def rope(w):
    n = 56
    for j in range(n):
        a = math.tau * j / n
        d = spot(a, 0.80)
        w.part = "rope"
        w.plate(d * (R + 10), d, turned(d, -F * math.sin(a) + S * math.cos(a)), (15, 13, math.tau * R * math.sin(0.80) / n * 0.93), C)
    for i in range(44):                                           # everybody else
        a = math.tau * (i + 0.4) / 44
        if 0.30 < a < 1.0 or 3.4 < a < 3.75:
            continue
        d = spot(a, 0.93 + 0.05 * (i % 2))
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 4)
        w.part = "chair"
        v = W.unit(-f + d * 0.95)
        w.plate(c + d * 34 - f * 18, np.cross(v, s), v, (34, 6, 62), (C, A, B)[i % 3])
        w.plate(c + d * 13 + f * 14, W.unit(d + f * 0.2), f, (34, 6, 32), (C, A, B)[i % 3])
        w.part = "asleep"
        w.plate(c + d * 42 - f * 3, np.cross(v, s), v, (25, 14, 34), W.BLUE)
        w.plate(c + d * 66 - f * 25, np.cross(v, s), v, (17, 16, 17), W.BLUE)
        w.plate(c + d * 72 - f * 16, W.unit(f + d * 0.4), W.unit(d - f * 0.4), (27, 6, 25), W.BLUE if i % 3 else C)


def pavilion(w):
    d = spot(0.65, 1.02)
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (R + 4)
    w.part = "pavilion"
    for x in range(5):
        for h in range(2):
            w.plate(c + s * (x - 2) * 52 - f * 40 + d * (34 + 62 * h), f, d, (49, 9, 58), W.BLUE if h or x != 2 else B)
        for m in (0, 1):
            w.plate(c + s * (x - 2) * 52 + f * (22 - 46 * m) + d * (138 + 24 * m), W.unit(d + f * 0.6), s, (54, 9, 50), A if x % 2 else W.BLUE)
    for x in range(6):
        w.plate(c + s * (x - 2.5) * 52 + f * 40 + d * 62, f, d, (9, 9, 118), W.BLUE)
    for m in (-1, 1):
        w.plate(c + s * m * 130 + d * 62, s, d, (76, 9, 118), W.BLUE)
    w.part = "clock"
    w.plate(c - f * 10 + d * 192, f, d, (50, 40, 50), W.BLUE)
    hoop(w, c + f * 14 + d * 192, f, d, 18, 8, 10, 6, (C,), 0.0)
    for m in (-1, 1):
        w.plate(c - f * 10 + s * m * 15 + d * 230, W.unit(d + s * m * 1.1), f, (40, 8, 50), A)
    d = spot(3.58, 1.0)                                           # the lady who keeps the numbers
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (R + 4)
    w.part = "score"
    for x in range(4):
        for h in range(3):
            w.plate(c + s * (x - 1.5) * 42 + d * (62 + 42 * h), f, d, (39, 10, 39), B)
            if (x + h) % 2:
                w.plate(c + s * (x - 1.5) * 42 + d * (62 + 42 * h) + f * 9, f, d, (17, 6, 24), C)
    for m in (-1, 1):
        w.plate(c + s * m * 62 + d * 21, f, d, (11, 11, 42), B)
    person(w, c + f * 34, d, f, A, B, (2.6, 0.4), 0.85)


def cloud(w):
    # they are all pretending
    c0 = W.unit(-F * 0.62 + UP * 0.78 - S * 0.35) * 830
    d = W.unit(c0)
    f = turned(d, UP)
    s = np.cross(d, f)
    for i, (x, z, y, r) in enumerate(((0, 0, 0, 92), (-20, 112, -8, 70), (10, -118, -6, 76), (-60, 52, 42, 66), (-40, -60, 46, 70), (0, 200, -22, 44), (0, -204, -20, 48))):
        c = c0 + f * x + s * z + d * y
        w.part = "cloud"
        for h in range(4):
            b = -0.5 + 0.55 * h
            hoop(w, c + d * r * math.sin(b), d, f, r * math.cos(b) + 3, max(6, round(math.tau * r * math.cos(b) / 58)), r * 0.52, 12, (B, B, W.BLUE), math.tan(b) if abs(b) < 1.2 else 3.0, 0.4 * h)
    for i in range(44):
        a = 2.399963 * i
        g = math.sqrt((i + 0.5) / 44)
        p = c0 + s * 215 * g * math.cos(a) + f * 100 * g * math.sin(a) - d * (110 + 34 * (i % 5))
        w.part = "rain"
        w.plate(p, f, d, (6, 6, 40), A)


def village(w):
    n = 0
    for i in range(70):
        z = 0.36 - 1.32 * (i + 0.5) / 70
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        q = math.acos(z)
        if q < 1.24:
            continue
        f = turned(d, UP + F * 0.3 * math.sin(i))
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        n += 1
        if n == 3:                                                # that is where it is coming over
            w.part = "church"
            for h in range(4):
                for m in (-1, 1):
                    w.plate(c + s * m * 26 + d * (24 + 47 * h), s, d, (52, 9, 45), W.BLUE)
                    w.plate(c + f * m * 27 + d * (24 + 47 * h), f, d, (44, 9, 45), W.BLUE)
            for h in range(4):
                hoop(w, c + d * (204 + 34 * h), d, f, 27 - 7 * h, 6, 36, 7, (B,), 0.2)
        elif n % 3 == 0:
            w.part = "house"
            for m in (-1, 1):
                w.plate(c + s * m * 34 + d * 30, s, f, (58, 8, 72), W.BLUE)
                w.plate(c + f * m * 38 + d * 30, f, s, (58, 8, 60), W.BLUE)
                w.part = "roof"
                w.plate(c + s * m * 20 + d * 74, W.unit(d + s * m * 0.95), f, (54, 9, 86), C)
                w.part = "house"
        else:
            w.part = "tree"
            w.plate(c + d * 34, f, d, (14, 14, 64), B)
            hoop(w, c + d * 84, d, f, 36, 8, 38, 14, (B, W.BLUE), 0.1, 0.3 * n)
            hoop(w, c + d * 112, d, f, 21, 6, 32, 14, (B,), 0.8)


def grass(w):
    def paint(d, i, h):
        x, z = d @ F, d @ S
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 0.80:
            if abs(z) < 0.085 and abs(x) < 0.36:
                return ("pitch", C, False, 0)
            return ("green", A if math.floor(x * 9.5) % 2 else W.BLUE, False, 0)
        return ("grass", C if (i + 2 * h) % 5 == 0 else W.BLUE, (i + 2 * h) % 2 == 0 and q > 1.15, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    middle(w)
    rope(w)
    pavilion(w)
    cloud(w)
    village(w)
    grass(w)
    core(w)
    air.fill(w, "chair", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "man", "bat", "ball", "pad", "stump", "coat", "clock", "asleep", "chair", "rope", "score", "pavilion", "church", "rain", "cloud", "roof", "house", "tree", "pitch", "green", "grass", "core")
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
    "whole": look(F * 700 + S * 520 + UP * 860, UP * 540, 104, UP),
    "bowler": look(G(-330, -70) * (R + 190), G(110, 20) * (R + 50), 104, UP),
    "bat": look(G(240, 80) * (R + 130), G(-150, -30) * (R + 70), 104, UP),
    "above": look(UP * 1070 + F * 40, UP * 480, 104, F),
    "cloud": look(F * 420 + UP * 660 + S * 120, -F * 420 + UP * 640 - S * 200, 104, UP),
    "far": look(S * 960 + UP * 380 - F * 200, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Showers", "membrane": "Chairstack", "cytoplasm": ("Lawn", "clumps"), "sky": "Foothills"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raphus", "Mass", 4), ("Drongo", "Time", 4), ("Macrotermes", "Space", 4), ("Panda", "Charge", 2), ("Archaeopteryx", "Mass", 4))]
HIVES = []
