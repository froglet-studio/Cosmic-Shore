"""A flat cold plate has been left on the grass all night, and by the morning it has got a garden on it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thecoldspoon"
SEED = 2751
NAME = "It Was in the Air All the Time and Nobody Could See It"
DESCRIPTION = "It had been in the air all evening and it was not doing any harm. Then the sky was clear, and the grass gave away all its warmth, straight up, to nobody, and it got so cold that the ones who were passing stopped. One is not enough. If there are too few then they lose their nerve and go off again. There has to be a scratch or a hair or a bit of dust, and enough of them at once, and then it is a drop, and it will take in anyone. Each one has the whole garden in it, upside down. By ten it will all be in the air again."
SUBJECT = "Dew on a cold spoon left in the grass overnight, water vapour condensing into drops by nucleation."
ORIGIN = {
    "maker": "a picnic, and somebody who did not count the spoons",
    "today": "by ten it will all have gone up again",
    "needs": "a clear night",
}
DEW, GRASS, FLOWER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def bowl(u, v):
    """The bowl of the spoon, under and round the core. u goes along it and v across, both from -1 to 1."""
    q = math.hypot(u, v)
    return np.array([730 * v, -800 + 660 * q ** 2.6, 850 * u])


TURN = 1.86


def turned(p):
    c, s = math.cos(TURN), math.sin(TURN)
    return np.array([c * p[0] + s * p[2], p[1], -s * p[0] + c * p[2]])


def place(a, r):
    u, v = r * math.cos(a), r * math.sin(a)
    p = bowl(u, v)
    n = np.cross(bowl(u + 0.01, v) - p, bowl(u, v + 0.01) - p)
    n = n if n[1] > 0 else -n
    t = bowl(1.01 * u + 1e-4, 1.01 * v) - p
    return turned(p), turned(W.unit(n)), turned(W.unit(t))


def spoon(w):
    for m in range(15):
        r = (m + 0.6) / 15
        n = max(6, int(math.tau * r * 790 / 56))
        for i in range(n):
            p, up, t = place(math.tau * (i + 0.5 * (m % 2)) / n, r)
            if fits(p, 440, 1165):
                w.part = "spoon"
                w.plate(p, up, t, (math.tau * r * 790 / n - 5, 13, 60), GRASS if m == 14 else W.BLUE)
    for i in range(15):                                                      # and the handle, up over your shoulder
        x = 745 + 30.0 * i
        y = -310 + 60.0 * i - 1.1 * i * i
        wide = 84 + 5.0 * max(0, i - 5)
        q = turned(np.array([0.0, y + 190, (x + 105) * (1 - 0.018 * i)]))
        along = turned(W.unit([0, 60 - 2.2 * i, 24]))
        side = turned(np.array([1.0, 0, 0]))
        if fits(q, 470, 1160):
            for e in (-1, 1):
                w.part = "spoon"
                w.plate(q + side * wide * 0.5 * e, np.cross(along, side), along, (wide - 4, 14, 60), W.BLUE if i % 5 else GRASS)


def drops(w):
    rng = np.random.default_rng(14)
    put = []
    for k in range(520):
        r = 168 if k < 16 else 108 if k < 90 else 62 if k < 260 else 30
        p, up, t = place(rng.uniform(0, math.tau), math.sqrt(rng.uniform(0.0, 0.97)))
        if any(np.linalg.norm(p - o) < r + z + 14 for o, z in put) or np.linalg.norm(p + up * r * 1.7) < 462:
            continue
        put.append((p, r))
        drop(w, p, up, r, len(put))


def drop(w, p, up, r, k):
    """A drop, and in the big ones the garden, which is the wrong way up."""
    a, b = W.tangent_pair(up)
    n = max(9, int(r * r / 170))
    for i, q in enumerate(W.fibonacci(n)):
        h = q @ up
        if h < -0.32:
            continue
        if r > 60 and q @ W.unit(np.array([0, 0.35, -1.0]) - 0.4 * p / 700) > 0.62:
            continue
        w.part = "drop"
        w.plate(p + up * r * 0.42 + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), 7, r * 3.0 / math.sqrt(n)), DEW if (q @ W.unit(up + a)) < 0.86 else W.BLUE)
    if r > 60:
        c = p + up * r * 0.42
        w.part = "garden"
        w.plate(c + up * r * 0.34, a, up, (9, 9, r * 0.62), GRASS)
        for i in range(6):
            g = math.tau * i / 6
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "garden"
            w.plate(c - up * r * 0.10 + o * r * 0.30, W.unit(up * -1 + o * 0.5), o, (r * 0.30, 13, r * 0.46), FLOWER)


def grass(w):
    """The grass that it was left in, and the flowers."""
    for i in range(34):
        f = i * W.GOLDEN
        r = 860 + 170 * ((i * 0.7549) % 1)
        o = np.array([math.cos(f), 0, math.sin(f)])
        if o[2] < -0.35:
            continue
        lean = W.unit(o * 0.4 + np.array([math.cos(2.2 * i), 0, math.sin(2.2 * i)]))
        top = 560 + 560 * ((i * 0.5698) % 1)
        side = np.cross(UP, lean)
        last = None
        flower = i % 3 == 0
        for k in range(17):
            t = k / 16
            p = o * r + UP * (-math.sqrt(max(0, 1120 ** 2 - r * r)) + top * t * (1.25 - 0.25 * t)) + lean * 190 * t ** 2.4
            if last is not None and fits((p + last) / 2, 560, 1150):
                u = p - last
                w.part = "grass"
                long = np.linalg.norm(u)
                w.plate((p + last) / 2, np.cross(side, u), u, (12 if flower else 33 * (1.06 - t), 11, long - 2), GRASS if k % 6 else W.BLUE)
            last = p
        if flower and fits(last, 560, 1105):
            up = W.unit(-last * 0.6 + UP * 420)
            a, b = W.tangent_pair(up)
            for j in range(16):
                g = math.tau * j / 8 + (0.39 if j > 7 else 0)
                q = a * math.cos(g) + b * math.sin(g)
                w.part = "flower"
                w.plate(last + q * (62 if j < 8 else 50) + up * (0 if j < 8 else 21), W.unit(up - q * 0.35), q, (36, 15, 78 if j < 8 else 56), FLOWER)
            w.part = "flower"
            for q in W.fibonacci(12):
                w.plate(last + up * 24 + q * 20, q, W.tangent_pair(q)[0], (18, 9, 18), W.BLUE)


def build(w):
    grass(w)
    drops(w)
    spoon(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "garden", "drop", "flower", "grass", "spoon")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-220, 640, -1000], [40, -160, 0], 110),
    "drops": eye([-420, 300, -640], [160, -430, 160], 94),
    "handle": eye([260, 420, -1100], [600, 100, 0], 100),
    "above": eye([300, 900, -560], [0, -300, 0], 100),
}
PARTS = {"nucleus": "Itsaysdrycleanonly", "membrane": "Itisquitesafe", "cytoplasm": ("Thaw", "layers"), "sky": "Eyepieces"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
