"""The river side of the Houses of Parliament, in the last hot week of June 1858."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "openawindow"
SEED = 5209
NAME = "Nobody Is to Open a Window"
DESCRIPTION = "There were two and a half million people in London and all of it went into the river. It had done that for ages. Then there was a very hot summer. It did not rain, and the river went down, and what was in it did not. They had a brand new building, right on the edge, with a lovely view. By the middle of June nobody could go in the library. They soaked the curtains in lime. Every curtain. They put wet sheets up. It came through. One of the ministers ran out of a meeting bent over, with his papers in one hand and a handkerchief on his nose, and there was somebody there to write that down. People had been telling them about the river for years, and it had always been too expensive. It took them eighteen days. That is still the quickest that they have ever done anything. They found an engineer with a big moustache, and he drew eighty-two miles of brick pipes to go under all of it. And he worked out how wide they had to be, for everybody who lived there. And then he said, we are only going to do this once, and there is always something that you did not think of, and he made them twice as wide. They are still using them. The core is the Speaker. He has asked for order. He has asked for a peg."
ORIGIN = {
    "maker": "a very hot summer and a lot of people",
    "today": "if they have to smell it themselves then it takes eighteen days",
    "needs": "a tall room with pointed windows all round and every window shut, long wet curtains hanging at all of them, rows of green benches full of men in tall hats with handkerchiefs on their noses, one being carried out, one running, a clerk throwing white stuff out of a bucket, a mace on a table, flies, thick curly lines coming up out of the floor and in under the door, a rat with a peg on as well, a man with a big moustache rolling out a very long plan of some pipes, and in the middle, going a funny colour, an enormous face in a long curled wig with a clothes peg on its nose",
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
FACE = Z


def speaker(w):
    """He has asked for order. He has asked for a peg."""
    def skin_(x, y, d):
        if d @ FACE < 0.20 or y > 0.62:
            return None
        return JADE if y < -0.18 + 0.05 * math.sin(9 * x) else GOLD
    w.part = "face going a funny colour"
    coat(w, skin_, 2450, 490)
    w.part = "back of the wig"
    for d in W.fibonacci(760):
        if d @ FACE < 0.28 or d[1] > 0.55:
            w.plate(d * 512, d, np.cross(d, UP) + X * 0.01, (58, 13, 78), W.BLUE)
    w.part = "curl of the wig"
    for e in (-1, 1):
        for col in range(2):
            for j in range(10):
                y = 330 - 98 * j; z = 300 - 150 * col; x = 500 + 86 * col + (34 if j > 3 else 0)
                if y < -640:
                    continue
                w.ring(np.array([x * e, y, z]), W.unit(X * e * 0.2 + Z), 42, 96, 22, 11, RUBY if (j + col) % 2 else W.BLUE)
    for k in range(9):
        g = math.pi * (k + 0.5) / 9; w.ring(np.array([455 * math.cos(g), 330 + 235 * math.sin(g), 300.0]), Z, 40, 90, 22, 10, RUBY if k % 2 else W.BLUE)
    w.part = "eye that is watering"
    for e in (-1, 1):
        round_eye(w, 0.30 * e, 0.20, ((82, 24, W.BLUE), (44, 22, RUBY)), 514)
        for k in range(8):
            g = -1 + 2 * (k + 0.5) / 8; p, n = spot(FACE, 0.30 * e + 0.19 * g, 0.40 - 0.09 * g * e, 542); w.plate(p, n, X - UP * 0.4 * e, (28, 28, 30), RUBY)
        for j in range(3):
            p, n = spot(FACE, 0.36 * e + 0.03 * e * j, 0.00 - 0.10 * j, 520); w.plate(p, n, UP, (24, 20, 34), W.BLUE)
    w.part = "nose"
    for j in range(8):
        p, n = spot(FACE, 0.0, 0.16 - 0.052 * j, 530 + 16 * j); w.plate(p, n, UP, (62 + 11 * j, 46 + 14 * j, 30), GOLD)
    w.part = "clothes peg"
    p, n = spot(FACE, 0.0, -0.10, 640)
    for e in (-1, 1):
        w.rod([p + X * e * x + n * z + UP * 0 for x, z in ((64, -80), (60, -20), (46, 35), (58, 90), (74, 130))], 58, 30, 46, RUBY, normal=X)
    w.ring(p + n * 34, UP, 30, 74, 14, 10, W.BLUE)
    w.part = "mouth shut tight"
    for k in range(11):
        g = -1 + 2 * (k + 0.5) / 11; p, n = spot(FACE, 0.22 * g, -0.46 + 0.028 * math.sin(6 * g), 520); w.plate(p, n, X + UP * 0.6 * math.cos(6 * g), (26, 24, 22), RUBY)
    w.part = "white bands"
    for e in (-1, 1):
        for j in range(3):
            w.plate(np.array([40.0 * e, -560.0 - 44 * j, 350.0 + 12 * j]), Z, UP + X * -0.1 * e, (70, 12, 42), GOLD)


def house(w):
    n = 32
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); f = -o; t = np.cross(UP, o)
        if math.sin(a) > 0.74:
            continue
        win = k % 3 != 0
        for j in range(12):
            y = -650 + 98 * j; R = min(1040, math.sqrt(1130 ** 2 - (abs(y) + 50) ** 2) - 12)
            if win and 5 <= j <= 8:
                continue
            w.part = "panelled wall"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.97, 13, 94), W.BLUE)
        if win:
            w.part = "pointed window that is shut"; b = on_(a, 0, 1000)
            w.rod([b + t * x + UP * y for x, y in ((-84, -180), (-84, 60), (-60, 150), (0, 214), (60, 150), (84, 60), (84, -180))], 15, 18, 78, GOLD, normal=o)
            for x in (-28, 28):
                w.rod([b + t * x + UP * -180, b + t * x + UP * 150], 9, 9, 66, GOLD, normal=o)
            w.rod([b - t * 84 - UP * 20, b + t * 84 - UP * 20], 9, 9, 56, GOLD, normal=o)
        else:
            w.part = "long wet curtain"
            for i in range(5):
                x = (i - 2) * 50
                w.rod([on_(a, y, min(975, math.sqrt(1110 ** 2 - (abs(y) + 60) ** 2) - 50)) + t * (x * (0.7 if abs(y + 60) < 90 else 1.0)) + f * (14 if i % 2 else 0) for y in (330, 200, 60, -60, -200, -330)], 46, 9, 92, JADE if i % 2 else W.BLUE, normal=o)
    w.part = "floor"
    for R in range(80, 850, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m
            if math.hypot(R + 40, FL - 20) < 1118:
                w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (92, 15, 79), W.BLUE)
    for j in range(2):
        R = 700 + 120 * j; y0 = FL + 58 + 74 * j; m = int(math.tau * R / 84)
        for k in range(m):
            a = math.tau * k / m
            if math.sin(a) > 0.62 or abs(a - 3 * math.pi / 2) < 0.16:
                continue
            w.part = "green bench"; w.plate(on_(a, y0, R), UP, on_(a, 0, 1), (80, 13, 76), JADE); w.plate(on_(a, y0 + 46, R + 44), on_(a, 0, 1), UP, (82, 13, 74), JADE if k % 4 else W.BLUE); w.plate(on_(a, y0 - 32, R - 34), on_(a, 0, 1), UP, (80, 10, 46), W.BLUE)
            if k % 3 == 1:
                w.part = "honourable member"; c = on_(a, y0 + 8, R); f = -on_(a, 0, 1); s = np.cross(UP, f); t = RUBY if k % 2 else W.BLUE; w.ring(c + UP * 34, UP, 34, 58, 14, 8, t); w.ring(c + UP * 74, UP, 26, 18, 12, 7, t); ball(w, c + UP * 110, 25, UP, GOLD, 16, 9); w.plate(c + UP * 104 + f * 30, f, UP, (34, 8, 36), W.BLUE if t == RUBY else GOLD); w.rod([c + UP * 64 + s * 32, c + UP * 70 + s * 34 + f * 34, c + UP * 98 + f * 38 + s * 8], 14, 14, 28, t, normal=UP); w.ring(c + UP * 140, UP, 34, 7, 18, 9, RUBY); w.ring(c + UP * 164, UP, 22, 42, 9, 8, RUBY)
    w.part = "smell coming in"
    for q in range(13):
        a = 0.80 - q * (math.pi + 1.60) / 12; R0 = 640 + 40 * (q % 3); m = 12
        w.rod([on_(a + 0.075 * math.sin(1.25 * i + q), FL + 14 + 62 * i, R0 + 14 * math.cos(1.25 * i)) for i in range(m)], 20, 11, 50, JADE, normal=on_(a, 0, 1), taper=lambda t: 1.4 - 1.0 * t)
    w.part = "man with a very long plan"
    p, f, u, s = man(w, np.array([-400.0, FL, 730.0]), W.unit(X * 0.6 + Z), RUBY, 0.95, GOLD, ((0.7, 1.3), (0.7, 1.3)), W.BLUE)
    for e in (-1, 1):
        w.rod([p(0, 312, 52), p(34 * e, 304, 56), p(66 * e, 318, 40)], 20, 18, 30, W.BLUE, normal=f)
    pl = [p(0, 246, 116) + X * 0, p(-20, 180, 160), p(-40, 60, 180), p(-20, 12, 250), p(20, 10, 330)]; 
    for q in range(4):
        d = pl[q + 1] - pl[q]; L = float(np.linalg.norm(d)); c = (pl[q] + pl[q + 1]) / 2; nn = W.unit(np.cross(d, s)); nn = nn if nn @ (Z + UP) > 0 else -nn; w.plate(c, nn, W.unit(d), (170, 7, L * 0.95), W.BLUE)
        for i in (-1, 0, 1):
            w.plate(c + nn * 8 + s * 48 * i, nn, W.unit(d), (9, 5, L * 0.86), GOLD)
    w.part = "rat with a peg on as well"
    c = np.array([330.0, FL, 740.0]); f = W.unit(X * -0.4 + Z); s = np.cross(UP, f)
    for j in range(3):
        w.ring(c + UP * (22 + 32 * j), UP, 40 - 7 * j, 30, 14, 9, RUBY)
    h = c + UP * 128 + f * 12; ball(w, h, 27, UP, RUBY, 16, 9); w.rod([h + f * 22, h + f * 58 - UP * 8], 24, 22, 20, RUBY, normal=UP); w.plate(h + f * 60 - UP * 4 + s * 13, s, f, (18, 10, 62), GOLD); w.plate(h + f * 60 - UP * 4 - s * 13, s, f, (18, 10, 62), GOLD)
    for e in (-1, 1):
        w.ring(h + UP * 30 + s * 26 * e, f, 13, 9, 13, 8, GOLD)
    w.rod([c - f * 40 + UP * 10, c - f * 90 + UP * 8 + s * 30, c - f * 130 + UP * 14 + s * 10], 10, 10, 34, GOLD, normal=UP)


def build(w):
    speaker(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face going a funny colour", "back of the wig", "curl of the wig", "eye that is watering", "nose", "clothes peg", "mouth shut tight", "white bands", "panelled wall", "pointed window that is shut", "long wet curtain", "floor", "green bench", "honourable member", "smell coming in", "man with a very long plan", "rat with a peg on as well")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Eights", "membrane": "Casements", "cytoplasm": ("Backwardsonpurpose", "whorl"), "sky": "Cygnets"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
