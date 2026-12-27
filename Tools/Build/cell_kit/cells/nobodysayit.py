"""A granite quarry, very early in the morning, a long time before anybody had a drill."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "nobodysayit"
SEED = 4639
NAME = "Nobody Say It"
DESCRIPTION = "It was going to be the biggest one ever. It was going to be as tall as thirteen houses, all in one piece, with a point on the top, and it would have been there for always. They did not have a drill. They did not have a chisel that would do it. They had round stones, and you picked up your round stone and you dropped it, and a bit of dust came off, and you did that all day in a ditch next to the man on your left. They did it for most of a year. They had done the top, and they had done both the sides, and it was only holding on underneath. Then it went tick. It was not a very loud tick. Everybody has stopped. Everybody has looked at the crack, and then they have looked at somebody else. The boat is waiting. It has never been moved, it is still there now. The core is his round stone. He is still holding it up. He would like it to be known that he had not let go of it yet."
ORIGIN = {
    "maker": "a king who wanted a very big stone",
    "today": "if it goes tick then stop",
    "needs": "an enormous square stone needle lying on its side in a deep trench with one zigzag crack right across it, dozens of men in two rows along the edges all holding round stones up and all looking at the same place, a quarry cut in tall steps behind them with slots for wedges, awnings on poles, a man with a feather hat and a roll of paper, a water carrier, ropes and rollers laid ready, a long boat waiting, and two very large hands holding up a speckled ball in the middle",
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


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)


def ball_(w):
    """He had not let go of it yet."""
    w.part = "ball"
    def speck(x, y, d):
        v = math.sin(23 * d[0] + 5 * d[1]) * math.sin(19 * d[1] + 7 * d[2]) * math.sin(21 * d[2] + 3 * d[0])
        return RUBY if v > 0.36 else JADE if v < -0.36 else W.BLUE
    coat(w, speck, 1200, 488)
    w.part = "hand"
    side = np.cross(UP, FACE)
    for e in (-1, 1):
        for q in range(4):                                           # fingers round the front
            for i in range(7):
                x = e * (1.66 - 0.19 * i)
                y = 0.36 - 0.25 * q + 0.03 * i
                p, n = spot(FACE, x, y, 548)
                p2, _ = spot(FACE, x - 0.1 * e, y + 0.016, 548)
                w.plate(p, n, p2 - p, (96 - 4 * i, 44, 92), GOLD)
            p, n = spot(FACE, e * 0.50, y, 582)
            w.plate(p, n, side, (46, 14, 44), RUBY)
        for i in range(5):                                           # and a thumb
            p, n = spot(FACE, e * (1.62 - 0.22 * i), 0.70 + 0.012 * i, 548)
            p2, _ = spot(FACE, e * (1.52 - 0.22 * i), 0.705 + 0.012 * i, 548)
            w.plate(p, n, p2 - p, (104, 44, 80), GOLD)


def needle(w):
    """The biggest one ever."""
    w.part = "needle"
    y0 = -800
    N = 17
    for i in range(N):
        t = i / (N - 1)
        z = 720 - 1430 * t
        h = 165 - 45 * t if t < 0.86 else (165 - 45 * 0.86) * max(0.06, (1 - t) / 0.14)
        L = 1430 / (N - 1) * 0.95
        gap = abs(t - 0.36) < 0.02
        for q in range(-1, 2):
            x = q * h * 0.67
            w.plate(np.array([x, y0 + h, z]), UP, Z, (h * 0.62, 26, L), GOLD if not gap else W.BLUE)
        for e in (-1, 1):
            for q in range(2):
                w.plate(np.array([e * h, y0 + h * (0.5 - q), z]), X, Z, (h * 0.9, 24, L), JADE if t < 0.86 else GOLD)
    w.part = "crack"
    for i in range(12):
        x = -190 + 380 * (i + 0.5) / 12
        z = 206 + 44 * (1 if i % 2 else -1)
        w.plate(np.array([x, y0 + 196, z]), UP, np.array([32, 0, 88 * (1 if i % 2 else -1)]) + 0.0, (24, 22, 92), RUBY)


def men(w):
    """They have looked at somebody else."""
    w.part = "men"
    n = 0
    for e in (-1, 1):
        for i in range(8):
            z = 610 - 165 * i
            x = e * (330 + 24 * (i % 2))
            c = np.array([x, -700.0, z])
            if np.linalg.norm(c) > 1010:
                c = c * 1010 / np.linalg.norm(c)
            n += 1
            f = W.unit(np.array([0.0, 0, 206.0]) - np.array([c[0], 0, c[2]]) + 1e-3 * X)
            t = (RUBY, W.BLUE, JADE)[n % 3]
            person(w, c, UP, f, t, k=1.55, arms=((0.6, 1.5), (0.6, 1.5)))
            ball(w, c + UP * 178 + f * 28, 27, UP, GOLD, 20, 9)
    w.part = "boss"
    c = np.array([-600.0, -440.0, 490.0])
    f = W.unit(np.array([0.8, 0, -0.25]))
    person(w, c, UP, f, JADE, k=2.4, arms=((1.0, 0.2), (1.0, 0.9)))
    for q in range(7):
        g = (q - 3) * 0.24
        s = np.cross(UP, f)
        w.plate(c + UP * (262 + 26 * math.cos(g)) + s * 70 * math.sin(g) * 1.2, f, UP * math.cos(g) + s * math.sin(g), (17, 8, 70), RUBY if q % 2 else GOLD)
    w.rod([c + f * 96 + UP * 120, c + f * 110 + UP * 260], 62, 9, 34, W.BLUE, normal=f)
    c = np.array([600.0, -440.0, 470.0])
    person(w, c, UP, W.unit(np.array([-0.8, 0, -0.2])), RUBY, k=2.2, arms=((0.2, 0.8), (0.2, 0.8)))
    w.rod([c + UP * 176 - Z * 110, c + UP * 190, c + UP * 176 + Z * 110], 11, 11, 48, GOLD, normal=UP)
    for e in (-1, 1):
        for q, r_ in enumerate((22, 34, 38, 26)):
            w.ring(c + UP * (112 - 27 * q) + Z * 112 * e, UP, r_, 24, 12, 8, JADE)


def quarry(w):
    w.part = "step"
    for j in range(7):                                               # tall steps
        la0, la1 = -0.62 + 0.25 * j, -0.62 + 0.25 * j + 0.235
        b = 1128 - 30 * (j % 2)
        m = int(math.tau * math.cos(la0) * 1100 / 190)
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m
            for q in range(2):
                d = at(la0 + (la1 - la0) * (q + 0.5) / 2, a)
                if d @ Z > 0.80:
                    continue
                w.plate(d * b, d, np.cross(UP, d), (128, 20, math.tau * math.cos(la0) * 1100 / m * 0.94), W.BLUE if (k + 2 * j) % 9 else (GOLD, RUBY)[j % 2])
            d = at(la0 + 0.02, a)
            if d @ Z < 0.78 and k % 2 == 0:                          # slots for wedges
                w.plate(d * (b - 28), d, UP, (22, 24, 54), JADE)
    w.part = "awning"
    for i, a in enumerate((0.28, 2.86, 3.75, 5.70)):
        c = on_(a, 330, 800)
        s = on_(a + math.pi / 2, 0, 1)
        o = on_(a, 0, 1)
        for q in range(5):
            for r_ in range(2):
                x = 74 * (q - 2)
                w.plate(c + s * x - o * (74 * r_ - 37) + UP * (24 * math.cos(1.2 * (q - 2)) - 24 * r_), W.unit(UP + o * -0.3), s, (70, 8, 70), (RUBY, W.BLUE)[q % 2] if i % 2 else (GOLD, W.BLUE)[q % 2])
        for e in (-1, 1):
            w.rod([c + s * 158 * e - UP * 20, c + s * 158 * e - UP * 210], 10, 10, 60, GOLD, normal=o)
    w.part = "boat"                                                  # it is waiting
    c = np.array([0.0, 640.0, -640.0])
    pts = [c + X * x + UP * (0.0009 * x * x) for x in np.linspace(-330, 330, 13)]
    for q in range(4):
        w.rod([p - UP * (44 * q * (1 - 0.35 * abs(i - 6) / 6)) for i, p in enumerate(pts)], 60, 30, 58, GOLD if q % 2 else RUBY, normal=UP)
    w.rod([c + UP * 40, c + UP * 230], 16, 16, 60, JADE, normal=Z)
    for q in range(4):
        w.plate(c + UP * (75 + 40 * q) + Z * 26, Z, X, (36, 9, 210 - 14 * q), W.BLUE)


def build(w):
    ball_(w)
    needle(w)
    men(w)
    quarry(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball", "hand", "needle", "crack", "men", "boss", "step", "awning", "boat")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Masonry", "cytoplasm": ("Burr", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
