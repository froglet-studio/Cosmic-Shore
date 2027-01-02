"""A road held on to the side of a cliff with planks, a chain to hold and a very long way down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cliffbolts"
SEED = 4053
NAME = "Please Pass on the Outside"
DESCRIPTION = "The path is two planks wide, bolted to the rock, and somebody is coming the other way."
ORIGIN = {
    "maker": "a mountain with a very good view and no way up",
    "today": "bolts, planks, and a monk with a hammer",
    "needs": "somebody to go first",
}
G0 = 456.0
H = W.frame([0.16, 0.93, 0.33], [0.80, -0.22, 0.56])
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


UP = Y                                                            # one rock, standing up on its own
S1, S2 = X, Z
LOW, TOP = -470.0, 400.0


def face(b, h):
    """How far out the rock comes, that way and that high."""
    return 520 + 34 * math.sin(5 * b + 0.6) + 17 * math.sin(11 * b + h * 0.006) + 22 * math.sin(h * 0.011 + 2 * b)


def out(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def on(b, h, off=0.0):
    return out(b) * (face(b, h) + off) + UP * h


def lie(b, h):
    """The way along, and the way out."""
    v = W.unit(on(b + 0.02, h) - on(b - 0.02, h))
    return v, W.unit(np.cross(UP, v)) * (1 if np.cross(UP, v) @ out(b) > 0 else -1)


B0, B1 = -0.4, 11.4


def way(b):
    """Nearly twice round, and up, with some steep bits."""
    t = (b - B0) / (B1 - B0)
    return -395 + 742 * (t + 0.030 * math.sin(math.tau * 4 * t))


def cliff(w):
    n, m = 52, 13
    for i in range(n):
        for j in range(m):
            b, h = math.tau * (i + 0.5 * (j % 2)) / n, LOW + (TOP - LOW) * (j + 0.5) / m
            v, o = lie(b, h)
            jut = 9 * math.sin(3.1 * i + 1.7 * j)
            w.part = "cliff"
            w.plate(on(b, h, -13 + jut), o, UP, (math.tau * 520 / n * 0.95, 22, (TOP - LOW) / m * 0.95), B if (i * 3 + j * 5) % 7 < 3 else W.BLUE)
    for j in range(6):                                            # the top of it, with grass on
        r0 = 500 * (j + 0.5) / 6
        k = max(5, round(math.tau * r0 / 84))
        for i in range(k):
            b = math.tau * (i + 0.5 * (j % 2)) / k
            w.part = "top"
            w.plate(out(b) * r0 + UP * (TOP + 6), UP, out(b), (math.tau * r0 / k * 0.93, 12, 500 / 6 * 0.93), A if (i + j) % 3 else W.BLUE)
            if j in (2, 4) and i % 2:
                w.sow(out(b) * r0 + UP * (TOP + 14), UP, W.BED)
    for k in range(90):                                           # and what is under it, which is mist
        b = 2.399963 * k
        r = 610 + 330 * ((k * 0.618034) % 1.0)
        w.part = "mist"
        w.plate(out(b) * r + UP * (-540 + 60 * math.sin(1.7 * k) - 0.1 * r), W.unit(UP + out(b) * 0.2 * math.sin(k)), out(b + 1.57), (62, 8, 128), A if k % 3 else W.BLUE)


def steps():
    b = B0
    while b < B1:
        yield b
        b += 27.0 / math.hypot(560, (way(b + 0.01) - way(b)) / 0.01)


def path(w):
    for i, b in enumerate(steps()):
        h = way(b)
        v, o = lie(b, h)
        gap = 5.95 < b < 6.25                                     # this bit was never finished
        rise = (way(b + 0.02) - way(b)) / 0.02 / 560
        u = W.unit(v + UP * rise)
        if gap:                                                   # so there are holes to put your toes in
            w.part = "toe"
            w.plate(on(b, h, 8), o, UP, (15, 14, 12), C)
        else:
            w.part = "plank"
            for q in (0, 1):
                w.plate(on(b, h, 27 + 27 * q), W.unit(UP - u * (UP @ u)), u, (24, 6, 25), C if (i + q) % 5 else W.BLUE)
            if i % 3 == 0:                                        # the bolts
                w.part = "bolt"
                w.plate(on(b, h - 13, 27), UP, o, (8, 9, 66), A)
        if i % 3 == 0:                                            # the chain. Hold on to the chain
            w.part = "chain"
            w.plate(on(b, h + 42, 9), o, UP, (10, 12, 12), A)
        w.part = "chain"
        w.plate(on(b, h + 42 - 7 * math.sin(math.pi * ((i % 3) + 0.5) / 3), 18), o, u, (5, 5, 22), C if i % 2 else A)


def climbers(w):
    w.part = "climber"
    bs = list(steps())
    for k in range(31):
        b = B0 + 0.3 + (B1 - B0 - 0.5) * k / 31
        if 5.8 < b < 6.35:
            continue
        h = way(b) + 4
        v, o = lie(b, h)
        if k == 13:                                               # after you. No, after you
            for q, z in ((-1, 1), (1, -1)):
                person(w, on(b + 0.05 * q, way(b + 0.05 * q) + 4, 40), UP, v * z, (A, B)[q > 0], C, (1.7, 0.5) if q > 0 else (0.5, 1.7), 0.95)
            continue
        look = v if k % 4 else -o                                 # and some of them would rather not look
        person(w, on(b, h, 38), UP, look, (A, B, W.BLUE)[k % 3], C, (2.5, 2.5) if k % 4 == 0 else (0.7, 2.3), 0.92)


def pines(w):
    for k in range(40):                                           # nobody planted those either
        b = 2.399963 * k
        h = LOW + 60 + (TOP - LOW - 130) * ((k * 0.754877) % 1.0)
        near = min(abs(h - way(b % math.tau + math.tau * q)) if B0 < b % math.tau + math.tau * q < B1 else 999 for q in (-1, 0, 1))
        if near < 62:
            continue
        v, o = lie(b, h)
        w.part = "pine"
        w.plate(on(b, h, 24), v, W.unit(o + UP * 0.5), (11, 11, 58), C)
        for j in range(4):
            c = on(b, h + 26 + 13 * j, 48 + 10 * math.sin(2.0 * j)) + v * 13 * math.cos(2.6 * j)
            w.plate(c, W.unit(UP + o * 0.25), v, (44 - 6 * j, 8, 58 - 9 * j), A)
        if k % 2:
            w.sow(on(b, h - 12, 8), o, W.CLIMB)


def teahouse(w):
    """It is worth it. There is tea."""
    g = TOP + 14
    for i in range(8):
        b = math.tau * (i + 0.5) / 8
        w.part = "tea"
        w.plate(out(b) * 104 + UP * (g + 46), out(b), UP, (13, 13, 92), C)
        if i not in (0, 1):
            w.plate(out(b) * 84 + UP * (g + 40), out(b), UP, (56, 7, 74), W.BLUE if i % 2 else A)
    for q, (r, z) in enumerate(((112, 112), (64, 164))):          # two roofs, turned up at the corners
        for i in range(12):
            b = math.tau * i / 12
            w.part = "roof"
            w.plate(out(b) * r * 0.74 + UP * (g + z), W.unit(out(b) * 0.62 + UP), W.unit(out(b) - UP * 0.62), (math.tau * r * 0.40 / 12 * 1.25, 8, r * 0.80), C if i % 2 else B)
    w.plate(UP * (g + 224), S1, UP, (15, 15, 60), A)
    w.part = "climber"
    for i in range(7):
        b = 0.3 + 0.8 * i
        person(w, out(b) * (150 + 22 * (i % 2)) + UP * g, UP, -out(b) if i % 3 else out(b), (A, B)[i % 2], C, (1.4, 0.5) if i % 2 else (2.7, 2.7), 0.95)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    climbers(w)
    teahouse(w)
    path(w)
    pines(w)
    cliff(w)
    core(w)
    air.fill(w, "post", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "climber", "plank", "chain", "bolt", "toe", "tea", "roof", "pine", "top", "cliff", "mist", "core")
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
    "whole": look(S1 * 860 + UP * 560 + S2 * 560, UP * 20, 104, UP),
    "walk": look(on(3.55, way(3.55), 72) + UP * 74, on(4.35, way(4.35), 40) + UP * 40, 104, UP),
    "down": look(on(8.6, way(8.6), 104) + UP * 130, on(9.05, way(8.9) - 250, 40), 104, UP),
    "toes": look(on(5.72, way(5.72), 190) + UP * 60, on(6.12, way(6.1), 20) + UP * 20, 104, UP),
    "tea": look(S1 * 330 + S2 * 210 + UP * (TOP + 170), UP * (TOP + 80), 104, UP),
    "far": look(-S1 * 900 - UP * 240 - S2 * 520, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Whatkeptyou", "cytoplasm": ("Joinery", "streams"), "sky": "Highplace"}
FLORA = [
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Charge", 4), ("Weta", "Time", 4), ("Tyrannosaurus", "Mass", 2), ("Phyllosoma", "Space", 4), ("Kentrosaurus", "Mass", 2))]
HIVES = []
