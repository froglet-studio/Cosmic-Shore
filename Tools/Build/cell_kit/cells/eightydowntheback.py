"""Teams from every part of one town, pushing enormous wine barrels up the main street to see who has the biggest bruises.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "eightydowntheback"
SEED = 4267
NAME = "It Is Uphill, and the Barrels Know It"
DESCRIPTION = "Teams from every part of one town, pushing enormous wine barrels up the main street to see who has the biggest bruises. It takes two people to a barrel. It is a mile, and it goes up all the way, and it has bends. If you let go for a moment to wave to your aunt it is coming back, and it weighs as much as a piano, and there are seven others behind you. Everybody hangs their own colours out of the windows and nobody speaks to their neighbour for a week. The winners get a painted cloth. They have not got anywhere to put it."
ORIGIN = {
    "maker": "a town with eight ends",
    "today": "one very steep street",
    "needs": "two people, and no aunt",
}
G0 = 456.0
H = W.frame([0.90, 0.20, 0.38], [0.14, 0.90, 0.40])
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


TURNS = 2.35
LOW, TOPQ = 1.62, 0.26


def hill(q):
    x = min(1.0, max(0.0, (LOW + 0.05 - q) / (LOW + 0.05 - TOPQ)))
    return R + 2 + 250 * x


def rise(d):
    return hill(math.acos(max(-1.0, min(1.0, d @ UP))))


def street(k):
    """The street at k of the way up, 0 to 1, as a direction."""
    return spot(0.4 + math.tau * TURNS * k ** 0.86, LOW - (LOW - TOPQ) * k)


def off(d):
    return float(np.max(ROAD @ d))


def frame(k):
    d = street(k)
    c = d * rise(d)
    e = street(k + 0.004)
    f = W.unit(e * rise(e) - c)
    s = W.unit(np.cross(d, f))
    return c, np.cross(f, s), f, s


ROAD = np.array([street(i / 700.0) for i in range(701)])


def barrel(w, k, big, hue, i):
    # you must not let go to wave to your aunt
    c, n, f, s = frame(k)
    r = 34 * big
    b = c + n * (r + 13)
    w.part = "barrel"
    for x in range(-2, 3):
        z = r * (1.0 - 0.055 * x * x)
        hoop(w, b + s * x * 17 * big, s, n, z, 10, 16 * big, 8 * big, (hue if x % 2 == 0 else W.BLUE,), 0.0)
    w.part = "end"
    for m in (-1, 1):
        w.plate(b + s * m * 41 * big, s, n, (36 * big, 6, 36 * big), W.BLUE)
    d = W.unit(c)
    up = W.unit(d + f * 0.55)
    for m in (-1, 1):                                             # two people to a barrel
        p = c + n * 9 - f * (r + 40 * big) + s * m * 23 * big
        w.part = "pusher"
        for g in (-1, 1):
            stick(w, p + s * g * 8 * big + up * 34 * big, p + s * g * 8 * big - f * (18 + 14 * g * (-1) ** i) * big, 11 * big, 11 * big, W.BLUE)
            stick(w, p + s * g * 16 * big + up * 66 * big, b - f * r * 0.98 + n * 18 * big + s * (m * 23 + g * 9) * big - f * 5, 9 * big, 9 * big, hue)
        w.plate(p + up * 54 * big, W.unit(f - d * 0.55), up, (31 * big, 19 * big, 40 * big), hue)
        w.plate(p + up * 85 * big, f, d, (18 * big, 18 * big, 19 * big), W.BLUE)
        w.plate(p + up * 96 * big, up, f, (20 * big, 6 * big, 20 * big), C)


def race(w):
    for i in range(8):
        barrel(w, 0.115 + 0.108 * i, 0.94 if i != 4 else 1.25, (A, B, C)[i % 3], i)
    c, n, f, s = frame(0.04)                                      # it is coming back
    for x in range(-1, 2):
        w.part = "barrel"
        hoop(w, c + n * 46 + s * x * 19, W.unit(s + f * 0.4), n, 33, 10, 17, 8, (A,), 0.0)


def houses(w):
    made = []
    for i in range(210):
        k = (i + 0.5) / 210
        for m in (-1, 1):
            c, n, f, s = frame(k)
            d = W.unit(c + s * m * 92)
            if off(d) > math.cos(0.135) or any(d @ e > math.cos(0.128) for e in made):
                continue
            made.append(d)
            j = len(made)
            g = turned(d, -s * m)
            v = np.cross(d, g)
            c = d * (rise(d) - 6)
            tall = 2 + (j * 5) % 3
            hue = (A, B, C)[int(k * 8) % 3]
            for h in range(tall):
                w.part = "house"
                for a in (-1, 1):
                    w.plate(c + g * a * 21 + d * (30 + 48 * h), g, d, (52, 8, 44), W.BLUE)
                    w.plate(c + v * a * 27 + d * (30 + 48 * h), v, d, (34, 8, 44), W.BLUE)
                w.part = "flag"                                   # their own colours out of the windows
                if (h + j) % 2:
                    w.plate(c + g * 30 + d * (25 + 48 * h), g, d, (30, 5, 38), hue)
            w.part = "roof"
            for a in (-1, 1):
                w.plate(c + g * a * 15 + d * (20 + 48 * tall), W.unit(d + g * a * 0.7), v, (37, 8, 64), C)
            if j % 3 == 0:
                person(w, c + d * (52 + 48 * (tall - 1)) + g * 34, d, g, hue, W.BLUE, (2.5, 1.2), 0.42)


def tower(w):
    # they have not got anywhere to put it
    c = UP * (R + 252)
    for h in range(6):
        w.part = "tower"
        for v, u in ((F, S), (-F, S), (S, F), (-S, F)):
            w.plate(c + v * 34 + UP * (28 + 50 * h), v, UP, (58, 9, 46), B if h % 2 else W.BLUE)
    for j in range(4):
        g = math.tau * (j + 0.5) / 4
        o = F * math.cos(g) + S * math.sin(g)
        w.plate(c + o * 42 + UP * 326, o, UP, (15, 15, 40), B)
    w.part = "cloth"
    for h in range(6):
        for m in (-1, 0, 1):
            w.plate(c + F * (49 + 3 * math.sin(2 * h)) + S * 25 * m + UP * (256 - 30 * h), W.unit(F + UP * 0.12 * math.sin(2 * h)), UP, (23, 5, 27), (C, A)[(h + m) % 2])


def watching(w):
    for i in range(110):
        k = (i // 2 + 0.5) / 55
        m = 1 if i % 2 else -1
        c, n, f, s = frame(0.02 + 0.96 * k)
        d = W.unit(c + s * m * 50)
        person(w, d * (rise(d) + 4), d, turned(d, -s * m), (A, B, C)[int(k * 8) % 3], (W.BLUE, C, A)[i % 3], ((2.6, 2.6), (0.5, 0.5), (0.6, 2.5))[i % 3], 0.55)


def country(w):
    for i in range(80):
        z = -0.10 - 0.86 * (i + 0.5) / 80
        a = 2.399963 * i
        d = spot(a, math.acos(z))
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        if i % 4 == 0:
            w.part = "cypress"
            for h in range(3):
                w.plate(c + d * (28 + 42 * h), W.unit(f + s * math.sin(h)), d, (25 - 6 * h, 25 - 6 * h, 41), A)
        else:
            w.part = "vine"
            for g in (-1, 0, 1):
                w.plate(c + f * 34 * g + d * 17, f, s, (22, 11, 74), B if i % 2 else A)


def slope(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if off(d) > math.cos(0.082):
            return ("street", C, False, 0)
        if q < LOW:
            return ("slope", B if h % 3 == 0 else W.BLUE, False, 0)
        return ("vineyard", W.BLUE if h % 3 else B, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 60, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    race(w)
    watching(w)
    tower(w)
    houses(w)
    country(w)
    slope(w)
    core(w)
    air.fill(w, "bucket", "flags", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="cup")
    land.first(w, "hat", "pusher", "man", "barrel", "end", "flag", "cloth", "roof", "house", "tower", "cypress", "vine", "street", "slope", "vineyard", "core")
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
    "whole": look(F * 720 + S * 480 + UP * 760, UP * 440, 104, UP),
    "barrel": look(street(0.66) * 860, street(0.545) * 700, 104, UP),
    "up": look(street(0.30) * 640 + street(0.36) * 60, street(0.42) * 640, 104, UP),
    "top": look(F * 360 + UP * 1010 + S * 90, UP * 900, 104, UP),
    "above": look(UP * 1150 + F * 60 + S * 150, UP * 480, 104, F),
    "far": look(-F * 860 - S * 480 + UP * 420, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Barrels", "membrane": "Gables", "cytoplasm": ("Joinery", "layers"), "sky": "Upstairsatthefront"}
FLORA = [
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Mass", 4), ("Harvestman", "Time", 4), ("Paradisaea", "Charge", 4), ("Dachshund", "Space", 4), ("WeaverBird", "Space", 4))]
HIVES = []
