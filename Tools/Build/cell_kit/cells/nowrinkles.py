"""The big hall of a museum in the south of London, on a wet half term, some time in the last hundred and thirty years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "nowrinkles"
SEED = 5241
NAME = "Nobody Had Told Them about the Wrinkles"
DESCRIPTION = "It came from Canada, a long time ago, and only the skin of it. The people who stuffed animals were very good at it. They had done bears, and they had done birds, and a great many foxes. But they had never seen one of these. Nobody in London had. So when they began filling it up it was all folds, and they thought, well, it is not full yet. They put in some more. The folds started to go. They were pleased about that, and they went on until there were not any, and it was as tight as a drum, and that was that. It has not got one wrinkle. A real one is nothing but wrinkles. Then they stood it on an iceberg, which is made of plaster, and they had made that first, so it is too small. It has been there ever since. The clock behind it has been mended, and the floor, and the roof, and once they thought about putting it right, and there were letters. It weighs about the same as a car. It has got a look on its face as if somebody is about to say something and it is hoping that they will not. The core is all the sawdust."
ORIGIN = {
    "maker": "people who were doing their best with a letter",
    "today": "if it still has folds in it then it is not full",
    "needs": "a long hall with an iron and glass roof like half a barrel, a gallery all round it with rails, glass cases with birds in them and butterflies in rows, a tall clock, a walrus as round as a balloon and as big as a house with a very small iceberg under it, tusks, whiskers, flippers that do not reach the ground, a line of stitches that is only just holding, a skeleton of something with a long neck, a man on a ladder with one more bucket of sawdust, a man with a letter that has got a drawing on it, a line of children holding on to a rope, one who is not holding it, a teacher, a stuffed ostrich, and a bench",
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


def walrus(w):
    w.part = "walrus"
    coat(w, lambda x, y, d: RUBY, 2150, 484)
    F = W.unit(np.array([0.10, 0.10, 1.0])); w.part = "muzzle"
    for e in (-1, 1):
        c = np.array([92.0 * e + 30, 60.0, 560.0]); ball(w, c, 116, UP, GOLD, 60, 16, skip=lambda d: d[2] < -0.45)
        w.part = "whisker"
        for i in range(11):
            g = 2.39996 * i; o = np.array([0.62 * math.cos(g) * math.sqrt((i + 0.5) / 11), 0.55 * math.sin(g) * math.sqrt((i + 0.5) / 11) - 0.15, 0]); d = W.unit(np.array([o[0], o[1], 0.8])); w.plate(c + d * 142, W.unit(np.cross(d, UP)), W.unit(d + X * 0.5 * e - UP * 0.35), (8, 8, 54), JADE)
        w.part = "tusk"
        P = [np.array([58.0 * e + 30, -30, 640]), np.array([74.0 * e + 30, -170, 668]), np.array([78.0 * e + 30, -310, 652]), np.array([66.0 * e + 30, -430, 612])]
        for i in range(3):
            a, b = P[i], P[i + 1]
            for h in range(2):
                p = a + (b - a) * (h + 0.5) / 2; wd = 50 - 7 * (2 * i + h) * 0.9; w.plate(p, Z, W.unit(b - a), (wd, wd * 0.9, float(np.linalg.norm(b - a)) / 2 * 0.96), W.BLUE)
        w.part = "muzzle"
    w.part = "nose"
    for e in (-1, 1):
        w.plate(np.array([30 + 27.0 * e, 156, 628]), W.unit(Z + UP * 0.6), X, (30, 20, 34), JADE)
    w.part = "small worried eye"
    for e in (-1, 1):
        d = W.unit(np.array([0.37 * e + 0.05, 0.46, 0.80])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); w.ring(d * 514, d, 34, 18, 20, 12, GOLD); w.plate(d * 520, d, u, (36, 18, 36), JADE); w.plate(d * 534 + u * 9 - s * 7, d, u, (12, 9, 12), W.BLUE); w.plate(d * 522 + u * 66, d, W.unit(s + u * -0.42 * e), (20, 16, 92), GOLD)
    w.part = "line of stitches that is only just holding"
    for i in range(17):
        th = 1.45 - 0.17 * i; d = W.unit(np.array([math.sin(0.9) * math.cos(th), math.sin(th), -0.0 + math.cos(0.9) * math.cos(th)]))
        if th > 0.30 or th < -1.1:
            t = JADE
        else:
            t = JADE
        w.plate(d * 512, d, W.unit(np.cross(d, UP + X * 0.01) + UP * 0.25 * (-1) ** i), (12, 12, 84), t)
    w.part = "flipper that does not reach the ground"
    for e in (-1, 1):
        for i in range(4):
            w.plate(np.array([(470 + 42 * i) * e, -210 - 62 * i, 250.0 + 18 * i]), W.unit(X * e + UP * 0.6), W.unit(np.array([0.5 * e, -1, 0.15])), (150 - 4 * i, 26, 78), RUBY if i < 3 else GOLD)
        for i in range(3):
            w.plate(np.array([(90 + 30 * i) * e, -330 - 30 * i, -470.0 - 66 * i]), UP, W.unit(np.array([0.4 * e, 0, -1])), (90 + 20 * i, 22, 74), RUBY)
    w.part = "iceberg that is too small"
    for j, (y, R, m) in enumerate(((-526, 200, 8), (-582, 290, 11), (-640, 345, 13))):
        for k in range(m):
            g = math.tau * (k + 0.5 * (j % 2)) / m; o = on_(g, 0, 1); w.plate(on_(g, y, R + 14 * math.sin(5 * g)), W.unit(o + UP * (0.5 - 0.15 * j)), W.unit(np.cross(UP, o)), (62, 40, math.tau * R / m * 0.95), W.BLUE if (k + j) % 3 else JADE)


def hall(w):
    n = 26; w.part = "gallery"
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = -on_(a, 0, 1); s = np.cross(UP, o); W2 = math.tau * 900 / n
        if math.sin(a) > 0.76:
            continue
        w.part = "gallery"; w.plate(on_(a, -150, 820), UP, s, (140, 20, W2 * 0.9), GOLD); w.plate(on_(a, -52, 752), o, s, (13, 13, W2 * 0.8), JADE)
        for i in range(4):
            w.plate(on_(a, -98, 752) + s * (-72 + 48 * i), o, UP, (9, 9, 78), JADE)
        if k % 2 == 0:
            w.part = "iron pillar"
            for i in range(9):
                y = FL + 58 + 112 * i
                if y < 420:
                    w.plate(on_(a, y, 770), o, UP, (28, 28, 108), JADE)
        w.part = "wall"
        for j in range(4):
            y = FL + 130 + 262 * j
            w.plate(on_(a, y, 930 if y < 300 else 905), o, UP, (W2 * 0.95, 14, 252), W.BLUE)
        w.part = "glass case"
        for j, y in ((0, FL + 200), (1, 60.0)):
            if k % 13 == 6 and j == 0:
                continue
            c = on_(a, y, 890)
            for e in (-1, 1):
                w.plate(c + s * W2 * 0.40 * e, o, UP, (15, 34, 250), GOLD); w.plate(c + UP * 128 * e, o, s, (17, 34, W2 * 0.76), GOLD)
            if (k + j) % 2:
                w.part = "butterfly in a row"
                for p in range(3):
                    for q in range(3):
                        b = c + s * (-56 + 56 * p) + UP * (-78 + 78 * q)
                        for e in (-1, 1):
                            w.plate(b + s * 13 * e + UP * 4, W.unit(o + s * 0.2 * e), W.unit(s * e + UP * 0.8), (20, 6, 30), (RUBY, JADE, GOLD)[(p + q + k) % 3])
                w.part = "glass case"
            else:
                w.part = "stuffed bird"
                for q in range(2):
                    b = c + s * (-42 + 84 * q) + UP * (-66 + 44 * ((k // 2 + q) % 3)); t = (JADE, RUBY)[(k // 2 + q) % 2]; w.plate(b, o, W.unit(UP + s * 0.5), (38, 28, 62), t); w.plate(b + UP * 42 + s * 20, o, UP, (26, 24, 26), t); w.plate(b + UP * 40 + s * 44, o, s, (8, 8, 26), GOLD); w.plate(b - UP * 46 - s * 30, o, W.unit(UP + s), (22, 8, 46), t)
                w.part = "glass case"
    w.part = "roof like half a barrel"
    for i in range(-5, 6):
        z = 150.0 * i
        for k in range(18):
            g = math.pi * (k + 0.5) / 18; p = np.array([900 * math.cos(g), 380 + 620 * math.sin(g), z])
            if float(np.linalg.norm(p)) > 1110 or z > 640:
                continue
            tn = W.unit(np.array([-900 * math.sin(g), 620 * math.cos(g), 0])); nn = W.unit(np.array([math.cos(g) / 900, math.sin(g) / 620, 0])); w.plate(p, nn, tn, (22, 22, 130), GOLD if i % 2 else JADE); w.plate(p + Z * 74, nn, Z, (12, 10, 120), W.BLUE)
    w.part = "floor tile"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 92.0 * i, 92.0 * j
            if math.hypot(x, z) < 850:
                w.plate(np.array([x, FL - 14, z]), UP, X, (87, 16, 87), JADE if (i + j) % 2 == 0 and (i - j) % 4 == 0 else W.BLUE)
    w.part = "tall clock"
    c = np.array([0.0, FL, -720.0]); w.plate(c + UP * 150, Z, UP, (110, 70, 290), RUBY); w.ring(c + UP * 370 + Z * 34, Z, 66, 34, 24, 16, GOLD); w.plate(c + UP * 370 + Z * 24, Z, UP, (100, 12, 100), W.BLUE); w.plate(c + UP * 390 + Z * 40, Z, UP, (10, 10, 48), RUBY); w.plate(c + UP * 370 + X * 16 + Z * 40, Z, X, (10, 10, 36), RUBY); w.plate(c + UP * 462, Z, X, (40, 60, 110), RUBY)


def visitors(w):
    w.part = "man on a ladder with one more bucket"
    for e in (-1, 1):
        w.rod([np.array([-610.0 + 40 * e, FL + 10, 470.0]), np.array([-560.0 + 34 * e, -100, 330.0])], 15, 15, 62, GOLD, normal=X)
    for i in range(9):
        t = (i + 0.5) / 9; w.plate(np.array([-610.0 + 50 * t, FL + 10 + 580 * t, 470 - 140 * t]), UP, X, (12, 12, 72), GOLD)
    p, f, u, s = man(w, np.array([-560.0, -330.0, 430.0]), W.unit(np.array([0.7, 0, -0.45])), JADE, 0.66, GOLD, ((1.3, 0.5), (0.7, 0.4)), RUBY); w.ring(p(98, 262, 32), u, 30, 52, 11, 9, GOLD); w.plate(p(98, 288, 32), u, f, (38, 16, 38), RUBY)
    w.part = "man with a letter"
    p, f, u, s = man(w, np.array([-330.0, FL, 690.0]), W.unit(np.array([0.5, 0, -0.8])), RUBY, 0.82, GOLD, ((0.9, 0.7), (0.9, 0.7)), JADE); w.plate(p(112, 238, 0), W.unit(f - u * 0.5), s, (86, 7, 104), W.BLUE); w.plate(p(104, 246, 0), W.unit(f - u * 0.5), s, (32, 8, 52), RUBY)
    w.part = "line of children on a rope"
    P = [np.array([130.0 + 82 * i, FL, 760 - 9.0 * i * i]) for i in range(7)]
    for i, q in enumerate(P):
        p, f, u, s = man(w, q, W.unit(np.array([0.9, 0, -0.25 - 0.05 * i])), (RUBY, JADE, GOLD)[i % 3], 0.40 + 0.03 * (i % 2), GOLD if i % 3 != 2 else RUBY, ((0.9, 0.1), (0.2, 0.1)), (JADE, RUBY)[i % 2])
    for a, b in zip(P, P[1:]):
        m = (a + b) / 2 + UP * 68; d = W.unit(b - a); w.plate(m + Z * 40, UP, d, (9, 9, 78), W.BLUE)
    w.part = "one who is not holding it"
    man(w, np.array([20.0, FL, 640.0]), W.unit(np.array([0.0, 0, -1])), GOLD, 0.40, RUBY, ((0.3, 2.5), (0.0, 0.1)), JADE)
    w.part = "teacher"
    man(w, np.array([690.0, FL, 420.0]), W.unit(np.array([-0.7, 0, 0.5])), RUBY, 0.80, GOLD, ((1.2, 0.8), (0.2, 0.1)), JADE)
    w.part = "skeleton with a long neck"
    P = [np.array([-700.0, FL + 40, -330]), np.array([-640.0, FL + 190, -300]), np.array([-560.0, FL + 230, -260]), np.array([-600.0, FL + 330, -120]), np.array([-640.0, FL + 470, 10]), np.array([-620.0, FL + 520, 90])]
    w.rod(P, 26, 26, 30, GOLD, normal=X)
    for i in range(6):
        t = i / 5; b = P[1] + (P[2] - P[1]) * (t * 1.5 - 0.25)
        for e in (-1, 1):
            o = W.unit(np.array([-0.4, 0, 0.8])) * e; w.rod([b + o * 14, b + o * 62 - UP * 34, b + o * 54 - UP * 96], 10, 10, 40, GOLD, normal=X)
    w.plate(P[-1] + np.array([4.0, 4, 30]), UP, W.unit(np.array([0.2, -0.2, 1])), (38, 32, 66), GOLD)
    for x, z in ((-690.0, -260.0), (-640.0, -350.0), (-560.0, -200.0), (-510.0, -290.0)):
        w.rod([np.array([x, FL + 170, z]), np.array([x + 8, FL + 84, z + 12]), np.array([x, FL + 4, z])], 18, 18, 42, GOLD, normal=X)
    w.part = "stuffed ostrich"
    c = np.array([620.0, FL, -240.0]); ball(w, c + UP * 230, 76, UP, RUBY, 40, 14); w.rod([c + UP * 280 + Z * 40, c + UP * 370 + Z * 70, c + UP * 450 + Z * 60], 20, 20, 40, GOLD, normal=X); w.plate(c + UP * 470 + Z * 80, UP, Z, (28, 26, 54), GOLD)
    for e in (-1, 1):
        w.rod([c + UP * 160 + X * 26 * e, c + UP * 84 + X * 26 * e - Z * 14, c + UP * 6 + X * 26 * e], 16, 16, 40, GOLD, normal=X); w.plate(c + UP * 8 + X * 26 * e + Z * 26, UP, Z, (24, 12, 48), GOLD)
    w.part = "bench"
    c = np.array([620.0, FL, 130.0]); w.plate(c + UP * 62, UP, Z, (66, 16, 210), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 28 + Z * 80 * e, Z, UP, (58, 14, 54), JADE)


def build(w):
    walrus(w)
    visitors(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "walrus", "muzzle", "whisker", "tusk", "nose", "small worried eye", "line of stitches that is only just holding", "flipper that does not reach the ground", "iceberg that is too small", "gallery", "iron pillar", "wall", "glass case", "butterfly in a row", "stuffed bird", "roof like half a barrel", "floor tile", "tall clock", "man on a ladder with one more bucket", "man with a letter", "line of children on a rope", "one who is not holding it", "teacher", "skeleton with a long neck", "stuffed ostrich", "bench")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Ribcage", "membrane": "Girders", "cytoplasm": ("Dust", "layers"), "sky": "Galleries"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Elephant", "element": "Mass", "count": 4},
    {"species": "Tarsier", "element": "Time", "count": 3},
    {"species": "Chameleon", "element": "Charge", "count": 4},
    {"species": "Tardigrade", "element": "Space", "count": 4},
]
HIVES = []
