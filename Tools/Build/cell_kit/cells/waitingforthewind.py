"""Everybody has got a wooden fork, and they are all standing on a round stone floor on a hill, waiting for the wind.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "waitingforthewind"
SEED = 4241
NAME = "It Only Works If There Is a Bit of Wind"
DESCRIPTION = "Everybody has got a wooden fork, and they are all standing on a round stone floor on a hill, waiting for the wind. The two white oxen have been round on the corn all day, pulling a board with somebody's children sitting on it to make it heavier. Then you throw it all up in the air. What is heavy comes down again, and that is bread. What is light goes over the wall and all down the hill, and that is your neighbour's hair."
ORIGIN = {
    "maker": "a hill with a flat top, and four thousand summers",
    "today": "forks",
    "needs": "a wind from the right direction",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.25], [0.94, 0.02, 0.34])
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


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    if q < 0.56:
        return R + 58
    step = math.floor(min(5.999, (q - 0.56) / 0.17))
    return R + 58 - 9.6 * (step + 1) if q < 1.58 else R + 1


def threshing(w):
    # round, and it has been swept
    top = R + 58
    for ring, r in enumerate((52, 104, 156, 208)):
        n = max(6, round(math.tau * r / 50))
        for j in range(n):
            a = math.tau * (j + 0.5 * (ring % 2)) / n
            d = spot(a, r / R)
            w.part = "floor"
            w.plate(d * (top + 3), d, turned(d, F * math.cos(a) + S * math.sin(a)), (math.tau * r / n * 0.93, 9, 48), W.BLUE if (j + ring) % 3 else B)
    for j in range(34):
        a = math.tau * j / 34
        if j in (8, 9):
            continue
        d = spot(a, 0.535)
        w.part = "kerb"
        w.plate(d * (top + 14), d, turned(d, -F * math.sin(a) + S * math.cos(a)), (17, 28, 42), B)
    for ring, r in enumerate((92, 118, 144)):                     # round on it all day
        n = 20 + 5 * ring
        for j in range(n):
            a = math.tau * j / n + 0.2 * ring
            if 0.55 < a % math.tau < 1.25:
                continue
            d = spot(a, r / R)
            w.part = "corn"
            v = turned(d, F * math.cos(2.7 * j) + S * math.sin(2.7 * j))
            w.plate(d * (top + 14 + 4 * (j % 3)), W.unit(d + v * 0.15), v, (12, 8, 36), C)
    for m in (-1, 1):                                             # they have been round four hundred times
        d = spot(0.98, (118 + 25 * m) / R)
        f = turned(d, F * math.sin(0.98) - S * math.cos(0.98))
        s = np.cross(d, f)
        c = d * (top + 8)
        k = 1.35
        w.part = "ox"
        for x in (-20, 14):
            w.plate(c + (f * x + d * 48) * k, d, f, (30 * k, 34 * k, 33 * k), W.BLUE)
        w.plate(c + (f * 44 + d * 54) * k, W.unit(d + f * 0.5), W.unit(f - d * 0.5), (18 * k, 17 * k, 30 * k), W.BLUE)
        for x in (-28, 22):
            for q in (-1, 1):
                w.plate(c + (f * x + s * q * 9 + d * 15) * k, f, d, (10 * k, 10 * k, 30 * k), W.BLUE)
        w.part = "horns"
        for q in (-1, 1):
            stick(w, c + (f * 44 + s * q * 9 + d * 66) * k, c + (f * 46 + s * q * 31 + d * 80) * k, 7, 7, A)
            stick(w, c + (f * 46 + s * q * 31 + d * 80) * k, c + (f * 48 + s * q * 27 + d * 98) * k, 6, 6, A)
    d = spot(1.90, 118 / R)
    f = turned(d, F * math.sin(1.9) - S * math.cos(1.9))
    s = np.cross(d, f)
    c = d * (top + 16)
    w.part = "board"
    for j in range(3):
        w.plate(c + s * (j - 1) * 23 + d * 6, W.unit(d - f * 0.1), f, (21, 8, 84), A)
    w.part = "yoke"
    stick(w, c + f * 40 + d * 12, c + f * 132 + d * 46, 8, 8, A)
    for i, (x, z) in enumerate(((-22, -20), (-22, 18), (14, 0))): # to make it heavier
        person(w, c + f * x + s * z + d * 6, d, turned(d, f + s * 0.3 * (i - 1)), (B, C, A)[i], (C, A, B)[i], (2.7, 2.7) if i == 2 else (1.4, 0.6), 0.58)


def throwing(w):
    top = R + 58
    for i in range(9):
        a = 3.35 + 0.42 * i
        r = 172 + 26 * (i % 2)
        d = spot(a, r / R)
        f = turned(d, -F * math.cos(a) - S * math.sin(a) + F * 0.4)
        s = np.cross(d, f)
        c = d * (top + 8)
        person(w, c, d, f, (B, A)[i % 2], C, (2.3, 1.9), 1.0)
        w.part = "fork"
        p, q = c + f * 14 + d * 62 + s * 18, c + f * 74 + d * 152 + s * 6
        stick(w, p, q, 7, 7, W.BLUE)
        v = W.unit(q - p)
        for m in (-1, 0, 1):
            stick(w, q + s * m * 5, q + v * 34 + s * m * 14, 5, 5, W.BLUE)
        w.part = "chaff"                                          # up it goes
        for j in range(12):
            g = j / 12
            e = q + d * (24 + 95 * math.sin(2.2 * g)) + F * (190 * g * g) + s * 26 * math.sin(2.4 * j + i)
            u = W.unit(e)
            w.plate(e, W.unit(u + s * math.sin(3 * j)), turned(u, F + s * 0.4 * math.cos(2 * j)), (12, 5, 23), C if j % 4 else W.BLUE)
    for lane in range(13):                                        # and over the wall, and all down the hill
        z = (lane - 6) * 0.105
        for j in range(21):
            t = 0.30 + 0.112 * j + 0.05 * (lane % 2)
            h = 215 + 30 * math.sin(0.9 * lane) - 6.2 * j + 26 * math.sin(0.55 * j + 0.8 * lane)
            q = z * (1 + 0.05 * j) + 0.05 * math.sin(0.5 * j + lane)
            d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
            e = (UP * math.cos(t + 0.02) + F * math.sin(t + 0.02)) * math.cos(q) + S * math.sin(q)
            if (j * 5 + lane * 3) % 4 == 0:
                continue
            w.part = "wind"
            w.plate(d * (R + h), W.unit(d + S * 0.5 * math.sin(j + lane)), turned(d, e - d), (11, 5, 34 - j * 0.6), C if lane % 3 else W.BLUE)
    d = spot(3.0, 0.10)                                           # and that is bread
    for h in range(5):
        w.part = "grain"
        hoop(w, UP * (top + 14 + 15 * h) , UP, F, 58 - 12 * h, 11 - 2 * h if h < 4 else 4, 24, 13, (C,), 0.75)


def neighbours(w):
    n = 0
    for i in range(96):
        z = 0.80 - 1.74 * (i + 0.5) / 96
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        q = math.acos(max(-1.0, min(1.0, z)))
        c = d * (rise(d) + 3)
        f = turned(d, F + S * 0.4 * math.sin(i))
        s = np.cross(d, f)
        if q < 0.70:
            continue
        if q < 1.56:
            if i % 3 == 0:                                        # a tree like a feather
                w.part = "cypress"
                for h in range(4):
                    r = (13, 17, 14, 8)[h]
                    for m in range(3):
                        g = math.tau * m / 3 + h
                        o = f * math.cos(g) + s * math.sin(g)
                        w.plate(c + o * r * 0.62 + d * (24 + 34 * h), o, d, (r * 1.7, 8, 36), A)
            else:                                                 # stood up to dry
                w.part = "sheaf"
                for m in range(5):
                    g = math.tau * m / 5
                    o = f * math.cos(g) + s * math.sin(g)
                    v = W.unit(d - o * 0.34)
                    w.plate(c + o * 13 + d * 25, np.cross(v, s if abs(v @ s) < 0.8 else f), v, (12, 11, 50), C if m % 2 else B)
            continue
        n += 1
        tall = (54, 80, 66)[n % 3]
        w.part = "house"
        for m in (-1, 1):
            w.plate(c + s * m * 32 + d * tall * 0.5, s, d, (66, 8, tall), W.BLUE)
            w.plate(c + f * m * 34 + d * tall * 0.5, f, d, (56, 8, tall), W.BLUE)
            w.part = "door"
            w.plate(c + f * m * 40 + d * 22 - s * 8, f, d, (20, 6, 38), A if n % 2 else B)
            w.part = "house"
        w.part = "roof"
        w.plate(c + d * (tall + 5), d, f, (76, 9, 80), B if n % 2 else W.BLUE)
        if n % 2:                                                 # it is in her hair
            person(w, c + d * (tall + 10), d, turned(d, UP), A if n % 4 == 1 else B, C, (2.6, 2.6) if n % 4 == 1 else (2.7, 0.4), 0.85)


def hill(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 0.50:
            return None
        if q < 1.58:
            edge = ((q - 0.56) / 0.17) % 1.0
            return ("terrace", B if edge > 0.72 else A if (i + h) % 4 == 0 else W.BLUE, (i + 2 * h) % 3 == 0 and 0.2 < edge < 0.7, 0)
        return ("yard", W.BLUE if (i + h) % 4 else C, (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    threshing(w)
    throwing(w)
    neighbours(w)
    hill(w)
    core(w)
    air.fill(w, "broom", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="barrel")
    land.first(w, "man", "horns", "yoke", "board", "ox", "fork", "grain", "corn", "chaff", "wind", "sheaf", "cypress", "door", "roof", "house", "kerb", "floor", "terrace", "yard", "core")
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
    "whole": look(S * 760 + UP * 700 - F * 120, UP * 480 + F * 120, 104, UP),
    "floor": look(UP * (R + 210) - F * 330 + S * 120, UP * (R + 120) + F * 60, 104, UP),
    "oxen": look(spot(0.35, 0.44) * (R + 150), spot(1.45, 0.24) * (R + 95), 104, UP),
    "wind": look(W.unit(UP * 0.9 + F * 0.42) * (R + 150), W.unit(UP * 0.3 + F * 0.95) * (R + 160), 104, W.unit(UP * 0.7 + F * 0.7)),
    "village": look(F * 860 - UP * 460, F * 330 - UP * 160, 104, UP),
    "far": look(-S * 900 + F * 460 + UP * 380, UP * 180, 104, UP),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Sittinggiant", "cytoplasm": ("Threshing", "streams"), "sky": "Intothewind"}
FLORA = [
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panda", "Mass", 2), ("Rupicola", "Space", 4), ("Manis", "Time", 4), ("Myrmecobius", "Charge", 4), ("Ankylosaur", "Time", 2))]
HIVES = []
