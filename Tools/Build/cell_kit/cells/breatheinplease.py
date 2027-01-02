"""A canal cut straight through solid rock, as deep as a cathedral and exactly one ship wide, with a ship in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "breatheinplease"
SEED = 4326
NAME = "Everybody Breathe In, Please"
DESCRIPTION = "It saves going all the way round, which is four hundred miles. It took them eleven years to cut, and when they had finished, ships had got bigger. This one fits. There is as much room on each side as you would leave for a cat. The captain is out on the end of the bridge looking down at the wall, and somebody at the back is holding a mattress. People up on the edge are dropping flowers on it. They can see the washing. Fly down between the rock and the side of the ship, under the little tug in front with the rope, and up the cliff to the bridge where everybody is looking over"
ORIGIN = {
    "maker": "people who did not want to go all the way round",
    "today": "eleven years of digging, and a rope",
    "needs": "as much room as you would leave for a cat",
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


SLOT = 70.0
TALL = 372.0


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def rocky(x, z):
    return smooth(860, 700, abs(x)) * smooth(455, 330, abs(z) + 24 * math.sin(0.02 * x))


def rise(d):
    x, z = flat(d)
    if abs(z) < SLOT + 14:
        return R + 6
    return R + 6 + (TALL - 14) * rocky(x, z)


def walls(w):
    # straight through solid rock
    n = 30
    for g in (-1, 1):
        for i in range(n):
            x = -870 + 1740 * (i + 0.5) / n
            top = TALL * rocky(x, 0)
            rows = 8
            for h in range(rows):
                y = 14 + (TALL - 14) / rows * (h + 0.5)
                if y > top:
                    continue
                d, f, s = axes(x, g * SLOT)
                w.part = "cut"
                w.plate(at(x, g * (SLOT + 5 * abs(math.sin(2.1 * i + 1.3 * h))), y), W.unit(-s * g + d * 0.08 * math.sin(i + h) + f * 0.12 * math.sin(2 * i + h)), f, ((TALL - 14) / rows * 0.93, 13, 1740 / n * (R + y) / R * 0.95), (B, B, C, B, W.BLUE, B, C, B)[h])


def ship(w):
    L, half = 236.0, 49.0

    def beam(x):
        return half * (1 - max(0, x) ** 5 * 0.85) * (1 - max(0, -x) ** 6 * 0.45)
    n = 15
    for i in range(n):
        x = -1 + 2 * (i + 0.5) / n
        d, f, s = axes(L * x, 0)
        for g in (-1, 1):
            for h in range(3):
                b = beam(x) * (0.86 + 0.07 * h)
                w.part = "hull"
                turn = 0.0 if x < 0.55 else (x - 0.55) * 1.7
                w.plate(at(L * x, g * b, 25 + 31 * h), W.unit(s * g + f * turn * 0.5), W.unit(f - s * g * turn * 0.5), (29, 8, 2 * L / n * 1.12 * 0.95), W.BLUE if h == 2 else C)
        w.part = "deck"
        w.plate(at(L * x, 0, 106), d, f, (beam(x) * 1.8, 8, 2 * L / n * 1.2 * 0.95), W.BLUE)
        for g in (-1, 1):
            w.part = "rail"
            w.plate(at(L * x, g * beam(x) * 0.94, 124), d, f, (6, 6, 2 * L / n * 1.2 * 0.95), W.BLUE)
    d, f, s = axes(L, 0)
    w.part = "hull"
    for h in range(3):
        w.plate(at(L * 1.01, 0, 25 + 31 * h), f, d, (16, 11, 29), C)
    for k, (a, b, wide) in enumerate(((-196, 118, 38), (-176, 96, 32), (-150, 74, 26))):
        m = 7 - k
        w.part = "cabin"
        for i in range(m):
            x = a + (b - a) * (i + 0.5) / m
            d, f, s = axes(x, 0)
            for g in (-1, 1):
                w.plate(at(x, g * wide, 128 + 34 * k), s * g, f, (29, 7, (b - a) / m * 1.2 * 0.94), W.BLUE)
                w.part = "porthole"
                w.plate(at(x, g * (wide + 6), 130 + 34 * k), s * g, f, (11, 5, 14), A)
                w.part = "cabin"
            w.plate(at(x, 0, 147 + 34 * k), d, f, (wide * 2 + 9, 7, (b - a) / m * 1.25 * 0.95), W.BLUE)
    w.part = "funnel"
    for x in (-86, -6):
        d, f, s = axes(x, 0)
        for h in range(3):
            hoop(w, at(x - 5 * h, 0, 236 + 24 * h), W.unit(d - f * 0.2), f, 21, 8, 22, 9, (C, C, B)[h:h + 1])
    w.part = "smoke"
    for i in range(12):
        x = -20 - 24 * i
        d, f, s = axes(x, 0)
        w.plate(at(x, 9 * math.sin(i), 318 + 9 * i), W.unit(d + s * math.sin(2 * i)), f, (17 + 3 * i, 11, 19 + 3 * i), W.BLUE)
    n = 0
    for i in range(24):
        x = -210 + 17.5 * i
        for g in (-1, 1):
            if x < 122 and x > -200 and (i + g) % 3:
                continue
            n += 1
            d, f, s = axes(x, 0)
            person(w, at(x, g * (beam(x / L) - 7), 111), d, s * g, (A, B, C)[n % 3], (W.BLUE, C, A)[n % 3], (1.3, 1.3) if n % 2 else (2.4, 1.0), 0.40)
    d, f, s = axes(-L + 14, 0)                                    # is holding a mattress
    w.part = "mattress"
    w.plate(at(-L + 8, 56, 92), s, d, (52, 9, 40), A)
    person(w, at(-L + 8, 36, 111), W.unit(d + s * 0.3), s, B, C, (1.1, 1.1), 0.5)


def tug(w):
    # the little tug in front, with the rope
    for i in range(6):
        x = 420 + 17 * i
        d, f, s = axes(x, 0)
        b = 24 * (1 - (i / 6.5) ** 3)
        w.part = "tug"
        for g in (-1, 1):
            w.plate(at(x, g * b, 22), s * g, f, (28, 8, 18), B)
        w.plate(at(x, 0, 31), d, f, (b * 1.7, 7, 18), W.BLUE)
    d, f, s = axes(450, 0)
    w.plate(at(454, 0, 50), d, f, (28, 30, 32), C)
    hoop(w, at(432, 0, 62), d, f, 9, 6, 36, 7, (B,))
    w.part = "line"
    last = at(236, 0, 104)
    for h in range(8):
        q = (h + 1) / 8
        p = at(236 + 180 * q, 0, 104 - 64 * q - 14 * math.sin(math.pi * q))
        stick(w, last, p, 6, 6, W.BLUE)
        last = p


def bridge(w):
    for x0 in (120, -470):
        w.part = "span"
        n = 12
        for i in range(n):
            z = -156 + 312 * (i + 0.5) / n
            d, f, s = axes(x0, z)
            w.plate(at(x0, z, TALL + 24), d, s, (50, 9, 25), C)
            for g in (-1, 1):
                w.plate(at(x0 + 27 * g, z, TALL + 52), d, s, (7, 7, 25), A)
                w.plate(at(x0 + 27 * g, z, TALL + 37), f, W.unit(d + s * (0.9 if i % 2 else -0.9)), (6, 6, 33), A)
                w.plate(at(x0 + 25 * g, z, TALL - 6 - 32 * (abs(z) / 156) ** 2), f, W.unit(s - d * 0.40 * z / 156), (13, 9, 26), A)
        for i in range(9):
            z = -126 + 31 * i
            d, f, s = axes(x0, z)
            person(w, at(x0 + 12, z, TALL + 29), W.unit(d + f * 0.12), f, (B, W.BLUE, A)[i % 3], (C, B)[i % 2], (1.7, 0.8), 0.66)
    w.part = "flower"
    for i in range(70):                                           # are dropping flowers on it
        a = 2.399963 * i
        x, z = 120 + 60 * math.sin(a) * ((i * 0.618) % 1) + 20, 54 * math.sin(3.1 * i)
        y = 250 + 130 * ((i * 0.7549) % 1)
        d, f, s = axes(x, z)
        w.plate(at(x, z, y), W.unit(d + f * math.sin(i) + s * math.cos(2 * i)), W.unit(s + d * math.sin(i)), (10, 5, 10), C if i % 3 else A)


def edge(w):
    n = 0
    for i in range(60):
        x = -640 + 21.8 * i
        for g in (-1, 1):
            if abs(x - 120) < 60 or abs(x + 470) < 60 or (3 * i + g) % 5 == 0:
                continue
            z = g * (SLOT + 38 + 26 * abs(math.sin(2.3 * i)))
            d, f, s = axes(x, z)
            e = W.unit(at(x, z, 0))
            if rise(e) < R + TALL - 60:
                continue
            n += 1
            person(w, e * (rise(e) + 3), W.unit(e - s * g * 0.15), -s * g, (A, W.BLUE, B, A)[n % 4], (C, B, W.BLUE)[n % 3], (2.6, 0.5) if n % 3 == 0 else (0.5, 0.9), 0.68)
    made = []
    k = 0
    for i in range(700):
        d = spot(2.399963 * i, math.acos(1 - 1.98 * (i + 0.5) / 700))
        x, z = flat(d)
        y = rise(d) - R
        if y < 90 and k % 1 == 0:
            if y < 14 and abs(z) > 520 and not any(d @ e > 0.90 for e in made) and k % 2 == 0:
                made.append(d)                                    # everybody else is waiting
                f = turned(d, F)
                s = np.cross(d, f)
                c = d * (R + 8)
                w.part = "boat"
                for g in (-1, 1):
                    w.plate(c + s * 21 * g + d * 15, W.unit(s * g - d * 0.3), W.unit(f - s * g * 0.25), (27, 7, 88), B)
                w.plate(c + d * 19, d, f, (30, 6, 66), W.BLUE)
                stick(w, c + d * 24, c + d * 132, 7, 7, W.BLUE)
                for h in range(3):
                    w.plate(c + d * (48 + 27 * h) - f * (22 - 6 * h), s, d, (46 - 13 * h, 5, 25), C)
            continue
        if abs(z) < SLOT + 110 or any(d @ e > 0.985 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        if k % 5 == 0 and y > TALL - 60:
            home(w, d, f, W.BLUE, C, 0.85, 1, A)
        else:
            w.part = "olive"
            c = d * (rise(d) + 1)
            stick(w, c, c + d * 30, 10, 10, C)
            hoop(w, c + d * 46, d, f, 26, 8, 28, 8, (A,), 0.4)


def sea(w):
    def paint(d, i, h):
        x, z = flat(d)
        if abs(z) < SLOT + 14 or rise(d) < R + 40:
            return ("sea", A, False, 0)
        return ("land", B if rise(d) < R + 270 else C if (i + h) % 2 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ship(w)
    tug(w)
    bridge(w)
    walls(w)
    edge(w)
    sea(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "hat", "head", "arm", "man", "porthole", "flower", "line", "mattress", "funnel", "smoke", "rail", "cabin", "deck", "hull", "tug", "span", "cut", "boat", "window", "house", "roof", "olive", "land", "sea", "core")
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
    "whole": look(F * 760 + S * 460 + UP * 860, UP * 560, 104, UP),
    "bow": look(at(430, 40, 150), at(150, 0, 110), 104, UP),
    "side": look(at(-330, 0, 210), at(60, 0, 130), 104, axes(-330, 0)[0]),
    "bridge": look(at(330, 0, 390), at(60, 0, 270), 104, UP),
    "edge": look(at(-150, 190, 520), at(60, 0, 250), 104, UP),
    "far": look(-F * 960 + S * 560 + UP * 420, UP * 360, 104, UP),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Submarinecut", "cytoplasm": ("Moorings", "streams"), "sky": "Fjord"}
FLORA = [
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Eunice", "Space", 4), ("Porpita", "Charge", 4), ("HorseshoeCrab", "Time", 4), ("Puffer", "Mass", 4), ("Gurnard", "Charge", 4))]
HIVES = []
