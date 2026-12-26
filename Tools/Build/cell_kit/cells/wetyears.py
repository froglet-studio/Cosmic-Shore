"""The inside of an agate, which is a bubble in a stone that filled up from the outside in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, angle, line

KEY = "wetyears"
SEED = 3121
NAME = "One for Every Wet Year"
DESCRIPTION = "It was a hole. That is how it began. There was some lava, and it had a bubble in it, and it set, and there was the bubble with nothing in it. Then it rained. A bit of water got in through the wall, and it had a very little stone in it, about as much as there is tea in the third cup out of the pot. It left it on the wall and went away. It did that again. In a wet year it left a wide line, and in a dry year it left a thin one, and one year there was some rust. It has been all the way round every time. It never missed a corner. You would think that somebody had done it with a pen. A man sawed one in half once, to see what was in it. What was in it was the last bit, that had not been filled in yet. He said that it was a pity to have hurried it."
ORIGIN = {
    "maker": "a bubble, a great deal of rain, and a very little stone at a time",
    "today": "if you do a small thing round the whole of the edge, and then do it again, you will get to the middle",
    "needs": "bands of colour that wobble all together round six or seven eyes in the wall and fit against each other like a contour map, crystals in the middle of every eye, and thin sawn slices standing round the core",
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

rng = np.random.default_rng(12)
EYES = [W.unit(np.array(p, float)) for p in ((0.95, 0.30, -0.15), (-0.92, 0.42, 0.10), (0.10, 0.62, -0.85), (0.35, -0.55, -0.80), (-0.70, -0.35, -0.70), (-0.60, -0.80, 0.35), (0.62, -0.75, 0.30), (0.05, 0.98, 0.35))]
WOBBLE = [(rng.integers(3, 6), rng.uniform(0, 6.28), rng.uniform(0.10, 0.17), rng.integers(6, 9), rng.uniform(0, 6.28)) for _ in EYES]
YEARS = (W.BLUE, JADE, W.BLUE, W.BLUE, RUBY, W.BLUE, GOLD, GOLD, W.BLUE, JADE, W.BLUE, RUBY, RUBY, W.BLUE, W.BLUE, GOLD, W.BLUE, JADE)
WIDTH = 0.050


def reach(i, d):
    """How many years out from this eye a place is."""
    m = EYES[i]
    u, v = W.tangent_pair(m)
    b = math.atan2(d @ v, d @ u)
    a, p, s, a2, p2 = WOBBLE[i]
    return math.acos(float(np.clip(d @ m, -1, 1))) / (1 + s * math.sin(a * b + p) + 0.05 * math.sin(a2 * b + p2))


def years(w):
    """It has been all the way round every time."""
    w.part = "year"
    for i, m in enumerate(EYES):
        u, v = W.tangent_pair(m)
        a, p, s, a2, p2 = WOBBLE[i]
        for j in range(3, 30):
            level = WIDTH * (j + 0.5)
            rad = 1118 - 5.5 * min(j, 22) - (16 if YEARS[j % 18] == W.BLUE else 0)
            pts = []
            for b in np.linspace(0, math.tau, 241)[:-1]:
                t = level * (1 + s * math.sin(a * b + p) + 0.05 * math.sin(a2 * b + p2))
                pts.append((m * math.cos(t) + (u * math.cos(b) + v * math.sin(b)) * math.sin(t)) * rad)
            ring = W.resample(np.array(pts + pts[:1]), 74)
            for k in range(len(ring) - 1):
                c = (ring[k] + ring[k + 1]) / 2
                d = W.unit(c)
                if d @ Z > 0.80 or min(reach(q, d) for q in range(len(EYES)) if q != i) < level:
                    continue
                w.plate(c, d, ring[k + 1] - ring[k], (WIDTH * rad * 0.94, 26, np.linalg.norm(ring[k + 1] - ring[k]) * 0.95), YEARS[j % 18])


def middles(w):
    """The last bit, that had not been filled in yet."""
    w.part = "crystal"
    for i, m in enumerate(EYES):
        for q in W.fibonacci(900):
            t = angle(q, m)
            if t > 0.17:
                continue
            tall = 150 - 480 * t + 40 * math.sin(40 * q[0])
            n = W.unit(m * 0.6 + q * 0.4 - (q - m) * 0.9)
            limb(w, [q * 1130, q * 1130 - n * tall], 17, RUBY if i % 2 else JADE, 44, lambda s: 1.1 - 0.75 * max(0, s - 0.6) / 0.4)


def slices(w):
    """A man sawed one in half once."""
    for i in range(7):
        a = 0.30 + math.pi * 2 * i / 7
        o = X * math.cos(a) + UP * math.sin(a)
        c = o * 720 + Z * (190 - 60 * (i % 3))
        n = W.unit(Z + o * 0.35)
        u = W.unit(np.cross(n, o))
        v = np.cross(n, u)
        w.part = "slice"
        for j, team in enumerate((W.BLUE, (JADE, GOLD, RUBY)[i % 3], W.BLUE, (GOLD, RUBY, JADE)[i % 3], (JADE, GOLD, RUBY)[i % 3])):
            r = 150 - 25 * j
            pts = [c + (u * math.cos(b) * 1.15 + v * math.sin(b) * 0.92) * r * (1 + 0.09 * math.sin(3 * b + i) + 0.05 * math.sin(5 * b + 2 * i)) for b in np.linspace(0, math.tau, 60)]
            w.rod(pts, 21, 10, 40, team, normal=n, fill=0.94)


def build(w):
    slices(w)
    middles(w)
    years(w)
    w.part = "floor"
    q = W.unit(FACE + X * 0.25)
    floor(w, q, FLOOR, lambda d: (JADE, None, GOLD, GOLD, None, RUBY, None)[int(angle(d, q) * (1 + 0.12 * math.sin(3 * math.atan2(d[1], d[0]))) * 7.2) % 7])
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        d = at((-0.35, 0.30)[k % 2], math.tau * (k + 0.25) / 24)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "slice", "crystal")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Strata", "cytoplasm": ("Ring", "even"), "sky": "Tissue"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Weaver", "element": "Time", "count": 4},
    {"species": "Olm", "element": "Charge", "count": 3},
    {"species": "Cicada", "element": "Space", "count": 4},
    {"species": "Salamander", "element": "Mass", "count": 3},
]
HIVES = []
