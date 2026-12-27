"""The whole way round the world, in the winter of 1889, by the next train."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "seventytwodays"
SEED = 5315
NAME = "She Took One Bag and Somebody Else Went the Other Way"
DESCRIPTION = "It was only in a book that anybody had gone round the world in eighty days, and he had taken a servant. She worked for a newspaper in New York. She said that she would do it in less. The man in the office told her that she would need somebody to look after her, and a dozen trunks. So she got one dress, and one checked coat, and one small bag, and she went. It had soap in it, and needles, and slippers, and three hats, and a jar of cold cream that took up most of the room. She stopped for tea with the man who had written the book. She bought a monkey in Singapore. Nobody told her until Hong Kong that there was another one. A magazine had put its own reporter on a train on the same day, with six hours to pack, and she had gone round the other way. They must have passed each other somewhere, in the dark, on two different ships. There were storms on the last sea, and somebody said that it was the monkey, and that he should go over the side, and she said no. It took her seventy-two days, six hours, eleven minutes and fourteen seconds. The core is the world, and it is wearing the coat. The other one got back four days later, and she wrote a very good book about it as well."
ORIGIN = {
    "maker": "a newspaper that wanted a good story",
    "today": "if there is a ship then get on it",
    "needs": "a globe in a checked coat with two rows of buttons and a collar, a cap on the top, one track going all the way round it with a small red train on it and a ship on the far side, another train going the other way on a track of its own, a woman with one small bag and a cap, a monkey on a rail, a pagoda, a pyramid with a palm, a tower made of iron, a harbour with a statue holding up a torch, an elephant with a seat on, a steam ship in big waves, a telegraph pole with its wires, a calendar of seventy-two squares all crossed off, a jar of cold cream, a pile of trunks that nobody brought, a table with tea for two, and a crowd with its hats in the air",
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



FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)


def world(w):
    w.part = "checked coat"
    for j in range(18):
        t = -1.18 + 2.12 * (j + 0.5) / 18; R = 480 * math.cos(t); n = max(8, int(math.tau * R / 58))
        for i in range(n):
            a = math.tau * (i + 0.5) / n; d = on_(a, math.sin(t), math.cos(t))
            if d[2] > 0 and abs(d[0]) < 0.045:
                continue
            u = i * 40 // n; w.plate(d * 478, d, W.unit(UP - d * d[1]), (52, 11, 51), W.BLUE if (u + j) % 4 in (0, 1) and j % 4 in (0, 1) else JADE if u % 4 in (0, 1) or j % 4 in (0, 1) else RUBY)
    w.part = "button of the coat"
    for e in (-1, 1):
        for q in range(5):
            x, y = 0.15 * e, 0.36 - 0.21 * q; d = W.unit(np.array([x, y, math.sqrt(1 - x * x - y * y)])); w.ring(d * 497, d, 15, 14, 18, 9, GOLD)
    w.part = "collar of the coat"
    for e in (-1, 1):
        for q in range(6):
            t = q / 5; d = W.unit(np.array([e * (0.06 + 0.40 * t), 0.44 + 0.31 * t, 0.86 - 0.35 * t])); w.plate(d * 508 + UP * 4, W.unit(d + 0.35 * X * e), W.unit(np.array([0.55 * e, 0.85, -0.3])), (96 - 9 * q, 15, 48), RUBY)
    w.part = "sea at the top of the world"
    for j in range(5):
        t = 1.02 + 0.115 * j; R = 480 * math.cos(t); n = max(5, int(math.tau * R / 56))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; d = on_(a, math.sin(t), math.cos(t)); w.plate(d * 478, d, W.unit(UP - d * d[1] + 0.001 * X), (50, 10, 50), GOLD if math.sin(3 * a) + math.cos(5 * a + j) > 0.4 else JADE)
    w.part = "cap on the world"; ax = W.unit(np.array([-0.12, 1.0, 0.12]))
    for q in range(5):
        w.ring(ax * (500 + 26 * q), ax, 170 - 6 * q * q, 25, 30, 26 - 3 * q, JADE if q % 2 else W.BLUE)
    w.plate(ax * 632, ax, X, (54, 16, 54), RUBY); w.part = "peak of the cap"
    for q in range(-4, 5):
        d = W.unit(np.array([0.19 * q, 0, 1.0])); w.plate(ax * 494 + d * 226 - UP * 6, W.unit(UP + d * 0.35), d, (52, 9, 84 - 3 * abs(q)), JADE)


def way_round(w):
    for k, (R, ax, T, g) in enumerate(((575.0, W.unit(np.array([0.10, 1.0, 0.50])), RUBY, 1), (640.0, W.unit(np.array([-0.55, 1.0, 0.16])), JADE, -1))):
        u = W.unit(np.cross(ax, Z)); v = np.cross(ax, u); P = lambda a: (u * math.cos(a) + v * math.sin(a)) * R; w.part = "rail going round the world" if k == 0 else "rail going the other way"
        for e in (-15, 15):
            w.ring(ax * e, ax, R, 7, 7, 84, GOLD if k == 0 else W.BLUE)
        w.part = "sleeper"; n = 76
        for i in range(n):
            a = math.tau * i / n; w.plate(P(a) * (1 - 11 / R), W.unit(P(a)), ax, (12, 6, 52), RUBY if k == 0 else JADE)
        w.part = "small train" if k == 0 else "train going the other way"; s0 = min((i * 0.01 for i in range(628)), key=lambda a: -P(a)[2] * 1.0 + abs(P(a)[0] - (60 if k == 0 else 380)) * 0.8)
        for q in range(5):
            a = s0 - g * (0.122 if k == 0 else 0.110) * q; o = W.unit(P(a)); t = W.unit(np.cross(ax, o)) * g; c = P(a) + o * 28; w.plate(c + o * 6, o, t, (54, 48, 58), T if q else GOLD); w.plate(c + o * 34, o, t, (60, 8, 62), W.BLUE if q else RUBY)
            if q == 0:
                w.plate(c + o * 54 + t * 15, W.unit(np.cross(o, ax)), o, (14, 14, 32), RUBY)
                for m in range(4):
                    w.ring(c + o * (84 + 17 * m) - t * 17 * m, o, 9 + 4 * m, 9, 7, 7 + m, W.BLUE)


def places(w):
    r = np.random.default_rng(72); w.part = "sea"
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 78.0 * i + 39 * (j % 2), 78.0 * j
            if x * x + z * z < 890 ** 2:
                w.plate(np.array([x, FL + 9 * math.sin(x / 60 + z / 80) - 10, z]), W.unit(UP - X * 0.14 * math.cos(x / 60 + z / 80)), X, (70, 9, 74), JADE if (i + 2 * j) % 8 == 0 and (i * 3 + j) % 9 else W.BLUE)
    w.part = "pagoda"; c = on_(0.10, FL, 860)
    for q in range(6):
        k = 92 - 10 * q
        for a in range(4):
            d = on_(math.pi / 2 * a + 0.5, 0, 1); w.plate(c + UP * (34 + 78 * q) + d * k * 0.40, d, UP, (k * 0.8, 12, 50), W.BLUE); w.plate(c + UP * (68 + 78 * q) + d * k * 0.70, W.unit(d * 0.5 + UP), np.cross(UP, d), (k * 0.55, 10, k * 1.7), RUBY)
    w.rod([c + UP * 480, c + UP * 560], 11, 11, 40, GOLD, normal=Z)
    w.part = "pyramid"; c = on_(2.92, FL, 850)
    for q in range(9):
        k = 124 - 13 * q
        for a in range(4):
            d = on_(math.pi / 2 * a + 0.35, 0, 1); t = np.cross(UP, d)
            for e in (-0.5, 0.5):
                w.plate(c + UP * (16 + 29 * q) + d * k + t * k * e, d, t, (27, 20, k * 0.93), GOLD if (q + a) % 4 else W.BLUE)
    w.part = "palm"; b = on_(2.62, FL, 800); w.rod([b, b + UP * 110 + X * 14, b + UP * 220 + X * 40], 16, 16, 40, RUBY, normal=Z)
    for q in range(8):
        d = on_(math.tau * q / 8, 0, 1); t = b + UP * 222 + X * 40; w.rod([t, t + d * 58 + UP * 26, t + d * 112 - UP * 18], 24, 6, 40, JADE, normal=UP)
    w.part = "tower made of iron"; c = on_(3.42, FL, 860)
    for q in range(10):
        h = 46 * q; k = 92 * (1 - q / 10.0) ** 1.7 + 9
        for a in range(4):
            d = on_(math.pi / 2 * a + 0.8, 0, 1); k2 = 92 * (1 - (q + 1) / 10.0) ** 1.7 + 9; p, z = c + UP * h + d * k, c + UP * (h + 46) + d * k2; w.plate((p + z) / 2, d, W.unit(z - p), (13, 13, 46), RUBY)
        if q in (2, 5):
            w.plate(c + UP * h, UP, X, (k * 1.9, 11, k * 1.9), GOLD)
    w.part = "statue with a torch"; c = on_(5.75, FL, 830); f = -on_(5.75, 0, 1); s = np.cross(f, UP)
    for q in range(3):
        w.plate(c + UP * (24 + 46 * q), UP, s, (112 - 22 * q, 44, 112 - 22 * q), W.BLUE)
    for q in range(4):
        w.plate(c + UP * (164 + 42 * q), f, UP, (62 - 6 * q, 40, 40), JADE)
    w.plate(c + UP * 336, f, UP, (34, 34, 38), JADE); w.rod([c + UP * 296 + s * 26, c + UP * 356 + s * 44, c + UP * 404 + s * 46], 18, 18, 38, JADE, normal=f); w.ring(c + UP * 432 + s * 46, UP, 13, 34, 11, 8, GOLD)
    for q in range(7):
        b = math.pi * (q + 0.5) / 7; g = s * math.cos(b) + UP * math.sin(b); w.plate(c + UP * 344 + g * 42, f, g, (7, 7, 34), GOLD)
    w.part = "steam ship"; a = 4.35; c = on_(a, FL + 8, 760); g = on_(a + 1.57, 0, 1); o = on_(a, 0, 1)
    for q in range(3):
        for x in (-1, 0, 1):
            w.plate(c + UP * (16 + 28 * q) + g * x * (76 + 5 * q), o, g, (26, 70, 73 + 5 * q), RUBY if q < 2 else W.BLUE)
    w.plate(c + UP * 106, o, g, (26, 48, 130), W.BLUE)
    for x in (-34, 34):
        w.ring(c + UP * 152 + g * x, UP, 15, 62, 9, 9, GOLD)
        for q in range(3):
            w.ring(c + UP * (208 + 30 * q) + g * (x + 22 * q), UP, 13 + 7 * q, 11, 9, 8 + q, W.BLUE)
    w.part = "wave"
    for i in range(26):
        a = 4.35 + 0.045 * (i - 13); h = 40 + 62 * abs(math.sin(0.72 * i)); w.plate(on_(a, FL + h / 2, 700 if i % 2 else 838), W.unit(on_(a, 0.5, 1)), UP, (34, 12, h), JADE)


def close(w):
    w.part = "woman with one small bag"; c = np.array([-140.0, FL + 4, 610.0]); f = W.unit(np.array([0.5, 0, 0.85])); s = np.cross(f, UP)
    for q in range(4):
        w.ring(c + UP * (16 + 34 * q), UP, 46 - 7 * q, 32, 11, 13 - q, GOLD if q % 2 else RUBY)
    for q in range(2):
        w.plate(c + UP * (154 + 33 * q), f, UP, (52, 34, 31), RUBY if q % 2 else GOLD)
    w.plate(c + UP * 216, f, UP, (36, 34, 40), W.BLUE); w.plate(c + UP * 242, UP, f, (46, 13, 48), JADE); w.plate(c + UP * 238 + f * 32, UP, f, (36, 6, 22), JADE)
    w.rod([c + UP * 182 + s * 32, c + UP * 140 + s * 50, c + UP * 104 + s * 56], 15, 15, 40, RUBY, normal=f); w.rod([c + UP * 182 - s * 32, c + UP * 210 - s * 58, c + UP * 252 - s * 62], 15, 15, 38, RUBY, normal=f); w.part = "one small bag"; b = c + UP * 74 + s * 60; w.plate(b, s, f, (38, 27, 62), GOLD); w.plate(b + UP * 23, s, f, (6, 30, 64), RUBY)
    w.part = "monkey on a rail"; c = np.array([60.0, FL, 780.0])
    for x in (-46, 46):
        w.plate(c + X * x + UP * 40, X, UP, (10, 10, 80), RUBY)
    w.plate(c + UP * 86, UP, X, (11, 10, 130), RUBY); w.plate(c + UP * 112, Z, UP, (27, 24, 40), GOLD); w.plate(c + UP * 148 + Z * 4, Z, UP, (30, 26, 28), GOLD); w.plate(c + UP * 144 + Z * 20, Z, UP, (20, 6, 18), W.BLUE); w.rod([c + UP * 98 - Z * 14, c + UP * 58 - Z * 20 + X * 12, c + UP * 40 - Z * 16 + X * 36, c + UP * 58 - Z * 16 + X * 48], 7, 7, 22, GOLD, normal=Z)
    for e in (-1, 1):
        w.plate(c + UP * 150 + X * 21 * e, Z, UP, (11, 7, 15), GOLD); w.rod([c + UP * 122 + X * 16 * e, c + UP * 108 + X * 34 * e + Z * 6, c + UP * 94 + X * 30 * e + Z * 10], 8, 8, 18, GOLD, normal=Z)
    w.part = "pile of trunks"; c = np.array([330.0, FL, 700.0])
    for x, y, z, a, b, h, T in ((0, 28, 0, 124, 72, 52, RUBY), (128, 24, -20, 104, 70, 46, W.BLUE), (30, 80, 0, 108, 64, 46, GOLD), (118, 70, -16, 60, 56, 42, RUBY), (36, 126, 0, 80, 54, 38, JADE), (34, 164, 0, 54, 40, 30, RUBY)):
        p = c + np.array([x, y, z]); w.plate(p, UP, X, (b, h, a), T)
        for e in (-0.28, 0.28):
            w.plate(p + X * a * e + Z * (b / 2 + 3), Z, UP, (7, 5, h), GOLD if T != GOLD else RUBY)
    w.part = "tea for two"; c = np.array([-370.0, FL, 720.0]); w.ring(c + UP * 64, UP, 34, 8, 34, 14, W.BLUE); w.rod([c, c + UP * 60], 14, 14, 30, RUBY, normal=Z); w.ring(c + UP * 84, UP, 13, 26, 9, 9, GOLD); w.plate(c + UP * 100, UP, X, (22, 7, 22), GOLD)
    for e in (-1, 1):
        w.ring(c + X * 36 * e + UP * 75, UP, 7, 13, 5, 7, JADE)
    w.part = "man who wrote the book"; folk(w, c + X * -78, X, JADE, 0.95, GOLD, ((0.8, 0.1), (0.3, -0.8)), RUBY); w.part = "book"; w.plate(c + X * -40 + UP * 82, UP, Z, (18, 5, 26), RUBY)
    w.part = "jar of cold cream"; c = np.array([210.0, FL, 850.0]); w.ring(c + UP * 20, UP, 24, 38, 9, 11, W.BLUE); w.plate(c + UP * 46, UP, X, (54, 12, 54), JADE); w.part = "elephant with a seat on"; c = np.array([540.0, FL + 2, 480.0]); g = W.unit(np.array([-0.5, 0, 0.86])); s = np.cross(UP, g)
    w.plate(c + UP * 112, UP, g, (92, 88, 146), W.BLUE); w.plate(c + UP * 138 + g * 100, UP, g, (70, 72, 62), W.BLUE); w.rod([c + UP * 122 + g * 138, c + UP * 78 + g * 158, c + UP * 36 + g * 152, c + UP * 18 + g * 172], 24, 24, 34, W.BLUE, normal=s); w.plate(c + UP * 162, UP, g, (98, 9, 84), RUBY); w.plate(c + UP * 190, UP, g, (62, 40, 62), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 140 + g * 82 + s * 60 * e, W.unit(s * e - g * 0.5), UP, (54, 8, 74), JADE); w.rod([c + UP * 108 + g * 126 + s * 22 * e, c + UP * 96 + g * 172 + s * 24 * e], 9, 9, 40, GOLD, normal=UP)
        for x in (-48, 48):
            w.plate(c + g * x + s * 28 * e + UP * 34, g, UP, (30, 30, 66), W.BLUE)
    w.part = "calendar crossed off"; a = 2.80; o = -on_(a, 0, 1); s = np.cross(o, UP); c = on_(a, 210, 900); u = UP
    for i in range(9):
        for j in range(8):
            m = c + s * 31 * (i - 4) + u * 31 * (j - 3.5); w.part = "calendar crossed off"; w.plate(m, o, s, (28, 8, 28), W.BLUE); w.part = "cross on a day"; w.plate(m + o * 8, o, W.unit(s + u), (5, 5, 30), RUBY if (i, j) != (8, 0) else GOLD)
    w.part = "telegraph pole"
    P = [on_(a, FL, 850) for a in (5.35, 5.05, 4.0, 3.75)]
    for b in P:
        w.rod([b, b + UP * 290], 15, 15, 58, RUBY, normal=Z); s = W.unit(np.cross(UP, b))
        for y in (240, 272):
            w.plate(b + UP * y + W.unit(b * np.array([1, 0, 1])) * -14, UP, s, (11, 10, 96), GOLD)
    w.part = "hat in the air"
    for i in range(16):
        a = 0.62 + 0.055 * i if i < 5 else 2.45 + 0.035 * i; p = on_(a if math.sin(a) < 0.8 else 0.4 + 0.05 * i, -330 + 60 * math.sin(2.1 * i), 790 + 26 * (i % 3)); o = W.unit(UP + 0.6 * np.array([math.sin(3 * i), 0, math.cos(2 * i)])); t = W.unit(np.cross(o, X)); T = (RUBY, JADE, GOLD)[i % 3]; w.plate(p, o, t, (40, 6, 40), T); w.plate(p + o * 17, o, t, (25, 27, 25), T)


def build(w):
    world(w)
    way_round(w)
    close(w)
    places(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "checked coat", "button of the coat", "collar of the coat", "sea at the top of the world", "cap on the world", "peak of the cap", "rail going round the world", "rail going the other way", "sleeper", "small train", "train going the other way", "sea", "pagoda", "pyramid", "palm", "tower made of iron", "statue with a torch", "steam ship", "wave", "woman with one small bag", "one small bag", "monkey on a rail", "pile of trunks", "tea for two", "man who wrote the book", "book", "jar of cold cream", "elephant with a seat on", "calendar crossed off", "cross on a day", "telegraph pole", "hat in the air")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Railway", "membrane": "Compasses", "cytoplasm": ("Envelope", "rays"), "sky": "Starchart"}
FLORA = [
    {"species": "Magnolia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Papyrus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Quetzalcoatlus", "element": "Mass", "count": 2},
    {"species": "Albatross", "element": "Time", "count": 3},
    {"species": "Elephant", "element": "Charge", "count": 4},
    {"species": "Threskiornis", "element": "Space", "count": 2},
]
HIVES = []
