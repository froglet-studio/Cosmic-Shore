"""A bedroom in the country in England, very early in the morning, on the day after the second of September 1752."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "elevendaysshort"
SEED = 5305
NAME = "Bed on the Second and Up on the Fourteenth"
DESCRIPTION = "The calendar was wrong. It had been wrong for hundreds of years, by about eleven minutes a year, which does not sound like a lot. Everybody else in Europe had put it right already, and did not like to say so. So there was a law. After Wednesday the second of September it would be Thursday the fourteenth, and there would not be anything in between. People got into bed as usual. Nobody was eleven days older. But if you had a birthday on the ninth then you did not have one, and if you paid your rent by the month then you had been done. The bankers said that they would not pay their tax eleven days early for anybody, and they still pay it on the sixth of April. The cows wanted milking at the same time. There was a thorn bush that came out at Christmas, and a crowd went to see which Christmas it was going to go by, and it kept to the old one. A man called William Willett had bet that he could dance for twelve days and nights, and he started on the evening of the second, and in the morning he went and got his money. The core is the month. You can see where the bit is missing. Nobody has ever found it."
ORIGIN = {
    "maker": "an act of Parliament",
    "today": "if it does not add up then leave some out",
    "needs": "a great ball made of the days of the month like tiles with a number on each, and a gap in the front between the second and the fourteenth where you can see right in, eleven tiles that have come off and are floating away in a line, a four-poster bed with two people sitting up in night caps, a man who is dancing with a fiddler beside him, a woman with a birthday cake and nobody to give it to, a farmer with an empty purse and a man with a rent book, a cow who has come to the window, a cock on a clock, a moon in eleven slices, eleven candles that have not been lit, a thorn bush with flowers, a banker sitting on a box with his arms folded, a bell on a rope, and a mouse who has made a bed out of a page",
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
DIGIT = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001001010010", "8": "111101111101111", "9": "111101111001111"}


def number(w, text, c, n, up, k, T):
    """figures made of small square tiles, three wide and five high; k is one tile"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 4 * len(text) - 1
    for g, ch in enumerate(text):
        for q, on in enumerate(DIGIT[ch]):
            if on == "1":
                x, y = g * 4 + q % 3 - (wide - 1) / 2, 2 - q // 3; w.plate(c + (s * x + up * y) * k, n, up, (k * 0.94, 9, k * 0.94), T)


def tile(w, day, d):
    s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 502; w.part = "day of the month"; w.plate(c, d, s, (148, 22, 148), W.BLUE)
    for e in (-1, 1):
        w.plate(c + s * 70 * e + d * 17, d, u, (7, 10, 148), JADE); w.plate(c + u * 70 * e + d * 17, d, s, (7, 10, 132), JADE)
    w.part = "number of a day"; number(w, str(day), c + d * 17 - u * 2, d, u, 17, RUBY if day == 2 or day == 14 else GOLD)


def month(w):
    """rows of days round the ball; the front row runs 1, 2, a gap, 14, 15"""
    rows = ((0.0, 19), (0.335, 18), (-0.335, 18), (0.67, 14), (-0.67, 14), (1.0, 9), (-1.0, 9)); day = 16
    for la, n in rows:
        for i in range(n):
            a = math.pi / 2 + math.tau * (i if la == 0 else i + 0.5) / n; d = on_(a, math.sin(la), math.cos(la))
            if la == 0:
                if i in (0, 1, 18):
                    continue
                tile(w, 12 + i if i < 16 else i - 15, d)
            elif abs(la) < 0.5 and i in (0, n - 1):
                continue
            else:
                tile(w, day, d); day = day + 1 if day < 30 else 14
    w.part = "inside of the month"
    for i in range(150):
        y = 1 - 2 * (i + 0.5) / 150; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); w.plate(d * 440, d, W.unit(np.cross(UP, d)), (66, 12, 70), JADE if i % 4 else W.BLUE)
    w.part = "torn edge"; r = np.random.default_rng(11)
    for i in range(30):
        a = math.tau * i / 30; x, y = 0.40 * math.cos(a), 0.44 * math.sin(a); d = W.unit(np.array([x, y, math.sqrt(1 - x * x - y * y)])); v = W.unit(np.cross(d, W.unit(np.array([-y, x, 0])))); w.plate(d * 508, W.unit(d + 0.3 * r.normal(size=3)), v, (r.uniform(16, 30), 9, r.uniform(26, 54)), GOLD)
    for i in range(11):
        t = i / 10; p = np.array([-210.0 - 470 * t, 130.0 + 420 * t - 150 * t * t, 610.0 - 330 * t]); p = p * (max(1.0, 610 / np.linalg.norm(p))); small(w, 3 + i, p, W.unit(np.array([0.30 * math.sin(2 * i), 0.24 * math.cos(1.7 * i), 1.0])))


