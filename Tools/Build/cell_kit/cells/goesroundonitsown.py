"""A roundabout cut out of the ice of a frozen lake, going round very slowly, with people on it having a picnic.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "goesroundonitsown"
SEED = 4186
NAME = "There Is a Whole Lake Under This"
DESCRIPTION = "You cut a circle in the ice with a saw. It has to be a very good circle. Then somebody puts a little boat engine in at the edge, and pushes, and nothing happens for quite a long time, and then the whole thing starts to go round. It is as wide as a football pitch and as thick as a bed is long. They have put a sofa on it, and a fire in a barrel, and a sauna. One lot of people cut another circle in the middle of theirs and it went round the other way. Underneath there are fish who cannot make it out at all. Skim round with it over the ice, and then go down through the crack and look up."
ORIGIN = {
    "maker": "a frozen lake, and a saw",
    "today": "a very good circle, and a little boat engine",
    "needs": "another sofa",
}
G0 = 456.0
H = W.frame([0.21, 0.95, 0.24], [0.93, 0.03, 0.36])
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


ICE = R + 176.0
INNER, OUTER, SHORE = 0.205, 0.50, 0.90
TURN = 0.35


def ice(w):
    """as thick as a bed is long, in rings, and two of the rings are loose"""
    r = 0.028
    rows = [(0.035, 0.07), (0.103, 0.066), (0.168, 0.062), (0.248, 0.064), (0.315, 0.064), (0.382, 0.064), (0.449, 0.064),
            (0.556, 0.066), (0.625, 0.066), (0.694, 0.066), (0.763, 0.066), (0.832, 0.066)]
    for k, (r, wide) in enumerate(rows):
        n = max(4, round(math.tau * math.sin(r) * ICE / 58))
        loose = 0 if r < INNER else 1 if r < OUTER else 2
        for j in range(n):
            a = math.tau * (j + 0.5 * (k % 2)) / n + (TURN, -TURN, 0)[loose]
            d = spot(a, r)
            if loose == 2 and 0.05 < a < 0.42 and k in (8, 9):    # somebody has been fishing here
                continue
            t = W.unit(np.cross(UP, d)) if r > 0.02 else F
            w.part = ("disc", "ring", "sheet")[loose]
            w.plate(d * ICE, d, t, (wide * ICE * 0.96, 13, math.tau * math.sin(r) * ICE / n * 0.96), (A, W.BLUE, W.BLUE)[loose] if (j + k) % 5 else (W.BLUE, A, A)[loose])
    for r, m in ((INNER, 0), (OUTER, 1)):                         # the cut, all the way down
        n = round(math.tau * math.sin(r) * ICE / 46)
        for j in range(n):
            a = math.tau * j / n
            d = spot(a, r - 0.012)
            o = W.unit(d - UP * (d @ UP))
            w.part = "cut"
            w.plate(d * (ICE - 25), o, W.unit(np.cross(UP, o)), (33, 6, 43), C if j % 2 else A)


def on(a, r, loose):
    return spot(a + (TURN, -TURN, 0)[loose], r)


def body(w, d, f, col, sit=False, k=0.8):
    c = d * (ICE + 8)
    s = np.cross(d, f)
    w.part = "man"
    if sit:
        w.plate(c + d * 34 * k + f * 14 * k, d, f, (25 * k, 12 * k, 34 * k), W.BLUE)
        w.plate(c + d * 18 * k + f * 30 * k, f, d, (24 * k, 11 * k, 30 * k), W.BLUE)
        w.plate(c + d * 56 * k, f, d, (28 * k, 18 * k, 34 * k), col)
        w.plate(c + d * 82 * k, f, d, (17 * k, 17 * k, 18 * k), W.BLUE)
        return
    person(w, c, d, f, col, C if col is not C else A, (0.6, 0.6), k * 0.95)


def picnic(w):
    d = on(0.4, 0.09, 0)                                          # the sofa
    f = turned(d, on(3.4, 0.1, 0) - d)
    s = np.cross(d, f)
    c = d * (ICE + 8)
    w.part = "sofa"
    w.plate(c + d * 17, d, s, (46, 26, 112), C)
    w.plate(c + d * 41 - f * 25, W.unit(f + d * 0.2), s, (52, 13, 112), C)
    for m in (-1, 1):
        w.plate(c + d * 31 + s * m * 63, s, f, (44, 14, 50), C)
        q = W.unit(d * ICE + s * m * 27)
        body(w, q, f, (A, B)[m > 0], True, 0.62)
    d = on(3.5, 0.10, 0)                                          # a fire in a barrel
    w.part = "barrel"
    for h in range(2):
        hoop(w, d * (ICE + 22 + 27 * h), d, F, 23, 7, 25, 6, (B,))
    w.part = "fire"
    for j in range(6):
        g = math.tau * j / 6
        o = turned(d, F) * math.cos(g) + np.cross(d, turned(d, F)) * math.sin(g)
        w.plate(d * (ICE + 78 + 9 * (j % 2)) + o * 11, o, W.unit(d + o * 0.25), (13, 6, 44), C if j % 2 else A)
    for a in (2.6, 4.4, 5.4):
        d = on(a, 0.15, 0)
        body(w, d, turned(d, UP), (A, B, C)[int(a) % 3])
    d = on(2.1, 0.36, 1)                                          # and a sauna
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (ICE + 8)
    for h in range(3):
        for m in (-1, 1):
            w.part = "sauna"
            w.plate(c + d * (15 + 27 * h) + s * m * 46, s, f, (25, 11, 94), B)
            if h or m > 0:
                w.plate(c + d * (15 + 27 * h) + f * m * 46, f, s, (25, 11, 84), B)
    for m in (-1, 1):
        w.plate(c + d * 103 + s * m * 27, W.unit(d + s * m * 0.7), f, (66, 9, 112), C)
    for h in range(4):
        w.part = "smoke"
        w.plate(c + d * (142 + 31 * h) + s * (22 + 7 * h) + f * 8 * (-1) ** h, d, W.unit(s + f), (24 + 7 * h, 20, 24 + 7 * h), W.BLUE)
    for i, a in enumerate((0.5, 1.2, 3.1, 3.7, 4.3, 5.0, 5.7)):
        d = on(a, 0.30 + 0.09 * (i % 3), 1)
        body(w, d, turned(d, on(a - 0.4, 0.35, 1) - d), (C, A, B)[i % 3])
    d = on(4.65, 0.46, 1)                                         # the little boat engine
    o = turned(d, d - UP)
    c = d * (ICE + 6)
    w.part = "engine"
    w.plate(c + d * 40 + o * 12, d, o, (32, 34, 44), C)
    w.plate(c + d * 6 + o * 32, o, d, (15, 12, 66), W.BLUE)
    for j in range(4):
        g = math.tau * j / 4 + 0.4
        t = np.cross(d, o)
        v = d * math.cos(g) + t * math.sin(g)
        w.plate(c - d * 34 + o * 38 + v * 17, W.unit(t + v * 0.1), v, (13, 5, 29), A)


def under(w):
    for k in range(26):                                           # fish, who cannot make it out at all
        a = 2.4 * k
        r = 0.12 + 0.028 * k
        d = spot(a, r)
        f = turned(d, spot(a + 0.5, r) - d)
        s = np.cross(d, f)
        c = d * (R + 78 + 34 * math.sin(1.7 * k))
        w.part = "fish"
        col = (C, B, C)[k % 3]
        for i in range(4):
            q = (12, 21, 17, 8)[i]
            for m in (-1, 1):
                w.plate(c + f * (1.5 - i) * 21 + s * m * q * 0.33, s, f, (q * 1.8, 6, 20), col if i % 2 else W.BLUE)
        w.plate(c - f * 49, s, W.unit(f), (33, 5, 17), col)
    for k in range(34):                                           # weed
        d = spot(1.13 * k * 2.1, 0.15 + 0.02 * k)
        f = turned(d, UP)
        for h in range(3):
            w.part = "weed"
            v = W.unit(d + f * 0.35 * (-1) ** (h + k))
            w.plate(d * (R + 14 + 33 * h) + f * 5 * (-1) ** h, f, v, (12, 5, 35), A)


def shore(w):
    SEEN.clear()
    for k in range(420):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        q = math.acos(max(-1, min(1, z)))
        if q < SHORE + 0.13 or any(d @ e > math.cos(0.20) for e in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        for h in range(4):
            r = 38 - 9 * h
            for j in range(5):
                g = math.tau * (j + 0.5 * h) / 5
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "fir"
                w.plate(d * (R + hgt(q) + 27 + 33 * h) + o * r, W.unit(o + d * 0.75), W.unit(np.cross(d, o)), (37, 7, r * 1.2), (B, A, B)[n % 3])

    def paint(d, i, h):
        q = math.acos(max(-1, min(1, d @ UP)))
        if q < SHORE - 0.07:
            return ("bed", (B, W.BLUE, B, C)[(i // 2 + h) % 4], False, 0)
        return ("snow", W.BLUE if (i + h) % 4 else B, q > 1.25 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 8 + hgt(math.acos(max(-1, min(1, d @ UP)))), 48, paint)


def hgt(q):
    """the bank comes up to the ice, and then goes down the other side"""
    x = max(0.0, min(1.0, (q - SHORE + 0.10) / 0.13))
    y = max(0.0, min(1.0, (q - SHORE - 0.10) / 0.60))
    return 182 * x * x * (3 - 2 * x) * (1 - y * y * (3 - 2 * y))


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    picnic(w)
    ice(w)
    under(w)
    shore(w)
    core(w)
    air.fill(w, "sledge", "fence", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="cup")
    land.first(w, "man", "engine", "fire", "barrel", "sofa", "smoke", "sauna", "fish", "cut", "disc", "ring", "sheet", "weed", "fir", "bed", "snow", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 960, UP * 600, 104, UP),
    "round": look(spot(2.9, 0.44) * (ICE + 92), spot(0.4, 0.05) * (ICE + 34), 104, UP),
    "above": look(UP * 1120 + F * 90, UP * 560, 104, S),
    "under": look(spot(1.2, 0.42) * (R + 66), spot(4.4, 0.20) * (R + 128), 104, UP),
    "hole": look(spot(0.24, 0.80) * (ICE + 150), spot(0.24, 0.64) * (R + 90), 104, spot(0.24, 0.3)),
    "far": look(-F * 900 - S * 300 + UP * 640, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Swings", "membrane": "Biggestsnowman", "cytoplasm": ("Rink", "layers"), "sky": "Whatisleft"}
FLORA = [
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Time", 2), ("Waterscorpion", "Mass", 4), ("Saiga", "Space", 4), ("Jacana", "Charge", 4), ("Beaver", "Time", 2))]
HIVES = []
