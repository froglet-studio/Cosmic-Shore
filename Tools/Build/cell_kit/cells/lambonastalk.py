"""A plain in Tartary, about 1350, according to a man who had not been there."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "lambonastalk"
SEED = 5334
NAME = "It Could Eat as Far as It Could Reach"
DESCRIPTION = "A knight wrote a book about his travels, and in it there was a plant that had a lamb on it. It grew up on a stalk, as high as your waist, and the stalk went in at the middle, and the lamb could turn round and bend down. It ate the grass that it could get to. When it had eaten all of that, it was finished, so it was careful, and it went slowly round and round. The wool was very white. He said that he had tried some, and it was wonderful. For three hundred years people went to look for it. They asked everybody. The people who lived there were very polite, and said that it must be further on. In the end a man in London cut up a dried one that had been sent to him from China, and it was the root of a fern, and somebody had given it legs. But there really was a plant with wool on it. It was cotton, and nobody at home had ever seen any, and somebody had done his best to explain. The core is the lamb. It has got about a week."
ORIGIN = {
    "maker": "a man who did his best to explain cotton",
    "today": "if you are on a stalk then eat slowly",
    "needs": "a great woolly lamb with black ears that is growing on a stalk, with its legs hanging down, a ring of short grass all round it and long grass outside, other stalks with pods on them, one pod just opening with a small lamb looking out, a watering can, a sheep who has just noticed, a wolf measuring the stalk, a knight writing in a book with a horse behind him, two people in fur hats who are pointing further on, round tents, a camel with bales of cotton, a gentleman in a wig cutting up a fern, a bush with real cotton on it that nobody is looking at, leaves as big as doors, mushrooms, a bee, and a line of hills",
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
def curl(w, p, d, r, T):
    u, v = W.tangent_pair(d); w.ring(p, d, r, 15, r * 0.42, 6, T); w.plate(p + d * 9, d, u, (r * 0.5, 13, r * 0.5), T)


def small_lamb(w, c, f, k, legs=True):
    s = np.cross(UP, f)
    for i in range(24):
        y = 1 - 2 * (i + 0.5) / 24; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.plate(c + UP * 56 * k + d * np.array([34, 30, 34]) * k, d, W.unit(np.cross(d, UP) + 0.01 * X), (19 * k, 12 * k, 19 * k), W.BLUE)
    w.plate(c + UP * 74 * k + f * 44 * k, W.unit(f + UP * 0.4), UP, (24 * k, 24 * k, 32 * k), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 84 * k + f * 36 * k + s * 24 * e * k, W.unit(UP + f * 0.3), W.unit(s * e - UP * 0.3), (12 * k, 7 * k, 25 * k), RUBY)
        if legs:
            for x in (-16, 18):
                w.plate(c + f * x * k + s * 13 * e * k + UP * 13 * k, f, UP, (9 * k, 9 * k, 27 * k), RUBY)


def lamb(w):
    w.part = "wool"; n = 330
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); p = d * 492
        if d[2] > 0 and (p[0] / 165) ** 2 + ((p[1] + 20) / 235) ** 2 < 1:
            continue
        curl(w, p * (1.0 + 0.055 * (i % 3)), d, 44 + 8 * (i % 3), W.BLUE)
    w.part = "face of the lamb"
    for i in range(130):
        t = math.sqrt((i + 0.5) / 130); a = 2.399963 * i; x, y = 176 * t * math.cos(a), -22 + 244 * t * math.sin(a); x *= 1 - 0.22 * max(0, -y / 280); d = W.unit(np.array([x, y, math.sqrt(500 ** 2 - x * x - y * y)])); w.plate(d * (520 + 40 * (1 - t * t)), d, W.unit(UP - d * d[1]), (30, 14, 32), RUBY)
    w.part = "eye of the lamb"
    for e in (-1, 1):
        d = W.unit(np.array([92.0 * e, 62, 460])); u = W.unit(UP - d * d[1]); w.ring(d * 574, d, 38, 22, 13, 15, GOLD); w.plate(d * 576, d, u, (32, 16, 36), W.BLUE); w.plate(d * 588 - u * 4, d, u, (15, 11, 26), RUBY)
    w.part = "nose of the lamb"; d = W.unit(np.array([0.0, -140, 470])); u = W.unit(UP - d * d[1])
    for e in (-1, 1):
        w.plate(d * 578 + X * 24 * e, d, W.unit(X * e + u * 0.6), (30, 18, 46), GOLD); w.plate(d * 570 + X * 22 * e - u * 74, d, W.unit(X * e + u * 0.25), (12, 14, 44), GOLD)
    w.plate(d * 578 - u * 36, d, u, (12, 14, 48), GOLD); w.part = "blade of grass in its mouth"
    for q in range(3):
        w.rod([d * 584 - u * 76 + X * (40 + 9 * q), d * 575 - u * (84 + 30 * q) + X * (120 + 16 * q), d * 566 - u * (130 + 50 * q) + X * (188 - 14 * q)], 13, 6, 46, JADE, normal=d)
    w.part = "ear of the lamb"
    for e in (-1, 1):
        for q in range(4):
            c = np.array([(196 + 70 * q) * e, 176 - 14 * q - 9 * q * q, 566.0 - 26 * q]); w.plate(c, W.unit(np.array([0.2 * e, 0.45, 0.85])), W.unit(np.array([1.0 * e, -0.45 - 0.2 * q, 0.0])), ((62, 84, 80, 50)[q], 18, 62), RUBY)
    w.part = "leg hanging down"
    for x, z in ((-190, 360), (190, 360)):
        for q in range(3):
            w.plate(np.array([float(x), -412 - 46 * q, z + 60.0 + 4 * q]), Z, UP, (54 - 5 * q, 50, 44), RUBY)
    w.part = "stalk"
    Q = [np.array([10.0, FL + 4, 640.0]), np.array([-20.0, FL + 50, 612.0]), np.array([-24.0, FL + 96, 560.0]), np.array([-10.0, FL + 128, 496.0]), np.array([0.0, FL + 140, 430.0])]
    for A, B in zip(Q[:-1], Q[1:]):
        g = W.unit(B - A); w.ring((A + B) / 2, g, 46, np.linalg.norm(B - A) * 0.94, 24, 10, JADE)
    for q in range(6):
        a = math.tau * (q + 0.5) / 6; o = on_(a, 0, 1); P = [np.array([10.0, FL + 14, 640.0]) + v for v in (on_(a, 0, 50), on_(a, 34, 110), on_(a, 32, 170), on_(a, -6, 220))]
        for i, (A, B) in enumerate(zip(P[:-1], P[1:])):
            w.plate((A + B) / 2, W.unit(np.cross(B - A, np.cross(UP, o))) * -1, W.unit(B - A), ((40, 64, 40)[i], 11, np.linalg.norm(B - A) * 0.95), JADE)


def plant(w, a, R, h, k, state):
    b = on_(a, FL, R); w.part = "stalk with a pod on it"; w.rod([b, b + UP * h * 0.5 + X * 9, b + UP * h], 18 * k, 18 * k, 50, JADE, normal=Z)
    for q in range(3):
        o = on_(a + 2.1 * q + 0.5, 0, 1); w.plate(b + UP * h * (0.3 + 0.2 * q) + o * 46 * k, W.unit(UP - o * 0.5), W.unit(o + UP * 0.5), (34 * k, 7, 78 * k), JADE)
    c = b + UP * (h + 52 * k)
    if state == "shut":
        for q in range(7):
            o = on_(math.tau * q / 7, 0, 1); w.plate(c + o * 36 * k - UP * 16 * k, W.unit(o - UP * 0.3), W.unit(UP + o * 0.2), (36 * k, 10, 56 * k), GOLD if q % 2 else RUBY); w.plate(c + o * 27 * k + UP * 34 * k, W.unit(o + UP * 0.7), W.unit(UP - o * 0.7), (28 * k, 10, 48 * k), GOLD if q % 2 else RUBY)
    else:
        for q in range(7):
            o = on_(math.tau * q / 7, 0, 1); w.plate(c + o * 52 * k - UP * 26 * k, W.unit(UP - o * 0.8), W.unit(o + UP * 0.7), (42 * k, 10, 74 * k), GOLD if q % 2 else RUBY)
        w.part = "small lamb looking out"; small_lamb(w, c - UP * 26 * k, W.unit(np.array([0.2, 0, 1.0])), 0.95 * k, state == "open")


def plain(w):
    r = np.random.default_rng(51)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i + 40 * (j % 2), 80.0 * j; R = math.hypot(x, z)
            if R < 880:
                w.part = "ground"; w.plate(np.array([x, FL - 14 + 5 * r.random(), z]), W.unit(UP + 0.05 * r.normal(size=3)), X, (77, 14, 77), W.BLUE if R < 650 or (i + 2 * j) % 5 else JADE)
    w.part = "long grass"
    for q in range(230):
        a = 2.399963 * q; R = 640 + 230 * ((q * 0.618) % 1); h = 44 + 34 * ((q * 0.75) % 1); b = on_(a, FL, R)
        if math.sin(a) > 0.86 and R > 700:
            h *= 0.6
        g = W.unit(UP + 0.3 * r.normal(size=3) * np.array([1, 0, 1])); w.plate(b + g * h / 2, W.unit(np.cross(g, on_(a, 0, 1))), g, (9, 5, h), JADE)
    w.part = "short grass"
    for q in range(90):
        a = 2.399963 * q; b = on_(a, FL + 7, 420 + 180 * ((q * 0.618) % 1)); w.plate(b, on_(a, 0, 1), UP, (10, 5, 13), GOLD)
    w.part = "hill"; n = 54
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.76:
            continue
        h = 90 + 110 * math.sin(2.5 * a + 1) ** 2 + 50 * math.sin(4 * a) ** 2
        for j in range(int(h / 58) + 1):
            w.plate(on_(a, FL + 32 + 58 * j, 990 - 26 * j), on_(a, 0.35, 1), on_(a + 1.57, 0, 1), (53, 22, math.tau * 1010 / n * 0.9), W.BLUE)
    w.part = "moon"; c = on_(0.62, 560, 790); o = W.unit(-c); s = W.unit(np.cross(UP, o)); u = np.cross(o, s)
    for i in range(36):
        t = math.sqrt((i + 0.5) / 36); b = 2.399963 * i; w.plate(c + (s * math.cos(b) + u * math.sin(b)) * 76 * t, o, u, (23, 10, 23), GOLD)


def everybody(w):
    for a, R, h, k, st in ((0.62, 800, 210, 1.2, "shut"), (0.30, 760, 170, 1.3, "open"), (0.02, 830, 240, 1.2, "shut"), (2.70, 790, 230, 1.3, "shut"), (3.06, 820, 180, 1.2, "opening"), (3.6, 820, 220, 1.2, "shut"), (5.7, 820, 200, 1.2, "open"), (4.4, 830, 240, 1.2, "shut")):
        plant(w, a, R, h, k, st)
    w.part = "sheep who has just noticed"; small_lamb(w, np.array([200.0, FL + 2, 700.0]), W.unit(np.array([-0.3, 0, -1.0])), 1.35)
    w.part = "wolf measuring the stalk"; c = np.array([-230.0, FL + 2, 700.0]); f = W.unit(np.array([0.6, 0, -0.8])); s = np.cross(UP, f); w.plate(c + UP * 52, W.unit(f + UP * 0.25), UP, (48, 44, 92), JADE); w.plate(c + UP * 114 + f * 8, UP, f, (44, 38, 48), JADE); w.plate(c + UP * 106 + f * 46, UP, f, (22, 20, 36), GOLD); w.rod([c - f * 22 + UP * 14, c - f * 58 + UP * 16, c - f * 88 + UP * 44], 24, 22, 40, JADE, normal=s)
    for e in (-1, 1):
        w.plate(c + UP * 142 + s * 15 * e, f, UP, (15, 9, 26), JADE); w.plate(c + f * 26 + s * 24 * e + UP * 72, UP, W.unit(f + s * 0.5 * e), (13, 13, 56), JADE)
    for q in range(6):
        w.plate(c + f * 60 + s * (-75 + 30 * q) + UP * 74, f, s, (14, 5, 28), GOLD if q % 2 else W.BLUE)
    w.part = "knight writing in a book"; c = np.array([-330.0, FL + 2, 760.0]); f = W.unit(np.array([0.7, 0, 0.3])); s = np.cross(UP, f); folk(w, c, f, W.BLUE, 1.15, GOLD, ((0.8, 0.0), (0.8, 0.3)), RUBY); w.ring(c + UP * 150, UP, 27, 34, 11, 9, W.BLUE); w.plate(c + UP * 182, W.unit(UP - f * 0.3), f, (13, 34, 44), RUBY)
    for e in (-1, 1):
        w.plate(c + f * 66 + UP * 88 + s * 20 * e, W.unit(UP - f * 0.4 + s * 0.25 * e), f, (38, 6, 50), W.BLUE)
    w.plate(c + f * 66 + UP * 112 - s * 16, s, W.unit(UP - f * 0.5), (5, 9, 46), JADE)
    w.part = "horse"; c = np.array([-500.0, FL + 2, 640.0]); f = W.unit(np.array([0.5, 0, 0.85])); s = np.cross(UP, f)
    for q in range(6):
        w.ring(c + f * (-66 + 26 * q) + UP * 104, f, (30, 36, 37, 35, 36, 32)[q], 25, 13, 10, RUBY)
    w.rod([c + f * 72 + UP * 122, c + f * 104 + UP * 168, c + f * 116 + UP * 200], 36, 30, 40, RUBY, normal=s); w.plate(c + f * 140 + UP * 200, W.unit(UP + f * 0.5), W.unit(f - UP * 0.4), (28, 30, 66), RUBY); w.rod([c - f * 80 + UP * 120, c - f * 104 + UP * 84, c - f * 106 + UP * 40], 15, 15, 40, GOLD, normal=s); w.plate(c + UP * 146, UP, f, (54, 12, 60), GOLD)
    for x in (-56, 56):
        for e in (-1, 1):
            w.plate(c + f * x + s * 20 * e + UP * 36, f, UP, (15, 15, 70), RUBY)
    w.part = "somebody pointing further on"
    for q, (x, z) in enumerate(((330.0, 800.0), (420.0, 740.0))):
        c = np.array([x, FL + 2, z]); f = W.unit(np.array([-0.4, 0, 0.9])); folk(w, c, f, (RUBY, JADE)[q], 1.1, GOLD, ((0.3, 1.3), (0.4, -0.3)), (JADE, RUBY)[q]); w.ring(c + UP * 156, UP, 31, 24, 17, 11, GOLD); w.plate(c + UP * 176, UP, f, (36, 18, 36), RUBY); w.plate(c + UP * 122 + X * 72, UP, X, (13, 13, 56), GOLD)
    w.part = "round tent"
    for a, k in ((0.46, 1.0), (2.46, 1.1), (5.95, 1.0), (3.32, 1.0)):
        c = on_(a, FL, 900)
        for y in range(3):
            w.ring(c + UP * (20 + 37 * y) * k, UP, 82 * k, 35 * k, 11, 16, W.BLUE if y != 1 else RUBY)
        for q in range(12):
            o = on_(math.tau * q / 12, 0, 1); w.plate(c + UP * 140 * k + o * 46 * k, W.unit(UP + o * 0.6), W.unit(o - UP * 0.6), (27 * k, 9, 84 * k), GOLD if q % 3 == 0 else W.BLUE)
    w.part = "camel with bales of cotton"; c = np.array([530.0, FL + 2, 520.0]); f = W.unit(np.array([-0.35, 0, 0.9])); s = np.cross(UP, f)
    for q in range(6):
        w.ring(c + f * (-62 + 25 * q) + UP * (112 + (0, 9, 16, 9, 16, 6)[q]), f, (24, 32, 38, 32, 38, 28)[q], 24, 13, 9, GOLD)
    w.rod([c + f * 70 + UP * 108, c + f * 106 + UP * 104, c + f * 124 + UP * 150, c + f * 124 + UP * 186], 25, 22, 40, GOLD, normal=s); w.plate(c + f * 144 + UP * 200, UP, f, (24, 24, 54), GOLD)
    for e in (-1, 1):
        for x in (-50, 50):
            w.plate(c + f * x + s * 18 * e + UP * 42, f, UP, (13, 13, 80), GOLD)
        w.plate(c + s * 60 * e + UP * 116, s, f, (56, 42, 84), W.BLUE); w.plate(c + s * 60 * e + UP * 146, UP, s, (9, 6, 46), RUBY)
    w.part = "gentleman cutting up a fern"; c = np.array([20.0, FL + 2, 800.0]); f = W.unit(np.array([0.9, 0, 0.2])); s = np.cross(UP, f); folk(w, c, f, RUBY, 1.05, GOLD, ((0.8, 0.1), (0.8, 0.3)), W.BLUE); w.plate(c + UP * 146, UP, f, (46, 22, 46), W.BLUE); t = c + f * 90; w.plate(t + UP * 58, UP, s, (72, 9, 96), GOLD)
    for x in (-24, 24):
        for z in (-38, 38):
            w.plate(t + f * x + s * z + UP * 26, f, UP, (8, 8, 52), GOLD)
    w.plate(t + UP * 74, UP, s, (24, 20, 52), JADE)
    for q in range(4):
        w.plate(t + UP * 66 + s * (-22 + 15 * q) + f * 20, UP, W.unit(f - UP * 0.2), (7, 7, 22), JADE)
    w.part = "bush with real cotton on it"; c = np.array([-90.0, FL, 850.0])
    for q in range(9):
        o = W.unit(on_(2.4 * q, 0.9 + 0.12 * (q % 3), 1)); w.plate(c + o * 40, np.cross(o, Z), o, (5, 5, 72), RUBY)
        for i in range(3):
            w.plate(c + o * 84 + on_(2.1 * i, 0, 8), on_(2.1 * i, 0.3, 1), UP, (15, 11, 19), W.BLUE)
    w.part = "watering can"; c = np.array([150.0, FL, 610.0]); w.ring(c + UP * 34, UP, 36, 62, 9, 12, JADE); w.rod([c - X * 36 + UP * 18, c - X * 98 + UP * 78], 13, 13, 44, JADE, normal=Z); w.plate(c - X * 104 + UP * 84, W.unit(-X + UP), UP, (30, 10, 30), GOLD); w.ring(c + X * 46 + UP * 44, Z, 27, 9, 8, 10, GOLD)
    w.part = "mushroom"
    for q in range(8):
        a = 0.4 + 0.75 * q; c = on_(a, FL, 640 + 20 * (q % 3)); w.plate(c + UP * 17, Z, UP, (12, 12, 34), W.BLUE); w.ring(c + UP * 38, UP, 24, 13, 16, 9, RUBY); w.plate(c + UP * 50, UP, X, (28, 11, 28), RUBY)
    w.part = "bee"
    for a, y, R in ((0.72, 60, 700), (2.3, 130, 700), (1.0, 330, 640), (2.9, 260, 720)):
        c = on_(a, y, R); g = on_(a + 1.57, 0, 1)
        for q in range(4):
            w.ring(c + g * (-24 + 16 * q), g, (10, 16, 16, 10)[q], 14, 9, 8, GOLD if q % 2 else RUBY)
        for e in (-1, 1):
            w.plate(c + UP * 25 + on_(a, 0, 21 * e), W.unit(UP - on_(a, 0, 0.5 * e)), on_(a, 0, 1), (22, 4, 42), W.BLUE)


def build(w):
    lamb(w)
    everybody(w)
    plain(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wool", "face of the lamb", "eye of the lamb", "nose of the lamb", "blade of grass in its mouth", "ear of the lamb", "leg hanging down", "stalk", "stalk with a pod on it", "small lamb looking out", "ground", "long grass", "short grass", "hill", "moon", "sheep who has just noticed", "wolf measuring the stalk", "knight writing in a book", "horse", "somebody pointing further on", "round tent", "camel with bales of cotton", "gentleman cutting up a fern", "bush with real cotton on it", "watering can", "mushroom", "bee")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sheepdog", "membrane": "Tussock", "cytoplasm": ("Pappus", "streams"), "sky": "Whoareyou"}
FLORA = [
    {"species": "Cotton", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Thistle", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Synthetoceras", "element": "Mass", "count": 3},
    {"species": "Bactrianus", "element": "Time", "count": 2},
    {"species": "Llama", "element": "Charge", "count": 2},
    {"species": "Saiga", "element": "Space", "count": 2},
]
HIVES = []
