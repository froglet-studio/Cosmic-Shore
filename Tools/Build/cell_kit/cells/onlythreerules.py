"""A workshop in a sea cave, with a boy in it who is trying on some wings."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, turned

KEY = "onlythreerules"
SEED = 2069
NAME = "There Were Only Three Things to Remember"
DESCRIPTION = "His father made them. He is a very careful man. There is a drawing on the wall, and a pot of wax, and a goose who has been extremely generous. There were only three things to remember. He said not to go too low, because of the spray. He said to follow him, and not to show off. And there was one more, and he said it twice, and he held up one finger while he said it. The core is the boy. He was listening. He was listening all the way through, and then a bird went by the cave with the light coming through it, and it did a sort of a turn. So he has got two of them. He has nodded. He has said yes, dad. It is a beautiful morning, not a cloud, and it is getting quite warm. He is sure that it will come back to him."
ORIGIN = {
    "maker": "feathers, wax, and good advice",
    "today": "the one that you missed is always the one that mattered",
    "needs": "a boy with enormous wings spread out on both sides, a father with one finger up, a goose with not much on, and the sun in the way out",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


def person(w, c, look, team, other, k):
    """Somebody with a face. Returns a way to place things on them, and the head."""
    p, f, u, s = loose(c, UP, look)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    turned(w, q(0, -96), UP, [(0, 46 * k), (60 * k, 36 * k), (100 * k, 34 * k), (122 * k, 14 * k)], lambda t, a: team, course=32, pane=34, thick=10)
    h = q(4, 58)
    ball(w, h, 32 * k, UP, other, 22, 10)
    for e in (-1, 1):
        w.plate(h + f * 32 * k + s * 12 * k * e + u * 5 * k, f, UP, (12 * k, 9, 15 * k), RUBY if other != RUBY else JADE)
    w.plate(h + f * 32 * k - u * 13 * k, f, s, (7 * k, 9, 20 * k), RUBY if other != RUBY else JADE)
    return q, f, u, s, h


def boy(w):
    """He was listening all the way through."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, W.unit(FACE + s * 0.0), UP, 0.29 * e, 0.10, ((22, JADE, 42), (60, W.BLUE, 32), (84, RUBY, 18)))
        limb(w, [dirn(0.13 * e, 0.42) * 490, dirn(0.30 * e, 0.48) * 496, dirn(0.47 * e, 0.40) * 488], 14, RUBY, 38)
        w.ring(s * 474 * e - UP * 20, s * e, 48, 26, 30, 11, GOLD, fill=0.94)
    arc(w, FACE, UP, [(-0.22, -0.26), (0, -0.35), (0.22, -0.26)], 24, 22, RUBY)
    turned(w, dirn(0, -0.08) * 442, dirn(0, -0.08), [(0, 38), (36, 34), (66, 24), (74, 7)], lambda t, q: GOLD, course=26, pane=28, thick=11)
    w.part = "hair"
    for i, d in enumerate(W.fibonacci(230)):
        if d[1] < 0.60 - 0.75 * max(0.0, -d @ FACE) or d @ FACE > 0.55:
            continue
        t = W.unit(np.cross(d, UP) + 0.5 * d + 0.3 * np.array([math.sin(i), 0, math.cos(i)]))
        limb(w, [d * 470, d * 505 + t * 26, d * 500 + t * 66], 21, RUBY, 32, lambda q: 1.2 - 0.7 * q)


def wings(w):
    """There is a goose who has been extremely generous."""
    f, s = FACE, np.cross(UP, FACE)
    for e in (-1, 1):
        w.part = "wing"
        root = s * e * 470 - UP * 150 - f * 40
        elbow = s * e * 700 + UP * 300 - f * 10
        tip = s * e * 1010 + UP * 210 + f * 40
        bone = W.resample([root, (root + elbow) / 2 + s * e * 20 + UP * 10, elbow, (elbow + tip) / 2 + UP * 40, tip], 30)
        limb(w, [root, elbow, tip], 17, GOLD, 40)
        m = len(bone)
        for row, (size, team, back) in enumerate(((0.36, RUBY, 20), (0.66, JADE, 6), (1.0, GOLD, -10))):
            for i in range(0, m, 1 if row else 1):
                if row and i % 2 == row % 2:
                    continue
                t = i / (m - 1)
                d = W.unit(s * e * (0.05 + 1.05 * t ** 1.4) - UP * (1.0 - 0.45 * t))
                long = size * (300 + 190 * math.sin(math.pi * min(1, 0.25 + 0.75 * t)))
                n = W.unit(f + s * e * 0.10)
                for j in range(3):
                    c = bone[i] + d * long * (j + 0.5) / 3 + f * back
                    if np.linalg.norm(c) < 1090:
                        w.plate(c, n, d, (30 - 5 * (j == 2), 9, long / 3 * 0.96), team if j < 2 or row < 2 else RUBY)
        w.part = "strap"
        for i in range(4):
            limb(w, [s * e * (440 + 6 * i) - UP * (60 + 40 * i) + f * (70 - 10 * i), root + UP * (40 - 36 * i) + s * e * 14], 8, RUBY, 28)


