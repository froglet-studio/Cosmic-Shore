"""The biggest machine that there has ever been, in a cave under some cows, looking for the smallest thing."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, line

KEY = "smallone"
SEED = 3253
NAME = "It Was the Small One"
DESCRIPTION = "There is a field, and there are cows in it, and none of them has been told. Under the field there is a cave, and in the cave there is a machine like an onion, as high as a church. It goes in rings. The one on the inside is for seeing things turn, and the next one is for things that stop, and then there is one for the things that do not stop for anything. Two very small crumbs come round, one each way, ever so fast, and they have been round eleven thousand times since you started reading this. They do not want to meet. Then they do. It all goes out in a spray, in curls, and they take a picture. They have got a great many pictures. They have had them up on the wall for years, looking for one that is not right. It was four thousand people. They found it on a Wednesday. It was the small one, at the back."
ORIGIN = {
    "maker": "two crumbs, a very long ring, and four thousand people who wanted to know",
    "today": "to look for the smallest thing you need the biggest thing and a lot of company",
    "needs": "ring inside ring of a great round machine, each one in wedges, seen from the end, with the core in the middle and a spray of curling lines going out from it through all of the rings, and people on the walkways for size",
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

rng = np.random.default_rng(77)


def onion(w):
    """It goes in rings."""
    w.part = "ring"
    rings = ((500, 60, JADE, 40), (690, 66, GOLD, 48), (780, 100, W.BLUE, 48), (890, 84, RUBY, 54), (1000, 104, W.BLUE, 60))
    for j, (r, wide, team, n) in enumerate(rings):
        for z0 in range(-8, 9):
            z = z0 * 118
            q = math.hypot(r, z)
            if q > 1140 or q < 470:
                continue
            if z > 640 and r < 600:
                continue
            for k in range(n):
                f = math.tau * (k + 0.5) / n
                if (k * 12 // n) % 2 and abs(z0) < 7 and j < 5 and (z0 + j) % 3 == 0:
                    continue                                    # gaps to look, and to fly, through
                o = X * math.cos(f) + UP * math.sin(f)
                if o @ Z > 0.8 or W.unit(o * r + Z * z) @ Z > 0.82:
                    continue
                w.plate(o * r + Z * z, o, Z, (math.tau * r / n * 0.82, 15, 104), team if (z0 + k * 12 // n) % 2 == 0 or j % 2 == 0 else W.BLUE)
    w.part = "end"                                              # the wheels at the far end, all in wedges
    for i, r in enumerate(range(150, 1000, 66)):
        n = 12 * max(2, int(math.tau * r / 12 / 74))
        for k in range(n):
            f = math.tau * (k + 0.5) / n
            o = X * math.cos(f) + UP * math.sin(f)
            z = -math.sqrt(max(0, 1120 ** 2 - r * r)) + 24
            wedge = int(f / math.tau * 12)
            w.plate(o * r + Z * z, Z, o, (math.tau * r / n * 0.88, 14, 60), (GOLD if wedge % 2 else RUBY) if i % 4 == 1 else JADE if i % 4 == 3 and wedge % 3 == 0 else W.BLUE)


def spray(w):
    """It all goes out in a spray, in curls."""
    w.part = "track"
    for i in range(46):
        f = math.tau * i / 46 + rng.uniform(-0.05, 0.05)
        bend = rng.choice([-1, 1]) * rng.uniform(0.10, 1.05)
        zed = rng.uniform(-0.55, 0.35)
        end = rng.uniform(700, 1090)
        pts = []
        for r in np.arange(478, end, 30):
            t = (r - 470) / 600
            g = f + bend * t * t * 1.4
            pts.append((X * math.cos(g) + UP * math.sin(g)) * r + Z * zed * r * 0.62)
        pts = [p for p in pts if 474 < np.linalg.norm(p) < 1120]
        if len(pts) > 3:
            w.rod(pts, 13, 13, 44, (GOLD, JADE, RUBY)[i % 3], normal=Z, fill=0.9)
    w.part = "small one"                                        # at the back
    a = UP * 0.55 - X * 0.6
    for q in (0.0, 0.16):
        pts = [W.unit(a + X * q) * r + Z * -260 for r in np.arange(560, 1040, 30)]
        w.rod(pts, 24, 24, 40, JADE, normal=Z, fill=0.9)


def walks(w):
    w.part = "walk"
    for e in (-1, 1):
        for i in range(-7, 7):
            for j in range(3):
                p = np.array([e * (735 + 0 * j), -330.0 + 330 * j, 88.0 * i])
                if 500 < np.linalg.norm(p) < 1100 and p[2] < 600:
                    w.plate(p, UP, X, (80, 9, 54), W.BLUE)
                    if i % 2:
                        w.plate(p - X * e * 24 + UP * 24, X, UP, (7, 7, 36), GOLD)
    w.part = "somebody"
    for x, y, z, coat in ((735, -325, 380, GOLD), (-735, -325, 260, RUBY), (735, 5, 200, RUBY), (-735, 5, 420, GOLD), (-735, 335, 120, JADE), (735, 335, 300, JADE)):
        person(w, np.array([x, y, z], float), UP, W.unit(Z + X * (-0.4 if x > 0 else 0.4)), coat, k=1.1)


def build(w):
    walks(w)
    spray(w)
    onion(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: GOLD if d @ FACE > 0.93 else (JADE, None, RUBY, None)[int(math.atan2(d[1], d[0]) / math.tau * 24 + 48 + 3 * (d @ FACE)) % 4] if d @ FACE > 0.1 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        f = math.tau * (k + 0.5) / 28
        o = X * math.cos(f) + UP * math.sin(f)
        w.sow(o * 960 + Z * (-300 + 420 * (k % 2)), -o, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small one", "somebody", "track", "walk")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Cavehunt", "cytoplasm": ("Horology", "disc"), "sky": "Starfield"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
    {"species": "Moth", "element": "Mass", "count": 3},
]
HIVES = []
