"""Under the long table at a wedding, where there is a lot going on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "theygettothetop"
SEED = 4733
NAME = "They Will Notice When They Get to the Top"
DESCRIPTION = "It is a different party under here. There is a tablecloth all the way round, down to about the ankles, and past the bottom of it there is nothing but shoes. The brown ones have been polished. The black ones are too big and have paper in the toes. The gold ones hurt, and she has taken one off and put her foot on top of it. Two shoes that did not arrive together are standing very close. There are three children in here, and a dog, and a jug. They have been here since the soup. Everybody is making a speech up there, you can hear it through the wood, it goes mumble mumble and then all of the shoes laugh. The core is the top of the cake. It is the little one, with the two sugar people on it, and it went off the back of the table very quietly, on a napkin, while they were all looking at the bride. There are four layers left. They will cut the bottom one first. There is plenty of time."
ORIGIN = {
    "maker": "three children, a dog and a napkin",
    "today": "if they are looking at the bride then pull",
    "needs": "the underneath of a long table with a cloth hanging down in deep folds all the way round, a pattern along its hem, wooden boards and crossed legs overhead, and below the hem a ring of shoes and ankles of every kind, a high heel kicked off, two pairs very close together, three children, a spotted dog with its tongue out, a jug, spoons, dropped grapes and a lost ring, and in the middle the top of a wedding cake with swags of icing, cherries, a bite out of it, and two sugar people",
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


def cake(w):
    """There are four layers left."""
    w.part = "icing"
    bite = W.unit(FACE + 0.62 * X + 0.20 * UP)
    def ice(x, y, d):
        if d @ bite > 0.915:
            return None
        if y > 0.62 + 0.10 * math.cos(9 * x):
            return RUBY                                              # it has run down a bit
        return W.BLUE if y > -0.40 or y < -0.72 else JADE
    coat(w, ice, 1050, 492)
    w.part = "crumb"                                                 # the bite, and what is inside
    a, b = W.tangent_pair(bite)
    for R, n, t in ((0.10, 4, GOLD), (0.22, 9, RUBY), (0.33, 14, GOLD)):
        for k in range(n):
            g = math.tau * k / n
            d = W.unit(bite + (a * math.cos(g) + b * math.sin(g)) * R)
            w.plate(d * (478 + 34 * R), d, UP + 0.3 * a, (58, 16, 62), t)
    w.part = "swag"
    N = 8
    for k in range(N):
        a0 = math.tau * k / N + math.pi / 2 - math.pi / 8
        P = []
        for q in range(7):
            f = q / 6
            d = at(0.36 - 0.40 * math.sin(math.pi * f), a0 + math.tau / N * f)
            P.append(d * 520)
        if not any(W.unit(p) @ bite > 0.90 for p in P):
            w.rod(P, 66, 30, 50, GOLD if k % 2 else JADE, normal=W.unit(P[3]))
        d = at(0.38, a0)
        if d @ bite < 0.90:
            ball(w, d * 526, 52, UP, RUBY, 24, 10)
    for k in range(28):                                              # piped round the bottom
        d = at(-0.56, math.tau * k / 28)
        w.plate(d * 520, d, UP, (74, 40, 92), GOLD if k % 2 else W.BLUE)
    w.part = "couple"                                                # made of sugar
    for e, c in ((-1, JADE), (1, W.BLUE)):
        person(w, UP * 500 + X * 62 * e, UP, W.unit(Z + X * -0.3 * e), c, legs=c, k=2.0, arms=((0.7, 0.2), (0.9, -0.2)))
    w.ring(UP * 684 + X * 66, UP, 27, 15, 9, 8, W.BLUE)
    w.rod([UP * 690 - X * 66, UP * 742 - X * 66], 36, 36, 50, RUBY, normal=Z)


HEM = -330


def cloth(w):
    """Down to about the ankles."""
    w.part = "fold"
    N = 54
    for k in range(N):
        a = math.tau * (k + 0.5) / N
        if math.sin(a) > 0.86:
            continue
        for q in range(8):
            y = HEM + 40 + 112 * q + 14 * math.sin(3 * a)
            R = min(math.sqrt(max(0, 1140 ** 2 - y * y)), 1100) - 30 - 34 * (k % 3 == 1) * (1 - 0.06 * q)
            t = W.BLUE
            h = abs(k % 6 - 3)                                       # points all along the hem, and a rose over each
            if q <= h:
                t = GOLD if q == h else RUBY
            elif k % 6 == 3 and q in (5, 7) or k % 6 in (2, 4) and q == 6:
                t = JADE
            w.plate(on_(a, y, R), on_(a, -90 if y < 0 else y * 0.8, 1000), UP, (math.tau * R / N * 0.90, 13, 106), t)


def table(w):
    w.part = "board"
    for i in range(-6, 7):
        x = 108 * i
        for j in range(-5, 6):
            z = 150 * j
            y = math.sqrt(max(0.0, 1090 ** 2 - x * x - z * z))
            if y < 640:
                continue
            y = min(y, 900 + 10 * ((i * 7 + j) % 3))
            w.plate(np.array([x, y, z]), UP, Z, (100, 18, 143), GOLD if i % 3 else JADE)
    w.part = "trestle"
    for e in (-1, 1):
        for q in (-1, 1):
            w.rod([np.array([330.0 * q, 850, 560 * -1 + 330 * (e > 0) * 0 + 0.0]) if e < 0 else np.array([640.0 * q, 640, -380]), np.array([-330.0 * q, 640 - 40 * q, -600]) if e < 0 else np.array([700.0 * q, -300, -560])], 52, 40, 72, RUBY, normal=Z)


def shoe(w, c, fwd, t, kind, k=1.0, leg=W.BLUE):
    """kind 0 a boot, 1 a high heel, 2 a small round one."""
    up = W.unit(-c * np.array([0.25, 0, 0.25]) + UP * 700)
    p, f, u, s = loose(c, up, fwd)
    if kind == 1:
        w.rod([p(-52 * k, 70 * k), p(-10 * k, 52 * k), p(40 * k, 14 * k), p(100 * k, 10 * k)], 44 * k, 17 * k, 36 * k, t, normal=u, taper=lambda q: 1.1 - 0.5 * abs(q - 0.6))
        w.rod([p(-58 * k, 58 * k), p(-52 * k, -4 * k)], 13 * k, 13 * k, 34 * k, t, normal=f)
        if leg is not None:
            limb(w, [p(-40 * k, 88 * k), p(-46 * k, 190 * k), p(-60 * k, 300 * k)], 22 * k, leg, 34 * k, lambda q: 0.7 + 0.6 * q)
    else:
        for x, h, b in ((-50, 40, 50), (0, 38, 56), (50, 28, 60), (96, 22, 46)):
            w.plate(p(x * k, h / 2 * k + 8), u, f, (b * k, h * k, 46 * k), t)
        w.rod([p(-74 * k, 0), p(118 * k, 0)], 64 * k, 11 * k, 48 * k, GOLD if t != GOLD else RUBY, normal=u)
        if kind == 0:
            for q in range(3):
                w.rod([p((14 + 24 * q) * k, (52 - 5 * q) * k, -24 * k), p((14 + 24 * q) * k, (52 - 5 * q) * k, 24 * k)], 9 * k, 9 * k, 24 * k, W.BLUE, normal=u)
        if leg is not None:
            limb(w, [p(-34 * k, 66 * k), p(-36 * k, 180 * k), p(-38 * k, 300 * k)], (30 if kind == 0 else 21) * k, leg, 36 * k)


def shoes(w):
    """And then all of the shoes laugh."""
    w.part = "shoe"
    n = 0
    m = 19
    for i in range(m):
        a = math.tau * (i + 0.5) / m
        if math.sin(a) > 0.80:
            continue
        o = on_(a, 0, 1)
        kind = (0, 1, 0, 2, 1)[i % 5]
        t = (JADE, GOLD, RUBY, W.BLUE, RUBY, JADE)[i % 6]
        L = (W.BLUE, W.BLUE, JADE, RUBY, GOLD)[i % 5] if kind != 1 else W.BLUE
        if L == t:
            L = W.BLUE
        g = on_(a + math.pi / 2, 0, 1)
        for e in (-1, 1):
            c = o * (850 + 16 * e * (i % 2)) + g * 62 * e + UP * -650
            shoe(w, c, W.unit(-o + g * 0.22 * e), t, kind, 1.12, L)
    w.part = "kicked"                                                # it hurts
    shoe(w, np.array([-250.0, -770.0, 620.0]), W.unit(np.array([0.8, 0, 0.4])), GOLD, 1, 1.4, None)


def child(w, c, up, fwd, t, k, arms, hair):
    person(w, c, up, fwd, t, k=k, arms=arms)
    p, f, u, s = loose(c, up, fwd)
    ball(w, p(-1 * k, 88 * k), 12.5 * k, u, hair, 12 * k, 6 * k, skip=lambda q: q @ f > 0.2)


def party(w):
    w.part = "child"
    child(w, np.array([370.0, -660.0, 640.0]), W.unit(np.array([-0.12, 0.95, 0.1])), W.unit(np.array([-0.8, 0.2, -0.3])), RUBY, 2.3, ((1.3, 0.9), (1.2, 0.6)), JADE)
    child(w, np.array([-420.0, -680.0, 580.0]), W.unit(np.array([0.1, 0.95, 0.1])), W.unit(np.array([0.8, 0.2, -0.3])), JADE, 2.1, ((1.3, 0.9), (0.5, 1.4)), RUBY)
    child(w, np.array([560.0, -640.0, 400.0]), W.unit(np.array([-0.2, 0.95, 0.1])), W.unit(np.array([-0.9, 0, 0.1])), GOLD, 1.7, ((1.2, 0.2), (0.2, 1.4)), RUBY)
    w.part = "dog"
    p, f, u, s = loose(np.array([40.0, -700.0, 690.0]), W.unit(np.array([0, 0.95, 0.2])), W.unit(np.array([0.55, 0, 0.84])))
    limb(w, [p(-60, 40), p(-10, 80), p(26, 130)], 40, W.BLUE, 28, lambda t: 1.15 - 0.3 * t)
    ball(w, p(44, 184), 44, u, lambda o: RUBY if o @ s > 0.35 else W.BLUE, 24, 11)
    ball(w, p(92, 172), 22, u, W.BLUE, 17, 8)
    ball(w, p(116, 180), 9, u, RUBY, 9, 5)
    w.rod([p(100, 150), p(112, 118)], 17, 7, 20, GOLD, normal=f)
    for e in (-1, 1):
        w.rod([p(40, 212, 38 * e), p(44, 180, 60 * e), p(48, 146, 58 * e)], 32, 11, 30, RUBY, normal=s)
        ball(w, p(80, 200, 17 * e), 8, u, GOLD, 9, 5)
        limb(w, [p(36, 96, 26 * e), p(48, 14, 28 * e)], 14, W.BLUE, 26)
    w.rod([p(-90, 34), p(-140, 60), p(-150, 116)], 16, 16, 30, W.BLUE, normal=s)
    w.part = "jug"
    p, f, u, s = loose(np.array([-190.0, -800.0, 480.0]), UP, X)
    for y, r in ((0, 38), (30, 54), (62, 58), (94, 44), (122, 34)):
        w.ring(p(0, y), u, r, 28, 11, 12, JADE)
    w.rod([p(-40, 116), p(-92, 96), p(-88, 40), p(-54, 26)], 14, 14, 30, JADE, normal=s)
    w.part = "dropped"
    r = np.random.default_rng(8)
    for i in range(16):
        a = 0.1 + 0.19 * i
        ball(w, on_(a, -800 + r.uniform(-20, 20), 560 + r.uniform(-70, 70)), 17, UP, (RUBY, JADE)[i % 2], 15, 7)
    for i in range(5):
        a = 3.5 + 0.55 * i
        p, f, u, s = loose(on_(a, -790, 620), UP, on_(a + 0.8, 0, 1))
        w.rod([p(-60, 0), p(30, 0)], 11, 8, 44, GOLD, normal=u)
        w.plate(p(56, 0), u, f, (36, 9, 48), GOLD)
    w.part = "ring"                                                  # it is over here, if anybody asks
    p, f, u, s = loose(np.array([200.0, -830.0, 560.0]), W.unit(np.array([0.3, 0.5, 0.8])), X)
    w.ring(p(0, 0), u, 34, 14, 12, 12, GOLD)
    w.plate(p(0, 0) + s * 46, s, f, (22, 22, 22), W.BLUE)


def build(w):
    cake(w)
    party(w)
    shoes(w)
    table(w)
    cloth(w)
    w.part = "floor"
    courses(w, lambda d, i, k: W.BLUE if (i + k) % 2 else JADE, lo=-math.pi / 2, hi=-0.86, base=1130, tall=112, wide=112)
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "icing", "crumb", "swag", "couple", "fold", "board", "trestle", "shoe", "kicked", "child", "dog", "jug", "dropped", "ring")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Weddingcake", "membrane": "Conga", "cytoplasm": ("Valentine", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
