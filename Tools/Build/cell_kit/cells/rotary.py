"""A snow train with one enormous spinning wheel on the front, throwing the drift clean over the wood.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "rotary"
SEED = 4051
NAME = "It Throws It Over the Wood"
DESCRIPTION = "The line has been shut since Tuesday, and the snow is over the tops of the signals. The wheel bites it out and throws it in one long arc, and behind the train there is a trench exactly as wide as a train."
ORIGIN = {
    "maker": "four days of snow, and a wind to put it in one place",
    "today": "a wheel, and a boiler to turn it",
    "needs": "the ten past nine, which is behind them",
}
G0 = 456.0
H = W.frame([0.30, 0.84, 0.45], [0.94, 0.02, -0.33])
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


UP = Y                                                            # the line runs round over the top, along S1
S1, S2 = X, Z
R = 470.0
HEAD = 0.28                                                       # the wheel has got as far as here
HUB, RIM = 106.0, 84.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def way(t):
    return W.unit(S1 * math.cos(t) - UP * math.sin(t))


def deep(t, y):
    """How deep the snow is."""
    side = abs(y)
    if HEAD <= t < HEAD + 0.62 and side < 0.30:                   # and what it is just about to do
        return 74.0 * max(0.0, (t - HEAD - 0.14) / 0.48) + 14
    drift = 118 * math.exp(-(side / 0.62) ** 2) + 20
    if t < HEAD and side < 0.215 and t > -2.75:                   # what the train has done
        return 0.0
    if t > 1.9 or t < -2.3:
        drift = 20 + (drift - 20) * 0.35
    return drift


def wheel(w):
    c, f = at(HEAD, 0, R + HUB), way(HEAD)
    d = at(HEAD)
    for k in range(12):                                           # twelve blades, bent like a propeller
        b = math.tau * k / 12
        o, s = d * math.cos(b) + S2 * math.sin(b), -d * math.sin(b) + S2 * math.cos(b)
        w.part = "blade"
        for r, wd in ((26, 13), (51, 21), (73, 27)):
            w.plate(c + f * 14 + o * r, W.unit(f + s * 0.75), o, (wd, 5, 23), C if k % 2 else W.BLUE)
    w.plate(c + f * 26, f, d, (24, 34, 24), A)
    for k in range(20):
        b = math.tau * (k + 0.5) / 20
        o = d * math.cos(b) + S2 * math.sin(b)
        if o @ d > 0.80 and o @ S2 > -0.2:                        # the hole that it all goes out of
            continue
        w.part = "hood"
        w.plate(c + o * 97, o, f, (math.tau * 97 / 20 * 0.95, 9, 76), A)
    for m in (-1, 1):                                             # a square mouth, to hold it to the wheel
        w.plate(c + f * 34 + S2 * m * 112, S2, d, (90, 8, 190), B)
        for h in (-1, 0, 1):
            w.plate(c + f * 34 + S2 * m * 122 + d * h * 60, f, d, (24, 100, 14), C)


def carriage(w, t, hue, kind, L=150):
    d, f = at(t), way(t)
    c = d * (R + 24)
    w.part = "train"
    for m in (-1, 1):
        for h in range(3):
            if kind == "coach" and h == 1:
                for x in range(4):
                    w.plate(c + f * L * (x - 1.5) / 4 + S2 * m * 48 + d * (40 + 34 * h), S2, d, (17, 7, 30), C)
                continue
            w.plate(c + S2 * m * 48 + d * (40 + 34 * h), S2, f, (31, 8, L * 0.96), hue if h != 2 else W.BLUE)
        w.plate(c + f * m * L / 2 + d * 72, f, d, (84, 7, 96), hue)
        for x in range(4):
            q = c + f * L * (x - 1.5) / 4.4 + S2 * m * 40 + d * 14
            w.plate(q, S2, d, (22, 8, 22), W.BLUE)
    for m in (-1, 0, 1):
        w.plate(c + S2 * m * 34 + d * (132 - 9 * abs(m)), W.unit(d + S2 * m * 0.5), f, (36, 8, L), A if hue != A else B)


def engine(w, t):
    d, f = at(t), way(t)
    c = d * (R + 24)
    for x in range(4):                                            # a boiler
        for j in range(10):
            b = math.tau * j / 10
            o = d * math.cos(b) + S2 * math.sin(b)
            w.part = "train"
            w.plate(c + f * (72 - 36 * x) + d * 74 + o * 38, o, f, (23, 8, 34), C if x == 1 else B)
    w.plate(c + f * 92 + d * 74, f, d, (52, 7, 52), A)
    for h in range(2):
        w.plate(c + f * 66 + d * (126 + 21 * h), f, d, (24 + 8 * h, 24 + 8 * h, 20), A)
    w.plate(c + f * 10 + d * 124, f, d, (24, 24, 20), C)
    for m in (-1, 1):
        w.plate(c - f * 82 + S2 * m * 48 + d * 78, S2, f, (100, 8, 56), B)
        for x in range(3):
            for j in range(3):
                b = math.pi * j / 3
                w.plate(c + f * (58 - 50 * x) + S2 * m * 44 + d * 25, f * math.cos(b) + d * math.sin(b), W.unit(d * math.cos(b) - f * math.sin(b)), (9, 9, 46), C)
    w.plate(c - f * 82 + d * 134, d, f, (112, 9, 70), A)
    for k in range(13):                                           # it is working very hard
        q = k / 13
        p = c + f * (66 - 230 * q) + d * (176 + 190 * q ** 0.8) - S2 * (150 * q * q)
        b = 2.399963 * k
        o = f * math.cos(b) + S2 * math.sin(b)
        w.part = "puff"
        w.plate(p + o * 26 * q, W.unit(o + d * 0.5), W.unit(d - o * 0.5), (30 + 44 * q, 9, 34 + 44 * q), A if k % 3 else B)


def throw(w):
    """In one long arc, and clean over the wood."""
    d, f = at(HEAD), way(HEAD)
    p0 = at(HEAD, 0, R + HUB + 88) + f * 6 + S2 * 26
    for k in range(150):
        t = ((k * 0.618034) % 1.0) * 0.985 + 0.01
        y = 0.86 * t + 0.03
        r = R + 176 + 1080 * t * (1 - t) * 0.92 - 150 * t
        c = at(HEAD + 0.10 * t, y, r)
        g = at(HEAD + 0.10 * (t + 0.01), y + 0.0086, R + 176 + 1080 * (t + 0.01) * (0.99 - t) * 0.92 - 150 * (t + 0.01))
        v = W.unit(g - c)
        s = f
        n = np.cross(v, s)
        b = 2.399963 * k
        q = (22 + 74 * t) * math.sqrt(((k * 0.754877) % 1.0))
        w.part = "spray"
        w.plate(c + s * q * math.cos(b) * 1.5 + n * q * math.sin(b), W.unit(n + s * 0.4 * math.sin(b)), v, (14 + 15 * t, 6, 36 + 14 * t), A if k % 4 else W.BLUE)


def wood(w):
    k = 0
    for i in range(300):
        z = 1 - 2 * (i + 0.5) / 300
        b = 2.399963 * i
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        t, y = math.atan2(d @ S1, d @ UP), math.asin(max(-1, min(1, d @ S2)))
        if not (0.40 < y < 0.80 and -1.6 < t < 2.0 or y < -0.52 and i % 2 == 0 or abs(t) > 2.4 and abs(y) > 0.3 and i % 3 == 0):
            continue
        k += 1
        g = R + deep(t, y)
        s = 0.95 + 0.3 * ((k * 5) % 7) / 7
        w.part = "tree"
        w.plate(d * (g + 12), turned(d, S1), d, (13, 13, 40), B)
        for h in range(3):
            for j in range(5):
                a = math.tau * (j + 0.5 * h) / 5
                o = turned(d, S1) * math.cos(a) + np.cross(d, turned(d, S1)) * math.sin(a)
                rr = (30 - 8 * h) * s
                w.plate(d * (g + (44 + 36 * h) * s) + o * rr * 0.72, W.unit(o * 0.8 + d * 0.55), W.unit(d - o * 0.62), (rr * 0.74, 5, 33 * s), W.BLUE if (j + h) % 5 == 0 else B)
        if k % 3 == 0:
            w.sow(d * (g + 4) + turned(d, S2) * 46, d, W.BED)


def snow(w):
    def lie(d):
        return R + deep(math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2))))

    def paint(d, i, h):
        t, y = math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))
        if t < HEAD and abs(y) < 0.215 and t > -2.75:
            return ("bed", B, False, 0)
        return ("snow", W.BLUE if (i + 2 * h) % 5 else A, (i * 7 + h) % 13 == 0, 0)
    ground(w, lie, 44, paint)
    n = 34
    for i in range(n):                                            # the walls of the trench, cut clean
        t = -2.72 + (HEAD - 0.03 + 2.72) * (i + 0.5) / n
        for m in (-1, 1):
            g = deep(t, 0.23)
            for h in range(2 if g > 60 else 1):
                q = 2 if g > 60 else 1
                w.part = "cut"
                w.plate(at(t, m * 0.219, R + g * (h + 0.5) / q), S2, way(t), (g / q * 0.94, 8, 2.97 * 480 / n * 0.95), A if h else W.BLUE)
        w.part = "rail"
        for m in (-1, 1):
            w.plate(at(t, m * 0.052, R + 20), at(t), way(t), (9, 9, 2.97 * 474 / n * 0.97), C)
    for i in range(70):
        t = -2.72 + 2.97 * (i + 0.5) / 70
        w.part = "sleeper"
        w.plate(at(t, 0, R + 10), at(t), S2, (15, 7, 86), A)
    for j in range(7):                                            # and the end that it is still biting
        for h in range(2):
            y = 0.215 * (j - 3) / 3.5
            w.part = "face"
            w.plate(at(HEAD + 0.175 + 0.02 * ((j + h) % 2), y, R + 16 + 34 * h), way(HEAD + 0.15), S2, (38, 16, 28), W.BLUE if (j + h) % 3 else A)
    for t, m in ((0.75, 1), (-0.9, -1), (1.35, -1), (-1.8, 1)):   # over the tops of the signals
        d = at(t, m * 0.13 if t > HEAD else m * 0.26)
        g = R + deep(t, 0.13 if t > HEAD else 0.26)
        w.part = "signal"
        w.plate(d * (g + 34), way(t), d, (11, 11, 80), B)
        w.plate(d * (g + 66) + S2 * m * 26, way(t), W.unit(S2 * m + UP * 0.4), (15, 6, 50), C)


def crew(w):
    w.part = "person"
    for t, y, z, hue, arms in ((-0.45, 0.31, 1, C, (2.7, 2.7)), (-0.75, -0.31, 1, A, (2.6, 0.8)), (0.80, -0.27, -1, C, (2.7, 2.7)), (-1.35, 0.30, 1, A, (1.7, 0.6))):
        d = at(t, y)
        person(w, d * (R + deep(t, y) + 3), d, turned(d, way(t) * z), hue, B, arms, 1.0)


def train(w):
    engine(w, HEAD - 0.62)
    carriage(w, HEAD - 0.235, A, "van", 142)
    carriage(w, HEAD - 1.02, B, "coal", 130)
    for k in range(3):
        carriage(w, HEAD - 1.42 - 0.37 * k, C if k % 2 == 0 else A, "coach", 158)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    wheel(w)
    crew(w)
    train(w)
    throw(w)
    snow(w)
    wood(w)
    core(w)
    air.fill(w, "flake", "train", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "person", "blade", "train", "hood", "signal", "rail", "face", "sleeper", "tree", "spray", "puff", "cut", "bed", "snow", "core")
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
    "whole": look(S2 * 700 + UP * 930 + S1 * 520, UP * 420, 104, UP),
    "wheel": look(at(HEAD + 0.50, -0.10, 790), at(HEAD, 0.03, 585), 104, at(0.6)),
    "arc": look(at(HEAD + 0.75, 0.50, 860), at(HEAD, 0.34, 720), 104, at(0.4, 0.3)),
    "trench": look(at(-2.45, 0.0, 545), at(-1.55, 0.0, 545), 104, at(-2.1)),
    "behind": look(at(-1.35, -0.12, 760), at(HEAD, 0.05, 590), 104, at(-0.6)),
    "far": look(S2 * -760 + UP * 820 + S1 * 180, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Auger", "membrane": "Penguinslide", "cytoplasm": ("Fare", "clumps"), "sky": "Snowfirs"}
FLORA = [
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Moose", "Mass", 2), ("Mammuthus", "Time", 2), ("Walrus", "Mass", 2), ("Waxwing", "Space", 3), ("Saiga", "Charge", 4))]
HIVES = []
