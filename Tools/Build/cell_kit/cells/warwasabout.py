"""A room at the top of a tower in Modena, in November 1325, on the evening after the battle."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "warwasabout"
SEED = 5195
NAME = "The War Was about a Bucket"
DESCRIPTION = "It is an ordinary bucket. It is oak, with three iron hoops, and it came from a well by the east gate of Bologna, and some boys from Modena went in one night and took it. That is not why there was a war. There was a war because one lot of towns liked the pope and the other lot liked the emperor, and they had been at it for about two hundred years, and you could tell which was which by the shape of the tops of the walls. But if you ask anybody, they will say that it was the bucket. Bologna said, give it back. Modena said, no. So Bologna came with thirty thousand men, and two thousand horses, and the pope, more or less, and Modena had seven thousand. It took about two hours. Bologna ran away. They ran for fifteen miles, right back into the town, and shut the gates. The men of Modena stood about outside. They did not want the town. They had a horse race, round the walls, to be annoying. Then they went home with the bucket. They hung it up on a chain in the bell tower, and they locked the door, and it is still there. Well, that one is a copy. The real one is in the town hall. You are not allowed to touch it. It has never been used for water again. The core is the bucket. It would not mind some water."
ORIGIN = {
    "maker": "some boys who went into the wrong town for a joke",
    "today": "if they ask nicely then say no",
    "needs": "the inside of a tall square tower going round, brick, with a stair up the wall and arrow slits and pigeons, flags that have been won hanging down all round with holes in them, shields, spears stacked in corners, helmets with dents, soldiers sitting on the floor with bandages on and bowls of soup, one of them asleep on a drum, a long table, two men still arguing about whose idea it was, a dog in a helmet, a big key on a nail, a chain coming down from a beam in the roof, and on the end of it in the middle, lit up with candles in a ring like something in a church, an enormous old wooden bucket",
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



FL = -700.0


def bucket(w):
    """It would not mind some water."""
    def side(y):
        return 520 + 0.16 * (y + 60)
    w.part = "old oak board"
    n = 30
    for k in range(n):
        a = math.tau * k / n; o = on_(a, 0, 1)
        for j in range(12):
            y = -440 + 75 * j; R = side(y) + 7 * math.sin(4.3 * k)
            if k in (7, 19) and j > 9:
                continue
            w.plate(on_(a, y, R), W.unit(o - UP * 0.16), UP + o * 0.16, (math.tau * R / n * 0.92, 12, 72), GOLD if (k * 7) % 5 else RUBY)
    w.part = "iron hoop"
    for y in (-380, -40, 340):
        R = side(y) + 26; m = int(math.tau * R / 74)
        for k in range(m):
            a = math.tau * k / m
            for z in (-1, 1):
                w.plate(on_(a, y + 19 * z, R), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (35, 14, math.tau * R / m * 0.95), JADE)
            if k % 3 == 0:
                w.plate(on_(a, y, R + 16), on_(a, 0, 1), UP, (22, 16, 22), RUBY)
    w.part = "bottom"
    for R in (70, 170, 270, 370, 470):
        m = int(math.tau * R / 96)
        for k in range(m):
            w.plate(on_(math.tau * (k + 0.5 * (R % 200 == 70)) / m, -510, R), UP, on_(math.tau * (k + 0.5 * (R % 200 == 70)) / m, 0, 1), (math.tau * R / m * 0.92, 16, 92), W.BLUE)
    w.part = "inside of the bucket"
    for d in W.fibonacci(900):
        if d[1] > 0.72:
            w.plate(d * 492, d, np.cross(UP, d) if d[1] < 0.96 else X, (60, 14, 60), W.BLUE)
    w.part = "handle"
    Rz = side(430) + 26
    w.rod([np.array([Rz * math.cos(g), 430 + 655 * math.sin(g), 0.0]) for g in np.linspace(0, math.pi, 23)], 46, 44, 88, JADE, normal=Z)
    for e in (-1, 1):
        w.ring(np.array([(Rz + 8) * e, 420.0, 0.0]), X, 46, 26, 20, 10, RUBY)
    w.part = "chain"
    for x in (-46.0, 0.0, 46.0):
        w.ring(np.array([x, 1078.0, 0.0]), X, 58, 24, 18, 12, JADE if x else GOLD)
    w.part = "ring of candles"
    for k in range(18):
        a = math.tau * k / 18; c = on_(a, -590, 640)
        if math.sin(a) > 0.86:
            continue
        w.plate(c - UP * 8, UP, on_(a, 0, 1), (208 * 0.9, 16, 48), JADE); w.rod([c + UP * 4, c + UP * 62], 19, 19, 28, W.BLUE, normal=X)
        for j in range(3):
            w.plate(c + UP * (76 + 14 * j), on_(a, 0, 1), UP, ((14, 20, 9)[j], 9, 17), GOLD)


def tower(w):
    n = 38
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(17):
            y = -660 + 80 * j; R = min(1050, math.sqrt(1125 ** 2 - (abs(y) + 42) ** 2) - 12); w.part = "brick"
            if k % 5 == 2 and j in (4, 5, 6, 11, 12):
                continue
            w.plate(on_(a + (math.pi / n if j % 2 else 0), y, R), o, UP, (math.tau * R / n * 0.95, 14, 75), W.BLUE)
    w.part = "stair up the wall"
    for q in range(46):
        a = 0.62 - q * (math.pi + 1.24) / 45; y = -650 + 15.5 * q; R = min(960, math.sqrt(1110 ** 2 - (abs(y) + 40) ** 2) - 74); w.plate(on_(a, y, R), UP, on_(a, 0, 1), (62, 16, 112), JADE if q % 2 else W.BLUE)
    w.part = "flag that was won"
    for q in range(11):
        a = 0.52 - q * (math.pi + 1.04) / 10; o = -on_(a, 0, 1); t = np.cross(UP, o); col = (RUBY, JADE, GOLD)[q % 3]; c = on_(a, 560, 830); w.rod([c - t * 104, c + t * 104], 17, 17, 50, GOLD, normal=o)
        for i in range(4):
            for j in range(6):
                if (i * 5 + j * 3 + q) % 11 == 0 or (j == 5 and i in (0, 3)):
                    continue
                w.plate(c + t * 46 * (i - 1.5) - UP * (28 + 50 * j) + o * 9 * math.sin(1.2 * j + i), o + UP * 0.12 * math.cos(1.2 * j + i), UP, (43, 8, 47), col if (i in (1, 2)) == (j in (2, 3)) or q % 2 else W.BLUE)
    w.part = "stone floor"
    for R in range(80, 850, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m
            if math.hypot(R + 40, FL - 20) < 1118:
                w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (92, 15, 79), W.BLUE)


def soldiers(w):
    for q, (x, z, t) in enumerate(((-480, 660, RUBY), (-700, 440, JADE), (480, 660, JADE), (700, 440, RUBY), (-800, 120, RUBY), (800, 120, JADE))):
        w.part = "soldier with some soup"; c = np.array([float(x), FL, float(z)]); f = W.unit(-c * np.array([1, 0, 1]) + Z * 900 * (1 if abs(x) < 750 else 0)); s = np.cross(UP, f)
        for e in (-1, 1):
            w.rod([c + s * 28 * e + UP * 28, c + s * 40 * e + f * 84 + UP * 62, c + s * 36 * e + f * 148 + UP * 12], 34, 34, 42, W.BLUE, normal=s)
        for j in range(3):
            w.ring(c + UP * (42 + 40 * j), UP, 52 - 3 * j, 37, 19, 11, t)
        ball(w, c + UP * 188, 38, UP, GOLD, 20, 12); w.ring(c + UP * 214, UP, 42, 20, 14, 11, JADE if t == RUBY else W.BLUE); ball(w, c + UP * 220, 40, UP, JADE if t == RUBY else W.BLUE, 21, 11, skip=lambda o: o[1] < 0.35)
        b = c + f * 92 + UP * 104; w.ring(b, UP, 30, 22, 10, 10, RUBY if t == JADE else JADE); w.ring(b + UP * 4, UP, 12, 7, 20, 6, GOLD)
        for e in (-1, 1):
            w.rod([c + UP * 134 + s * 50 * e, c + UP * 102 + s * 62 * e + f * 44, b + s * 32 * e], 22, 22, 34, t, normal=UP)
    w.part = "shield"
    for x, z, a, t in ((-620, 560, 0.5, JADE), (610, 560, 2.6, RUBY), (-330, 780, 1.2, RUBY)):
        c = np.array([float(x), FL + 84, float(z)]); f = W.unit(on_(a, 0.45, 1)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
        for j in range(5):
            h = (66, 66, 58, 42, 20)[j]
            for e in (-1, 1):
                w.plate(c + u * (62 - 34 * j) + s * h * 0.5 * e, f, u, (h * 0.94, 12, 32), t if (e > 0) == (j < 2) else GOLD)
    w.part = "dog in a helmet"
    c = np.array([170.0, FL, 790.0]); f = W.unit(Z + X * -0.4); s = np.cross(UP, f)
    for j in range(3):
        w.ring(c + UP * (22 + 32 * j) + f * 6 * j, UP, 40 - 6 * j, 30, 15, 9, RUBY)
    ball(w, c + UP * 126 + f * 20, 31, UP, RUBY, 17, 11); w.rod([c + UP * 118 + f * 46, c + UP * 112 + f * 84], 19, 17, 20, RUBY, normal=UP); ball(w, c + UP * 134 + f * 16, 37, UP, JADE, 19, 9, skip=lambda o: o[1] < 0.2)
    for e in (-1, 1):
        w.plate(c + UP * 130 + f * 53 + s * 13 * e, f, UP, (8, 7, 10), GOLD)
    w.part = "stack of spears"
    for x, z in ((-560, -520), (560, -520)):
        for q in range(6):
            g = math.tau * q / 6; b = np.array([float(x), FL, float(z)]) + on_(g, 0, 76); t_ = np.array([float(x), FL + 460, float(z)]) + on_(g + math.pi, 0, 30); w.rod([b, t_], 12, 12, 62, GOLD, normal=on_(g, 0, 1)); v = W.unit(t_ - b); w.plate(t_ + v * 30, on_(g, 0, 1), v, (24, 10, 56), JADE)


def build(w):
    bucket(w)
    soldiers(w)
    tower(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "old oak board", "iron hoop", "bottom", "inside of the bucket", "handle", "chain", "ring of candles", "brick", "stair up the wall", "flag that was won", "stone floor", "soldier with some soup", "shield", "dog in a helmet", "stack of spears")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Swords", "cytoplasm": ("Bailing", "whorl"), "sky": "Chapel"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Raccoon", "element": "Time", "count": 4},
    {"species": "Hornet", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
