"""Three blocks of flats being blown up one after another, the first already dust, the second with its bottom gone, the third with only the flashes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "topdoesnotknow"
SEED = 4077
NAME = "The Top Does Not Know Yet"
DESCRIPTION = "Somebody pressed a button two seconds ago. The bottom has gone, and the top has not been told."
ORIGIN = {
    "maker": "three blocks that nobody was fond of",
    "today": "a button, and three seconds",
    "needs": "everybody who ever lived in them, watching",
}
G0 = 456.0
H = W.frame([0.21, 0.93, 0.30], [0.89, 0.02, -0.46])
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


UP = Y                                                            # the street goes over the top, along S1
S1, S2 = X, Z
R = 470.0
FL = 38.0
N = 11


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def frame(t, y=0.0):
    d = at(t, y)
    f = turned(d, at(t + 0.01, y) - d)
    return d, f, np.cross(d, f)


def storey(w, c, u, f, s, h, hue, half=0):
    """One floor of it, or one side of one floor of it."""
    for x in (-2, -1, 0, 1, 2):
        if half and x * half < 0:
            continue
        for m in (-1, 1):
            w.part = "wall"
            w.plate(c + f * x * 37 + s * m * 41 + u * FL * 0.5, s, u, (35, 8, FL * 0.55), hue if (x + h) % 2 else W.BLUE)
            if (x * 3 + h + m) % 3 == 0:
                w.part = "balcony"
                w.plate(c + f * x * 37 + s * m * 54 + u * 10, s, f, (17, 5, 30), C if hue != C else A)
    for m in (-1, 1):
        if not half or m == half:
            w.part = "wall"
            w.plate(c + f * m * 94 + u * FL * 0.5, f, u, (74, 8, FL * 0.88), hue)
    w.part = "slab"
    for x in ((-1, 0, 1) if not half else (half * 0.72,)):
        w.plate(c + f * x * 62 + u * FL * 0.93, u, f, (74, 6, 58 if not half else 88), W.BLUE)


def flash(w, c, o, k):
    w.part = "flash"
    for j in range(7):
        a = turned(o, UP + S2 * 0.3)
        g = math.tau * j / 7 + k
        v = W.unit(o * 1.1 + a * math.cos(g) + np.cross(o, a) * math.sin(g))
        w.plate(c + v * 25, W.unit(np.cross(v, o)), v, (9, 5, 36), C)


def standing(w):
    """This one has only just heard."""
    d, f, s = frame(0.66)
    for h in range(N):
        storey(w, d * (R + 3 + FL * h), d, f, s, h, B)
    for h in (0, 1, 4):
        for x in (-1, 1):
            for m in (-1, 1):
                flash(w, d * (R + 3 + FL * (h + 0.5)) + f * x * 56 + s * m * 52, s * m, h + x)
    c = d * (R + 3 + FL * N)
    w.part = "aerial"                                             # and you could still get four channels
    w.plate(c + d * 34 + f * 40, f, d, (6, 6, 66), C)
    for j in range(4):
        w.plate(c + d * (36 + 9 * j) + f * 40, d, s, (5, 5, 40 - 7 * j), C)


def folding(w):
    d, f, s = frame(0.0)
    for m in (-1, 1):                                             # broken in the middle, and leaning on itself
        a = 0.20 * m
        u = W.unit(d * math.cos(a) - f * math.sin(a))
        v = np.cross(s, u) * 1.0
        v = v if v @ f > 0 else -v
        for h in range(3, N):
            c = d * (R + 3 + FL * 3 - 34) + f * m * 10 + u * FL * (h - 3)
            storey(w, c, u, v, s, h, A, m)
    for k in range(34):                                           # there used to be three more floors here
        b = 2.399963 * k
        r = 50 + 70 * ((k * 0.618) % 1.0)
        o = f * math.cos(b) * 1.15 + s * math.sin(b) * 0.85
        w.part = "rubble"
        w.plate(d * (R + 16 + 44 * ((k * 0.7549) % 1.0)) + o * r, W.unit(o + d * math.sin(k)), W.unit(d + o * math.cos(2 * k)), (26, 8, 38), (A, W.BLUE, B)[k % 3])
    u = d * (R + 3 + FL * 8) + s * 66                             # somebody forgot
    w.part = "washing"
    for j in range(5):
        w.plate(u + f * (j - 2) * 17 + s * 9 + d * (8 if j % 2 else 2), s, d, (13, 4, 25), (C, B, W.BLUE)[j % 3])


def heap(w):
    d, f, s = frame(-0.66)
    for k in range(60):
        b = 2.399963 * k
        q = math.sqrt((k + 0.5) / 60)
        o = f * math.cos(b) * 1.3 + s * math.sin(b)
        w.part = "rubble"
        w.plate(d * (R + 14 + 74 * (1 - q) ** 1.2) + o * 118 * q, W.unit(d + o * 0.7 * math.sin(2.1 * k)), W.unit(o + d * 0.4 * math.cos(3 * k)), (34, 8, 50), (C, W.BLUE, W.BLUE, B)[k % 4])
    u = W.unit(d + f * 0.34 + s * 0.12)                           # the top floor came down in one piece. It is still the top floor
    v = turned(u, f)
    storey(w, d * (R + 100), u, v, np.cross(u, v), 1, C)
    w.part = "aerial"
    w.plate(d * (R + 100) + u * 74 - v * 30, v, u, (6, 6, 66), C)


def puff(w, c, u, r, k):
    f = turned(u, S1 * math.cos(k) + S2 * math.sin(k) + UP * 0.1)
    s = np.cross(u, f)
    w.part = "dust"
    for h in range(3):
        a = math.pi * (h + 0.6) / 4.4
        n = max(4, round(math.tau * math.sin(a) * r / 44))
        for j in range(n):
            g = math.tau * (j + 0.5 * (h % 2)) / n
            e = f * math.cos(g) + s * math.sin(g)
            o = u * math.cos(a) + e * math.sin(a)
            w.plate(c + o * r, o, np.cross(u, e), (r * 0.60, 7, math.tau * math.sin(a) * r / n * 0.82), W.BLUE if (h + j + k) % 6 else B)


def dust(w):
    for t0, n, big, grow in ((-0.66, 22, 0.60, 62), (0.0, 13, 0.33, 40)):
        d, f, s = frame(t0)
        for k in range(n):
            g = math.tau * k / n
            q = big * (0.80 + 0.22 * math.sin(3.1 * k))
            e = W.unit(d + (f * math.cos(g) * 1.12 + s * math.sin(g)) * math.tan(q))
            if t0 < 0 and away(e)[0] > -0.30 and abs(away(e)[1]) < 0.28:
                continue
            puff(w, e * (R + 12), e, grow * (0.8 + 0.25 * math.sin(2.3 * k)), k)


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def crowd(w):
    for k in range(58):                                           # a long way back, and most of them have their phones up
        t = -0.95 + 1.9 * (k // 2 + 0.5) / 29
        m = 1 if k % 2 else -1
        y = m * (0.68 + 0.055 * (k // 2 % 2))
        d = at(t, y)
        f = turned(d, at(0.0, 0.0) - d)
        w.part = "person"
        person(w, d * (R + 5 + 8 * (k // 2 % 2)), d, f, (A, B, C)[k % 3], (C, A, B)[(k // 2) % 3], ((2.2, 2.2), (0.6, 2.4), (0.6, 0.6), (2.5, 2.5))[(k // 2) % 4], 0.86)
        if k % 4 < 2:
            e = at(t, m * 0.60)
            w.part = "fence"
            w.plate(e * (R + 30), turned(e, at(0, 0) - e), np.cross(e, turned(e, at(0, 0) - e)), (9, 6, 58), C)
            w.plate(e * (R + 16), turned(e, at(0, 0) - e), np.cross(e, turned(e, at(0, 0) - e)), (9, 6, 58), W.BLUE)
    d = at(0.30, 0.50)                                            # the one with the button. Her birthday
    f = turned(d, at(0.0, 0.0) - d)
    c = d * (R + 5)
    w.part = "person"
    person(w, c, d, f, C, A, (1.1, 1.1), 1.0)
    w.part = "button"
    w.plate(c + f * 44 + d * 19, d, f, (30, 32, 30), C)
    w.plate(c + f * 44 + d * 45, f, d, (6, 6, 18), W.BLUE)
    w.plate(c + f * 44 + d * 56, d, np.cross(d, f), (7, 7, 36), A)


def pigeons(w):
    for k in range(64):                                           # they all went at once
        b = 2.399963 * k
        d = W.unit(at(0.33) + (S2 * math.cos(b) + S1 * math.sin(b)) * 0.62 * math.sqrt((k + 0.5) / 64))
        f = turned(d, S2 * math.cos(b) + S1 * math.sin(b))
        s = np.cross(d, f)
        c = d * (940 + 60 * math.sin(1.9 * k))
        y = 0.7 * math.sin(1.3 * k)
        w.part = "pigeon"
        w.plate(c, d, W.unit(f + d * 0.4), (8, 8, 24), A)
        for m in (-1, 1):
            w.plate(c + s * m * 14 + d * 6 * y, W.unit(d - s * m * y), W.unit(s * m + d * y), (12, 3, 24), A if k % 3 else W.BLUE)


def town(w):
    def paint(d, i, h):
        t, y = away(d)
        if abs(y) < 0.13:
            return ("road", W.BLUE, False, 0)
        if abs(y) < 0.60 and abs(t) < 1.15:
            return ("waste", B if (i + h) % 3 == 0 else W.BLUE, False, 0)
        return ("street", (W.BLUE, B, W.BLUE, A)[(i + 2 * h) % 4], (i * 3 + h) % 5 == 0, 0)
    ground(w, lambda d: R, 40, paint)
    for k in range(60):
        z = 1 - 2 * (k + 0.5) / 60
        b = 2.399963 * k
        d = S2 * z + (UP * math.cos(b) + S1 * math.sin(b)) * math.sqrt(1 - z * z)
        t, y = away(d)
        if abs(t) < 1.25 and abs(y) < 0.92:
            continue
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 3)
        H = 48 + 14 * (k % 3)
        hue = (A, B, C, B)[k % 4]
        for m in (-1, 1):
            w.part = "house"
            w.plate(c + f * m * 33 + d * H / 2, f, s, (H, 7, 116), hue if k % 2 else W.BLUE)
            w.plate(c + s * m * 57 + d * H / 2, s, f, (H, 7, 58), hue)
            w.part = "roof"
            w.plate(c + f * m * 20 + d * (H + 14), W.unit(d + f * m * 0.7), s, (50, 7, 128), hue)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    standing(w)
    folding(w)
    heap(w)
    crowd(w)
    dust(w)
    pigeons(w)
    town(w)
    core(w)
    air.fill(w, "house", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "button", "person", "flash", "aerial", "washing", "balcony", "wall", "slab", "rubble", "pigeon", "fence", "dust", "roof", "house", "road", "waste", "street", "core")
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
    "whole": look(at(0.1, 0.62, 1130), at(0.0, 0.0, 500), 104, UP),
    "three": look(at(1.30, 0.12, 820), at(0.1, 0.0, 600), 104, at(0.7)),
    "fold": look(at(0.05, 0.62, 640), at(0.0, 0.0, 680), 104, at(0.0, 0.3)),
    "flash": look(at(0.40, 0.36, 560), at(0.66, 0.0, 620), 104, at(0.6, 0.2)),
    "button": look(at(0.42, 0.72, 600), at(0.05, 0.1, 620), 104, at(0.3, 0.5)),
    "far": look(-S1 * 860 + UP * 740 + S2 * 160, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Bells", "membrane": "Dominoes", "cytoplasm": ("Eightseconds", "layers"), "sky": "Holdstill"}
FLORA = [
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DesertRose", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heloderma", "Time", 4), ("Myrmecocystus", "Charge", 4), ("Geococcyx", "Space", 4), ("Monitor", "Mass", 4), ("Myrmeleon", "Space", 4))]
HIVES = []
