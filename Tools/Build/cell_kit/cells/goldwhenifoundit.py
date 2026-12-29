"""A little wet cave under some roots, where everything shines."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "goldwhenifoundit"
SEED = 4127
NAME = "It Was Gold When I Found It"
DESCRIPTION = "You look in at the hole, and it is gold. It is all gold, right to the back, and it is looking at you. So you go in, and fill up a sack, and you run all the way home and tip it out on the kitchen table, and it is mud. It is always mud. There is a man here on his ninth sack. It is a moss. It lives where there is hardly any light at all, so it has made itself into ten thousand little glass beads, and each one catches the one bit of light that there is and has a look at it, and sends it straight back to where it came from. So it only shines at whoever is standing in the door. The core is the goblin. He gets the blame. There have been letters. He has explained about the beads to every one of them, with a diagram, and they say yes, yes, and hold open the sack."
ORIGIN = {
    "maker": "a dark hole, some moss and somebody greedy",
    "today": "if you take it home then it is mud",
    "needs": "a small deep cave under tree roots, every wall covered in shining rosettes of moss made of round beads, little feathery fronds standing up between them, roots coming down through the roof, sacks tipped over with mud coming out, a man with a sack and a lantern, snails, toadstools, a row of furious letters pinned on a string, a diagram, and a goblin with very big ears who has had enough",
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


def goblin(w):
    """He gets the blame."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.27 * e, 0.10, [(16, RUBY, 30), (47, W.BLUE, 28), (78, GOLD, 25)], lid=0.42, colour=JADE)
        w.part = "brow"
        arc(w, FACE, UP, [(0.10 * e, 0.27), (0.25 * e, 0.40), (0.42 * e, 0.38)], 34, 24, RUBY, lift=496)
        w.part = "ear"                                               # with very big ears
        d = W.unit(s * e + UP * 0.22 + FACE * 0.18)
        tip = W.unit(s * e + UP * 0.72) * 930
        for q in range(3):
            a = d * 480 + UP * (62 - 74 * q)
            w.rod([a, a * 0.55 + tip * 0.45 + UP * (26 - 40 * q), tip - UP * 16 * q], 62, 20, 60, JADE if q != 1 else GOLD, normal=FACE, taper=lambda t: 1.15 - 0.85 * t)
    w.part = "nose"
    p, n = spot(FACE, 0.0, -0.10, 490)
    for q, big in enumerate((44, 36, 25)):
        w.ring(p + n * (16 + 34 * q) - UP * 14 * q, W.unit(n - UP * 0.4), big, 36, 22, max(7, int(big / 4)), JADE)
    arc(w, FACE, UP, [(-0.26, -0.40), (-0.13, -0.33), (0.0, -0.31), (0.13, -0.33), (0.26, -0.40)], 26, 20, RUBY, lift=490)
    w.part = "hair"
    for k in range(9):
        d = W.unit(UP + s * 0.10 * (k - 4) + FACE * 0.12 * (k % 2))
        w.rod([d * 488, d * 556 + s * 9 * (k - 4), d * 612 + s * 22 * (k - 4)], 22, 14, 42, RUBY, normal=FACE, taper=lambda t: 1.2 - 0.8 * t)


def moss(w):
    """Ten thousand little glass beads."""
    r = np.random.default_rng(23)
    got = []
    for i in range(900):
        d = W.unit(r.normal(0, 1, 3))
        if d @ Z > 0.76 or d[1] < -0.62:
            continue
        if all(d @ q < math.cos(0.245) for q in got):
            got.append(d)
    for i, d in enumerate(got):
        p, n = d * 1100, -d
        s = W.unit(np.cross(UP, d))
        v = np.cross(d, s)
        t = (GOLD, GOLD, JADE, GOLD, JADE)[i % 5]
        w.part = "bead"
        w.plate(p + n * 26, n, s, (36, 30, 36), RUBY if t == JADE else JADE)
        for j, (R, m) in enumerate(((49, 7), (94, 13))):
            for k in range(m):
                g = math.tau * (k + 0.5 * j) / m + 0.4 * i
                e = s * math.cos(g) + v * math.sin(g)
                size = 35 - 5 * j + 5 * math.sin(3 * g + i)
                w.plate(p + e * R + n * (18 - 9 * j), W.unit(n + e * 0.42 * (j + 0.5)), e, (size, 24, size), t)
        if i % 3 == 0:                                               # little feathery fronds
            w.part = "frond"
            for e_ in (0, 2.1, 4.2):
                g = 0.7 * i + e_
                e = s * math.cos(g) + v * math.sin(g)
                q0 = p + e * 58
                pts = [q0 + n * 34 * q + e * 3.4 * q * q for q in range(6)]
                w.rod(pts, 9, 9, 36, JADE if t == GOLD else GOLD, normal=e)
                c = np.cross(n, e)
                for q in range(1, 6):
                    for h in (-1, 1):
                        w.plate(pts[q] + c * h * (27 - 2.6 * q), e, W.unit(c * h + n * 0.5), (13, 7, 42 - 5 * q), JADE if t == GOLD else GOLD)


