"""A rocket car going for the record on a salt flat, with a wall of dust behind it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "runoutofflat"
SEED = 4076
NAME = "He Has Run Out of Flat"
DESCRIPTION = "It takes five miles to start and seven to stop. Nobody had measured the second one."
ORIGIN = {
    "maker": "a lake that dried up perfectly level",
    "today": "one car, with the engine out of an aeroplane, and room for one",
    "needs": "its own dust, which it is about to catch up with",
}
G0 = 456.0
H = W.frame([0.22, 0.93, 0.30], [0.88, 0.06, -0.47])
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


UP = Y                                                            # the track goes right round, along S1. That is the trouble
S1, S2 = X, Z
R = 476.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


T0 = 0.0                                                          # the nose of it


def body(x):
    """How fat it is, x of the way back from the nose."""
    return 8 + 30 * math.sin(math.pi * min(1.0, 0.06 + x * 0.94) ** 0.62) ** 0.9


def car(w):
    n, L = 17, 0.92
    for i in range(n):
        x = (i + 0.5) / n
        t = T0 - L * x
        d = at(t)
        f = turned(d, at(t + 0.01) - d)
        s = np.cross(d, f)
        c = d * (R + 56)
        r0 = min(body(i / n), body((i + 1) / n))
        for j in range(10):
            g = math.tau * (j + 0.5) / 10
            o = s * math.cos(g) + d * math.sin(g)
            w.part = "car"
            w.plate(c + o * body(x), W.unit(o + f * 0.1), f, (math.tau * r0 / 10 * 0.90, 7, L * R * 1.1 / n * 0.95), (C if i % 6 else W.BLUE) if o @ d > -0.4 else B)
    d = at(T0 - 0.21)
    f = turned(d, at(T0) - d)
    w.part = "glass"
    for m in (-1, 1):
        w.plate(d * (R + 100) + np.cross(d, f) * m * 9, W.unit(d + np.cross(d, f) * m * 0.8), f, (20, 6, 50), A)
    for t, y in ((T0 - 0.24, 0.085), (T0 - 0.70, 0.145)):         # solid, because a tyre would come off
        for m in (-1, 1):
            d = at(t, m * y)
            f = turned(d, at(t + 0.01, m * y) - d)
            s = np.cross(d, f)
            for j in range(6):
                g = math.pi * j / 6
                w.part = "wheel"
                w.plate(d * (R + 36) + s * (2.7 * j - 6.7), s, W.unit(d * math.cos(g) + f * math.sin(g)), (18, 2.5, 62), W.BLUE if j % 2 else B)
            w.part = "arm"
            w.plate(d * (R + 48) - s * m * 21, d, s, (22, 7, 38), C)
    t = T0 - 0.80
    d = at(t)
    f = turned(d, at(t + 0.01) - d)
    s = np.cross(d, f)
    w.part = "fin"
    for h in range(4):
        w.plate(d * (R + 112 + 34 * h) - f * 13 * h, s, W.unit(d - f * 0.35), (72 - 13 * h, 8, 34), C if h % 2 else W.BLUE)
    for m in (-1, 1):
        w.plate(d * (R + 210) - f * 42 + s * m * 26, d, s, (30, 7, 46), A)


def flame(w):
    n = 19
    for i in range(n):                                            # with diamonds in. That is how you know
        t = T0 - 0.95 - 0.030 * i
        d = at(t)
        f = turned(d, at(t + 0.01) - d)
        s = np.cross(d, f)
        r = 30 * abs(math.cos(math.pi * i / 5.0)) * (1 - i / (n + 3)) + 5
        for j in range(6):
            g = math.tau * (j + 0.5 * (i % 2)) / 6
            o = s * math.cos(g) + d * math.sin(g)
            w.part = "flame"
            w.plate(d * (R + 58) + o * r, W.unit(o), f, (max(6, r * 0.8), 5, 13.5), C if i % 5 < 3 else A)


def shock(w):
    for k, (t0, wide) in enumerate(((T0 + 0.05, 0.62), (T0 - 0.86, 0.62))):    # this is the bang, going past
        for i in range(8):
            q = (i + 1) / 8
            r = 330 * q * wide + 16
            t = t0 - 0.62 * q
            d = at(t)
            f = turned(d, at(t + 0.01) - d)
            s = np.cross(d, f)
            n = 7 + 2 * i
            for j in range(n):
                g = math.pi * (j + 0.5) / n
                o = s * math.cos(g) + d * math.sin(g)
                p = d * (R + 56) + o * r
                if np.linalg.norm(p) < R + 30:
                    continue
                w.part = "shock"
                w.plate(p, W.unit(o + f * 0.55), np.cross(o, f), (7, 5, math.pi * r / n * 0.70), A if k == 0 else B)


def dust(w):
    n = 74
    for i in range(n):                                            # all the way round, and here it comes again
        q = i / n
        t = T0 - 1.0 - (math.tau - 1.62) * q
        h = 40 + 250 * math.sqrt(q) * (1 - 0.35 * q)
        for m in (-1, 1):
            rows = 2 + round(4 * math.sqrt(q))
            for j in range(rows):
                z = (j + 0.5) / rows
                y = m * (0.045 + 0.23 * math.sqrt(q) * (0.4 + z) + 0.02 * math.sin(2.3 * i + 3 * j))
                d = at(t + 0.02 * math.sin(3.1 * i + j), y)
                f = turned(d, at(t + 0.1, y) - d)
                s = np.cross(d, f) * m
                o = W.unit(s * math.cos(1.3 * z + 0.4 * math.sin(i)) + d * math.sin(1.3 * z + 0.4 * math.sin(i)))
                w.part = "dust"
                w.plate(d * (R + 16 + h * z), o, W.unit(f + d * 0.35 * math.sin(1.7 * i + 2 * j)), (18 + 26 * q, 7, 30 + 13 * q), W.BLUE if (i + j) % 3 == 0 else (B if m > 0 else C))


def crew(w):
    for k in range(12):                                           # it went that way
        t, m = -0.9 + 0.32 * (k // 2), 1 if k % 2 else -1
        y = m * (0.44 if t < 0.4 else 0.40)
        d = at(t, y)
        f = turned(d, at(t + 0.6, 0.0) - d)
        s = np.cross(d, f)
        c = d * (R + 8)
        w.part = "person"
        person(w, c, d, f, (C, B, A)[k % 3], (A, C, B)[k % 3], ((1.7, 0.5), (2.6, 2.6), (2.4, 1.9))[k % 3], 0.95)
        if k % 3 == 0:                                            # with the lights on and the doors open
            e = at(t - 0.13, y + m * 0.08)
            f = turned(e, at(t + 0.4, y) - e)
            s = np.cross(e, f)
            c = e * (R + 6)
            w.part = "truck"
            w.plate(c + e * 36, e, f, (56, 34, 104), W.BLUE)
            w.plate(c + e * 66 - f * 14, e, f, (54, 24, 68), B)
            w.plate(c + e * 48 + f * 60, f, s, (32, 14, 54), A)
            for x in (-1, 1):
                for z in (-1, 1):
                    w.plate(c + e * 13 + f * x * 34 + s * z * 27, s, f, (26, 9, 26), C)
            w.plate(c + e * 84 - f * 14, e, s, (12, 9, 44), C)


def gates(w):
    for k in range(6):                                            # a clock at each end of the mile, for all the good it will do
        t = T0 + 0.24 + 0.16 * k
        for m in (-1, 1):
            d = at(t, m * 0.20)
            f = turned(d, at(t + 0.01) - d)
            w.part = "post"
            for h in range(3):
                w.plate(d * (R + 24 + 40 * h), f, d, (13, 13, 38), C if h % 2 else W.BLUE)
            w.plate(d * (R + 140), f, np.cross(d, f), (36, 8, 40), C if k % 2 else A)
    for k in range(38):                                           # a black line to follow
        t = T0 + 0.10 + 0.045 * k
        d = at(t)
        w.part = "line"
        w.plate(d * (R + 11), d, turned(d, at(t + 0.01) - d), (14, 6, 17), C if k > 22 else B)
    for k in range(3):                                            # and this is where the flat stops
        for m in range(-2, 3):
            d = at(T0 + 1.86 + 0.13 * k, 0.13 * m)
            f = turned(d, at(T0) - d)
            w.part = "rock"
            w.plate(d * (R + 38 + 22 * k), W.unit(d + f * 0.5 * math.sin(3 * m + k)), W.unit(f + d * 0.7 * math.cos(2 * m + k)), (54, 44, 60 + 9 * k), B if (m + k) % 2 else W.BLUE)


def salt(w):
    """It dries in plates with six sides, more or less, and a little ridge round each one."""
    n = 210
    P = []
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n
        b = 2.399963 * k
        P.append(S2 * z + (UP * math.cos(b) + S1 * math.sin(b)) * math.sqrt(1 - z * z))
    P = np.array(P)
    ground(w, lambda d: R, 40, lambda d, i, h: ("salt", W.BLUE, (i * 3 + h) % 6 == 0, 0))
    for k in range(n):
        q = P @ P[k]
        near = np.argsort(-q)[1:7]
        for j in near:
            if j < k:
                continue
            m = W.unit(P[k] + P[j])
            if abs(away(m)[1]) < 0.12:
                continue
            v = np.cross(m, W.unit(P[j] - P[k]))
            w.part = "ridge"
            w.plate(m * (R + 10), m, v, (9, 11, 46), (C, B, C, A)[(k + j) % 4])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    car(w)
    flame(w)
    crew(w)
    gates(w)
    shock(w)
    dust(w)
    salt(w)
    core(w)
    air.fill(w, "star", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="clock")
    land.first(w, "person", "glass", "wheel", "arm", "fin", "car", "flame", "post", "line", "truck", "shock", "rock", "dust", "ridge", "salt", "core")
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
    "whole": look(at(-0.1, 0.72, 1080), at(-0.4, 0.0, 420), 104, at(-0.2)),
    "nose": look(at(T0 + 0.42, 0.13, 550), at(T0 - 0.2, 0.0, 540), 104, at(T0)),
    "behind": look(at(T0 - 1.42, 0.16, 650), at(T0 - 0.5, 0.0, 540), 104, at(T0 - 0.8)),
    "dust": look(at(T0 - 3.0, 0.0, 575), at(T0 - 3.7, 0.0, 610), 104, at(T0 - 3.3)),
    "side": look(at(T0 - 0.42, -0.62, 640), at(T0 - 0.42, 0.0, 540), 104, at(T0 - 0.42)),
    "far": look(at(math.pi, 0.75, 1120), UP * -80, 104, S2),
}
PARTS = {"nucleus": "Peel", "membrane": "Stillgoinground", "cytoplasm": ("Liftoff", "streams"), "sky": "Saguaro"}
FLORA = [
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Boojum", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Orycteropus", "Space", 4), ("Ceratotherium", "Mass", 2), ("Monitor", "Time", 4), ("Myrmeleon", "Charge", 4), ("Basilisk", "Mass", 4))]
HIVES = []
