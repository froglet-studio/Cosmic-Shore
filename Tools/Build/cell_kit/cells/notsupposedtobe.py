"""The bottom of a very deep, very cold lake, where somebody has made a garden with a fence round it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, hull, line

KEY = "notsupposedtobe"
SEED = 3467
NAME = "Nobody Has Moved the Gnomes"
DESCRIPTION = "It is a serious lake. It is the deepest one there is, and it is black, and it is cold all year. You need to do a course. You go down the wall with a rope, and at the bottom, when you cannot see the top any more and you are thinking about your mum, there is a small white fence. There is a gate. Inside it there are gnomes. One is fishing. One has got a wheelbarrow, and one is sitting on a toadstool having a rest. Nobody will say who began it. The police sent some divers down and they took them all away, for safety. By the next Sunday there were more. Some of them had brought a pond. The core has got a red hat on, and it is not saying anything. Go round quietly. Somebody has cut the grass, and there is not any grass. The one with the lantern was over on the left last time, you are nearly sure of it."
ORIGIN = {
    "maker": "a very deep hole left by the ice, and some divers with a sense of humour",
    "today": "people will put a garden absolutely anywhere",
    "needs": "a ring of white fence with a gate far down in the dark, gnomes with tall bright hats fishing and digging and pushing a barrow, a small pond with a bridge, ropes going up to the light, and divers coming down them",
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

LOW = -520.0


def gnome(w, foot, fwd, k, hat, coat, hands=((0.8, 0.0), (0.8, 0.0))):
    """Nobody will say who began it."""
    p, f, u, s = loose(foot, UP, fwd)
    w.part = "gnome"
    for e in (-1, 1):
        hull(w, p(8 * k, 9 * k, 15 * e * k), f, u, [(-16 * k, 8 * k, 9 * k, 0), (18 * k, 7 * k, 9 * k, 0)], W.BLUE, 18 * k, 8)
    ball(w, p(0, 44 * k), 33 * k, u, coat, 23 * k, 9, tall=1.0)
    ball(w, p(3 * k, 84 * k), 21 * k, u, W.BLUE, 17 * k, 8)
    for j in range(4):
        w.plate(p((23 - 1 * j) * k, (76 - 15 * j) * k), W.unit(f + u * 0.1), s, (17 * k, 9, (38 - 9 * j) * k), W.BLUE)
    w.plate(p(27 * k, 88 * k), f, u, (12 * k, 13, 12 * k), RUBY if hat != RUBY else GOLD)
    w.part = "hat"
    for j in range(5):
        r = (25 - 5 * j) * k
        w.ring(p(-2 * j * k, (102 + 19 * j) * k), W.unit(u - f * 0.1 * j), r, 18 * k, 10, max(6, int(r / 4)), hat, fill=0.93)
    w.part = "gnome"
    for e, (a, b) in zip((-1, 1), hands):
        limb(w, [p(4 * k, 62 * k, 30 * e * k), p((14 + 14 * a) * k, (52 + 14 * b) * k, 34 * e * k), p((40 * a) * k, (56 + 30 * b) * k, 22 * e * k)], 8 * k, coat, 17 * k)
    return p, f, u, s


def garden(w):
    spots = ((-250, 520, 0.5, 1.75, RUBY, JADE), (290, 480, -0.7, 1.75, GOLD, RUBY), (-480, 220, 0.9, 1.9, GOLD, JADE), (520, 180, -0.9, 1.9, RUBY, GOLD),
             (-640, -160, 1.2, 1.9, JADE, RUBY), (650, -200, -1.2, 1.9, JADE, GOLD), (-340, -560, 2.4, 1.9, RUBY, GOLD), (330, -580, -2.4, 1.9, GOLD, JADE))
    for i, (x, z, t, k, hat, coat) in enumerate(spots):
        p, f, u, s = gnome(w, np.array([x, LOW + 14, z + 0.0]), X * math.sin(t) + Z * math.cos(t), k, hat, coat, (((0.9, 0.6), (0.9, 0.6)), ((0.8, -0.3), (0.8, -0.3)))[i % 2])
        w.part = "tool"
        if i % 4 == 0:                                          # one is fishing
            w.rod([p(70, 110, 0), p(150, 190, 0), p(260, 230, 0)], 11, 11, 44, GOLD if coat != GOLD else JADE, normal=s)
            w.rod([p(262, 222, 0), p(262, 60, 0)], 6, 6, 52, W.BLUE, normal=s)
        elif i % 4 == 1:                                        # one has got a wheelbarrow
            for a in range(3):
                w.plate(p(140 + 34 * a, 52, 0), u, f, (76, 13, 31), JADE)
                for e in (-1, 1):
                    w.plate(p(140 + 34 * a, 76, 44 * e), W.unit(s * e - u * 0.3), f, (38, 12, 31), JADE)
            w.ring(p(262, 24, 0), s, 22, 12, 12, 8, GOLD)
            for e in (-1, 1):
                w.rod([p(66, 78, 34 * e), p(126, 56, 34 * e)], 9, 9, 34, GOLD, normal=u)
        elif i % 4 == 2:                                        # the one with the lantern
            w.ring(p(84, 74, 50), u, 17, 38, 9, 7, GOLD, fill=0.85)
            ball(w, p(84, 74, 50), 9, u, RUBY, 9, 6)
        else:
            w.rod([p(74, 0, 40), p(74, 150, 40)], 11, 11, 44, W.BLUE, normal=s)
            w.plate(p(74, -4, 40), f, u, (44, 11, 44), JADE)


def fence(w):
    """There is a small white fence. There is a gate."""
    n = 92
    w.part = "fence"
    for k in range(n):
        f = math.tau * (k + 0.5) / n
        o = X * math.cos(f) + Z * math.sin(f)
        if o @ Z > 0.965:
            continue
        c = o * 850 + UP * LOW
        if W.unit(c + UP * 60) @ Z > 0.86:
            continue
        w.plate(c + UP * 62, o, UP, (30, 11, 106), W.BLUE)
        w.plate(c + UP * 124, o, W.unit(UP + np.cross(UP, o)), (21, 11, 21), JADE)
        for h in (36, 84):
            w.plate(c + UP * h - o * 14, o, np.cross(UP, o), (13, 9, math.tau * 850 / n * 0.92), W.BLUE)


def lake(w):
    w.part = "ground"
    for i in range(14):
        r = 60 + 72 * i
        n = max(5, int(math.tau * r / 80))
        for k in range(n):
            f = math.tau * (k + 0.5 * (i % 2)) / n
            x, z = r * math.cos(f), r * math.sin(f)
            p = np.array([x, LOW, z])
            if np.linalg.norm(p) > 1110 or W.unit(p) @ Z > 0.82:
                continue
            pond = math.hypot(x + 20, (z - 640) * 1.2)
            w.part = "pond" if pond < 150 else "ground"
            w.plate(p, UP, X * math.cos(f) + Z * math.sin(f), (75, 15, 67), JADE if pond < 105 else GOLD if pond < 150 else W.BLUE)
    w.part = "toadstool"
    for x, z, k, team in ((-120, 330, 1.0, RUBY), (140, 300, 0.8, RUBY), (-720, 60, 1.3, GOLD), (740, 40, 1.2, RUBY), (0, -800, 1.4, GOLD)):
        foot = np.array([x, LOW + 12, z + 0.0])
        if np.linalg.norm(foot) < 560:
            continue
        limb(w, [foot, foot + UP * 70 * k], 19 * k, W.BLUE, 28)
        ball(w, foot + UP * 70 * k, 58 * k, UP, lambda o: W.BLUE if math.sin(5 * math.atan2(o[0], o[2])) * math.sin(6 * o[1]) > 0.55 else team, 25 * k, 10, skip=lambda o: o[1] < 0.02, tall=0.8)
    w.part = "wall"
    rows = 30
    for i in range(rows):
        la = -0.42 + 1.50 * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1120 / 92))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            step = (i * 5 + int(6 * math.sin(k * 0.7))) % 7 == 0
            if d @ Z < 0.80:
                w.plate(d * (1130 - (34 if step else 0)), W.unit(d + UP * (0.5 if step else 0)), np.cross(UP, d), (56, 17, 86), RUBY if step and k % 4 == 0 else W.BLUE)


def divers(w):
    """You need to do a course."""
    for x, z, y, coat in ((-420, 420, 330, GOLD), (450, 300, 470, JADE), (-560, -260, 560, RUBY)):
        w.part = "rope"
        w.rod([np.array([x, LOW + 20, z]), np.array([x, min(900.0, math.sqrt(1120 ** 2 - x * x - z * z) - 20), z])], 9, 9, 104, W.BLUE, normal=Z)
        w.part = "diver"
        c = np.array([x + 40.0, y, z])
        p, f, u, s = loose(c, W.unit(UP * 0.4 - X * np.sign(x) * 0.9), W.unit(-UP - X * np.sign(x) * 0.45))
        k = 1.35
        limb(w, [p(-50 * k, 0), p(30 * k, 0)], 20 * k, coat, 22 * k)
        ball(w, p(54 * k, 6 * k), 17 * k, u, GOLD if coat != GOLD else RUBY, 16 * k, 8)
        for e in (-1, 1):
            limb(w, [p(-52 * k, 0, 12 * e * k), p(-104 * k, (10 * e) * k, 16 * e * k)], 9 * k, coat, 22 * k)
            w.plate(p(-134 * k, 14 * e * k, 18 * e * k), W.unit(u + f * 0.3 * e), f, (26 * k, 9, 48 * k), JADE if coat != JADE else GOLD)
            limb(w, [p(18 * k, -8 * k, 20 * e * k), p(66 * k, -26 * k, 26 * e * k), p(100 * k, -34 * k, 14 * e * k)], 7 * k, coat, 20 * k)
        w.part = "bubble"
        for i in range(5):
            r = (9 + 3 * i) * k
            w.ring(c + UP * (90 + 60 * i) + X * 18 * math.sin(i * 2), W.unit(Z + X * 0.3), r, 9, 9, max(6, int(r / 3)), W.BLUE, face="axis")
    w.part = "light"
    for r, team in ((90, GOLD), (170, JADE), (250, W.BLUE)):
        w.ring(UP * 1060, UP, r, 34, 12, int(r / 9), team, face="axis", fill=0.84)


def build(w):
    garden(w)
    w.part = "red hat"
    for j in range(5):
        r = 330 - 66 * j
        w.ring(UP * (372 + 74 * j) - Z * 10 * j, UP, r, 72, 16, max(9, int(r / 11)), RUBY, fill=0.93)
    divers(w)
    fence(w)
    lake(w)
    w.part = "eyes"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.28 * e, 0.16, ((22, RUBY, 42), (58, W.BLUE, 32), (84, GOLD, 22)))
    w.part = "beard"
    for i in range(4):
        for x in range(-3 + i, 4 - i):
            c, o = spot(FACE, 0.155 * x, -0.26 - 0.16 * i, 470)
            w.plate(c, o, UP, (62, 22, 70), JADE)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] < -0.55 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hat", "gnome", "red hat", "eyes", "beard", "tool", "diver", "fence")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Bigjelly", "cytoplasm": ("Croaking", "streams"), "sky": "Silentrunning"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Koi", "element": "Mass", "count": 2},
    {"species": "Eel", "element": "Time", "count": 3},
    {"species": "Crayfish", "element": "Charge", "count": 4},
    {"species": "Otter", "element": "Space", "count": 3},
    {"species": "Salamander", "element": "Mass", "count": 3},
]
HIVES = []
