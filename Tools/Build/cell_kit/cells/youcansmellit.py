"""A queen's boat coming up a river with a gold back, purple sails and silver oars, and the whole town gone down to look.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "youcansmellit"
SEED = 4505
NAME = "You Can Smell It Before You Can See It"
DESCRIPTION = "He sent for her because he was cross with her. He is a general, and he is sitting in the market on a big chair with nobody left in front of him, because they have all gone down to the river. The back of the boat is beaten gold. The sails are purple, and they have been soaked in scent, so that the wind is slightly drunk. The oars are silver, and they go in and out to a flute. She is lying under a gold tent, being fanned by small boys, and she has not even looked round. He had prepared quite a long speech. He has just sent somebody to ask whether she has had her dinner."
ORIGIN = {
    "maker": "a queen who had been sent for",
    "today": "beaten gold, silver oars and a great deal of scent",
    "needs": "a general with quite a long speech",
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


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def rise(d):
    return table(d, 470, 1.0)


def half(x):
    return 62 * (1 - smooth(60, 262, x) * 0.92) * (1 - smooth(-120, -250, x) * 0.45)


def lift(x):
    return 6 + 118 * smooth(-130, -300, x) ** 1.6 + 58 * smooth(150, 290, x) ** 1.4


def boat(w):
    N = 17
    X = lambda i: -290 + 580 * i / N
    for i in range(N):
        x = X(i + 0.5)
        f = W.unit(G(X(i + 1), lift(X(i + 1)), 0) - G(X(i), lift(X(i)), 0))
        n = W.unit(np.cross(f, S)) if np.cross(f, S) @ UP > 0 else -W.unit(np.cross(f, S))
        L = float(np.linalg.norm(G(X(i + 1), lift(X(i + 1)), 0) - G(X(i), lift(X(i)), 0)))
        c = G(x, lift(x), 0)
        h = half(x)
        gold = C if i < 6 or i > 14 else B
        w.part = "hull"
        w.plate(c + n * 6, n, f, (2 * h * 0.92, 9, L * 0.95), W.BLUE)
        for g in (-1, 1):
            for m in range(3):
                w.plate(c + S * g * (h + 2 + 5 * m) + n * (18 + 25 * m), W.unit(S * g - n * 0.2), f, (24, 9, L * 0.97), (gold, C, gold)[m])
    w.part = "stern"                                              # the back of the boat is beaten gold
    for m in range(8):
        a = 0.10 + 0.30 * m
        c = G(-318 - 34 * math.sin(a * 0.9) + 30 * m * (m > 4) * 0.4, 142 + 27 * m, 0)
        w.plate(c, F, UP, (84 - 7 * m, 17, 26), C)
    for m in range(9):
        a = 0.35 * m - 0.6
        w.plate(G(-318 + 34 * math.cos(a) - 12, 364 + 34 * math.sin(a), 0), S, W.unit(-F * math.sin(a) + UP * math.cos(a)), (26, 13, 14), C)
    w.part = "oar"                                                # the oars are silver
    for i in range(13):
        x = -150 + 27 * i
        for g in (-1, 1):
            a = G(x, 58, (half(x) + 6) * g)
            b = G(x - 26 + 7 * math.sin(i), 4, (half(x) + 124) * g)
            v = W.unit(b - a)
            for m in range(3):
                w.plate(a + (b - a) * (m + 0.5) / 3, UP, v, (6, 6, 42), W.BLUE)
            w.plate(b + v * 14, W.unit(np.cross(v, F)), v, (15, 5, 30), W.BLUE)
    w.part = "mast"
    for x, hh in ((-40, 410), (120, 360)):
        for m in range(8):
            w.plate(G(x, 20 + hh * (m + 0.5) / 8, 0), F, UP, (12, 12, hh / 8 * 0.95), C if m % 2 else W.BLUE)
        w.plate(G(x, 20 + hh, 0), UP, S, (11, 11, 250 if x < 0 else 200), C)
        w.part = "sail"                                           # purple, and soaked in scent
        wd, hh2 = (250, 270) if x < 0 else (200, 236)
        for i in range(7):
            for j in range(8):
                p, q = (i + 0.5) / 7, (j + 0.5) / 8
                bel = 62 * math.sin(math.pi * p) * math.sin(math.pi * (0.12 + 0.8 * q))
                k = 1 - 0.12 * math.sin(math.pi * q)
                c = G(x + 10 + bel, 14 + hh - hh2 * q, wd * k * (p - 0.5))
                nn = W.unit(F + S * (-0.62 * math.cos(math.pi * p)) * -1 * 0.9 + UP * 0.45 * math.cos(math.pi * (0.12 + 0.8 * q)))
                w.plate(c, nn, W.unit(np.cross(nn, S)) if abs(nn @ S) < 0.9 else UP, (wd * k / 7 * 0.96, 6, hh2 / 8 * 1.0), B if (j != 4) else C)
        w.part = "mast"
    w.part = "scent"
    for m in range(14):
        a = 2.4 * m
        hoop(w, G(110 + 21 * m, 250 + 40 * math.sin(a), 70 * math.cos(a)), W.unit(F + S * 0.3 * math.sin(a)), UP, 9 + m, 6, 11, 5, (B,), tilt=0.1)


def tent(w):
    w.part = "tent"                                               # she is lying under a gold tent
    o = G(-196, 40, 0)
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(o + F * 36 * e + S * 40 * g + UP * 52, F, UP, (7, 7, 100), W.BLUE)
    for m in range(3):
        hoop(w, o + UP * (112 + 17 * m), UP, F, 50 - 17 * m, 8 - m, 26, 6, (C, C, W.BLUE), tilt=0.95)
    w.part = "queen"
    w.plate(o + UP * 24, UP, F, (34, 14, 78), B)
    w.plate(o + UP * 37 - F * 4, UP, F, (20, 15, 46), A)
    w.plate(o + UP * 42 + F * 30, UP, F, (17, 17, 17), W.BLUE)
    w.plate(o + UP * 53 + F * 32, UP, F, (20, 7, 20), C)
    for g in (-1, 1):                                             # and she has not even looked round
        person(w, o + S * 27 * g - F * 38 + UP * 8, UP, F, A, C, (2.4, 1.6), 0.62)
        w.part = "fan"
        for m in range(4):
            q = 0.4 * (m - 1.5)
            v = W.unit(UP * math.cos(q) + F * math.sin(q))
            w.plate(o + S * 50 * g + UP * 86 + v * 22, S, v, (13, 4, 42), A)


def banks(w):
    n = 0
    for g in (-1, 1):                                             # they have all gone down to the river
        for lay in range(3):
            for m in range(17):
                x = -392 + 47 * m + 14 * lay
                z = (252 + 34 * lay) * g
                if math.hypot(x, z) > 446 or (g < 0 and lay == 2):
                    continue
                n += 1
                person(w, G(x, 3 + 7 * lay, z), UP, W.unit(-S * g + F * 0.2 * math.sin(n)), (A, A, W.BLUE)[n % 3], (C, W.BLUE, A, B)[n % 4], ((0.4, 2.6), (0.4, 0.4), (2.5, 2.5), (0.4, 0.4))[n % 4], 0.86)
    c = G(30, 0, -386)                                            # and there is nobody left in front of him
    w.part = "chair"
    w.plate(c + UP * 34, UP, S, (62, 12, 58), C)
    w.plate(c + UP * 84 - S * 30, S, UP, (66, 10, 116), C)
    w.plate(c + UP * 12, UP, S, (90, 20, 90), W.BLUE)
    person(w, c + UP * 40, UP, S, B, C, (1.1, 1.1), 1.15)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.62 or abs(d @ S) < 0.44

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 5 == 0:                                            # a temple
            c = d * (rise(d) + 4)
            s = np.cross(d, f)
            w.part = "temple"
            w.plate(c + d * 6, d, f, (110, 12, 96), W.BLUE)
            for x2 in range(4):
                for g in (-1, 1):
                    for m in range(2):
                        w.plate(c + s * 28 * (x2 - 1.5) + f * 34 * g + d * (30 + 38 * m), f, d, (13, 13, 36), W.BLUE if m else C)
            for g in (-1, 1):
                w.plate(c + s * 28 * g + d * 100, W.unit(d + s * g * 0.42), f, (62, 9, 98), C)
            return
        home(w, d, f, (W.BLUE, A, W.BLUE)[k % 3], C, 1.25, 1 + k % 2, B)
    spread(w, 126, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.40:
            return ("river", A if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 9)
        return ("bank", W.BLUE if d @ UP > 0.7 and (i + h) % 4 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(7 * lat) > 0.1 else (W.BLUE, 0))


def build(w):
    boat(w)
    tent(w)
    banks(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    boat(w)
    tent(w)
    banks(w)
    town(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="leaf")
    land.first(w, "fan", "queen", "hat", "arm", "man", "chair", "tent", "oar", "mast", "sail", "stern", "hull", "scent", "temple", "window", "house", "wall", "roof", "river", "bank", "core", "core")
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
    "whole": look(F * 640 + S * 620 + UP * 1080, UP * 700, 104, UP),
    "bow": look(G(400, 90, 120), G(-60, 190, 0), 106, UP),
    "deck": look(G(70, 110, 14), G(-240, 110, 0), 108, UP),
    "oars": look(G(-240, 60, 210), G(140, 110, 60), 106, UP),
    "behind": look(G(-140, 440, 170), G(120, 120, -30), 106, UP),
    "general": look(G(60, 210, -520), G(0, 160, 0), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Fishingvillage", "cytoplasm": ("Treasurefleet", "streams"), "sky": "Pleats"}
FLORA = [
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jacana", "Time", 4), ("Betta", "Space", 4), ("Macrochelys", "Charge", 4), ("Manatee", "Mass", 2), ("Paddlefish", "Time", 4))]
HIVES = []
