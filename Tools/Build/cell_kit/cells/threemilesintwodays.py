"""The main road at Kiruna, in the very north of Sweden, at about lunch time on a Tuesday in August 2025."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "threemilesintwodays"
SEED = 5243
NAME = "It Took the Church Two Days to Go Three Miles"
DESCRIPTION = "The town is on top of the mine. That was all right for a hundred years. Then the iron went on down underneath the houses, and they went after it, and the ground started to come too. So they are moving the town. They have done it a bit at a time. The big one was the church. It is made of wood and it is painted red, and it is shaped like the sort of hut that you can fold up and take with you, which is a good joke now. Some people say that it is the finest building in Sweden. They widened the road. They took down a bridge. They got it up on beams and drove two long lorries under it, with two hundred and twenty wheels, and a man walked in front with a box on a strap and drove it with two small levers. It went along at the speed of somebody pushing a pram and stopping to look. Ten thousand people came out to watch, and there was a coffee party that was meant to be the biggest in the world, and the king came. The vicar sat inside it. The organ went too, in bubble wrap, with all of its two thousand pipes. When it got there it fitted. It was only an inch or two out. The core is the light in the big window. They had left it on."
ORIGIN = {
    "maker": "a hole under the town",
    "today": "if the ground will not stay where it is then neither will we",
    "needs": "a wide road through a town in the far north with a very big red wooden church coming along the middle of it, three roofs one on top of the other and a great round window with a light on, all of it up on beams and on rows and rows of small wheels, each one turned a bit, a man walking backwards in front of it with a box on a strap, people both sides with flags, long tables with cups on, a king, a brass band, a hill with steps cut into it and a tower with a wheel on top, a crack in the ground, lamp posts lying down so as to be out of the way, a reindeer who was going the other way, and gold figures standing along the edge of the roof",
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



DECK = -455.0
FL = -575.0


def light(w):
    w.part = "light in the big window"
    coat(w, lambda x, y, d: GOLD, 1900, 484)
    w.part = "bar of the big window"
    for i in range(-3, 4):
        x = 110.0 * i; h = math.sqrt(max(0, 400 ** 2 - x * x))
        if h > 40:
            m = max(1, int(2 * h / 110))
            for j in range(m):
                w.plate(np.array([x, -h + 2 * h * (j + 0.5) / m, 566.0 if abs(x) < 120 else 552]), Z, UP, (17, 24, 2 * h / m * 0.96), RUBY); 
            w.plate(np.array([0, x, 584.0]), Z, X, (17, 20, 2 * h * 0.98), RUBY)
    w.ring(Z * 545, Z, 426, 44, 46, 44, GOLD)


def church(w):
    T = (((845, DECK + 18), (610, 60), 0), ((668, 40), (430, 440), 1), ((490, 420), (0, 880), 2))
    for (x0, y0), (x1, y1), q in T:
        w.part = "roof"; L = math.hypot(x1 - x0, y1 - y0); m = max(2, int(L / 74)); zz = (470, 470, 400)[q]
        for e in (-1, 1):
            d = W.unit(np.array([(x1 - x0) * e, y1 - y0, 0])); n = W.unit(np.array([(y1 - y0) * e, -(x1 - x0), 0]))
            for i in range(m):
                p = np.array([(x0 + (x1 - x0) * (i + 0.5) / m) * e, y0 + (y1 - y0) * (i + 0.5) / m, 0]); nz = int(2 * zz / 118)
                for k in range(nz):
                    z = -zz + 2 * zz * (k + 0.5) / nz; w.plate(p + Z * z, W.unit(n + d * -0.10), d, (113, 15, L / m * 1.0), RUBY if (i + k + q) % 5 else JADE)
        w.part = "gold figure on the edge of the roof" if q else "roof"
        if q:
            for e in (-1, 1):
                for k in range(4):
                    p = np.array([(x0 + 14) * e, y0 + 44, -zz + 2 * zz * (k + 0.5) / 4]); w.plate(p, X, UP, (24, 20, 66), GOLD); w.plate(p + UP * 48, X, UP, (18, 18, 20), GOLD); w.plate(p + UP * 18, X, W.unit(Z + UP * 0.2), (13, 12, 70), GOLD)
    w.part = "wooden front"
    def inside(x, y):
        x = abs(x)
        for (x0, y0), (x1, y1), q in T:
            if min(y0, y1) <= y <= max(y0, y1):
                return x < x0 + (x1 - x0) * (y - y0) / (y1 - y0) - 14
        return False
    for z in (506.0, -506.0):
        for i in range(-13, 14):
            x = 62.0 * i; y = DECK + 60
            while y < 860:
                if inside(x, y + 46) and (z < 0 or math.hypot(x, y) > 484) and math.sqrt(x * x + y * y + z * z) < 1080:
                    w.plate(np.array([x, y, z]), Z, UP, (57, 16, 98), RUBY if (i + int(y / 102)) % 4 else W.BLUE)
                y += 102
    w.part = "cross on the top"
    w.plate(np.array([0, 955.0, 260]), Z, UP, (18, 18, 130), GOLD); w.plate(np.array([0, 978.0, 260]), Z, X, (18, 18, 74), GOLD)
    w.part = "door"
    for e in (-1, 1):
        w.plate(np.array([(655.0) * e, -330, 524]), Z, UP, (86, 14, 190), GOLD); w.plate(np.array([655.0 * e, -322, 536]), Z, UP, (12, 12, 150), RUBY)


def lorry(w):
    w.part = "beam under the church"
    for i in range(-8, 9):
        w.plate(np.array([101.0 * i, DECK - 14, 0]), UP, Z, (44, 34, 1010 if abs(i) > 1 else 1060), JADE)
    for j in range(-3, 4):
        w.plate(np.array([0, DECK - 44, 150.0 * j]), UP, X, (36, 24, 1640), GOLD)
    w.part = "small wheel"
    for e in (-1, 1):
        for a in range(4):
            for j in range(13):
                x = (260 + 160.0 * a) * e; z = -516 + 86.0 * j
                if math.sqrt(x * x + z * z + 540 ** 2) < 1100:
                    g = 0.16 * math.sin(0.5 * j); w.ring(np.array([x, FL + 33, z]), W.unit(X + Z * g), 24, 30, 17, 9, RUBY if j % 2 else JADE)
    w.part = "man with a box on a strap"
    p, f, u, s = man(w, np.array([20.0, FL, 760.0]), W.unit(np.array([0, 0, -1])), GOLD, 0.58, GOLD, ((0.8, 0.1), (0.8, 0.1)), JADE); w.plate(p(82, 168, 0), u, s, (56, 32, 96), RUBY)
    for e in (-1, 1):
        w.plate(p(82, 200, 28 * e), s, u, (8, 8, 38), JADE)


def town(w):
    w.part = "road"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 94.0 * i, 94.0 * j
            if math.hypot(x, z) < 930:
                w.plate(np.array([x, FL - 13, z]), UP, X, (89, 15, 89), W.BLUE if abs(i) < 9 else JADE)
    w.part = "crack in the ground"
    P = [np.array([-880.0 + 62 * i, FL + 6, 330 + 60 * (-1) ** i + 14.0 * i]) for i in range(5)]
    for a, b in zip(P, P[1:]):
        d = b - a; L = float(np.linalg.norm(d)); w.plate((a + b) / 2, UP, d / L, (18, 12, L * 0.95), RUBY)
    w.part = "crowd"
    r = np.random.default_rng(2025)
    for q in range(40):
        e = 1 if q % 2 else -1; t = q // 2; x = (330 + 74.0 * (t % 7)) * e; z = 800 - 86.0 * (t // 7) - 26 * (t % 7) + 20 * r.random()
        if math.sqrt(x * x + z * z + 330 ** 2) > 1080 or z < 600 or q in (4, 9):
            continue
        k = 0.34 + 0.12 * r.random(); t2 = (RUBY, JADE, GOLD)[int(r.integers(0, 3))]; w.part = "crowd"; man(w, np.array([x, FL, z]), W.unit(np.array([-0.5 * e, 0, -1])), t2, k, GOLD if t2 != GOLD else RUBY, ((0.6, 2.2), (0.3, 0.1)) if q % 3 == 0 else ((0.6, 0.6), (0.6, 0.6)), JADE if t2 != JADE else RUBY)
        if q % 3 == 0:
            w.part = "small flag"; c = np.array([x, FL + 330 * k + 56, z]); w.plate(c, X, UP, (6, 6, 76), W.BLUE); w.plate(c + UP * 24 + X * 26, Z, X, (30, 6, 48), JADE); w.plate(c + UP * 24 + X * 26 + Z * 6, Z, X, (8, 6, 48), GOLD); w.plate(c + UP * 24 + X * 18 + Z * 8, Z, UP, (8, 6, 30), GOLD)
    w.part = "long table with cups on"
    for e in (-1, 1):
        c = np.array([215.0 * e, FL, 700.0]); d = W.unit(np.array([0.12 * e, 0, 1]))
        w.plate(c + UP * 62, UP, d, (52, 11, 300), GOLD)
        for i in range(7):
            q = c + d * (-126 + 42 * i) + UP * 82; w.ring(q, UP, 9, 18, 6, 7, JADE if i % 2 else RUBY)
        for i in (-1, 1):
            w.plate(c + d * 130 * i + UP * 28, d, UP, (44, 10, 54), GOLD)
    w.part = "king"
    p, f, u, s = man(w, np.array([-120.0, FL, 850.0]), W.unit(np.array([0.2, 0, -1])), RUBY, 0.52, GOLD, ((0.8, 1.6), (0.2, 0.0)), JADE); w.ring(p(0, 322, 0), u, 34, 30, 10, 9, GOLD)
    w.part = "brass band"
    for q in range(5):
        c = np.array([-560.0 - 50 * (q % 3), FL, 690.0 - 78 * (q % 3) - 74 * (q // 3) * 1.0 + 0]); p, f, u, s = man(w, c, W.unit(np.array([0.8, 0, 0.1])), JADE, 0.46, GOLD, ((1.0, 1.1), (1.0, 1.1)), RUBY); w.rod([p(70, 262, 0), p(150, 276, 0)], 13, 13, 40, GOLD, normal=u); w.ring(p(176, 282, 0), f, 22, 20, 8, 8, GOLD)
    w.part = "reindeer who was going the other way"
    c = np.array([610.0, FL + 86, 640.0]); f = W.unit(np.array([-0.4, 0, 0.9])); s = np.cross(UP, f)
    for i in range(3):
        w.plate(c + f * (-40 + 40 * i), UP, f, (44, 50, 39), GOLD)
    w.plate(c + f * 76 + UP * 40, W.unit(UP - f * 0.5), W.unit(f + UP * 0.8), (28, 26, 62), GOLD); w.plate(c + f * 116 + UP * 66, UP, f, (26, 26, 52), GOLD)
    for e in (-1, 1):
        a = c + f * 98 + UP * 84 + s * 11 * e; w.rod([a, a + UP * 50 + s * 30 * e - f * 26, a + UP * 110 + s * 38 * e, a + UP * 146 + s * 16 * e + f * 24], 10, 10, 34, JADE, normal=f)
        for i in range(2):
            b = a + UP * (52 + 40 * i) + s * 33 * e; w.plate(b + f * 20 + UP * 10, s, W.unit(f + UP * 0.7), (8, 8, 40), JADE)
        for b in (-1, 1):
            w.plate(c + f * 38 * b + s * 16 * e - UP * 52, s, UP, (12, 12, 62), GOLD)
    w.part = "lamp post lying down"
    for x, z in ((-790.0, 80.0), (800.0, 120.0), (-780.0, -190.0), (800.0, -160.0)):
        w.rod([np.array([x + 90, FL + 16, z - 60]), np.array([x, FL + 16, z + 120])], 15, 15, 66, JADE, normal=UP); w.plate(np.array([x - 8, FL + 20, z + 142]), UP, X, (34, 24, 44), GOLD)


def mine(w):
    w.part = "hill with steps cut into it"
    for j in range(9):
        y = FL + 50 + 74 * j; half = 0.90 - 0.075 * j; R = min(985 - 0 * j, math.sqrt(1125 ** 2 - (abs(y) + 40) ** 2)); m = max(3, int(2 * half * R / 104))
        for k in range(m):
            for side in (-1,):
                a = -math.pi / 2 - 0.42 + half * (2 * (k + 0.5) / m - 1); w.plate(on_(a, y, R), W.unit(on_(a, -0.25, 1)), UP, (2 * half * R / m * 0.95, 14, 66), JADE if j % 2 else W.BLUE); w.plate(on_(a, y + 36, R - 30), UP, on_(a, 0, 1), (2 * half * R / m * 0.95, 12, 52), W.BLUE)
    w.part = "tower with a wheel on top"
    c = np.array([-640.0, 210.0, -720.0]); f = W.unit(-np.array([c[0], 0, c[2]])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([c + s * 74 * e - UP * 170, c + s * 30 * e + UP * 150], 22, 22, 54, GOLD, normal=f)
    for i in range(4):
        w.plate(c + UP * (-120 + 72 * i), f, W.unit(s + UP * 0.45 * (-1) ** i), (13, 13, 128 - 20 * i), GOLD)
    w.ring(c + UP * 200, f, 62, 18, 18, 18, GOLD)
    for i in range(4):
        g = math.pi * i / 4; w.plate(c + UP * 200 + f * 4 * i, f, s * math.cos(g) + UP * math.sin(g), (9, 7, 104), RUBY)


def build(w):
    light(w)
    church(w)
    lorry(w)
    town(w)
    mine(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "light in the big window", "bar of the big window", "roof", "gold figure on the edge of the roof", "wooden front", "cross on the top", "door", "beam under the church", "small wheel", "man with a box on a strap", "road", "crack in the ground", "crowd", "small flag", "long table with cups on", "king", "brass band", "reindeer who was going the other way", "lamp post lying down", "hill with steps cut into it", "tower with a wheel on top")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Vikinghall", "cytoplasm": ("Roadworks", "even"), "sky": "Moosemorning"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Ram", "element": "Charge", "count": 4},
    {"species": "MuskOx", "element": "Space", "count": 4},
]
HIVES = []