def workshop(w):
    """He held up one finger while he said it."""
    c = at(-0.50, 2.36) * 850
    w.part = "father"
    q, f, u, s, h = person(w, c, W.unit(-c + UP * c[1] + Z * 420), JADE, GOLD, 1.45)
    for i in range(7):
        x = (i - 3) * 0.30
        d = W.unit(f * math.cos(x) + s * math.sin(x) - u * 0.55)
        limb(w, [h + d * 44, h + d * 58 - u * 40, h + d * 50 - u * (84 - 9 * abs(i - 3))], 11, W.BLUE, 26)
    limb(w, [q(0, 14, 32), q(20, 40, 60), q(30, 92, 62)], 14, JADE, 28)
    limb(w, [q(30, 98, 62), q(30, 146, 60)], 9, GOLD, 24)
    limb(w, [q(0, 14, -32), q(26, -24, -46), q(50, -14, -30)], 14, JADE, 28)
    w.part = "goose"
    c = at(-0.52, 0.80) * 850
    p, f, u, s = loose(c, UP, W.unit(-c + UP * c[1] + Z * 480))
    ball(w, p(-10, -30), 70, UP, GOLD, 32, 11, tall=0.9)
    limb(w, [p(38, 8), p(66, 70), p(52, 130), p(66, 166)], 21, W.BLUE, 28)
    h = p(74, 182)
    ball(w, h, 32, UP, W.BLUE, 20, 9)
    limb(w, [h + f * 26, h + f * 72 - u * 8], 15, RUBY, 20, lambda t: 1.2 - 0.5 * t)
    for e in (-1, 1):
        w.plate(h + W.unit(f + s * 0.8 * e + u * 0.2) * 32, W.unit(f + s * 0.8 * e), UP, (10, 8, 10), RUBY)
        limb(w, [p(-10, -90, 26 * e), p(-6, -140, 28 * e)], 9, RUBY, 24)
        w.plate(p(12, -146, 30 * e), UP, f, (40, 10, 48), RUBY)
        for i in range(3):                                      # not much on
            w.plate(p(-20 - 24 * i, -20 + 9 * i, 72 * e), W.unit(s * e), W.unit(u - f * 0.4), (11, 7, 40), W.BLUE)
    for i in range(18):
        g = i * 2.39996
        r = 90 + 14 * i
        q0 = c + X * r * math.cos(g) * 0.7 + UP * (40 + 21 * i) + Z * r * math.sin(g) * 0.5
        o = W.unit(np.array([math.cos(i * 1.3), 0.4, math.sin(i * 1.3)]))
        if 520 < np.linalg.norm(q0) < 1060:
            w.plate(q0, W.tangent_pair(o)[0], o, (15, 6, 52), W.BLUE if i % 3 else GOLD)
    w.part = "wax"
    c = at(-0.92, 1.57) * 850
    turned(w, c, UP, [(0, 62), (20, 74), (84, 70), (92, 80)], lambda t, a: RUBY, course=26, pane=32, thick=10)
    turned(w, c + UP * 74, UP, [(0, 60), (4, 10)], lambda t, a: GOLD, course=28, pane=28, thick=8)
    for i in range(7):
        g = math.tau * i / 7
        limb(w, [c + (X * math.cos(g) + Z * math.sin(g)) * 62 - UP * 48, c + (X * math.cos(g) + Z * math.sin(g)) * 34 - UP * 10], 12, GOLD, 24, lambda t: 1.2 - 0.8 * t)
    w.part = "sun"                                              # it is getting quite warm
    d = at(0.66, 2.36)
    c = d * 1050
    n = -d
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    for r, wide in ((26, 52), (78, 50), (126, 44)):
        many = max(6, int(math.tau * r / 46))
        for i in range(many):
            g = math.tau * i / many
            o = x * math.cos(g) + y * math.sin(g)
            w.plate(c + o * r, n, o, (math.tau * r / many * 0.94, 16, wide), GOLD)
    for i in range(12):
        g = math.tau * i / 12
        o = x * math.cos(g) + y * math.sin(g)
        for j in range(3 if i % 2 else 2):
            w.plate(c + o * (186 + 42 * j), n, o, (26 - 7 * j, 14, 38), GOLD if i % 2 else RUBY)


def build(w):
    boy(w)
    wings(w)
    workshop(w)
    rock(w, lambda d: d @ at(0.66, 2.36) > 0.962, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.2 else JADE if d[1] < 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.55, -1.20)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hair", "wing", "strap", "father", "goose", "wax", "sun", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "father": eye(Z * 940 + UP * 60 - X * 60, at(-0.44, 2.36) * 850, UP, 84),
    "wing": eye(X * 560 + Z * 760 - UP * 60, X * 800 + UP * 120, UP, 92),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Plumage", "cytoplasm": ("Workbench", "streams"), "sky": "Lookout"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Gull", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Albatross", "element": "Charge", "count": 3},
    {"species": "Kestrel", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
