"""A brick kiln that is a ring, with the fire going round and round it and never going out.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "ringkiln"
SEED = 4036
NAME = "It Has Been Lit Since Grandfather"
DESCRIPTION = "Twenty chambers stand in a ring, all open to each other, with one tall chimney. The fire moves on by one chamber a day. The people in front of it are stacking wet bricks, and the people behind it are taking out hot ones, and in all these years nobody has caught up with anybody."
ORIGIN = {
    "maker": "a brickmaker with no wish to light the thing twice",
    "today": "one fire, walking",
    "needs": "a great many cups of tea",
}
G0 = 456.0
H = W.frame([0.26, 0.90, 0.35], [0.80, 0.10, 0.59])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y
S1, S2 = X, Z
R = 474.0
N = 20
FIRE = 2                                                          # that is where it has got to today


def at(a, y=0.0, z=0.0):
    d = S1 * math.cos(a) + S2 * math.sin(a)
    return d * (R + z) + UP * y


def frame(a):
    d = S1 * math.cos(a) + S2 * math.sin(a)
    return d, -S1 * math.sin(a) + S2 * math.cos(a)


HALF, TALL = 88.0, 82.0


def kiln(w):
    """Each of them has a door. They are all the same room."""
    for k in range(N):
        a0 = math.tau * k / N
        L = math.tau * (R + 60) / N
        for j in range(4):
            a = a0 + math.tau / N * (j + 0.5) / 4
            d, f = frame(a)
            for m in (-1, 1):
                door = j in (1, 2)
                for h in range(3):
                    if door and h < 2:
                        continue
                    w.part = "wall"
                    w.plate(at(a, m * (HALF + 18 - 5 * h), 16 + 33 * h), W.unit(UP * m + d * 0.15), f, (32, 24, L / 4 * 0.95), B if (k + h) % 2 else W.BLUE)
            ribs = 7
            if j == 3 or (k % 5 == 0 and j != 0):                 # open, so that you can see in
                continue
            for i in range(ribs):
                e = math.pi * (i + 0.5) / ribs
                n1 = UP * math.cos(e) + d * math.sin(e)
                w.part = "arch"
                w.plate(at(a, 0, TALL + 8) + UP * math.cos(e) * (HALF + 10) + d * math.sin(e) * 66, W.unit(UP * math.cos(e) * 0.75 + d * math.sin(e)), f, (32, 11, L / 4 * 0.93), B if j else W.BLUE)
        a = a0 + 0.004
        d, f = frame(a)


def bricks(w):
    """In front of it, and behind it."""
    for k in range(N):
        a0 = math.tau * (k + 0.5) / N
        far = (k - FIRE) % N
        if far == 0:
            continue
        hue = W.BLUE if far < 8 else None if far < 11 else A if far < 16 else C
        if hue is None:                                           # this one is empty. Mind your head
            continue
        full = 4 if far not in (7, 11) else 2
        for h in range(full):
            for x in (-1, 1):
                for y in (-1, 1):
                    a = a0 + x * 0.052
                    d, f = frame(a)
                    w.part = "stack"
                    t = (h % 2) * 0.5
                    w.plate(at(a, y * 57, 13 + 21 * h), d, W.unit(f + UP * 0.12 * (-1) ** h), (34, 17, 40), hue if (h + x + y) % 3 else (B if hue == W.BLUE else C if hue == A else A))


def fire(w):
    a0 = math.tau * (FIRE + 0.5) / N
    for i in range(46):
        b = 2.399963 * i
        t = (i + 0.5) / 46
        a = a0 + 0.13 * math.sqrt(t) * math.cos(b)
        d, f = frame(a)
        y = 70 * math.sqrt(t) * math.sin(b)
        H = 44 + 70 * (1 - t) + 14 * (i % 3)
        w.part = "fire"
        w.plate(at(a, y, 8 + H / 2), turned(d, f * math.cos(b) + UP * math.sin(b)), W.unit(d + f * 0.35 + UP * 0.2 * math.sin(3 * b)), (18, 8, H), C if i % 5 else A)
    for i in range(18):                                           # and it goes on into the next one, to warm it
        a = a0 + 0.17 + 0.030 * i
        d, f = frame(a)
        w.part = "draught"
        w.plate(at(a, 36 * math.sin(0.9 * i), 104 + 14 * math.cos(0.7 * i)), d, W.unit(f + UP * 0.35 * math.cos(0.9 * i)), (11, 6, 32), C)


def chimney(w):
    """They can see it from the next county. It is how they find their way home."""
    H = 520
    n = 15
    for h in range(n):
        t = (h + 0.5) / n
        r = 82 - 42 * t + (12 if h == n - 1 else 0)
        m = 14
        for j in range(m):
            b = math.tau * (j + 0.5 * (h % 2)) / m
            o = S1 * math.cos(b) + S2 * math.sin(b)
            w.part = "chimney"
            w.plate(UP * (R - 10 + H * t) + o * r, W.unit(o + UP * 0.07), UP, (math.tau * r / m * 0.94, 13, H / n * 0.94), A if h in (n - 1, n - 3) else B if h % 2 else W.BLUE)
    for k in range(34):
        t = k / 34
        b = 2.399963 * k
        c = UP * (R + H + 24 + 60 * t) + S1 * 260 * t ** 1.4
        o = UP * math.sin(b) + S2 * math.cos(b)
        w.part = "smoke"
        w.plate(c + o * (14 + 62 * t), W.unit(o + S1 * 0.3), W.unit(S1 + UP * (0.8 - 0.7 * t)), (40 + 30 * t, 13, 46), A if k % 4 == 0 else W.BLUE)
    for q in range(5):                                            # the flues, under the yard
        b = math.tau * q / 5 + 0.35
        o = S1 * math.cos(b) + S2 * math.sin(b)
        for i in range(7):
            e = 0.22 + 0.155 * (i + 0.5)
            d = UP * math.cos(e) + o * math.sin(e)
            v = -UP * math.sin(e) + o * math.cos(e)
            w.part = "flue"
            w.plate(d * (R + 14), d, v, (44, 26, 0.155 * R * 0.94), C if i % 2 else B)


def folk(w):
    for k in range(5):                                            # up on the roof, feeding it down the little holes
        a = math.tau * (FIRE + 0.1 + 0.42 * k) / N
        d, f = frame(a)
        w.part = "man"
        person(w, at(a, (-1) ** k * 26, TALL + 82), d, f * (-1) ** k, A, C, (1.2, 0.9), 0.82)
        w.part = "coal"
        w.plate(at(a + 0.05, (-1) ** k * 26, TALL + 88), d, f, (22, 16, 22), B)
    for far in (7, 8, 9, 10, 11):
        for m in (-1, 1):
            a = math.tau * (FIRE + far + 0.5 + 0.22 * m) / N
            d, f = frame(a)
            c = at(a, m * 12, 1)
            w.part = "man"
            person(w, c, d, f * (1 if far > 9 else -1), (C, A)[far > 9], W.BLUE, (1.6, 1.6), 0.86)
            w.part = "load"
            w.plate(c + d * 58 + f * (1 if far > 9 else -1) * 33, d, UP, (22, 24, 40), A if far > 9 else B)
    for z in (-1, 1):                                             # the yard, where they dry
        for k in range(30):
            b = 2.399963 * k + (0.0 if z > 0 else 1.0)
            t = 0.42 + 0.115 * math.sqrt(k)
            if t > 1.16:
                continue
            d = W.unit(UP * z * math.cos(t) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(t))
            f = turned(d, S1 + S2 * 0.4)
            s = np.cross(d, f)
            c = d * (R - 2)
            for h in range(3):
                w.part = "drying"
                w.plate(c + d * (14 + 22 * h), d, f, (26, 18, 74), (C, A)[k % 2] if h % 2 else W.BLUE)
            w.plate(c + d * 84, W.unit(d + s * 0.35), f, (52, 6, 88), A if k % 3 else C)
            if k % 2:
                w.part = "man"
                q = W.unit(c + s * 62)
                person(w, q * (R - 1), q, turned(q, f), (A, C)[z > 0], B, (2.0, 0.8), 0.8)


def yard(w):
    def paint(d, i, h):
        y = d @ UP
        if abs(y) < 0.17:
            return ("floor", W.BLUE if (i + h) % 2 else B, False, 0)
        return ("floor", W.BLUE if (i + 2 * h) % 5 else A, abs(y) > 0.28 and (i * 3 + h) % 4 == 0, 0)
    ground(w, lambda d: R - 6, 38, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    folk(w)
    fire(w)
    bricks(w)
    chimney(w)
    kiln(w)
    yard(w)
    core(w)
    air.fill(w, "parcel", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "man", "load", "coal", "fire", "draught", "stack", "flue", "drying", "wall", "arch", "chimney", "smoke", "floor", "core")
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
    "whole": look(S1 * 640 + UP * 620 + S2 * 720, UP * 170, 104, UP),
    "fire": look(at(math.tau * 5.1 / N, 0, 62), at(math.tau * 2.6 / N, 0, 40), 104, frame(math.tau * 4 / N)[0]),
    "behind": look(at(math.tau * 14.4 / N, 0, 70), at(math.tau * 11.6 / N, 0, 45), 104, frame(math.tau * 13 / N)[0]),
    "side": look(at(math.tau * 1.2 / N, 330, 150), at(math.tau * 2.9 / N, 20, 60), 104, frame(math.tau * 2 / N)[0]),
    "yard": look((UP * 0.62 + S1 * 0.45 + S2 * 0.64) * 640, UP * 640, 104, UP),
    "far": look(-S1 * 760 + UP * 520 - S2 * 640, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Bakes", "membrane": "Flames", "cytoplasm": ("Herebe", "clumps"), "sky": "Ladderup"}
FLORA = [
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecocystus", "Space", 4), ("AntLion", "Mass", 4), ("Vinegaroon", "Charge", 4), ("Orycteropus", "Time", 4), ("Litocranius", "Mass", 4))]
HIVES = []
