"""A courtyard in Diyarbakir, in the year 1206, with a clock in it, at nearly half past."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "everyhalfhour"
SEED = 5226
NAME = "Every Half an Hour He Hits It on the Head"
DESCRIPTION = "The King asked him to write it all down, so he did. He had been making things for the palace for twenty-five years. He made a boat with a band in it, for parties, and a lady who comes out of a door with a towel, and a machine for lifting water that a fish could have worked. This one is the clock. It is an elephant, which is from India, and the water in it is from Greece. The dragons are Chinese and the carpet is Persian and the man is an Arab, because he thought that everybody ought to be in it. There is a bowl floating in the tummy, with a very small hole in the bottom. It fills up slowly. When half an hour has gone by it sinks, and that pulls a string, and a ball drops out of the top, and the bird goes round, and the ball falls in the mouth of a dragon, and the dragon is heavy now, so it swings right down and puts the ball in a pot, and that pulls the bowl up again. The man at the front hits the elephant with a mallet. Then it goes quiet, and the man with the pen starts going round again, very slowly, and you know what the time is by where he is pointing. It has not once been late. The core is the tummy. If you put your ear on it you can hear the hole."
ORIGIN = {
    "maker": "somebody who thought that everybody ought to be in it",
    "today": "if a bowl has a hole in it then it can tell you the time",
    "needs": "a courtyard with arches all round it and blue tiles, orange trees in pots, an elephant as big as a house with a carpet on its back, gold bells round the edge, a tower with four posts standing on the carpet and a small dome on it, a bird on the very top, two dragons on a pole with their necks bent right over and their mouths open, a gold ball that has just dropped, a man sitting up on the balcony who can not decide which dragon, a man on the elephant's neck with a mallet in the air, a king on some cushions, a small boy with his fingers in his ears, and a cat who has gone under the cushions already",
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


class Turned:
    """whatever is put down looking out of the picture is put down looking to the left"""
    def __init__(self, w):
        object.__setattr__(self, "w", w)

    def __setattr__(self, k, v):
        setattr(self.w, k, v)

    def __getattr__(self, k):
        return getattr(self.w, k)

    def plate(self, c, n, a, s, t):
        r = lambda v: np.array([v[2], v[1], -v[0]], float)
        self.w.plate(r(c), r(n), r(a), s, t)

    def ring(self, c, axis, r, a, b, n, t):
        q = lambda v: np.array([v[2], v[1], -v[0]], float)
        self.w.ring(q(c), q(axis), r, a, b, n, t)

    def rod(self, pts, a, b, step, t, normal, taper=lambda t: 1.0):
        q = lambda v: np.array([v[2], v[1], -v[0]], float)
        self.w.rod([q(p) for p in pts], a, b, step, t, normal=q(normal), taper=taper)


def elephant(w):
    def skin_(x, y, d):
        if d[1] > 0.42 and abs(d[0]) < 0.80:
            q = (int((d[0] + 2) / 0.17) + int((d[2] + 2) / 0.17)) % 2
            return GOLD if abs(d[1] - 0.46) < 0.045 else (RUBY if q else W.BLUE)
        return JADE
    w.part = "tummy with a bowl in it"
    coat(w, skin_, 2450, 490)
    w = Turned(w)
    w.part = "bell on the carpet"
    for k in range(22):
        a = math.tau * k / 22; d = on_(a, 0, 0.90) + UP * 0.40; d = W.unit(d)
        if abs(d[2]) < 0.82:
            c = d * 540; w.plate(c, W.unit(d * np.array([1, 0, 1])), UP, (26, 22, 34), GOLD); w.plate(c - UP * 26, W.unit(d * np.array([1, 0, 1])), UP, (36, 28, 13), GOLD)
    w.part = "leg like a tree"
    for x, z in ((-250.0, 250.0), (250.0, 250.0), (-250.0, -250.0), (250.0, -250.0)):
        for j in range(7):
            y = FL + 26 + 52 * j; c = np.array([x * 1.08, y, z * 1.08])
            if float(np.linalg.norm(c)) > 560:
                w.ring(c, UP, 98 + (16 if j == 0 else 0), 48, 12, 14, JADE)
        for i in range(4):
            g = 0.5 + 0.7 * i; w.plate(np.array([x * 1.08, FL + 22, z * 1.08]) + on_(g, 0, 128), on_(g, 0, 1), UP, (44, 14, 36), GOLD)
    w.part = "head"
    H = np.array([-150.0, 70.0, 600.0])
    ball(w, H, 190, UP, JADE, 50, 12, tall=1.05)
    w.part = "ear like a sail"
    for e in (-1, 1):
        for i in range(5):
            for j in range(5):
                u, v = (i + 0.5) / 5, (j - 2) / 2.4
                if v * v + (u - 0.45) ** 2 * 1.6 < 0.95:
                    w.plate(H + np.array([e * (196 + 190 * u), 40 + 170 * v, -40 - 70 * u + 20 * math.sin(5 * u)]), W.unit(Z + X * 0.35 * e), UP, (36, 13, 66), W.BLUE)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(np.array([0.48 * e, 0.16, 0.86])); w.ring(H + n * 212, n, 26, 18, 13, 9, GOLD); w.plate(H + n * 216, n, UP, (22, 16, 22), RUBY)
    w.part = "trunk"
    pts = [H + np.array([0, -60.0, 124]), H + np.array([10, -240.0, 155]), H + np.array([30, -430.0, 130]), H + np.array([80, -560.0, 118]), H + np.array([160, -560.0, 130]), H + np.array([190, -480.0, 136])]; L = 0
    for i in range(len(pts) - 1):
        d = pts[i + 1] - pts[i]; l = float(np.linalg.norm(d)); m = max(1, int(round(l / 40)))
        for q in range(m):
            L += 1; w.ring(pts[i] + d * (q + 0.5) / m, d, max(22, 66 - 3.4 * L), l / m * 0.92, 11, max(7, 13 - L // 3), JADE if L % 3 else RUBY)
    w.part = "tusk"
    for e in (-1, 1):
        w.rod([H + np.array([96.0 * e, -120, 99]), H + np.array([130.0 * e, -210, 161]), H + np.array([120.0 * e, -220, 229])], 34, 34, 42, GOLD, normal=X, taper=lambda t: 1.1 - 0.7 * t)


def tower(w):
    w.part = "tower on the carpet"
    for ex in (-1, 1):
        for ez in (-1, 1):
            w.rod([np.array([150.0 * ex, 520.0, 130.0 * ez]), np.array([150.0 * ex, 880.0, 130.0 * ez])], 30, 30, 52, GOLD, normal=Z)
    for i in range(-2, 3):
        for j in range(-2, 3):
            w.plate(np.array([74.0 * i, 700.0, 66.0 * j]), UP, X, (62, 16, 70), RUBY)
    for y, R in ((900, 200), (944, 176), (984, 134), (1016, 78)):
        w.ring(np.array([0, float(y), 0]), UP, R, 44, 22, max(8, int(math.tau * R / 52)), JADE)
    w.part = "bird on the very top"
    c = np.array([0.0, 1070.0, 0.0]); w.plate(c, Z, X, (40, 34, 74), GOLD); w.plate(c + np.array([48.0, 28, 0]), Z, UP, (28, 24, 40), GOLD); w.plate(c + np.array([72.0, 34, 0]), Z, X, (12, 12, 20), RUBY); w.plate(c + np.array([-54.0, 14, 0]), Z, W.unit(-X + UP * 0.4), (30, 9, 44), RUBY)
    w.part = "dragon with its mouth open"
    for e in (-1, 1):
        N = 18; P = [np.array([e * (60 + 330 * math.sin(math.pi * 0.62 * t) + 40 * t), 800 + 130 * math.sin(math.pi * 0.95 * t) - 560 * max(0, t - 0.45) ** 1.4, 190 + 200 * t]) for t in np.linspace(0, 1, N + 1)]
        for i in range(N):
            d = P[i + 1] - P[i]; n = W.unit(np.cross(d, Z)); w.plate((P[i] + P[i + 1]) / 2, n, d, (46 - i, 40 - i, float(np.linalg.norm(d)) * 0.95), RUBY); w.plate((P[i] + P[i + 1]) / 2 + n * (32 if n[1] > 0 else -32) * 1.0, W.unit(np.cross(d, n)), n, (18, 9, 24), GOLD)
        h = P[-1]; d = W.unit(P[-1] - P[-2]); n = W.unit(np.cross(d, Z)); n = n if n[1] > 0 else -n
        for sg, L in ((1, 96), (-1, 78)):
            w.plate(h + d * 52 + n * 26 * sg, n, W.unit(d + n * 0.36 * sg), (44, 18, L), RUBY)
        w.plate(h + d * 14 + n * 50, n, W.unit(-d + n * 0.7), (14, 12, 50), GOLD); w.plate(h + d * 44 + n * 26 + Z * 27, Z, d, (15, 8, 15), GOLD)
    w.part = "ball that has just dropped"
    ball(w, np.array([330.0, 640.0, 470.0]), 34, UP, GOLD, 20, 12)
    w.part = "pot for the balls"
    for e in (-1, 1):
        c = np.array([e * 420.0, 250.0, 440.0]); [w.ring(c + UP * y, UP, R, 24, 13, 13, JADE) for y, R in ((-52, 36), (-26, 56), (0, 62), (26, 50), (52, 58))]
    w.part = "somebody who can not decide"
    p, f, u, s = man(w, np.array([0.0, 712.0, 150.0]), Z, JADE, 0.46, GOLD, ((0.3, 0.4), (0.3, 0.4)), JADE); w.ring(p(0, 336, 0), u, 21, 17, 13, 8, RUBY)
    w.part = "man with a mallet"
    p, f, u, s = man(w, np.array([600.0, 292.0, 160.0]), W.unit(X + Z * 0.3), RUBY, 0.62, GOLD, ((0.2, 1.7), (0.6, 0.2)), JADE); w.ring(p(0, 336, 0), u, 27, 22, 16, 9, W.BLUE); q = p(20, 414, -46); w.plate(q + UP * 30, f, W.unit(UP + f * 0.3), (12, 12, 84), GOLD); w.plate(q + UP * 80 + f * 22, UP, f, (48, 48, 70), GOLD)


def court(w):
    n = 13; w.part = "tiled wall"
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.76:
            continue
        o = on_(a, 0, 1); s = np.cross(UP, o); W2 = math.tau * 860 / n
        for i in range(7):
            u = W2 * (i - 3) / 7
            for j in range(13):
                y = FL + 48 + 92 * j; arch = 510 * math.sqrt(max(0.0, 1 - (u / (W2 * 0.37)) ** 2)) if abs(u) < W2 * 0.37 else 0
                if y < FL + arch * 1.15 or math.hypot(y + 46, 880) > 1135:
                    continue
                w.part = "tiled wall"; w.plate(on_(a, y, 866) + s * u, o, UP, (W2 / 7 * 0.95, 15, 88), W.BLUE)
                if (i + j) % 3 == 0:
                    w.part = "star on a tile"; c = on_(a, y, 846) + s * u
                    w.plate(c, o, UP, (34, 6, 34), JADE); w.plate(c - o * 8, o, W.unit(UP + s), (34, 6, 34), JADE)
        w.part = "arch"
        for i in range(17):
            g = math.pi * i / 16; c = on_(a, FL + 560 * math.sin(g) * (1 + 0.07 * math.sin(g) ** 6), 836) + s * W2 * 0.38 * math.cos(g); w.plate(c, o, W.unit(-s * W2 * 0.38 * math.sin(g) + UP * 560 * math.cos(g)), (30, 26, 60 + 34 * abs(math.cos(g))), GOLD if i % 2 else RUBY)
    w.part = "floor of the court"
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = np.array([90.0 * i, FL - 14, 90.0 * j])
            if math.hypot(p[0], p[2]) < 830:
                w.plate(p, UP, X, (86, 18, 86), JADE if i % 4 == 0 and j % 4 == 0 else W.BLUE)
    w.part = "orange tree in a pot"
    for x, z in ((690.0, 260.0), (-740.0, 180.0), (620.0, -420.0), (-620.0, -420.0)):
        c = np.array([x, FL, z]); [w.ring(c + UP * y, UP, R, 34, 15, 12, RUBY) for y, R in ((20, 44), (56, 56))]; w.rod([c + UP * 76, c + UP * 190], 20, 20, 38, RUBY, normal=Z)
        for q, d in enumerate(W.fibonacci(34)):
            w.plate(c + UP * 268 + d * 82, d, W.unit(np.cross(d, UP + X * 0.1)), (30, 12, 42), JADE)
            if q % 4 == 1:
                w.plate(c + UP * 268 + d * 104, d, W.unit(np.cross(d, UP + X * 0.1)), (22, 20, 22), GOLD)
    w.part = "king on some cushions"
    c = np.array([470.0, FL, 640.0])
    for i in range(3):
        for j in range(2):
            w.plate(c + np.array([-80.0 + 80 * i, 20 + 34 * j, 0]), UP, Z, (74, 28, 128), (RUBY, GOLD, JADE)[(i + j) % 3])
    b = c + UP * 76; f = W.unit(np.array([-0.6, 0, -0.3])); s = np.cross(UP, f)
    for j in range(3):
        w.plate(b + UP * (24 + 34 * j), f, UP, (88 - 10 * j, 62, 32), RUBY)
    for e in (-1, 1):
        w.plate(b + UP * 16 + f * 56 + s * 38 * e, UP, W.unit(s * e + f), (32, 28, 80), JADE)
    ball(w, b + UP * 146, 34, UP, GOLD, 19, 11)
    for i in range(3):
        w.ring(b + UP * (182 + 15 * i), UP, 38 - 5 * i, 14, 14, 9, W.BLUE)
    w.part = "small boy with his fingers in his ears"
    p, f, u, s = man(w, np.array([-540.0, FL, 560.0]), W.unit(np.array([0.7, 0, 0.1])), GOLD, 0.56, GOLD, ((0.10, 0.72), (0.10, 0.72)), RUBY)
    w.part = "cat under the cushions"
    c = np.array([330.0, FL, 740.0]); w.plate(c + UP * 24 + X * 26, UP, X, (40, 40, 70), GOLD); w.rod([c - X * 0 + X * -20 + UP * 14, c - X * 70 + UP * 12, c - X * 100 + UP * 40], 12, 12, 34, GOLD, normal=UP)


def build(w):
    elephant(w)
    tower(w)
    court(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "tummy with a bowl in it", "bell on the carpet", "leg like a tree", "head", "ear like a sail", "eye", "trunk", "tusk", "tower on the carpet", "bird on the very top", "dragon with its mouth open", "ball that has just dropped", "pot for the balls", "somebody who can not decide", "man with a mallet", "tiled wall", "star on a tile", "arch", "floor of the court", "orange tree in a pot", "king on some cushions", "small boy with his fingers in his ears", "cat under the cushions")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clocks", "membrane": "Contraption", "cytoplasm": ("Waiting", "rings"), "sky": "Clockface"}
FLORA = [
    {"species": "Peacock", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.4},
    {"species": "Papyrus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Palm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Elephant", "element": "Mass", "count": 4},
    {"species": "Peafowl", "element": "Time", "count": 2},
    {"species": "Cobra", "element": "Charge", "count": 2},
    {"species": "Camel", "element": "Space", "count": 4},
]
HIVES = []
