"""A chapel on top of a rock in the sea, and a stone staircase that zigzags over to it like a dropped ribbon.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "ringitthreetimes"
SEED = 4328
NAME = "Two Hundred and Forty-One, and Then You Ring the Bell"
DESCRIPTION = "Somebody had to build it there. There was a perfectly good hill. But no, he wanted it out on the rock, where the waves come right through the holes underneath, and so there had to be a bridge, and then steps, and the only way to get the steps up was to go this way and that way and this way. Everybody counts them. Nobody gets the same number twice. At the top there is a little church with a red roof and a rope, and you ring it three times and you may have a wish. Fly up over the steps, in and out of the bends past everybody having a sit down, round the bell, and down through the arch where the sea goes in"
ORIGIN = {
    "maker": "somebody who would not have it on the hill",
    "today": "two hundred and forty-one steps, or forty-three",
    "needs": "one wish",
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


WAY = [(640, 40, 366), (560, 90, 330), (500, -40, 272), (440, 74, 214), (372, -10, 160), (300, 20, 150), (232, -20, 156), (196, 92, 196), (152, -92, 246), (108, 88, 294), (66, -62, 338), (44, 6, 366)]


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def rise(d):
    x, z = flat(d)
    g = math.hypot(max(0, 800 - x) / 190, z / 420)
    y = 350 * math.exp(-(g ** 3.2)) if x < 800 else 350 * math.exp(-((x - 800) / 420) ** 4 - (abs(z) / 420) ** 3.2)
    return R + 6 + y + 7 * math.sin(8 * d @ F + 11 * d @ S)


def rock(w):
    # the waves come right through the holes underneath
    for h in range(11):
        y = 14 + 31 * h
        r = 172 - 9.6 * h + 16 * math.sin(1.3 * h)
        n = max(8, int(math.tau * r / 54))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            q = r * (1 + 0.13 * math.sin(3 * a + 0.4 * h) + 0.05 * math.sin(7 * a))
            if h < 4 and abs(math.sin(a - 0.5)) < 0.34:
                continue
            x, z = -20 + q * math.cos(a), q * math.sin(a)
            d, f, s = axes(x, z)
            o = W.unit(f * math.cos(a) + s * math.sin(a))
            w.part = "rock"
            w.plate(at(x, z, y), W.unit(o + d * 0.28 + np.cross(d, o) * 0.2 * math.sin(3 * i + h)), d, (math.tau * r / n * 0.95, 16, 32), B if (i + 2 * h) % 6 else W.BLUE)
    for i in range(9):
        for g in range(3):
            a = math.tau * i / 9 + 0.3 * g
            r = 28 * g + 14
            d, f, s = axes(-20 + r * math.cos(a), r * math.sin(a))
            if g and i % 2 and g == 1:
                continue
            w.part = "top"
            w.plate(at(-20 + r * math.cos(a), r * math.sin(a), 360), d, f * math.cos(a) + s * math.sin(a), (22, 9, 25), W.BLUE)


def steps(w):
    n = 0
    for k in range(len(WAY) - 1):
        (x0, z0, y0), (x1, z1, y1) = WAY[k], WAY[k + 1]
        long = math.hypot(x1 - x0, z1 - z0)
        m = max(3, int(long / 15))
        for i in range(m):
            q = (i + 0.5) / m
            x, z, y = x0 + (x1 - x0) * q, z0 + (z1 - z0) * q, y0 + (y1 - y0) * q
            d, f, s = axes(x, z)
            v = W.unit(f * (x1 - x0) + s * (z1 - z0))
            t = np.cross(d, v)
            p = at(x, z, y)
            n += 1
            w.part = "step"
            w.plate(p, d, v, (47, 10, long / m * 1.25), W.BLUE if n % 2 else C)
            w.part = "wall"
            for g in (-1, 1):
                if 0 < i < m - 1:
                    w.plate(p + t * 29 * g + d * 12, t, v, (31, 8, long / m * 1.25), C)
            if i % 3 == 1 and 1 < k:                              # it had to be held up with something
                base = rise(W.unit(p)) - R
                if y - base > 30 and not (4 <= k <= 6 and i % 2):
                    w.part = "pier"
                    g = max(1, int((y - base) / 58))
                    for h in range(g):
                        w.plate(at(x, z, base + (y - 12 - base) * (h + 0.5) / g), v, d, (38, 21, (y - 12 - base) / g * 0.95), B)
            if n % 5 == 2:                                        # past everybody having a sit down
                g = 1 if n % 2 else -1
                person(w, p + t * 11 * g + d * 6, W.unit(d + v * 0.15), v if n % 3 else -v, (A, C, B, A)[n % 4], (W.BLUE, A, C)[n % 3], (0.5, 0.5) if n % 3 else (1.3, 2.4), 0.56)


def chapel(w):
    d, f, s = axes(-26, 0)
    c = at(-26, 0, 366)
    w.part = "chapel"
    for g in (-1, 1):
        for i in range(3):
            w.plate(c + s * 34 * g + f * (30 * i - 30) + d * 28, s * g, d, (28, 9, 54), W.BLUE)
            w.part = "window"
            if i != 1:
                w.plate(c + s * 41 * g + f * (30 * i - 30) + d * 32, s, d, (10, 5, 21), A)
            w.part = "chapel"
        w.plate(c + f * 47 * g + s * 20 + d * 28, f, d, (22, 9, 54), W.BLUE)
        w.plate(c + f * 47 * g - s * 20 + d * 28, f, d, (22, 9, 54), W.BLUE)
        w.part = "tiles"
        for i in range(4):
            w.plate(c + s * 21 * g + f * (28 * i - 42) + d * 71, W.unit(d + s * g * 0.82), f, (56, 8, 26), C)
        w.part = "chapel"
    b = c + f * 52
    w.part = "belfry"
    for g in (-1, 1):
        w.plate(b + s * 17 * g + d * 100, s, d, (13, 11, 60), W.BLUE)
    for q in range(5):
        a = math.pi * (q + 0.5) / 5
        w.plate(b + d * 131 + (s * math.cos(a) + d * math.sin(a)) * 17, s * math.cos(a) + d * math.sin(a), f, (11, 10, 13), C)
    w.part = "bell"
    hoop(w, b + d * 104, d, f, 8, 5, 19, 7, (C,), 0.35)
    w.part = "rope"
    w.plate(b + d * 66 + f * 9, f, d, (4, 4, 60), W.BLUE)
    person(w, b + f * 22 + d * 2, d, -f, B, A, (2.7, 2.4), 0.60)


def waves(w):
    w.part = "foam"
    for i in range(150):
        a = 2.399963 * i
        r = 205 + 38 * ((i * 0.618) % 1)
        x, z = -20 + r * math.cos(a), r * math.sin(a)
        d, f, s = axes(x, z)
        o = f * math.cos(a) + s * math.sin(a)
        if x > 210 and abs(z) < 60:
            continue
        w.plate(at(x, z, 16 + 34 * ((i * 0.7549) % 1) ** 2), W.unit(d + o * 0.6 * math.sin(i)), np.cross(d, o), (13, 6, 25), W.BLUE)
    w.part = "gull"
    for i in range(26):
        d = spot(2.399963 * i, 0.25 + 0.7 * ((i * 0.618) % 1))
        f = turned(d, F * math.cos(i) + S * math.sin(i))
        s = np.cross(d, f)
        c = d * (R + 420 + 90 * math.sin(2 * i))
        if float(np.linalg.norm(c - at(-26, 0, 420))) < 130:
            continue
        w.plate(c, d, f, (8, 8, 25), W.BLUE)
        for g in (-1, 1):
            w.plate(c + s * 20 * g + d * 5, W.unit(d - s * g * 0.35), W.unit(s * g - f * 0.3 + d * 0.35), (10, 5, 33), W.BLUE)


def coast(w):
    made = []
    k = 0
    for i in range(700):
        d = spot(2.399963 * i, math.acos(1 - 1.98 * (i + 0.5) / 700))
        x, z = flat(d)
        y = rise(d) - R
        if y < 30:
            if math.hypot(x, z) > 420 and not any(d @ e > 0.925 for e in made):
                made.append(d)
                k += 1
                f = turned(d, F * math.cos(k) + S * math.sin(k))
                s = np.cross(d, f)
                c = d * (rise(d) + 1)
                if k % 2:
                    w.part = "boat"
                    for g in (-1, 1):
                        w.plate(c + s * 19 * g + d * 13, W.unit(s * g - d * 0.3), W.unit(f - s * g * 0.25), (25, 7, 80), B)
                    stick(w, c + d * 12, c + d * 126, 7, 7, W.BLUE)
                    for h in range(4):
                        w.plate(c + d * (36 + 24 * h) - f * (25 - 6 * h), s, d, (50 - 12 * h, 5, 22), C)
                else:
                    w.part = "stack"
                    for h in range(3):
                        hoop(w, c + d * (20 + 38 * h), d, f, 44 - 9 * h, 14, 37, 8, (B,), 0.15)
            continue
        if math.hypot(x - 620, z - 40) < 120 or y < 120 or any(d @ e > 0.981 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        if k % 3 == 0:
            home(w, d, f, W.BLUE, C, 0.85, 1, A)
        else:
            c = d * (rise(d) + 1)
            w.part = "pine"
            stick(w, c, c + d * 38, 10, 10, B)
            hoop(w, c + d * 56, d, f, 29, 8, 32, 8, (A,), 0.2)
            hoop(w, c + d * 84, d, f, 18, 7, 28, 8, (A,), 0.9)


def sea(w):
    def paint(d, i, h):
        y = rise(d) - R
        if y < 24:
            return ("sea", A, False, 0)
        return ("land", B if y < 130 else C, (i + h) % 2 == 0 and y > 40, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    chapel(w)
    steps(w)
    rock(w)
    waves(w)
    coast(w)
    sea(w)
    core(w)
    air.fill(w, "bell", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="shell")
    land.first(w, "hat", "head", "arm", "man", "rope", "bell", "window", "belfry", "tiles", "chapel", "wall", "step", "pier", "gull", "foam", "top", "rock", "boat", "stack", "house", "roof", "pine", "land", "sea", "core")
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
    "whole": look(F * 420 + S * 860 + UP * 860, UP * 620 + F * 90, 104, UP),
    "bends": look(at(330, 30, 330), at(40, 0, 340), 104, UP),
    "up": look(at(252, -10, 230), at(100, 0, 300), 104, UP),
    "bell": look(at(130, 90, 520), at(10, 0, 440), 104, UP),
    "back": look(at(-60, 60, 620), at(420, 0, 170), 104, UP),
    "far": look(-F * 820 - S * 660 + UP * 640, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Bells", "membrane": "Hundredstrokes", "cytoplasm": ("Ringing", "even"), "sky": "Backintheday"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FeatherStar", "Space", 4), ("SpinyLobster", "Charge", 4), ("Physalia", "Time", 4), ("Amphiprion", "Mass", 4), ("Aurelia", "Time", 4))]
HIVES = []
