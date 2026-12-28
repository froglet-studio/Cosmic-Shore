"""The front room of a small house in a town in the north of Holland, in 1781, looking up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "couldhavehadalamp"
SEED = 5217
NAME = "We Could Have Just Had a Lamp"
DESCRIPTION = "The vicar had written a little book, and it said that on the eighth of May four of the planets and the moon were going to line up, and that it would pull the world out of its place, and that everybody would be burned up. So everybody was very worried. There was a man in the town who combed wool, and he knew about planets, and he knew that this was silly. He thought that if people could see how it worked then they would not be so frightened. So he went home and built it, all of it, on the ceiling. It took him seven years, in the evenings, after the wool. The Sun is over the table. The world goes round it once in a year, on a string, and it takes a real year. He made the wheels out of oak and hammered in ten thousand nails for the teeth. It is all driven by one clock over the bed, and it would have kept better time with a longer pendulum, but that would have come down through the bed, and his wife said no. There was a very big bill for the nails. The world did not end. The planets are still going round now, and the front room is still there, and Saturn has been round about eight times. You have got to mind your head on Jupiter. The core is the Sun, and he painted that himself."
ORIGIN = {
    "maker": "a man who combed wool, after work",
    "today": "if somebody is frightened of the sky then put it where they can see it",
    "needs": "a small round front room with blue and white tiles up the walls, a ceiling of painted boards with ring after ring cut into it, and a planet hanging down through each ring on a string, a golden sun as big as the room, with a face on it that is quite pleased, wooden wheels above with nails for teeth, seven or eight of them, all touching, a clock, a bed in a cupboard with curtains and a woman sitting up in it with her arms folded, a man at the top of a step ladder with a hammer and nails in his mouth, a bag of wool, a vicar holding a very small book behind his back, a table with the breakfast on it, and a cat who has nearly got Mars",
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

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



FL = -690.0
CE = 640.0


def sun(w):
    def skin_(x, y, d):
        if d[2] > 0 and math.hypot((abs(x) - 0.62) / 0.17, (y + 0.24) / 0.13) < 1:
            return RUBY
        return GOLD
    w.part = "Sun"
    coat(w, skin_, 2450, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.31 * e, 0.12, ((70, 24, W.BLUE), (40, 24, JADE), (17, 22, RUBY)), 514)
        for i in range(8):
            t = (i - 3.5) / 3.5; p, n = spot(FACE, e * 0.31 + 0.19 * t, 0.37 - 0.07 * t * t, 528); w.plate(p, n, W.unit(np.cross(n, UP)), (22, 22, 27), RUBY)
    w.part = "nose"
    for j in range(4):
        p, n = spot(FACE, 0, 0.06 - 0.075 * j, 526 + 8 * j); w.plate(p, n, UP, (36 + 8 * j, 34, 38), GOLD)
    w.part = "smile that is quite pleased"
    for i in range(17):
        t = (i - 8) / 8; p, n = spot(FACE, 0.44 * t, -0.50 + 0.17 * t * t, 524); w.plate(p, n, W.unit(np.cross(n, UP) + UP * -0.34 * t), (30 - 10 * abs(t), 24, 31), RUBY)
    w.part = "flame of the Sun"
    for k in range(18):
        a = math.tau * k / 18; o = X * math.cos(a) + UP * math.sin(a); s = X * -math.sin(a) + UP * math.cos(a); L = 5 if k % 2 else 3
        for i in range(L):
            c = o * (520 + 32 * i) + s * (16 * math.sin(1.5 * i) if k % 2 else 0); w.plate(c, Z, o, (66 * (1 - i / (L + 0.3)) + 8, 26, 32), RUBY if k % 2 else GOLD)


def front_room(w):
    n = 52; R = 880.0; rows = 17; h = (CE - FL) / rows; w.part = "blue and white tile"
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.76:
            continue
        bed = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.36
        for j in range(rows):
            y = FL + h * (j + 0.5)
            if bed and 2 <= j <= 10:
                continue
            w.part = "blue and white tile"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.95, 14, h * 0.95), W.BLUE)
            if (k * 3 + j * 5) % 7 == 0 and 1 < j < rows - 1:
                w.part = "little picture on a tile"; s = np.cross(UP, o); c = on_(a, y, R - 14); w.plate(c - UP * 8, o, s, (12, 8, 52), JADE); w.plate(c + UP * 10, o, UP, (9, 8, 30), JADE); w.plate(c + UP * 12 + s * 10, o, W.unit(UP + s * 0.6), (9, 8, 24), JADE)
    w.part = "floor board"
    for i in range(-9, 10):
        x = 92.0 * i; half = math.sqrt(max(0, 850 ** 2 - x * x)); m = max(1, int(2 * half / 190))
        for j in range(m):
            w.plate(np.array([x, FL - 14, -half + 2 * half * (j + 0.5) / m]), UP, Z, (86, 20, 2 * half / m * 0.96), W.BLUE if (i + j) % 5 else JADE)


ORB = (("Mercury", 560, 24, RUBY, 1.05), ("Venus", 612, 34, JADE, 2.45), ("the world", 668, 36, JADE, 0.12), ("Mars", 724, 30, RUBY, 0.80 + math.pi), ("Jupiter", 786, 64, GOLD, 2.92), ("Saturn", 838, 50, RUBY, -0.35))


def ceiling(w):
    w.part = "ceiling with rings cut in it"
    for q, R in enumerate((587, 640, 696, 755, 815, 862)):
        m = int(math.tau * R / 84)
        for k in range(m):
            a = math.tau * k / m
            if math.sin(a) > 0.90:
                continue
            w.plate(on_(a, CE + 10, R), UP, on_(a + math.pi / 2, 0, 1), (40, 14, 81), JADE if q % 2 else W.BLUE)
    for q, (name, R, r, t, a) in enumerate(ORB):
        w.part = "planet on a string"; y = 300.0 - 40 * (q % 3) if name != "Mars" else 60.0; c = on_(a, y, R); ball(w, c, r, UP, t, 22 if r < 45 else 30, 12); w.rod([c + UP * (r + 10), on_(a, CE + 20, R)], 7, 7, 60, GOLD if t != GOLD else RUBY, normal=on_(a, 0, 1))
        if name == "Saturn":
            w.ring(c, W.unit(UP + X * 0.4), r + 34, 26, 7, 14, GOLD)
        if name == "Jupiter":
            w.ring(c + UP * 14, UP, r + 8, 13, 10, 13, RUBY); w.ring(c - UP * 20, UP, r + 5, 13, 10, 13, RUBY)
        if name == "the world":
            ball(w, c + on_(a + 1.2, 26, 74), 12, UP, W.BLUE, 11, 7)
    for q in range(9):
        a = math.tau * q / 9 + 0.2; R = 480 + 60 * (q % 2); y = CE + 90 + 66 * (q % 3); r = 118 - 16 * (q % 3); c = on_(a, y, R)
        if math.hypot(y + 20, R + r + 30) > 1140:
            continue
        w.part = "wooden wheel"; w.ring(c, UP, r, 24, 34, max(12, int(math.tau * r / 40)), GOLD if q % 2 else RUBY)
        for i in range(3):
            w.plate(c, UP, on_(math.pi * i / 3 + q, 0, 1), (16, 12 + i, 2 * r - 36), GOLD if q % 2 else RUBY)
        w.part = "nail for a tooth"
        for i in range(26):
            g = math.tau * i / 26; w.plate(c + on_(g, 0, r + 26), UP, on_(g, 0, 1), (7, 7, 18), JADE)


def household(w):
    w.part = "bed in a cupboard"
    b = np.array([0.0, 0.0, -820.0])
    for i in range(-3, 4):
        w.plate(np.array([84.0 * i, -470.0, -830.0]), UP, X, (190, 60, 80), JADE); w.plate(np.array([84.0 * i, -424.0, -770.0]), UP, X, (110, 30, 78), RUBY if i % 2 else GOLD)
    for e in (-1, 1):
        for i in range(4):
            for j in range(7):
                w.plate(np.array([e * (322 - 34 * i), -430 + 84.0 * j, -720.0 - 14 * (i % 2)]), W.unit(Z + X * (0.5 if i % 2 else -0.5)), UP, (36, 10, 80), RUBY)
    w.part = "somebody with folded arms"
    for (cx, cy, cz, k) in ((640.0, FL, -120.0, 0.9),):
        p, f, u, s = man(w, np.array([cx, cy, cz]), W.unit(np.array([-0.8, 0, 0.6])), W.BLUE, k, GOLD, ((0.35, -0.1), (0.35, -0.2)), W.BLUE)
        for i in range(8):
            g = math.tau * i / 8; o = f * math.cos(g) + s * math.sin(g); w.plate(p(0, 330, 0) + o * 34, W.unit(o + u * 0.6), W.unit(u - o * 0.6), (30, 10, 46), RUBY)
    w.part = "man up a step ladder"
    c = np.array([-560.0, FL, 330.0])
    for e in (-1, 1):
        for sgn in (-1, 1):
            w.rod([c + np.array([sgn * 120.0, 0, 60.0 * e]), c + np.array([sgn * 18.0, 400.0, 38.0 * e])], 17, 17, 80, GOLD, normal=Z)
    for i in range(5):
        w.plate(c + np.array([104.0 - 18 * i, 60.0 + 74 * i, 0]), UP, Z, (30, 12, 104 - 8 * i), GOLD)
    p, f, u, s = man(w, c + UP * 414, W.unit(np.array([0.7, 0, 0.5])), JADE, 0.84, GOLD, ((0.6, 1.3), (0.4, 1.5)), RUBY); q = p(56, 420, 40); w.rod([q, q + UP * 74], 12, 12, 36, GOLD, normal=f); w.plate(q + UP * 84, UP, f, (26, 26, 66), RUBY)
    w.part = "vicar with a very small book"
    p, f, u, s = man(w, np.array([430.0, FL, 600.0]), W.unit(np.array([-0.5, 0, -0.8])), RUBY, 0.88, GOLD, ((-0.35, -1.0), (-0.35, -1.0)), RUBY); w.plate(p(-58, 150, 0), f, u, (46, 16, 58), JADE); w.plate(p(0, 340, 0), u, f, (108, 10, 108), RUBY); w.plate(p(0, 358, 0), u, f, (56, 30, 56), RUBY)
    w.part = "table with the breakfast on it"
    c = np.array([-420.0, FL, 640.0])
    for i in range(3):
        w.plate(c + UP * 150 + X * (-74 + 74 * i), UP, X, (150, 14, 70), JADE)
    for i, j in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        w.plate(c + np.array([90.0 * i, 72, 56.0 * j]), X, UP, (18, 18, 140), JADE)
    ball(w, c + UP * 188 + X * 40, 28, UP, GOLD, 19, 9); w.ring(c + UP * 164 - X * 40, UP, 34, 14, 12, 10, RUBY); w.plate(c + UP * 176 - X * 40, UP, X, (30, 24, 40), GOLD)
    w.part = "cat who has nearly got Mars"
    a = ORB[3][4]; c = on_(a, -120.0, 730); f = W.unit(on_(a, 0, 724) + UP * 60 - c); s = np.cross(UP, on_(a, 0, 1)); o = on_(a, 0, 1); w.plate(c - UP * 104 + o * 20, UP, o, (230, 18, 140), GOLD)
    for i in range(6):
        w.plate(c + UP * (-60 + 26 * i), o, UP, (56 - 4 * i, 48 - 3 * i, 25), JADE)
    ball(w, c + UP * 112, 32, UP, JADE, 18, 10)
    for e in (-1, 1):
        w.plate(c + UP * 148 + s * 18 * e, o, W.unit(UP + s * 0.3 * e), (17, 9, 26), JADE); w.plate(c + UP * 116 + s * 13 * e - o * 32, o, UP, (9, 8, 13), GOLD); w.rod([c + UP * 66 + s * 24 * e, c + UP * 104 + s * 60 * e, c + UP * 154 + s * 46 * e], 14, 14, 28, JADE, normal=o); w.plate(c + UP * -78 + s * 22 * e - o * 14, UP, o, (24, 16, 46), JADE)
    w.rod([c - UP * 70 + s * 34, c - UP * 80 + s * 96, c - UP * 40 + s * 128], 13, 13, 30, JADE, normal=o)


def build(w):
    sun(w)
    front_room(w)
    ceiling(w)
    household(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "Sun", "eye", "nose", "smile that is quite pleased", "flame of the Sun", "blue and white tile", "little picture on a tile", "floor board", "ceiling with rings cut in it", "planet on a string", "wooden wheel", "nail for a tooth", "bed in a cupboard", "somebody with folded arms", "man up a step ladder", "vicar with a very small book", "table with the breakfast on it", "cat who has nearly got Mars")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Streetparty", "cytoplasm": ("Lamplight", "clumps"), "sky": "Giantrise"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Longhorn", "element": "Space", "count": 4},
]
HIVES = []
