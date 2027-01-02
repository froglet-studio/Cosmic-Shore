"""There are two teams, and between them they are the whole of the town.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everybodyisplaying"
SEED = 4124
NAME = "The Goals Are Three Miles Apart"
DESCRIPTION = "A football match with two thousand people on each side, which goes down the street, through somebody's hedge and into the river, and nobody has seen the ball since lunch."
ORIGIN = {
    "maker": "one town, with a river through the middle",
    "today": "a ball, which is painted, and full of cork",
    "needs": "the ball. Has anybody got the ball",
}
G0 = 456.0
H = W.frame([0.20, 0.96, 0.20], [0.94, 0.02, 0.33])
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
F, S = X, Z                                                       # one goal is at F, and the other one is a very long way behind you
R = 466.0


def bank(d):
    """the river goes round under everything, across the street"""
    return abs(d @ F + 0.13 * math.sin(3 * math.atan2(d @ S, d @ UP))) < 0.155


def street(d):
    return abs(d @ S - 0.09 * math.sin(4 * math.atan2(d @ F, d @ UP))) < 0.17


def scrum(w):
    """It is not a heap. It is a tactic."""
    k = 0
    for h in range(4):
        n = (30, 21, 12, 5)[h]
        r = (218, 156, 97, 42)[h]
        for j in range(n):
            g = math.tau * (j + 0.5 * h) / n
            o = F * math.cos(g) + S * math.sin(g)
            c = UP * (R - 6 + 33 * h) + o * r
            c = c * ((R + 8 + 34 * h) / np.linalg.norm(c)) if h == 0 else c + UP * 8
            u = W.unit(UP - o * (0.85 + 0.1 * h))
            w.part = "scrum"
            person(w, c, u, -o, C if k % 2 else A, B if k % 5 == 0 else W.BLUE, ((1.6, 1.7), (2.4, 1.5), (1.4, 2.6))[k % 3], 0.94)
            k += 1
    for i in range(3):                                            # and one who has decided to go over the top
        w.part = "scrum"
        o = W.unit(F * math.cos(2.1 * i) + S * math.sin(2.1 * i))
        person(w, UP * (R + 176 + 26 * i) + o * 46, W.unit(-o + UP * 0.35), W.unit(-UP - o * 0.35), (C, A, C)[i], B, (2.8, 2.8), 0.98)
    for j in range(12):                                           # steam comes off them
        g = 2.399963 * j
        w.part = "steam"
        w.plate(UP * (R + 300 + 26 * j) + (F * math.cos(g) + S * math.sin(g)) * (26 + 7 * j), W.unit(UP + F * math.sin(j)), W.unit(S + F * math.cos(j)), (40 + 3 * j, 15, 44 + 3 * j), W.BLUE)
    for j in range(20):
        g = math.tau * j / 20
        o = F * math.cos(g) + S * math.sin(g)
        d = W.unit(UP + o * 0.60)
        if bank(d):
            for i in range(2):
                w.part = "splash"
                w.plate(d * (R + 30 + 34 * i) + o * 13 * i, W.unit(o + d), np.cross(d, o), (26, 7, 26), A if i else W.BLUE)


def running(w):
    d0 = W.unit(UP * 0.55 + F * 0.78 + S * 0.08)                  # he has it. He has had it for ages
    f = turned(d0, F * 0.55 - UP * 0.78)
    s = np.cross(d0, f)
    w.part = "ball"
    for j in range(6):
        for h in (-1, 0, 1):
            g = math.tau * j / 6
            o = (f * math.cos(g) + s * math.sin(g)) * math.cos(0.9 * h) + d0 * math.sin(0.9 * h)
            w.plate(d0 * (R + 150) + f * 13 + o * 25, o, turned(o, d0) if abs(o @ d0) < 0.95 else f, (25 if h == 0 else 17, 6, 25 if h == 0 else 17), B if (j + h) % 2 else W.BLUE)
    w.part = "runner"
    person(w, d0 * (R + 3), W.unit(d0 + f * 0.25), f, C, W.BLUE, (2.7, 2.7), 1.12)
    for k in range(74):                                           # and everybody else
        t = (0.50 + 0.036 * (k // 2)) * (1 if k % 2 else -1)
        y = 0.13 * math.sin(3.7 * k) + 0.09 * math.sin(4 * t)
        d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(y) + S * math.sin(y))
        if d @ d0 > math.cos(0.17):
            continue
        g = turned(d, (F * math.cos(t) - UP * math.sin(t)) * (-1 if k % 2 else 1) + S * 0.5 * math.sin(k))
        w.part = "runner"
        person(w, d * (R + 3 + 9 * (k % 3 == 0)), W.unit(d + g * 0.35), g, (C, A)[(k // 2) % 2], (B, W.BLUE)[k % 2], ((1.7, 1.0), (2.6, 1.3), (1.0, 2.7))[k % 3], 0.84)


def goals(w):
    for m in (-1, 1):                                             # an old mill stone, on a wall. You have to knock three times
        d = F * m
        f, s = turned(d, UP), S
        c = d * (R + 1)
        for j in range(12):
            g = math.tau * j / 12
            o = d * math.cos(g) + s * math.sin(g)
            for r in (92, 52):
                w.part = "goal"
                w.plate(d * (R + 128) + o * r, f, np.cross(f, o), (34, 27, math.tau * r / 12 * 0.94), (C if m > 0 else A) if r > 60 else W.BLUE)
        for i in range(7):
            for h in range(3):
                if h > 1 - (abs(i - 3) > 1) * 1 and abs(i - 3) < 2:
                    continue
                w.part = "wall"
                w.plate(c + s * ((i - 3) * 52 + 26 * (h % 2)) + d * (15 + 31 * h), f, s, (29, 32, 49), B if (i + h) % 3 else W.BLUE)
        for k in range(16):
            g = math.tau * (k + 0.5) / 16
            e = W.unit(d + (f * math.cos(g) + s * math.sin(g)) * 0.42)
            w.part = "watching"
            person(w, e * (R + 3), e, turned(e, d), C if m > 0 else A, B if k % 2 else W.BLUE, ((2.7, 2.7), (0.4, 2.8))[k % 2], 0.76)


HOUSES = []


def town(w):
    goals(w)
    HOUSES.clear()
    for k in range(330):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = S * z + (F * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z)
        if street(d) or abs(d @ S) < 0.30 or bank(d) or abs(d @ F) < 0.27 or d @ UP > 0.86 or abs(d @ F) > 0.88 or any(d @ e > math.cos(0.215) for e in HOUSES):
            continue
        HOUSES.append(d)
        n = len(HOUSES)
        f = turned(d, S * -np.sign(d @ S))
        s = np.cross(d, f)
        c = d * (R + 1)
        for h in range(2):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 32 + d * (24 + 47 * h), f, s, (45, 7, 84), W.BLUE)
                w.plate(c + s * m * 45 + d * (24 + 47 * h), s, f, (45, 7, 56), W.BLUE)
            for m in (-1, 1):                                     # with boards on all of the windows, since last year
                w.part = "boards"
                for g in (-1, 1):
                    w.plate(c + f * 38 + s * m * 21 + d * (26 + 47 * h), f, W.unit(d + s * g * 0.9), (7, 4 + 2 * (g > 0), 34), C)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + f * m * 18 + d * 112, W.unit(d + f * m * 0.8), s, (50, 7, 102), B)
        w.part = "chimney"
        w.plate(c + s * 34 + d * 144, f, d, (17, 17, 38), B)
        if n % 2:                                                 # the best seats
            for m in (-1, 1):
                w.part = "watching"
                person(w, c + d * 132 + s * m * 13, d, f, (A, C)[(n + m) % 2], B, ((2.6, 2.6), (0.5, 2.7))[(n // 2) % 2], 0.60)
    for i in range(3):                                            # somebody's hedge. It was a nice hedge
        for j in range(9):
            t = 0.62 + 0.62 * i
            y = 0.24 + 0.033 * j
            for m in (-1, 1):
                d = W.unit((UP * math.cos(t * m) + F * math.sin(t * m)) * math.cos(y) + S * m * math.sin(y))
                if j in (3, 4) and i != 1 or bank(d):
                    continue
                w.part = "hedge"
                w.plate(d * (R + 24), turned(d, F), turned(d, S), (44, 23, 16), A)

    def paint(d, i, h):
        if bank(d):
            return ("river", A, False, 0)
        if street(d):
            return ("street", W.BLUE, False, 0)
        return ("green", (B, W.BLUE, C, W.BLUE)[(i // 2 + h // 3) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - (12 if bank(d) else 1), 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    scrum(w)
    running(w)
    town(w)
    core(w)
    air.fill(w, "drum", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="trumpet")
    land.first(w, "ball", "runner", "scrum", "splash", "steam", "watching", "boards", "goal", "wall", "hedge", "house", "roof", "chimney", "river", "street", "green", "core")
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
    "whole": look(UP * 1010 + S * 420 + F * 420, UP * 460, 104, UP),
    "scrum": look(UP * 660 + F * 330 + S * 190, UP * 560, 104, UP),
    "ball": look(W.unit(UP * 0.30 + F * 0.95 + S * 0.10) * 660, W.unit(UP * 0.60 + F * 0.74 + S * 0.06) * 560, 104, W.unit(UP * 0.45 + F * 0.9)),
    "street": look(W.unit(UP * 0.74 - F * 0.70) * 600, W.unit(UP * 0.1 - F) * 540, 104, W.unit(UP * 0.4 - F)),
    "goal": look(F * 700 + UP * 330 + S * 60, F * 560, 104, F),
    "far": look(S * 1000 + UP * 460 - F * 200, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Herds", "cytoplasm": ("Leaf", "streams"), "sky": "Foothills"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Time", 4), ("Macrochelys", "Space", 4), ("Cygnus", "Charge", 4), ("Podiceps", "Mass", 4), ("Micromys", "Space", 4))]
HIVES = []
