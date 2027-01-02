"""A white city in the middle of a lake, with long straight roads coming to it over the water and a tall temple in the middle.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theythoughttheyweredreaming"
SEED = 4374
NAME = "They Asked Each Other If They Were Dreaming"
DESCRIPTION = "They came over the pass between two volcanoes and there it was. It was bigger than any town they had ever seen, and it was standing in a lake. There are three roads over the water with bridges in them that lift out, thousands of canoes, and fields that were made by hand out of mud. Come in along one of the roads."
ORIGIN = {
    "maker": "an eagle that sat down on a cactus",
    "today": "a city, a lake and three straight roads",
    "needs": "somebody coming over the hill for the first time",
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


ROADS = (0.5, 0.5 + math.tau / 3, 0.5 + 2 * math.tau / 3)
FIRE = tuple(W.unit(UP * 0.02 + F * math.cos(a) + S * math.sin(a)) for a in (1.35, 1.85))


def off_road(d):
    """how far from the nearest road, along the ground, and which side"""
    a = math.atan2(d @ S, d @ F)
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    best = 9.0
    for q in ROADS:
        g = math.atan2(math.sin(a - q), math.cos(a - q))
        if abs(g) < abs(best):
            best = g
    return best * math.sin(t) * R


def rise(d):
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    if t < 0.62:
        return table(d, 290, 0.80)
    if t < 1.80:
        h = R + 5 if t > 0.78 else table(d, 290, 0.80)
        return h
    return R + 24 + 26 * math.sin(6 * (d @ F)) * math.sin(5 * (d @ S))


def temple(w):
    # both of them wanted to be on the top, so there are two
    hue = (B, B, B, B, B)
    size = 124
    y = 4
    for h in range(5):
        a = size - 20 * h
        tall = 36
        for g in (-1, 1):
            w.part = "block"
            for m in range(4):
                x = a * 2 / 4 * (m - 1.5)
                w.plate(G(a * g, y + tall / 2, x), W.unit(F * g + UP * 0.22), S, (tall, 12, a / 2 * 0.96), B if (m + h) % 4 else W.BLUE)
                if g > 0 and m in (1, 2):
                    continue
                w.plate(G(x, y + tall / 2, a * g), W.unit(S * g + UP * 0.22), F, (tall, 12, a / 2 * 0.96), B if (m + h) % 4 else W.BLUE)
            w.part = "edge"
            w.plate(G((a - 11) * g, y + tall + 1, 0), UP, S, (22, 5, 2 * a - 14), C)
            w.plate(G(0, y + tall + 1, -(a - 11)), UP, F, (22, 5, 2 * a - 60), C) if g > 0 else None
        y += tall
    w.part = "stair"
    for g in (-1, 1):
        for m in range(18):
            t = (m + 0.5) / 18
            w.plate(G(26 * g, 4 + 182 * t, 142 - 92 * t), W.unit(UP + S * 0.4), F, (12, 7, 42), C)
        w.part = "rail"
        for m in range(6):
            t = (m + 0.5) / 6
            w.plate(G(52 * g, 13 + 182 * t, 146 - 92 * t), F, W.unit(UP * 182 - S * 92), (15, 8, 32), A)
        w.part = "stair"
    w.part = "edge"
    w.plate(G(0, 187, -6), UP, F, (98, 6, 104), W.BLUE)
    for g in (-1, 1):
        hue = C if g > 0 else A
        w.part = "shrine"
        for m in (-1, 1):
            w.plate(G(27 * g + 19 * m, 214, -18), F, UP, (40, 6, 46), hue)
        w.plate(G(27 * g, 214, -38), S, UP, (32, 6, 46), hue)
        w.part = "comb"
        for m in range(3):
            w.plate(G(27 * g, 243 + 15 * m, -22), S, F, (13, 34 - 9 * m, 42 - 8 * m), hue if m % 2 else W.BLUE)
        person(w, G(27 * g, 190, 28), UP, S, hue, C if g < 0 else A, (2.4, 2.4), 0.5)
        w.part = "smoke"
        for m in range(5):
            w.plate(G(27 * g + 9 * math.sin(1.4 * m + g), 292 + 27 * m, -22 - 5 * m), W.unit(UP + F * math.sin(m)), S, (16 + 4 * m, 12 + 3 * m, 17 + 4 * m), W.BLUE)


def city(w):
    n = 0
    for i in range(-5, 6):
        for j in range(-5, 6):
            x, z = 53 * i, 53 * j
            r = math.hypot(x, z)
            if r > 292 or max(abs(x), abs(z)) < 152 or abs(i) == 4 and abs(j) < 2:
                continue
            q = math.atan2(z, x)
            if min(abs(math.sin(q - a)) * r if math.cos(q - a) > 0 else 999 for a in ROADS) < 40:
                continue
            n += 1
            c = G(x, 4, z)
            tall = 24 + 9 * (n % 3)
            w.part = "wall"
            for g in (-1, 1):
                w.plate(c + F * 19 * g + UP * tall / 2, F, S, (tall, 5, 43), W.BLUE if n % 4 else C)
                w.plate(c + S * 19 * g + UP * tall / 2, S, F, (tall, 5, 33), W.BLUE if n % 4 else C)
            w.part = "roof"
            w.plate(c + UP * (tall + 2), UP, F, (45, 4, 45), C if n % 4 else W.BLUE)
            if n % 3 == 0:
                w.part = "garden"
                w.plate(c + UP * (tall + 10), UP, F, (28, 12, 28), A)
            elif n % 3 == 1:
                person(w, c + UP * (tall + 5), UP, W.unit(F * x + S * z), (A, B)[n % 2], C, (2.6, 0.5), 0.42)


def roads(w):
    for a in ROADS:
        o = F * math.cos(a) + S * math.sin(a)
        t0 = S * math.cos(a) - F * math.sin(a)
        for j in range(24):
            q = 0.50 + 1.52 * (j + 0.5) / 24
            d = UP * math.cos(q) + o * math.sin(q)
            f = o * math.cos(q) - UP * math.sin(q)
            up = d * (rise(d) + 17)
            if j in (7, 15):                                      # this piece lifts out
                w.part = "plank"
                for g in (-1, 1):
                    w.plate(up + d * 5 + t0 * 11 * g, d, f, (13, 4, 40), W.BLUE)
                continue
            w.part = "road"
            w.plate(up, d, f, (62, 13, 1.52 / 24 * (R + 24) * 0.96), C)
            if j % 2:
                for g in (-1, 1):
                    if (j + g) % 3:
                        person(w, up + d * 8 + t0 * 18 * g, d, f * g, (A, B, W.BLUE)[(j + g) % 3], (B, C, A)[j % 3], (0.4, 1.3), 0.46)


def lake(w):
    for k in range(64):                                           # canoes
        v = W.fibonacci(150)[(7 * k + 11) % 150]
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.80 or t > 1.72 or abs(off_road(d)) < 82:
            continue
        f = turned(d, UP + F * math.sin(3 * k) * 1.5)
        s = np.cross(d, f)
        c = d * (rise(d) + 13)
        w.part = "canoe"
        for g in (-1, 1):
            w.plate(c + s * 9 * g + d * 4, W.unit(s * g - d * 0.5), f, (15, 4, 62), C)
            w.plate(c + f * 41 * g + d * 9, W.unit(d - f * 0.7 * g), f, (13, 4, 24), C)
        person(w, c + d * 3 - f * 17, d, f, (A, B)[k % 2], W.BLUE, (1.4, 1.0), 0.5)
        w.part = "load"
        w.plate(c + d * 13 + f * 14, d, f, (13, 13, 25), (B, W.BLUE)[k % 2])
    for a in ROADS:                                               # fields, made out of mud
        for g in (-1, 1):
            for i in range(3):
                for j in range(3):
                    b = a + g * (0.42 + 0.21 * j)
                    q = 0.95 + 0.17 * i
                    o = F * math.cos(b) + S * math.sin(b)
                    d = UP * math.cos(q) + o * math.sin(q)
                    f = o * math.cos(q) - UP * math.sin(q)
                    w.part = "plot"
                    w.plate(d * (rise(d) + 13), d, f, (50, 12, 64), B if (i + j) % 2 else C)
                    w.part = "maize"
                    for m in range(3):
                        w.plate(d * (rise(d) + 30) + np.cross(d, f) * 15 * (m - 1), np.cross(d, f), f, (24, 6, 56), A if (i + j + m) % 3 else W.BLUE)


def hills(w):
    for k, o in enumerate(FIRE):
        q = 1.98
        flat_ = W.unit(o - UP * (o @ UP))
        d = UP * math.cos(q) + flat_ * math.sin(q)
        f = W.tangent_pair(d)[0]
        tall = 210 - 40 * k
        for h in range(6):
            t = (h + 0.5) / 6
            w.part = "crater" if h == 5 else "slope"
            r = 118 * (1 - t) ** 1.3 + 24
            hoop(w, d * (R + 12 + tall * t), d, f, r, max(7, 14 - h), tall / 6 * 1.12, 9, (W.BLUE,) if h > 3 else (B, B, W.BLUE), tilt=0.75 * (1 - t) + 0.1, off=0.5 * (h % 2))
        w.part = "smoke"
        for m in range(4):
            hoop(w, d * (R + 40 + tall + 30 * m) + f * 9 * m, d, f, 17 + 8 * m, 6, 24, 10, (C if m == 0 else W.BLUE,), off=0.3 * m)


def water(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.58:
            return ("land", W.BLUE if (i + h) % 3 else C, False, 0)
        if t < 1.80:
            return ("water", A if (i + 2 * h) % 7 else W.BLUE, (i + h) % 6 == 0 and t > 0.85, 0)
        return ("land", (C if d @ S < -0.19 else B) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    temple(w)
    city(w)
    roads(w)
    lake(w)
    hills(w)
    water(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    temple(w)
    city(w)
    roads(w)
    lake(w)
    hills(w)
    water(w)
    core(w)
    air.fill(w, "flower", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "head", "arm", "man", "load", "canoe", "comb", "shrine", "rail", "stair", "edge", "block", "garden", "roof", "wall", "plank", "road", "maize", "plot", "smoke", "crater", "slope", "water", "land", "core", "core")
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
    "whole": look(F * 860 + S * 700 + UP * 900, UP * 560, 104, UP),
    "stairs": look(G(40, 130, 350), G(0, 150, 0), 104, UP),
    "road": look(W.unit(UP * math.cos(1.25) + (F * math.cos(0.5) + S * math.sin(0.5)) * math.sin(1.25)) * (R + 95), G(0, 60, 0), 104, UP),
    "top": look(G(-130, 330, -200), G(0, 210, 60), 104, UP),
    "canoes": look(W.unit(UP * 0.5 + F * 0.3 - S * 0.95) * (R + 190), W.unit(UP * 0.2 + F * 0.8 - S * 0.6) * (R + 20), 104, UP),
    "far": look(-F * 860 - S * 640 + UP * 640, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Sunkencity", "cytoplasm": ("Halfandhalf", "layers"), "sky": "River"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shoebill", "Space", 4), ("Aix", "Time", 4), ("Gallus", "Mass", 4), ("Salamander", "Charge", 4), ("Carassius", "Time", 4))]
HIVES = []
