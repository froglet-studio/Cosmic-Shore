"""Children going to school in washing tubs, because the whole village stands on legs in a lake.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "takethetub"
SEED = 4279
NAME = "Take the Tub and Come Straight Home"
DESCRIPTION = "There is no ground here at all. The houses, the shop, the pigs and the football pitch are all up on poles in the water, and when you are five you get a washing tub and a stick. At eight in the morning there are forty tubs going the same way, some of them backwards, and the teacher is standing on the steps with a bell. The shop comes round in a long thin boat full of pumpkins. Fly along the water between the poles with the tubs, under the houses, and in at the door of the school"
ORIGIN = {
    "maker": "somebody who could not find any ground",
    "today": "poles, planks, and forty washing tubs",
    "needs": "a bell at eight o'clock",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.34], [0.92, 0.20, 0.34])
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


FLOOR = 96.0


def rise(d):
    return R + 6 + 5 * math.sin(11 * d @ F + 3 * math.sin(5 * d @ S))


def legs(w, c, d, f, x, z, top=FLOOR):
    s = np.cross(d, f)
    w.part = "leg"
    for m in (-1, 1):
        for g in (-1, 1):
            stick(w, c + f * m * x + s * g * z, c + f * m * x * 0.94 + s * g * z * 0.94 + d * (top - 6), 10, 10, C)


def hut(w, d, f, hue, roof, n):
    s = np.cross(d, f)
    c = d * R
    legs(w, c, d, f, 42, 52)
    w.part = "steps"
    for j in range(4):
        w.plate(c + f * (92 - 10 * j) + d * (22 + 20 * j) + s * 18, d, s, (15, 7, 28), C)
    w.part = "floor"
    w.plate(c + d * FLOOR + f * 6, d, s, (112, 9, 128), C)
    w.part = "door"
    w.plate(c + f * 38 + s * 18 + d * (FLOOR + 25), f, d, (21, 6, 40), A if hue != A else C)
    w.plate(c + f * 38 - s * 20 + d * (FLOOR + 30), f, d, (20, 6, 20), C)
    w.part = "wall"
    for m in (-1, 1):
        w.plate(c + f * m * 32 + d * (FLOOR + 27), f, s, (46, 8, 88), hue)
        w.plate(c + s * m * 45 + d * (FLOOR + 27), s, f, (46, 8, 56), hue)
    w.part = "roof"
    for m in (-1, 1):
        for r in range(2):
            for j in (-1, 1):
                w.plate(c + f * m * (40 - 25 * r) + s * j * 28 + d * (FLOOR + 57 + 23 * r), W.unit(d + f * m * 0.9), s, (33, 8, 54), roof if (r + n) % 2 or r else W.BLUE)
    if n % 3 == 0:
        w.part = "wash"                                           # and it goes straight in the lake to rinse
        for m in (-1, 1):
            stick(w, c + s * (62 if m > 0 else 150) + f * 30, c + s * (62 if m > 0 else 150) + f * 30 + d * 140, 7, 7, W.BLUE)
        for j in range(3):
            w.plate(c + s * (82 + 24 * j) + f * 30 + d * 118, f, d, (19, 5, 32), (A, B, W.BLUE)[j])


def school(w):
    d = UP
    f = F
    s = np.cross(d, f)
    c = d * R
    w.part = "leg"
    for x in (-88, 0, 88):
        for z in (-134, -46, 46, 134):
            stick(w, c + f * x + s * z - d * 14, c + f * x + s * z + d * (FLOOR + 24), 13, 13, C)
    b = c + d * (FLOOR + 30)
    w.part = "floor"
    for x in range(4):
        for z in range(5):
            w.plate(b + f * (58 * x - 72) + s * (66 * z - 132), d, f, (63, 10, 55), W.BLUE)
    w.part = "steps"
    for j in range(7):
        w.plate(c + f * (222 - 13 * j) + d * (8 + 18 * j) - d * 20 * (1 - j / 7), d, s, (19, 8, 88), C)
    w.part = "door"
    w.plate(b + f * 72 + d * 36, f, d, (38, 6, 60), W.BLUE)
    w.part = "wall"
    for m in (-1, 1):
        for z in range(5):
            if m > 0 and z == 2:
                continue
            w.plate(b + f * m * 72 + s * (62 * z - 124) + d * 16, f, s, (24, 9, 59), C)
            w.plate(b + f * m * 72 + s * (62 * z - 124) + d * 64, f, s, (18, 9, 59), C)
            for g in (-1, 1):
                w.plate(b + f * m * 72 + s * (62 * z - 124 + g * 25) + d * 41, f, d, (9, 8, 24), C)
        for x in range(3):
            w.plate(b + s * m * 154 + f * (46 * x - 46) + d * 40, s, f, (68, 9, 43), C)
    w.part = "roof"
    for m in (-1, 1):
        for r in range(3):
            for z in range(5):
                w.plate(b + f * m * (88 - 32 * r) + s * (70 * z - 140) + d * (88 + 25 * r), W.unit(d + f * m * 0.8), s, (39, 9, 67), B if (r + z) % 4 else W.BLUE)
    w.part = "bell"                                               # that is eight o'clock
    for m in (-1, 1):
        stick(w, b + f * 40 + s * m * 26 + d * 130, b + f * 40 + s * m * 26 + d * 214, 9, 9, C)
    w.plate(b + f * 40 + d * 216, d, s, (12, 11, 76), C)
    hoop(w, b + f * 40 + d * 178, W.unit(d + s * 0.4), f, 18, 7, 30, 7, (A,), -0.4)
    person(w, b + f * 112 - s * 40 + d * 6, d, f, A, B, (2.7, 0.7), 1.25)
    for i, z in enumerate((-116, 60, 104)):
        person(w, b + f * 100 + s * z + d * 6, d, f if i else -f, (W.BLUE, B, A)[i], C, (0.5, 1.6), 0.72)


def tub(w, d, f, i, k=1.0):
    s = np.cross(d, f)
    c = d * (R + 12)
    lean = W.unit(d + s * 0.16 * math.sin(3 * i) + f * 0.1 * math.cos(2 * i))
    w.part = "tub"
    hoop(w, c + lean * 14 * k, lean, f, 36 * k, 9, 31 * k, 8 * k, (C, C, W.BLUE) if i % 3 else (B, B, W.BLUE), 0.3)
    w.plate(c + lean * 2 * k, lean, f, (44 * k, 7 * k, 44 * k), W.BLUE)
    g = f if i % 5 else -f                                        # some of them backwards
    person(w, c + lean * 6 * k - g * 6, lean, g, (A, B, W.BLUE)[i % 3] if i % 3 else A, (B, C, A)[(i // 2) % 3], (1.2, 1.2), 0.74 * k)
    w.part = "stick"
    a = c + lean * 62 * k + g * 22 * k + s * 12 * k
    e = c + g * 52 * k - s * 52 * k - d * 4
    stick(w, a, e, 6, 6, W.BLUE)
    w.plate(e, W.unit(g + d * 0.2), W.unit(e - a), (15, 5, 26), C)


LANES = 5


def lane(k, q):
    return spot(math.tau * k / LANES + 0.55 * (q - 0.5) + 0.16 * math.sin(4 * q), q)


def tubs(w):
    n = 0
    for k in range(LANES):
        for i in range(9):
            q = 0.50 + 0.21 * i + 0.05 * math.sin(3 * i + k)
            d = lane(k, q)
            f = turned(d, lane(k, q - 0.05) - d)
            d = W.unit(d + np.cross(d, f) * 0.05 * (-1) ** i)
            n += 1
            tub(w, d, turned(d, f), n, 1.25)


def near_lane(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    if q < 0.3:
        return 0.0
    return min(float(np.linalg.norm(d - lane(k, q))) for k in range(LANES))


def village(w):
    made = [UP]
    n = 0
    for i in range(420):
        z = 0.84 - 1.80 * (i + 0.5) / 420
        d = spot(2.399963 * i + 0.4, math.acos(z))
        if near_lane(d) < 0.25 or any(d @ e > (0.80 if e is UP else 0.925) for e in made):
            continue
        made.append(d)
        n += 1
        f = turned(d, UP + 0.6 * np.cross(UP, d) * math.sin(n))
        s = np.cross(d, f)
        c = d * R
        k = n % 7
        if k == 3:                                                # nobody has ever got the ball back
            legs(w, c, d, f, 62, 92)
            legs(w, c, d, f, 8, 92)
            w.part = "pitch"
            for x in (-1, 0, 1):
                for z in range(4):
                    w.plate(c + d * FLOOR + f * 48 * x + s * (54 * z - 81), d, f, (52, 9, 46), A if (x + z) % 2 else W.BLUE)
            for m in (-1, 1):
                for g in (-1, 1):
                    w.plate(c + d * (FLOOR + 28) + s * m * 100 + f * g * 26, s, d, (7, 7, 48), C)
                w.plate(c + d * (FLOOR + 54) + s * m * 100, d, f, (7, 7, 60), C)
            for j in range(4):
                g = c + d * (FLOOR + 5) + f * (30 * math.sin(2 * j + n)) + s * (44 * j - 66)
                person(w, g, d, s if j % 2 else -s, (B, C)[j % 2], (C, B)[j % 2], (1.7, 0.5), 0.6)
        elif k == 5:                                              # the pigs have the best view
            legs(w, c, d, f, 40, 48)
            w.part = "floor"
            w.plate(c + d * FLOOR, d, s, (100, 9, 116), C)
            w.part = "rail"
            for m in (-1, 1):
                for h in (18, 36):
                    w.plate(c + d * (FLOOR + h) + f * m * 48, f, s, (8, 6, 112), W.BLUE)
                    w.plate(c + d * (FLOOR + h) + s * m * 56, s, f, (8, 6, 92), W.BLUE)
            for j in range(3):
                w.part = "pig"
                p = c + d * (FLOOR + 21) + f * (22 * (j - 1)) + s * 26 * math.sin(3 * j + n)
                w.plate(p, d, s, (21, 21, 37), B)
                w.plate(p + s * 24, s, d, (15, 13, 15), B)
                w.plate(p + s * 33, s, d, (7, 6, 7), C)
        else:
            hut(w, d, f, W.BLUE if n % 2 else A, B, n)
    for i, (k, q) in enumerate(((0, 0.92), (2, 1.36), (4, 1.8))):  # and the shop has come round
        d = lane(k, q)
        f = turned(d, lane(k, q + 0.05) - d)
        d = W.unit(d + np.cross(d, f) * 0.155)
        f = turned(d, f)
        s = np.cross(d, f)
        c = d * (R + 14)
        w.part = "shop"
        for j in range(6):
            x = 34 * j - 85
            y = (15, 23, 26, 26, 23, 15)[j]
            up = 14 if j in (0, 5) else 0
            for m in (-1, 1):
                w.plate(c + f * x + s * m * y + d * (10 + up), W.unit(s * m - d * 0.3), f, (24, 7, 33), B)
            w.plate(c + f * x + d * up * 0.7, d, f, (2 * y, 7, 32), W.BLUE)
            if 0 < j < 4:
                w.part = "pumpkin"
                for m in (-1, 1):
                    w.plate(c + f * x + s * m * 11 + d * 18, W.unit(d + f * 0.3), f, (19, 19, 19), C)
                w.plate(c + f * x + d * 35, d, W.unit(f + s), (18, 17, 18), C)
                w.part = "shop"
        person(w, c + f * 52 + d * 6, d, f, A, C, (1.4, 1.0), 0.85)


def lake(w):
    def paint(d, i, h):
        v = math.sin(11 * d @ F + 3 * math.sin(5 * d @ S))
        return ("lake", W.BLUE if v > 0.55 or near_lane(d) < 0.13 and v > -0.3 else A if v > -0.8 else B, (i + 2 * h) % 2 == 0 and d @ UP < 0.75, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    school(w)
    tubs(w)
    village(w)
    lake(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="book")
    land.first(w, "hat", "stick", "man", "bell", "door", "pumpkin", "pig", "wash", "steps", "tub", "shop", "rail", "wall", "roof", "floor", "pitch", "leg", "lake", "core")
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
    "whole": look(F * 780 - S * 380 + UP * 880, UP * 480, 104, UP),
    "tubs": look(lane(0, 1.02) * (R + 150), lane(0, 0.40) * (R + 90), 104, lane(0, 0.8)),
    "under": look(UP * (R + 48) - F * 170 + S * 14, UP * (R + 70) + F * 190, 104, UP),
    "teacher": look(UP * (R + 210) + F * 350 - S * 60, UP * (R + 170), 104, UP),
    "village": look(lane(2, 1.6) * (R + 260), lane(2, 1.1) * (R + 40), 104, lane(2, 1.3)),
    "far": look(-F * 900 + S * 460 + UP * 420, UP * 220, 104, UP),
}
PARTS = {"nucleus": "Suds", "membrane": "Oldshoe", "cytoplasm": ("Schoolroom", "layers"), "sky": "Rushes"}
FLORA = [
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Charge", 4), ("Greyhound", "Space", 4), ("PeacockSpider", "Mass", 4), ("ViolinBeetle", "Time", 4), ("Spoonbill", "Time", 3))]
HIVES = []
