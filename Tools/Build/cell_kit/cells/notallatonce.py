"""A monastery that was hung on the wall of a cliff, half way up, on some rather thin sticks."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, line, Big

KEY = "notallatonce"
SEED = 3181
NAME = "Do Not All Come at Once"
DESCRIPTION = "It is out of the rain there. That was the reason. The rock sticks out over the top, and the river goes along the bottom, and neither of them can get at it. So they cut holes in the cliff, and knocked beams into the holes, and built it on the ends of the beams, forty rooms, with red doors and little curly roofs. Then people came to see it, and would not go in. They said, what is holding that up? You could see their point. So the monks put some sticks under it. They go all the way down to a ledge. You can wobble them with a finger. They do not do anything. But everybody felt a great deal better, and up they came. It has been there for fifteen hundred years. There is a new monk, and he has been told about the sticks, and he has been told not to say."
ORIGIN = {
    "maker": "a cliff, some holes in it, and somebody who did not want to get wet",
    "today": "sometimes the thing that holds us up is not the thing that we are looking at",
    "needs": "small halls with curling roofs stuck to the cliff at every height, all the way round, on long thin red sticks, with plank walks and stairs from one to another and monks going along them",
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

HALLS = []
for la, n, off in ((-0.10, 11, 0.24), (0.36, 9, 0.5), (0.80, 5, 0.1)):
    for k in range(n):
        d = at(la + 0.05 * math.sin(5 * k), math.tau * (k + off) / n)
        if d @ Z < 0.62:
            HALLS.append((d, k, n, la))


def curl(w, c, out, side, wide, deep, team):
    """Little curly roofs."""
    w.part = "roof"
    for e in (-1, 1):
        for j in range(4):
            t = (j + 0.5) / 4
            y = 58 * (1 - t) ** 1.7
            slope = W.unit(UP + out * e * (0.95 - 0.75 * t))
            for i in range(-3, 4):
                lift = 20 * abs(i / 3) ** 2.5 * (0.4 + 0.6 * t)
                w.plate(c + out * e * deep * t + side * wide / 3 * i + UP * (y + lift), slope, side, (deep / 4 * 1.18, 8, wide / 3 * 0.95), team if (j + 1) % 4 else GOLD)
    for i in range(-3, 4):
        w.plate(c + side * wide / 3 * i + UP * (68 + 14 * abs(i / 3) ** 3), UP, side, (15, 15, wide / 3 * 0.95), GOLD)


def hall(w, i, d, low):
    """On the ends of the beams."""
    flat = W.unit(np.array([d[0], 0, d[2]]))
    out = -flat
    side = np.cross(UP, out)
    c = d * 965
    wide = 108 + 22 * (i % 3)
    w.part = "deck"
    for a in range(-3, 4):
        w.plate(c + side * wide / 3 * a * 1.06, UP, out, (wide / 3 * 0.98, 13, 172), RUBY if a % 2 else GOLD)
    w.part = "wall"
    for a in range(-3, 4):
        for y in (30, 74):
            w.plate(c + out * 40 + side * wide / 3 * a * 0.92 + UP * y, out, UP, (wide / 3 * 0.82, 10, 38), (JADE if a % 2 else W.BLUE) if y == 74 else RUBY)
    for e in (-1, 1):
        for z in (20, -28):
            for y in (30, 74):
                w.plate(c + out * z * 0.8 + side * e * wide * 1.02 + UP * y, side * e, UP, (36, 10, 38), RUBY)
    w.part = "rail"
    for a in range(-3, 4):
        w.plate(c + out * 80 + side * wide / 3 * a * 1.06 + UP * 22, out, UP, (6, 6, 28), RUBY)
    w.plate(c + out * 80 + UP * 40, UP, side, (8, 7, wide * 2.2), RUBY)
    curl(w, c + UP * 112 + out * 6, out, side, wide, 98, JADE if i % 3 != 1 else RUBY)
    if i % 2 == 0:
        curl(w, c + UP * 196 + out * 2, out, side, wide * 0.62, 62, JADE if i % 3 != 1 else RUBY)
    w.part = "stick"                                            # you can wobble them with a finger
    for a in (-1, 0, 1):
        p = c + side * a * wide * 0.92 + out * 62
        long = 330 if low else 170
        for y in np.arange(24, long, 62):
            q = p - UP * (y + 14)
            if 470 < np.linalg.norm(w.at(q)) < 1130:
                w.plate(q, out, UP, (9, 9, 58), RUBY)
    return c, out, side, wide


def walks(w, ends):
    w.part = "walk"
    for (c, o, s, a, n), (c2, o2, s2, a2, n2) in zip(ends, ends[1:]):
        if n != n2 or np.linalg.norm(c - c2) > 700:
            continue
        one, two = c - s * a * 1.15 + o * 56, c2 + s2 * a2 * 1.15 + o2 * 40
        if (one - two) @ (c - c2) < 0:
            one, two = c + s * a * 1.15 + o * 56, c2 - s2 * a2 * 1.15 + o2 * 40
        steps = max(3, int(np.linalg.norm(two - one) / 34))
        for k in range(steps):
            t = (k + 0.5) / steps
            p = one + (two - one) * t
            r = np.linalg.norm([p[0], p[2]])
            want = np.linalg.norm([one[0], one[2]]) * (1 - t) + np.linalg.norm([two[0], two[2]]) * t
            p = np.array([p[0] * want / r, p[1], p[2] * want / r])
            w.plate(p, UP, W.unit(np.array([p[0], 0, p[2]])), (28, 9, 58), GOLD if k % 2 else W.BLUE)


def build(w):
    ends = []
    for i, (d, k, n, la) in enumerate(HALLS):
        c, o, s, a = hall(Big(w, d * 965, 1.4), i, d, la < 0.2)
        ends.append((c, o, s, a * 1.4, n))
        if i % 2:
            w.part = "monk"
            person(w, c + o * 84 + s * 46 + UP * 6, UP, W.unit(o + s * 0.4), GOLD, RUBY, 1.0)
    walks(w, ends)
    w.part = "cliff"
    rows = 34
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * 1130 / 100)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d @ Z > 0.80:
                continue
            step = 22 * ((a * 5) % 4)
            w.plate(d * (1150 - step), W.unit(d + UP * 0.10 * (a % 2)), np.cross(UP, d) if abs(d[1]) < 0.99 else X, (94, 20, 92), (RUBY if a % 11 == 3 else GOLD if a % 11 == 7 else W.BLUE))
    w.part = "river"
    for r in range(520, 960, 60):
        n = int(math.tau * r / 104)
        for k in range(n):
            f = math.tau * (k + 0.5 * (r // 60 % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            p = o * r + UP * (-610 + 12 * math.sin(5 * f + r / 70))
            if np.linalg.norm(p) < 1110:
                w.plate(p, UP, np.cross(UP, o), (40, 10, 92), JADE if (k + r // 60) % 3 == 0 else W.BLUE)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > 0.88 else JADE if int(9 * d[1] + 3 * abs(math.sin(4 * math.atan2(d[2], d[0]))) + 30) % 5 == 0 else RUBY if -0.62 < d[1] < -0.52 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        d = at((-0.42, 0.14)[k % 2], math.tau * (k + 0.25) / 24)
        if d @ Z < 0.72:
            w.sow(d * 1060, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "monk", "roof", "wall", "deck", "rail", "stick", "walk")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Canyon", "cytoplasm": ("Nofootholds", "streams"), "sky": "Nursery"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Crane", "element": "Mass", "count": 4},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Macaw", "element": "Charge", "count": 4},
    {"species": "Squirrel", "element": "Space", "count": 4},
    {"species": "Moth", "element": "Mass", "count": 3},
]
HIVES = []
