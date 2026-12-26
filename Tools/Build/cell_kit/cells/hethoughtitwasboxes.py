"""He was wrong, and it is the best thing he ever made.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "hethoughtitwasboxes"
SEED = 2813
NAME = "He Thought That It Was Boxes"
DESCRIPTION = "There are six planets, he said, and there are five spaces in between them, and there are five shapes that are the same on every side, and no more than five. That could not be an accident. He was teaching a class at the time and he had to stop. So he put a cube inside a ball, and it touched at the corners, and he put a ball inside the cube, and that touched at the sides, and he put a pyramid in that. He went on until he had used them all up. It nearly fitted. He wanted it made in silver, with a different drink in each one, and a tap, for the Duke. It was quite wrong. There are more planets than that, and they do not go round in circles. He was the one who found that out. He had to give up the boxes to do it, and he was very fond of them."
SUBJECT = "Kepler's Mysterium Cosmographicum, nested Platonic solids, cube, tetrahedron, dodecahedron, icosahedron, octahedron between the spheres of six planets, Johannes Kepler, model of the solar system"
ORIGIN = {
    "maker": "a schoolmaster who had to stop in the middle of a lesson",
    "today": "two are in, and three are waiting for their turn",
    "needs": "there to be only six planets, and there are not",
}
BIG, SECOND, WAITING = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
GOLD = (1 + math.sqrt(5)) / 2


def shape(name):
    """The five that are the same on every side. There are no more than five."""
    s = (-1, 1)
    if name == "cube":
        v = [(a, b, c) for a in s for b in s for c in s]
    elif name == "pyramid":
        v = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    elif name == "eight":
        v = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    elif name == "twenty":
        v = [p for a in s for b in s for p in ((0, a, b * GOLD), (a, b * GOLD, 0), (b * GOLD, 0, a))]
    else:
        v = [(a, b, c) for a in s for b in s for c in s] + [p for a in s for b in s for p in ((0, a / GOLD, b * GOLD), (a / GOLD, b * GOLD, 0), (b * GOLD, 0, a / GOLD))]
    v = np.array(v, float)
    v /= np.linalg.norm(v[0])
    d = np.linalg.norm(v[:, None] - v[None], axis=2)
    e = d[d > 1e-6].min()
    edges = [(i, j) for i in range(len(v)) for j in range(i) if d[i, j] < e * 1.02]
    return v, edges


def turned(v, a, b, c):
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    X = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
    Y = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])
    Z = np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
    return v @ X.T @ Y.T @ Z.T


def bars(w, c, v, edges, r, fat, dom, part):
    """The edges of it, as bars, and a stud at every corner."""
    for i, j in edges:
        a, b = c + v[i] * r, c + v[j] * r
        d = b - a
        long = np.linalg.norm(d)
        d = d / long
        out = W.unit((a + b) / 2 - c)
        s = np.cross(d, out)
        n = max(1, round((long - fat * 1.5) / 66))
        for k in range(n):
            p = a + d * (fat * 0.75 + (long - fat * 1.5) * (k + 0.5) / n)
            if not fits(p, 455, 1160):
                continue
            for e, o in ((1, W.unit(out + s)), (-1, W.unit(out - s))):       # two faces, like a proper moulding
                w.part = part
                w.plate(p + o * fat * 0.30, o, d, (fat * 0.8, fat * 0.36, (long - fat * 1.5) / n - 4), dom if e > 0 or k % 2 else W.BLUE)
    for p in v:
        for q in W.fibonacci(12):
            x = c + p * r + q * fat * 0.62
            if fits(x, 455, 1160):
                w.part = part
                w.plate(x, q, W.tangent_pair(q)[0], (fat * 0.62, 11, fat * 0.62), W.BLUE)


def bowl(w, c, axis, r, part, dom, rows=(0.12, 0.42, 0.72), gap=3):
    """Half a ball that it sits in, touching at the corners. It is only drawn in hoops."""
    a = W.unit(axis)
    s, t = W.tangent_pair(a)
    for m, h in enumerate(rows):
        q = r * math.sqrt(1 - h * h)
        n = int(math.tau * q / 44)
        for k in range(n):
            if k % gap == 0 and m:
                continue
            g = math.tau * k / n
            o = s * math.cos(g) + t * math.sin(g)
            p = c + o * q - a * h * r
            if fits(p, 455, 1165):
                w.part = part
                w.plate(p, W.unit(p - c), np.cross(a, o), (20 if m else 34, 11, 39), W.BLUE if m else dom)


def build(w):
    zero = np.zeros(3)
    v, e = shape("cube")
    v = turned(v, 0.28, 0.34, 0.0)
    bars(w, zero, v, e, 1050.0, 54, BIG, "cube")
    bowl(w, zero, [0.2, 0.85, -0.3], 655.0, "bowl", BIG, (0.02, 0.24, 0.46, 0.68))
    v2, e2 = shape("twelve")
    bars(w, zero, turned(v2, 0.2, 0.1, 0.3), e2, 600.0, 36, SECOND, "twelve")
    sides = [turned(np.array([d], float), 0.28, 0.34, 0.0)[0] for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0))]
    for d, name, k in zip(sides, ("pyramid", "twenty", "eight"), (1.12, 0.96, 1.0)):
        c = d * 880
        v3, e3 = shape(name)
        bars(w, c, turned(v3, 0.5, 0.3, 0.2), e3, 212 * k, 25, WAITING, "waiting")
        bowl(w, c, -d + np.array([0, 0.4, 0]), 236 * k, "bowl", WAITING, (0.05, 0.5), 2)
    d = turned(np.array([[0, -1, 0]], float), 0.28, 0.34, 0.0)[0]            # the tap, for the Duke
    s, t = W.tangent_pair(d)
    for m in range(6):
        for k in range(8):
            g = math.tau * k / 8
            o = s * math.cos(g) + t * math.sin(g)
            w.part = "tap"
            w.plate(d * (715 + 38 * m) + o * 34, o, d, (25, 12, 35), SECOND if m != 3 else W.BLUE)
    for m in range(-3, 4):
        w.part = "tap"
        w.plate(d * 830 + s * 30 * m + t * 62, t, s, (28, 20, 27), WAITING)
    for m in range(4):                                                       # and what comes out of it
        for q in W.fibonacci(10):
            p = d * (965 + 56 * m) + q * (26 - 3 * m)
            if fits(p, 455, 1165):
                w.part = "tap"
                w.plate(p, q, W.tangent_pair(q)[0], (18, 9, 18), BIG)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tap", "waiting", "cube", "twelve", "bowl")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1174], [0, 0, 0], 118),
    "in": eye([-420, 300, -900], [100, -40, 0], 100),
    "side": eye([1040, 380, -360], [0, 0, 0], 110),
    "below": eye([200, -960, -560], [0, -120, 0], 104),
}
PARTS = {"nucleus": "Orrery", "membrane": "Constellation", "cytoplasm": ("Spark", "layers"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
