"""A very cold morning, and a pipe that has been lagged, and one that has not.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itgetsbigger"
SEED = 2744
NAME = "It Is the Only One That Gets Bigger"
DESCRIPTION = "Everything else gets smaller when it is cold. It is only good manners. But when this goes hard they all have to stand at arm's length, with one hand each to four others, and it takes up more room than when they were jostling. So it floats, and the pond has a lid, and the fish are all right. And it is why there are fields. It got into a crack in a rock in October, and it shoved. It is as strong as a hundred cars. It got into the pipe in the loft as well, and nobody will know about that until it is warmer."
SUBJECT = "Water expanding when it freezes, the open six-sided lattice of ice bursting a water pipe."
ORIGIN = {
    "maker": "a cold night, and nobody lagging the last bit",
    "today": "it is still hard, so nobody knows",
    "needs": "a bucket",
}
ICE, PIPE, RAG = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
X = np.array([1.0, 0, 0])


def split(x, f):
    """The split: a long mouth in the front of it. f is 0 straight ahead."""
    return abs(f) < 0.74 * max(0.0, 1 - (abs(x + 60) / 560.0) ** 2.2) + 0.05 * math.sin(0.05 * x)


def round_(f, r):
    return np.array([0.0, math.sin(f + 0.22) * r, -math.cos(f + 0.22) * r])


def pipe(w):
    """The pipe in the loft. Where it has gone it is bent out at the lips."""
    for i in range(-15, 16):
        x = 66.0 * i
        n = 54
        for k in range(n):
            f = math.tau * (k + 0.5 * (i % 2)) / n - math.pi
            swell = 70 * math.exp(-(x / 420.0) ** 2)
            r = 545 + swell
            if x * x + r * r > 1105 ** 2 or split(x, f):
                continue
            lip = split(x * 0.93, f * 0.80) or split(x * 0.93, f * 0.72)
            p = X * x + round_(f, r + (46 if lip else 0))
            q = round_(f, 1)
            t = np.cross(X, q)
            w.part = "pipe"
            w.plate(p, W.unit(q + t * (0.75 * np.sign(f) if lip else 0)), X, (math.tau * r / n - 6, 5.6, 61), W.BLUE if i % 5 == 0 or (k * 7 + i * 3) % 9 == 0 else PIPE)


def lagging(w):
    """And here is the bit that somebody did lag, with an old jersey and some string."""
    for i in range(300):
        t = i / 300
        f = math.tau * 5 * t
        x = 560 + 330 * t
        r = min(622, math.sqrt(max(1, 1118 ** 2 - x * x)))
        p = X * x + round_(f, r)
        d = W.unit(np.cross(X, round_(f, 1)) + 0.03 * X)
        if fits(p, 470, 1150):
            w.part = "rag"
            w.plate(p, W.unit(round_(f, 1) + 0.25 * X), d, (60, 15, math.tau * r * 5 / 300 - 5), RAG if (i // 3) % 4 else W.BLUE)


def ice(w):
    """Everybody at arm's length, holding hands with four others: rings of six, one floor over another, and coming out of the split."""
    e = 92.0
    for layer in range(-4, 5):
        for i in range(-8, 9):
            for j in range(-6, 7):
                for s in (0, 1):
                    x = e * math.sqrt(3) * (i + 0.5 * (j % 2)) - 60
                    y = e * 1.5 * j + s * e
                    if layer not in (0, 1):
                        continue
                    f = math.atan2(y, 700.0) - 0.22
                    if not split(x * 1.04, f * 1.12):
                        continue
                    depth = 690 + 120 * math.cos(min(1.4, abs(x) / 520.0)) - 118 * layer
                    c = np.array([x, y * 0.92 + 40, -math.sqrt(max(1, depth * depth - y * y * 0.8))])
                    if not fits(c, 470, 1120):
                        continue
                    for q in W.fibonacci(12):
                        w.part = "knot"
                        w.plate(c + q * 23, q, W.tangent_pair(q)[0], (19, 13, 19), ICE)
                    sgn = 1 if s == 0 else -1
                    if s == 0:
                        for a in (math.pi / 2, math.pi / 2 + math.tau / 3, math.pi / 2 - math.tau / 3):
                            d = np.array([math.cos(a), math.sin(a) * 0.92, 0.0])
                            w.part = "hand"
                            w.plate(c + d * e * 0.5, [0, 0, -1], d, (15, 15, e - 56), W.BLUE)
                    if layer == 0:
                        w.part = "hand"
                        w.plate(c + np.array([0, 0, 58.0]), UP, [0, 0, 1], (13, 13, 58), W.BLUE)