def small(w, day, c, n):
    s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.part = "day that has come off"; w.plate(c, n, s, (70, 12, 70), RUBY); number(w, str(day), c + n * 11, n, u, 8.4, GOLD)


def bedroom(w):
    r = np.random.default_rng(1752); w.part = "floor board"
    for i in range(-15, 16):
        for j in range(-4, 5):
            x, z = 56.0 * i, 200.0 * j + 100 * (i % 2)
            if x * x + z * z < 850 ** 2:
                w.plate(np.array([x, FL - 12, z]), W.unit(UP + 0.02 * r.normal(size=3)), Z, (53, 15, 194), W.BLUE if (i * 5 + j) % 9 else RUBY)
    w.part = "bed with four posts"; c = np.array([250.0, FL, 690.0]); w.plate(c + UP * 46, UP, Z, (170, 34, 200), W.BLUE); w.plate(c + UP * 70 + Z * 26, UP, Z, (176, 12, 140), RUBY); w.plate(c + UP * 74 - Z * 98, Z, UP, (170, 14, 110), JADE)
    for x in (-90, 90):
        for z in (-104, 104):
            for q in range(4):
                w.plate(c + X * x + Z * z + UP * (32 + 62 * q), X, UP, (13, 13, 59), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 262 + X * 92 * e, UP, Z, (22, 10, 226), GOLD); w.plate(c + UP * 262 + Z * 106 * e, UP, X, (22, 10, 160), GOLD)
        for q in range(4):
            w.plate(c + X * 92 * e + UP * 228 + Z * (-78 + 52 * q), X, UP, (40, 7, 50), RUBY)
    w.part = "somebody sitting up in a night cap"
    for e in (-1, 1):
        p = c + X * 40 * e + UP * 80 - Z * 62; w.plate(p + UP * 24, Z, UP, (46, 28, 46), W.BLUE); w.plate(p + UP * 62, Z, UP, (28, 26, 28), GOLD); w.plate(p + UP * 84, Z, UP, (26, 24, 14), JADE); w.rod([p + UP * 92, p + UP * 110 + X * 10 * e, p + UP * 98 + X * 30 * e], 13, 13, 22, JADE, normal=Z)
        for v in (-1, 1):
            w.plate(p + UP * 65 + X * 7 * v + Z * 15, Z, UP, (6, 5, 9), RUBY)
    w.part = "beam"
    for i in range(9):
        a = math.pi / 2 + 0.75 + (math.tau - 1.5) * i / 8; b = on_(a, 0, 900)
        for q in range(8):
            w.plate(b + UP * (FL + 48 + 92 * q), on_(a, 0, 1), UP, (44, 40, 90), RUBY)
        if i < 8:
            m = a + (math.tau - 1.5) / 16; o = -on_(m, 0, 1); s = np.cross(UP, o); w.part = "plaster wall"
            for j in range(6):
                for v in range(5):
                    if i in (1, 6) and 1 < j < 5 and 0 < v < 4:
                        continue
                    w.plate(on_(m, FL + 60 + 112 * j, 910) + s * (-190 + 95 * v), o, UP, (92, 20, 109), W.BLUE)
            if i in (1, 6):
                w.part = "window"
                for v in (-1.5, -0.5, 0.5, 1.5):
                    w.plate(on_(m, FL + 396, 906) + s * 95 * v, o, UP, (10, 18, 330), JADE)
                for j in range(3):
                    w.plate(on_(m, FL + 285 + 110 * j, 886), o, s, (10, 9, 280), JADE)
            w.part = "beam"; w.plate(on_(m, FL + 742, 900), UP, s, (44, 40, 500), RUBY)
    w.part = "slice of the moon"; C = on_(4.71, 470, 720)
    for i in range(11):
        t = -1 + 2 * (i + 0.5) / 11; h = 250 * math.sqrt(1 - t * t); w.plate(C + X * 206 * t + UP * 14 * (-1) ** i, Z, UP, (31, 18, h), GOLD if i not in (4, 7) else JADE)


