"""An old stone bridge that has been taken to bits in a rainy city and put up again in a desert, with no river.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theymeanttheotherone"
SEED = 4349
NAME = "He Thought He Was Buying the Other One"
DESCRIPTION = "It was sinking, so they put it up for sale, and a man who had a desert bought it. Every stone had a number painted on. It came by ship, ten thousand pieces of it, and then on lorries, and they laid it all out on the sand in rows and somebody said, does anybody have the paper. When it was finished it went from some sand to some other sand. So they had to dig a river, afterwards, to go underneath. He says that he always knew which one he was getting. There is a red telephone box and a cactus. Fly under the five arches along the new water, past the rows of stones with their numbers on, and along the top where the lamps are"
ORIGIN = {
    "maker": "a man with a desert and a chequebook",
    "today": "ten thousand stones, with a number painted on each",
    "needs": "a river, to go underneath",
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


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


SPAN, HALF, DECK = 112.0, 30.0, 122.0


def shore(z):
    return 292 + 22 * math.sin(0.011 * z)


def rise(d):
    x, z = flat(d)
    if d @ UP > -0.75 and abs(x) < shore(z):
        return R + 5
    q = math.atan2(d @ S, d @ F)
    dune = 16 + 13 * math.sin(0.021 * x + 0.9 * math.sin(0.012 * z))
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    mesa = 250 * smooth(0.12, 0.30, math.sin(3 * q + 0.7) * math.sin(2.4 * t + 0.4) - 0.62)
    return R + 8 + dune * smooth(shore(z), shore(z) + 60, abs(x)) + (mesa if t > 1.0 else 0)


def bridge(w):
    half = SPAN / 2 - 12
    spring = 46.0
    for i in range(6):
        x = -2.5 * SPAN + SPAN * i
        d, f, s = axes(x, 0)
        w.part = "pier"
        for h in range(3):
            for g in (-1, 1):
                w.plate(at(x + 11 * g, 0, 14 + 17 * h), f * g, s, (16, 9, 2 * HALF + 6), B if (h + i) % 3 else W.BLUE)
        for g in (-1, 1):
            w.plate(at(x, g * (HALF + 7), 31), s * g, d, (30, 10, 50), B)
            for h in range(4):                                    # up the sides of it to the top
                w.part = "face"
                w.plate(at(x, g * (HALF + 1), 66 + 14 * h), s * g, f, (13, 9, 22 + 10 * h * h * 0.7), B if (h + i) % 3 else W.BLUE)
    for i in range(5):
        x = -2 * SPAN + SPAN * i
        d, f, s = axes(x, 0)
        w.part = "arch"
        for j in range(9):
            q = math.pi * (j + 0.5) / 9
            o = f * math.cos(q) + d * math.sin(q)
            for m in (-1, 0, 1):
                w.plate(at(x, 0, spring) + o * half + s * m * 21, o, W.unit(d * math.cos(q) - f * math.sin(q)), (19.5, 11, math.pi * half / 9 * 1.06), (B, W.BLUE, B)[(j + m) % 3] if m else B)
        w.part = "number"
        w.plate(at(x, HALF + 7, spring + half + 9), s, d, (9, 4, 13), C)
        w.plate(at(x, -HALF - 7, spring + half + 9), s, d, (9, 4, 13), C)
    n = 30
    for i in range(n):
        x = -2.9 * SPAN + 5.8 * SPAN * (i + 0.5) / n
        y = DECK + 4 * math.cos(x / 210)
        d, f, s = axes(x, 0)
        long = 5.8 * SPAN / n * (1 + y / R) * 0.96
        w.part = "road"
        w.plate(at(x, 0, y), d, f, (2 * HALF, 8, long), W.BLUE)
        w.part = "parapet"
        for g in (-1, 1):
            w.plate(at(x, g * (HALF + 3), y + 14), s * g, f, (24, 7, long), B if i % 4 else W.BLUE)
        if i % 3 == 1:
            for g in (-1, 1):
                w.part = "lamp"
                c = at(x, g * (HALF + 3), y + 27)
                stick(w, c, c + d * 38, 5, 5, C)
                for m in (-1, 0, 1):
                    w.plate(c + d * (43 + 4 * (m == 0)) + f * 10 * m, d, f, (9, 11, 9), A)
    for i in range(16):
        x = -290 + 38 * i
        d, f, s = axes(x, 0)
        person(w, at(x, 15 * (-1) ** i, DECK + 9), d, f * (-1) ** i if i % 3 else s, (A, C, W.BLUE)[i % 3], (C, W.BLUE, A)[(i // 2) % 3], (0.4, 0.8) if i % 3 else (1.8, 0.5), 0.46)
    d, f, s = axes(120, 0)                                        # a bus that came with it
    c = at(112, -10, DECK + 5)
    w.part = "bus"
    for h in range(2):
        for g in (-1, 1):
            w.plate(c + d * (17 + 25 * h) + s * 11 * g, s, f, (22, 5, 62), C)
            w.plate(c + d * (20 + 25 * h) + s * 14.5 * g, s, f, (9, 3, 54), W.BLUE)
        w.plate(c + d * (17 + 25 * h) + f * 31, f, s, (22, 5, 20), C)
    w.plate(c + d * 56, d, f, (26, 5, 64), C)


def rows(w):
    # laid out on the sand, and does anybody have the paper
    k = 0
    for i in range(7):
        for j in range(12):
            k += 1
            x, z = 372 + 41 * i, -236 + 43 * j
            if abs(z) < 52 and x < 420 or (5 * k) % 13 == 0 or math.hypot(x - 470, z - 20) < 40:
                continue
            c, d = on(x, z)
            f = turned(d, F + S * 0.12 * math.sin(3 * k))
            s = np.cross(d, f)
            w.part = "block"
            w.plate(c + d * 14, d, f, (24, 21, 29), B if k % 4 else W.BLUE)
            w.part = "number"
            for m in range(1 + k % 3):
                w.plate(c + d * 27 + s * (6 * m - 6), d, f, (4, 4, 15), A)
    c, d = on(470, 20)
    f = turned(d, -F)
    person(w, c + d * 4, d, f, A, C, (1.6, 1.6), 1.0)
    w.part = "plan"
    w.plate(c + d * 72 + f * 36, W.unit(d * 0.8 - f), np.cross(d, f), (34, 3, 50), W.BLUE)
    for i, (x, z) in enumerate(((410, -60), (540, 90), (600, -120), (450, 170), (380, 100))):
        c, d = on(x + 20, z + 20)
        person(w, c + d * 4, d, turned(d, at(470, 20, 0) - d * R), (W.BLUE, C, A)[i % 3], C, (2.4, 2.4) if i % 2 else (0.4, 2.7), 0.72)


def phone(w):
    c, d = on(-352, 66)
    f = turned(d, F)
    s = np.cross(d, f)
    w.part = "box"
    for g in (-1, 1):
        w.plate(c + f * 19 * g + d * 44, f, s, (80, 6, 36), C)
        w.plate(c + s * 19 * g + d * 44, s, f, (80, 6, 30), C)
        w.part = "pane"
        w.plate(c + f * 24 * g + d * 50, f, s, (52, 3, 24), A)
        w.part = "box"
    w.plate(c + d * 90, d, f, (48, 11, 48), C)
    for i in range(4):
        c, d = on(-372 - 34 * i, 104 + 8 * math.sin(i))
        person(w, c + d * 4, d, turned(d, F), (A, W.BLUE, C, A)[i], (C, A, W.BLUE, C)[i], (0.4, 0.4), 0.66)


def boats(w):
    for i, (x, z, a) in enumerate(((0, 130, 1.4), (-112, -150, 1.7), (224, 210, 1.2), (112, -330, 1.5), (-210, 330, 1.8), (20, 470, 1.5))):
        d, f0, s0 = axes(x, z)
        f = f0 * math.cos(a) + s0 * math.sin(a)
        s = np.cross(d, f)
        c = at(x, z, 10)
        w.part = "boat"
        for g in (-1, 1):
            w.plate(c + s * 17 * g + d * 10, W.unit(s * g - d * 0.4), f, (22, 6, 74), (C, W.BLUE)[i % 2])
        w.plate(c + f * 46 + d * 12, W.unit(f - d * 0.2), s, (20, 6, 24), (C, W.BLUE)[i % 2])
        w.plate(c + d * 34 - f * 8, d, f, (38, 5, 40), B)
        for g in (-1, 1):
            person(w, c + d * 4 + f * 18 * g, d, f, (C, A)[g > 0], (A, C)[g > 0], (1.4, 0.6), 0.46)


def cactus(w):
    def clear(d, x, z):
        return d @ UP > -0.75 and abs(x) < shore(z) + 40 or 300 < x < 690 and abs(z) < 330 or x < 0 and x > -520 and abs(z) < 150

    def put(k, d, x, z):
        if rise(d) > R + 60 and rise(d) < R + 225:
            return
        f = turned(d, UP + F * 0.01)
        c = d * (rise(d) + 3)
        s = np.cross(d, f)
        w.part = "cactus"
        K = 0.9 + 0.35 * abs(math.sin(1.7 * k))
        for h in range(4):
            hoop(w, c + d * (13 + 25 * h) * K, d, f, (12 if h < 3 else 8) * K, 6, 24 * K, 6, (A,), 0 if h < 3 else 0.6, 0.0)
        for g in (-1, 1):
            if (k + g) % 3:
                y = 38 + 11 * g
                w.plate(c + (d * y + s * g * 23) * K, d, s, (11 * K, 11 * K, 22 * K), A)
                w.plate(c + (d * (y + 21) + s * g * 32) * K, s, d, (11 * K, 11 * K, 34 * K), A)
        if k % 3 == 0:
            w.part = "flower"
            w.plate(c + d * 106 * K, d, f, (13, 9, 13), B)
    spread(w, 130, clear, put)


def desert(w):
    def paint(d, i, h):
        x, z = flat(d)
        if d @ UP > -0.75 and abs(x) < shore(z):
            return ("water", A, False, 0)
        y = rise(d) - R
        if y > 60:
            return ("land", (B, C, W.BLUE)[int(y / 34) % 3], False, 0)
        return ("land", B if y > 23 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    bridge(w)
    rows(w)
    phone(w)
    boats(w)
    cactus(w)
    desert(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bridge(w)
    rows(w)
    phone(w)
    boats(w)
    cactus(w)
    desert(w)
    core(w)
    air.fill(w, "cactus", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="parcel")
    land.first(w, "hat", "head", "arm", "man", "number", "plan", "lamp", "bus", "pane", "box", "block", "parapet", "pier", "arch", "face", "road", "boat", "flower", "cactus", "water", "land", "core", "core")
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
    "whole": look(F * 560 + S * 860 + UP * 860, UP * 540, 104, UP),
    "arches": look(at(-60, 230, 90), at(40, 0, 90), 104, UP),
    "under": look(at(-14, -190, 40), at(10, 60, 72), 104, UP),
    "top": look(at(-300, 60, 230), at(60, 0, 150), 104, UP),
    "rows": look(at(650, -150, 160), at(420, 40, 60), 104, UP),
    "far": look(-F * 900 - S * 560 + UP * 420, UP * 420, 104, UP),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Walkingthedog", "cytoplasm": ("Repairs", "clumps"), "sky": "Apointtomake"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Time", 4), ("BlanketOctopus", "Charge", 4), ("Chlamyphorus", "Space", 4), ("Cucumaria", "Mass", 4), ("BoxJelly", "Time", 4))]
HIVES = []
