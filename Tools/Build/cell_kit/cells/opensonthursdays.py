"""A road laid over the backs of two hundred boats, right round a sea, that goes up and down as you walk.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "opensonthursdays"
SEED = 3903
NAME = "It Opens in the Middle on Thursdays"
DESCRIPTION = "Nobody could build a bridge here because there was nothing to stand it on. So they stood it on boats. There are two hundred of them, side by side, with their noses to the current, and planks over their backs, and it goes up and down in a long slow wave so that you walk uphill to the middle of every boat and down again. A donkey does it without looking. On Thursdays at eleven they undo some of the boats and float them out to one side, and there is a gap, and a ship goes through it. The people who were in a hurry stand at the edge with their toes over. Somebody always sells them a melon. It has been here for nine hundred years, and there is not one plank in it that is more than six."
ORIGIN = {
    "maker": "too much water, and too many boats",
    "today": "a road that breathes",
    "needs": "Thursday",
}
G0 = 456.0
H = W.frame([0.13, 0.97, 0.21], [0.96, -0.08, -0.27])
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


GATE = 0.55                                                       # where it is open
HALF = 0.20                                                       # half of the gap


def swell(d):
    return 13 * math.sin(7 * (d @ X) + 3 * (d @ Y)) + 9 * math.sin(6 * (d @ Z) - 4 * (d @ Y) + 1)


def rise(d):
    return 478 + swell(d)


def road(k, q):
    """Two rings of it, that cross. k is which, q is how far round."""
    if k == 0:
        return dirn(q, 0.10 * math.sin(2 * q + 0.5))
    a = q
    return W.unit((X * math.cos(1.95) + Z * math.sin(1.95)) * math.cos(a) + Y * math.sin(a) + (Z * math.cos(1.95) - X * math.sin(1.95)) * 0.10 * math.sin(2 * a))


def sea(w):
    def paint(d, i, h):
        k = math.sin(11 * (d @ Y) + 3 * math.sin(3 * math.atan2(d @ Z, d @ X)))
        return ("sea", A if k > 0.72 else B if k < -0.86 else W.BLUE, i % 23 == 0, 0)
    ground(w, rise, 40, paint)


def hull(w, c, u, f, hue, K=1.0, mast=False):
    s = np.cross(u, f)
    w.part = "boat"
    for z in (-1, 1):
        w.plate(c + (s * z * 15 + u * 8) * K, W.unit(s * z - u * 0.45), f, (25 * K, 6, 82 * K), hue)
        for e in (-1, 1):                                         # both ends turn up
            w.plate(c + (s * z * 7 + f * e * 54 + u * 15) * K, W.unit(s * z + f * e * 0.4), W.unit(f * e + u * 0.45 - s * z * 0.25), (22 * K, 6, 40 * K), hue)
    w.plate(c - u * 4 * K, u, f, (18 * K, 5, 86 * K), W.BLUE)


def gone(k, q):
    return k == 0 and abs(math.atan2(math.sin(q - GATE), math.cos(q - GATE))) < HALF


def bridge(w):
    for k in range(2):
        n = 70
        other = [road(1 - k, math.tau * i / 200) for i in range(200)]
        for i in range(n):
            q = math.tau * i / n
            if gone(k, q):
                continue
            d = road(k, q)
            if k == 1 and max(d @ o for o in other) > math.cos(0.085):
                continue
            t = W.unit(road(k, q + 0.01) - road(k, q - 0.01))
            r = rise(d)
            c, u, f, s = set_up(d, r + 14, np.cross(d, t))
            hull(w, c, u, f, (C, A, B)[(i * 2 + k) % 3] if i % 2 else W.BLUE)
        n = 210
        for i in range(n):                                        # the planks
            q = math.tau * (i + 0.5) / n
            if gone(k, q) and abs(math.atan2(math.sin(q - GATE), math.cos(q - GATE))) < HALF - 0.03:
                continue
            d = road(k, q)
            if k == 1 and max(d @ o for o in other) > math.cos(0.066):
                continue
            d1, d2 = road(k, q - 0.012), road(k, q + 0.012)
            t = W.unit(d2 * rise(d2) - d1 * rise(d1))
            s = W.unit(np.cross(d, t))
            u = np.cross(t, s)
            c = d * (rise(d) + 38)
            w.part = "plank"
            w.plate(c, u, s, (math.tau * 515 / n * 0.86, 8, 62), (C if k == 0 else B) if i % 3 == 0 else W.BLUE)
            if i % 3 == 0:
                w.part = "rail"
                for z in (-1, 1):
                    w.plate(c + s * z * 33 + u * 17, s, u, (6, 6, 30), W.BLUE)
                    if i % 6 == 0:
                        w.plate(c + s * z * 33 + u * 31, s, t, (5, 5, 74), C if k else B)


def gap(w):
    """The ones that they have undone, floated out to one side in a row, and the ship."""
    d0 = road(0, GATE)
    t = W.unit(road(0, GATE + 0.01) - road(0, GATE - 0.01))
    o = np.cross(d0, t)
    o = o if o @ Y > 0 else -o
    for i in range(5):
        for z in (-1, 1):
            d = W.unit(d0 + t * z * (HALF * 0.98) + o * (0.17 + 0.085 * i))
            c, u, f, s = set_up(d, rise(d) + 14, t)
            hull(w, c, u, f, (C, A, B)[(i + (z > 0)) % 3])
            w.part = "plank"
            w.plate(c + u * 24, u, s, (46, 7, 48), C)
    c, u, f, s = set_up(d0, rise(d0) + 6, o)
    w.part = "ship"
    for h in range(4):
        a = (24, 34, 40, 43)[h]
        for z in (-1, 1):
            for j in range(4):
                y = -88 + 56 * j
                b = a * (0.86, 1.0, 1.0, 0.66)[j]
                w.plate(c + s * z * b + f * y + u * (8 + 20 * h), W.unit(s * z - u * 0.25 + f * (0, 0, 0, 0.55)[j]), W.unit(f - s * z * (0, 0, 0, 0.55)[j]), (19, 8, 54), B if h in (1, 3) else W.BLUE)
            w.plate(c + s * z * a * 0.27 + f * (112 + 7 * h) + u * (10 + 20 * h), W.unit(s * z + f * 0.7), W.unit(f - s * z * 0.7), (19, 8, 44), B if h in (1, 3) else W.BLUE)
        w.plate(c - f * 118 + u * (8 + 20 * h), f, s, (19, 8, a * 1.7), B)
    for m, high in ((-70, 200), (25, 262), (98, 178)):            # and it is under sail, because it can be
        w.part = "ship"
        w.plate(c + f * m + u * (78 + high / 2), s, u, (9, 9, high), W.BLUE)
        for h in range(3):
            y = 96 + (high - 40) * (h + 0.5) / 3
            wide = (118 - 24 * h) * high / 262
            for x in range(-2, 3):
                w.part = "sail"
                w.plate(c + f * (m + 23 - 4.2 * x * x) + s * x * wide / 5 + u * y, W.unit(f + s * x * 0.22), u, (wide / 5 * 0.98, 5, (high - 40) / 3 * 0.86), C if (h + (m > 0)) % 2 else A)
    for z in (-1, 1):
        for i in range(5):                                        # toes over
            q = GATE + z * (HALF + 0.02 + 0.05 * (i // 2))
            d = road(0, q)
            c, u, f, s = set_up(d, rise(d) + 44, -t * z)
            w.part = "people"
            person(w, c + s * (15 if i % 2 else -15), u, f, (A, C, B)[i % 3], (C, B, A)[(i + 1) % 3], (0.2, 2.7) if i == 0 else (0.6, 0.6), 0.75)


def crossing(w):
    """Everybody else: people with loads on their heads, donkeys, and the one with the melons."""
    n = 0
    for k in range(2):
        for i in range(26):
            q = math.tau * (i + 0.4 * math.sin(3 * i)) / 26 + 0.1
            if gone(k, q - 0.05) or gone(k, q + 0.05):
                continue
            d = road(k, q)
            if k and max(d @ road(0, math.tau * j / 200) for j in range(200)) > math.cos(0.09):
                continue
            z = 1 if i % 2 else -1
            t = W.unit(road(k, q + 0.01) - road(k, q - 0.01)) * z
            c, u, f, s = set_up(d, rise(d) + 44, t)
            c = c + s * 13
            n += 1
            if n % 4 == 0:
                w.part = "donkey"
                w.plate(c + u * 37, u, f, (19, 21, 48), W.BLUE)
                w.plate(c + u * 54 + f * 32, W.unit(f - u * 0.5), W.unit(u + f * 0.5), (12, 12, 30), W.BLUE)
                w.plate(c + u * 69 + f * 45, u, f, (12, 12, 24), W.BLUE)
                for y in (-1, 1):
                    w.plate(c + s * y * 17 + u * 37, s, f, (24, 13, 30), (C, B)[n // 4 % 2])
                    for x in (-1, 1):
                        w.plate(c + s * y * 6 + f * x * 18 + u * 13, s, u, (6, 6, 25), W.BLUE)
            else:
                w.part = "people"
                person(w, c, u, f, (B, A, C)[n % 3], W.BLUE, (2.9, 0.3), 0.75)
                w.part = "load"
                w.plate(c + u * 86, u, f, (30, 19, 30), (C, B, A)[n % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    gap(w)
    bridge(w)
    crossing(w)
    sea(w)
    core(w)
    air.fill(w, "boat", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="car")
    land.first(w, "people", "ship", "sail", "donkey", "load", "rail", "plank", "boat", "sea", "core")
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
    "whole": look(eye(GATE + 0.5, 900, 480), Y * 20, 106, Y),
    "ship": look(road(0, GATE + 0.62) * 720 + Y * 110, road(0, GATE) * 590, 100, road(0, GATE + 0.3)),
    "walk": look(road(0, 2.95) * 660, road(0, 2.35) * 530, 100, road(0, 2.7)),
    "waves": look(road(1, 0.62) * 640, road(1, 1.5) * 520, 104, road(1, 1.0)),
    "through": look(W.unit(road(0, GATE) - Y * 0.75) * 600, road(0, GATE) * 580, 98, road(0, GATE)),
    "cross": look(road(1, 0.45) * 760, road(1, 0.0) * 510, 104, road(1, 0.2)),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Greatwave", "cytoplasm": ("Puddle", "layers"), "sky": "Leaningonit"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Halimeda", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gurnard", "Mass", 4), ("Tridacna", "Charge", 4), ("Lybia", "Time", 4), ("Flounder", "Space", 4), ("SpiderCrab", "Time", 4))]
HIVES = []
