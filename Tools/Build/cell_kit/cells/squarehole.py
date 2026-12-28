"""It is not round, and it goes round, and the hole is square.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "squarehole"
SEED = 2949
NAME = "You Can Not Drill a Square Hole, He Said"
DESCRIPTION = "I asked him for a square hole and he laughed. He said, a drill goes round, so the hole is round, that is what a drill is. And everybody in the shop laughed. So I went home. And there is a shape, it is like a triangle that has been eating. It is fat on every side. And it is the same width whichever way you hold it, so it can roll, you can put a book on three of them and push it and the book does not go up and down. And if you turn one in a square, it touches all of the sides, all of the time, and it goes right round, and it goes nearly in the corners. So I took it to him. He did not say anything. He went and got his glasses."
SUBJECT = "The Reuleaux triangle, a curve of constant width turning inside a square, the Watts square hole drill bit, rollers that are not round"
ORIGIN = {
    "maker": "somebody who went home and thought about it",
    "today": "it has gone in as far as the handle, and there are some curly bits",
    "needs": "him to come and look, with his glasses on",
}
WOOD, BOOK, DRILL = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)

WIDE = 1210.0                                                                # it is this wide, whichever way you hold it


def fat_triangle(turn, wide, n=16):
    """The shape. Three arcs, and each one has its middle on the corner across from it. Gives (place, way out) all round."""
    r = wide / math.sqrt(3)
    corners = [np.array([math.cos(turn + math.tau * k / 3), math.sin(turn + math.tau * k / 3)]) * r for k in range(3)]
    out = []
    for k in range(3):
        c, a, b = corners[k], corners[(k + 1) % 3], corners[(k + 2) % 3]
        ga = math.atan2(*(a - c)[::-1])
        for i in range(n):
            g = ga + math.pi / 3 * (i + 0.5) / n
            o = np.array([math.cos(g), math.sin(g)])
            out.append((c + o * wide, o))
    return out


def seat(turn, wide):
    """Where the middle of it has to be, so that it touches all four sides of the square."""
    p = np.array([q for q, _ in fat_triangle(turn, wide, 40)])
    return -(p.max(0) + p.min(0)) / 2


def build(w):
    for k in range(9):                                                       # the drill, going in. It is nine goes of the same shape
        z = -470.0 + 112 * k
        turn = 0.24 * k + 0.2
        m = seat(turn, WIDE)
        for i, (p, o) in enumerate(fat_triangle(turn, WIDE)):
            q = p + m
            fill(w, np.array([q[0], q[1], z]), X * o[0] + UP * o[1], np.array([-o[1], o[0], 0]) + Z * 0.12, (92, 18, math.pi / 3 * WIDE / 16 * 0.88), DRILL if i % 16 not in (0, 15) else W.BLUE, "drill", 440)
    for k in range(5):                                                       # the wood, and the hole that is in it
        z = -330.0 + 165 * k
        h = WIDE / 2 + 34
        for e in range(4):
            g = math.tau * e / 4
            o, t = np.array([math.cos(g), math.sin(g), 0]), np.array([-math.sin(g), math.cos(g), 0])
            for i in range(-10, 11):
                for m in range(3 if k in (0, 4) else 1):
                    if abs(i) * 62 > h + 62 * m + 20:
                        continue
                    grain = (i * 3 + m * 7 + k) % 10
                    fill(w, o * (h + 62.0 * m) + t * 62.0 * i + Z * z, Z if k in (0, 4) else o, t, (57, 19, 56) if k in (0, 4) else (140, 13, 56), WOOD if grain else W.BLUE, "wood")
    for k in range(13):                                                      # what comes out
        g = k * W.GOLDEN
        a = np.array([330 * math.cos(g), 330 * math.sin(g), -640.0 - 60 * (k % 3)])
        for i in range(11):
            h = 0.62 * i + k
            r = 58 - 3.2 * i
            d = np.array([math.cos(h), math.sin(h), 0.0])
            p = a + d * r + np.array([a[0] * 0.13, a[1] * 0.13, -16.0]) * i * 0.6
            fill(w, p, d, np.array([-math.sin(h), math.cos(h), -0.35]), (30, 8, 33), WOOD if k % 3 else BOOK, "shaving", 470, 1150)
    y = -880.0                                                               # and three to roll on, with a book on top
    for k in range(3):
        c = np.array([-330.0 + 330 * k, y, -430.0])
        for p, o in fat_triangle(0.5 + 0.9 * k, 150, 5):
            hi = np.array([q for q, _ in fat_triangle(0.5 + 0.9 * k, 150, 5)])[:, 1].min()
            for j in range(3):
                fill(w, c + np.array([p[0], p[1] - hi - 75, 62.0 * (j - 1)]), X * o[0] + UP * o[1], Z, (28, 13, 56), DRILL, "roller")
    for i in range(-8, 9):
        for j in range(-2, 3):
            for m, dom in ((0, BOOK), (1, W.BLUE), (2, BOOK)):
                if m == 1 and abs(j) < 2 and abs(i) < 8:
                    continue
                fill(w, np.array([58.0 * i, y + 96 + 27 * m, -430 + 54.0 * j]), UP, X, (49, 15 if m != 1 else 20, 53), dom, "book")
    for i in range(-9, 10):
        for j in range(-4, 5):
            fill(w, np.array([60.0 * i, y - 96, -400 + 60.0 * j]), UP, X, (56, 15, 56), BOOK if (i + j) % 2 else WOOD, "bench")
    for k, x in enumerate((-760, -640, 700)):                                # they are not laughing now
        c = np.array([float(x), -560 - 30 * k % 40, -520.0 + 60 * (k == 1)])
        man(w, c, UP, np.array([-c[0] * 0.6, 0, 500.0]), BOOK, 1.1, ((0.2, 0.0), (0.7, 1.0 if k == 2 else 0.1)), part="man")
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                fill(w, c + np.array([50.0 * i, -16, 50.0 * j]), UP, X, (46, 14, 46), WOOD, "step")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "roller", "book", "shaving", "drill", "wood", "step", "bench")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-160, 60, -1160], [0, -20, 0], 112),
    "in": eye([-560, 420, -920], [80, -40, 0], 96),
    "book": eye([-420, -640, -960], [60, -820, -420], 88),
    "behind": eye([520, 380, 980], [-60, -40, 0], 104),
}
PARTS = {"nucleus": "Auger", "membrane": "Stillgoinground", "cytoplasm": ("Shaving", "even"), "sky": "Foothills"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Acacia", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 3), ("Ant", "Mass", 3), ("Moth", "Space", 3), ("Butterfly", "Time", 3))]
HIVES = []
