"""A great mosque made of mud, with rows of beams sticking out of it to climb on, on the one day of the year when everybody mends it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "beamsforstanding"
SEED = 3897
NAME = "The Beams Are for Standing On"
DESCRIPTION = "It is made of mud. It is the biggest thing in the world that is, and it has been here for seven hundred years, and every time it rains some of it goes down the street. So one day a year everybody gets up in the dark, and there is a drum, and they run. The boys have been treading the mud for a month. The girls bring the water. The men go up the walls on the beams, which have been left sticking out for them since the beginning, and slap it back on by the handful. It is all over by lunch, and nobody is clean. An old man sits down below in a clean robe and says that it was done better when he was up there. He is right. It always was."
ORIGIN = {
    "maker": "a river that leaves mud, and a town that likes a race",
    "today": "a wall that is put back every year",
    "needs": "rain, and then everybody",
}
G0 = 456.0
H = W.frame([0.10, 0.97, 0.22], [0.97, -0.05, -0.23])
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


FLOOR, WALL = -330.0, 150.0                                       # how low the square is, and how high the wall
TOWERS = (0.0, math.tau / 3, 2 * math.tau / 3)


def swell(q):
    """The wall goes in and out all the way round, like a curtain, because it has buttresses."""
    return 556 + 26 * abs(math.cos(10.5 * q)) ** 0.6


def tower(q):
    a = min(abs(math.atan2(math.sin(q - t), math.cos(q - t))) for t in TOWERS)
    return smooth(0.27, 0.20, a), a


def flat(q, r, y):
    return frame(q)[0] * r + Y * y


def wall(w):
    n = 126
    rows = 15
    for h in range(rows):
        for i in range(n):
            q = math.tau * i / n
            k, a = tower(q)
            y = FLOOR + (WALL - FLOOR) * (h + 0.5) / rows
            lean = 40 * (1 - (h + 0.5) / rows)
            r = swell(q) + lean + 46 * k
            r1, r2 = swell(q - 0.02) + 46 * tower(q - 0.02)[0], swell(q + 0.02) + 46 * tower(q + 0.02)[0]
            e, s = frame(q)
            t = W.unit(s * r * 0.04 + e * (r2 - r1))
            u = np.cross(t, Y)
            u = u if u @ e > 0 else -u
            u = W.unit(u + Y * 0.08)
            wet = math.sin(3 * q + 0.9) + 0.35 * math.sin(11 * q) > (h - rows * 0.4) / 5   # as far as they have got
            w.part = "wall"
            w.plate(e * r + Y * y, u, t, ((WALL - FLOOR) / rows * 0.96, 16, math.tau * r / n * 0.97 * math.sqrt(1 + ((r2 - r1) / (0.04 * r)) ** 2)), C if wet else W.BLUE)
    for i in range(42):                                           # a point on every buttress, and an ostrich egg on every point
        q = math.tau * i / 42 + math.tau / 84 * 0
        if tower(q)[0] > 0.1:
            continue
        r = 566
        w.part = "point"
        for h in range(4):
            w.plate(flat(q, r, WALL + 12 + 22 * h), frame(q)[0], Y, (42 - 10 * h, 34 - 8 * h, 21), W.BLUE if h % 2 else C)
        w.part = "egg"
        w.plate(flat(q, r, WALL + 103), frame(q)[0], Y, (13, 13, 18), A)


def minarets(w):
    for k, t in enumerate(TOWERS):
        e, s = frame(t)
        c = e * 560
        w.part = "minaret"
        for h in range(13):
            y = WALL + 15 + 30 * h
            a = 108 - 5.8 * h
            for x, z, u in ((1, 0, e), (0, 1, s), (0, -1, -s)):
                v = np.cross(Y, u)
                for j in (-1, 1):
                    w.plate(c + u * (a * 0.62) + v * j * a * 0.31 + Y * y, W.unit(u + Y * 0.19), Y, (a * 0.58, 13, 29), (C if h % 4 == 3 else W.BLUE))
            if h < 12 and h % 2 == 0:
                w.plate(c - e * (a * 0.50) + Y * y, -e, Y, (a * 1.0, 13, 58), W.BLUE)
        w.part = "point"
        for j in range(4):
            w.plate(c + Y * (WALL + 402 + 24 * j), e, Y, (56 - 13 * j, 56 - 13 * j, 23), C)
        w.part = "egg"
        w.plate(c + Y * (WALL + 505), e, Y, (22, 22, 30), A)
        w.part = "beam"
        for h in range(6):
            y = WALL + 45 + 60 * h
            a = 108 - 11.6 * (h + 0.5)
            for u, v in ((e, s), (s, e), (-s, e)):
                for j in (-1, 0, 1):
                    p = c + u * (a * 0.62 + 24) + v * j * a * 0.36 + Y * y
                    w.plate(p, Y, u, (10, 10, 46), B)


def beams(w):
    """Bundles of palm sticks, in rows, which is why it looks like a hedgehog."""
    for h in range(5):
        y = FLOOR + 110 + 82 * h
        n = 84
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            k = tower(q)[0]
            if 0.02 < k < 0.98:
                continue
            r = swell(q) + 46 * k + 40 * (1 - (y - FLOOR) / (WALL - FLOOR))
            e = frame(q)[0]
            w.part = "beam"
            w.plate(e * (r + 30) + Y * y, Y, e, (9, 9, 50), B)


def climbers(w):
    n = 0
    for h in range(5):
        y = FLOOR + 110 + 82 * h
        for i in range(84):
            if (i * 5 + h * 3) % 13:
                continue
            q = math.tau * (i + 0.5) / 84
            k = tower(q)[0]
            if 0.02 < k < 0.98:
                continue
            r = swell(q) + 46 * k + 40 * (1 - (y - FLOOR) / (WALL - FLOOR)) + 38
            n += 1
            e, s = frame(q)
            w.part = "people"
            person(w, e * r + Y * (y + 7), Y, -e, (A, B, W.BLUE)[n % 3], (B, A, C)[n % 3], (2.6, 1.2), 0.70)


def square(w):
    """The market, which has been cleared, and is full."""
    for k in range(8):
        r = 668 + 48 * k
        n = round(math.tau * r / 74)
        for i in range(n):
            q = math.tau * (i + 0.5 * (k % 2)) / n
            y = FLOOR - 10 - 0.10 * (r - 640) + 5 * math.sin(5 * q + r / 60)
            pit = min(np.linalg.norm(flat(q, r, 0) - flat(p, 850, 0)) for p in PITS) < 78
            w.part = "mud" if pit else "ground"
            w.plate(flat(q, r, y), W.unit(Y + frame(q)[0] * 0.10), frame(q)[1], (46, 14, math.tau * r / n * 0.96), C if pit else B if k % 4 == 3 else W.BLUE)
            if i % 4 == 0 and not pit and k > 1:
                w.sow(flat(q, r, y + 10), Y, (W.BED, W.CLIMB, W.LEDGE)[(i // 4 + k) % 3])
    for i in range(64):                                           # a line of them running from the mud to the wall
        q0 = PITS[i % 4]
        k = (i // 4) / 16
        q = q0 + 0.30 * math.sin(5 * k + i) * (1 - k)
        r = 830 - 190 * k
        e, s = frame(q)
        w.part = "people"
        p = flat(q, r, FLOOR - 2 - 0.10 * (r - 640))
        go = -e if i % 3 else e
        hue = (A, C, B)[i % 3]
        person(w, p, Y, go, hue, W.BLUE, (2.8, 2.8) if i % 3 else (0.6, -0.4), 0.72)
        if i % 3:                                                 # basket on head, going; empty hands, coming back
            w.part = "basket"
            w.plate(p + Y * 82, Y, go, (28, 13, 28), B if hue is not B else C)
    for k, q in enumerate(PITS):
        for j in range(5):
            a = math.tau * j / 5 + k
            p = flat(q, 850, FLOOR - 24) + (X * math.cos(a) + Z * math.sin(a)) * 44
            w.part = "people"
            person(w, p, Y, W.unit(X * math.sin(a) - Z * math.cos(a)), (B, A)[j % 2], A, (1.0, 1.4), 0.66)
    w.part = "people"                                             # the old man
    p = flat(0.62, 742, FLOOR - 6)
    person(w, p, Y, -frame(0.62)[0], A, A, (0.3, 0.9), 1.1)


PITS = (0.52, 2.1, 3.7, 5.3)


def drums(w):
    for i in range(6):
        q = 1.35 + 0.09 * i
        e, s = frame(q)
        p = flat(q, 760, FLOOR - 14)
        w.part = "drum"
        for j in range(6):
            v = e * math.cos(math.tau * j / 6) + s * math.sin(math.tau * j / 6)
            w.plate(p + v * 18 + Y * 26, W.unit(v + Y * 0.15), Y, (19, 6, 44), C if j % 2 else B)
        w.plate(p + Y * 51, Y, e, (38, 6, 38), W.BLUE)
        w.part = "people"
        person(w, p + e * 42, Y, -e, (A, W.BLUE)[i % 2], A, (1.6, 0.9), 0.8)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    climbers(w)
    minarets(w)
    beams(w)
    wall(w)
    square(w)
    drums(w)
    core(w)
    air.fill(w, "ladder", "steps", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "basket", "egg", "drum", "beam", "point", "minaret", "wall", "mud", "ground", "core")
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
    "whole": look(eye(1.0, 930, 330), Y * 20, 106, Y),
    "wall": look(flat(0.95, 760, -200), flat(1.25, 580, 20), 104, Y),
    "tower": look(flat(0.42, 860, 120), flat(0.0, 560, 330), 104, Y),
    "along": look(flat(1.55, 668, 30), flat(1.95, 600, -20), 106, Y),
    "square": look(flat(0.75, 960, -190), flat(0.50, 700, -290), 104, Y),
    "top": look(flat(3.0, 640, 420), flat(4.3, 520, 160), 108, Y),
}
PARTS = {"nucleus": "Potterswheel", "membrane": "Mobiles", "cytoplasm": ("Tomb", "pillars"), "sky": "Nottired"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Space", 2), ("Agapornis", "Charge", 4), ("Theraphosa", "Mass", 4), ("Acherontia", "Time", 4), ("Raccoon", "Time", 2))]
HIVES = []
