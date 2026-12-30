"""A blue cave at the bottom of a glacier, all scooped out like the inside of a shell, with lost things in the walls."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, stare, turned, hull, line

KEY = "givesitback"
SEED = 3463
NAME = "It Gives Everything Back"
DESCRIPTION = "It snowed, and then it snowed on that. The snow at the bottom could not breathe, and it turned into something else, and it began to go down the hill, about as fast as your fingernails. It is blue in here because the other colours got tired. The wind did the scoops. Now, a lady dropped a mitten down a crack in the ice, sixty years ago, on her honeymoon. The guide had looked down after it, and then he did a sum on his hand. He said, it will come out by the car park. He told her the year. She thought that he was being funny. There is a ski in the wall, and a teapot, and one good boot, and they are all going along very quietly in the right order. The core is a snowball that somebody threw. She has come back, with a stick, and a flask, and she is sitting outside on a stone with the other mitten on."
ORIGIN = {
    "maker": "snow on top of snow on top of snow, and a hill",
    "today": "if you wait in the right place then some things do come back",
    "needs": "a round cave whose whole wall is wide shallow scoops with bright rims, bands of old dust running through it, a stream down the middle, and things frozen in at different depths, a mitten, a ski, a boot, a teapot",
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

SCOOP = [W.unit(d + 0.0) for d in W.fibonacci(96)]
MIDS = np.array(SCOOP)


def ice(w):
    """The wind did the scoops."""
    rows = 62
    for i in range(rows):
        la = -0.92 + 2.46 * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1110 / 62))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z > 0.80:
                continue
            dots = np.sort(MIDS @ d)
            a, b = math.acos(min(1, dots[-1])), math.acos(min(1, dots[-2]))
            m = MIDS[int(np.argmax(MIDS @ d))]
            edge = b - a
            rim = edge < 0.040
            dust = abs(d[1] + 0.22 * d[0] - 0.16 - 0.05 * math.sin(3 * d[2])) < 0.045
            w.part = "rim" if rim else "dust" if dust else "ice"
            w.plate(d * (1064 + 70 * min(1.0, edge / 0.24)), W.unit(d - (d - m * (d @ m)) * 0.7), np.cross(UP, d), (42, 14, 57), GOLD if dust else (RUBY if d[1] > 0.42 else GOLD if d[1] < -0.30 else JADE) if rim else W.BLUE)


def things(w):
    """They are all going along very quietly in the right order."""
    def put(x, y, r=900.0):
        q = np.asarray(seen(x, y, r)[0], float)
        return q, W.unit(np.array([0, 0, 1060.0]) - q)

    c, to = put(-0.92, 0.18, 860)                                # the mitten
    p, f, u, s = loose(c, W.unit(UP - to * (UP @ to)), to)
    w.part = "mitten"
    hull(w, c, u, f, [(-92, 26, 44, 0), (-40, 28, 50, 0), (20, 30, 60, 0), (72, 26, 50, 0), (104, 10, 22, 0)], RUBY, 32, 11)
    limb(w, [p(0, -30, 46), p(0, 4, 82), p(0, 40, 92)], 20, RUBY, 26)
    w.ring(p(0, -104, 0), u, 50, 26, 12, 12, GOLD, fill=0.92)
    w.part = "ski"
    for e, (x, y) in enumerate(((0.86, 0.36), (1.02, 0.34))):
        c, to = put(x, y, 880)
        v = W.unit(UP * 0.86 + X * 0.35)
        w.rod([c - v * 210, c + v * 150, c + v * 196 + to * 34], 30, 12, 60, RUBY, normal=to)
        w.plate(c + to * 16, to, v, (40, 16, 66), JADE)
    c, to = put(-0.88, -0.36, 860)
    w.part = "boot"
    p, f, u, s = loose(c, UP, X * 0.9 + Z * 0.2)
    limb(w, [p(-26, -30), p(-26, 30), p(-26, 92)], 36, JADE, 30)
    hull(w, p(10, -56), f, u, [(-70, 30, 32, 0), (0, 34, 36, 0), (66, 26, 34, -6), (92, 10, 18, -10)], JADE, 30, 11)
    w.plate(p(10, -98), u, f, (76, 18, 160), RUBY)
    c, to = put(0.90, -0.30, 860)
    w.part = "teapot"
    p, f, u, s = loose(c, W.unit(UP + X * 0.3), X * 0.8 + Z * 0.3)
    ball(w, c, 70, u, GOLD, 32, 11, tall=0.85)
    ball(w, p(0, 72), 14, u, RUBY, 14, 8)
    limb(w, [p(62, -14), p(108, 14), p(128, 58)], 15, GOLD, 24)
    limb(w, [p(-62, 34), p(-116, 30), p(-114, -26), p(-60, -34)], 11, GOLD, 24)
    c, to = put(0.05, 0.62, 940)
    w.part = "letter"
    v = W.unit(np.cross(to, X))
    for a in range(-2, 3):
        w.plate(c + X * 34 * a, to, v, (30, 10, 92), RUBY if a in (-2, 2) else JADE)


def stream(w):
    w.part = "stream"
    for z in range(-960, 780, 66):
        mid = 110 * math.sin(z / 210)
        for k in range(-3, 4):
            p = np.array([mid + k * 62, -640 - 12 * math.cos(k * 0.8) + 8 * math.sin(z / 50 + k), z + 0.0])
            if np.linalg.norm(p) < 1100 and W.unit(p) @ Z < 0.82:
                w.plate(p, UP, W.unit(Z + X * 0.5 * math.cos(z / 210)), (57, 12, 62), JADE if abs(k) < 3 and (k + z // 66) % 3 else W.BLUE)
    w.part = "bed"
    for z in range(-960, 780, 84):
        mid = 110 * math.sin(z / 210)
        for e in (-1, 1):
            for k in range(4):
                p = np.array([mid + e * (270 + 84 * k), -622 + 16 * k, z + 0.0])
                if np.linalg.norm(p) < 1090 and W.unit(p) @ Z < 0.82:
                    w.plate(p, W.unit(UP - X * e * 0.2), Z, (79, 18, 79), RUBY if (k * 3 + z // 84) % 9 == 0 else W.BLUE)


def build(w):
    things(w)
    stream(w)
    ice(w)
    w.part = "eyes"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.12, ((24, JADE, 46), (64, W.BLUE, 34), (92, RUBY, 24)))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] < -0.50 else JADE if d[1] > 0.45 + 0.10 * math.sin(6 * math.atan2(d[0], d[2])) else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mitten", "teapot", "boot", "ski", "letter", "eyes", "rim")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Ripples", "cytoplasm": ("Blurryphotograph", "streams"), "sky": "Lattice"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Seal", "element": "Time", "count": 4},
    {"species": "Krill", "element": "Charge", "count": 4},
    {"species": "Narwhal", "element": "Space", "count": 4},
    {"species": "Swift", "element": "Mass", "count": 3},
]
HIVES = []
