"""A cave full of poison, where the walls have a cold."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, seen, choose, line

KEY = "inthebook"
SEED = 3019
NAME = "It Is Called That in the Book"
DESCRIPTION = "It is a proper word. It is in the book. They hang down from the roof, and they are long, and they drip, and they wobble when you breathe on them, and somebody had to give them a name, and it was a very tired person at the end of a long day. You have to wear a mask. There is a smell of eggs, and then there is not a smell, and that is when you should run. What drips off would take the skin off your nose. And it is full of people. There are spiders, and there are midges in a cloud, and small pink fish, and all of them are getting on with it, and every single one of them is here because of what is hanging off the roof. It is alive. It eats the smell. The core is a drop. It has been getting ready to fall since Tuesday. Nobody should be looking up."
ORIGIN = {
    "maker": "bad eggs, and something that liked them",
    "today": "nowhere is horrible to the people who live there",
    "needs": "long soft dripping strings hanging from every part of the roof with a bead on the end of each, bursts of bright yellow crystal, a milky stream, and one person in a mask who has just looked up",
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

rng = np.random.default_rng(53)


def strings(w):
    """And they are long, and they drip."""
    for i, d in enumerate(choose(170, 0.105, lambda d: d[1] > 0.02 and d @ Z < 0.80, 2600)):
        top = d * 1112
        long = rng.uniform(120, 420) * (0.55 + 0.6 * max(0, d[1]))
        sway = X * rng.uniform(-24, 24) + Z * rng.uniform(-24, 24)
        pts = []
        for t in np.linspace(0, 1, 14):
            p = top - UP * long * t + sway * math.sin(2.2 * t)
            if np.linalg.norm(p) < FLOOR + 60:
                break
            pts.append(p)
        if len(pts) < 5:
            continue
        team = (JADE, W.BLUE, W.BLUE, RUBY)[i % 4]
        w.part = "string"
        w.rod(pts, 13, 13, 27, team, normal=Z, fill=0.9, taper=lambda t: 1.3 - 0.6 * t)
        w.part = "drip"
        ball(w, pts[-1] - UP * 20, 15 + 5 * (i % 3), UP, team, 17, 8, tall=1.25)


def crystals(w):
    """Bursts of it, in yellow."""
    w.part = "crystal"
    for d in choose(74, 0.20, lambda d: d @ Z < 0.80, 1700):
        big = rng.uniform(0.6, 1.25)
        c = d * 1110
        u, v = W.tangent_pair(d)
        for k in range(11):
            f = 2.4 * k
            lean = 0.16 * math.sqrt(k)
            o = W.unit(-d + (u * math.cos(f) + v * math.sin(f)) * lean * 1.5)
            long = (96 - 6 * k) * big
            w.plate(c + (u * math.cos(f) + v * math.sin(f)) * 24 * math.sqrt(k) * big + o * long / 2, W.unit(np.cross(o, d + 0.01 * X)), o, (22 * big, 20 * big, long), GOLD)


def stream(w):
    """Small pink fish."""
    w.part = "stream"
    for lane in range(-3, 4):
        pts = []
        for z in np.linspace(-900, 760, 80):
            x = 150 * math.sin(z / 230) + 40 * lane
            pts.append(np.array([x, -math.sqrt(max(0, 1085 ** 2 - x * x - z * z)), z]))
        w.rod(pts, 35, 10, 66, W.BLUE if lane % 2 else JADE, normal=UP, fill=0.8)
    w.part = "fish"
    for k in range(22):
        z = -760 + 66 * k
        x = 150 * math.sin(z / 230) + 70 * math.sin(5 * k)
        c = np.array([x, -math.sqrt(max(0, 1040 ** 2 - x * x - z * z)), z])
        f = W.unit(np.array([math.cos(z / 230) * 0.65, 0, 1]))
        limb(w, [c - f * 22, c, c + f * 24], 9, RUBY, 16, lambda t: 0.6 + 0.6 * math.sin(math.pi * t))


def midges(w):
    w.part = "midge"
    for k in range(150):
        d = W.unit(rng.normal(0, 1, 3) + np.array([1.5, -0.3, 0.2]))
        p = d * rng.uniform(560, 960)
        if d @ Z < 0.7:
            w.plate(p, W.unit(rng.normal(0, 1, 3)), W.unit(rng.normal(0, 1, 3)), (7, 5, 17), RUBY)


def mask(w):
    """Has just looked up."""
    big = Big(w, seen(-1.02, -0.50, 860, zoom=0.72)[0], 2.4)
    foot = big.o
    fwd = W.unit(-foot * np.array([1, 0, 1]) + Z * 300)
    w.part = "person"
    person(big, foot, UP, fwd, RUBY, GOLD, arms=((0.6, 1.2), (0.9, 0.1)))
    p, f, u, s = loose(foot, UP, fwd)
    w.part = "mask"
    big.plate(p(16, 84, 0), f, u, (17, 6, 16), JADE)
    for e in (-1, 1):
        big.ring(p(15, 76, 8 * e), W.unit(f + s * e * 0.8), 4.5, 7, 3, 6, JADE, fill=0.9)


def build(w):
    mask(w)
    strings(w)
    stream(w)
    crystals(w)
    midges(w)
    skin(w, lambda d: RUBY if math.sin(9 * d[1] + 2 * math.sin(3 * d[0])) > 0.86 else W.BLUE, lambda d: 26 * math.sin(8 * d[0] + 1) * math.sin(7 * d[1]) + 14 * math.sin(9 * d[2]), 2000, (84, 16, 92), rough=0.16)
    w.part = "floor"                                            # it has been getting ready to fall
    shine = W.unit(FACE + UP * 0.6 - X * 0.5)
    floor(w, UP, FLOOR, lambda d: GOLD if 0.90 < d @ shine < 0.97 else RUBY if d[1] < -0.40 else JADE)
    w.part = "neck"
    limb(w, [UP * 456, UP * 560, UP * 760, UP * 1080], 60, JADE, 44, lambda t: 1.5 - 1.1 * t if t < 0.7 else 0.55 + 0.6 * (t - 0.7))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4 and d[1] < 0.8:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        d = at((-0.25, -0.65)[k % 2], math.tau * (k + 0.25) / 24)
        if d @ Z < 0.72:
            w.sow(d * 1070, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mask", "person", "drip", "string", "neck", "fish")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Herds", "cytoplasm": ("Scriptorium", "clumps"), "sky": "Stalagmites"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Midge", "element": "Mass", "count": 2},
    {"species": "Weaver", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Olm", "element": "Space", "count": 3},
    {"species": "CaveFish", "element": "Mass", "count": 3},
    {"species": "WhipSpider", "element": "Time", "count": 3},
]
HIVES = []
