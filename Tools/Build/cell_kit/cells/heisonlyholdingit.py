"""A bridge high up in the forest that is held up by two enormous stone hands coming out of the hill.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "heisonlyholdingit"
SEED = 4325
NAME = "He Is Only Holding It for a Minute"
DESCRIPTION = "It is a gold bridge, and quite a thin one, and it bends round in front of the mountain with nothing under it but trees. Then you look over the edge. There are two hands. They are as old as the hill, by the look of them, with moss on the knuckles and cracks across the palms, and they have come up out of the trees and got hold of it, very gently, as you would hold a ruler. Everybody on the bridge walks a bit more quietly after that. A small girl has said thank you. Fly along the bridge between the railings, down through the fingers, and out over the trees to look back at him"
ORIGIN = {
    "maker": "nobody, by the look of it",
    "today": "a thin gold bridge and two enormous hands",
    "needs": "somebody small who said thank you",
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


DECK = 372.0


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def rise(d):
    x, z = flat(d)
    y = 0.0
    for g in (-1, 1):
        q = math.hypot((x - 590 * g) / 175, (z - 70) / 230)
        y = max(y, 366 * math.exp(-(q ** 2.6)))
    back = math.hypot((x + 40) / 420, (z + 430) / 190)
    y = max(y, 300 * math.exp(-(back ** 2.2)) * (0.8 + 0.2 * math.sin(0.02 * x)))
    a = math.atan2(d @ S, d @ F)
    return R + 8 + y + 14 * smooth(1.3, 2.0, math.acos(max(-1.0, min(1.0, d @ UP)))) * (1 + math.sin(4 * a + 2 * z / 100))


def bend(x):
    return 74 - 118 * math.cos(math.pi * x / 1180) + 44


def deck(x, z, h):
    d, f, s = axes(x, bend(x))
    v = W.unit(at(x + 4, bend(x + 4), 0) - at(x - 4, bend(x - 4), 0))
    t = W.unit(np.cross(d, v))
    return at(x, bend(x), DECK + h) + t * z, d, v, t


def bridge(w):
    n = 44
    for i in range(n):
        x = -588 + 1176 * (i + 0.5) / n
        p, d, v, t = deck(x, 0, 0)
        long = 1176 / n * (R + DECK) / R
        w.part = "deck"
        for g in (-1, 1):
            w.plate(p + t * 22 * g, d, v, (41, 9, long * 0.95), C)
            w.plate(p + t * 45 * g - d * 9, t, v, (22, 7, long * 0.95), C)
        w.part = "rail"
        for g in (-1, 1):
            w.plate(p + t * 44 * g + d * 42, d, v, (9, 8, long * 0.95), C)
            w.plate(p + t * 44 * g + d * 21, t, d, (8, 6, 33), W.BLUE)
        if i % 2 == 0 or i % 7 == 3:                              # walks a bit more quietly after that
            g = 1 if i % 4 else -1
            person(w, p + t * 21 * g + d * 6, d, v * g if i % 3 else t * g, (A, W.BLUE, B)[i % 3], (B, A, C)[i // 2 % 3], (0.4, 0.4) if i % 3 else (1.3, 0.5), 0.74 if i % 5 else 0.48)


def block(w, a, b, wide, thick, n, hue):
    v = b - a
    w.plate((a + b) / 2, n, W.unit(v), (wide, thick, float(np.linalg.norm(v)) * 0.97), hue)


def tube(w, a, b, r0, r1, k, hue, part):
    # stone goes round
    v = W.unit(b - a)
    e = turned(v, S)
    w.part = part
    long = float(np.linalg.norm(b - a))
    for i in range(k):
        q = math.tau * (i + 0.5) / k
        o = e * math.cos(q) + np.cross(v, e) * math.sin(q)
        p0, p1 = a + o * r0, b + o * r1
        w.plate((p0 + p1) / 2, W.unit(o - v * (r1 - r0) / long), W.unit(p1 - p0), (math.tau * (r0 + r1) / 2 / k * 0.93, 11, long * 0.96), hue)


def hand(w, x, side):
    # very gently, as you would hold a ruler
    p, d, v, t = deck(x, 0, 0)

    def q(a, b, h):
        return p + v * a + t * b * side + d * h
    foot = W.unit(q(0, -40, 0)) * (rise(W.unit(q(0, -40, 0))) - 4)
    wrist = q(0, -26, -176)
    for h in range(4):
        a, b = foot + (wrist - foot) * h / 4, foot + (wrist - foot) * (h + 1) / 4
        tube(w, a, b, 76 - 6 * h, 70 - 6 * h, 11, B if h % 2 else W.BLUE if h == 0 else B, "wrist")
    w.part = "palm"
    for i in range(4):
        for g in range(3):
            y = -168 + 46 * g
            wide = 46 + 9 * g
            c = q((i - 1.5) * wide, -34 + 9 * g, y + 24)
            for u in (-1, 1):
                w.plate(c + t * side * 27 * u, W.unit(t * side * u + d * 0.1), d, (wide * 0.95, 13, 43), B)
    for i in range(3):                                            # cracks across the palms
        w.part = "line"
        w.plate(q(-20 + 14 * i, 12 + 3 * i, -128 + 34 * i), W.unit(t * side + d * 0.1), W.unit(v + d * 0.35 * (i - 1)), (7, 9, 104 - 18 * i), A)
    for i in range(4):
        a = (i - 1.5) * 56
        long = (0.92, 1.06, 1.0, 0.82)[i]
        pts = [q(a * 0.92, -12, -46), q(a * 1.04, 66 * long, -32), q(a * 1.08, 106 * long + 6, 26 * long), q(a * 1.05, 88 * long, 84 * long)]
        for h in range(3):
            tube(w, pts[h], pts[h + 1], 26 - 3 * h, 24 - 3 * h, 7, B, "finger")
        w.part = "moss"                                           # moss on the knuckles
        for h in (1, 2):
            o = W.unit(pts[h] - q(a, 20, 30))
            w.plate(pts[h] + o * 32, o, W.unit(np.cross(o, d) + v * 0.1), (34, 10, 38), A)
        w.part = "nail"
        w.plate(pts[3] + W.unit(pts[3] - pts[2]) * 6 + t * side * 15, W.unit(t * side + d * 0.3), W.unit(pts[3] - pts[2]), (22, 7, 25), W.BLUE)
    pts = [q(-104, -46, -108), q(-128, -80, -34), q(-92, -84, 26), q(-60, -70, 70)]
    for h in range(3):
        tube(w, pts[h], pts[h + 1], 31 - 3 * h, 28 - 3 * h, 7, B, "finger")


def hands(w):
    hand(w, -196, 1)
    hand(w, 196, 1)


def forest(w):
    made = []
    k = 0
    for i in range(760):
        d = spot(2.399963 * i, math.acos(1 - 1.98 * (i + 0.5) / 760))
        x, z = flat(d)
        if any(d @ e > 0.9825 for e in made) or abs(abs(x) - 196) < 130 and -70 < z < 170 or abs(x) > 470 and abs(x) < 720 and abs(z - 70) < 74:
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        y = 0.8 + 0.45 * ((k * 0.618) % 1)
        w.part = "trunk"
        stick(w, c, c + d * 38 * y, 12, 12, C)
        w.part = "leaf"
        for h, (r, u, q) in enumerate(((36, 54, -0.25), (39, 80, 0.2), (24, 106, 0.8))):
            hoop(w, c + d * u * y, d, f, r * y, 8, 30 * y, 8, (A,) if k % 4 else (W.BLUE,), q)


def hill(w):
    def paint(d, i, h):
        y = rise(d) - R
        if y > 60 and d @ UP > 0:
            return ("rock", (C, W.BLUE)[(i + h) % 2], False, 0)
        return ("grass", W.BLUE if (i + h) % 2 else B, (i + 2 * h) % 3 == 0 and d @ UP < 0.3, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hands(w)
    bridge(w)
    forest(w)
    hill(w)
    core(w)
    air.fill(w, "tree", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="lantern")
    land.first(w, "hat", "head", "arm", "man", "nail", "line", "moss", "rail", "deck", "finger", "palm", "wrist", "trunk", "leaf", "rock", "grass", "core")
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
    "whole": look(S * 860 + F * 260 + UP * 860, UP * 700, 104, UP),
    "bridge": look(deck(-420, 2, 128)[0], deck(120, 0, 20)[0], 104, deck(-420, 0, 0)[1]),
    "fingers": look(at(-20, 420, 330), at(-196, 40, 340), 104, UP),
    "under": look(at(-10, 270, 190), at(-190, 30, 310), 104, UP),
    "between": look(at(0, 40, 200), at(200, 20, 300), 104, UP),
    "far": look(-S * 820 - F * 560 + UP * 760, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Vault", "membrane": "Inthepalm", "cytoplasm": ("Oakfall", "streams"), "sky": "Redwoods"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Charge", 4), ("Jacana", "Space", 4), ("Beaver", "Time", 2), ("Platypus", "Mass", 1), ("Caddis", "Time", 4))]
HIVES = []
