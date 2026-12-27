"""A cool wet valley with rocks in it, where every bit of the rock turns out to be asleep."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, angle, line

KEY = "nobodyclap"
SEED = 3323
NAME = "Nobody Clap"
DESCRIPTION = "It is a hot island, and there is one valley with a stream. They come in June. They fly all night to get here, from all over, and they find a rock, and they shut themselves, and they sit very close together in rows. They are stripy when they are shut. There is a sign at the gate that says please do not clap. You would not have thought of it until then. You go along the path and you look for them. You look for quite a time. You say to your dad that there are not any. Then your hand is on the rail, and the rail is stripy, and so is the tree, and so is the whole of the cliff. There was a boy yesterday who did it. He did it once. It went red. The whole cliff got up in the air, and it was red underneath, and it was so quiet. It took them till evening to settle. They have not got enough in them to do that twice."
ORIGIN = {
    "maker": "a hot summer, a cold stream, and a very long flight",
    "today": "a wonder that you have to leave alone is still a wonder",
    "needs": "thousands of shut striped wings in overlapping rows like tiles all over the rocks, with a great patch where they have opened and gone up in a bright cloud, a wooden path with a rail and a boy with his hands together",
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

rng = np.random.default_rng(66)
CLAP = W.unit(np.array([0.78, 0.36, 0.18]))


def shut(w, c, d, up, k):
    """They are stripy when they are shut."""
    n = -d
    s = W.unit(np.cross(up, n))
    for e in (-1, 1):
        o = W.unit(n + s * e * 0.75)
        a = W.unit(np.cross(o, W.unit(up * 1.0 + s * -e * 0.30)))
        g = np.cross(a, o)
        w.plate(c + s * e * 19 * k + g * 10 * k, o, g, (38 * k, 8, 74 * k), W.BLUE)
        w.plate(c + s * e * 19 * k + g * 18 * k + o * 9, o, W.unit(g + a * 0.7), (9 * k, 6, 40 * k), GOLD)


def open_(w, c, n, up, k):
    """It was red underneath."""
    s = W.unit(np.cross(up, n))
    u = np.cross(n, s)
    flap = rng.uniform(0.1, 0.9)
    for e in (-1, 1):
        o = W.unit(n - s * e * flap)
        a = W.unit(s * e + n * flap)
        w.plate(c + a * 30 * k + u * 12 * k, o, W.unit(a + u * 0.45), (30 * k, 7, 54 * k), GOLD)
        w.plate(c + a * 25 * k - u * 18 * k, o, W.unit(a - u * 0.5), (33 * k, 7, 46 * k), RUBY)
    w.plate(c, n, u, (8 * k, 9, 46 * k), GOLD)


def cliff(w):
    rows = 31
    for i in range(rows):
        la = -0.62 + 2.1 * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1080 / 92))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z > 0.80:
                continue
            t = angle(d, CLAP)
            r = 1092 - 60 * abs(math.sin(4 * d[0] + 1) * math.sin(5 * d[2]) * math.sin(3 * d[1] + 1))
            if t < 0.46 + 0.05 * math.sin(6 * math.atan2(d[1], d[2])):
                w.part = "bare"
                if (i + k) % 2:
                    w.plate(d * 1128, d, UP, (84, 14, 70), JADE if t < 0.12 else W.BLUE)
                continue
            w.part = "shut"
            shut(w, d * r, d, W.unit(UP - d * (UP @ d)) if abs(d[1]) < 0.98 else X, 1.05)
    w.part = "open"
    for i in range(150):
        t = rng.uniform(0, 1) ** 0.7
        u, v = W.tangent_pair(CLAP)
        f = i * 2.4
        spread = 0.52 * math.sqrt(rng.uniform(0.02, 1)) * (1 + 0.5 * t)
        d = W.unit(CLAP + (u * math.cos(f) + v * math.sin(f)) * spread + UP * 0.45 * t - Z * 0.4 * t)
        p = d * (1050 - 440 * t)
        if d @ Z < 0.80:
            open_(w, p, W.unit(-d + rng.normal(0, 0.35, 3)), W.unit(UP + rng.normal(0, 0.3, 3)), 1.6)


def path(w):
    """The rail is stripy, and so is the tree."""
    w.part = "path"
    for k in range(92):
        f = math.tau * k / 92
        o = X * math.cos(f) + Z * math.sin(f)
        if o @ Z < 0.86:
            w.plate(o * 800 + UP * (-470 + 26 * math.sin(3 * f)), UP, o, (47, 13, 160), GOLD if k % 2 else W.BLUE)
            for e in (724, 876):
                if k % 4 == 0:
                    w.plate(o * e + UP * (-424 + 26 * math.sin(3 * f)), o, UP, (13, 13, 78), GOLD)
                w.plate(o * e + UP * (-380 + 26 * math.sin(3 * f)), UP, np.cross(UP, o), (13, 12, math.tau * e / 92 * 0.95), GOLD)
    w.part = "stream"
    for r in range(480, 1000, 52):
        n = int(math.tau * r / 92)
        for k in range(n):
            f = math.tau * (k + 0.5 * (r // 52 % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            p = o * r + UP * (-590 + 10 * math.sin(7 * f + r / 40))
            if np.linalg.norm(p) < 1140:
                w.plate(p, UP + o * 0.1, np.cross(UP, o), (38, 9, 84), JADE if (k + r // 52) % 3 == 0 else W.BLUE)
    w.part = "boy"
    for f, coat, arms, k in ((0.92, JADE, ((1.4, 0.4), (1.4, 0.4)), 1.7), (2.32, RUBY, ((0.5, -0.6), (0.9, 0.8)), 2.2)):
        o = X * math.cos(f) + Z * math.sin(f)
        person(w, o * 800 + UP * (-458 + 26 * math.sin(3 * f)), UP, W.unit(X * 0.8 + Z * 0.7), coat, GOLD, k, arms=arms)


def build(w):
    path(w)
    cliff(w)
    w.part = "floor"
    floor(w, W.unit(UP + CLAP), FLOOR, lambda d: RUBY if d @ CLAP > 0.45 and int(20 + 10 * d[1] + 6 * d[2]) % 2 else GOLD if int(30 + 14 * d[1] + 5 * abs(math.sin(3 * d[0]))) % 5 == 0 else JADE if d[1] < -0.8 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        f = math.tau * (k + 0.5) / 28
        o = X * math.cos(f) + Z * math.sin(f)
        if o @ Z < 0.75:
            w.sow(o * (650 + 290 * (k % 2)) - UP * 575, UP, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "boy", "path", "open")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Lighthouse", "cytoplasm": ("Petal", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Butterfly", "element": "Mass", "count": 4},
    {"species": "Silkmoth", "element": "Time", "count": 4},
    {"species": "Gecko", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
    {"species": "TreeFrog", "element": "Mass", "count": 3},
]
HIVES = []
