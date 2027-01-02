"""People jumping off the end of a pier with wings that they made at home.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hesaidthatitwould"
SEED = 4147
NAME = "He Said That It Would Work"
DESCRIPTION = "There is a prize for getting to the red buoy, and nobody has ever got there. They have been in the shed since Christmas. There is one with real feathers, and a flying bath, and a lady on a bicycle with a propeller, and four men in a cardboard dragon who all have to jump at the same moment. There is one who only came to watch, and is holding a very big umbrella. The judges have a scorecard for style. Go off the end of the pier after them, and do not go down."
ORIGIN = {
    "maker": "the end of a pier, on the last Sunday in August",
    "today": "a shed each, since Christmas",
    "needs": "somebody who will actually get as far as the buoy",
}
G0 = 456.0
H = W.frame([0.24, 0.95, 0.20], [0.90, 0.04, -0.43])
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
R = 458.0
DECK = 250.0                                                      # how high it is. It looked lower on the leaflet


def spot(x, z, h):
    """out along the pier x, across z, and h above the sea"""
    r = math.hypot(x, z)
    a = math.atan2(z, x)
    d = UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)
    return d * (R + h), d


def frame(x, z, h):
    p, d = spot(x, z, h)
    f = turned(d, F)
    return p, d, f, np.cross(d, f)


def pier(w):
    n = 15
    for i in range(n):
        x = -1.35 + 0.093 * i
        p, u, f, s = frame(x, 0, DECK)
        L = 0.093 * (R + DECK)
        for j in range(4):
            w.part = "deck"
            w.plate(p + s * (j - 1.5) * 47, u, f, (44, 9, L * 0.96), W.BLUE if (i + j) % 2 else B)
        for m in (-1, 1):
            w.part = "rail"
            if i < n - 1:
                w.plate(p + s * m * 96 + u * 46, u, f, (8, 8, L * 0.95), C)
                w.plate(p + s * m * 96 + u * 22, s, u, (8, 8, 40), W.BLUE)
            if i % 2 == 0:
                for h in range(5):
                    w.part = "leg"
                    w.plate(p + s * m * 76 - u * (32 + 48 * h), f, u, (15, 15, 46), B)
                w.plate(p - u * 120, f, W.unit(s + u * 0.9 * m), (9, 9, 190), W.BLUE)
            if i < n - 2:
                for k in range(2):
                    if (i * 3 + k + m) % 4 == 0:
                        continue
                    w.part = "crowd"
                    q = p + s * m * (72 - 22 * (k % 2)) + f * (k - 0.5) * 34 + u * 5
                    person(w, q, u, W.unit(s * m * 0.35 + f), (A, B, C, W.BLUE)[(i * 2 + k) % 4], (C, W.BLUE, A)[(i + k) % 3], ((2.9, 2.9), (0.6, 2.8), (2.7, 0.5), (0.6, 0.6))[(i + k * 2 + m) % 4], 0.60)
    p, u, f, s = frame(-0.02, 0, DECK)                            # the ramp, and the end of it
    for i in range(3):
        w.part = "ramp"
        w.plate(p + f * (28 + 27 * i) + u * (8 + 7 * i), W.unit(u - f * 0.25), s, (26, 8, 132), A if i % 2 else C)
    for m in (-1, 1):                                             # three judges. One of them always gives a two
        q, u, f, s = frame(-0.16, m * 0.21, DECK + 30)
        w.part = "judge"
        w.plate(q, u, f, (62, 9, 118), W.BLUE)
        w.plate(q - u * 140, f, u, (15, 15, 260), B)
        for i in range(2 if m > 0 else 1):
            person(w, q + f * (i * 50 - 25) + u * 5, u, W.unit(-s * m + f * 0.5), (B, A)[i], C, (2.8, 0.4), 0.80)
            w.plate(q + f * (i * 50 - 25) + u * 112 - s * m * 12, W.unit(s * m - f * 0.5), u, (32, 5, 38), A)
    q, u, f, s = frame(-0.62, 0, DECK)
    for h in range(3):
        for j in range(8):
            g = math.tau * j / 8
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "dome"
            t = 0.25 + 0.5 * h
            w.plate(q + u * (96 + 62 * math.sin(t)) + o * 66 * math.cos(t), W.unit(o * math.cos(t) + u * math.sin(t)), np.cross(u, o), (36, 8, math.tau * 66 * math.cos(t) / 8 * 0.88), C if h % 2 else W.BLUE)
            if h == 0 and j % 2:
                w.plate(q + u * 48 + o * 62, o, u, (10, 10, 92), W.BLUE)


def flyer(w, x, z, h, tilt, col):
    p, d, f, s = frame(x, z, h)
    f = W.unit(f * math.cos(tilt) + d * math.sin(tilt))
    u = np.cross(f, s)
    u = u if u @ d > 0 else -u
    return p, u, f, s


def lying(w, p, u, f, col, hat):
    """on his front, with his arms out, going very well so far"""
    s = np.cross(u, f)
    w.part = "flyer"
    w.plate(p, u, f, (30, 20, 46), col)
    w.plate(p + f * 35 + u * 7, u, f, (17, 17, 18), W.BLUE)
    w.plate(p + f * 38 + u * 17, u, f, (22, 8, 22), hat)
    for m in (-1, 1):
        w.plate(p - f * 44 + s * m * 8 + u * 2, u, W.unit(-f + s * m * 0.15), (12, 12, 44), B if col is not B else C)


def brave(w):
    # real feathers
    p, u, f, s = flyer(w, 0.24, 0.02, 300, 0.10, C)
    lying(w, p, u, f, B, C)
    for m in (-1, 1):
        for i in range(8):
            w.part = "wing"
            q = p + s * m * (27 + 21 * i) + u * (8 + 3.5 * i - 0.35 * i * i) + f * (9 - 1.2 * i)
            w.plate(q - f * 24, W.unit(u - s * m * 0.06 * i), W.unit(-f + s * m * 0.09 * i), (19, 6, 78 - 3 * i), W.BLUE if i % 2 else A)
        w.plate(p + s * m * 104 + u * 25 + f * 14, u, s, (15, 11, 165), C)
    # a bath
    p, u, f, s = flyer(w, 0.33, -0.36, 245, -0.30, W.BLUE)
    w.part = "bath"
    for i in range(4):
        for m in (-1, 1):
            w.plate(p + f * (i - 1.5) * 31 + s * m * 31, W.unit(s * m - u * 0.25), f, (39, 7, 30), W.BLUE)
        w.plate(p + f * (i - 1.5) * 31 - u * 22, u, f, (50, 7, 30), W.BLUE)
    for e in (-1, 1):
        w.plate(p + f * e * 64, f, s, (41, 7, 56), C)
    w.part = "flyer"
    w.plate(p + u * 25 - f * 14, f, u, (32, 20, 40), A)
    w.plate(p + u * 55 - f * 14, f, u, (17, 17, 18), W.BLUE)
    for m in (-1, 1):
        w.plate(p + u * 41 + s * m * 22 - f * 14, f, W.unit(u + s * m), (10, 10, 44), A)
        w.part = "wing"
        for i in range(4):
            w.plate(p + s * m * (52 + 35 * i) + u * (22 + 5 * i), W.unit(u - s * m * 0.15), s, (52 - 6 * i, 6, 33), (C, W.BLUE)[i % 2])
        w.part = "flyer"
    # a bicycle, with a propeller
    p, u, f, s = flyer(w, 0.13, 0.33, 330, 0.16, A)
    w.part = "bicycle"
    for e in (-1, 1):
        for j in range(9):
            g = math.tau * j / 9
            o = f * math.cos(g) + u * math.sin(g)
            w.plate(p + f * e * 42 - u * 24 + o * 27, o, np.cross(s, o), (6, 6, 18), W.BLUE)
    w.plate(p - u * 1, s, f, (7, 7, 74), C)
    w.plate(p + f * 30 + u * 10, s, W.unit(u - f * 0.3), (7, 7, 50), C)
    for j in range(3):
        g = math.tau * j / 3
        o = s * math.cos(g) + u * math.sin(g)
        w.part = "wing"
        w.plate(p - f * 88 + u * 14 + o * 34, W.unit(f + np.cross(f, o) * 0.5), o, (15, 5, 56), A)
    for m in (-1, 1):
        for i in range(3):
            w.plate(p + u * 97 + s * m * (24 + 44 * i), u, s, (62 - 7 * i, 6, 42), (B, W.BLUE)[i % 2])
        w.plate(p + u * 60 + s * m * 26, f, W.unit(u + s * m * 0.35), (5, 5, 72), W.BLUE)
    w.part = "flyer"
    w.plate(p + u * 36 - f * 12, W.unit(f - u * 0.3), W.unit(u + f * 0.3), (28, 18, 42), C)
    w.plate(p + u * 67 - f * 2, f, u, (16, 16, 17), W.BLUE)
    # four men in a dragon. They did not jump at the same moment
    for i in range(9):
        x = 0.62 - 0.052 * i
        h = 205 + 17 * i + 16 * math.sin(1.4 * i)
        p, d, f, s = frame(x, -0.02 + 0.03 * math.sin(i), h)
        for j in range(5):
            g = math.pi * (j + 0.5) / 5
            o = s * math.cos(g) + d * math.sin(g)
            w.part = "dragon"
            w.plate(p + o * 33, o, f, (23, 7, 30), C if i % 2 else B)
        w.plate(p + d * 47, s, W.unit(d - f * 0.4), (20, 5, 22), A)
        if i % 2:
            for m in (-1, 1):
                w.part = "flyer"
                w.plate(p - d * 18 + s * m * 9, s, W.unit(d + f * 0.7 * m), (11, 12, 46), W.BLUE)
    p, d, f, s = frame(0.70, -0.02, 196)
    w.part = "dragon"
    w.plate(p + d * 28, W.unit(d + f * 0.2), f, (56, 26, 66), C)
    w.plate(p - d * 3 + f * 4, W.unit(d - f * 0.3), f, (47, 10, 56), C)
    for m in (-1, 1):
        w.plate(p + d * 53 + s * m * 18, f, d, (20, 20, 21), A)
        w.plate(p + d * 58 - f * 26 + s * m * 21, s, W.unit(d - f), (10, 9, 45), W.BLUE)
    # and one that only came to watch
    p, d, f, s = frame(0.10, -0.17, 285)
    w.part = "flyer"
    person(w, p - d * 62, d, f, W.BLUE, B, (2.9, 2.9), 0.92)
    w.plate(p + d * 92, f, d, (6, 6, 116), C)
    for j in range(8):
        g = math.tau * j / 8
        o = f * math.cos(g) + s * math.sin(g)
        w.part = "wing"
        w.plate(p + d * (150 + 0) + o * 44, W.unit(d + o * 0.5), W.unit(o - d * 0.5), (41, 5, 62), A if j % 2 else W.BLUE)


def sea(w):
    for k, (x, z) in enumerate(((0.50, 0.17), (0.78, 0.26), (0.62, -0.46))):   # these ones have finished
        p, u, f, s = frame(x, z, 4)
        for i in range(9):
            g = math.tau * i / 9
            o = f * math.cos(g) + s * math.sin(g)
            for h in range(2):
                w.part = "splash"
                w.plate(p + o * (30 + 16 * h) + u * (24 + 36 * h), W.unit(o - u * 0.4), W.unit(u + o * 0.4), (17 - 4 * h, 6, 40), W.BLUE if (i + h) % 2 else A)
        w.part = "flyer"
        for m in (-1, 1):
            w.plate(p + s * m * 9 + u * 26, s, W.unit(u + s * m * 0.3), (12, 12, 48), C)
    p, u, f, s = frame(1.28, 0.0, 0)                              # the buoy. Nobody has ever got there
    for h in range(6):
        r = (38, 44, 36, 27, 18, 10)[h]
        for j in range(6):
            g = math.tau * (j + 0.5 * h) / 6
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "buoy"
            w.plate(p + u * (14 + 31 * h) + o * r, W.unit(o + u * 0.2), u, (math.tau * r / 6 * 0.86, 7, 29), C if h % 2 else W.BLUE)
    for k, (x, z) in enumerate(((0.40, 0.62), (1.02, -0.42), (0.95, 0.52))):   # boats, to pick them up
        p, u, f, s = frame(x, z, 3)
        f, s = W.unit(f * 0.4 - s * np.sign(z)), None
        s = np.cross(u, f)
        for i in range(4):
            for m in (-1, 1):
                w.part = "boat"
                w.plate(p + f * (i - 1.5) * 30 + s * m * (21 - 3.5 * abs(i - 1.5)) + u * 12, W.unit(s * m - u * 0.3), f, (26, 6, 28), C if k % 2 else B)
        w.part = "crowd"
        person(w, p + u * 9 - f * 16, u, f, W.BLUE, C, (2.8, 1.6), 0.66)


def town(w):
    SEEN.clear()
    for k in range(280):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if d @ F > -0.62 or any(d @ q > math.cos(0.185) for q in SEEN) or abs(d @ S) < 0.24 and z > -0.1:
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, F)
        s = np.cross(d, f)
        c = d * (R + 16)
        col = (W.BLUE, C, B, W.BLUE, A)[n % 5]
        for h in range(2 + n % 3):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 27 + d * (23 + 45 * h), f, s, (43, 7, 60), col)
                w.plate(c + s * m * 34 + d * (23 + 45 * h), s, f, (43, 7, 46), col)
            w.plate(c + f * 34 + s * 14 * (-1) ** h + d * (23 + 45 * h), f, d, (15, 5, 22), A if col is not A else B)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + f * m * 16 + d * (45 * (2 + n % 3) + 12), W.unit(d + f * m * 0.8), s, (41, 7, 74), B if col is not B else C)
    DONE.clear()
    for k in range(90):                                           # and the beach, and the backs of everybody's heads
        a = math.tau * (k * 0.618 % 1.0)
        r = 0.80 + 0.25 * (k * 0.414 % 1.0)
        d = W.unit(-F * math.cos(r) + (UP * math.cos(a) + S * math.sin(a)) * math.sin(r))
        if abs(d @ S) < 0.20 and d @ UP > 0 or any(d @ q > math.cos(0.105) for q in DONE):
            continue
        DONE.append(d)
        f = turned(d, F)
        w.part = "towel"
        w.plate(d * (R + 17), d, f, (32, 5, 50), (A, C, W.BLUE)[len(DONE) % 3])
        if len(DONE) % 2:
            w.part = "crowd"
            person(w, d * (R + 20), d, f, (C, B, A)[len(DONE) % 3], W.BLUE, (0.6, 2.8), 0.62)

    def paint(d, i, h):
        if d @ F > -0.42:
            return ("sea", A if (i + 2 * h) % 4 else B, (i + 2 * h) % 4 == 0 and d @ UP < 0.0, 0)
        return ("sand", (C, W.BLUE, B)[(i // 3 + h) % 3] if d @ F < -0.66 else W.BLUE if (i + h) % 3 else C, d @ F < -0.6 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 5 if d @ F > -0.42 else R + 10, 46, paint)


SEEN, DONE = [], []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    brave(w)
    pier(w)
    sea(w)
    town(w)
    core(w)
    air.fill(w, "plane", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="feather")
    land.first(w, "flyer", "bicycle", "bath", "dragon", "wing", "splash", "judge", "crowd", "buoy", "rail", "ramp", "dome", "boat", "leg", "deck", "towel", "roof", "house", "sea", "sand", "core")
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
    "whole": look(S * 800 + UP * 860 + F * 420, UP * 560 + F * 60, 104, UP),
    "off": look(spot(-0.24, 0.02, 385)[0], spot(0.40, -0.02, 250)[0], 104, UP),
    "feathers": look(spot(0.50, 0.10, 350)[0], spot(0.20, 0.01, 300)[0], 104, UP),
    "bath": look(spot(0.52, -0.62, 330)[0], spot(0.24, -0.20, 245)[0], 104, UP),
    "pier": look(spot(-1.30, 0.0, DECK + 72)[0], spot(-0.55, 0.0, DECK + 60)[0], 104, spot(-0.9, 0, 0)[1]),
    "far": look(F * 860 - S * 620 + UP * 460, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Windcups", "membrane": "Breach", "cytoplasm": ("Birdsong", "clumps"), "sky": "Seaside"}
FLORA = [
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Mass", 4), ("Sagittarius", "Charge", 4), ("Hornet", "Space", 4), ("Spoonwing", "Time", 4), ("BoxJelly", "Mass", 4))]
HIVES = []
