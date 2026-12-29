"""A park in Paris in the summer of 1878, with something in it that is not finished."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "onlytheheadsofar"
SEED = 5174
NAME = "It Is Only the Head So Far"
DESCRIPTION = "They had run out of money. It was going to be a present for America, and it was going to be the tallest lady in the world, and so far there was the head. So they put the head in a park, on the grass, with a wooden stair up the inside of the neck, and charged for it. You went up in the dark, and it rang like a saucepan if you hit it, and somebody always did. At the top there was a row of windows, in the crown, and you could look out, and wave at your aunt. She was brown then. She was the colour of a new penny, and nobody had told her about the green. The hand had gone to Philadelphia by itself, with the torch in it, and people were eating their sandwiches on that. The rest was in a yard by some houses, going up a bit at a time over the roofs, so that a man in the third floor front opened his shutters one day and there was a knee. When she was done they took her all to pieces again, and put her in two hundred and fourteen boxes, and they had to write on each one what it was. People say that it is his mother's face. He never said so. The core is the head. She is trying to look at the horizon, and there are nine people in her hair."
ORIGIN = {
    "maker": "a man who may have used his mother's face",
    "today": "if there is no money then show them the head",
    "needs": "a round yard of wooden scaffolding with ladders and planks up the sides and tall narrow houses with shutters looking over, trees like round balls, a crowd with parasols and tall hats, boxes with numbers on, an enormous foot in a sandal with a man asleep against the toe, a stall that sells little ones, and in the middle an enormous copper head with a calm face and waves of hair, a crown with a row of windows and people waving out of them, and seven long points",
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


def head(w):
    """She is trying to look at the horizon, and there are nine people in her hair."""
    def skin_(x, y, d):
        if d @ FACE > 0.0 and abs(x) < 0.86 - 0.34 * max(0, y) and y < 0.52:
            return GOLD
        return RUBY if int(math.floor(7 * d[1] + 1.1 * math.sin(5 * math.atan2(d[0], d[2])))) % 2 else None
    w.part = "copper face"
    coat(w, skin_, 2300, 490)
    w.part = "wave of hair"
    for e in (-1, 1):
        for q in range(7):
            P = []
            for t in np.linspace(0, 1, 14):
                x = e * (0.03 + 1.02 * t + 0.10 * q); y = 0.58 - 0.95 * t ** 2 * (1 - 0.05 * q) + 0.052 * math.sin(11 * t + 1.2 * q) - 0.02 * q + 0.10 * q * (1 - t) * 0.6
                p, n = spot(FACE, x, y, 522 + 5 * (q % 2)); P.append(p)
            w.rod(P, 38, 32, 42, RUBY, normal=None, taper=lambda t: 1.0) if False else [w.plate((P[i] + P[i + 1]) / 2, W.unit(P[i] + P[i + 1]), P[i + 1] - P[i], (34, 30, 0.93 * float(np.linalg.norm(P[i + 1] - P[i]))), RUBY) for i in range(13)]
    w.part = "eye"
    for e in (-1, 1):
        for lift, a0, h in ((0.055, 0.0, 1), (-0.052, 0.0, -1)):
            for k in range(7):
                g = -1 + 2 * (k + 0.5) / 7; p, n = spot(FACE, e * 0.31 + 0.135 * g, 0.13 + lift * (1 - g * g) , 518); w.plate(p, n, X + UP * (-2 * g * lift / 0.135) * 1.0, (15, 26, 24), RUBY)
        p, n = spot(FACE, e * 0.31, 0.13, 512); w.plate(p, n, X, (34, 18, 62), W.BLUE); w.plate(p + n * 14, n, X, (24, 14, 24), JADE)
        for k in range(8):
            g = k / 7; p, n = spot(FACE, e * (0.12 + 0.36 * g), 0.255 + 0.05 * math.sin(math.pi * g) - 0.045 * g, 520); w.plate(p, n, X * e + UP * (0.35 - 0.7 * g), (24, 28, 27), RUBY)
    w.part = "nose"
    for k in range(7):
        g = k / 6; p, n = spot(FACE, 0, 0.21 - 0.36 * g, 520 + 34 * g); w.plate(p, W.unit(n + UP * 0.25), UP, (40 + 26 * g, 32, 29), GOLD)
    for e in (-1, 1):
        p, n = spot(FACE, e * 0.075, -0.155, 528); w.plate(p, n, X, (30, 28, 30), GOLD)
    w.part = "mouth"
    for k in range(9):
        g = -1 + 2 * (k + 0.5) / 9
        p, n = spot(FACE, 0.185 * g, -0.315 + 0.022 * abs(math.sin(math.pi * g)) - 0.008 * g * g, 524); w.plate(p, n, X, (17, 26, 19), RUBY)
        p, n = spot(FACE, 0.165 * g, -0.385 + 0.030 * g * g, 526); w.plate(p, n, X, (24, 28, 17), RUBY)
    w.part = "crown"
    C = np.array([0.0, 330.0, 20.0]); ax = W.unit(UP - Z * 0.16); s, v = X, np.cross(X, ax) * -1
    f = lambda g, r, h: C + (X * math.sin(g) + W.unit(np.cross(X, ax)) * math.cos(g)) * r + ax * h
    sgn = 1.0 if W.unit(np.cross(X, ax))[2] > 0 else -1.0
    def ring_(g, r, h):
        return C + (X * math.sin(g) + W.unit(np.cross(X, ax)) * sgn * math.cos(g)) * r + ax * h
    n = 44
    for k in range(n):
        g = math.tau * (k + 0.5) / n; o = W.unit(ring_(g, 1, 0) - C)
        for h, t, b, th in ((40, GOLD, 34, 40), (150, GOLD, 34, 40)):
            w.plate(ring_(g, 452, h), o, ax, (math.tau * 452 / n * 0.92, th, b), t)
        if k % 2 == 0:
            w.plate(ring_(g + math.pi / n, 448, 95), o, ax, (18, 26, 70), GOLD)
    w.part = "somebody looking out of the crown"
    for q, g in enumerate(np.linspace(-1.14, 1.14, 9)):
        g = math.tau * (round(g / (math.tau / 22)) + 0.0) / 22; o = W.unit(ring_(g, 1, 0) - C); c = ring_(g, 440, 86); ball(w, c, 23, ax, W.BLUE if q % 2 else GOLD, 15, 9)
        if q % 3 == 1:
            w.ring(c + ax * 22, ax, 26, 9, 11, 9, JADE)
        if q % 2 == 0:
            t = np.cross(ax, o); w.rod([c + t * 20 + o * 12, c + t * 38 + o * 52, c + t * 46 + o * 74 + ax * 34], 11, 11, 32, JADE, normal=o)
    w.part = "long point"
    for q in range(7):
        a = math.radians(-60 + 20 * q); c = np.array([370 * math.sin(a), 505.0 + 30 * math.cos(a), 200 + 150 * math.cos(a)]); d = W.unit(X * math.sin(a) * 1.15 + UP * math.cos(0.8 * a) - Z * 0.12)
        L = 420.0
        while float(np.linalg.norm(c + d * (L + 40))) > 1140:
            L -= 10
        w.rod([c + d * (10 + L * t) for t in np.linspace(0, 1, 9)], 62, 40, 44, GOLD, normal=Z, taper=lambda t: 1.1 - 0.9 * t)
    w.part = "neck"
    for j in range(4):
        w.ring(np.array([0.0, -500.0 - 42 * j, 0.0]), UP, 300 + 14 * j, 39, 26, 30, GOLD if j < 3 else RUBY)


def yard(w):
    n = 36
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        h = (3, 5, 4, 6, 4, 5)[(k // 3) % 6]; col = (k // 3)
        for j in range(8 + h % 3):
            y = -640 + 112 * j; R = min(1050, math.sqrt(1125 ** 2 - (abs(y) + 58) ** 2) - 12); w.part = "house"
            if k % 3 == 1 and j % 2 == 1:
                w.part = "shutter"; tt = np.cross(UP, o)
                for e in (-1, 1):
                    w.plate(on_(a, y, R - 14) + tt * 66 * e, o, UP, (34, 11, 96), JADE if col % 2 else RUBY)
                if (k * j) % 5 == 2:
                    w.part = "neighbour"; ball(w, on_(a, y - 14, R - 8), 28, UP, GOLD, 17, 10)
                continue
            w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.95, 14, 107), W.BLUE)
    w.part = "scaffold pole"
    for k in range(20):
        a = math.tau * (k + 0.5) / 20
        if math.sin(a) > 0.80:
            continue
        P = [on_(a, y, min(890, math.sqrt(1100 ** 2 - y * y) - 40)) for y in np.linspace(-690, 560, 15)]
        w.rod(P, 18, 19, 84, GOLD, normal=on_(a, 0, 1))
    w.part = "plank walk"
    for y in (-330, 40, 400):
        for k in range(60):
            a = math.tau * (k + 0.5) / 60
            if math.sin(a) > 0.78:
                continue
            R = min(890, math.sqrt(1100 ** 2 - y * y) - 40); w.plate(on_(a, y, R - 34), UP, on_(a, 0, 1), (math.tau * R / 60 * 0.88, 14, 58), JADE if y == 40 else RUBY)
    w.part = "ladder"
    for a in (-0.25, math.pi + 0.25, -1.2, math.pi + 1.2):
        t = np.cross(UP, on_(a, 0, 1))
        for e in (-1, 1):
            w.rod([on_(a + 0.0, y, 800 - 0.02 * y) + t * (24 * e + 0.25 * (y + 170)) for y in np.linspace(-690, 20, 11)], 12, 12, 62, W.BLUE, normal=on_(a, 0, 1))
        for y in range(-650, 10, 66):
            w.plate(on_(a, y, 800 - 0.02 * y) + t * 0.25 * (y + 170), on_(a, 0, 1), t, (10, 10, 38), W.BLUE)
    w.part = "grass"
    for R in range(80, 780, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (92, 15, 79), W.BLUE)


def people(w):
    w.part = "enormous foot"
    c = np.array([-560.0, FL, 420.0]); f = W.unit(Z * 0.9 + X * 0.35); s = np.cross(UP, f)
    for q in range(6):
        h = (118, 108, 88, 70, 56, 46)[q]; w.ring(c + f * (-90 + 46 * q) + UP * (h * 0.62 + 6), f, h * 0.62, 43, 22, 13, GOLD)
    for q in range(5):
        ball(w, c + f * (176 - 9 * q) + s * (52 - 26 * q) + UP * (32 - 2 * q), 25 - 3 * q, UP, GOLD, 15, 11)
    w.plate(c + f * 30 + UP * 1, UP, f, (150, 15, 330), RUBY)
    w.part = "somebody in the crowd"
    for x, z, fx, fz, t, k, hat in ((540, 520, -0.7, -0.3, RUBY, 1.05, 1), (700, 330, -0.8, -0.2, JADE, 1.0, 0), (330, 730, 0.1, -1.0, JADE, 0.95, 0), (-300, 750, 0.2, -1.0, RUBY, 1.0, 1), (-730, 190, 0.8, -0.3, JADE, 1.0, 1), (620, -10, -0.8, 0.3, RUBY, 1.0, 1)):
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(X * fx + Z * fz), t, k, GOLD, ((0.7, 0.9), (0.4, -0.5)), W.BLUE)
        if hat:
            w.ring(p(-6, 336 * k, 0), u, 50 * k, 10, 14, 11, W.BLUE); w.ring(p(-6, 372 * k, 0), u, 32 * k, 56, 13, 9, W.BLUE)
        else:
            w.rod([p(84 * k, 300 * k, -50 * k), p(60 * k, 430 * k, -20 * k)], 10, 10, 62, W.BLUE, normal=f); top = p(60 * k, 440 * k, -20 * k)
            for g in range(10):
                d = f * math.cos(math.tau * g / 10) + s * math.sin(math.tau * g / 10); w.plate(top + d * 62 - u * 14, W.unit(u + d * 0.45), d, (40, 9, 84), RUBY if g % 2 else GOLD)
    w.part = "box with a number"
    for q, (x, z, y) in enumerate(((480, 700, 0), (560, 640, 0), (430, 590, 1))):
        pass
    for q, (x, z, y, a) in enumerate(((-90, 800, 0, 0.1), (150, 790, 0, -0.1), (40, 700, 0, 0.0))):
        c = np.array([float(x), FL + 46 + 88 * y, float(z)]); f = W.unit(Z + X * a); s = np.cross(UP, f)
        if q == 2:
            continue
        for d, a_ in ((f, s), (-f, s), (s, f), (-s, f), (UP, f)):
            pan(w, c + d * 42, d, a_, 86, 86, RUBY, 44, 9)
        for e in (-1, 1):
            w.plate(c + UP * 51 + s * 20 * e, UP, f, (11, 8, 78), GOLD)
    w.part = "stall with little ones"
    c = np.array([690.0, FL, -330.0]); f = W.unit(-X + Z * 0.7); s = np.cross(UP, f); pan(w, c + UP * 100, UP, s, 260, 100, RUBY, 62, 12)
    for e in (-1, 1):
        for b in (-1, 1):
            w.rod([c + s * 116 * e + f * 38 * b + UP * 6, c + s * 116 * e + f * 38 * b + UP * 88], 13, 13, 40, GOLD, normal=f)
    for q in range(5):
        p = c + s * (-96 + 48 * q) + UP * 110; w.ring(p + UP * 20, UP, 14, 36, 10, 6, JADE); ball(w, p + UP * 54, 13, UP, JADE, 9, 7); w.rod([p + UP * 36 + s * 14, p + UP * 88 + s * 22], 8, 8, 24, GOLD, normal=f)


def build(w):
    head(w)
    people(w)
    yard(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "copper face", "wave of hair", "eye", "nose", "mouth", "crown", "somebody looking out of the crown", "long point", "neck", "house", "shutter", "neighbour", "scaffold pole", "plank walk", "ladder", "grass", "enormous foot", "somebody in the crowd", "box with a number", "stall with little ones")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bandstand", "membrane": "Girders", "cytoplasm": ("Sundayclub", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Butterfly", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
