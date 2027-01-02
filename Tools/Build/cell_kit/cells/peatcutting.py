"""A bog cut into bricks, and the bricks stood up in little castles for the wind to go through.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "peatcutting"
SEED = 3990
NAME = "It Took a Thousand Years to Make One"
DESCRIPTION = "They cut the bog up with a long spade and it comes out like cake. Then they stand the pieces up in little castles, thousands of them, and go home, and the wind does the rest."
ORIGIN = {
    "maker": "moss, on top of moss, on top of moss",
    "today": "a brick you can burn",
    "needs": "a dry week",
}
G0 = 456.0
H = W.frame([0.94, 0.20, 0.28], [-0.22, 0.97, 0.04])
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

TOP, STEP, WET = 556, 512, 468


def bank(d):
    """0 out on the bog, 1 on the step, 2 down in the wet."""
    a = math.atan2(d @ Z, d @ X)
    t = math.asin(max(-1.0, min(1.0, float(d @ Y)))) + 0.05 * math.sin(3 * a)
    k = math.floor((t + 1.6) / 0.42)
    q = (t + 1.6) / 0.42 - k
    if abs(t) > 1.12 or math.sin(2.0 * a + 2.3 * k) < -0.42:
        return 0
    return 2 if q < 0.40 else (1 if q < 0.56 else 0)


def rise(d):
    return (TOP + 6 * math.sin(6 * (d @ X)) * math.sin(5 * (d @ Z)), STEP, WET)[bank(d)]


def tiles():
    m = 44
    for h in range(m):
        t = math.pi * (h + 0.5) / m
        n = max(5, round(math.tau * 540 * math.sin(t) / 54))
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            yield h, i, Y * math.cos(t) + (X * math.cos(a) + Z * math.sin(a)) * math.sin(t), math.pi / m, math.tau * math.sin(t) / n


def bog(w):
    """It is mostly water, and it is all standing up."""
    for h, i, d, high, wide in tiles():
        b = bank(d)
        r = rise(d)
        u = W.unit(Y - d * (d @ Y))
        s = np.cross(d, u)
        w.part = ("moss", "step", "water")[b]
        w.plate(d * r, d, u, (wide * r * 0.95, 13, high * r * 0.95), ((A if (i + h) % 4 else B), C, W.BLUE)[b])
        for g, v, L in ((u, high, wide), (-u, high, wide), (s, wide, high), (-s, wide, high)):
            e = W.unit(d + g * v)
            k = bank(e)
            if k > b:                                             # the face, with the marks of the spade down it
                lo = rise(e)
                for j in range(k - b):
                    w.part = "face"
                    x = np.cross(d, g)
                    for z in (-1, 1):
                        w.plate(d * (r - 12 - 42 * j - 16) + g * (v * r * 0.5 - 7) + x * z * L * r * 0.24, g, d, (L * r * 0.44, 9, 37), C if (z > 0) == (j == 0) else B)


def brick(w, c, u, v, K, hue):
    w.plate(c, u, v, (15 * K, 15 * K, 42 * K), hue)


def castle(w, d, f, K, k):
    """Four of them leaning, and one on top to keep them talking."""
    s = np.cross(d, f)
    c = d * (rise(d) + 7)
    for i in range(4):
        o = f * math.cos(math.tau * i / 4 + 0.4 * k) + s * math.sin(math.tau * i / 4 + 0.4 * k)
        w.part = "castle"
        brick(w, c + o * 15 * K + d * 21 * K, o, W.unit(d - o * 0.42), K, B)
    brick(w, c + d * 49 * K, d, W.unit(f + s * math.sin(k)), K, C)


def castles(w):
    k = 0
    for i, d in enumerate(W.fibonacci(420)):
        if bank(d) or any(bank(W.unit(d + o * 0.035)) for o in (Y, -Y, W.tangent_pair(d)[0], -W.tangent_pair(d)[0])) or d @ HOME > 0.91 or any(d @ r > 0.972 for r in RICKS):
            continue
        k += 1
        if k % 5 == 0:
            w.sow(d * (rise(d) + 8), d, (W.BED, W.CLIMB, W.LEDGE)[k // 5 % 3])
        elif k % 5 < 4:
            castle(w, d, turned(d, X + Z * 0.4), 0.95 + 0.2 * math.sin(k), k)


def dry(v, away):
    """Move along until there is something to stand on."""
    d = W.unit(v)
    for _ in range(60):
        if bank(d) == 0 and bank(W.unit(d + away * 0.10)) == 0 and bank(W.unit(d - away * 0.10)) == 0:
            return d
        d = W.unit(d + away * 0.03)
    return d


HOME = dry(Y * 0.55 + X * 0.80 - Z * 0.24, Y)
RICKS = [dry(v, W.unit(np.cross(Y, v))) for v in (Y * 0.2 + Z * 0.9, -X * 0.8 + Y * 0.45, -Z * 0.8 - Y * 0.5, X * 0.3 - Y * 0.8 + Z * 0.5)]


def ricks(w):
    """That is one winter. That one there is a bad winter."""
    for k, d in enumerate(RICKS):
        x, y = W.tangent_pair(d)
        c = d * (rise(d) + 4)
        for h in range(7):
            R = 74 * math.cos(math.pi / 2 * (h / 7.6) ** 1.5)
            n = max(4, round(math.tau * R / 34))
            for i in range(n):
                a = math.tau * (i + 0.5 * (h % 2)) / n
                o = x * math.cos(a) + y * math.sin(a)
                w.part = "rick"
                w.plate(c + o * R + d * (13 + 25 * h), W.unit(o + d * 0.12 * h), W.unit(np.cross(d, o) + d * (0.45 if h % 2 else -0.45)), (18, 25, 37), B if h % 2 else C)
        w.plate(c + d * 190, d, x, (44, 9, 44), A)


def cutters(w):
    """It comes off the spade like cake."""
    done = 0
    for i, d in enumerate(W.fibonacci(300)):
        if bank(d) != 1:
            continue
        done += 1
        if done % 4:
            continue
        u = W.unit(Y - d * (d @ Y))
        s = np.cross(d, u)
        f = s if done % 8 else -s
        w.part = "people"
        person(w, d * (STEP + 6), W.unit(d + f * 0.18), f, (A, B)[done // 4 % 2], W.BLUE, (1.0, 1.3), 0.95)
        w.part = "spade"
        w.plate(d * (STEP + 45) + f * 42, u, W.unit(d - f * 0.35), (8, 8, 76), W.BLUE)
        w.plate(d * (STEP + 9) + f * 57, f, d, (22, 6, 26), A)
        for j in range(3):
            w.part = "cut"
            brick(w, d * (STEP + 13) - f * (40 + 24 * j), d, u, 0.95, B)


def home(w):
    """And that is where it all goes, up there, a bit at a time."""
    d = HOME
    f = turned(d, Z)
    s = np.cross(d, f)
    c = d * (rise(d) + 4)
    cottage(w, c, d, f, 1.6, W.BLUE, A)
    w.part = "chimney"
    w.plate(c + f * 90 + d * 80, f, d, (27, 27, 156), C)
    for i in range(7):
        w.part = "smoke"
        q = c + f * (90 + 9 * i * i * 0.6) + d * (174 + 36 * i) + s * 17 * math.sin(1.2 * i)
        w.plate(q, s, W.unit(d + f * 0.16 * i + s * 0.5 * math.cos(1.2 * i)), (15 + 4 * i, 6, 34), W.BLUE if i % 2 else A)
    m = c + s * 112 - f * 6                                       # and the donkey has done his bit
    w.part = "donkey"
    w.plate(m + d * 47, d, f, (28, 29, 72), B)
    w.plate(m + d * 73 + f * 41, W.unit(d + f * 0.6), W.unit(f + d * 0.9), (17, 19, 43), B)
    w.plate(m + d * 93 + f * 63, d, W.unit(f - d * 0.3), (18, 18, 34), W.BLUE)
    for z in (-1, 1):
        w.plate(m + d * 118 + f * 51 + s * z * 9, f, W.unit(d + s * z * 0.2), (8, 5, 34), B)
        for y in (-1, 1):
            w.plate(m + d * 16 + f * y * 27 + s * z * 9, f, d, (9, 9, 32), W.BLUE)
        w.part = "basket"
        w.plate(m + d * 51 + s * z * 28, s, f, (35, 23, 42), C)
        w.part = "donkey"


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cutters(w)
    home(w)
    ricks(w)
    castles(w)
    bog(w)
    core(w)
    air.fill(w, "parcel", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "spade", "cut", "smoke", "chimney", "basket", "donkey", "rick", "castle", "roof", "house", "face", "step", "water", "moss", "core")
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
    "whole": look(X * 760 + Y * 660 + Z * 500, Y * 0, 106, Y),
    "home": look(HOME * 800 + turned(HOME, Z) * 60 + np.cross(HOME, turned(HOME, Z)) * 380, HOME * 640, 102, HOME),
    "cut": look(dirn(0.35, 0.06) * 620, dirn(0.95, 0.02) * 520, 106, dirn(0.6, 0.05)),
    "rick": look(RICKS[0] * 760 + X * 290, RICKS[0] * 620, 102, RICKS[0]),
    "low": look(dirn(3.6, -0.30) * 640, dirn(4.2, -0.40) * 540, 106, dirn(3.9, -0.35)),
    "far": look(-X * 820 - Y * 460 + Z * 560, Y * 0, 108, Y),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Rungs", "cytoplasm": ("Millers", "even"), "sky": "Knockingoff"}
FLORA = [
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Archaeopteryx", "Space", 4), ("Colugo", "Time", 4), ("Snakefly", "Charge", 4), ("Macroglossum", "Mass", 4), ("Merops", "Mass", 4))]
HIVES = []
