"""Blacksmiths throwing ladles of melted iron at a cold town wall, so that it bursts into a tree of sparks.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theycouldnotaffordfireworks"
SEED = 4302
NAME = "They Could Not Afford Fireworks"
DESCRIPTION = "Rich people had fireworks for the new year. The blacksmiths had scrap. So they melted it down until it ran like soup, and threw it as hard as they could at the gate of the town on the coldest night there was, and it burst against the stones and came down as a tree made of gold. They still do it. They wear a sheepskin inside out and a straw hat with holes in it, and they stand right underneath. Fly along the wall in front of the trees of sparks, over the furnaces and the people pumping the bellows, and back through under the gate"
ORIGIN = {
    "maker": "a blacksmith with nothing left but scrap",
    "today": "melted iron, a cold wall, and a good throw",
    "needs": "a sheepskin worn inside out",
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


FRONT = -96.0                                                    # where the wall stands
TREES = [(-0.05, 1.5), (0.52, 1.0), (-0.60, 1.05), (1.10, 1.0), (-1.18, 1.0), (1.72, 1.1), (-1.80, 1.0), (2.35, 1.0), (-2.45, 1.05), (3.0, 1.0)]


def rise(d):
    z = math.asin(max(-1.0, min(1.0, d @ S))) * (R + 40)
    return R + 4 + 14 * smooth(280, 330, z) + 12 * smooth(330, 520, abs(z)) * (1 + math.sin(6 * d @ F + 4 * d @ UP))


def wall(w):
    n = 62
    for i in range(n):
        t = math.tau * i / n
        gate = i % 31 == 0
        d, f, s = axes(0, FRONT, t)
        b = d * (R + 4)
        w.part = "wall"
        for h in range(4):
            if gate and h < 2:
                continue
            for y in range(2):
                w.plate(b + d * (24 + 46 * h) + f * (13 * (2 * y - 1) + 6 * (h % 2)), s, f, (44, 24, 25), B if (i + h + y) % 5 else W.BLUE)
        w.part = "tooth"
        w.plate(b + d * 202, s, d, (26, 24, 26), B)
        if gate:
            for g in (-1, 1):
                w.part = "tower"
                e, f2, s2 = axes(48 * g, FRONT, t)
                for h in range(6):
                    hoop(w, e * (R + 24 + 44 * h), e, f2, 27, 7, 43, 10, (B, B, W.BLUE))
                w.part = "cap"
                for h in range(3):
                    hoop(w, e * (R + 284 + 27 * h), e, f2, 27 - 9 * h, 7, 28, 7, (A,), 0.45)


def sparks(w, t0, k, n):
    # it came down as a tree made of gold
    hit = at(0, FRONT + 20, 205 if k > 1.2 else 165, t0)
    d, f, s = axes(0, FRONT, t0)
    top = 62 if k < 1.2 else 88
    w.part = "tree"
    m = 15 if k < 1.2 else 21
    for i in range(m):
        a = math.pi * (i + 0.5) / m
        o = W.unit(f * math.cos(a) + s * (0.35 + 0.75 * math.sin(a)) + d * (0.55 + 0.5 * math.sin(3 * i + n)))
        v = o * (30 + 6 * (i % 3)) * k
        p = hit
        for j in range(8):
            q = p + v
            if float(np.linalg.norm(q)) < R + 16:
                break
            c = 9 - 0.6 * j
            w.plate((p + q) / 2, W.unit(np.cross(v, d + f * 0.01)), W.unit(v), (c * k, 6, float(np.linalg.norm(v)) * 0.80), W.BLUE if j == 0 else C)
            if j in (3, 5, 7):
                for g in (-1, 1):                                 # and every spark bursts again
                    u = W.unit(W.unit(v) + W.unit(np.cross(v, d)) * 0.8 * g)
                    w.plate(q + u * 14 * k, W.unit(np.cross(u, d)), u, (6 * k, 5, 19 * k), C)
            p = q
            v = v * 0.93 - d * 7.2 * k


def smiths(w):
    for n, (t0, k) in enumerate(TREES):
        sparks(w, t0, k, n)
        for m, x in enumerate((-44, 44) if k < 1.2 else (-80, 0, 80)):
            d, f, s = axes(x, FRONT + 122, t0)
            c = at(x, FRONT + 122, 8, t0)
            z = 1.35 if (k > 1.2 and x == 0) else 1.0
            person(w, c, W.unit(d + s * 0.2), -s, W.BLUE, A, (2.3, 2.6), z)
            w.part = "straw"
            hoop(w, c + d * 103 * z + s * 20 * z, d, f, 13 * z, 7, 22 * z, 5, (A,), 1.2)
            w.part = "ladle"                                      # throw it as hard as you can
            p = c + d * 108 * z - s * 16 * z
            stick(w, p, p + (d * 34 - s * 34) * z, 6, 6, B)
            w.plate(p + (d * 42 - s * 42) * z, W.unit(d - s), f, (17 * z, 12 * z, 17 * z), C)
            if m == n % 2 or z > 1.2:
                a = p + (d * 52 - s * 50) * z
                b = at(0, FRONT + 24, 160 if k < 1.2 else 196, t0)
                for j in range(5):
                    q = (j + 0.5) / 5
                    w.part = "iron"
                    w.plate(a + (b - a) * q + d * 60 * q * (1 - q), W.unit(d + s * 0.5), W.unit(b - a), (12, 8, float(np.linalg.norm(b - a)) / 5 * 0.72), C)


def furnaces(w):
    for i in range(13):
        t = math.tau * (i + 0.5) / 13
        c = at(0, 150, 5, t)
        d, f, s = axes(0, 150, t)
        w.part = "furnace"
        for h in range(3):
            hoop(w, c + d * (18 + 33 * h), d, f, 37 - 5 * h, 8, 32, 10, (B,) if h != 1 else (W.BLUE, B))
        for j in range(7):
            a = math.tau * j / 7
            w.part = "fire"
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(c + d * (120 + 17 * (j % 3)) + o * 13, W.unit(o + d * 0.2), W.unit(d + o * 0.3 * math.sin(2 * j)), (14, 7, 42), C)
        for g in (-1, 1):                                         # don't stop
            p = c + f * g * 104
            w.part = "bellows"
            u = W.unit(f * g + d * 0.25)
            w.plate(c + f * g * 66 + d * 26, W.unit(np.cross(u, s)), u, (34, 7, 44), A)
            w.plate(c + f * g * 66 + d * 9, W.unit(np.cross(f * g, s)), f, (34, 7, 44), A)
            person(w, p, W.unit(d - f * g * 0.35), -f * g, (C, B)[i % 2], W.BLUE, (1.1, 1.1), 0.95)
    n = 0
    for i in range(110):
        t = math.tau * i / 110
        for row in range(2):
            if (i + row) % 2 or (i * 7 + row) % 10 == 0:
                continue
            n += 1
            z = 262 + 40 * row
            d, f, s = axes(0, z, t)
            person(w, d * (rise(d) + 4), d, -s, (A, W.BLUE, B, W.BLUE)[n % 4], (B, A, W.BLUE)[n % 3], (2.6, 2.6) if n % 3 == 0 else (1.9, 0.5), 0.9 if n % 4 else 0.55)


def town(w):
    made = []
    k = 0
    for i in range(480):
        z = 1 - 2 * (i + 0.5) / 480
        a = 2.399963 * i
        d = W.unit(S * z + (F * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z))
        y = math.asin(max(-1.0, min(1.0, d @ S))) * (R + 40)
        if not (y < -185 or y > 420) or any(d @ e > 0.968 for e in made):
            continue
        made.append(d)
        k += 1
        if y < 0:
            home(w, d, turned(d, F * math.sin(k) + UP * math.cos(k)), W.BLUE if k % 3 else B, A, 0.92, 1 + k % 2, C)
        else:
            f = turned(d, S)
            c = d * (rise(d) + 3)
            w.part = "bush"
            stick(w, c, c + d * 74, 11, 11, B)                    # winter
            for j in range(7):
                g = math.tau * j / 7
                o = f * math.cos(g) + np.cross(d, f) * math.sin(g)
                v = W.unit(o + d * (0.7 + 0.3 * (j % 2)))
                w.plate(c + d * (56 + 6 * (j % 3)) + v * 32, W.unit(np.cross(v, d)), v, (7, 6, 48), B)


def country(w):
    def paint(d, i, h):
        z = math.asin(max(-1.0, min(1.0, d @ S))) * (R + 40)
        if z < FRONT:
            return ("street", W.BLUE if (i + h) % 3 else A, (i + h) % 3 == 0 and z < -200, 0)
        if z < 105:
            return ("lit", C, False, 0)                              # it lights up the snow
        return ("snow", W.BLUE, z > 330 and (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    smiths(w)
    wall(w)
    furnaces(w)
    town(w)
    country(w)
    core(w)
    air.fill(w, "star", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "hat", "head", "arm", "man", "iron", "ladle", "straw", "tree", "fire", "bellows", "furnace", "tooth", "cap", "tower", "wall", "window", "house", "roof", "bush", "street", "lit", "snow", "core")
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
    "whole": look(F * 420 + S * 820 + UP * 960, UP * 480, 104, UP),
    "tree": look(at(150, 210, 150), at(-20, -60, 190), 104, UP),
    "along": look(at(-420, 20, 260), at(60, -40, 170), 104, UP),
    "furnace": look(at(-190, 60, 190, 0.25), at(60, 150, 70, 0.25), 104, at(0, 0, 0, 0.25)),
    "under": look(at(20, 60, 40), at(-10, -80, 230), 104, UP),
    "far": look(-F * 860 + S * 640 + UP * 520, UP * 240, 104, UP),
}
PARTS = {"nucleus": "Circuscannon", "membrane": "Masonry", "cytoplasm": ("Fireworks", "layers"), "sky": "Bonfires"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Butterfly", "Time", 3), ("Helix", "Charge", 4), ("Squirrel", "Mass", 3), ("Meleagris", "Space", 4), ("Goose", "Mass", 3))]
HIVES = []
