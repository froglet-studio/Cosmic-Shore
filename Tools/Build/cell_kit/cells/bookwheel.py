"""A study in Paris, in 1588, with a wheel in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "bookwheel"
SEED = 5338
NAME = "He Could Never Find the One He Had Just Been Looking At"
DESCRIPTION = "An engineer who worked for the king had thought about it. You are reading a book, and it says to look in another book, and so you get up. And then that one says to look in another one. By the evening you have walked four miles, and there are books on all of the chairs, and it is worse if you have gout. So he drew a wheel, like a water wheel, but for books. There were eight shelves on it, and a book lay open on each of them, and you sat still, and pulled, and the next one came up. And so that the books would not tip up and fall on you there were gears on the end of it, a great many gears, one inside another, so that every shelf stayed level all the way round. It would have stayed level anyway, if he had just hung it up, like a seat at a fair. He must have known that. But he did like gears. He put it in a book with nearly two hundred other machines, and most of those were for getting water up a hill. The core is the drum of the wheel. The cat is on number six."
ORIGIN = {
    "maker": "an engineer who did like gears",
    "today": "it says here to look in the other book",
    "needs": "a great wooden wheel with eight sloping shelves, an open book on every shelf, a train of gears on the end that keeps them all level, a cat asleep on one of the shelves as it goes round, a scholar in a ruff in a chair with one foot up on a stool, a servant with supper on a tray that has gone cold, walls of books with a ladder, heaps of books with bits of paper sticking out, a carpenter with a very long bill, a globe of the world, drawings of other machines on the floor, a tall window with small panes, a dog under a table, a mouse reading, a candle, spectacles that somebody has lost, and a floor of black and white tiles",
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
G = W.unit(np.array([0.81, 0.0, 0.586]))
S = np.cross(UP, G)


def round_(a, r, x):
    """A place on the wheel: turned by a, r out from the axle, x along it."""
    return G * x + (S * math.cos(a) + UP * math.sin(a)) * r


def gear(w, c, r, teeth, T, thick=26, spokes=5, turn=0.0):
    w.ring(c, G, r - 15, thick, 24, max(10, int(r / 7)), T)
    for q in range(teeth):
        a = math.tau * (q + turn) / teeth; o = S * math.cos(a) + UP * math.sin(a); w.plate(c + o * (r + 7), G, o, (math.tau * r / teeth * 0.48, thick, 17), T)
    w.ring(c, G, 17, thick + 10, 15, 8, GOLD)
    for q in range(spokes):
        a = math.tau * (q + turn) / spokes; o = S * math.cos(a) + UP * math.sin(a); L = r - 58
        if L > 14:
            w.plate(c + o * (28 + L / 2), G, o, (14, thick * 0.6, L), T)


def open_book(w, c, n, u, k, T, seed=0):
    """An open book lying on a board whose face looks along n, the top of the page along u."""
    s = np.cross(u, n); w.part = "open book"; w.plate(c + n * 5 * k, n, u, (152 * k, 7 * k, 104 * k), T)
    for e in (-1, 1):
        w.plate(c + n * 17 * k + s * 36 * e * k, W.unit(n - s * 0.16 * e), u, (66 * k, 13 * k, 94 * k), W.BLUE)
        w.part = "line of print"
        for q in range(6):
            if q == 1 and e == (1 if seed % 2 else -1):
                w.plate(c + n * 28 * k + s * 36 * e * k + u * 20 * k, W.unit(n - s * 0.16 * e), u, (38 * k, 5, 26 * k), (GOLD, JADE)[seed % 2])
            elif q != 2 or e != (1 if seed % 2 else -1):
                w.plate(c + n * 28 * k + s * 36 * e * k + u * (36 - 14 * q) * k, W.unit(n - s * 0.16 * e), s, (5 * k, 5, (50 if q != 5 else 28) * k), RUBY)
        w.part = "open book"


def wheel(w):
    n = 620
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.part = "stave of the drum"; band = abs(abs(float(d @ G)) - 0.42) < 0.05; w.plate(d * (480 + 9 * band), d, W.unit(G - d * float(d @ G)), (31, 14, 60), RUBY if band else GOLD)
    w.part = "rim of the wheel"
    for x in (430, -430):
        w.ring(G * x, G, 560, 34, 40, 48, RUBY)
        for q in range(8):
            a = math.tau * (q + 0.5) / 8; p, z = round_(a, 200, x), round_(a, 535, x); w.rod([p, (p + z) / 2, z], 30, 22, 80, RUBY, normal=G)
    x = 486; w.part = "gear in the middle"; gear(w, G * x, 112, 20, JADE, spokes=6); w.part = "gear in between"
    for q in range(8):
        a = math.tau * q / 8; gear(w, round_(a, 222, x + (28 if q % 2 else 0)), 92, 16, GOLD if q % 2 else W.BLUE, spokes=4, turn=0.4)
    w.part = "gear that holds a shelf"
    for q in range(8):
        a = math.tau * q / 8; gear(w, round_(a, 424, x + (28 if q % 2 else 0)), 96, 17, JADE, spokes=5, turn=0.2)
    face = W.unit(UP * 0.52 - S * 0.85); up_ = W.unit(np.cross(face, G))
    up_ = up_ if up_[1] > 0 else -up_
    for q in range(8):
        a = math.tau * q / 8; c = round_(a, 640, 0); w.part = "shelf of the wheel"
        for x in (-270, -90, 90, 270):
            w.plate(c + G * x, face, G, (150, 16, 172), GOLD if q % 2 else RUBY)
            w.plate(c + G * x - up_ * 70 + face * 26, up_, G, (34, 12, 172), RUBY if q % 2 else GOLD)
        if q == 5:
            w.part = "cat asleep on a shelf"; p = c + G * 130 + face * 46; w.ring(p, face, 40, 52, 40, 11, JADE); w.plate(p + up_ * 8 + face * 34 + G * 22, face, up_, (42, 30, 38), JADE)
            for e in (-1, 1):
                w.plate(p + face * 54 + G * (22 + 15 * e) + up_ * 10, G, face, (13, 8, 18), JADE)
            open_book(w, c - G * 170 + face * 9, face, up_, 1.15, JADE, q)
        else:
            for m, x in enumerate((-175, 175)):
                open_book(w, c + G * x + face * 9, face, up_, 1.3, (JADE, RUBY, W.BLUE)[(q + m) % 3], q + m)


def study(w):
    r = np.random.default_rng(60)
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 82.0 * i, 82.0 * j
            if math.hypot(x, z) < 860:
                w.part = "tile of the floor"; w.plate(np.array([x, FL - 12, z]), UP, X, (79, 16, 79), W.BLUE if (i + j) % 2 else JADE)
    n = 26
    for i in range(n):
        a = math.tau * i / n; o = on_(a, 0, 1); t = on_(a + 1.57, 0, 1); wide = math.tau * 960 / n
        if math.sin(a) > 0.74 or i in (15, 16):
            continue
        for y in range(5):
            h = FL + 20 + 112 * y; w.part = "bookcase"; w.plate(on_(a, h, 950), UP, t, (90, 15, wide * 0.96), RUBY); w.part = "book on a shelf"; x = -wide / 2 + 12
            while x < wide / 2 - 24:
                b = r.uniform(17, 32); H = r.uniform(62, 90); lean = 0.0 if r.random() < 0.88 else 0.25
                w.plate(on_(a, h + 10 + H / 2, 938) + t * (x + b / 2), W.unit(t + UP * lean), W.unit(UP - t * lean), (56, b * 0.9, H), (W.BLUE, GOLD, W.BLUE, JADE, RUBY)[int(r.integers(5))]); x += b + (14 if lean else 1)
    w.part = "tall window with small panes"; a0 = math.tau * 15.5 / n
    for i in range(-2, 3):
        for y in range(9):
            a = a0 + 0.085 * i; w.plate(on_(a, FL + 60 + 78 * y, 950), on_(a, 0, 1), UP, (62, 6, 62), W.BLUE if (i + y) % 4 else GOLD)
    w.part = "ladder"; a = 2.62; s = on_(a + 1.57, 0, 1); p, q_ = on_(a, FL + 4, 740), on_(a, FL + 500, 890)
    for e in (-1, 1):
        w.rod([p + s * 34 * e, (p + q_) / 2 + s * 34 * e, q_ + s * 34 * e], 12, 12, 70, GOLD, normal=on_(a, 0, 1))
    for k in range(9):
        w.plate(p + (q_ - p) * (k + 0.7) / 9.6, on_(a, 0, 1), s, (10, 10, 56), GOLD)


def everybody(w):
    r = np.random.default_rng(61); w.part = "scholar in a chair"; c = np.array([-330.0, FL + 4, 760.0]); f = W.unit(np.array([0.72, 0, -0.55])); s = np.cross(UP, f); b = c + UP * 54; w.plate(b + UP * 56, f, UP, (72, 50, 104), RUBY); w.ring(b + UP * 118, UP, 38, 14, 24, 14, W.BLUE)
    for i in range(26):
        y = 1 - 2 * (i + 0.5) / 26; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.plate(b + UP * 156 + d * 28, d, W.unit(np.cross(d, UP) + 0.01 * X), (19, 8, 19), GOLD)
    w.ring(b + UP * 190, UP, 24, 26, 14, 10, RUBY); w.plate(b + UP * 136 + f * 30, f, UP, (20, 12, 34), W.BLUE)
    for e in (-1, 1):
        w.plate(b + f * 46 + s * 48 * e + UP * 70, UP, f, (20, 20, 84), RUBY); w.plate(b + f * 52 + s * 20 * e + UP * 4, UP, f, (28, 26, 84), RUBY); w.plate(c + s * 50 * e + UP * 28, s, UP, (13, 13, 54), GOLD); w.plate(c - f * 50 + s * 50 * e + UP * 100, s, UP, (13, 13, 196), GOLD)
    w.plate(c - f * 54 + UP * 130, f, UP, (84, 9, 110), JADE); w.plate(c + UP * 38, UP, f, (100, 13, 100), GOLD); w.part = "foot up on a stool"; w.plate(c + f * 130 + s * 20 + UP * 60, UP, f, (40, 40, 84), W.BLUE); w.plate(c + f * 180 + s * 20 + UP * 72, f, UP, (38, 26, 52), W.BLUE); w.plate(c + f * 140 + s * 20 + UP * 32, UP, f, (70, 14, 78), JADE)
    for e in (-1, 1):
        w.plate(c + f * 140 + s * (20 + 26 * e) + UP * 12, UP, f, (9, 24, 9), JADE)
    w.part = "servant with supper on a tray"; c = np.array([-520.0, FL + 4, 560.0]); f = W.unit(np.array([0.5, 0, 0.75])); folk(w, c, f, W.BLUE, 1.3, GOLD, ((0.9, 0.2), (0.9, 0.2)), JADE); w.plate(c + f * 84 + UP * 104, UP, np.cross(UP, f), (62, 8, 100), GOLD); w.ring(c + f * 84 + UP * 122, UP, 23, 26, 10, 10, W.BLUE); w.plate(c + f * 84 + UP * 120 + np.cross(UP, f) * 38, UP, f, (17, 22, 17), RUBY)
    w.part = "carpenter with a very long bill"; c = np.array([420.0, FL + 4, 690.0]); f = W.unit(np.array([-0.85, 0, 0.35])); s = np.cross(UP, f); folk(w, c, f, JADE, 1.35, GOLD, ((1.2, 0.2), (0.3, -1.0)), RUBY); w.plate(c + UP * 60 + f * 26, f, UP, (54, 7, 90), W.BLUE)
    for q in range(8):
        h = 150 - 32 * q; w.plate(c + f * (84 + (0 if h > 8 else 27 * (q - 4))) + UP * max(8, h), W.unit(f + UP * 0.05) if h > 8 else UP, UP if h > 8 else f, (42, 5, 29), W.BLUE if q % 2 else GOLD)
    w.part = "heap of books"
    for x, z, m in ((-130, 800, 6), (150, 830, 8), (560, 560, 7), (-640, 330, 9), (250, 880, 4), (640, 330, 6)):
        t = 0.0
        for q in range(m):
            a = r.uniform(-0.5, 0.5); h = r.uniform(15, 24); d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(np.array([x, FL + 5 + t + h / 2, z], float), UP, d, (62, h - 1, 84), (RUBY, GOLD, JADE, W.BLUE)[(q + m) % 4]); t += h
            if q % 2:
                w.plate(np.array([x, FL + 5 + t - h / 2, z], float) + np.cross(d, UP) * 36 + d * 14, UP, np.cross(d, UP), (9, 4, 20), W.BLUE)
    w.part = "globe of the world"; c = np.array([610.0, FL + 130, 480.0])
    for i in range(70):
        y = 1 - 2 * (i + 0.5) / 70; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); land = math.sin(3 * t) + math.sin(5 * y + t) > 0.4; w.plate(c + d * 70, d, W.unit(np.cross(d, UP) + 0.01 * X), (29, 9, 29), GOLD if land else W.BLUE)
    w.ring(c, W.unit(UP + X * 0.3), 90, 11, 11, 26, RUBY); w.plate(c - UP * 106, Z, UP, (16, 16, 44), RUBY); w.plate(c - UP * 126, UP, X, (80, 9, 80), RUBY)
    w.part = "drawing of another machine"
    for x, z, a in ((40, 860, 0.2), (-240, 880, -0.3), (330, 560, 0.5)):
        c = np.array([x, FL + 5, z], float); d = np.array([math.cos(a), 0, math.sin(a)]); g = np.cross(d, UP); w.plate(c, UP, d, (84, 4, 116), W.BLUE); w.ring(c + UP * 6 + d * 16, UP, 24, 4, 5, 11, RUBY); w.ring(c + UP * 6 - d * 30, UP, 14, 4, 5, 9, JADE); w.plate(c + UP * 6 - g * 34, UP, d, (5, 4, 90), RUBY)
    w.part = "candle"; c = np.array([150.0, FL + 192, 830.0]); w.ring(c - UP * 6, UP, 20, 7, 9, 10, GOLD); w.plate(c + UP * 22, Z, UP, (14, 14, 46), W.BLUE); w.plate(c + UP * 58, Z, UP, (11, 11, 22), GOLD)
    w.part = "mouse who is reading"; c = np.array([-130.0, FL + 128, 800.0]); w.plate(c + UP * 12, UP, Z, (20, 20, 30), JADE); w.plate(c + UP * 26 + Z * 14, UP, Z, (14, 14, 18), JADE); w.rod([c - Z * 16 + UP * 6, c - Z * 38 + UP * 4, c - Z * 50 + UP * 14], 4, 4, 20, JADE, normal=X)
    for e in (-1, 1):
        w.plate(c + UP * 38 + X * 8 * e + Z * 10, Z, UP, (11, 4, 11), JADE)
    w.part = "spectacles that somebody has lost"
    for e in (-1, 1):
        w.ring(np.array([50.0 + 21 * e, FL + 12, 790.0]), UP, 15, 7, 6, 10, GOLD)
    w.plate(np.array([50.0, FL + 12, 790.0]), UP, X, (5, 6, 11), GOLD)
    w.part = "dog under a table"; b = np.array([540.0, FL + 4, 250.0]); w.plate(b + UP * 116, UP, X, (170, 13, 190), GOLD)
    for x in (-80, 80):
        for z in (-70, 70):
            w.plate(b + X * x + Z * z + UP * 54, Z, UP, (15, 15, 106), GOLD)
    w.plate(b + UP * 22 + X * 10, UP, Z, (56, 36, 84), RUBY); w.plate(b + UP * 26 + X * 10 + Z * 60, UP, Z, (36, 28, 40), RUBY)


def build(w):
    wheel(w)
    everybody(w)
    study(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stave of the drum", "rim of the wheel", "gear in the middle", "gear in between", "gear that holds a shelf", "shelf of the wheel", "open book", "line of print", "cat asleep on a shelf", "tile of the floor", "bookcase", "book on a shelf", "tall window with small panes", "ladder", "scholar in a chair", "foot up on a stool", "servant with supper on a tray", "carpenter with a very long bill", "heap of books", "globe of the world", "drawing of another machine", "candle", "mouse who is reading", "spectacles that somebody has lost", "dog under a table")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Script", "cytoplasm": ("Envelope", "braid"), "sky": "Justcameinformilk"}
FLORA = [
    {"species": "Iris", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Artichoke", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Mandrake", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Acherontia", "element": "Mass", "count": 2},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Lycosa", "element": "Charge", "count": 3},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