def people(w):
    w.part = "man who is dancing"; c = np.array([-160.0, FL + 26, 740.0]); f = Z; man(w, c, f, RUBY, 0.92, GOLD, ((0.2, 1.4), (0.2, 1.5)), JADE); w.plate(c + UP * 178, UP, X, (44, 9, 44), JADE); w.part = "fiddler"; c = np.array([-280.0, FL + 2, 700.0]); man(w, c, W.unit(np.array([0.5, 0, 0.8])), JADE, 0.90, GOLD, ((0.6, 1.1), (0.7, 0.8)), W.BLUE); w.plate(c + np.array([20.0, 146, 40]), W.unit(UP + Z), W.unit(X + UP * 0.2), (22, 9, 40), RUBY); w.plate(c + np.array([52.0, 152, 40]), W.unit(UP + Z), X, (7, 7, 30), GOLD); w.plate(c + np.array([26.0, 158, 52]), Z, W.unit(UP + X * 0.4), (4, 4, 82), W.BLUE)
    w.part = "woman with a birthday cake"; c = np.array([470.0, FL + 2, 480.0]); f = W.unit(np.array([-0.6, 0, 0.8])); man(w, c, f, JADE, 0.92, GOLD, ((0.7, 0.2), (0.7, 0.2)), JADE)
    for q in range(2):
        w.ring(c + UP * (24 + 30 * q), UP, 48 - 12 * q, 29, 9, 10, JADE)
    p = c + f * 62 + UP * 92; w.plate(p, UP, X, (66, 6, 66), W.BLUE); w.ring(p + UP * 16, UP, 24, 24, 13, 10, GOLD)
    for i in range(5):
        w.plate(p + on_(math.tau * i / 5, 40, 14), X, UP, (5, 5, 20), RUBY)
    w.part = "farmer with an empty purse"; c = np.array([-440.0, FL + 2, 560.0]); man(w, c, W.unit(np.array([0.9, 0, 0.3])), GOLD, 0.90, GOLD, ((0.5, 0.1), (0.4, 0.8)), RUBY); w.plate(c + UP * 168, UP, X, (52, 8, 52), RUBY); w.plate(c + np.array([56.0, 66, 30]), X, UP, (28, 10, 34), JADE); w.part = "man with a rent book"; c = np.array([-360.0, FL + 2, 620.0]); f = W.unit(np.array([-0.8, 0, -0.5])); man(w, c, f, RUBY, 0.90, GOLD, ((0.7, 0.6), (0.7, 0.3)), W.BLUE); w.plate(c + f * 56 + UP * 108, W.unit(UP - f * 0.8), np.cross(UP, f), (40, 8, 54), W.BLUE)
    w.part = "banker on a box with his arms folded"; c = np.array([60.0, FL, 810.0]); w.plate(c + UP * 26, UP, X, (62, 48, 92), JADE)
    for q in (-1, 1):
        w.plate(c + UP * 26 + X * 30 * q + Z * 33, Z, UP, (9, 6, 50), GOLD); w.rod([c + np.array([16.0 * q, 58, 8]), c + np.array([20.0 * q, 58, 44]), c + np.array([20.0 * q, 14, 48])], 17, 17, 40, W.BLUE, normal=X)
    w.plate(c + UP * 84, Z, UP, (58, 42, 60), RUBY); w.plate(c + UP * 88 + Z * 27, Z, X, (15, 13, 58), RUBY); w.plate(c + UP * 132, Z, UP, (30, 29, 31), GOLD); w.plate(c + UP * 152, UP, X, (48, 10, 48), W.BLUE)
    w.part = "candle that has not been lit"
    for i in range(11):
        p = np.array([-60.0 + 27 * i, FL + 4, 870.0 - 0.66 * (i - 5) ** 2]); w.plate(p + UP * 22, X, UP, (11, 11, 40), W.BLUE); w.plate(p + UP * 45, X, UP, (4, 4, 7), RUBY); w.plate(p + UP * 1, UP, X, (22, 5, 22), GOLD)


