"""Great round stones on a beach, cracked all over like a dropped plate, some of them still coming out of the cliff and one split open.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "doesnotwantthem"
SEED = 3914
NAME = "Nobody Has Come Back for Them"
DESCRIPTION = "They are as round as anything, and as tall as you are, and they are lying about on the beach as if somebody had been called in for tea. Nobody made them. Each one started with a shell, or a bit of bone, down in the mud at the bottom of the sea, and the mud stuck to it, evenly, all the way round, for four million years. Then they dried, and cracked on the inside, and the cracks filled up with something yellow. Now the sea is eating the cliff, and every so often another one comes out of it, and rolls down to be with the rest. You can see two that are half way. One has come open, like an egg, and there is a small girl sitting in it, and she says that it is hers."
ORIGIN = {
    "maker": "mud, and four million years, and something small in the middle",
    "today": "a game of marbles with nobody playing",
    "needs": "the sea, to get them out",
}
G0 = 456.0
H = W.frame([0.30, 0.91, 0.28], [0.93, -0.36, 0.17])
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


def shore(d):
    """More than nothing is beach. Less is sea. A good deal more is cliff."""
    return float(d @ Y) + 0.10 * math.sin(3 * math.atan2(d @ Z, d @ X)) + 0.04 * math.sin(7 * math.atan2(d @ Z, d @ X) + 1)


def rise(d):
    s = shore(d)
    if s > 0.46:
        return 640 + 12 * math.sin(6 * (d @ X)) - 34 * smooth(0.6, 1.0, s)
    if s < -0.10:
        return 462 + 15 * math.sin(24 * s)
    return 466 + 30 * smooth(-0.10, 0.46, s)


def beach(w):
    def paint(d, i, h):
        s = shore(d)
        if 0.40 < s < 0.52:
            return None
        if s > 0.46:
            return ("grass", A if h % 2 else W.BLUE, (i + h) % 4 == 0, 0)
        if s < -0.10:
            return ("sea", A if math.sin(24 * s) > 0.55 else W.BLUE, False, 0)
        return ("sand", C if s > 0.02 else W.BLUE, s > 0.1 and (i + h) % 6 == 0, 0)
    ground(w, rise, 32, paint, Y)
    n = 58                                                        # the cliff, in stripes
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        base = 0.10 * math.sin(3 * q) + 0.04 * math.sin(7 * q + 1)
        t = math.asin(max(-0.9, min(0.9, 0.46 - base)))
        d = dirn(q, t)
        o = W.unit(-Y + d * (Y @ d))
        for h in range(5):
            w.part = "cliff"
            w.plate(d * (488 + 32 * h) + o * (16 - 5 * h), W.unit(o + d * 0.15), np.cross(d, o), (31, 12, math.tau * 500 * math.cos(t) / n * 0.99), (W.BLUE, B, C, B, W.BLUE)[h])


def stone(w, c, R, up, seed, hue, cut=None):
    """A ball in five-sided plates, with the yellow showing in the cracks. cut is the way it came open."""
    n = max(20, round(R * R * 12.6 / 1500))
    n = min(n, 96)
    e0, g0 = W.tangent_pair(up)
    for i, v in enumerate(W.fibonacci(n)):
        a = 0.9 * seed
        d = W.unit(e0 * (v[0] * math.cos(a) - v[2] * math.sin(a)) + up * v[1] + g0 * (v[0] * math.sin(a) + v[2] * math.cos(a)))
        if cut is not None and d @ cut > 0.42:
            continue
        x, y = W.tangent_pair(d)
        g = math.sqrt(12.566 * R * R / n)
        b = i * 1.1 + seed
        w.part = "stone"
        w.plate(c + d * R, d, x * math.cos(b) + y * math.sin(b), (g * 0.80, 6, g * 0.80), hue)
        if i % 2 == 0:
            w.part = "crack"
            w.plate(c + W.unit(d + (x * math.cos(b) + y * math.sin(b)) * g / R * 0.56) * (R + 3), d, y * math.cos(b) - x * math.sin(b), (8, 8, g * 0.95), C)


LYING = []
for i in range(34):
    q = 2.39996 * i
    base = 0.10 * math.sin(3 * q) + 0.04 * math.sin(7 * q + 1)
    s = -0.05 + 0.36 * ((i * 0.618) % 1)
    LYING.append((q, math.asin(s - base), 27.0 + 34 * ((i * 0.381966) % 1)))
BROKEN = (0.9, 0.08, 128.0)


def stones(w):
    b = dirn(BROKEN[0], BROKEN[1])
    for i, (q, t, R) in enumerate(LYING):
        d = dirn(q, t)
        if d @ b > 0.93:
            continue
        stone(w, d * (rise(d) + R * 0.74), R, d, i, B)
    for i in range(5):                                            # half way out of the cliff
        q = 0.4 + math.tau * i / 5
        base = 0.10 * math.sin(3 * q) + 0.04 * math.sin(7 * q + 1)
        d = dirn(q, math.asin(0.45 - base))
        stone(w, d * 580 + W.unit(-Y + d * (Y @ d)) * 22, 62, d, i, B)


def broken(w):
    """This one is open, and it is hers."""
    d = dirn(BROKEN[0], BROKEN[1])
    R = BROKEN[2]
    o = W.unit(frame(BROKEN[0])[1] * 0.75 + d * 0.65)
    c = d * (rise(d) + R * 0.86)
    stone(w, c, R, d, 3, B, cut=o)
    e, g = W.tangent_pair(o)
    for j in range(16):                                           # it is all points inside
        a = math.tau * j / 16
        v = W.unit(-o * 0.4 + e * math.cos(a) + g * math.sin(a))
        for h in range(2):
            v2 = W.unit(v - o * 0.8 * h)
            w.part = "crystal"
            w.plate(c + v2 * R * 0.66, W.tangent_pair(v2)[0], v2, (15, 15, R * 0.42), C if (j + h) % 3 else A)
    for j in range(15):
        a = math.tau * (j + 0.5) / 15
        v = e * math.cos(a) + g * math.sin(a)
        w.part = "lip"
        w.plate(c + o * R * 0.42 + v * R * 0.90, W.unit(o + v), W.unit(np.cross(o, v)), (25, 12, math.tau * R * 0.9 / 15 * 0.94), W.BLUE)
    w.part = "people"
    person(w, c + o * R * 0.22 - d * R * 0.42, d, o, A, C, (2.2, 0.6), 0.85)


def visitors(w):
    for i in range(12):
        q = math.tau * i / 12 + 0.21
        base = 0.10 * math.sin(3 * q) + 0.04 * math.sin(7 * q + 1)
        d = dirn(q, math.asin(0.02 + 0.05 * (i % 3) - base))
        w.part = "people"
        person(w, d * (rise(d) + 6), d, frame(q)[1] * (1 if i % 2 else -1), (A, C, A)[i % 3], (C, A, B)[i % 3], (0.4, 1.5 if i % 3 else 2.8), 0.8)


def surf(w):
    for r in range(3):
        n = 46
        for i in range(n):
            q = math.tau * (i + 0.5 * r) / n
            base = 0.10 * math.sin(3 * q) + 0.04 * math.sin(7 * q + 1)
            t = math.asin(max(-0.95, -0.14 - 0.17 * r - base))
            d = dirn(q, t)
            K = 1 + 0.4 * math.sin(4 * q + 2 * r)
            up = W.unit(Y - d * (Y @ d))
            w.part = "surf"
            w.plate(d * (486 + 16 * K) - up * 4, W.unit(up + d * 0.45), frame(q)[1], (36 * K, 9, math.tau * 470 * math.cos(t) / n * 0.96), A if r != 1 else W.BLUE)
            w.plate(d * (489 + 33 * K) + up * 12 * K, W.unit(d + up * 0.3), frame(q)[1], (22 * K, 8, math.tau * 470 * math.cos(t) / n * 0.90), W.BLUE)


def giants(w):
    """There are bigger ones, if you go round."""
    for i, (q, t, R) in enumerate(((2.6, 0.05, 150), (3.9, 0.02, 112), (5.3, 0.03, 170))):
        d = dirn(q, t)
        stone(w, d * (rise(d) + R * 0.8), R, d, i + 5, B)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    broken(w)
    giants(w)
    stones(w)
    visitors(w)
    surf(w)
    beach(w)
    core(w)
    air.fill(w, "gulls", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "people", "crystal", "lip", "crack", "stone", "surf", "cliff", "grass", "sand", "sea", "core")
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
    "whole": look(eye(0.6, 960, 330), Y * 0, 106, Y),
    "hers": look(dirn(1.45, 0.24) * 800, dirn(0.9, 0.08) * 580, 92, dirn(1.1, 0.1)),
    "beach": look(dirn(2.0, 0.10) * 600, dirn(2.6, 0.08) * 590, 104, dirn(2.3, 0.1)),
    "cliff": look(dirn(4.4, -0.02) * 640, dirn(5.0, 0.40) * 590, 106, dirn(4.7, 0.2)),
    "low": look(dirn(5.85, -0.12) * 545, dirn(5.3, 0.05) * 610, 100, dirn(5.6, 0.0)),
    "far": look(eye(3.4, 900, 420), Y * 30, 108, Y),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Dinghies", "cytoplasm": ("Tideline", "clumps"), "sky": "Highwatermark"}
FLORA = [
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hapalochlaena", "Time", 4), ("Tridacna", "Mass", 4), ("Wobbegong", "Charge", 4), ("SandDollar", "Space", 4), ("Porpita", "Space", 4))]
HIVES = []
