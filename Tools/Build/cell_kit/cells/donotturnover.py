"""A shaft half a mile deep, at a quarter to three in the morning, and nine people in bed."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "donotturnover"
SEED = 5042
NAME = "Do Not Turn Over in the Night"
DESCRIPTION = "It takes six days to get to the bottom, so you have to sleep on the way. There is no floor. There is a wall, and there is a peg in it, and there is a bed hanging on the peg. It is as wide as you are. You take your boots off and tie them on, and you tie your spoon on, and you tie yourself on, and somebody says good night, and it goes on saying it for a while underneath you. It is very dark. It drips. If you drop anything then you should count. Everybody is asleep, only Bernard is not. Bernard turned over. He has not fallen out. He was only surprised to find how near the edge is. He has got his lamp on. He is thinking about his garden. There is a small bat who sleeps on the end of Bernard's rope, and she has been cross since Monday. The core is Bernard. He would like to know what time it is, but his watch is on the other arm, and he would have to turn over."
ORIGIN = {
    "maker": "nine people who like it down there",
    "today": "if you drop it then count, and do not say the number",
    "needs": "a round shaft going up and up and down and down with flutes all the way along the wall and shelves of dripstone, nine small tents on hanging beds each on its own fan of ropes with a lamp in it and boots tied on underneath, long ropes from top to bottom with knots in, a stove and a kettle on a tiny shelf, bags hung in a string, bats, one spoon on its way down, and in the middle the face of a man in a helmet and a sleeping bag with his eyes wide open and a beam coming out of his lamp",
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


def bernard(w):
    """He is thinking about his garden."""
    w.part = "face"
    def skin_(x, y, d):
        if d @ FACE < 0.42 or d[1] > 0.55:
            return None
        if any(math.hypot(x - 0.32 * e, y - 0.10) < 0.18 for e in (-1, 1)):
            return None
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "bag"                                                   # done right up
    for q in range(13):
        la = 0.98 - 0.205 * q
        R = 508 * math.cos(la)
        n = int(math.tau * R / 74)
        w.ring(FACE * 508 * math.sin(la), FACE, R, math.tau * R / n * 0.86, 30 if q % 2 else 20, n, (RUBY if q % 4 == 0 else JADE) if q else GOLD)
    w.part = "helmet"
    for q in range(6):
        la = 0.60 + 0.17 * q
        R = 548 * math.cos(la)
        n = max(6, int(math.tau * R / 74))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (q % 2)) / n)
            w.plate(d * 548, d, np.cross(UP, d), (84, 22, math.tau * R / n * 0.86), GOLD)
    w.ring(UP * 290, UP, 500, 58, 20, 46, RUBY)
    p = on_(math.pi / 2, 370, 520)
    for q, R in enumerate((74, 58, 36)):
        w.ring(p + Z * 22 * q, Z, R, 32, 20, max(7, int(math.tau * R / 36)), (RUBY, JADE, GOLD)[q])
    w.part = "beam"                                                  # going up a bit, as he is lying down
    for q in range(12):
        g = math.tau * q / 12
        o = X * math.cos(g) + UP * math.sin(g)
        w.rod([p + Z * 80 + o * 40, p + Z * 250 + UP * 60 + o * 96, p + Z * 420 + UP * 140 + o * 150], 11, 11, 70, GOLD, normal=o)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.32 * e, 0.10, [(94, 20, RUBY), (68, 22, W.BLUE)], 512)
        p, n = spot(FACE, 0.32 * e, 0.06, 520)
        for R, t in ((34, JADE), (14, RUBY)):
            w.ring(p + n * 8, n, R, 20, 18, max(5, int(math.tau * R / 20)), t)
    w.part = "nose"
    p, n = spot(FACE, 0, -0.10, 530)
    ball(w, p, 50, UP, RUBY, 24, 14)
    w.part = "mouth"
    A = [spot(FACE, x, -0.40 + 0.03 * math.sin(14 * x), 512)[0] for x in np.linspace(-0.26, 0.26, 8)]
    w.rod(A, 26, 24, 34, RUBY, normal=FACE)


def tent(w, c, o, i):
    """As wide as you are."""
    v = np.cross(UP, o)
    t, t2 = ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE))[i % 3]
    w.part = "bed"
    for q in range(5):
        w.plate(c + v * (q - 2) * 66, UP, o, (61, 15, 150), t2)
    for e in (-1, 1):
        w.rod([c + v * 172 * e - o * 74, c + v * 172 * e + o * 74], 17, 17, 40, W.BLUE, normal=UP)
    top = c + UP * 172
    w.part = "tent"
    for e in (-1, 1):
        for q in range(5):
            if e < 0 and q == 2:
                continue                                             # the door
            for j in range(3):
                h = (j + 0.5) / 3
                p = c + v * (q - 2) * 66 + o * 84 * e * (1 - h) + UP * (12 + 150 * h)
                w.plate(p, W.unit(o * e * 150 + UP * 84), W.unit(UP * 150 - o * e * 84), (61, 13, 52), t if (j + q) % 4 else W.BLUE)
    w.part = "rope"
    peg = c + UP * 320 + o * 70
    for q in (-2, 0, 2):
        w.rod([top + v * 80 * q, peg], 9, 9, 52, GOLD if q == 0 else W.BLUE, normal=o)
    w.ring(peg, v, 24, 18, 12, 8, RUBY)
    w.part = "lamp"
    ball(w, c - o * 84 + UP * 50, 20, UP, GOLD, 16, 9)
    w.part = "boots"
    for e in (-1, 1):
        b = c + v * (90 + 30 * e) - UP * (70 + 12 * e)
        w.rod([c + v * (90 + 30 * e) - UP * 12, b], 6, 6, 26, W.BLUE, normal=o)
        w.rod([b, b - UP * 56, b - UP * 66 - o * 50], 32, 30, 34, RUBY if t != RUBY else JADE, normal=v)


def shaft(w):
    A = [2.74, 3.30, 4.02, 4.71, 5.40, 6.12, 6.68, 3.00, 6.42]
    Y = [40, 330, -250, 190, -170, 330, 20, -420, -440]
    for i, (a, y) in enumerate(zip(A, Y)):
        tent(w, on_(a, y, 830), on_(a, 0, 1), i)
    w.part = "flute"
    n = 64
    for k in range(n):
        a = math.tau * k / n
        rr = 1020 + 46 * math.cos(a * 16) + 22 * math.sin(3 * a)
        for q in range(17):
            y = -900 + 1800 * (q + 0.5) / 17
            r = min(rr, math.sqrt(max(1, 1104 ** 2 - y * y)))
            if math.sin(a) > 0.80 and abs(y) < 620:
                continue
            m = W.unit(on_(a, 0, 1) + 0.55 * math.sin(a * 16) * on_(a + math.pi / 2, 0, 1) + UP * y / 2600)
            w.plate(on_(a, y + 14 * math.sin(2 * k), r), m, UP - m * m[1], (math.tau * r / n * 0.84, 26, 96), RUBY if (q + (k // 4) * 5) % 16 == 0 else JADE if k % 4 == 2 and (q + k) % 7 == 0 else W.BLUE)
    w.part = "long rope"
    for i, (a, r) in enumerate(((2.46, 690), (3.68, 700), (4.40, 720), (5.10, 700), (5.80, 700), (0.70, 690))):
        lim = math.sqrt(1090 ** 2 - r * r)
        w.rod([on_(a, lim, r), on_(a + 0.02, 0, r), on_(a, -lim, r)], 11, 11, 60, GOLD if i % 2 else JADE, normal=on_(a, 0, 1))
        for q in range(5):
            y = -lim * 0.8 + lim * 0.4 * q + 40 * i
            w.ring(on_(a, y, r), UP, 15, 18, 13, 6, RUBY)
    w.part = "stove"
    c = on_(2.42, -330, 850)
    o = on_(2.42, 0, 1); v = np.cross(UP, o)
    for q in range(3):
        w.plate(c + v * (q - 1) * 50, UP, o, (46, 15, 110), GOLD)
    w.ring(c + UP * 22, UP, 36, 25, 18, 9, RUBY)
    ball(w, c + UP * 74, 40, UP, JADE, 24, 12, tall=0.85)
    w.rod([c + UP * 78 - v * 40, c + UP * 90 - v * 70, c + UP * 112 - v * 80], 14, 14, 24, JADE, normal=o)
    for q in range(5):
        w.ring(c + UP * (150 + 44 * q) - v * (80 + 14 * math.sin(2 * q)), UP, 15 + 7 * q, 20, 9, max(5, 5 + 2 * q), W.BLUE)
    w.part = "bags"
    for i in range(8):
        c = on_(0.60, 380 - 104 * i, 800)
        ball(w, c, 40, UP, (RUBY, GOLD, JADE)[i % 3], 24, 12, tall=1.2)
    w.part = "spoon"                                                 # count
    c = np.array([-330.0, -640.0, 420.0])
    f = W.unit(np.array([0.5, -1, 0.2]))
    w.rod([c, c - f * 170], 15, 11, 44, GOLD, normal=Z)
    w.ring(c + f * 40, W.unit(np.cross(f, X)), 34, 20, 13, 11, GOLD)
    w.part = "bat"
    for i in range(12):
        a = 2.50 + 0.36 * i * 1.03
        c = on_(a, 560 + 60 * math.sin(2 * i), 760)
        w.plate(c, on_(a, 0, 1), UP, (34, 30, 66), RUBY)
        for e in (-1, 1):
            v = on_(a + math.pi / 2, 0, 1) * e
            w.plate(c + v * 40 - UP * 4, W.unit(on_(a, 0, 1) + v * 0.6), UP, (42, 13, 90), RUBY if i % 2 else JADE)


def build(w):
    bernard(w)
    shaft(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "bag", "helmet", "beam", "eye", "nose", "mouth", "bed", "tent", "rope", "lamp", "boots", "flute", "long rope", "stove", "bags", "spoon", "bat")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Countingsheep", "membrane": "Rungs", "cytoplasm": ("Nightshift", "streams"), "sky": "Hehastakenhisshoesoff"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Harvestman", "element": "Time", "count": 4},
    {"species": "Centipede", "element": "Charge", "count": 2},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
