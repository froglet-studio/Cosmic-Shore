"""A village where the corn has got better houses than the people, each one standing on eight stone legs with a hat on every leg.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mouseproof"
SEED = 4336
NAME = "The Mice Have Been Trying Since 1690"
DESCRIPTION = "They look like very small chapels. Each one is as long as a bus, with a pointed roof and a stone knob at both ends and slits all down the sides for the wind to go through. It stands on legs, and on top of every leg there is a flat round stone, and a mouse can go up a leg but it cannot walk upside down. They have had three hundred years to think of something. The steps stop one step short on purpose. There are sixty of them, all on one great bare rock by the sea, under a castle. Fly under the floors between the legs, up past the slits where you can see the corn, and round by the mice, who are having a meeting"
ORIGIN = {
    "maker": "some people who had had enough",
    "today": "granite legs with granite hats on",
    "needs": "a mouse who can walk upside down",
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


def rise(d):
    x, z = flat(d)
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 6 + 46 * smooth(1.22, 1.02, t + 0.05 * math.sin(4 * math.atan2(d @ S, d @ F))) + 74 * smooth(210, 120, math.hypot(x + 330, z))


def store(w, c, d, f, k, K=1.0):
    s = np.cross(d, f)
    P = lambda x, z, y: c + (f * x + s * z + d * y) * K
    for i in range(4):
        for g in (-1, 1):
            x = 38 * (i - 1.5)
            w.part = "leg"
            w.plate(P(x, 15 * g, 19), s, d, (9 * K, 9 * K, 40 * K), W.BLUE)
            w.part = "stopper"
            w.plate(P(x, 15 * g, 42), d, f, (21 * K, 5 * K, 21 * K), A)
    w.part = "deck"
    w.plate(P(0, 0, 49), d, f, (44 * K, 7 * K, 146 * K), W.BLUE)
    for g in (-1, 1):
        for i in range(9):
            w.part = "slat"
            w.plate(P(16 * (i - 4), 19 * g, 75), s * g, d, (10 * K, 6 * K, 43 * K), B)
        w.part = "end"
        w.plate(P(73 * g, 0, 77), f * g, d, (38 * K, 6 * K, 48 * K), B)
        w.part = "tiles"
        for i in (-1, 0, 1):
            w.plate(P(51 * i, 13 * g, 109), W.unit(d + s * g * 0.85), f, (37 * K, 6 * K, 49 * K), C)
        w.part = "knob"
        w.plate(P(72 * g, 0, 129), f, d, (11 * K, 8 * K, 22 * K), C)
    w.part = "corn"
    for i in range(4):
        w.plate(P(34 * (i - 1.5), 0, 68), W.unit(d + s * 0.2 * math.sin(3 * i + k)), f, (25 * K, 17 * K, 29 * K), C)
    w.part = "step"
    for h in range(3):                                            # one step short
        w.plate(P(104 - 11 * h, 0, 5 + 10 * h), d, s, (11 * K, 9 * K, 27 * K), W.BLUE)


def village(w):
    k = 0
    for i in range(9):
        for j in range(5):
            x, z = -430 + 116 * i + 30 * (j % 2), -276 + 138 * j + 16 * math.sin(2 * i)
            if math.hypot(x + 330, z) < 235 or math.hypot(x, z) > 455 or math.hypot(x - 96, z - 0) < 74:
                continue
            k += 1
            c, d = on(x, z)
            a = 0.45 * math.sin(1.9 * k) + (math.pi / 2 if k % 5 == 0 else 0)
            store(w, c + d * 5, d, turned(d, S * math.cos(a) + F * math.sin(a)), k, 0.80)


def mouse(w, c, d, f, K, hue, up=0.0):
    s = np.cross(d, f)
    v = W.unit(f + d * up)
    n = W.unit(d - v * (d @ v))
    w.part = "mouse"
    w.plate(c + (n * 11 - v * 7) * K, n, v, (19 * K, 18 * K, 19 * K), hue)
    w.plate(c + (n * 10 + v * 10) * K, n, v, (15 * K, 14 * K, 15 * K), hue)
    w.plate(c + (n * 15 + v * 24) * K, W.unit(n + v * 0.3), v, (11 * K, 10 * K, 13 * K), hue)
    w.part = "ear"
    for g in (-1, 1):
        w.plate(c + (n * 26 + v * 21 + s * 9 * g) * K, v, n, (12 * K, 3 * K, 13 * K), C)
    w.part = "tail"
    for j in range(3):
        w.plate(c + (n * (4 + 3 * j * j) - v * (24 + 13 * j)) * K, n, W.unit(v - n * 0.4 * j), (4 * K, 4 * K, 13 * K), C)


def meeting(w):
    c0, d0 = on(96, 0)
    for i in range(11):
        q = math.tau * i / 11
        r = 46
        c, d = on(96 + r * math.cos(q), r * math.sin(q))
        f = turned(d, c0 - c)
        mouse(w, c + d * 5, d, f, 0.72, (A, B, W.BLUE)[i % 3], 0.35 if i % 3 == 0 else 0.0)
    mouse(w, c0 + d0 * 18, d0, turned(d0, F), 0.95, C, 0.9)      # who has got an idea
    w.part = "step"
    w.plate(c0 + d0 * 10, d0, turned(d0, F), (30, 10, 30), B)
    for i, (x, z) in enumerate(((-60, 138), (180, -140), (210, 150), (-120, -150), (300, 20))):   # and some who are still trying
        c, d = on(x, z)
        mouse(w, c + d * 6, d, turned(d, S * math.cos(i) + F * math.sin(i)), 0.6, (B, A)[i % 2], 0.7)


def castle(w):
    c, d = on(-330, 0)
    f = turned(d, F)
    s = np.cross(d, f)
    n = 28
    for h in range(4):
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            o = f * math.cos(q) + s * math.sin(q)
            if h < 2 and abs(math.sin(q / 2)) < 0.13:
                continue
            w.part = "wall"
            w.plate(c + o * 92 + d * (12 + 27 * h), o, d, (19.5, 11, 25.5), W.BLUE if (i + h) % 4 else B)
    for i in range(n // 2):
        q = math.tau * (2 * i + 0.5) / n
        o = f * math.cos(q) + s * math.sin(q)
        w.plate(c + o * 92 + d * 118, o, d, (17, 11, 17), B)
    for h in range(8):
        w.part = "keep"
        for g in (-1, 1):
            w.plate(c + f * 27 * g + d * (12 + 27 * h), f, s, (25.5, 10, 62), B if h % 2 else W.BLUE)
            w.plate(c + s * 27 * g + d * (12 + 27 * h), s, f, (25.5, 10, 42), W.BLUE if h % 2 else B)
    for i in range(12):
        q = math.tau * (i + 0.5) / 12
        o = f * math.cos(q) + s * math.sin(q)
        w.plate(c + o * 38 + d * 232, o, d, (13, 9, 17), C)
    stick(w, c + d * 215, c + d * 300, 6, 6, C)
    w.part = "flag"
    for j in range(3):
        w.plate(c + d * (284 + 3 * math.sin(2 * j)) + f * (13 + 21 * j), W.unit(s + f * 0.4 * math.cos(2 * j)), f, (26, 4, 21), A)


def farmers(w):
    for i, (x, z) in enumerate(((20, -75), (45, 92), (-70, 60), (250, -60), (150, 88), (-60, -70), (330, 110))):
        c, d = on(x, z)
        f = turned(d, F * math.cos(2 * i) + S * math.sin(2 * i))
        person(w, c + d * 4, d, f, (A, B, W.BLUE)[i % 3], C, (1.3, 1.3), 0.7)
        w.part = "basket"
        hoop(w, c + d * 44 + f * 32, d, f, 11, 7, 14, 5, (C,), -0.3)
        w.plate(c + d * 50 + f * 32, d, f, (14, 9, 14), A)


def shore(w):
    def clear(d, x, z):
        return d @ UP > 0.18

    def put(k, d, x, z):
        f = turned(d, UP * math.sin(k) + F * math.cos(k) + S * 0.3)
        s = np.cross(d, f)
        c = d * (R + 9)
        w.part = "boat"
        for m in (-1, 1):
            w.plate(c + s * 14 * m + d * 10, W.unit(s * m - d * 0.4), f, (21, 6, 78), (C, B)[k % 2])
        w.plate(c + f * 46 + d * 13, W.unit(f - d * 0.3), s, (18, 6, 19), (C, B)[k % 2])
        if k % 2:
            person(w, c + d * 7, d, f, W.BLUE, C, (1.4, 1.4), 0.55)
        else:
            w.part = "sail"
            for h in range(3):
                w.plate(c + d * (40 + 29 * h) - f * 3 * h, s, f, (27, 5, 56 - 16 * h), (W.BLUE, C)[k % 4 // 2])
    spread(w, 74, clear, put)


def rock(w):
    def paint(d, i, h):
        if rise(d) < R + 26:
            return ("sea", (A, W.BLUE, B, W.BLUE, A, W.BLUE, B, C)[(i // 2 + 3 * h) % 8], (i + h) % 3 == 0, 0)
        return ("rock", C if (i + 2 * h) % 5 == 0 else W.BLUE, False, 0)
    ground(w, rise, 58, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < -0.2 else (C, 0))


def build(w):
    meeting(w)
    village(w)
    castle(w)
    farmers(w)
    shore(w)
    rock(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    meeting(w)
    village(w)
    castle(w)
    farmers(w)
    shore(w)
    rock(w)
    core(w)
    air.fill(w, "leaf", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="sheep")
    land.first(w, "hat", "head", "arm", "man", "ear", "tail", "mouse", "basket", "step", "stopper", "leg", "knob", "corn", "slat", "end", "deck", "tiles", "flag", "keep", "wall", "boat", "sail", "rock", "sea", "core", "core")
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
    "whole": look(F * 660 + S * 700 + UP * 900, UP * 520, 104, UP),
    "under": look(at(300, 72, 128), at(60, 10, 60), 104, UP),
    "meeting": look(at(170, 62, 116), at(80, -10, 66), 104, UP),
    "roofs": look(at(420, -150, 260), at(-120, 20, 90), 104, UP),
    "castle": look(at(-60, 100, 190), at(-330, 0, 230), 104, UP),
    "far": look(-F * 960 - S * 420 + UP * 420, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Caps", "membrane": "Walkingtown", "cytoplasm": ("Crumbs", "streams"), "sky": "Fromtheroof"}
FLORA = [
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
    {"species": "Rosette", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Hobby", "Time", 3), ("Pachycephalosaurus", "Mass", 2), ("Kestrel", "Charge", 2), ("Protoceratops", "Space", 2))]
HIVES = []
