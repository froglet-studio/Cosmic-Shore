"""A town with a wall of sandbags round it, and a river that is nearly at the top.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onemorelayer"
SEED = 4273
NAME = "One More Layer"
DESCRIPTION = "The river has been coming up all night and everybody is out on the quay. There is a line of people from the heap of sand to the wall, handing sacks along, and the water on the other side is higher than the front doors. The street lamps are on, somebody has brought soup, and a cat is on a roof. Fly along the top of the wall with the water on one side and the town on the other, and then follow the sacks back to the sand"
ORIGIN = {
    "maker": "a river that is not usually up here",
    "today": "sand, sacks, and everybody",
    "needs": "the rain to stop",
}
G0 = 456.0
H = W.frame([0.26, 0.92, 0.32], [0.90, 0.20, 0.40])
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


WET = 104.0


def rise(d):
    y = d @ S
    if y > 0.03:
        return R + WET + 5 * math.sin(9 * d @ F + 7 * d @ UP + 3 * y)
    return R + 2


def sack(w, p, n, v, hue=C, k=1.0):
    w.plate(p, n, v, (39 * k, 20 * k, 47 * k), hue)


def wall(w):
    n = 54
    for h in range(7):
        w.part = "sack"
        for j in range(n):
            t = math.tau * (j + 0.5 * (h % 2)) / n
            e = min(t, math.tau - t)
            if h == 6 and (0.10 < e < 0.34 or j % 9 == 4):        # they have not got to that bit
                continue
            u = UP * math.cos(t) + F * math.sin(t)
            v = -UP * math.sin(t) + F * math.cos(t)
            p = u * (R + 12 + 20.5 * h) - S * (4 * (h - 3) + 2.5 * math.sin(5 * j + h))
            w.plate(p, W.unit(u + 0.05 * math.sin(3 * j + h) * v), v, (56 - 3 * h, 19.5, (R + 12 + 20 * h) * math.tau / n * 0.95), C if (3 * j + h) % 11 else W.BLUE)
    for i, t in enumerate((0.17, -0.22, 0.9, 1.5, 2.3, 3.4, 4.0, 4.9)):
        u = UP * math.cos(t) + F * math.sin(t)
        v = -UP * math.sin(t) + F * math.cos(t)
        p = u * (R + 12 + 20.5 * (6 if i < 2 else 7)) - S * 13
        person(w, p, u, -S if i % 2 else v, (A, B)[i % 2], (B, A)[i % 2], (1.0, 1.0), 0.95)
        w.part = "sack"
        sack(w, p + (-S if i % 2 else v) * 34 + u * 52, u, v, C, 0.75)


def chain(w):
    # hand to hand, and nobody has said a word for an hour
    heap = W.unit(UP * 0.30 - S * 0.93 + F * 0.22)
    w.part = "sand"
    f = turned(heap, UP)
    s = np.cross(heap, f)
    for r in range(5):
        m = (15, 12, 9, 6, 3)[r]
        q = 122 - 25 * r
        for j in range(m):
            a = math.tau * (j + 0.5 * r) / m
            o = f * math.cos(a) + s * math.sin(a)
            e = W.unit(heap * R + o * q)
            w.plate(e * (R + 12 + 21 * r), W.unit(heap + o * 0.75), np.cross(heap, o), (33, 14, math.tau * q / m * 0.96), C if (j + r) % 5 else W.BLUE)
    for lane, goal in enumerate((0.20, -0.24)):
        g = W.unit(UP * math.cos(goal) + F * math.sin(goal) - S * 0.10)
        a = W.unit(heap * R + f * 128 + s * (50 if lane else -50))
        ang = math.acos(a @ g)
        m = 11
        for i in range(m):
            q = (i + 0.4) / m
            d = W.unit(a * math.sin((1 - q) * ang) + g * math.sin(q * ang))
            t = turned(d, g - d) if i < m - 1 else turned(d, S)
            r = np.cross(d, t)
            person(w, d * (R + 4), d, r * (1 if i % 2 else -1), (B, A, W.BLUE)[(i + lane) % 3], (A, C, B)[(i + lane) % 3], (1.25, 1.25), 0.95)
            w.part = "sack"
            sack(w, d * (R + 66) + t * 26 + r * (26 if i % 2 else -26), W.unit(d + r * 0.2), t, C, 0.72)
    for i in range(5):
        a = 0.6 + 1.1 * i
        e = W.unit(heap * R + (f * math.cos(a) + s * math.sin(a)) * 166)
        t = turned(e, heap - e)
        person(w, e * (R + 4), e, t, (A, B)[i % 2], W.BLUE, (0.9, 1.3), 0.95)
        w.part = "shovel"
        stick(w, e * (R + 70) + t * 14, e * (R + 18) + t * 52, 6, 6, W.BLUE)
        w.plate(e * (R + 14) + t * 58, W.unit(e - t * 0.4), t, (20, 6, 24), A)


def house(w, d, f, k, hue, lit, cat=False, sunk=0.0):
    s = np.cross(d, f)
    c = d * (R + 2)

    def at(x, z, h):
        return c + (f * x + s * z + d * h) * k
    if not sunk:
        w.part = "door"
        w.plate(at(34, -16, 21), f, d, (19 * k, 6 * k, 40 * k), C)
        for z, h in ((17, 27), (-17, 66), (17, 66)):
            w.plate(at(34, z, h), f, d, (17 * k, 6 * k, 21 * k), C if lit else A)
    w.part = "house"
    for h in (24, 68):
        if h * k + 22 * k < sunk:
            continue
        for m in (-1, 1):
            w.plate(at(m * 29, 0, h), f, s, (43 * k, 8 * k, 78 * k), hue)
            w.plate(at(0, m * 39, h), s, f, (43 * k, 8 * k, 48 * k), hue)
    w.part = "roof"
    for m in (-1, 1):
        for r in range(2):
            for j in range(3):
                w.plate(at(m * (29 - 20 * r), 28 * (j - 1), 101 + 17 * r), W.unit(d + f * m * 0.85), s, (26 * k, 8 * k, 26.5 * k), W.BLUE if (r + j) % 3 == 0 else B if hue != B else A)
    w.part = "chimney"
    w.plate(at(0, 28, 132), f, d, (15 * k, 15 * k, 26 * k), C)
    if cat:
        w.part = "cat"
        w.plate(at(0, -14, 139), d, s, (13 * k, 13 * k, 25 * k), A)
        w.plate(at(0, -30, 148), s, d, (13 * k, 12 * k, 13 * k), A)
        for m in (-1, 1):
            w.plate(at(m * 4, -30, 158), s, d, (4 * k, 4 * k, 8 * k), A)
        w.plate(at(0, 2, 150), s, d, (5 * k, 5 * k, 22 * k), A)


def town(w):
    heap = W.unit(UP * 0.30 - S * 0.93 + F * 0.22)
    made = []
    n = 0
    for i in range(420):
        z = 0.98 - 1.96 * (i + 0.5) / 420
        d = spot(2.399963 * i, math.acos(z))
        y = d @ S
        if -0.20 < y < 0.24 or d @ heap > 0.86 or (y < 0 and d @ F > -0.52 and d @ F < 0.60 and d @ UP > 0.24):
            continue
        if any(d @ e > (0.962 if y < 0 else 0.90) for e in made):
            continue
        made.append(d)
        n += 1
        f = turned(d, S + 0.15 * UP * math.sin(n))
        s = np.cross(d, f)
        if y < 0:
            if n % 5 == 0:
                w.part = "lamp"                                   # the lights have stayed on so far
                stick(w, d * (R + 2), d * (R + 122), 8, 8, W.BLUE)
                w.plate(d * (R + 132), d, f, (24, 20, 24), C)
                w.plate(d * (R + 146), d, f, (34, 6, 34), A)
            else:
                house(w, d, f, 1.0 + 0.1 * (n % 3), B if n % 2 else W.BLUE, n % 3 > 0, n % 6 == 2)
            continue
        k = n % 4
        if k == 0:                                                # that was the park
            w.part = "tree"
            hoop(w, d * (R + WET + 22), d, f, 38, 8, 34, 9, (B, A), 0.35)
            hoop(w, d * (R + WET + 50), d, f, 25, 6, 28, 9, (B,), 0.7)
            w.plate(d * (R + WET + 68), d, f, (26, 12, 26), A)
        elif k == 1:
            house(w, d, f, 1.25, B, True, n % 8 == 1, WET)
        elif k == 2:
            w.part = "boat"
            c = d * (R + WET + 12)
            for m in (-1, 1):
                w.plate(c + s * m * 22 + d * 6, W.unit(s * m - d * 0.4), f, (24, 7, 92), C)
                w.plate(c + f * 58 + s * m * 10 + d * 7, W.unit(s * m + f * 0.5), W.unit(f - s * m * 0.5), (24, 7, 32), C)
                stick(w, c + s * m * 20 + d * 26 - f * 4, c + s * m * 84 - d * 4 - f * 26, 6, 6, W.BLUE)
            w.plate(c - d * 2, d, f, (38, 7, 90), W.BLUE)
            person(w, c + d * 3 - f * 12, d, f, B, C, (1.0, 1.0), 0.78)
            person(w, c + d * 3 + f * 26, d, -f, C, B, (0.5, 0.5), 0.6)
        else:
            w.part = "lamp"
            stick(w, d * (R + WET), d * (R + WET + 42), 8, 8, W.BLUE)
            w.plate(d * (R + WET + 51), d, f, (24, 20, 24), C)
            w.plate(d * (R + WET + 65), d, f, (34, 6, 34), B)
    d = W.unit(UP * 0.80 - S * 0.50 + F * 0.02)                   # and somebody has brought soup
    f = turned(d, S)
    s = np.cross(d, f)
    w.part = "soup"
    w.plate(d * (R + 48), d, s, (38, 7, 104), W.BLUE)
    for m in (-1, 1):
        w.plate(d * (R + 23) + s * m * 42, s, d, (30, 6, 42), W.BLUE)
    hoop(w, d * (R + 64) + s * 20, d, f, 15, 7, 22, 6, (A,))
    for j in range(4):
        w.plate(d * (R + 57) - s * (12 + 12 * j), d, f, (8, 10, 8), C)
    person(w, d * (R + 4) - f * 42, d, f, B, A, (1.0, 1.4), 0.95)


def country(w):
    def paint(d, i, h):
        y = d @ S
        if y > 0.03:
            return ("river", W.BLUE if math.sin(26 * y + 2.2 * math.sin(4 * math.atan2(d @ F, d @ UP))) > 0.1 else A, False, 0)
        if y > -0.05:
            return None
        g = math.floor(5 * math.atan2(d @ F, d @ UP)) + math.floor(6 * y)
        return ("street", W.BLUE if g % 3 else B, (i + 2 * h) % 2 == 0 and y < -0.3, 0)
    ground(w, rise, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    wall(w)
    chain(w)
    town(w)
    country(w)
    core(w)
    air.fill(w, "bucket", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "cat", "hat", "shovel", "door", "soup", "lamp", "man", "sack", "sand", "chimney", "boat", "roof", "house", "tree", "river", "street", "core")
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
    "whole": look(F * 720 - S * 420 + UP * 900, UP * 430, 104, UP),
    "wall": look(run(-0.55, 0, 250), run(0.25, 0, 110), 104, run(-0.4, 0, 0)),
    "chain": look(W.unit(UP * 0.8 - S * 0.5 - F * 0.42) * (R + 210), W.unit(UP - S * 0.38 + F * 0.16) * (R + 60), 104, W.unit(UP - S * 0.4)),
    "level": look(W.unit(UP * 0.7 - S * 0.55 + F * 0.42) * (R + 215), W.unit(UP + F * 0.2) * (R + 110), 104, W.unit(UP - S * 0.3 + F * 0.3)),
    "river": look(W.unit(F + S * 0.75 + UP * 0.35) * (R + 330), W.unit(F * 0.8 + UP * 0.6) * (R + 60), 104, UP + S * 0.5),
    "far": look(F * 1000 + S * 120 + UP * 260, UP * 40, 104, UP),
}
PARTS = {"nucleus": "Showers", "membrane": "Rainclouds", "cytoplasm": ("Downpour", "layers"), "sky": "Fourthattempt"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cygnus", "Charge", 4), ("Zanclus", "Mass", 4), ("Guitarfish", "Time", 4), ("Mola", "Space", 2), ("MantisShrimp", "Charge", 4))]
HIVES = []
