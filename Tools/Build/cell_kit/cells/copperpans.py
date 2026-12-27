"""A cave in a hill with white walls and copper pans all over the ceiling, at one in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "copperpans"
SEED = 4673
NAME = "The Skirt Is Still Going"
DESCRIPTION = "It is a house, really. There is a door and a chimney, and the rest of it is hill. They paint it white every spring, and it gets a bit smaller every spring, because of the paint. All the pans hang on the ceiling. There is nowhere else to put them. Then somebody's uncle sits down with a guitar, and somebody's cousin starts to clap, but not when you think that he is going to, and an aunt who was doing the washing up dries her hands and stands in the middle and looks at the floor as if it had said something. And then she lets it have it. Her feet go faster than you can hear. The pans are all ringing. Everybody has pulled in their toes. The core is the skirt. It has got eleven rows of frills, and she turned round once and stopped dead, with one arm up. The skirt has not stopped. It has not been told. It is going round for the third time and it is having a lovely night."
ORIGIN = {
    "maker": "a hill, some whitewash and somebody's aunt",
    "today": "if the pans are ringing then pull in your toes",
    "needs": "a small round white cave room with a great many shiny copper pans and lids and ladles hanging over the whole of its ceiling, chairs with rush seats all round the edge with people clapping on them, two men bent over guitars, a girl with castanets, plates on the wall, a string of peppers, an open fire, a door with a blue curtain, and in the middle an enormous skirt with row upon row of frills swinging out, and the dancer on top of it with a flower in her hair and one arm up",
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


def skirt(w):
    """It has not been told."""
    w.part = "skirt"
    for j in range(11):                                              # eleven rows of frills
        la = 0.98 - 0.205 * j
        R = 482 * math.cos(la)
        y = 482 * math.sin(la)
        n = max(8, int(4 + 15 * math.cos(la)))
        m = n * 4
        t = RUBY if j % 2 == 0 else GOLD if j % 4 == 1 else JADE
        for k in range(m):
            a = math.tau * k / m + 0.16 * j
            wave = math.sin(n * (a - 0.16 * j) + 0.9 * j)
            d = at(la, a)
            out = 26 + 24 * wave
            tang = np.cross(UP, on_(a, 0, 1))
            w.plate(d * 496 + d * out - UP * 12, W.unit(d + 0.75 * math.cos(n * (a - 0.16 * j) + 0.9 * j) * tang + UP * 0.35), W.unit(np.cross(tang, d) * 1.0 + 0.35 * tang), (math.tau * R / m * 1.0, 12, 88), t)
    w.part = "aunt"
    limb(w, [UP * 520, UP * 590, UP * 672], 64, GOLD, 40, taper=lambda t: 0.72 + 0.35 * t)
    limb(w, [UP * 690, UP * 724], 24, W.BLUE, 24)
    ball(w, UP * 772 + FACE * 6, 50, UP, W.BLUE, 25, 12)
    ball(w, UP * 806 - FACE * 36, 34, UP, RUBY, 23, 11)
    p = UP * 806 + X * 48 + Z * 24
    for q in range(6):
        g = math.tau * q / 6
        w.plate(p + (UP * math.cos(g) + Z * math.sin(g)) * 20, X, UP * math.cos(g) + Z * math.sin(g), (20, 9, 24), RUBY)
    w.plate(p + X * 6, X, UP, (15, 12, 15), GOLD)
    limb(w, [UP * 668 + X * 58, UP * 760 + X * 134, UP * 870 + X * 96], 19, W.BLUE, 32)
    limb(w, [UP * 668 - X * 58, UP * 610 - X * 146, UP * 640 - X * 210], 19, W.BLUE, 32)
    for c, o in ((UP * 896 + X * 80, UP - X * 0.5), (UP * 652 - X * 236, -X + UP * 0.4)):
        for q in (-1, 0, 1):
            w.plate(c + X * 0, Z, W.unit(o + X * 0.4 * q), (10, 11, 48), GOLD)


def pan(w, c, n, k, t, handle):
    a, b = W.tangent_pair(n)
    for R in (62, 36):
        w.ring(c, n, R * k, 24 * k if R > 50 else 11, 25 * k, max(7, int(math.tau * R / 34)), t)
    o = a * math.cos(handle) + b * math.sin(handle)
    w.rod([c + o * 78 * k, c + o * 200 * k], 14 * k, 10, 56 * k, W.BLUE, normal=n)
    w.ring(c + o * 212 * k, n, 11 * k, 9, 8 * k, 6, t)


def kitchen(w):
    """There is nowhere else to put them."""
    w.part = "pan"
    n = 0
    for i, d in enumerate(W.fibonacci(150)):
        if d[1] < 0.20 or d @ Z > 0.76:
            continue
        n += 1
        pan(w, d * (1010 + 30 * (n % 2)), -d, 0.92 + 0.42 * ((n * 0.618) % 1), (GOLD, RUBY, GOLD, RUBY, JADE)[n % 5], 1.9 * n)
    w.part = "white"
    courses(w, lambda d, i, k: W.BLUE, base=1148, tall=104, wide=138, hole=lambda d: d @ HEARTH > 0.952 or d @ DOOR > 0.955)
    for c, R, t in ((HEARTH, 316, RUBY), (DOOR, 306, RUBY)):
        w.part = "arch"
        s = W.unit(np.cross(UP, c))
        v = np.cross(c, s)
        for k in range(17):
            g = math.tau * (k + 0.5) / 17
            o = s * math.cos(g) + v * math.sin(g)
            w.plate(c * 1040 + o * R * 0.94, -c, np.cross(c, o), (56, 34, math.tau * R / 17 * 0.86), t if k % 2 else GOLD)
    s = W.unit(np.cross(UP, HEARTH))
    w.part = "fire"
    for i in range(5):
        x = 62 * (i - 2)
        w.rod([HEARTH * 1010 + s * x - UP * 190, HEARTH * 1010 + s * (x + 20 * (-1) ** i) - UP * 90, HEARTH * 1010 + s * x + UP * (10 + 54 * (i % 2) - 30 * abs(i - 2))], 46, 16, 72, GOLD if i % 2 else RUBY, normal=HEARTH, taper=lambda t: 1.15 - 0.95 * t)
    s = W.unit(np.cross(UP, DOOR))
    w.part = "curtain"
    for i in range(-3, 4):
        w.rod([DOOR * 1040 + s * 70 * i + UP * 220, DOOR * 1030 + s * (70 * i + 20) , DOOR * 1040 + s * (70 * i + 34 * (i > 0)) - UP * 230], 58, 13, 118, RUBY if i % 2 else W.BLUE, normal=DOOR)


HEARTH = at(-0.12, 3.62)
DOOR = at(-0.10, 5.78)


def family(w):
    n = 0
    for i in range(13):
        a = 2.70 + 4.02 * i / 12
        if abs(((a - 3.62 + math.pi) % math.tau) - math.pi) < 0.16 or abs(((a - 5.78 + math.pi) % math.tau) - math.pi) < 0.16:
            continue
        n += 1
        c = on_(a, -600, 760)
        o = W.unit(-on_(a, 0, 1))
        p, f, u, s = loose(c, UP, o)
        w.part = "chair"
        w.plate(p(0, 66), u, s, (74, 13, 78), GOLD)
        for e in (-1, 1):
            w.rod([p(-34, 0, 34 * e), p(-38, 176, 34 * e)], 10, 10, 56, JADE, normal=f)
            w.rod([p(34, 0, 34 * e), p(34, 58, 34 * e)], 10, 10, 54, JADE, normal=f)
        w.plate(p(-38, 150), f, s, (22, 10, 60), JADE)
        w.part = "folk"
        t = (RUBY, W.BLUE, JADE)[n % 3]
        limb(w, [p(-6, 82), p(-4, 160)], 32, t, 30)
        ball(w, p(0, 202), 25, u, GOLD, 20, 9)
        for e in (-1, 1):
            w.rod([p(0, 82, 16 * e), p(56, 78, 18 * e), p(62, 10, 18 * e)], 18, 18, 38, W.BLUE if t != W.BLUE else RUBY, normal=s)
        if n % 4 == 1:
            w.part = "guitar"
            for x, R in ((-44, 44), (26, 34)):
                w.ring(p(62, 122, x), f, R, 26, 17, 12, GOLD)
                w.plate(p(74, 122, x), f, u, (R * 1.15, 9, R * 1.15), RUBY)
            w.rod([p(66, 128, 66), p(66, 152, 190)], 15, 11, 52, W.BLUE, normal=f)
        else:
            for e in (-1, 1):
                w.rod([p(0, 146, 32 * e), p(42, 124, 34 * e), p(76, 150, 9 * e)], 12, 12, 32, t, normal=u)
    w.part = "pepper"
    for a in (0.42, 2.72):
        for i in range(11):
            c = on_(a, 190 - 46 * i, 930)
            o = on_(a, 0, 1)
            s = np.cross(UP, o)
            for e in (-1, 1):
                w.plate(c + s * 24 * e, o, W.unit(-UP + s * 0.8 * e), (17, 14, 54), RUBY if i % 3 else JADE)


def build(w):
    skirt(w)
    family(w)
    kitchen(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "skirt", "aunt", "pan", "white", "arch", "fire", "curtain", "chair", "folk", "guitar", "pepper")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Beads", "cytoplasm": ("Samara", "whorl"), "sky": "Hearth"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Firefly", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