def roots(w):
    r = np.random.default_rng(6)
    w.part = "root"
    for i in range(15):
        a = 2.4 * i
        m = 300 + 660 * math.sqrt(i / 15)
        o = np.array([m * math.cos(a), 0, m * math.sin(a)])
        top = math.sqrt(1120 ** 2 - m * m)
        L = r.uniform(300, 620)
        pts = [o + UP * (top - L * t) + X * 60 * math.sin(4 * t + i) + Z * 60 * math.cos(5 * t + 2 * i) for t in np.linspace(0, 1, 11)]
        pts = [q for q in pts if np.linalg.norm(q) > 590 and W.unit(q) @ Z < 0.72]
        if len(pts) > 3:
            w.rod(pts, 48, 42, 58, RUBY, normal=W.unit(o), taper=lambda t: 1.25 - 0.95 * t)
            for q in (len(pts) // 3, 2 * len(pts) // 3):
                b = pts[q]
                e = W.unit(np.cross(UP, o)) * (1 if (i + q) % 2 else -1)
                w.rod([b, b + e * 60 - UP * 34, b + e * 96 - UP * 104], 18, 18, 42, RUBY, normal=W.unit(o), taper=lambda t: 1.2 - 0.8 * t)


def person_and_sacks(w):
    G = -500.0
    r = np.random.default_rng(11)
    c = np.array([-470.0, G, 640.0])
    person(w, c, UP, W.unit(np.array([0.5, 0, -0.5])), JADE, k=2.6, arms=((0.8, 0.9), (0.9, -0.2)))
    w.part = "lantern"
    q = c + np.array([110.0, 150.0, 30.0])
    for j in range(3):
        w.ring(q + UP * 24 * (j - 1), UP, 23 - 5 * abs(j - 1), 22, 13, 9, GOLD)
    for i in range(9):
        a = 0.62 + 0.70 * i
        b = np.array([820 * math.cos(a), G + 30, 820 * math.sin(a)])
        if W.unit(b) @ Z > 0.86:
            continue
        f = W.unit(np.array([math.cos(a + 2.2), 0, math.sin(a + 2.2)]))
        w.part = "sack"
        for j, big in enumerate((34, 56, 62, 52, 60)):
            w.ring(b + f * (42 * j - 90) + UP * 22, f, big, 39, 15, max(8, int(math.tau * big / 34)), GOLD if j != 3 else RUBY)
        w.part = "mud"                                               # it is always mud
        for j in range(16):
            m = f * r.uniform(120, 270) + np.cross(UP, f) * r.normal(0, 46)
            w.plate(b + m - UP * r.uniform(6, 26), W.unit(UP + r.normal(0, 0.3, 3)), f, (r.uniform(26, 50), 20, r.uniform(26, 50)), W.BLUE)
    w.part = "letter"                                                # there have been letters
    for k in range(13):
        t = k / 12
        a = 3.75 + 1.95 * t
        o = np.array([math.cos(a), 0, math.sin(a)])
        q = o * 900 + UP * (190 - 90 * math.sin(math.pi * t))
        w.plate(q, W.unit(-o + X * 0.2 * math.sin(3 * k)), UP, (66, 8, 88), W.BLUE if k % 3 else RUBY)
        for y in (-22, 0, 22):
            w.plate(q - o * 10 + UP * y, -o, np.cross(UP, o), (7, 8, 46), GOLD)
    d = W.unit(np.array([0.74, 0.02, 0.36]))                         # with a diagram
    p, n = d * 960, -d
    s = W.unit(np.cross(UP, d))
    w.part = "diagram"
    for x in (-1, 0, 1):
        w.plate(p + s * 66 * x, n, UP, (62, 13, 190), W.BLUE)
    w.ring(p + n * 18 + s * 32, n, 44, 13, 11, 14, JADE)
    for y in (-26, 0, 26):
        w.rod([p + n * 19 - s * 92 + UP * y, p + n * 19 + s * 12 + UP * y], 9, 9, 34, GOLD, normal=n)
    for i in range(12):
        a = 0.9 + 0.52 * i
        q = np.array([960 * math.cos(a), G + 6, 960 * math.sin(a)])
        if W.unit(q) @ Z > 0.80 or np.linalg.norm(q) > 1110:
            continue
        w.part = "toadstool"
        w.rod([q, q + UP * (90 + 22 * (i % 3))], 21, 21, 40, W.BLUE, normal=Z)
        for j, (R, y) in enumerate(((54, 0), (31, 21))):
            for k in range(9 - 4 * j):
                g = math.tau * k / (9 - 4 * j)
                e = X * math.cos(g) + Z * math.sin(g)
                w.plate(q + UP * (102 + 22 * (i % 3) + y) + e * R, W.unit(UP + e * 0.7), np.cross(UP, e), (42, 16, 37), RUBY if i % 2 else JADE)
    w.part = "ground"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            q = np.array([ix * 88.0 + (iz % 2) * 44, G - 26 + 11 * math.sin(1.1 * ix + 0.4 * iz), iz * 88.0])
            if np.linalg.norm(q) < 1108:
                w.plate(q, UP, X, (82, 20, 82), W.BLUE)


def build(w):
    goblin(w)
    person_and_sacks(w)
    roots(w)
    moss(w)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1150, tall=92, wide=126)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "brow", "nose", "face", "ear", "hair", "bead", "frond", "root", "lantern", "sack", "letter", "diagram", "toadstool", "mud")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bismuth", "membrane": "Cilia", "cytoplasm": ("Spore", "even"), "sky": "Tissue"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Firefly", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