def icicles(w):
    """What came out of it before it had quite made up its mind."""
    for i in range(15):
        x = -560 + 72.0 * i
        long = 5 + int(5 * abs(math.sin(2.3 * i)))
        y0 = -math.sin(0.72) * 640 - 20 * math.cos(x / 300.0)
        for k in range(long):
            r = 25 * (1 - k / long) + 5
            p = np.array([x, y0 - 40 * k, -520.0])
            if fits(p, 470, 1140):
                for a in range(4):
                    g = math.tau * a / 4 + 0.4
                    o = np.array([math.cos(g), 0, math.sin(g)])
                    w.part = "icicle"
                    w.plate(p + o * r * 0.62, o, UP, (r * 1.05, 8, 38), ICE if k % 3 else W.BLUE)


def loft(w):
    """The joists, a box of old things, and a cat who came up to see."""
    for i in range(-6, 7):
        for j in range(-6, 6):
            p = np.array([146.0 * i, -830.0, 92.0 * j])
            if fits(p, far=1115):
                w.part = "joist"
                w.plate(p, UP, [0, 0, 1], (52, 44, 88), W.BLUE if (i + j) % 4 else RAG)
    c = np.array([-330.0, -800.0, -560.0])
    f = W.unit([0.75, 0, -0.35])
    s = np.cross(UP, f)
    T.limb(w, [c + UP * 46, c + UP * 120 + f * 34], 44, PIPE, 25)
    T.ball(w, c + UP * 172 + f * 54, 42, UP, lambda o: PIPE, 22, 11)
    for e in (-1, 1):
        w.part = "cat"
        w.plate(c + UP * 220 + f * 50 + s * 25 * e, f, W.unit(UP + s * 0.3 * e), (22, 10, 32), PIPE)
        w.plate(c + UP * 30 + f * 62 + s * 20 * e, f, UP, (17, 15, 62), W.BLUE)
        w.plate(c + UP * 180 + f * 99 + s * 17 * e, f, UP, (13, 8, 15), RAG)
    for i in range(7):
        w.part = "cat"
        w.plate(c - f * (50 + 19 * i) + UP * (24 + 3.2 * i * i), s, W.unit(-f * 19 + UP * 6.4 * i), (17, 15, 25), PIPE if i % 3 else W.BLUE)
    b = np.array([330.0, -808.0, -540.0])                                    # the bucket, which is in the wrong place
    for m in range(4):
        r = 66 + 9 * m
        for i in range(14):
            g = math.tau * i / 14
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "bucket"
            w.plate(b + o * r + UP * (20 + 40 * m), W.unit(o - 0.2 * UP), UP, (math.tau * r / 14 - 4, 12, 37), RAG if m != 2 else W.BLUE)


def build(w):
    loft(w)
    icicles(w)
    ice(w)
    lagging(w)
    pipe(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cat", "bucket", "icicle", "knot", "hand", "rag", "joist", "pipe")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([260, 200, -1120], [0, -20, 0], 112),
    "split": eye([-560, 420, -960], [60, 40, -400], 100),
    "cat": eye([60, -560, -1080], [-140, -720, -540], 90),
    "lagging": eye([960, 460, -640], [560, 0, 0], 104),
}
PARTS = {"nucleus": "Druse", "membrane": "Icicles", "cytoplasm": ("Elementary", "layers"), "sky": "Divers"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
