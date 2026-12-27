"""A flooded cave where the stone grows in the shape of bells."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "neverrungthem"
SEED = 4261
NAME = "Nobody Has Ever Rung Them"
DESCRIPTION = "It is a hole in a jungle, with some leaves on it, and you can go down through the leaves. The top half is clear, and warm, and there is a bit of sun. Then there is a cloud. It is lying in the water, quite flat, like a floor, and under it there is no light and nothing to breathe, and it smells of matches. And just above the cloud, where it is nearly too dark to see, the bells grow. They hang from the roof, and off the walls, and all down a tree that fell in once. They are as big as a cow, some of them. They are hollow, and they all open downwards, and nobody knows what they are for. There is no such thing as a bell that has never been rung. That is what the core thinks. It is hanging in the largest one, exactly where the clapper goes. It has been working up to it for about five thousand years."
ORIGIN = {
    "maker": "some still water, a cloud and no light at all",
    "today": "if it grows down and it is hollow then it must be a bell",
    "needs": "the inside of a drowned cave like a bottle, a round hole high up with green light and leaves and roots coming in, dozens of hollow stone bells in clusters from the size of a cup to the size of a cow, all flared and all opening downwards, a fallen tree hung all over with bells, a flat white cloud across the water low down with a heap of old leaves and the bones of a giant sloth sticking up through it, two divers with lamps and strings of bubbles, and in the middle the largest bell of all with a round clapper",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def bell(w, top, big, long, a, b, n=None, lean=UP):
    """Hollow, flared, and opening downwards; no two quite round."""
    m = max(3, int(long / 40))
    for q in range(m):
        t = (q + 0.5) / m
        R = big * (0.20 + 0.42 * t + 0.38 * t ** 4)
        c = top - lean * long * t
        k = n or max(6, int(math.tau * R / 34))
        w.ring(c, lean, R, long / m * 0.94, 11 + 0.05 * big, k, b if q in (m - 1, m - 3) else a)


def great(w):
    """The largest one, and the core is where the clapper goes."""
    w.part = "great"
    for q in range(13):
        y = 640 - 52 * q
        t = q / 12
        R = 250 + 330 * t ** 0.62 + 70 * max(0, t - 0.75) / 0.25
        if y > 0 and math.hypot(R, y) < 560:
            R = math.sqrt(570 ** 2 - y * y)
        n = int(math.tau * R / 66)
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            d = on_(a, 0, 1)
            if d @ Z > 0.42 and q > 1:                               # one side of it never closed
                continue
            w.plate(on_(a, y, R), W.unit(d + UP * (0.7 - 0.9 * t)), np.cross(UP, d), (50, 26, math.tau * R / n * 0.92), GOLD if q in (3, 10, 12) else RUBY if q == 11 else JADE if q % 2 or (k + q) % 4 == 0 else W.BLUE)
    for e in (-1, 1):                                                # the two edges of the opening
        pts = []
        for q in range(2, 13):
            y, t = 640 - 52 * q, q / 12
            R = max(250 + 330 * t ** 0.62 + 70 * max(0, t - 0.75) / 0.25, math.sqrt(max(0, 570 ** 2 - y * y)))
            a = math.pi / 2 + e * 1.10
            pts.append(on_(a, y, R + 6))
        w.rod(pts, 46, 40, 56, GOLD, normal=lambda q: W.unit(q * np.array([1, 0, 1])))
    w.part = "clapper"
    for la, t in ((-0.16, RUBY), (0.0, GOLD), (0.16, RUBY)):
        n = 40
        for k in range(n):
            d = at(la, math.tau * k / n)
            w.plate(d * 495, d, np.cross(UP, d), (70, 18, 72), t)
    for q in range(5):
        w.ring(-UP * (505 + 34 * q), UP, 78 - 9 * q, 32, 28, 13 - q, GOLD if q % 2 else RUBY)
    w.rod([UP * 500, UP * 600, UP * 700], 40, 40, 48, GOLD, normal=Z)


def bells(w):
    r = np.random.default_rng(21)
    w.part = "bell"
    done = []
    for i in range(130):
        la = r.uniform(0.02, 1.22)
        a = 2.39996 * i
        d = at(la, a)
        big = (120, 60, 84, 46, 104, 54)[i % 6] * r.uniform(0.85, 1.15)
        long = big * r.uniform(1.25, 1.75)
        top = d * 1070 - UP * 6
        c = top - UP * long / 2 - np.array([d[0], 0, d[2]]) * (big * 0.8)
        if W.unit(c) @ Z > 0.74 or np.linalg.norm(c) < 730 or any(np.linalg.norm(c - q) < 0.86 * (big + s) for q, s in done):
            continue
        done.append((c, big))
        w.part = "bell"
        bell(w, c + UP * long / 2, big, long, (JADE, W.BLUE, GOLD, W.BLUE, RUBY)[i % 5], (GOLD, JADE, RUBY, GOLD, GOLD)[i % 5])
        w.part = "stem"
        q = c + UP * long / 2
        w.rod([q - UP * 6, q + UP * 40, top + d * 22], big * 0.34, big * 0.34, 50, W.BLUE, normal=X)


CLOUD = -330.0


def below(w):
    """Then there is a cloud, lying in the water, quite flat."""
    w.part = "cloud"
    R = 420
    while R < 1010:
        n = int(math.tau * R / 92)
        for k in range(n):
            a = math.tau * (k + 0.5 * ((R // 56) % 2)) / n
            q = on_(a, CLOUD + 12 * math.sin(5 * a + 0.02 * R), R)
            hole = math.sin(3 * a + 0.011 * R) + math.sin(0.017 * R - 2 * a) > 1.05
            if np.linalg.norm(q) > 585 and not hole and np.linalg.norm(q - TREE[0]) > 90:
                w.plate(q, UP, np.cross(UP, on_(a, 0, 1)), (48, 10, 82), W.BLUE if (k + R // 56) % 6 else JADE)
        R += 56
    w.part = "leaf"                                                  # a heap of old leaves
    for i in range(210):
        a, m = 2.39996 * i, 34 * math.sqrt(i)
        y = -720 - 0.42 * m
        w.plate(on_(a, y, m), W.unit(on_(a + 1.0 * math.sin(7.0 * i), 1.3, 0.8)), on_(2.1 * i, 0.15, 1), (31, 7, 58), (GOLD, RUBY, GOLD, JADE)[i % 4])
    w.part = "bone"                                                  # a giant sloth
    spine = [on_(a, -640 + 150 * math.sin(math.pi * t), 640) for t, a in zip(np.linspace(0, 1, 15), np.linspace(3.6, 5.3, 15))]
    for i, c in enumerate(spine):
        f = W.unit(spine[min(14, i + 1)] - spine[max(0, i - 1)])
        o = W.unit(np.array([c[0], 0, c[2]]))
        w.plate(c, W.unit(UP - f * (UP @ f)), f, (38, 38, 40), W.BLUE)
        w.plate(c + UP * 38, o, UP, (15, 13, 36), W.BLUE)
        if 3 < i < 12:
            for e in (-1, 1):
                w.rod([c + o * 20 * e, c + o * 84 * e - UP * 20, c + o * 104 * e - UP * 92, c + o * 66 * e - UP * 150], 16, 13, 44, W.BLUE, normal=f)
    h = spine[0] + UP * 26 - W.unit(spine[1] - spine[0]) * 70
    ball(w, h, 50, UP, W.BLUE, 32, 14, tall=0.9)
    for e in (-1, 1):
        w.ring(h - W.unit(spine[1] - spine[0]) * 40 + UP * 10 + W.unit(np.array([h[0], 0, h[2]])) * 24 * e, W.unit(spine[0] - spine[1]), 13, 11, 13, 7, RUBY)


TREE = (np.array([-640.0, -560.0, 420.0]), np.array([-760.0, 330.0, -330.0]))


def tree(w):
    """A tree that fell in once, hung all over with bells."""
    p, q = TREE
    f = W.unit(q - p)
    side = W.unit(np.cross(f, UP))
    w.part = "trunk"
    pts = [p + (q - p) * t + UP * 60 * math.sin(math.pi * t) for t in np.linspace(0, 1, 14)]
    limb(w, pts, 46, RUBY, 52, taper=lambda t: 1.25 - 0.6 * t)
    for i, t in enumerate((0.25, 0.42, 0.55, 0.68, 0.80, 0.92)):
        b = pts[int(t * 13)]
        e = 1 if i % 2 else -1
        tip = b + side * e * 170 + UP * (60 + 20 * i) + f * 80
        if np.linalg.norm(tip) > 1080 or np.linalg.norm(tip) < 620:
            tip = b + UP * 120 + f * 60
        w.part = "trunk"
        w.rod([b, (b + tip) / 2 + UP * 16, tip], 34, 34, 56, RUBY, normal=f, taper=lambda t: 1.1 - 0.6 * t)
        w.part = "treebell"
        for x, big in ((0.5, 40), (0.98, 30)):
            bell(w, b + (tip - b) * x - UP * 14, big, big * 1.7, GOLD if i % 2 else JADE, RUBY)
    for i, t in enumerate(np.linspace(0.12, 0.9, 7)):
        w.part = "treebell"
        bell(w, pts[int(t * 13)] - UP * 56, 52 - 3 * i, 84, (GOLD, JADE)[i % 2], RUBY)


def above(w):
    c = at(1.16, 4.6)                                                # you can go down through the leaves
    w.part = "mouth"
    for big, back, t in ((250, 0, JADE), (205, 8, W.BLUE), (165, 16, GOLD), (120, 24, GOLD)):
        w.ring(c * (1062 + back), c, big, 14, 42, int(math.tau * big / 58), t)
    w.part = "vine"
    t1, t2 = W.tangent_pair(c)
    for k in range(14):
        g = math.tau * k / 14
        p = c * 1040 + (t1 * math.cos(g) + t2 * math.sin(g)) * 275
        L = 170 + 90 * math.sin(3.3 * k)
        if np.linalg.norm(p - UP * L) > 660:
            w.rod([p, p - UP * L * 0.5 + X * 18 * math.sin(k), p - UP * L], 13, 13, 54, JADE, normal=Z)
            for q in range(4):
                e = 1 if q % 2 else -1
                w.plate(p - UP * L * (0.2 + 0.2 * q) + X * 24 * e, W.unit(Z + X * 0.3 * e), W.unit(X * e - UP * 0.5), (21, 6, 38), JADE)
    for i, (la, lo, t) in enumerate(((-0.10, 0.96, GOLD), (0.02, 2.24, RUBY))):
        d = at(la, lo)
        b = d * 830
        f = W.unit(np.cross(UP, d) * (1 if i else -1) + UP * 0.12)
        s = np.cross(UP, f)
        w.part = "diver"
        limb(w, [b - f * 60, b, b + f * 44], 32, t, 27)
        ball(w, b + f * 78 + UP * 6, 29, UP, JADE, 19, 9)
        w.rod([b - f * 50 + UP * 40, b + f * 40 + UP * 44], 38, 34, 44, W.BLUE, normal=UP)
        for e in (-1, 1):
            limb(w, [b - f * 60 + s * 17 * e, b - f * 124 + s * 22 * e - UP * 16, b - f * 176 + s * 22 * e + UP * 14], 14, t, 26)
            w.plate(b - f * 216 + s * 24 * e + UP * 24, W.unit(UP + f * 0.3), f, (40, 7, 72), JADE)
        limb(w, [b + f * 30 + s * 30, b + f * 90 + s * 40 - UP * 16, b + f * 128 + s * 24], 11, t, 23)
        w.part = "lamp"
        for q in range(5):
            w.ring(b + f * (156 + 50 * q) + s * 24, f, 13 + 13 * q, 11, 9, 8 + 3 * q, GOLD)
        w.part = "bubble"
        for q in range(8):
            p = b + f * (84 - 5 * q) + UP * (62 + 42 * q) + s * 14 * math.sin(2.0 * q)
            w.ring(p, W.unit(-p), 11 + 2.2 * q, 9, 8, 8, W.BLUE)


def build(w):
    great(w)
    tree(w)
    bells(w)
    above(w)
    below(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1154, tall=100, wide=136, hole=lambda d: d @ at(1.16, 4.6) > 0.98)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "great", "clapper", "bell", "stem", "treebell", "trunk", "cloud", "leaf", "bone", "mouth", "vine", "diver", "lamp", "bubble")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Carillon", "cytoplasm": ("Ringing", "streams"), "sky": "River"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Olm", "element": "Time", "count": 3},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Tadpole", "element": "Space", "count": 4},
]
HIVES = []
