"""A long hall cut into a cliff, by people who had only ever built in wood."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, turned, hull, line

KEY = "likewood"
SEED = 3001
NAME = "It Was Made to Look Like Wood"
DESCRIPTION = "They had never seen a stone one. Nobody had. So when they had cut a hall into the cliff, as high as a big tree, they looked up at the roof, and it did not look right without any beams. A roof has beams. So they carved the beams. They do not hold anything up. There is a mountain on top of them, and it is quite all right on its own. They carved the pegs that hold the beams in. They made the pillars lean in a little bit, because a post does lean, if it has got a roof on it. A carpenter came to look at it. He was a very old man. He went all the way down the one side and all the way up the other, and he tapped one, and he put his ear against it. He said that it was very nice. He said that it would want doing again in about forty years."
ORIGIN = {
    "maker": "some people who knew exactly how a roof should go",
    "today": "we go on making the shape of a thing for a long time after we have stopped needing it",
    "needs": "a high round roof of stone ribs with a double row of fat pillars marching down to a curved end, riders sitting on top of every pillar, and the core for a great plain dome with an umbrella over it",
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

SPRING, R, BACK = 40.0, 760.0, -330.0                            # where the ribs start from, how wide they are, and where the hall turns round
LOW = -640.0


def ribs(w):
    """A roof has beams. So they carved the beams."""
    w.part = "rib"
    for k in range(17):
        z = BACK + 78 * k
        pts = [np.array([R * math.cos(a), SPRING + R * 1.10 * math.sin(a), z]) for a in np.linspace(0.02, math.pi - 0.02, 40)]
        pts = [p for p in pts if np.linalg.norm(p) < 1150 and not (z > 640 and p[1] < 500)]
        for side in (1, -1):
            run = [p for p in pts if p[0] * side >= 0]
            run.sort(key=lambda p: p[1])
            if len(run) > 3:
                w.rod(run, 26, 46, 60, GOLD if k % 4 else RUBY, normal=Z, fill=0.95)
    for k in range(1, 18):                                      # and round the end, where they all come to one place
        a = math.pi * k / 18
        o = X * math.cos(a) - Z * math.sin(a)
        pts = [o * R * math.cos(b) + UP * (SPRING + R * 1.10 * math.sin(b)) + Z * BACK for b in np.linspace(0.02, 1.46, 24)]
        pts = [p for p in pts if np.linalg.norm(p) < 1150]
        if len(pts) > 3:
            w.rod(pts, 24, 42, 60, GOLD if k % 4 else RUBY, normal=np.cross(UP, o), fill=0.95)
    w.part = "peg"                                              # and the pegs that hold the beams in
    for a in np.linspace(0.30, math.pi - 0.30, 11):
        for k in range(16):
            p = np.array([(R + 26) * math.cos(a), SPRING + (R * 1.10 + 26) * math.sin(a), BACK + 39 + 78 * k])
            if np.linalg.norm(p) < 1150 and not (p[2] > 640 and p[1] < 500):
                w.plate(p, W.unit(np.array([p[0], p[1] - SPRING, 0])), Z, (17, 15, 70), W.BLUE)
    w.part = "vault"
    for a in np.linspace(0.06, math.pi - 0.06, 27):
        for k in range(16):
            p = np.array([(R + 62) * math.cos(a), SPRING + (R * 1.10 + 58) * math.sin(a), BACK + 39 + 78 * k])
            if np.linalg.norm(p) < 1165 and not (p[2] > 640 and p[1] < 500):
                w.plate(p, W.unit(np.array([p[0], p[1] - SPRING, 0])), Z, (92, 14, 74), W.BLUE)


def pillar(w, foot, out, k):
    """A post does lean, if it has got a roof on it."""
    lean = W.unit(UP - out * 0.035)
    tall = SPRING - LOW
    w.part = "pillar"
    rows = [(0, 62), (26, 62), (28, 46), (60, 60), (92, 46), (96, 34), (tall - 150, 31), (tall - 146, 42), (tall - 112, 58), (tall - 84, 40), (tall - 80, 66), (tall - 60, 66)]
    turned(w, foot, lean, rows, lambda t, f: (RUBY, JADE)[k % 2] if t < 0.24 or t > 0.80 else W.BLUE, 34, 40, 13)
    w.part = "rider"                                            # two of them on every one, on something with a trunk
    c = foot + lean * (tall - 38)
    side = np.cross(UP, out)
    for e in (-1, 1):
        b = c + side * 34 * e
        hull(w, b, side * e, UP, [(-26, 14, 14, 0), (0, 22, 19, 0), (28, 16, 15, 4)], GOLD, 24, 9)
        ball(w, b + side * e * 40 + UP * 12, 15, UP, GOLD, 16, 7)
        limb(w, [b + side * e * 52 + UP * 8, b + side * e * 60 - UP * 14], 5, GOLD, 14)
        limb(w, [b + UP * 24, b + UP * 50], 9, JADE, 14)
        ball(w, b + UP * 62, 9, UP, RUBY, 11, 5)


def rows(w):
    k = 0
    for z in range(int(BACK) + 40, 700, 134):
        for e in (-1, 1):
            foot = np.array([e * 640.0, LOW, z])
            if np.linalg.norm(foot) < 1130:
                pillar(w, foot, X * e, k)
        k += 1
    for j in range(1, 8):
        a = math.pi * j / 8
        o = X * math.cos(a) - Z * math.sin(a)
        pillar(w, o * 640 + UP * LOW + Z * BACK, o, k + j)


def aisles(w):
    w.part = "aisle"
    for y in range(int(LOW) + 40, int(SPRING) + 40, 80):
        for z in range(int(BACK), 700, 96):
            for e in (-1, 1):
                p = np.array([e * 860.0, y, z + 48 * ((y // 80) % 2)])
                if np.linalg.norm(p) < 1150:
                    w.plate(p, X * -e, Z, (75, 14, 91), W.BLUE)
        for j in range(27):
            a = math.pi * (j + 0.5 * ((y // 80) % 2)) / 27
            o = X * math.cos(a) - Z * math.sin(a)
            p = o * 860 + UP * y + Z * BACK
            if np.linalg.norm(p) < 1190:
                w.plate(p * min(1, 1150 / np.linalg.norm(p)), -o, np.cross(UP, o), (75, 14, 94), W.BLUE)
    w.part = "ground"
    for x in range(-840, 841, 84):
        for z in range(-1000, 800, 92):
            p = np.array([x, LOW - 14, z + 46 * ((x // 84) % 2)])
            if np.linalg.norm(p) < 1150:
                w.plate(p, UP, Z, (79, 14, 87), JADE if abs(x) < 130 else W.BLUE)


def dome(w):
    """Very plain, with an umbrella over it."""
    w.part = "umbrella"
    limb(w, [UP * 520, UP * 640], 14, GOLD, 26)
    for y, r in ((556, 74), (600, 108), (648, 140)):
        n = int(math.tau * r / 40)
        for k in range(n):
            f = math.tau * k / n
            o = X * math.cos(f) + Z * math.sin(f)
            w.plate(o * r * 0.72 + UP * (y + 12), W.unit(UP + o * 0.5), o, (34 * (0.8 if r > 80 else 0.7), 9, r * 0.55), RUBY)
            w.plate(o * r + UP * (y - 4), o, UP, (36, 8, 22), GOLD)
    w.part = "box"
    for j, r in enumerate((52, 68, 84)):
        for e, a, b in ((1, X, Z), (-1, X, Z), (1, Z, X), (-1, Z, X)):
            w.plate(UP * (462 + 21 * j) + a * e * r, a * e, b, (18, 14, 2 * r - 8), GOLD if j % 2 else RUBY)
    w.part = "drum"
    for y, team in ((-470, RUBY), (-505, GOLD), (-540, RUBY)):
        w.ring(UP * y, UP, 330, 30, 26, 36, team, fill=0.94)
    for k in range(36):
        f = math.tau * (k + 0.5) / 36
        o = X * math.cos(f) + Z * math.sin(f)
        w.plate(o * 330 - UP * 598, o, UP, (28, 16, 70), JADE)


def build(w):
    dome(w)
    rows(w)
    ribs(w)
    aisles(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if -0.12 < d[1] < 0.0 else RUBY if d[1] < -0.6 else GOLD if -0.2 < d[1] < 0.08 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4 and d[1] < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        w.sow(np.array([(-1) ** k * 750.0, LOW + 4, -500 + 90 * (k // 2)]), UP, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "umbrella", "box", "drum", "rider", "pillar", "rib")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Vault", "membrane": "Columns", "cytoplasm": ("Workbench", "pillars"), "sky": "Notafish"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "StranglerFig", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Macaw", "element": "Mass", "count": 4},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Peafowl", "element": "Charge", "count": 2},
    {"species": "Gecko", "element": "Space", "count": 4},
    {"species": "Squirrel", "element": "Mass", "count": 3},
    {"species": "Bee", "element": "Time", "count": 3},
]
HIVES = []
