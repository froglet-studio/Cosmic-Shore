"""The well house of a castle on a hill, and a donkey who does all the work."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "asfarasspain"
SEED = 4481
NAME = "He Has Walked as Far as Spain"
DESCRIPTION = "The castle is on the top of a hill, and the water is at the bottom of it. So there is a well as deep as the hill, and over the well there is a wheel, and in the wheel there is a donkey. He walks. The wheel goes round and the bucket comes up. Nobody has ever had to tell him to stop. He stops when he hears it bump. He has been doing it for twenty-one years, and somebody has worked out that he has walked as far as Spain. He was very interested to hear it. He has asked what it is like there, and if there are any thistles. When they drop a stone down the well you can say your whole name before it lands, and your address. The core is the donkey. He is looking at the carrot. It has been on the end of that stick since he was four, and he knows perfectly well about the stick. He just likes to have something to look at."
ORIGIN = {
    "maker": "a very deep hole, a lot of oak and one donkey",
    "today": "if you have walked a long way in one place then it still counts",
    "needs": "an enormous wooden walking wheel standing round the core with planks and spokes and pegs, a donkey's long face in the middle of it with soft ears and a carrot on a stick in front of his nose, a rope that runs off the axle and over a pulley down into a round stone well with ferns in it and the moon at the bottom, a bucket on its way up, slits of windows with candles, a boy with a stone counting on his fingers, thistles in a jug and a heap of hay",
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


def donkey(w):
    """He knows perfectly well about the stick."""
    w.part = "coat"
    eyes = [spot(FACE, x, 0.24, 1.0)[0] for x in (-0.55, 0.55)]
    m0 = spot(FACE, 0, -0.38, 1.0)[0]
    N = 1350
    for i in range(N):
        y = 1 - 2 * (i + 0.5) / N
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        if any(d @ e > math.cos(0.25) for e in eyes) or d @ m0 > math.cos(0.45):
            continue
        blaze = abs(d @ X) < 0.13 and d @ FACE > 0.3 and d[1] > -0.1
        flow = W.unit(-UP + FACE * 0.4)
        w.plate(d * (496 + 6 * math.sin(5 * g)), d, W.unit(flow - d * (flow @ d)), (29, 14, 52), GOLD if blaze else W.BLUE if math.sin(9 * d[1] + 4 * d[0]) > 0.86 else JADE)
    w.part = "eye"
    for x in (-0.55, 0.55):
        round_eye(w, x, 0.24, ((112, 24, GOLD), (84, 30, RUBY), (52, 32, RUBY), (22, 24, RUBY)), 508)
        p, n = spot(FACE, x - 0.05, 0.30, 530)
        w.ring(p, n, 16, 13, 16, 7, GOLD)
        s = np.cross(UP, n)
        for q in range(-3, 4):                                       # lashes
            o = UP * math.cos(0.26 * q) + s * math.sin(0.26 * q)
            c, n2 = spot(FACE, x, 0.24, 512)
            w.plate(c + o * 148 + n2 * 14, s, W.unit(o + n2 * 0.6), (9, 9, 44), RUBY)
    w.part = "muzzle"
    p, n = spot(FACE, 0, -0.38, 500)
    side = np.cross(UP, n)
    v = np.cross(n, side)
    for j, (R, up_) in enumerate(((198, 6), (182, 56), (158, 100), (126, 134), (86, 154), (42, 162))):
        m = max(7, int(math.tau * R / 40))
        for k in range(m):
            g = math.tau * (k + 0.5 * (j % 2)) / m
            o = side * math.cos(g) * 1.08 + v * math.sin(g) * 0.88
            w.plate(p + n * up_ + o * R, W.unit(n * (0.25 + 0.17 * j) + o), W.unit(np.cross(n, o)), (46, 15, math.tau * R / m * 0.9), GOLD if j else W.BLUE)
    w.part = "nostril"
    for e in (-1, 1):
        w.ring(p + n * 172 + side * 66 * e + v * 34, W.unit(n + side * 0.4 * e), 24, 22, 15, 8, RUBY)
    w.rod([p + n * 150 + side * e * 110 - v * (62 - 26 * abs(e)) for e in (-1, -0.4, 0.4, 1)], 13, 14, 40, RUBY, normal=n)
    w.part = "ear"                                                   # soft ears
    for e in (-1, 1):
        a = at(0.86, math.pi / 2 - 0.62 * e) * 500
        o = W.unit(UP * 0.9 + X * (-0.0) + np.array([math.cos(math.pi / 2 - 0.95 * e), 0, 0]) * 0.42)
        w.rod([a - o * 10, a + o * 110, a + o * 220, a + o * 310 + X * 44 * e * 1.0], 112, 24, 48, JADE, normal=FACE, taper=lambda t: 0.62 + 0.62 * math.sin(math.pi * min(1, 0.15 + 0.85 * t)))
        w.rod([a + o * 30 + FACE * 24, a + o * 130 + FACE * 26, a + o * 235 + FACE * 26], 48, 11, 44, GOLD, normal=FACE, taper=lambda t: 1.0 - 0.4 * t)
    w.part = "tuft"
    for k in range(17):
        x = -0.24 + 0.03 * k
        c, n2 = spot(FACE, x, 1.12, 505)
        w.rod([c, c + n2 * 60 + FACE * 30, c + n2 * 74 + FACE * 90 - UP * 30], 24, 14, 36, RUBY, normal=X, taper=lambda t: 1.2 - 0.8 * t)


def wheel(w):
    """In the wheel there is a donkey."""
    n = 46
    for z in (-250, 250):
        w.part = "rim"
        for j, R in enumerate((760, 812)):
            for k in range(n):
                a = math.tau * (k + 0.5 * j) / n
                o = X * math.cos(a) + UP * math.sin(a)
                w.plate(o * R + Z * z, Z, -X * math.sin(a) + UP * math.cos(a), (48, 26, math.tau * R / n * 0.93), GOLD if j else RUBY)
        w.part = "spoke"
        for k in range(8):
            a = math.tau * (k + 0.5) / 8
            o = X * math.cos(a) + UP * math.sin(a)
            w.rod([o * 575 + Z * z, o * 732 + Z * z], 44, 24, 50, GOLD, normal=Z)
    w.part = "tread"
    for k in range(92):
        a = math.tau * k / 92
        o = X * math.cos(a) + UP * math.sin(a)
        for q in (-1, 0, 1):
            w.plate(o * 846 + Z * 164 * q, o, Z, (47, 15, 154), W.BLUE)
        if k % 4 == 0:
            w.plate(o * 822, o, Z, (17, 28, 440), RUBY)


def well(w):
    """You can say your whole name before it lands, and your address."""
    C = np.array([560.0, 0, 560.0]) * 0.92
    w.part = "well"
    for q in range(6):
        m = 18
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m
            w.plate(C + on_(a, -520 - 47 * q, 150), on_(a, 0, 1), np.cross(UP, on_(a, 0, 1)), (43, 34, math.tau * 150 / m * 0.92), W.BLUE if (k + q) % 5 else JADE)
    for k in range(18):
        a = math.tau * k / 18
        w.plate(C + on_(a, -486, 158), UP, np.cross(UP, on_(a, 0, 1)), (62, 17, math.tau * 158 / 18 * 0.92), RUBY)
    w.part = "moon"
    m = C + UP * -775
    for k in range(14):
        g, R = 2.39996 * k, 72 * math.sqrt((k + 0.5) / 14)
        w.plate(m + on_(g, 0, R), UP, on_(g, 0, 1), (30, 9, 34), GOLD)
    w.part = "rope"
    top = np.array([C[0], 250.0, C[2]])
    w.rod([top, C + UP * -180], 13, 13, 56, JADE, normal=X)
    w.rod([top, np.array([300.0, 560.0, 330.0]), np.array([120.0, 640.0, 0])], 13, 13, 56, JADE, normal=UP)
    w.part = "pulley"
    w.ring(top + UP * 34, W.unit(np.cross(top, UP)), 40, 26, 17, 11, RUBY)
    w.part = "bucket"
    b = C + UP * -290
    for q in range(3):
        for k in range(12):
            a = math.tau * (k + 0.5 * (q % 2)) / 12
            R = 66 - 7 * q
            w.plate(b + on_(a, -34 * q, R), W.unit(on_(a, 0, 1) - UP * 0.2), UP, (math.tau * R / 12 * 0.9, 12, 31), GOLD if q != 1 else RUBY)
    w.rod([b + X * 64 + UP * 14, b + X * 40 + UP * 84, b + UP * 108, b - X * 40 + UP * 84, b - X * 64 + UP * 14], 11, 11, 36, JADE, normal=Z)
    w.part = "drip"
    for k in range(9):
        a = 2.39996 * k
        w.plate(b + on_(a, -110 - 13 * k, 44), Z, UP, (9, 9, 26), JADE)
    foot = np.array([330.0, -560.0, 740.0])
    w.part = "ledge"
    for i in range(-1, 2):
        for j in range(-1, 2):
            w.plate(foot + X * 60 * i + Z * 60 * j - UP * 13, UP, X, (56, 20, 56), W.BLUE)
    person(w, foot, UP, W.unit(C - foot + UP * 0) * np.array([1, 0, 1]) + 1e-3 * X, RUBY, k=1.6, arms=((1.0, 0.7), (0.4, 1.0)))
    n0, side = spot(FACE, 0, -0.36, 1)[0], np.cross(UP, FACE)        # the carrot
    c = FACE * 790 - UP * 190 + side * 290
    w.part = "stick"
    w.rod([side * 400 + UP * 470 + FACE * 420, side * 340 + UP * 330 + FACE * 660, c + UP * 230], 15, 15, 52, W.BLUE, normal=X)
    w.rod([c + UP * 226, c + UP * 74], 7, 7, 46, W.BLUE, normal=X)
    w.part = "carrot"
    w.rod([c + UP * 48, c - UP * 20, c - UP * 100], 50, 46, 30, GOLD, normal=FACE, taper=lambda t: 1.15 - 0.95 * t)
    for k in range(6):
        a = math.tau * k / 6
        w.rod([c + UP * 60, c + UP * 100 + on_(a, 0, 22), c + UP * 130 + on_(a, 0, 48)], 14, 8, 30, JADE, normal=on_(a, 0, 1))


def house(w):
    for i in range(10):                                              # slits of windows with candles
        a = math.tau * (i + 0.5) / 10
        if math.sin(a) > 0.72:
            continue
        o, tan = on_(a, 0, 1), np.cross(UP, on_(a, 0, 1))
        c = on_(a, 160 * (-1) ** i, 1070)
        w.part = "slit"
        for e in (-1, 1):
            w.plate(c + tan * 52 * e, o, UP, (30, 40, 230), RUBY)
        w.plate(c + UP * 128, o, tan, (30, 40, 132), RUBY)
        w.plate(c - UP * 128, o, tan, (30, 60, 132), RUBY)
        w.part = "candle"
        w.plate(c - UP * 84 - o * 20, o, UP, (22, 22, 56), W.BLUE)
        w.rod([c - UP * 50 - o * 20, c - UP * 26 - o * 20, c + UP * 4 - o * 20], 22, 18, 28, GOLD, normal=o, taper=lambda t: 1.2 - t)
    r = np.random.default_rng(8)
    h = np.array([-560.0, -640.0, 470.0])
    w.part = "hay"
    for i in range(130):
        d = W.unit(r.normal(0, 1, 3) * np.array([1, 0.6, 1]) + UP * 0.2)
        w.plate(h + d * np.array([190, 105, 165]) * r.uniform(0.75, 1.0), W.unit(d + r.normal(0, 0.3, 3)), W.unit(r.normal(0, 1, 3)), (11, 8, 84), GOLD if i % 4 else JADE)
    j = np.array([-270.0, -640.0, 690.0])                            # thistles in a jug
    w.part = "jug"
    for q, R in enumerate((44, 52, 46, 32, 40)):
        w.ring(j + UP * 26 * q, UP, R, 23, 10, 10, RUBY if q % 2 else JADE)
    w.part = "thistle"
    for k in range(6):
        a = math.tau * k / 6 + 0.3
        t = j + UP * (230 + 26 * (k % 3)) + on_(a, 0, 76)
        w.rod([j + UP * 110, (j + UP * 110 + t) / 2 + UP * 20, t], 9, 9, 40, JADE, normal=on_(a, 0, 1))
        for q in range(7):
            g = math.tau * q / 7
            w.plate(t + UP * 22 + on_(g, 0, 13), on_(g, 0, 1), W.unit(UP + on_(g, 0, 0.55)), (12, 9, 38), RUBY)


def build(w):
    donkey(w)
    wheel(w)
    well(w)
    house(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "coat", "eye", "muzzle", "nostril", "ear", "tuft", "rim", "spoke", "tread", "well", "moon", "rope", "pulley", "bucket", "drip", "stick", "carrot", "slit", "candle", "hay", "jug", "thistle")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Bicycles", "cytoplasm": ("Bailing", "braid"), "sky": "Cloister"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Hare", "element": "Space", "count": 4},
]
HIVES = []
