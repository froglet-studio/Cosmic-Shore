"""Fishermen at night on a black river, each with a basket of fire on a pole and ten birds on strings who do the fishing.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everyeighthone"
SEED = 4306
NAME = "Every Eighth One Is Theirs"
DESCRIPTION = "The fire hangs out in front in an iron basket and spits, and the fish come up to look at it. Then the birds go in. He has ten of them on ten strings, all going different ways under the water, and the strings never get into a tangle, because he started when he was six. Each bird comes up with a fish that it can not swallow, and he has it out in one go. The birds can count. After seven they stop and look at him until they have had one of their own. Fly down the black river from fire to fire, in under the strings beside the boat, and down with the birds"
ORIGIN = {
    "maker": "somebody who started when they were six",
    "today": "ten birds, ten strings, and one fire",
    "needs": "a dark night with no moon",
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


HALF = 236.0
TOPW = 138.0
BANK = 150.0
FIRES = [(0.0, 0, 1.75), (0.62, -60, 1.0), (-0.60, 70, 1.0), (1.20, 50, 1.0), (-1.22, -50, 1.0), (1.85, -40, 1.0), (-1.90, 50, 1.0), (2.55, 30, 1.0), (-2.60, -30, 1.0)]


def rise(d):
    z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * (R + 40) + 12 * math.sin(5 * math.atan2(d @ F, d @ UP))
    return R + 6 + (BANK - 6) * smooth(HALF - 16, HALF + 16, z) + 12 * smooth(330, 520, z) * (1 + math.sin(6 * d @ F + 3 * d @ UP))


def bird(w, p, d, f, k, hue, wet):
    s = np.cross(d, f)
    w.part = "bird"
    w.plate(p, d, f, (18 * k, 16 * k, 44 * k), hue)
    w.plate(p + (f * 30 + d * 7) * k, W.unit(d - f * 0.4), W.unit(f + d * 0.4), (9 * k, 9 * k, 25 * k), hue)
    w.plate(p + (f * 48 + d * 14) * k, d, f, (11 * k, 11 * k, 14 * k), hue)
    w.plate(p - f * 30 * k, d, f, (13 * k, 5 * k, 19 * k), hue)
    w.part = "beak"
    w.plate(p + (f * 62 + d * 13) * k, d, f, (5 * k, 5 * k, 15 * k), C)
    w.part = "bird"
    for g in (-1, 1):
        u = W.unit(s * g - f * (0.9 if wet else 0.2) + d * (0.0 if wet else 0.8))
        w.plate(p + s * g * 11 * k + u * 17 * k, W.unit(np.cross(u, f)), u, (17 * k, 5 * k, 32 * k), hue)


def boats(w):
    for n, (t0, z0, k) in enumerate(FIRES):
        d, f, s = axes(0, z0, t0)
        g0 = 1 if n % 2 == 0 else -1
        f = f * g0
        s = np.cross(d, f)
        c = d * (R + TOPW + 6)
        w.part = "raft"
        for j in range(5):
            for x in range(3):
                w.plate(c + (s * (13 * j - 26) + f * (62 * x - 62) + d * (12 * (x == 2) + 4 * (x == 0))) * k, d, W.unit(f + d * 0.2 * (x == 2)), (12 * k, 11 * k, 60 * k), W.BLUE if j % 2 else B)
        w.part = "pole"
        a = c + f * 84 * k + d * 14 * k
        b = c + (f * 128 + d * 88) * k
        stick(w, a, b - d * 38 * k - f * 5 * k, 7 * k, 7 * k, W.BLUE)
        q = b - d * 22 * k
        w.part = "basket"
        hoop(w, q, d, f, 17 * k, 7, 21 * k, 5 * k, (B,), -0.4)
        w.part = "flame"
        for j in range(9):
            a2 = 2.4 * j
            o = f * math.cos(a2) + s * math.sin(a2)
            v = W.unit(d + o * 0.35)
            w.plate(q + d * (16 + 5 * (j % 3)) * k + o * 8 * k + v * 13 * k, W.unit(np.cross(v, o) + o * 0.1), v, (13 * k, 6 * k, (30 + 8 * (j % 3)) * k), C)
        w.part = "spark"
        for j in range(8):
            w.plate(q + (d * (62 + 17 * j) - f * 9 * j + s * 14 * math.sin(2.1 * j)) * k, W.unit(d + s * math.sin(j)), f, (7 * k, 5 * k, 9 * k), C)
        m = c - f * 20 * k + d * 9 * k
        person(w, m, d, f, B, C, (1.35, 1.6), 1.05 * k)
        w.part = "skirt"
        hoop(w, m + d * 36 * k, d, f, 19 * k, 8, 34 * k, 5 * k, (C,), -0.35)
        hand = m + (d * 64 + f * 34) * k
        for j in range(10):                                       # and never a tangle
            a2 = 2.3 * (j - 4.5) / 4.5
            o = f * math.cos(a2) + s * math.sin(a2)
            deep = j % 3 != 0
            far = (84 + 27 * (j % 4)) * (k if k < 1.2 else 1.25)
            p = d * (R + (TOPW - 22 - 21 * (j % 4) if deep else TOPW + 12)) + (d * (d @ (c - d * (R + TOPW + 6)))) + (c - d * (d @ c)) + (f * 60 * k + o * far)
            e = W.unit(p)
            z = math.asin(max(-1.0, min(1.0, e @ S))) * (R + 40)
            if abs(z) > HALF - 34:
                continue
            u = turned(e, o)
            bird(w, p, W.unit(e + (u * 0.5 if deep else 0 * u)), W.unit(u - e * (0.5 if deep else 0)), 0.85 if k < 1.2 else 1.15, A, deep)
            w.part = "string"
            for h in range(3):
                g1, g2 = hand + (p - hand) * (h / 3), hand + (p - hand) * ((h + 1) / 3)
                lift = d * 16 * k
                y1, y2 = 4 * (h / 3) * (1 - h / 3), 4 * ((h + 1) / 3) * (1 - (h + 1) / 3)
                g1, g2 = g1 + lift * y1, g2 + lift * y2
                w.plate((g1 + g2) / 2, W.unit(np.cross(g2 - g1, s + d * 0.1)), W.unit(g2 - g1), (4, 4, float(np.linalg.norm(g2 - g1)) * 0.93), A)
            if deep and j % 2:
                w.part = "fish"
                r = p + u * 78 - e * 34
                w.plate(r, np.cross(e, u), u, (15, 8, 28), C)
                w.plate(r - u * 21, np.cross(e, u), u, (20, 5, 11), C)
        for x in range(1, 3):                                     # these are counting
            bird(w, c + (-f * (34 + 26 * x) + s * (18 * (-1) ** x) + d * 20) * k, W.unit(d - f * 0.1), turned(d, f + s * (-1) ** x), 0.8 * k, A, False)


def water(w):
    for i in range(66):
        t = math.tau * i / 66
        for j in range(6):
            x = 74 * (j - 2.5) + 14 * math.sin(2.2 * i + j)
            if (i * 2 + j) % 3 == 0 or any(abs(math.atan2(math.sin(t - a), math.cos(t - a))) * (R + 40) < 150 * k and abs(x - z) < 100 * k for a, z, k in FIRES):
                continue
            d, f, s = axes(0, x, t)
            near = min(abs(math.atan2(math.sin(t - a), math.cos(t - a))) for a, z, k in FIRES) < 0.36
            w.part = "top"
            w.plate(d * (R + TOPW), d, f, (22, 6, 44), C if near and (i + j) % 3 == 1 else B)
    for i in range(150):
        t = 2.399963 * i
        x = (HALF - 50) * math.sin(5.1 * i)
        h = 34 + 62 * ((i * 0.618) % 1)
        d, f, s = axes(0, x, t)
        f = f * (1 if i % 5 else -1)
        w.part = "fish"
        if any(abs(math.atan2(math.sin(t - a), math.cos(t - a))) < 0.24 for a, z, k in FIRES):
            continue
        s = np.cross(d, f)
        w.plate(d * (R + h), s, f, (16, 8, 30), C if i % 3 else A)
        w.plate(d * (R + h) - f * 22, s, f, (21, 5, 11), C if i % 3 else A)


def banks(w):
    made = []
    k = 0
    for i in range(420):
        z = 1 - 2 * (i + 0.5) / 420
        a = 2.399963 * i
        d = W.unit(S * z + (F * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z))
        if abs(math.asin(z)) * (R + 40) < HALF + 62 or any(d @ e > 0.966 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, -S * math.copysign(1, z))
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 4 == 0:
            home(w, d, f, W.BLUE, B, 0.95, 1, C)
        elif k % 4 == 1:
            person(w, c, d, f, (A, W.BLUE, B)[k % 3], (B, C)[k % 2], (2.0, 0.5), 0.95)
            w.part = "lantern"
            stick(w, c + s * 30, c + s * 30 + d * 96, 6, 6, W.BLUE)
            hoop(w, c + s * 30 + d * 78 + f * 16, d, f, 11, 6, 27, 6, (C,))
        else:
            w.part = "bamboo"
            for g in range(4):
                o = f * math.cos(1.6 * g + k) + s * math.sin(1.6 * g + k)
                v = W.unit(d + o * 0.16)
                for h in range(3):
                    w.plate(c + o * 13 + v * (24 + 46 * h) + o * 3 * h * h, W.unit(np.cross(v, s)), W.unit(v + o * 0.09 * h), (10 - h, 10 - h, 43), A)
                w.plate(c + o * 40 + v * 146, W.unit(d + o * 0.4), W.unit(o - d * 0.5), (12, 4, 42), A)


def country(w):
    def paint(d, i, h):
        y = rise(d) - R
        if y < 60:
            t = math.atan2(d @ F, d @ UP)
            lit = min(math.hypot(math.atan2(math.sin(t - a), math.cos(t - a)) * (R + 40), math.asin(d @ S) * (R + 40) - z) / k for a, z, k in FIRES) < 118
            return ("bed", C if lit else W.BLUE if (i + h) % 3 else B, False, 0)
        if y < BANK + 2:
            return ("edge", C, False, 0)
        return ("bank", B if (i + 2 * h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    boats(w)
    water(w)
    banks(w)
    country(w)
    core(w)
    air.fill(w, "fish", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="lantern")
    land.first(w, "hat", "head", "arm", "man", "pole", "beak", "bird", "string", "flame", "spark", "basket", "skirt", "raft", "fish", "top", "lantern", "window", "house", "roof", "bamboo", "bed", "edge", "bank", "core")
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
    "whole": look(F * 560 + S * 620 + UP * 1040, UP * 560, 104, UP),
    "boat": look(at(330, 130, 260), at(20, 0, 190), 104, UP),
    "under": look(at(290, -20, 56), at(60, 10, 110), 104, UP),
    "fire": look(at(-190, 60, 330), at(190, 0, 170), 104, UP),
    "river": look(at(-60, 0, 290, 0.95), at(-260, 0, 160, 0.95), 104, at(0, 0, 0, 0.8)),
    "far": look(-F * 860 + S * 560 + UP * 640, UP * 280, 104, UP),
}
PARTS = {"nucleus": "Campfires", "membrane": "Alwaysabigger", "cytoplasm": ("Procession", "layers"), "sky": "Backintheday"}
FLORA = [
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Remora", "Time", 4), ("FanWorm", "Space", 4), ("Physalia", "Mass", 4), ("Hymenocera", "Charge", 4), ("Uca", "Space", 4))]
HIVES = []
