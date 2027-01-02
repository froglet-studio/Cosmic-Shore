"""Eighty people with a rope over their shoulders, pulling a ship up a river the wrong way.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "leanonit"
SEED = 4337
NAME = "The Wind Is No Help Either"
DESCRIPTION = "The river wants to go down and the ship wants to go up, so there has to be somebody in the middle. There are eighty of them on one rope, along the edge, in the mud, all leaning so far over that if it broke they would be flat on their faces. There is a man in front called the Bump who starts the song. You put your foot down on the word and not before. It is eleven hundred miles. The cook is on the ship with his feet up and he waves at the ladies on the other ship, which is going down, and has a sail up, and is not even trying. Fly along the rope over all their backs, round the bow, and up between the masts"
ORIGIN = {
    "maker": "a river that wants to go down",
    "today": "one rope, and the word to pull on",
    "needs": "a bit of wind from behind",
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


WIDE = 128.0


def rise(d):
    x, z = flat(d)
    if d @ UP < -0.9:
        return R + 26
    k = abs(z + 24 * math.sin(0.0072 * x)) - WIDE
    return R + 5 + 20 * smooth(0, 26, k) + (34 + 22 * math.sin(0.011 * x)) * smooth(70, 230, k)


def bank(x, off):
    return WIDE + off - 24 * math.sin(0.0072 * x)


def ship(w, x0, z0, g, hue, sails):
    """g is which way it wants to go"""
    L, H = 150.0, 46.0

    def beam(t):
        return H * (1 - max(0, t) ** 4 * 0.8) * (1 - max(0, -t) ** 5 * 0.4)
    n = 12
    for i in range(n):
        t = -1 + 2 * (i + 0.5) / n
        x = x0 + g * L * t
        d, f, s = axes(x, z0)
        f = f * g
        for m in (-1, 1):
            for h in range(3):
                b = beam(t) * (0.80 + 0.10 * h)
                turn = 0.0 if t < 0.5 else (t - 0.5) * 1.6
                w.part = "hull"
                w.plate(at(x, z0 + m * b, 16 + 21 * h + 9 * t * t * h), W.unit(s * m + f * turn * 0.5 - d * 0.16), W.unit(f - s * m * turn * 0.5), (19.5, 7, 2 * L / n * 1.05), W.BLUE if h == 1 else hue)
        w.part = "deck"
        w.plate(at(x, z0, 58), d, f, (beam(t) * 1.6, 6, 2 * L / n * 1.02), W.BLUE)
    d, f, s = axes(x0 - g * 104, z0)
    f = f * g
    w.part = "cabin"
    c = at(x0 - g * 100, z0, 62)
    for m in (-1, 1):
        w.plate(c + s * 25 * m + d * 18, s, f, (34, 6, 62), B)
        w.plate(c + f * 30 * m + d * 18, f, s, (34, 6, 42), B)
    w.plate(c + d * 39, d, f, (62, 7, 76), C)
    for mast, high in ((-26, 250), (62, 214)):
        d, f, s = axes(x0 + g * mast, z0)
        f = f * g
        c = at(x0 + g * mast, z0, 60)
        w.part = "mast"
        for h in range(3):
            stick(w, c + d * high * h / 3, c + d * high * (h + 1) / 3, 9 - h, 9 - h, C)
        for h, wide in ((0.45, 118), (0.86, 88)):
            w.plate(c + d * high * h + f * 7, d, s, (7, 7, wide), C)
            if sails:
                w.part = "sail"
                for a in range(4):
                    for b in range(3):
                        y = high * h - 12 - 27 * b
                        w.plate(c + d * y + s * wide * (a - 1.5) / 4 + f * (14 + 17 * math.sin(math.pi * (b + 0.6) / 3.3)), W.unit(f + d * 0.4 * math.cos(math.pi * (b + 0.6) / 3.3)), s, (26, 5, wide / 4 * 0.94), A if (a + b) % 3 else W.BLUE)
            else:                                                 # rolled up
                w.part = "sail"
                for a in range(6):
                    w.plate(c + d * (high * h + 9) + f * 8 + s * wide * (a - 2.5) / 6, W.unit(d + f * 0.3), s, (13, 9, wide / 6 * 0.85), W.BLUE)
            w.part = "mast"
        w.part = "pennant"
        for j in range(3):
            w.plate(c + d * (high + 5) - f * (11 + 15 * j) + d * 3 * math.sin(2 * j), W.unit(s + f * 0.3 * math.cos(2 * j)), f, (11, 3, 14), C)


def ours(w):
    ship(w, -330.0, 10.0, 1, C, False)


def theirs(w):
    ship(w, 250.0, -62.0, -1, B, True)
    for i in range(4):                                            # ladies, with parasols
        x = 330 - 26 * i
        d, f, s = axes(x, -40)
        c = at(x, -40 + 6 * (i % 2), 62)
        person(w, c, d, s, (A, C, W.BLUE)[i % 3], C, (2.7, 0.4), 0.55)
        w.part = "parasol"
        hoop(w, c + d * 74 - s * 12, d, f, 14, 7, 19, 4, (C, A), 1.6)


def cook(w):
    d, f, s = axes(-330, 10)
    c = at(-352, 10, 63)
    person(w, c, W.unit(d * 0.5 - f), W.unit(d + f * 0.5), W.BLUE, C, (2.6, 1.5), 0.62)


def pullers(w):
    # leaning on it
    last = at(-172, 14, 96)
    n = 40
    pts = []
    for i in range(n):
        x = 20 + 15.4 * i
        z = bank(x, 36)
        c, d = on(x, z)
        f = turned(d, F)
        s = np.cross(d, f)
        for g in (-1, 1):
            lean = 0.78 + 0.10 * math.sin(2 * i + g)
            hue = B if (i // 4) % 2 else W.BLUE
            K = 0.60
            u = W.unit(d + f * lean)
            v = W.unit(f - d * lean)
            person(w, c + d * 3 + s * 13 * g + f * 4 * g, u, v, hue, (C, A)[(i + g) % 2], (0.9, 0.2), K)
        pts.append(c + d * 45)
    w.part = "rope"
    stick(w, last, last + (pts[0] - last) * 0.5, 6, 6, C)
    stick(w, last + (pts[0] - last) * 0.5, pts[0], 6, 6, C)
    for i in range(0, n - 2, 2):
        stick(w, pts[i], pts[i + 2], 5, 5, C)
    c, d = on(20 + 15.4 * n + 36, bank(20 + 15.4 * n + 36, 36))   # the Bump, who starts the song
    person(w, c + d * 3, W.unit(d - F * 0.1), turned(d, -F), A, C, (2.5, 2.5), 0.95)


def reeds(w):
    k = 0
    for i in range(62):
        x = -900 + 30 * i
        for g in (-1, 1):
            for m in range(3):
                k += 1
                if g > 0 and (k % 3 or -10 < x < 800):
                    continue
                z = -24 * math.sin(0.0072 * x) + g * (WIDE - 7 + 9 * m)
                c, d = on(x + 7 * math.sin(3 * k), z)
                f = turned(d, F)
                s = np.cross(d, f)
                high = 40 + 14 * math.sin(2.3 * k)
                v = W.unit(d + f * 0.18 * math.sin(k) - s * g * 0.15)
                w.part = "reed"
                w.plate(c + v * high / 2, W.unit(f - v * (f @ v)), v, (9, 5, high), A)
                if k % 2:
                    w.plate(c + v * (high + 8), W.unit(f - v * (f @ v)), v, (8, 7, 17), C)


def country(w):
    def clear(d, x, z):
        return abs(z) < WIDE + 105

    def put(k, d, x, z):
        f = turned(d, -S * (1 if z > 0 else -1) + F * 0.2 * math.sin(k))
        if k % 3 == 0:
            home(w, d, f, (W.BLUE, B)[k % 2], C, 0.95, 1, C)
            return
        w.part = "birch"
        c = d * (rise(d) + 3)
        K = 0.9 + 0.3 * abs(math.sin(1.3 * k))
        for h in range(3):
            stick(w, c + d * 24 * h * K, c + d * 24 * (h + 1) * K, 8, 8, W.BLUE if h % 2 else C)
        for h in range(3):
            hoop(w, c + d * (62 + 25 * h) * K, d, f, (22, 26, 14)[h] * K, 6, 27 * K, 7, (A,) if k % 2 else (B,), (-0.3, 0.2, 0.9)[h], 0.5 * h)
    spread(w, 190, clear, put)


def river(w):
    def paint(d, i, h):
        if rise(d) < R + 14:
            return ("river", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
        x, z = flat(d)
        k = abs(z + 24 * math.sin(0.0072 * x)) - WIDE
        if z > 0 and k < 70:
            return ("path", C, False, 0)
        return ("land", W.BLUE if (i + h) % 3 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pullers(w)
    cook(w)
    ours(w)
    theirs(w)
    reeds(w)
    country(w)
    river(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pullers(w)
    cook(w)
    ours(w)
    theirs(w)
    reeds(w)
    country(w)
    river(w)
    core(w)
    air.fill(w, "tree", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="barrel")
    land.first(w, "hat", "head", "arm", "man", "rope", "parasol", "pennant", "mast", "cabin", "deck", "hull", "sail", "reed", "window", "house", "roof", "birch", "path", "land", "river", "core", "core")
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
    "whole": look(F * 460 + S * 760 + UP * 900, UP * 520, 104, UP),
    "rope": look(at(-40, 210, 150), at(330, 150, 70), 104, UP),
    "front": look(at(740, 120, 110), at(330, 150, 60), 104, UP),
    "bow": look(at(-90, 60, 130), at(-360, 6, 150), 104, UP),
    "passing": look(at(60, 40, 130), at(290, -70, 170), 104, UP),
    "far": look(-F * 700 - S * 760 + UP * 560, UP * 460, 104, UP),
}
PARTS = {"nucleus": "Knot", "membrane": "Knotwork", "cytoplasm": ("Tracks", "streams"), "sky": "Everythingup"}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Eunice", "Time", 4), ("Cowfish", "Mass", 4), ("Zalophus", "Charge", 2), ("Tridacna", "Space", 4), ("MantisShrimp", "Space", 4))]
HIVES = []
