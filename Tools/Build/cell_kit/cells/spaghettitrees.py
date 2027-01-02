"""An orchard by a lake in Switzerland, in the first spring of the year, and everybody is up a ladder."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "spaghettitrees"
SEED = 5308
NAME = "It Has Been a Very Good Year for the Spaghetti"
DESCRIPTION = "It was on the television, on the most serious programme that there was, on the first of April 1957. It had been a mild winter. There had been hardly any trouble from the spaghetti weevil. So here was a family in the south of Switzerland getting the crop in, with ladders and flat baskets, lifting the strands down off the branches one at a time and laying them out in the sun to dry. The man reading it had a very good voice. He said that people often wondered why spaghetti all comes out at the same length, and that it was the result of many years of patient work by the growers. Then he said goodnight. It lasted for about three minutes. In those days you did not see spaghetti much in England, except in a tin. Hundreds of people rang up. Some of them were cross. Some of them wanted to settle something with their husband. And some of them wanted to know where they could get a tree, and they were told to put a piece of spaghetti in a tin of tomato sauce and hope for the best. The core is the best tree in the orchard. The weevil is on the left, and he has read the date."
ORIGIN = {
    "maker": "a man with a very good voice",
    "today": "if the date is the first then look at the date",
    "needs": "a great round tree with leaves on the top and hundreds of long strands hanging from underneath, a trunk with roots, rows of smaller trees with strands on them, pickers on ladders with their arms up, flat baskets full, strands laid out on long cloths in the sun, mountains with snow on along the wall, a lake with two sailing boats, a wooden house with a wide roof, a television on legs with a man and a map on it, a telephone off its hook, a tin of tomato sauce with one strand planted in it, a calendar with a single 1 on it, a weevil with a long nose on a leaf, a table laid for supper with plates and forks, a cow with a bell, and a sun with rays",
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


def big_tree(w):
    r = np.random.default_rng(57); w.part = "leaf of the best tree"; n = 620
    for i in range(n):
        y = 1 - 0.86 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); t = W.unit(np.cross(d, r.normal(size=3))); w.plate(d * (470 + 20 * (i % 4)), W.unit(d + 0.55 * r.normal(size=3) * 0.6), t, (30, 9, 52), JADE if i % 61 else W.BLUE)
    w.part = "strand of spaghetti on the best tree"
    for i in range(210):
        a = 2.399963 * i; R = 105 + 345 * math.sqrt((i + 0.5) / 210); y0 = -math.sqrt(max(0, 486 ** 2 - R * R)) * 0.55 - 40 if R < 400 else -90.0; top = np.array([R * math.cos(a), y0, R * math.sin(a)]); L = 150 + 60 * r.random()
        if np.linalg.norm(top) < 440:
            top = top * 452 / np.linalg.norm(top)
        p = [top + on_(a, -L * q / 4, 7 * math.sin(1.7 * q + i)) for q in range(5)]; p = [v if v[1] > FL + 24 else np.array([v[0], FL + 24, v[2]]) for v in p]; w.rod(p, 9, 9, 40, GOLD, normal=on_(a, 0, 1))
    w.part = "strand on the side of the best tree"
    for i in range(92):
        a = math.tau * i / 92; b0 = 0.20 + 0.10 * math.sin(3.7 * i); n = 9 + (i * 5) % 4; p = []
        for q in range(n):
            b = b0 - 0.125 * q; R = 506 * max(math.cos(b), 0.80 if b < 0 else 0); p.append(on_(a + 0.010 * math.sin(1.3 * q + i), 506 * math.sin(b) if b > -0.64 else -302 - 62 * (-0.64 - b) / 0.125, R))
        w.rod(p, 17, 11, 58, GOLD, normal=on_(a, 0, 1))


def picker(w, c, f, k, T):
    folk(w, c, f, T, k, GOLD, ((0.75, 1.25), (0.75, 1.25)), W.BLUE)


def orchard(w):
    r = np.random.default_rng(4); w.part = "orchard ground"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 88.0 * i, 88.0 * j + 44 * (i % 2)
            if x * x + z * z < 880 ** 2:
                w.plate(np.array([x, FL - 14, z]), W.unit(UP + 0.05 * r.normal(size=3)), Z, (85, 16, 85), RUBY if (i, j) in ((-4, 8), (4, 7), (-3, 6), (3, 4), (6, 3), (-5, 7), (5, 6), (-1, 8), (2, 7), (-6, 4)) else JADE if (i * 2 + j) % 5 == 0 else W.BLUE)
    for a, R in ((0.35, 800.0), (0.02, 820.0), (-0.35, 800.0), (2.62, 800.0), (3.06, 830.0), (3.5, 810.0), (4.0, 800.0), (5.4, 800.0)):
        b = on_(a, FL, R); w.part = "small spaghetti tree"; w.rod([b, b + UP * 90 + X * 8, b + UP * 190], 30, 28, 48, RUBY, normal=Z)
        for q in range(24):
            v = W.unit(r.normal(size=3) * np.array([1, 0.5, 1]) + UP * 0.35); w.plate(b + UP * 220 + v * np.array([98, 52, 98]), W.unit(v + 0.4 * r.normal(size=3)), W.unit(np.cross(v, UP) + 0.01), (44, 11, 48), RUBY if q == 9 and a < 0.03 and a > -0.4 or q == 9 and a == 3.06 else JADE)
        w.part = "strand on a small tree"
        for q in range(13):
            v = b + on_(math.tau * q / 13, 196, 88 - 26 * (q % 2)); w.rod([v, v - UP * 50 + X * 4, v - UP * (100 + 9 * (q % 4))], 9, 9, 36, GOLD, normal=Z)
    for x, z, s in ((470.0, 600.0, 1), (-480.0, 590.0, -1), (300.0, 690.0, 1)):
        w.part = "ladder"; b = np.array([x, FL, z]); t = np.array([x - 70 * s, FL + 210, z - 60])
        for e in (-24, 24):
            w.rod([b + Z * e, t + Z * e], 10, 10, 54, RUBY, normal=Z)
        for q in range(6):
            w.plate(b + (t - b) * (q + 0.5) / 6, UP, Z, (10, 9, 46), RUBY)
        w.part = "picker on a ladder"; picker(w, b + (t - b) * 0.40 + X * 26 * s, W.unit(np.array([-0.5 * s, 0, 0.8])), 0.78, W.BLUE if s > 0 else JADE)
    w.part = "flat basket full of spaghetti"
    for x, z in ((190.0, 740.0), (-250.0, 760.0), (-60.0, 640.0)):
        c = np.array([x, FL + 2, z]); w.ring(c + UP * 14, UP, 50, 26, 10, 18, RUBY)
        for q in range(9):
            w.plate(c + np.array([-34.0 + 8.5 * q, 27 + 5 * (q % 2), 0]), UP, Z, (6, 6, 76 - 3 * abs(q - 4)), GOLD)
    w.part = "cloth with strands drying on it"
    for x in (-150.0, 60.0):
        for q in range(3):
            w.plate(np.array([x + 58 * (q - 1), FL + 4, 840.0]), UP, X, (76, 7, 56), W.BLUE)
        for q in range(15):
            w.plate(np.array([x - 78 + 11 * q, FL + 13, 840.0]), UP, Z, (5, 6, 70), GOLD)
    w.part = "weevil with a long nose"; c = on_(0.62, -330, 780); f = W.unit(np.array([-0.5, -0.1, 0.85])); s = np.cross(UP, f)
    w.part = "leaf that the weevil is on"
    for q in range(5):
        w.plate(c - UP * 34 + f * (-100 + 50 * q), UP, f, (110 - 22 * abs(q - 1.6), 10, 48), JADE)
    w.part = "weevil with a long nose"; ball_(w, c + UP * 28 - f * 30, 46, RUBY, 60); ball_(w, c + UP * 24 + f * 38, 26, RUBY, 26); w.rod([c + UP * 26 + f * 62, c + UP * 14 + f * 96, c - UP * 12 + f * 118], 11, 11, 26, RUBY, normal=s)
    for e in (-1, 1):
        w.plate(c + UP * 40 + f * 52 + s * 17 * e, f, UP, (11, 11, 11), GOLD)
        for q in range(3):
            w.rod([c + UP * 18 + f * (-44 + 36 * q) + s * 38 * e, c + UP * 22 + f * (-50 + 42 * q) + s * 66 * e, c - UP * 26 + f * (-54 + 46 * q) + s * 80 * e], 7, 7, 30, RUBY, normal=f)


def ball_(w, c, r, T, n):
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); s = 3.2 * r / math.sqrt(n); w.plate(c + d * r, d, W.unit(np.cross(d, UP) + 0.01 * X), (s, 0.24 * r, s), T)


def valley(w):
    w.part = "mountain with snow on"; n = 60
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.76:
            continue
        h = 250 + 230 * abs(math.sin(2.5 * a + 0.4)) + 90 * abs(math.sin(6 * a)); k = int(h / 74)
        for j in range(k + 1):
            y = FL + 40 + 74 * j; R = 1010
            if y * y + 1022 ** 2 > 1168 ** 2:
                break
            w.plate(on_(a, y, R - 24), on_(a, 0.25, 1), on_(a + 1.57, 0, 1), (68, 26, math.tau * R / n * 0.9), GOLD if j == k and h > 445 else W.BLUE)
    w.part = "lake"
    for i in range(16):
        for j in range(3):
            a = 4.05 + 0.085 * i; w.plate(on_(a, FL + 4 + 3 * math.sin(i + j), 640 + 74 * j), UP, on_(a + 1.57, 0, 1), (66, 8, 50 + 6 * j), JADE)
    w.part = "sailing boat"
    for a in (4.3, 5.05):
        c = on_(a, FL + 16, 730); g = on_(a + 1.57, 0, 1); w.plate(c, UP, g, (26, 14, 76), RUBY); w.plate(c + UP * 62, on_(a, 0, 1), UP, (7, 7, 110), RUBY)
        for q in range(4):
            w.plate(c + UP * (28 + 22 * q) + g * (22 - 4 * q), on_(a, 0, 1), UP, (38 - 9 * q, 6, 20), W.BLUE)
    w.part = "wooden house"; c = np.array([-690.0, FL, 250.0]); f = W.unit(np.array([0.85, 0, 0.5])); s = np.cross(UP, f)
    for q in range(4):
        for x in (-1, 0, 1):
            w.plate(c + UP * (22 + 40 * q) + s * 62 * x + f * 60, f, s, (37, 20, 58), RUBY if (q, x) not in ((0, 0), (1, 0), (2, -1), (2, 1)) else GOLD)
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + UP * 200 + s * 62 * e + f * (70 - 60 * q), W.unit(UP + s * 0.55 * e), f, (142, 13, 56), JADE)
    w.part = "sun with rays"; c = np.array([520.0, 640.0, -520.0]); o = W.unit(-c); s = W.unit(np.cross(UP, o)); t = np.cross(o, s); w.ring(c, o, 40, 40, 16, 12, GOLD)
    w.ring(c, o, 74, 38, 16, 20, GOLD)
    for q in range(16):
        a = math.tau * q / 16; d = s * math.cos(a) + t * math.sin(a); w.plate(c + d * (132 + 8 * (q % 2)), o, d, (14, 12, 60 + 24 * (q % 2)), GOLD)


def small_things(w):
    w.part = "television on legs"; c = np.array([330.0, FL, 800.0]); f = W.unit(np.array([-0.2, 0.12, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for x in (-46, 46):
        w.plate(c + s * x + UP * 22, f, UP, (8, 8, 42), RUBY)
    for x, y, a, b in ((0, 54, 132, 14), (0, 146, 132, 14), (-60, 100, 14, 78), (60, 100, 14, 78)):
        w.plate(c + s * x + u * y, f, s, (b, 44, a), RUBY)
    w.plate(c + u * 100 - f * 18, f, s, (80, 7, 108), W.BLUE); w.part = "man on the television"; w.plate(c + s * 20 + u * 76 - f * 4, f, s, (28, 10, 46), JADE); w.plate(c + s * 20 + u * 106 - f * 4, f, u, (24, 10, 28), GOLD); w.part = "map on the television"; w.plate(c - s * 28 + u * 108 - f * 6, f, s, (38, 8, 38), JADE); w.plate(c - s * 28 + u * 108, f, s, (9, 6, 24), GOLD)
    w.part = "aerial"
    for e in (-1, 1):
        w.rod([c + u * 154, c + u * 206 + s * 34 * e], 5, 5, 28, GOLD, normal=f)
    w.part = "telephone off its hook"; c = np.array([-330.0, FL + 2, 830.0]); w.plate(c + UP * 14, UP, X, (48, 26, 56), JADE); w.ring(c + UP * 31 + Z * 6, UP, 15, 14, 6, 10, GOLD); w.rod([c + X * 34 + UP * 10, c + X * 60 + UP * 26, c + X * 84 + UP * 8], 5, 5, 16, JADE, normal=Z); w.plate(c + X * 104 + UP * 10, UP, Z, (14, 14, 58), JADE)
    for e in (-1, 1):
        w.plate(c + X * 104 + UP * 22 + Z * 24 * e, UP, X, (20, 11, 20), JADE)
    w.part = "tin of tomato sauce"; c = np.array([40.0, FL + 2, 750.0]); w.ring(c + UP * 34, UP, 32, 66, 9, 14, RUBY); w.ring(c + UP * 34, UP, 40, 26, 6, 14, GOLD); w.part = "strand planted in the tin"; w.rod([c + UP * 50, c + UP * 100 + X * 6, c + UP * 150 - X * 5], 8, 8, 34, GOLD, normal=Z)
    w.part = "calendar with a 1 on it"; a = 2.62; c = on_(a, -40, 890); o = -on_(a, 0, 1); s = np.cross(o, UP)
    for i in range(3):
        for j in range(4):
            w.plate(c + s * 58 * (i - 1) + UP * 54 * (j - 1.5), o, s, (51, 12, 55), RUBY if j == 3 else W.BLUE)
    w.plate(c + o * 13 - UP * 24, o, UP, (20, 11, 116), GOLD); w.plate(c + o * 13 - UP * 86, o, s, (15, 11, 64), GOLD); w.plate(c + o * 13 - s * 18 + UP * 22, o, W.unit(UP + s * 0.9), (13, 11, 38), GOLD)
    w.part = "table laid for supper"; c = np.array([-420.0, FL, 700.0])
    for x in (-1, 0, 1):
        w.plate(c + X * 54 * x + UP * 60, UP, X, (78, 9, 52), RUBY)
    for x in (-66, 66):
        w.plate(c + X * x + UP * 27, X, UP, (60, 9, 54), RUBY)
    for x in (-44, 44):
        w.ring(c + X * x + UP * 69, UP, 17, 7, 13, 10, W.BLUE); w.plate(c + X * x + UP * 78, UP, X, (16, 12, 20), GOLD); w.plate(c + X * (x + 30) + UP * 69, UP, Z, (5, 5, 34), JADE)
    w.part = "cow with a bell"; c = np.array([620.0, FL + 2, 420.0]); g = W.unit(np.array([-0.6, 0, 0.8])); s = np.cross(UP, g); w.plate(c + UP * 84, UP, g, (56, 58, 124), W.BLUE); w.plate(c + UP * 84 + s * 31, s, g, (34, 8, 44), RUBY); w.plate(c + UP * 118 + g * 86, UP, g, (34, 36, 56), W.BLUE); w.plate(c + UP * 108 + g * 118, UP, g, (28, 24, 14), RUBY); w.plate(c + UP * 72 + g * 74, UP, s, (20, 24, 20), GOLD)
    for x in (-48, 48):
        for e in (-1, 1):
            w.plate(c + g * x + s * 18 * e + UP * 28, s, UP, (15, 15, 54), W.BLUE)
    for e in (-1, 1):
        w.rod([c + UP * 136 + g * 80 + s * 12 * e, c + UP * 152 + g * 84 + s * 30 * e], 7, 7, 22, GOLD, normal=g)


def build(w):
    big_tree(w)
    orchard(w)
    small_things(w)
    valley(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "leaf of the best tree", "strand of spaghetti on the best tree", "strand on the side of the best tree", "orchard ground", "small spaghetti tree", "strand on a small tree", "ladder", "picker on a ladder", "flat basket full of spaghetti", "cloth with strands drying on it", "leaf that the weevil is on", "weevil with a long nose", "mountain with snow on", "lake", "sailing boat", "wooden house", "sun with rays", "television on legs", "man on the television", "map on the television", "aerial", "telephone off its hook", "tin of tomato sauce", "strand planted in the tin", "calendar with a 1 on it", "table laid for supper", "cow with a bell")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Tuft", "membrane": "Iusuallycutitup", "cytoplasm": ("Perry", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Lemon", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Grapevine", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [
    {"species": "Merops", "element": "Mass", "count": 2},
    {"species": "Gallus", "element": "Time", "count": 3},
    {"species": "Dachshund", "element": "Charge", "count": 2},
    {"species": "Caligo", "element": "Space", "count": 2},
]
HIVES = []
