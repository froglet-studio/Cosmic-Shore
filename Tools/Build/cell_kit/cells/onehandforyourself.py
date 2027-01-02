"""Sailors standing in a row on a rope, a long way up a tall ship in a storm, rolling up a wet sail by hand.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onehandforyourself"
SEED = 4301
NAME = "One Hand for the Ship and One for Yourself"
DESCRIPTION = "The sail is as big as a tennis court, it is soaking wet, and it does not want to come in. Eleven of them are out along the yard with their feet on one rope and their stomachs over the wood, punching the canvas flat and hauling it up an armful at a time, while the mast leans out over a wave as high as a church and then leans out over the other side. The youngest one is at the very end. She asked to be. Fly in between the masts under the yards, out along the row of boots to the end, and then down through the spray past the bow"
ORIGIN = {
    "maker": "a captain who wanted less sail, now",
    "today": "a rope to stand on",
    "needs": "both hands, really",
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


def swell(d):
    t = math.atan2(d @ F, d @ UP)
    return math.sin(6 * t + 2.2 * (d @ S) + 0.6 * math.sin(3 * d @ S)) + 0.35 * math.sin(11 * t - 5 * (d @ S))


def rise(d):
    return R + 40 + 40 * swell(d)


def ship(w, base, u, f, k, big):
    # it leans right out over one side and then right out over the other
    s = np.cross(u, f)

    def at_(x, z, h):
        return base + (f * x + s * z + u * h) * k
    n = 12
    for j in range(n):
        x = 44 * (j - (n - 1) / 2)
        e = (abs(j - (n - 1) / 2) / 6.6) ** 2.6
        up = 26 * e
        for g in (-1, 1):
            for h in range(3):
                b = (30 + 11 * h) * (1 - e) + 5
                w.part = "hull"
                w.plate(at_(x, g * b, 12 + 32 * h + up), W.unit(s * g - u * 0.3), W.unit(f - s * g * 0.09 * (j - 5.5) * (abs(j - 5.5) > 2.6)), (31 * k, 10 * k, 42 * k), B if h != 1 else W.BLUE)
        w.part = "deck"
        w.plate(at_(x, 0, 84 + up), u, f, (max(16, 92 * (1 - e)) * k, 8 * k, 41 * k), C)
    w.part = "spar"
    stick(w, at_(262, 0, 104), at_(400, 0, 168), 12 * k, 12 * k, C)
    masts = ((150, 400), (0, 440), (-150, 360))
    for m, (x, tall) in enumerate(masts):
        w.part = "mast"
        stick(w, at_(x, 0, 84), at_(x, 0, tall * 0.62), 17 * k, 17 * k, C)
        stick(w, at_(x, 0, tall * 0.62), at_(x, 0, tall), 12 * k, 12 * k, C)
        for y in range(3):
            h = tall * (0.42 + 0.225 * y)
            wide = (150, 122, 88)[y]
            w.part = "yard"
            for g in (-1, 1):
                w.plate(at_(x + 17, g * wide * 0.5, h), u, s, (12 * k, 12 * k, wide * 0.97 * k), C)
            mine = big and m == 1 and y == 1
            if mine:
                bundle(w, at_, u, f, s, x, h, wide, k)
            elif (m + y) % 2 == 0 and y < 2:                      # these are still pulling
                w.part = "sail"
                for a in range(5):
                    for b in range(3):
                        z = (a - 2) * wide * 0.39
                        belly = 36 * (1 - (a - 2) ** 2 / 6.5) * math.sin(math.pi * (b + 0.7) / 3.2)
                        w.plate(at_(x + 24 + belly, z, h - 16 - 27 * b), W.unit(f + s * 0.22 * (a - 2) + u * 0.5 * (b - 1)), u, (wide * 0.375 * k, 5 * k, 26 * k), W.BLUE)
            else:
                w.part = "roll"
                for a in range(7):
                    w.plate(at_(x + 17, (a - 3) * wide * 0.28, h + 14), W.unit(u + f * 0.3 * math.sin(3 * a)), s, (19 * k, 15 * k, wide * 0.26 * k), W.BLUE)
        w.part = "rope"
        for g in (-1, 1):
            for q in (-1, 0, 1):
                stick(w, at_(x + 24 * q - 10, g * 46, 92), at_(x - 4, g * 5, tall * 0.62), 5 * k, 5 * k, A)
            for y in range(4):
                v = (y + 0.7) / 5
                w.plate(at_(x - 8, g * (46 - 41 * v), 92 + (tall * 0.62 - 92) * v), W.unit(s * g + u * 0.3), f, (4 * k, 4 * k, 46 * (1 - v) * k), A)
        if m < 2:
            stick(w, at_(x - 2, 0, tall - 6), at_(masts[m + 1][0], 0, masts[m + 1][1] * 0.64), 5 * k, 5 * k, A)
    stick(w, at_(150, 0, 392), at_(396, 0, 170), 5 * k, 5 * k, A)
    if big:
        for j, (x, z) in enumerate(((-210, 14), (-196, -16), (60, 22), (90, -20), (205, 0))):
            person(w, at_(x, z, 90 + (16 if abs(x) > 190 else 0)), W.unit(u - s * 0.25), f if j != 2 else -f, C, B, (2.4, 2.6) if j < 4 else (1.5, 1.5), 0.62 * k)
        w.part = "wheel"
        hoop(w, at_(-186, 0, 128), f, u, 20 * k, 9, 7 * k, 6 * k, (C,))


def bundle(w, at_, u, f, s, x, h, wide, k):
    # eleven of them, and one sail
    for a in range(11):
        z = (a - 5) * wide * 0.182
        w.part = "canvas"
        for b in range(3):
            w.plate(at_(x + 38 + 7 * b, z, h - 6 - 25 * b - 6 * math.sin(2 * a + b)), W.unit(f + u * (0.8 - 0.7 * b) + s * 0.4 * math.sin(3 * a + b)), W.unit(u + s * 0.3 * math.sin(a)), (wide * 0.172 * k, 6 * k, 25 * k), W.BLUE)
        w.part = "rope"
        if a < 10:
            w.plate(at_(x + 5, z + wide * 0.091, h - 62), u, s, (5 * k, 5 * k, wide * 0.172 * k), A)
        young = a == 10
        p = at_(x + 2, z, h - 58)
        person(w, p, W.unit(u + f * 0.42), f, C if not young else B, W.BLUE if not young else C, (1.2 + 0.4 * (a % 2), 1.5), 0.68 * k)


def ships(w):
    d = W.unit(UP + F * 0.02)
    u = W.unit(d - S * 0.30)
    f = turned(u, F + UP * 0.10)
    ship(w, d * (rise(d) - 14), u, f, 1.0, True)
    for a, q, k, lean in ((2.2, 1.55, 0.62, 0.35), (4.4, 1.75, 0.55, -0.35), (0.3, 2.3, 0.6, 0.3)):
        d = spot(a, q)
        f = turned(d, UP + F * 0.4)
        u = W.unit(d + np.cross(d, f) * lean)
        ship(w, d * (rise(d) - 8), u, turned(u, f), k, False)


def weather(w):
    for i in range(150):                                          # the top of a wave, coming off
        d = spot(2.399963 * i, math.acos(1 - 2 * (i + 0.5) / 150))
        if swell(d) < 0.55 or (d @ UP > 0.86 and abs(d @ S) < 0.18):
            continue
        t = turned(d, F * (d @ UP) - UP * (d @ F))
        s = np.cross(d, t)
        c = d * rise(d)
        w.part = "spray"
        for j in range(6):
            w.plate(c + s * (19 * (j - 2.5)) + d * (16 + 11 * math.sin(2 * j + i)) + t * 12 * (j % 2), W.unit(d + t * math.sin(j)), W.unit(t + s * 0.5 * math.sin(3 * j)), (11, 8, 22), W.BLUE)
    base = UP * (rise(UP))
    for i in range(46):
        a = 2.4 * i
        w.part = "spray"
        p = base + F * (250 + 1.6 * i) + S * (70 + 1.5 * i) * math.cos(a) + UP * (20 + 3.4 * i * abs(math.sin(a)))
        w.plate(p, W.unit(UP + S * math.cos(a)), W.unit(F + UP * math.sin(i)), (10, 8, 17), W.BLUE)
    for i in range(17):                                           # these are enjoying it
        d = spot(2.1 * i, 0.55 + 0.11 * i)
        f = turned(d, spot(2.1 * i + 0.5, 0.55 + 0.11 * i) - d)
        s = np.cross(d, f)
        p = d * (R + 215 + 60 * math.sin(3 * i))
        if abs(d @ S) < 0.2 and d @ UP > 0.6:
            continue
        w.part = "gull"
        w.plate(p, d, f, (11, 10, 38), C)
        for g in (-1, 1):
            w.plate(p + s * g * 21 + d * 6, W.unit(d - s * g * 0.4), s, (15, 5, 34), C)
            w.plate(p + s * g * 50 + d * 8 - f * 7, W.unit(d + s * g * 0.35), W.unit(s - f * g * 0.4), (11, 5, 30), B)


def sea(w):
    def paint(d, i, h):
        v = swell(d)
        return ("crest" if v > 0.72 else "sea", W.BLUE if v > 0.72 else A if v > 0.05 else B if v > -0.55 else C, v > 0.2 and d @ UP < 0.6 and (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ships(w)
    weather(w)
    sea(w)
    core(w)
    air.fill(w, "anchor", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "head", "arm", "man", "wheel", "canvas", "yard", "rope", "mast", "sail", "roll", "spar", "gull", "deck", "hull", "spray", "crest", "sea", "core")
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
    "whole": look(F * 640 + S * 620 + UP * 1000, UP * 620, 104, UP),
    "yard": look(UP * (R + 420) + F * 210 - S * 190, UP * (R + 335) - S * 20, 104, UP),
    "boots": look(UP * (R + 300) - S * 260 + F * 26, UP * (R + 330) + S * 60 + F * 10, 104, UP),
    "deck": look(UP * (R + 190) - F * 330 + S * 30, UP * (R + 200) + F * 90 - S * 60, 104, UP),
    "bow": look(UP * (R + 150) + F * 560 + S * 180, UP * (R + 190), 104, UP),
    "far": look(-F * 860 + S * 640 + UP * 560, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Sails", "membrane": "Rocklight", "cytoplasm": ("Overboard", "streams"), "sky": "Tallships"}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpiderCrab", "Charge", 4), ("Gurnard", "Space", 4), ("BlanketOctopus", "Time", 4), ("Flounder", "Mass", 4), ("Hapalochlaena", "Time", 4))]
HIVES = []
