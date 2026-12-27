"""The bottom of a deep round pool, with a very hot thing in it that you must not get out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, choose, line

KEY = "inahurry"
SEED = 3271
NAME = "It Is Only Blue Because It Is Late"
DESCRIPTION = "It is the best blue that there is. Nobody has a paint for it. They have switched all the lights off so that you can see. It is a pool, as deep as a tall house, and the water is so clean that it is hardly there, and down at the bottom there is a sort of a crate with rods in it, all in rows, and round the crate it is blue. You ask the lady if the rods are blue. She says no. Little bits come out of them, and they are going faster than the light is. You say that nothing can go faster than light. She is so pleased. She says that nothing can, in a hurry, in the open. But light has to slow down in the water, the same as you do, and the little bits do not. So they get there first. It is the light being late. That is what the blue is. A man fell in once. He swam ever such a long way round."
ORIGIN = {
    "maker": "a pool, a crate of hot rods, and some bits that will not wait",
    "today": "light can be beaten if it has to wade",
    "needs": "a square crate of tall rods in rows all round the core glowing in the middle of a round dark pool, blue cones and streaks going out from it, a crane and a bridge up at the top, and a ladder with somebody on it",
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

PITCH = 74


def rods(w):
    """All in rows."""
    for a in range(-9, 10):
        for b in range(-9, 10):
            x, z = a * PITCH, b * PITCH
            r = math.hypot(x, z)
            if r > 690 or r < 60 or (abs(a) % 5 == 0 and abs(b) % 5 == 0) or z > 560:
                continue
            tall = 330 - 0.42 * abs(r - 200) + 46 * math.cos(a * 1.3) * math.cos(b * 1.1)
            w.part = "rod"
            for j in range(8):
                y = -840 + 74 * j
                p = np.array([x, y, z])
                if y > -560 + tall * 0.9 - 80 or not 485 < np.linalg.norm(p) < 1140:
                    continue
                w.plate(p, X, UP, (27, 27, 68), W.BLUE if j % 3 else (JADE if (a + b) % 2 else RUBY))
                last = p
            top = np.array([x, min(-560 + tall * 0.9 - 40, -150), z])
            if 490 < np.linalg.norm(top) < 1100:
                w.part = "cap"
                w.plate(top, UP, X, (40, 20, 40), GOLD if (a - b) % 3 else JADE)


def blue(w):
    """They get there first."""
    w.part = "blue"
    for i, d in enumerate(W.fibonacci(170)):
        if d[1] < -0.35 or d @ Z > 0.86:
            continue
        for j in range(6):
            r = 500 + 74 * j + 20 * (i % 4)
            if r < 960 and (i + j) % 5:
                w.plate(d * r, line(d, i), d, (12 + 2 * j, 6, 60), JADE)
    w.part = "cone"                                             # the light being late
    for i, d in enumerate(choose(11, 0.62, lambda d: d[1] > -0.1 and d @ Z < 0.72, 500)):
        u, v = W.tangent_pair(d)
        for j in range(5):
            rad = 24 + 27 * j
            c = d * (1000 - 48 * j)
            w.ring(c, d, rad, 34, 8, 6 + 4 * j, (GOLD, RUBY)[i % 2], fill=0.86)
        w.plate(d * 1050, u, d, (20, 20, 46), JADE)


def pool(w):
    w.part = "pool"
    for j in range(23):
        y = -1020 + 90 * j
        r = min(1010.0, math.sqrt(max(0, 1140 ** 2 - y * y)))
        if r < 300:
            continue
        n = int(math.tau * r / 92)
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            p = o * r + UP * y
            if W.unit(p) @ Z > 0.80:
                continue
            w.plate(p, -o, UP, (math.tau * r / n * 0.95, 14, 86), RUBY if j in (18, 19) and k % 2 else GOLD if j % 6 == 4 and k % 9 == 0 else W.BLUE)
    w.part = "bridge"                                           # she is so pleased
    for z in (-70, 0, 70):
        for x in range(-900, 901, 66):
            p = np.array([x, 700.0, z - 200])
            if np.linalg.norm(p) < 1130:
                w.plate(p, UP, X, (64, 14, 60), GOLD if z else W.BLUE)
    for z in (-300, -100):
        for x in range(-840, 841, 66):
            for y in (735, 770):
                p = np.array([x, y, z])
                if np.linalg.norm(p) < 1130:
                    w.plate(p, Z, UP if y == 735 else X, (9, 9, 52), RUBY)
    w.part = "hook"
    limb(w, [np.array([240, 680, -200.0]), np.array([240, 330, -330.0])], 9, GOLD, 30)
    limb(w, [np.array([240, 320, -330.0]), np.array([280, 270, -330.0]), np.array([240, 230, -330.0]), np.array([205, 262, -330.0])], 15, RUBY, 20)
    w.part = "lady"
    person(w, np.array([-190.0, 712, -160]), UP, Z, RUBY, k=1.6, arms=((0.9, 0.9), (0.5, -0.5)))
    person(w, np.array([-60.0, 712, -160]), UP, W.unit(Z - X * 0.5), JADE, k=1.1)
    w.part = "swimmer"                                          # ever such a long way round
    p, f, u, s = loose(np.array([-640.0, 330, 470]), UP, W.unit(X + Z * 0.55))
    limb(w, [p(-70, 0, 0), p(0, 6, 0), p(56, 10, 0)], 30, GOLD, 24)
    ball(w, p(96, 26, 0), 25, u, JADE, 18, 8)
    for e in (-1, 1):
        limb(w, [p(50, 8, 26 * e), p(90, 34 * e, 60 * e), p(140, 20 * e, 70 * e)], 10, JADE, 20)
        limb(w, [p(-70, 0, 14 * e), p(-120, 14 * e, 22 * e), p(-170, -10 * e, 28 * e)], 12, RUBY, 22)


def build(w):
    blue(w)
    rods(w)
    pool(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if (int(6 * d[0] + 30) + int(6 * d[2] + 30)) % 2 and d[1] > -0.2 else RUBY if d[1] < -0.65 else GOLD if abs(d[1] + 0.3) < 0.05 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        f = math.tau * (k + 0.5) / 28
        o = X * math.cos(f) + Z * math.sin(f)
        if o @ Z < 0.75:
            w.sow(o * 980 + UP * (-200 + 380 * (k % 2)), -o, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "swimmer", "lady", "hook", "cone", "cap", "blue")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Cutlery", "cytoplasm": ("Helix", "streams"), "sky": "Wellshaft"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Salp", "element": "Mass", "count": 4},
    {"species": "Comet", "element": "Time", "count": 4},
    {"species": "Copepod", "element": "Charge", "count": 3},
    {"species": "Angelfish", "element": "Space", "count": 4},
    {"species": "Eel", "element": "Mass", "count": 3},
]
HIVES = []
