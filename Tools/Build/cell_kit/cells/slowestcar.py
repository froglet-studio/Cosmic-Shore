"""The slowest and biggest car in the world, carrying a rocket standing up, on a road made of river stones.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "slowestcar"
SEED = 3938
NAME = "Do Not Go Over the Bump"
DESCRIPTION = "It is taking the rocket to work. It is as big as a football pitch and it has got a man in each corner, and it goes at the speed of a duck. The rocket is standing up on top of it, as tall as thirty six houses, and it is not tied on. When they get to the hill the whole floor tips by itself so that the rocket does not notice. The road is made of little round stones from a river, because ordinary stones make sparks. It takes eight hours and there is a sandwich half way. All the crocodiles have come out of the ditch to look. Then it goes away again, very slowly, without the rocket, and somebody counts backwards. The rocket does the next hundred miles in two minutes. He was still parking."
ORIGIN = {
    "maker": "a rocket that could not walk",
    "today": "a car with a man in each corner",
    "needs": "a road with no bumps",
}
G0 = 456.0
H = W.frame([0.13, 0.97, 0.21], [0.96, -0.09, -0.26])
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


HERE, PAD, SHED = 0.55, 2.0, -0.95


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


def crawler(w):
    """It goes at the speed of a duck."""
    e, f = frame(HERE)
    s = np.cross(e, f)
    c = e * 492
    P = lambda x, y, z: c + f * x + e * y + s * z
    for x in (-1, 1):
        for z in (-1, 1):
            for g in (-1, 1):                                     # two tracks to a corner
                m = P(x * 112, 27, z * 106 + g * 25)
                w.part = "track"
                for i in range(5):
                    for y in (-1, 1):
                        w.plate(m + f * (-40 + 20 * i) + e * y * 24, e, s, (18, 9, 32), B if i % 2 else W.BLUE)
                for t in (-1, 1):
                    for b in (-0.75, 0, 0.75):
                        v = f * t * math.cos(b) + e * math.sin(b)
                        w.plate(m + f * t * 52 + v * 24, v, s, (16, 9, 32), B)
                w.plate(m, s, f, (32, 14, 88), A)
            w.part = "leg"
            w.plate(P(x * 112, 78, z * 106), f, e, (52, 52, 42), C)
            w.part = "cabin"                                      # a man in each corner
            for h in (0, 1):
                w.plate(P(x * 176, 122, z * 130) + s * (h * 2 - 1) * 19, s, f, (36, 7, 40), C)
            w.plate(P(x * 176, 145, z * 130), e, f, (46, 7, 46), A)
            w.part = "people"
            person(w, P(x * 150, 122, z * 150), e, f * x, A, W.BLUE, (2.6, 0.5), 0.6)
    for i in range(6):
        for j in range(5):
            w.part = "floor"
            w.plate(P(-137 + 55 * i, 108, -118 + 59 * j), e, f, (56, 20, 52), C if i in (0, 5) or j in (0, 4) else W.BLUE)


def rocket(w):
    """As tall as thirty-six houses, and not tied on."""
    e, f = frame(HERE)
    s = np.cross(e, f)
    B0 = e * 614
    sec = [(0, 44, C), (38, 44, W.BLUE), (76, 44, A), (114, 44, A), (152, 44, W.BLUE), (190, 44, C), (228, 38, A), (264, 33, A), (298, 33, W.BLUE), (332, 24, C), (364, 20, A), (394, 12, A), (420, 5, A)]
    for (y0, r0, hue), (y1, r1, _) in zip(sec, sec[1:]):
        n = 10 if r0 > 22 else 7
        for j in range(n):
            a = math.tau * j / n
            o = f * math.cos(a) + s * math.sin(a)
            w.part = "rocket"
            w.plate(B0 + e * (y0 + y1) / 2 + o * (r0 + r1) / 2, W.unit(o + e * (r0 - r1) / (y1 - y0)), e, (math.tau * min(r0, r1) / n * 0.97, 8, (y1 - y0) * 0.95), hue)
    for j in range(4):
        a = math.pi / 4 + math.pi / 2 * j
        o = f * math.cos(a) + s * math.sin(a)
        w.part = "fin"
        w.plate(B0 + o * 68 + e * 24, np.cross(e, o), W.unit(e + o * 0.4), (32, 8, 54), C)
        for g in range(6):
            q = math.tau * g / 6
            v = f * math.cos(q) + s * math.sin(q)
            w.part = "engine"
            w.plate(B0 + o * 27 - e * 12 + v * 12, W.unit(v - e * 0.3), e, (11, 5, 22), W.BLUE)
    T = B0 - f * 118                                              # and a red tower to hold its hand
    for h in range(11):
        for x in (-1, 1):
            for z in (-1, 1):
                w.part = "tower"
                w.plate(T + f * x * 24 + s * z * 24 + e * (20 + 40 * h), f, e, (11, 11, 38), C)
        for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            o = f * x + s * z
            w.plate(T + o * 24 + e * (40 + 40 * h), e, np.cross(e, o), (8, 8, 34), B)
            w.plate(T + o * 24 + e * (20 + 40 * h), o, W.unit(e + np.cross(e, o) * (1 if h % 2 else -1)), (6, 6, 42), W.BLUE)
        if h in (2, 5, 8):
            w.part = "arm"
            w.plate(T + f * (47 if h < 8 else 56) + e * (34 + 40 * h), e, f, (22, 13, 40 if h < 8 else 58), B)


def block_house(w, c, u, f, size, hue, rows, cols):
    s = np.cross(u, f)
    a, h, b = size
    for i in range(rows):
        y = h * (i + 0.5) / rows
        for z in (-1, 1):
            for j in range(cols):
                x = b * ((j + 0.5) / cols - 0.5)
                w.plate(c + u * y + s * z * a / 2 + f * x, s, f, (h / rows * 0.95, 10, b / cols * 0.95), hue if (i + j) % 3 else W.BLUE)
        for j in range(cols):
            x = a * ((j + 0.5) / cols - 0.5)
            w.plate(c + u * y - f * b / 2 + s * x, f, s, (h / rows * 0.95, 10, a / cols * 0.95), hue if (i + j) % 3 else W.BLUE)


def shed(w):
    """The biggest door in the world. There is weather in it."""
    e, f = frame(SHED)
    s = np.cross(e, f)
    c = e * 478
    w.part = "shed"
    block_house(w, c, e, f, (300, 400, 250), B, 8, 5)
    for z in (-1, 1):
        for i in range(8):
            w.plate(c + e * (25 + 50 * i) + f * 125 + s * z * 118, f, s, (47, 10, 58), C if i % 2 else W.BLUE)
    for i in range(4):
        for j in range(5):
            w.plate(c + e * 406 + f * (-94 + 62 * i) + s * (-120 + 60 * j), e, f, (57, 10, 59), B if (i + j) % 2 else A)
    w.part = "door"
    for i in range(3):
        w.plate(c + e * (380 - 26 * i) + f * (112 - 13 * i), f, s, (23, 8, 170), A)


def pad(w):
    """The floor tips by itself, so that the rocket does not notice."""
    e, f = frame(PAD)
    s = np.cross(e, f)
    for h in range(4):
        a = 330 - 46 * h
        c = e * (482 + 28 * h)
        for z in (-1, 1):
            w.part = "pad"
            for j in range(4):
                x = a * ((j + 0.5) / 4 - 0.5)
                w.plate(c + s * z * a / 2 + f * x, W.unit(s * z + e * 0.8), f, (38, 13, a / 4 * 0.95), W.BLUE if h % 2 else A)
                if not (z < 0 and j in (1, 2)):
                    w.plate(c + f * z * a / 2 + s * x, W.unit(f * z + e * 0.8), s, (38, 13, a / 4 * 0.95), W.BLUE if h % 2 else A)
    for i in range(5):                                            # the hill
        t = (i + 0.5) / 5
        w.part = "road"
        w.plate(e * (482 + 104 * t) - f * (268 - 180 * t), W.unit(e - f * 0.55), s, (39, 11, 140), C)
    for x in (-1, 0, 1):
        for z in (-1, 1):
            w.part = "pad"
            w.plate(e * 592 + f * x * 56 + s * z * 62, e, f, (56, 14, 53), W.BLUE if x else C)
    c = e * 482 + s * 236 + f * 60                                # a lot of water, on legs
    for j in range(6):
        o = f * math.cos(math.tau * j / 6) + s * math.sin(math.tau * j / 6)
        w.part = "tank"
        w.plate(c + o * 36 + e * 64, o, e, (9, 9, 150), W.BLUE)
        for y, r, t in ((158, 40, -0.6), (188, 48, 0.0), (216, 34, 0.9)):
            w.plate(c + o * r + e * y, W.unit(o + e * t), np.cross(e, o), (30, 9, math.tau * r / 6 * 0.93), A)
    c = e * 482 - s * 236                                         # somebody counts backwards
    w.part = "clock"
    w.plate(c + e * 62, f, s, (62, 12, 150), B)
    for k, g in enumerate(((1, 1, 0, 1, 1, 0, 1), (1, 1, 1, 1, 1, 1, 0))):
        for on, (x, y, flat) in zip(g, ((0, 1, 1), (1, 0.5, 0), (1, -0.5, 0), (0, -1, 1), (-1, -0.5, 0), (-1, 0.5, 0), (0, 0, 1))):
            if on:
                w.plate(c + e * (62 + y * 20) + s * ((1 if k else -1) * 32 + x * 14) - f * 10, f, s if flat else e, (6, 8, 21 if flat else 15), C)


def crocodiles(w):
    """They have all come out of the ditch to look."""
    for i in range(15):
        q = HERE - 0.75 + 0.115 * i
        z = 1 if i % 2 else -1
        e, g = frame(q)
        if -0.15 < q - HERE - 0.6 < -0.45:
            continue
        d = dirn(q, z * (0.50 + 0.03 * (i % 3)))
        f = W.unit(Y * -z - d * (Y * -z @ d))
        s = np.cross(d, f)
        c = d * 484
        w.part = "crocodile"
        for x, b, y in ((-34, 17, 10), (-8, 25, 13), (18, 23, 13)):
            w.plate(c + f * x + d * y, d, f, (b, 15, 24), A)
            w.plate(c + f * x + d * (y + 11), s, W.unit(d + f * 0.4), (6, 7, 9), C)
        w.plate(c + f * 48 + d * 9, W.unit(d - f * 0.05), f, (17, 7, 38), A)
        w.plate(c + f * 48 + d * 24, W.unit(d - f * 0.35), f, (17, 6, 38), A)
        for x in (-20, 14):
            for t in (-1, 1):
                w.plate(c + f * x + s * t * 21 + d * 4, d, W.unit(s * t + f * 0.4), (9, 7, 16), A)
        w.plate(c - f * 62 + d * 7, d, W.unit(-f + s * 0.4), (11, 9, 33), A)
        w.plate(c - f * 88 + s * 16 + d * 7, d, W.unit(-f + s * 1.0), (7, 7, 27), A)


def rise(d):
    a = abs(d @ Y)
    return 480 - 14 * smooth(0.34, 0.37, a) * (1 - smooth(0.50, 0.53, a)) + (6 * math.sin(6 * (d @ X)) * math.sin(5 * (d @ Z) + 1) if a > 0.55 else 0)


def road(w):
    n = 72
    for i in range(n):                                            # little round stones from a river
        e, s = frame(math.tau * (i + 0.5) / n)
        for z in (-1, 1):
            for g in range(2):
                w.part = "road"
                w.plate(e * 486 + Y * z * (78 + 44 * g), e, s, (42, 12, math.tau * 480 / n * 0.96), C if (i + g) % 2 else B)
        w.part = "grass"
        w.plate(e * 484 + Y * 0, e, s, (100, 9, math.tau * 480 / n * 0.96), W.BLUE)

    def paint(d, i, h):
        a = abs(d @ Y)
        if a < 0.31:
            return None
        if 0.35 < a < 0.52:
            return ("ditch", A if (i + h) % 2 else W.BLUE, False, 0)
        return ("grass", B if (i // 2 + h) % 2 else W.BLUE, a > 0.55 and (i + 2 * h) % 6 == 0, 0)
    ground(w, rise, 28, paint)
    for i in range(24):
        z = 1 if i % 2 else -1
        d = dirn(2.39996 * i, z * (0.66 + 0.07 * (i % 8)))
        round_tree(w, d * (rise(d) + 6), d, 0.8 + 0.4 * ((i * 0.618) % 1), (A, B)[i // 2 % 2])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rocket(w)
    crawler(w)
    pad(w)
    shed(w)
    crocodiles(w)
    road(w)
    core(w)
    air.fill(w, "star", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "people", "fin", "engine", "rocket", "arm", "tower", "cabin", "leg", "track", "floor", "clock", "tank", "pad", "door", "shed", "crocodile", "house", "roof", "trunk", "leaf", "road", "ditch", "grass", "core")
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
    "whole": look(frame(HERE + 0.35)[0] * 1010 + Y * 520, frame(HERE + 0.1)[0] * 520, 106, frame(HERE)[0]),
    "rocket": look(frame(HERE + 0.55)[0] * 760 + Y * 130, frame(HERE)[0] * 760, 106, frame(HERE)[0]),
    "corner": look(frame(HERE + 0.42)[0] * 545 + Y * 210, frame(HERE + 0.08)[0] * 545 + Y * 60, 104, frame(HERE)[0]),
    "shed": look(frame(SHED + 0.85)[0] * 700 + Y * 60, frame(SHED)[0] * 660, 106, frame(SHED + 0.3)[0]),
    "pad": look(frame(PAD - 0.75)[0] * 690 - Y * 60, frame(PAD)[0] * 560, 106, frame(PAD - 0.3)[0]),
    "far": look(frame(HERE + 3.4)[0] * 980 - Y * 420, Y * 0, 106, Y),
}
PARTS = {"nucleus": "Railway", "membrane": "Moonshot", "cytoplasm": ("Fireworks", "streams"), "sky": "Ithoughtitwasfifty"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Diplodocus", "Space", 2), ("Pachycephalosaurus", "Mass", 2), ("Kudu", "Time", 2), ("Protoceratops", "Charge", 2), ("Rupicola", "Charge", 4))]
HIVES = []