def things(w):
    w.part = "cow who has come to the window"; a = math.pi / 2 + 0.75 + (math.tau - 1.5) * 1.5 / 8; b = on_(a, FL + 360, 860); o = -on_(a, 0, 1); s = np.cross(UP, o); w.plate(b, o, UP, (74, 60, 88), W.BLUE); w.plate(b - UP * 40 + o * 38, o, s, (40, 26, 62), RUBY)
    for e in (-1, 1):
        w.plate(b + UP * 34 + s * 62 * e, o, W.unit(s * e + UP * 0.2), (24, 12, 50), RUBY); w.plate(b + UP * 66 + s * 30 * e, o, W.unit(UP + s * 0.6 * e), (12, 12, 40), GOLD); w.plate(b + UP * 14 + s * 20 * e + o * 33, o, UP, (13, 8, 16), JADE); w.plate(b - UP * 40 + s * 13 * e + o * 54, o, UP, (8, 6, 10), W.BLUE)
    w.part = "tall clock"; c = np.array([-560.0, FL, 380.0]); o = W.unit(np.array([0.82, 0, 0.57])); s = np.cross(UP, o)
    for q in range(4):
        w.plate(c + UP * (36 + 66 * q), o, UP, (72 - 12 * (q in (1, 2)), 44, 63), JADE if q % 2 else RUBY)
    w.ring(c + UP * 296, o, 36, 24, 11, 14, GOLD); w.plate(c + UP * 296, o, UP, (50, 16, 50), W.BLUE); w.plate(c + UP * 306 + o * 13, o, UP, (6, 6, 24), RUBY); w.plate(c + UP * 294 + o * 13 + s * 8, o, s, (6, 6, 20), RUBY); w.part = "cock on a clock"; p = c + UP * 360; w.plate(p, s, UP, (30, 26, 40), GOLD); w.plate(p + UP * 32 + o * 14, s, UP, (20, 18, 28), GOLD); w.plate(p + UP * 52 + o * 14, s, UP, (22, 6, 13), RUBY); w.plate(p + UP * 32 + o * 32, s, o, (8, 8, 15), JADE)
    for q in range(3):
        w.plate(p - o * (26 + 7 * q) + UP * (24 - 12 * q), s, W.unit(UP - o * (0.4 + 0.4 * q)), (10, 6, 44), (JADE, RUBY, JADE)[q])
    w.part = "thorn bush with flowers"; b = np.array([590.0, FL, 290.0]); r = np.random.default_rng(6); w.rod([b, b + UP * 90], 24, 24, 44, RUBY, normal=Z)
    for i in range(34):
        v = W.unit(r.normal(size=3) * np.array([1.0, 0.8, 1.0])); p = b + UP * 160 + v * 84; w.plate(p, W.unit(np.cross(v, UP) + 0.01), v, (8, 8, 46), RUBY)
        if i % 2:
            w.plate(p + v * 32, v, W.unit(np.cross(v, UP) + 0.01), (24, 9, 24), GOLD)
        else:
            w.plate(p + v * 28, W.unit(v + 0.4 * r.normal(size=3)), W.unit(np.cross(v, UP) + 0.01), (22, 7, 30), JADE)
    w.part = "bell on a rope"; c = np.array([420.0, 420.0, 430.0]); w.rod([c + UP * 170, c + UP * 50], 8, 8, 56, W.BLUE, normal=X)
    for q in range(4):
        w.ring(c + UP * (40 - 26 * q), UP, 22 + 9 * q + 5 * (q == 3), 25, 9, 10 + q, GOLD)
    w.plate(c - UP * 58, X, UP, (15, 15, 30), RUBY); w.part = "mouse in a bed made of a page"; c = np.array([-20.0, FL + 2, 790.0]); w.plate(c, UP, X, (40, 6, 60), W.BLUE); w.plate(c + UP * 12 + X * 6, UP, X, (22, 15, 32), RUBY); w.plate(c + UP * 13 - X * 20, UP, X, (17, 14, 16), JADE); w.plate(c + UP * 14 + X * 10 + UP * 9, UP, X, (32, 4, 36), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 25 - X * 20 + Z * 7 * e, X, UP, (8, 5, 9), JADE)


def build(w):
    month(w)
    people(w)
    bedroom(w)
    things(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "day of the month", "number of a day", "inside of the month", "torn edge", "day that has come off", "floor board", "bed with four posts", "somebody sitting up in a night cap", "beam", "plaster wall", "window", "slice of the moon", "man who is dancing", "fiddler", "woman with a birthday cake", "farmer with an empty purse", "man with a rent book", "banker on a box with his arms folded", "candle that has not been lit", "cow who has come to the window", "tall clock", "cock on a clock", "thorn bush with flowers", "bell on a rope", "mouse in a bed made of a page")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clocks", "membrane": "Moons", "cytoplasm": ("Ash", "layers"), "sky": "Hecameoverfaint"}
FLORA = [
    {"species": "MorningGlory", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.51},
    {"species": "Moonwort", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Acherontia", "element": "Mass", "count": 2},
    {"species": "Lycosa", "element": "Time", "count": 3},
    {"species": "Upupa", "element": "Charge", "count": 3},
    {"species": "Vipera", "element": "Space", "count": 2},
]
HIVES = []
