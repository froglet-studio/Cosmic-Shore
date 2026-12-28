"""Four people asleep in little tents that are hanging on a cliff, half a mile up, and three more days to go.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "donotrollover"
SEED = 4324
NAME = "Do Not Roll Over in the Night"
DESCRIPTION = "It takes a week to climb, so you have to stop somewhere, and there is nowhere. So you hang your bed on a nail. There are four of them tonight, one above the other, with lamps on inside, and one has a flute. Your boots are tied to you. Your spoon is tied to you. If you drop your trousers they will be in the valley in fifteen seconds. Somebody above is still climbing with a light on their head, because they said that they would just do this next bit. Down there you can see the campsite. Fly up the rope from one bed to the next, round the corner of the rock to the climber, and straight down to the river"
ORIGIN = {
    "maker": "somebody who could not find anywhere flat",
    "today": "four beds and four nails",
    "needs": "three more days",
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


def P(x, z, y):
    return UP * (R + y) + F * x + S * z


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    a = math.atan2(d @ S, d @ F)
    return R + 6 + 20 * smooth(1.0, 1.6, q) * (1 + math.sin(4 * a + 4 * q))


def river(d):
    x, z = float(d @ F), float(d @ S)
    return abs(x - 0.52 - 0.12 * math.sin(4 * z)) < 0.085 and d @ UP > -0.55


def bulge(z, y):
    return 26 * math.sin(0.011 * z + 0.7) + 20 * math.sin(0.016 * y + 0.013 * z) + 0.10 * (y - 300) - 40


def cliff(w):
    step = 56
    for i in range(-6, 7):
        for j in range(12):
            z, y = step * (i + 0.5 * (j % 2)), 24 + step * j
            top = 690 - 0.55 * abs(z + 60) + 26 * math.sin(0.03 * z)
            if y > top - 20:
                continue
            for g in (1, -1):
                x = bulge(z, y) if g > 0 else -150 - 0.34 * (690 - y) + 20 * math.sin(0.02 * z + 0.01 * y)
                o = P(x, z, y)
                if float(np.linalg.norm(o)) < R + 10:
                    continue
                n = W.unit(F * g + S * 0.22 * math.sin(2.3 * i + 1.1 * j) + UP * (0.18 * math.sin(1.7 * i - 2 * j) + (0.34 if g < 0 else 0)))
                w.part = "rock"
                w.plate(o, n, W.unit(UP - n * (UP @ n)), (step * 0.94, 17, step * 0.96), W.BLUE if (2 * i + 3 * j) % 9 == 0 else B)
    for g in (-1, 1):                                             # round the corner of the rock
        for j in range(12):
            for k in range(3):
                y = 24 + step * j
                z = 366 if g > 0 else -366
                x = bulge(z, y) - 34 - 56 * k
                if y > 690 - 0.55 * abs(z + 60) - 30:
                    continue
                w.plate(P(x, z - g * 8, y), W.unit(S * g + F * 0.2 * math.sin(j + 2 * k)), UP, (step * 0.92, 17, step * 0.95), B if (j + k) % 5 else W.BLUE)
    w.part = "crack"
    for j in range(30):
        y = 40 + 21 * j
        z = -60 + 30 * math.sin(0.02 * y) + 9 * math.sin(0.5 * j)
        w.plate(P(bulge(z, y) + 15, z, y), F, W.unit(UP + S * 0.3 * math.cos(0.02 * y)), (9, 6, 19), A)


BEDS = [(-160, 150), (40, 262), (-120, 384), (90, 500)]


def bed(w, z, y, k):
    # so you hang your bed on a nail
    x = bulge(z, y) + 20
    c = P(x + 40, z, y)
    w.part = "frame"
    for g in (-1, 1):
        w.plate(c + F * 38 * g, UP, S, (9, 9, 152), W.BLUE)
        w.plate(c + S * 78 * g, UP, F, (9, 9, 68), W.BLUE)
    w.plate(c, UP, S, (62, 6, 142), C)
    nail = P(bulge(z, y + 128) + 24, z, y + 128)
    w.part = "strap"
    for g in (-1, 1):
        for u in (-1, 1):
            stick(w, nail, c + F * 38 * u + S * 76 * g, 5, 5, W.BLUE)
    w.part = "fly"                                                # with lamps on inside
    for g in (-1, 1):
        a, b = c + S * 74 * g + UP * 8, nail - UP * 18
        v = b - a
        for h in range(3):
            w.plate(a + v * (h + 0.5) / 3 + F * 4, W.unit(np.cross(v, F) * -g), W.unit(v), (62 * (1 - 0.27 * h), 6, float(np.linalg.norm(v)) / 3 * 0.94), C)
    w.part = "lamp"
    w.plate(c + UP * 74, F, UP, (13, 13, 17), W.BLUE)
    w.part = "bag"
    if k % 2:                                                     # one has a flute
        w.plate(c + UP * 13 - S * 30, UP, S, (32, 15, 74), A)
        person(w, c + UP * 8 + S * 14, UP, F, A, B, (1.5, 1.4), 0.66)
        w.part = "flute"
        w.plate(c + UP * 62 + S * 32 + F * 14, F, S, (5, 5, 44), W.BLUE)
    else:
        w.plate(c + UP * 14 - S * 12, UP, S, (34, 17, 96), A)
        w.part = "head"
        w.plate(c + UP * 18 + S * 50, UP, S, (18, 17, 20), C)
        w.part = "hat"
        w.plate(c + UP * 19 + S * 64, S, UP, (15, 11, 15), B)
    w.part = "boot"
    for g in range(3):
        w.plate(c + S * (28 * g - 28) + F * 46 - UP * (26 + 9 * g), F, UP, (10, 13, 18), (A, C, W.BLUE)[g])
        stick(w, c + S * (28 * g - 28) + F * 46 - UP * 4, c + S * (28 * g - 28) + F * 46 - UP * (16 + 9 * g), 4, 4, W.BLUE)


def beds(w):
    for k, (z, y) in enumerate(BEDS):
        bed(w, z, y, k)
    w.part = "haul"                                               # a week of dinners
    for k, (z, y) in enumerate(BEDS[1:3]):
        q = z + 118 * (1 if k else -1) * -1
        c = P(bulge(q, y - 50) + 44, q, y - 50)
        hoop(w, c, UP, F, 21, 8, 60, 8, (A,))
        stick(w, c + UP * 30, c + UP * 96 - F * 16, 5, 5, W.BLUE)
    w.part = "rope"
    pts = [(-160, 290), (40, 400), (-120, 520), (90, 640)]
    last = P(bulge(-70, 60) + 26, -70, 60)
    for z, y in pts:
        n = P(bulge(z, y - 6) + 24, z, y - 6)
        for h in range(5):
            w.plate(last + (n - last) * (h + 0.5) / 5 - UP * 8 * math.sin(math.pi * (h + 0.5) / 5), F, W.unit(n - last), (6, 6, float(np.linalg.norm(n - last)) / 5 * 0.94), C)
        last = n
    z, y = -95, 520                                               # they would just do this next bit
    c = P(bulge(z, y) + 38, z, y)
    w.part = "leg"
    for g, (a, b) in ((-1, (26, -44)), (1, (30, -20))):
        stick(w, c + S * 9 * g, c + S * a * g + UP * b * 0.5 + F * 16, 14, 14, W.BLUE)
        stick(w, c + S * a * g + UP * b * 0.5 + F * 16, c + S * (a - 4) * g + UP * (b - 24) - F * 8, 12, 12, W.BLUE)
    w.part = "man"
    w.plate(c + UP * 28, W.unit(F + UP * 0.1), UP, (38, 21, 52), A)
    w.part = "arm"
    for g, (a, b) in ((-1, (30, 104)), (1, (42, 72))):
        stick(w, c + S * 18 * g + UP * 48, c + S * a * g + UP * b * 0.82 + F * 9, 10, 10, C)
        stick(w, c + S * a * g + UP * b * 0.82 + F * 9, c + S * (a - 8) * g + UP * (b + 14) - F * 10, 9, 9, C)
    w.part = "head"
    w.plate(c + UP * 67 + F * 4, F, UP, (20, 21, 22), C)
    w.part = "hat"
    w.plate(c + UP * 83 + F * 4, UP, F, (25, 11, 27), B)
    w.part = "beam"
    v = W.unit(UP * 0.75 + S * 0.42 + F * 0.45)
    for r in range(3):
        for i in range(6):
            a = math.tau * i / 6
            e = W.unit(np.cross(v, F))
            o = e * math.cos(a) + np.cross(v, e) * math.sin(a)
            w.plate(c + UP * 88 + F * 16 + v * (24 + 38 * r) + o * (5 + 10 * r), W.unit(o - v * 0.26), W.unit(v + o * 0.26), (8 + 5 * r, 5, 32), W.BLUE)


def valley(w):
    made = []
    k = 0
    for i in range(620):
        d = spot(2.399963 * i, math.acos(1 - 1.98 * (i + 0.5) / 620))
        x, z = d @ F, d @ S
        if any(river(W.unit(d + F * g)) for g in (-0.09, 0, 0.09)) or any(d @ e > 0.9835 for e in made):
            continue
        if abs(z) < 0.80 and -0.88 < x < 0.20 and d @ UP > 0:
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if 0.20 < x < 0.42 and d @ UP > 0.4 or k % 11 == 0:       # you can see the campsite
            hue = (C, A)[k % 2]
            w.part = "tent"
            for g in (-1, 1):
                w.plate(c + d * 27 + s * 21 * g, W.unit(s * g + d * 0.72), f, (62, 7, 74), hue)
            w.part = "fire"
            for g in range(4):
                a = math.tau * g / 4
                w.plate(c + f * 74 + (f * math.cos(a) + s * math.sin(a)) * 9 + d * 16, f * math.cos(a) + s * math.sin(a), W.unit(d - (f * math.cos(a) + s * math.sin(a)) * 0.35), (10, 6, 31), C)
            person(w, c + f * 74 + s * 46, d, -s, (A, W.BLUE)[k % 2], B, (1.2, 0.5), 0.8)
            continue
        z = 0.85 + 0.5 * ((k * 0.618) % 1)
        w.part = "trunk"
        stick(w, c, c + d * 32 * z, 11, 11, C)
        w.part = "pine"
        for h in range(4):
            hoop(w, c + d * (42 + 29 * h) * z, d, f, (32 - 7 * h) * z, 7, 34 * z, 7, (A,), 0.8)


def floor(w):
    def paint(d, i, h):
        if river(d):
            return ("river", A, False, 0)
        return ("grass", (C, W.BLUE, B)[(i + h) % 3], (i + 2 * h) % 3 == 0 and d @ UP < 0.4, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    beds(w)
    cliff(w)
    valley(w)
    floor(w)
    core(w)
    air.fill(w, "pillow", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="lantern")
    land.first(w, "flute", "boot", "lamp", "bag", "hat", "head", "arm", "leg", "man", "strap", "frame", "fly", "rope", "haul", "beam", "crack", "rock", "fire", "tent", "trunk", "pine", "river", "grass", "core")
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
    "whole": look(F * 960 + S * 300 + UP * 760, UP * 700, 104, UP),
    "bed": look(P(330, 130, 330), P(20, -20, 300), 104, UP),
    "up": look(P(210, -190, 90), P(30, -30, 420), 104, UP),
    "climber": look(P(250, 30, 590), P(0, -90, 545), 104, UP),
    "down": look(P(190, 110, 640), P(120, -40, 60), 104, F),
    "far": look(-F * 760 + S * 760 + UP * 620, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Marquees", "membrane": "Climbers", "cytoplasm": ("Midnight", "even"), "sky": "Comeforsomebody"}
FLORA = [
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "BleedingHeart", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bathypterois", "Time", 4), ("SeaAngel", "Charge", 4), ("Firefish", "Space", 4), ("Tyrannosaurus", "Mass", 2), ("MoonMoth", "Space", 4))]
HIVES = []
