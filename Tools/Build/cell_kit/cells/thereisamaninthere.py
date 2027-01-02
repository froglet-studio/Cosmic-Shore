"""A wooden clock tower five floors high that is worked by a water wheel, with a hundred small wooden people who come out of doors to bang the hours.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thereisamaninthere"
SEED = 4359
NAME = "It Is Never Late, but It Freezes"
DESCRIPTION = "The emperor asked for a clock, and he got a building. There is a wheel in the bottom of it with thirty six buckets. One bucket fills up, slowly, and when it is exactly full it tips a lever, and the whole wheel is allowed to move on by one, clack, and stop. That is all it does. That one clack goes up a chain through five floors, and turns a sky with all the stars on it, and a bronze globe on the roof that points at the moon in the daytime. And on the front there are five rows of little doors, and at every quarter somebody in red comes out with a bell, and somebody in purple comes out with a drum, and somebody in green holds up a board. Two old men carry the water back up to the top. It keeps better time than they do."
ORIGIN = {
    "maker": "an emperor who only asked for a clock",
    "today": "one bucket, and then one clack",
    "needs": "two old men with a yoke, going up the stairs",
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


HALF, FLOOR = 132.0, 88.0


def rise(d):
    return table(d, 300, 1.05)


def half(y):
    return HALF - 0.085 * y


def wheel(w):
    # thirty six buckets, and it is only allowed to go on by one
    c = G(-34, 148, 0)
    w.part = "rim"
    for g in (-1, 1):
        hoop(w, c + F * 24 * g, F, UP, 108, 20, 13, 9, (C,))
        for k in range(9):
            q = math.pi * k / 9 + 0.09
            o = UP * math.cos(q) + S * math.sin(q)
            w.part = "spoke"
            for m in (-1, 1):
                w.plate(c + F * 24 * g + o * 58 * m, F, o, (6, 6, 88), C)
        w.part = "rim"
    for k in range(18):
        q = math.tau * k / 18
        o = UP * math.cos(q) + S * math.sin(q)
        t = np.cross(F, o)
        w.part = "bucket"
        p = c + o * 122
        full = 0 < q < math.pi
        w.plate(p, o, F, (22, 5, 42), B)
        w.plate(p + t * 11 + o * 9, t, F, (18, 5, 42), B)
        if full:
            w.part = "water"
            w.plate(p + o * 9, o, F, (16, 9, 36), A)
    w.part = "axle"
    hoop(w, c, F, UP, 13, 7, 74, 7, (W.BLUE, C))
    w.part = "chain"                                              # that one clack goes up through five floors
    for k in range(22):
        for g in (-1, 1):
            w.plate(G(14, 158 + 11 * k, 9 * g), F if k % 2 else S, UP, (7, 4, 8), C)


def sky(w):
    c = G(-20, 338, 0)
    w.part = "star"
    for k in range(46):
        y = 1 - 2 * (k + 0.5) / 46
        q = 2.39996 * k
        o = UP * y + (F * math.cos(q) + S * math.sin(q)) * math.sqrt(1 - y * y)
        w.plate(c + o * 52, o, np.cross(o, UP + F * 0.1), (12, 5, 12) if k % 4 else (17, 7, 17), A if k % 4 else C)
    w.part = "globe"
    c = G(0, 5 * FLOOR + 118, 0)
    for v, r, hue in ((UP, 66, C), (W.unit(UP + F * 0.9), 58, C), (F, 74, B), (W.unit(S - F * 0.3), 50, A)):
        hoop(w, c, v, W.unit(np.cross(v, S + UP * 0.2)), r, 16, 7, 7, (hue,))
    v = W.unit(UP * 0.7 + F * 0.6 + S * 0.3)
    stick(w, c - v * 56, c + v * 92, 9, 9, W.BLUE)
    for g in (-1, 1):
        for m in (-1, 1):
            w.part = "post"
            stick(w, G(36 * g, 5 * FLOOR + 12, 36 * m), G(30 * g, 5 * FLOOR + 50, 30 * m), 8, 8, C)


def frame_(w):
    for h in range(5):
        y0, y1 = FLOOR * h, FLOOR * (h + 1)
        a, b = half(y0), half(y1)
        w.part = "post"
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if (i, j) != (0, 0) and not (j == 0 and i > 0):
                    stick(w, G(a * i, y0 + 6, a * j), G(b * i, y1 - 6, b * j), 13, 13, C)
        w.part = "floor"
        n = 6
        for i in range(n):
            for j in range(n):
                x, z = (i - 2.5) * 2 * b / n, (j - 2.5) * 2 * b / n
                if x < 30 and abs(z) < 90 - 0 and h < 4:           # open in the middle, for the wheel and the sky
                    continue
                w.plate(G(x, y1, z), UP, F, (2 * b / n * 0.95, 7, 2 * b / n * 0.95), W.BLUE if (i + j) % 2 else B)
        w.part = "eave"
        for k in range(4):
            o, t = ((F, S), (S, -F), (-F, -S), (-S, F))[k]
            for m in range(5):
                s = (m - 2) * (2 * b + 44) / 5
                w.plate(UP * (BASE + y1 - 2 + 1.2 * (m - 2) ** 2) + o * (b + 26) + t * s, W.unit(UP + o * 0.45), t, (46, 7, (2 * b + 44) / 5 * 0.96), B)
        w.part = "rail"
        for k in range(1, 4):
            o, t = ((F, S), (S, -F), (-F, -S), (-S, F))[k]
            for m in range(4):
                w.plate(UP * (BASE + y0 + 26) + o * (a + 1) + t * (m - 1.5) * a / 2, o, t, (5, 4, a / 2 * 0.84), C)


def puppets(w):
    # five rows of little doors
    for h in range(5):
        y = FLOOR * h + 8
        a = half(y) + 4
        n = 7
        for k in range(n):
            z = (k - 3) * 2 * a / n
            now = (3 * k + 2 * h) % 7 < 4
            w.part = "frame"
            for g in (-1, 1):
                w.plate(G(a, y + 32, z + g * 15), F, UP, (5, 7, 56), C)
            w.plate(G(a, y + 63, z), F, S, (7, 8, 35), C)
            w.part = "door"
            if now:
                for g in (-1, 1):
                    w.plate(G(a + 13, y + 32, z + g * 17.5), W.unit(S - F * 0.2 * g), F, (50, 3, 22), W.BLUE)
                hue = (C, B, A)[(h + k) % 3]
                person(w, G(a + 24, y + 2, z), UP, F, hue, W.BLUE if hue is not W.BLUE else C, ((2.8, 0.6), (1.7, 1.7), (2.9, 2.9))[(h + k) % 3], 0.54)
                w.part = "bell"
                if (h + k) % 3 == 1:
                    w.plate(G(a + 42, y + 26, z), F, S, (17, 11, 17), C)
                elif (h + k) % 3 == 2:
                    w.plate(G(a + 24, y + 66, z), F, S, (15, 4, 27), C)
            else:
                w.plate(G(a, y + 31, z), F, UP, (24, 4, 52), W.BLUE if (h + k) % 2 else B)


def water_men(w):
    w.part = "stair"
    for h in range(5):                                            # up the back
        for k in range(8):
            g = 1 if h % 2 else -1
            y = FLOOR * (h + (k + 0.5) / 8)
            w.plate(G(-half(y) - 46, y, g * (k - 3.5) * 21), UP, F, (40, 6, 19), W.BLUE if k % 2 else C)
    for h, k in ((1, 3), (3, 5)):
        g = 1 if h % 2 else -1
        y = FLOOR * (h + (k + 0.5) / 8) + 4
        c = G(-half(y) - 46, y, g * (k - 3.5) * 21)
        person(w, c, UP, S * g, A, C, (0.5, 0.5), 0.6)
        w.part = "yoke"
        w.plate(c + UP * 46, UP, F, (6, 5, 84), C)
        for m in (-1, 1):
            w.plate(c + F * 38 * m + UP * 20, UP, F, (17, 18, 17), A)
            w.plate(c + F * 38 * m + UP * 37, S, UP, (2.6, 2.6, 14), W.BLUE)
    w.part = "tank"
    for g in (-1, 1):
        for k in range(5):
            w.plate(G(-34 + 40 * g, 14, (k - 2) * 44), F, S, (26, 7, 41), B)
        w.plate(G(-34, 14, 113 * g), S, F, (26, 7, 76), B)
    w.part = "water"
    for k in range(5):
        w.plate(G(-34, 11, (k - 2) * 44), UP, S, (68, 6, 42), A)


def town(w):
    def clear(d, x, z):
        return d @ UP > math.cos(0.60) or abs(canal(d)) < 0.17

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        if k % 6 == 1:
            w.part = "trunk"
            stick(w, c, c + d * 62 + f * 14, 9, 9, C)
            w.part = "leaf"
            for m in range(4):
                a = 2.4 * m + k
                w.plate(c + d * (66 + 13 * m) + f * 14 + (f * math.cos(a) + s * math.sin(a)) * 17, d, f, (44, 10, 44), A)
            return
        n = 1 + k % 2
        hue = (W.BLUE, C, W.BLUE)[k % 3]
        for h in range(n):
            y = 48 * h
            w.part = "house"
            for g in (-1, 1):
                w.plate(c + s * 32 * g + d * (y + 20), s, f, (36, 6, 74), hue)
                w.plate(c + f * 38 * g + d * (y + 20), f, s, (36, 6, 56), hue)
            w.part = "eave"
            for g in (-1, 1):
                w.plate(c + s * 26 * g + d * (y + 50), W.unit(d + s * 0.55 * g), f, (56 - 8 * h, 7, 106 - 12 * h), B)
    spread(w, 112, clear, put)
    for k in range(26):                                           # who have come to see it do the hour
        q = -0.62 + 1.24 * ((k * 0.618) % 1)
        r = 200 + 13 * (k % 7)
        c = G(r * math.cos(q), 4, r * math.sin(q))
        person(w, c, W.unit(UP + F * 0.14), W.unit(-F * math.cos(q) - S * math.sin(q)), (A, W.BLUE, C)[k % 3], (B, C, W.BLUE)[(k // 2) % 3], (2.8, 0.4) if k % 5 == 1 else (0.5, 0.5), 0.58)


def canal(d):
    return d @ F + 0.34 + 0.13 * math.sin(4 * (d @ S)) if d @ UP < 0.76 else 1.0


def ground_(w):
    def paint(d, i, h):
        if abs(canal(d)) < 0.12:
            return ("water", A, False, 0)
        if d @ UP > math.cos(0.58):
            return ("yard", A if (i + h) % 2 else W.BLUE, False, 0)
        return ("land", (A, W.BLUE, C)[(i // 2 + h // 2) % 3], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    puppets(w)
    wheel(w)
    sky(w)
    frame_(w)
    water_men(w)
    town(w)
    ground_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    puppets(w)
    wheel(w)
    sky(w)
    frame_(w)
    water_men(w)
    town(w)
    ground_(w)
    core(w)
    air.fill(w, "drop", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "hat", "head", "arm", "man", "bell", "frame", "door", "bucket", "chain", "star", "axle", "spoke", "rim", "globe", "yoke", "post", "floor", "rail", "eave", "stair", "tank", "water", "house", "trunk", "leaf", "yard", "land", "core", "core")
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
    "whole": look(F * 900 + S * 480 + UP * 780, UP * 680, 104, UP),
    "front": look(G(330, 200, 70), G(0, 230, 0), 104, UP),
    "wheel": look(G(96, 120, 40), G(-60, 170, -20), 108, UP),
    "stars": look(G(62, 5 * FLOOR - 150, 104), G(-40, 5 * FLOOR - 96, -20), 108, UP),
    "globe": look(G(170, 5 * FLOOR + 130, 120), G(0, 5 * FLOOR + 90, 0), 104, UP),
    "far": look(-F * 900 - S * 560 + UP * 420, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Clocktower", "cytoplasm": ("Horology", "streams"), "sky": "Nearmoon"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Mass", 4), ("Theraphosa", "Time", 4), ("Corythosaurus", "Charge", 2), ("Hornet", "Space", 4), ("Tapirus", "Mass", 2))]
HIVES = []
