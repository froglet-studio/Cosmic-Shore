"""A room shaped like a bell, underneath a butter market."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, line

KEY = "underthebutter"
SEED = 4069
NAME = "They Were Only Putting In a Bench"
DESCRIPTION = "The butter women wanted a bench, so that they could sit down. A man dug a hole for the leg, and there was a millstone. He got the millstone up, and there was a hole. Nobody would go down it. They tied a rope round a boy, and gave him a candle, and he went. It was full of mud, and they took out two hundred cartloads, because they thought that there would be treasure at the bottom, and there was not. There were people. They are cut in the wall, all the way round, holding things. There is a king, and a lady with a wheel, and a man with a very big sword, and a row of thirteen who are not looking. Nobody knows who did it, or when, or how he got in. There is no door. The core is the boy. He has still got the candle. He says that there is nobody down here, and that they have all just stopped talking."
ORIGIN = {
    "maker": "somebody with a knife, some chalk, and nobody to tell",
    "today": "if you dig down for a bench then they were there first",
    "needs": "a tall bell-shaped room cut in chalk under a market, big simple figures carved in rings round the wall holding swords and wheels and keys and hearts, a row of thirteen small ones, a horse, a sun and a moon, a narrow shaft going up to daylight with a rope and a bucket and faces looking down, a bench with butter women over it, heaps of mud with a treasure hunter's spades, and a boy with a candle",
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


CUT = 1060.0


def flat(la, a, r=CUT):
    """(point, in, right, up) on the wall: things cut here stand up and face the middle."""
    d = at(la, a)
    s = W.unit(np.cross(UP, d))
    return d * r, -d, s, W.unit(np.cross(d, s))


def cutout(w, la, a, pts, wide, tm, step=42, thick=24, k=1.0, taper=None):
    p, n, s, v = flat(la, a)
    q = [p + (s * x + v * y) * k for x, y in pts]
    if W.unit(p) @ Z < 0.80:
        w.rod(q, wide * k, thick, step * k, tm, normal=n, taper=taper)


def head(w, la, a, x, y, tm, k=1.0, big=30):
    p, n, s, v = flat(la, a)
    if W.unit(p) @ Z < 0.80:
        c = p + (s * x + v * y) * k + n * 6
        w.ring(c, n, big * 0.62 * k, big * 0.9 * k, 26, 9, tm)
        for e in (-1, 1):
            w.plate(c + s * 12 * e * k + v * 6 * k + n * 18, n, v, (9 * k, 12, 12 * k), RUBY if tm != RUBY else GOLD)


def figure(w, i, la, a, tm, thing, k=1.0):
    """They are cut in the wall, all the way round, holding things."""
    w.part = "robe"
    for y, m, big in ((-122, 5, 37), (-78, 5, 32), (-34, 4, 34), (10, 4, 30), (50, 3, 36)):
        cutout(w, la, a, [(-big * m / 2, y), (big * m / 2, y)], 41, tm if y != -122 else GOLD if tm != GOLD else RUBY, big, k=k)
    w.part = "head"
    head(w, la, a, 0, 108, GOLD if tm != GOLD else JADE, k, 34)
    w.part = "arm"
    for e in (-1, 1):
        cutout(w, la, a, [(56 * e, 40), (90 * e, 14), (92 * e, 70)], 28, tm, 36, k=k)
    w.part = "held"
    if thing == "sword":
        cutout(w, la, a, [(96, -130), (96, 210)], 32, GOLD, 60, k=k, taper=lambda t: 1.25 - 0.7 * t)
        cutout(w, la, a, [(46, 92), (146, 92)], 25, GOLD, 40, k=k)
    elif thing == "wheel":
        p, n, s, v = flat(la, a)
        c = p + (s * 100 + v * 96) * k
        w.ring(c, n, 62 * k, 22 * k, 22, 15, GOLD)
        for q in range(4):
            g = math.pi * q / 4
            for e in (-1, 1):
                w.rod([c + (s * math.cos(g) + v * math.sin(g)) * m * e * k for m in (12, 50)], 11, 14, 38 * k, JADE, normal=n)
    elif thing == "crown":
        for x in (-26, 0, 26):
            cutout(w, la, a, [(x, 142), (x * 1.25, 186)], 23, GOLD, 44, k=k, taper=lambda t: 1.2 - 0.8 * t)
        cutout(w, la, a, [(88, 60), (88, 150)], 16, GOLD, 44, k=k)
    elif thing == "key":
        p, n, s, v = flat(la, a)
        w.ring(p + (s * -88 + v * 100) * k, n, 28 * k, 17 * k, 20, 10, GOLD)
        cutout(w, la, a, [(-88, 66), (-88, -70)], 17, GOLD, 44, k=k)
        for y in (-62, -34):
            cutout(w, la, a, [(-90, y), (-126, y)], 15, GOLD, 34, k=k)
    elif thing == "heart":
        for e in (-1, 1):
            cutout(w, la, a, [(88 + 4 * e, 66), (88 + 38 * e, 116), (88 + 20 * e, 146), (88 + 2 * e, 126)], 24, RUBY, 30, k=k)
    elif thing == "bird":
        cutout(w, la, a, [(52, 86), (96, 80), (136, 104)], 32, JADE, 36, k=k, taper=lambda t: 0.6 + 0.8 * math.sin(math.pi * t))
        cutout(w, la, a, [(92, 96), (84, 150)], 32, JADE, 40, k=k)


def wall(w):
    things = ("crown", "wheel", "sword", "key", "heart", "bird")
    teams = (RUBY, JADE, GOLD)
    n = 14
    for i in range(n):
        a = math.tau * (i + 0.5) / n + math.pi / 2
        figure(w, i, -0.02, a, teams[i % 3], things[(5 * i + 2) % 6], 1.22)
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.44
        figure(w, i, 0.42, a, teams[(i + 1) % 3], things[(i + 3) % 6], 0.98)
    for i in range(13):                                              # a row of thirteen who are not looking
        a = -math.pi / 2 + (i - 6) * 0.185
        w.part = "thirteen"
        for x in (-15, 15):
            cutout(w, -0.42, a, [(x * 1.4, -62), (x, 26)], 28, teams[i % 3], 46)
        head(w, -0.42, a, 0, 58, GOLD if i % 3 != 2 else JADE, 1.0, 26)
    for e in (-1, 1):                                                # hands and hearts, where there was room
        for i in range(4):
            a = math.pi / 2 + e * (0.85 + 0.30 * i)
            w.part = "hand"
            for q in range(5):
                g = 0.5 + 0.5 * q
                cutout(w, -0.42, a, [(24 * math.cos(g), 24 * math.sin(g) - 10), (72 * math.cos(g), 72 * math.sin(g) - 10)], 18, teams[i % 3], 28)
    w.part = "horse"
    a = 2.50
    cutout(w, 0.40, a, [(-120, 0), (-40, 8), (50, 4), (110, 40), (150, 110)], 62, JADE, 50, taper=lambda t: 1.1 - 0.4 * t)
    cutout(w, 0.40, a, [(136, 108), (206, 80)], 48, JADE, 38)
    for x, b in ((-110, -150), (-70, -40), (56, 20), (92, 130)):
        cutout(w, 0.40, a, [(x, -26), (b, -120)], 22, JADE, 48)
    cutout(w, 0.40, a, [(-142, 14), (-190, -46), (-186, -96)], 26, GOLD, 40)
    w.part = "sun"
    p, n, s, v = flat(0.40, 0.55)
    w.ring(p, n, 52, 40, 26, 14, GOLD)
    for q in range(14):
        g = math.tau * q / 14
        d = s * math.cos(g) + v * math.sin(g)
        w.rod([p + d * 88, p + d * (164 if q % 2 else 130)], 25, 22, 38, GOLD, normal=n, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "band"                                                  # the bell is in two halves, with a ledge
    for la, tm in ((0.235, GOLD), (-0.255, RUBY), (0.62, GOLD)):
        m = int(math.tau * 1074 * math.cos(la) / 84)
        for k in range(m):
            a = math.tau * k / m
            p, n, s, v = flat(la, a, 1074)
            if W.unit(p) @ Z < 0.80:
                w.plate(p, n, s, (30, 40, 78), tm)


def shaft(w):
    """They got the millstone up, and there was a hole."""
    w.part = "shaft"
    for j in range(5):
        y = 830 + 62 * j
        for k in range(20):
            a = math.tau * (k + 0.5 * (j % 2)) / 20
            o = X * math.cos(a) + Z * math.sin(a)
            q = o * 226 + UP * y
            if np.linalg.norm(q) < 1160:
                w.plate(q, -o, UP, (66, 26, 56), JADE if j % 2 == 0 else GOLD)
    for k in range(7):
        a = math.tau * k / 7 + 0.4
        o = X * math.cos(a) + Z * math.sin(a)
        c = o * 142 + UP * 1080
        w.part = "face"
        ball(w, c, 30, UP, GOLD, 21, 9)
        w.ring(c + UP * 18, UP, 42, 34, 13, 11, (RUBY, JADE, W.BLUE)[k % 3])
    w.part = "rope"
    pts = [UP * (1050 - 60 * q) + X * 7 * math.sin(q) for q in range(9)]
    w.rod(pts, 17, 17, 46, GOLD, normal=Z)


def mud(w):
    """Two hundred cartloads."""
    r = np.random.default_rng(7)
    w.part = "mud"
    for la0, a0, big in ((-0.92, 0.7, 5), (-0.90, 2.5, 6), (-0.95, 4.2, 6), (-0.95, 5.4, 5)):
        c = at(la0, a0) * 1040
        for i in range(44):
            f = math.sqrt(i / 44) * big * 42
            g = 2.4 * i
            q = c + (X * math.cos(g) + Z * math.sin(g)) * f + UP * (190 - 0.75 * f)
            w.plate(q, W.unit(r.normal(0, 0.35, 3) + UP), X, (52, 32, 58), W.BLUE if i % 4 else RUBY)
        w.part = "spade"
        t = c + UP * 230
        w.rod([t - UP * 60, t + UP * 90 + X * 26], 13, 13, 44, GOLD, normal=Z)
        w.rod([t + UP * 96 + X * 2, t + UP * 96 + X * 54], 13, 13, 34, GOLD, normal=Z)
        person(w, c + UP * 150 + X * 120, UP, W.unit(-c * np.array([1, 0, 1])), (JADE, GOLD)[big % 2], k=1.7, arms=((0.8, 0.2), (0.9, 0.7)))
        w.part = "mud"


def boy(w):
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.23 * e, 0.06, [(16, JADE, 31), (47, W.BLUE, 26), (76, GOLD, 25)])
    w.part = "mouth"
    p, n = spot(FACE, 0.0, -0.24, 490)
    w.ring(p, n, 30, 26, 24, 11, RUBY)
    w.part = "hair"
    for k in range(17):
        x = (k - 8) / 8
        p, n = spot(FACE, 0.42 * x, 0.36 + 0.10 * (1 - x * x) - 0.05 * (k % 2), 492)
        w.plate(p, n, W.unit(UP + s * 0.5 * x), (44, 26, 96), GOLD)
    w.part = "cap"
    for la, m in ((0.95, 24), (1.18, 16), (1.42, 7)):
        w.ring(UP * 500 * math.sin(la), UP, 500 * math.cos(la), 90 if m > 7 else 60, 26, m, RUBY)
    w.part = "noose"                                                 # the rope that is tied round him
    for y in (-206, -240):
        w.ring(UP * y, UP, math.sqrt(500 ** 2 - y * y), 24, 24, 40, GOLD)
    w.part = "candle"
    c = W.unit(FACE + s * 1.05 - UP * 0.12) * 640
    w.rod([c - UP * 96, c + UP * 50], 46, 46, 48, W.BLUE, normal=FACE)
    w.rod([c - UP * 118 + s * 60, c - UP * 118 - s * 60], 80, 15, 60, GOLD, normal=UP)
    w.part = "flame"
    for q, big in enumerate((17, 28, 25, 14)):
        w.ring(c + UP * (82 + 32 * q), UP, big, 30, 13, 8, GOLD if q % 3 else RUBY)
    limb(w, [W.unit(c) * 500 - UP * 90, c - UP * 136 - W.unit(c) * 26], 19, JADE, 28)


def build(w):
    boy(w)
    shaft(w)
    mud(w)
    wall(w)
    w.part = "chalk"
    courses(w, lambda d, i, k: W.BLUE, base=1146, tall=84, wide=118, hole=lambda d: d @ UP > 0.965)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "hair", "cap", "noose", "candle", "flame", "robe", "head", "arm", "held", "thirteen", "hand", "horse", "sun", "band", "shaft", "face", "rope", "spade", "mud")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Strata", "cytoplasm": ("Kitchen", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "StarMole", "element": "Time", "count": 3},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Salamander", "element": "Space", "count": 4},
]
HIVES = []
