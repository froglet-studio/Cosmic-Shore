"""A long low shed by the sea, full of barrels that are not doing anything, and it takes them eighteen years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "angelsshare"
SEED = 4877
NAME = "The Angels Have Had Some of This"
DESCRIPTION = "Nobody has ever stolen any. That is what they say. There are nine thousand barrels in here, and a man called Hamish has got the only key, and he wears it on a string. He goes round with a small hammer, and he taps each one, and listens, and writes down how full it is. It is always a bit less. It is two in every hundred, every year, and it has gone out through the wood, and up, and there is not a mark on the floor. It is the angels, he says. They have to have their share. There is no need to go on about it. There is a smell in here like a Christmas cake that has been left on a boat. The walls have gone black. Outside, all of the trees have gone black as well. The core is the oldest barrel. It has been in since before Hamish was. He will not look up, he makes a point of it, but he always puts out a glass. There are eleven of them on the beams tonight. One has lost a shoe. One of them keeps on starting a song."
ORIGIN = {
    "maker": "some barley, some rain and a very long wait",
    "today": "if you wait then it will be better and there will be less of it",
    "needs": "a long dark shed with rows and rows of banded barrels lying on their sides on wooden rails in three storeys, their round ends all with a mark on them, beams overhead with eleven angels sitting and lying on them, one with a glass, one asleep with a wing hanging down, one singing, haloes at all angles, one shoe on the floor, a man with a hammer and a book, a wisp going up from every barrel, a cat, a black tree at the window, and in the middle the oldest barrel, bound with iron, with a tap in it and a glass underneath",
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


def oldest(w):
    """It has been in since before Hamish was."""
    a = W.unit(np.cross(UP, FACE))
    b = np.cross(FACE, a)
    w.part = "stave"
    N = 30
    for k in range(N):
        g = math.tau * k / N
        o = a * math.cos(g) + b * math.sin(g)
        for q in range(9):
            r = 0.62 + (math.pi - 1.24) * (q + 0.5) / 9
            d = W.unit(FACE * math.cos(r) + o * math.sin(r))
            if q in (1, 3, 5, 7):
                continue
            w.plate(d * 492, d, np.cross(np.cross(FACE, d), d), (math.tau * 492 * math.sin(r) / N * 0.90, 16, 98), RUBY if k % 5 == 0 else W.BLUE)
    w.part = "hoop"
    for q in (1, 3, 5, 7):
        r = 0.62 + (math.pi - 1.24) * (q + 0.5) / 9
        n = int(math.tau * 508 * math.sin(r) / 66)
        for k in range(n):
            g = math.tau * k / n
            o = a * math.cos(g) + b * math.sin(g)
            d = W.unit(FACE * math.cos(r) + o * math.sin(r))
            w.plate(d * 508, d, np.cross(FACE, o), (82, 26, 61), GOLD if q in (1, 7) else JADE)
    w.part = "end"                                                   # its round face
    for i in range(-7, 8):
        for j in range(-4, 5):
            x, y = 42.0 * i, 78.0 * j
            if math.hypot(x, y) < 282 and not (abs(x) < 50 and -150 < y < -50):
                w.plate(FACE * 452 + a * x + b * y, FACE, b, (38, 18, 73), W.BLUE if (i + j) % 6 else RUBY)
    w.ring(FACE * 470, FACE, 312, 40, 30, 40, GOLD)
    w.part = "mark"                                                  # eighteen, twice over, in strokes
    for q in range(6):
        w.plate(FACE * 474 + a * (-130 + 52 * q) + b * 96, FACE, b if q % 5 else W.unit(b + a * 0.4), (19, 16, 112), JADE)
    w.part = "tap"
    c = FACE * 470 - b * 96
    w.rod([c, c + FACE * 80, c + FACE * 124 - b * 26, c + FACE * 128 - b * 74], 40, 40, 38, GOLD, normal=a)
    w.rod([c + FACE * 78 + b * 24, c + FACE * 78 + b * 82], 24, 24, 30, GOLD, normal=a)
    w.plate(c + FACE * 78 + b * 92, b, a, (28, 18, 96), RUBY)
    g = FACE * 600 - b * 330
    for y, R in ((0, 40), (16, 14), (46, 12), (76, 38), (104, 52), (132, 54)):
        w.ring(g + b * y, b, R, 25, 9, max(6, int(math.tau * R / 28)), JADE if y > 60 else W.BLUE)


def cask(w, c, go, R, L, t, i):
    """Asleep on its side; go points out of the end that you see."""
    go = W.unit(go)
    n = 12
    for q, (h, r) in enumerate(((-0.42, 0.86), (-0.14, 0.99), (0.14, 0.99), (0.42, 0.86))):
        w.ring(c + go * h * L, go, R * r, L * 0.255, 12, n, t if q in (1, 2) else (GOLD if t != GOLD else JADE))
    for x in (-1, 0, 1):
        w.plate(c + go * L * 0.50 + np.cross(go, UP) * R * 0.50 * x, go, UP, (R * 0.46, 9, R * (1.42 if x == 0 else 1.08)), W.BLUE)
    if i % 3 == 0:
        w.plate(c + go * (L * 0.50 + 12), go, UP, (R * 0.26, 8, R * 0.55), GOLD if t != GOLD else JADE)


def shed(w):
    w.part = "cask"
    n = 0
    for j, (y, R) in enumerate(((-390, 900), (-170, 965), (50, 975))):
        m = 24
        for i in range(m):
            a = math.tau * (i + 0.5) / m
            if math.sin(a) > 0.76:
                continue
            n += 1
            cask(w, on_(a, y, R), -on_(a, 0, 1), 94, 190, (RUBY, W.BLUE, JADE, W.BLUE, GOLD, W.BLUE)[n % 6], n)
    w.part = "rail"
    for y in (-498, -280, -60):
        for r_ in (850, 960):
            R = min(r_ + (30 if y > -400 else -30), math.sqrt(1110 ** 2 - y * y))
            for i in range(64):
                a = math.tau * i / 64
                if math.sin(a) < 0.76:
                    w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (34, 18, math.tau * R / 64 * 0.93), RUBY)
    w.part = "beam"
    for i in range(7):
        z = -630 + 190 * i
        y = 480 + 40 * (i % 2)
        L = math.sqrt(max(0, 1090 ** 2 - y * y - z * z))
        if L > 200:
            w.rod([np.array([-L, y - 60.0, z]), np.array([0, y + 60.0, z]), np.array([L, y - 60.0, z])], 46, 40, 92, GOLD if i % 2 else JADE, normal=UP)
    w.part = "roof"                                                  # it has all gone black
    courses(w, lambda d, i, k: W.BLUE, lo=0.10, base=1148, tall=88, wide=94, hole=lambda d: d @ PANE > 0.955)
    courses(w, lambda d, i, k: W.BLUE, lo=-1.38, hi=-0.50, base=1144, tall=90, wide=94)
    w.part = "pane"
    a, b = W.tangent_pair(PANE)
    for k in range(4):
        g = math.tau * k / 4 + math.pi / 4
        o = a * math.cos(g) + b * math.sin(g)
        for q in (-1, 0, 1):
            w.plate(PANE * 1075 + o * 232 + np.cross(PANE, o) * 158 * q, o, np.cross(PANE, o), (72, 30, 150), RUBY)
    w.part = "tree"
    P = [PANE * 1100 - b * 210, PANE * 1100 - b * 90 + a * 20, PANE * 1100 + b * 10]
    w.rod(P, 34, 16, 60, JADE, normal=PANE)
    for q in range(5):
        g = 0.5 + 0.55 * q
        o = a * math.cos(g) + b * math.sin(g)
        w.rod([P[-1] + o * 14, P[-1] + o * 90, P[-1] + o * 150 + b * 14], 20, 12, 50, JADE, normal=PANE, taper=lambda t: 1.2 - 0.8 * t)


PANE = W.unit(np.array([0.74, 0.62, -0.26]))


def angel(w, c, up, fwd, t, k=1.7, lie=False, glass=False, droop=0.0, sing=False):
    p, f, u, s = loose(c, up, fwd)
    P = lambda a, b, z=0.0: p(a * k, b * k, z * k)
    if lie:
        limb(w, [P(-40, 14), P(0, 18), P(34, 18)], 17 * k, t, 18 * k, lambda q: 1.3 - 0.4 * q)
        h = (58, 24)
        sh = (22, 24)
    else:
        limb(w, [P(0, 0), P(0, 30), P(2, 58)], 17 * k, t, 18 * k, lambda q: 1.35 - 0.5 * q)
        for e in (-1, 1):
            limb(w, [P(6, 2, 9 * e), P(34, 2, 10 * e), P(38, -34, 10 * e)], 6.5 * k, W.BLUE, 18 * k)
        h = (6, 78)
        sh = (0, 50)
    ball(w, P(*h), 14 * k, u, GOLD if t != GOLD else JADE, 14 * k, 6 * k)
    w.ring(P(h[0] - 3, h[1] + 24, 5 * droop), W.unit(u + f * 0.35 + s * droop), 17 * k, 5 * k, 5 * k, 11, GOLD)
    for e in (-1, 1):
        for q in range(5):
            g = 0.95 - 0.38 * q - (1.5 if droop and e == 1 else 0)
            o = s * e * math.cos(g) + u * math.sin(g)
            b = P(sh[0] - 14, sh[1], 13 * e)
            w.rod([b + o * 12 * k, b + o * (46 - 3 * q) * k, b + o * (84 - 8 * q) * k], 15 * k, 5 * k, 34 * k, W.BLUE if q % 2 else (JADE if t != JADE else RUBY), normal=f, taper=lambda x: 0.75 + 0.35 * x)
        a = (38, 66, 12 * e) if (glass and e == 1) or sing else (22, 26, 16 * e)
        if not lie:
            w.rod([P(4, 52, 15 * e), P(18, 40 if not sing else 54, 20 * e), P(*a)], 8 * k, 8 * k, 20 * k, t, normal=u)
    if glass:
        for y, R in ((0, 7), (12, 11), (22, 12)):
            w.ring(P(42, 72 + y, 12), u, R * k, 9 * k, 4 * k, 7, JADE if t != JADE else GOLD)
    if sing:
        for q in range(4):
            a = P(34 + 24 * q, 92 + 13 * math.sin(2 * q))
            ball(w, a, 8 * k, u, RUBY if q % 2 else GOLD, 10, 5)
            w.rod([a + s * 8 * k, a + s * 8 * k + u * 32 * k], 4 * k, 4 * k, 24 * k, RUBY if q % 2 else GOLD, normal=f)


def company(w):
    """There are eleven of them on the beams tonight."""
    w.part = "angel"
    S = ((-560, 512, 320, (0.8, 0, 0.6), RUBY, dict(glass=True)), (560, 512, 320, (-0.8, 0, 0.6), JADE, dict(droop=0.6)), (-300, 570, 500, (0.3, 0, 1), GOLD, dict(lie=True, droop=0.5)),
         (300, 560, 500, (-0.4, 0, 1), RUBY, dict(sing=True)), (-760, 440, 130, (0.9, 0, 0.4), JADE, dict()), (760, 440, 130, (-0.9, 0, 0.4), GOLD, dict(glass=True)),
         (-420, 570, -440, (0.6, 0, 0.8), RUBY, dict(glass=True)), (420, 570, -440, (-0.6, 0, 0.8), JADE, dict(sing=True)), (0, 610, -640, (0, 0, 1), GOLD, dict(glass=True)),
         (-180, 720, 300, (0.2, 0, 1), JADE, dict(droop=0.5)), (190, 730, 300, (-0.2, 0, 1), RUBY, dict(glass=True)))
    for x, y, z, f, t, k in S:
        angel(w, np.array([x, y, z], float), UP, W.unit(np.array(f, float)), t, 1.75, **k)
    w.part = "hamish"                                                # he makes a point of it
    c = np.array([-400.0, -720.0, 610.0])
    g = W.unit(np.array([-0.7, 0, -0.5]))
    person(w, c, UP, g, JADE, legs=RUBY, k=2.3, arms=((1.2, 0.5), (0.7, 0.2)))
    w.rod([c + g * 86 + UP * 170, c + g * 90 + UP * 240], 12, 12, 34, GOLD, normal=g)
    w.rod([c + g * 62 + UP * 250, c + g * 118 + UP * 250], 26, 26, 28, RUBY, normal=UP)
    w.ring(c + UP * 214, UP, 40, 9, 22, 11, JADE)
    w.part = "shoe"
    p, f, u, s = loose(np.array([330.0, -760.0, 640.0]), UP, W.unit(np.array([-0.8, 0, 0.5])))
    w.rod([p(-44, 8), p(0, 10), p(46, 6)], 40, 26, 30, GOLD, normal=u, taper=lambda t: 1.0 + 0.25 * math.sin(math.pi * t))
    w.ring(p(-28, 34), u, 24, 26, 9, 9, GOLD)
    for e in (-1, 1):
        w.rod([p(-34, 44, 20 * e), p(-64, 66, 48 * e)], 26, 7, 34, W.BLUE, normal=f, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "cat"
    p, f, u, s = loose(np.array([110.0, -790.0, 640.0]), W.unit(np.array([0, 0.95, 0.25])), W.unit(np.array([0.4, 0, 1.0])))
    limb(w, [p(-46, 26), p(-10, 58), p(4, 92)], 30, W.BLUE, 24, lambda t: 1.15 - 0.35 * t)
    ball(w, p(16, 134), 31, u, W.BLUE, 19, 9)
    for e in (-1, 1):
        w.plate(p(12, 170, 17 * e), f, u, (17, 9, 25), W.BLUE)
        ball(w, p(43, 140, 12 * e), 6, u, GOLD, 7, 4)
    w.part = "wisp"                                                  # and up
    for i in range(22):
        a = 0.95 - 0.255 * i
        P = [on_(a + 0.07 * math.sin(5 * t + i), 170 + 330 * t, 880 - 70 * t) for t in np.linspace(0, 1, 7)]
        w.rod(P, 15, 6, 56, W.BLUE if i % 2 else JADE, normal=on_(a, 0, 1), taper=lambda t: 1.3 - 0.9 * t)


def build(w):
    oldest(w)
    company(w)
    shed(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stave", "hoop", "end", "mark", "tap", "cask", "rail", "beam", "roof", "pane", "tree", "angel", "hamish", "shoe", "cat", "wisp")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Wicker", "cytoplasm": ("Feather", "whorl"), "sky": "Lanterns"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
