"""A new town on the River Tapajos, in the middle of the Amazon forest, in 1930."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "hydrantsinthejungle"
SEED = 5319
NAME = "They Had Hydrants, and Nobody Had Asked the Trees"
DESCRIPTION = "He made motor cars, and he needed a great deal of rubber, and he did not like paying other people for it. So he bought a piece of the forest nearly as big as Connecticut, and he sent it a town. It came up the river in two ships, in pieces, from Michigan. It had red fire hydrants, and white fences, and a sawmill, and a hospital, and a water tower that you could see for miles, and a hall for square dancing, because he was keen on that. There was a golf course. The houses had metal roofs with asbestos in, and people said that they were hotter than the outside. Everybody had to have brown rice and tinned peaches for breakfast, and one evening they broke all of the plates and chased the cook into the trees. In the forest a rubber tree likes to be a long way from the next one. He had them planted close together in rows, and the caterpillars had never been so happy. It was sold after seventeen years, and there had not been any rubber to speak of. He never went to see it. The core is the water tower, and it still works. Something has got the ice cream."
ORIGIN = {
    "maker": "a man in Michigan who knew best",
    "today": "if you put them all in a row then something will walk along it",
    "needs": "a great round water tower on six legs with a pointed cap and a ladder, straight streets of small wooden houses with white fences, red hydrants on the corners, young trees in rows with a cup on each and fat caterpillars on them, a golf flag in a hole and somebody waiting to putt, two couples square dancing with a man playing a fiddle, a long table with the plates broken, a cook running, a sawmill with a round saw, a ship at the dock, a river with a pink dolphin, the forest standing all round as high as it can and full of eyes, a jaguar on the fourth hole, a macaw on a street lamp, an ice cream cart with an ant eater, and a motor car that is stuck",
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


def tower(w):
    w.part = "water tower"
    for j in range(17):
        t = -1.40 + 2.05 * (j + 0.5) / 17; R = 480 * math.cos(t); n = max(5, int(math.tau * R / 68))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; d = on_(a, math.sin(t), math.cos(t)); w.plate(d * 478, d, W.unit(UP - d * d[1] + 0.001 * X), (55, 11, 60), GOLD if 7 <= j < 11 else W.BLUE)
    w.part = "rivet"
    for y in (-120, 172):
        n = 60; R = math.sqrt(500 ** 2 - y * y)
        for i in range(n):
            a = math.tau * i / n; d = on_(a, y, R); w.plate(d, W.unit(d), UP, (14, 13, 14), RUBY)
    w.part = "walk round the tower"; w.ring(UP * -222, UP, 520, 9, 74, 60, RUBY)
    for i in range(40):
        a = math.tau * i / 40; w.plate(on_(a, -190, 552), on_(a, 0, 1), UP, (7, 7, 56), W.BLUE)
    w.ring(UP * -160, UP, 552, 8, 8, 60, W.BLUE)
    w.part = "pointed cap"
    for q in range(8):
        w.ring(UP * (330 + 42 * q), UP, 420 - 54 * q, 14, 62, max(8, 48 - 6 * q), JADE)
    w.plate(UP * 712, Z, UP, (16, 16, 90), GOLD); w.part = "leg of the tower"
    for i in range(6):
        a = math.tau * (i + 0.5) / 6; w.rod([on_(a, -300, 440), on_(a, -440, 470), on_(a, FL, 500)], 36, 36, 60, RUBY, normal=on_(a, 0, 1)); b = math.tau * (i + 1.5) / 6; p, q = on_(a, -330, 446), on_(b, FL + 30, 492); m = (p + q) / 2
        if np.linalg.norm(m) > 440:
            w.rod([p, m, q], 9, 9, 60, W.BLUE, normal=W.unit(m))
    w.part = "ladder of the tower"; a = 1.28
    for e in (-22, 22):
        w.rod([on_(a, FL, 566) + on_(a + 1.57, 0, 1) * e, on_(a, -190, 566) + on_(a + 1.57, 0, 1) * e], 8, 8, 56, GOLD, normal=on_(a, 0, 1))
    for q in range(14):
        w.plate(on_(a, FL + 18 + 28 * q, 566), on_(a, 0, 1), on_(a + 1.57, 0, 1), (7, 7, 42), GOLD)


def house(w, c, f, T):
    s = np.cross(f, UP); w.part = "small wooden house"
    for y in range(3):
        for x in (-1, 0, 1):
            if x == 0 and y < 2:
                continue
            w.plate(c + UP * (17 + 32 * y) + s * 38 * x + f * 28, f, s, (30, 10, 36), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 48 + s * 55 * e - f * 6, s, f, (94, 10, 62), W.BLUE)
    w.part = "front door"; w.plate(c + UP * 32 + f * 26, f, UP, (32, 7, 60), RUBY); w.part = "metal roof"
    for e in (-1, 1):
        w.plate(c + UP * 118 + s * 34 * e, W.unit(UP + s * 0.7 * e), f, (86, 8, 90), T)
    w.part = "white fence"
    for q in range(-4, 5):
        if q == 0:
            continue
        w.plate(c + s * 17 * q + f * 78 + UP * 13, f, UP, (9, 5, 28), W.BLUE)
    for e in (-1, 1):
        w.plate(c + s * 43 * e + f * 73 + UP * 16, f, s, (6, 4, 66), W.BLUE)


def town(w):
    w.part = "lawn"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 88.0 * i, 88.0 * j
            if x * x + z * z < 880 ** 2:
                w.plate(np.array([x, FL - 14, z]), UP, Z, (85, 14, 85), JADE if (i + j) % 2 and x * x + z * z > 300 ** 2 else W.BLUE)
    for a, R, T in ((0.42, 690.0, RUBY), (0.16, 700.0, RUBY), (-0.10, 700.0, RUBY), (-0.36, 700.0, RUBY), (-0.62, 700.0, RUBY)):
        house(w, on_(a, FL, R), -on_(a, 0, 1), T)
    w.part = "red hydrant"
    for x, z in ((330.0, 620.0), (-250.0, 700.0), (130.0, 800.0), (540.0, 90.0), (-560.0, 120.0)):
        c = np.array([x, FL, z]); w.ring(c + UP * 22, UP, 11, 44, 12, 8, RUBY); w.plate(c + UP * 51, UP, X, (32, 11, 32), RUBY); w.plate(c + UP * 62, UP, X, (13, 11, 13), GOLD)
        for e in (-1, 1):
            w.plate(c + UP * 30 + X * 26 * e, X, UP, (15, 11, 15), GOLD)
    w.part = "rubber tree in a row"
    for i in range(5):
        for j in range(3):
            c = np.array([-400.0 - 82 * i, FL, 520.0 + 96 * j - 62 * i])
            if np.linalg.norm(c) > 1010 or math.hypot(c[0], c[2]) > 850:
                continue
            w.part = "rubber tree in a row"; w.plate(c + UP * 52, Z, UP, (17, 17, 104), GOLD); w.part = "leaf of a rubber tree"
            for q in range(8):
                b = 2.4 * q; w.plate(c + on_(b, 112 + 5 * q, 34), W.unit(on_(b, 1.2, 1)), W.unit(on_(b, -0.4, 1)), (22, 5, 42), JADE)
            w.part = "cup for the rubber"; w.ring(c + UP * 38 + Z * 18, UP, 6, 11, 5, 6, W.BLUE); w.part = "fat caterpillar"; e = 1 if (i + j) % 2 else -1
            for q in range(5):
                w.plate(c + UP * (62 + 9 * q) + X * e * (13 + 4 * (q % 2)) + Z * 6, X, UP, (11, 9, 10), RUBY if q % 2 else GOLD)


def forest(w):
    r = np.random.default_rng(1930); n = 40; w.part = "trunk of the forest"
    for i in range(n):
        a = math.tau * (i + 0.3 * r.random()) / n
        if math.sin(a) > 0.80:
            continue
        R = 930 + 40 * (i % 2); h = 520 + 130 * r.random(); b = on_(a, FL, R); s = on_(a + 1.57, 0, 1); w.part = "trunk of the forest"; w.rod([b, b + UP * h * 0.5 + s * 14 * math.sin(i), b + UP * h], 44, 34, 72, RUBY if i % 3 else GOLD, normal=on_(a, 0, 1)); w.part = "leaves of the forest"
        for q in range(14):
            y = h * (0.40 + 0.047 * q); m = b + UP * y + s * (50 + 46 * r.random()) * (-1) ** q - on_(a, 0, 1) * (6 + 50 * r.random()); o = W.unit(-on_(a, 0, 1) + 0.7 * r.normal(size=3))
            if np.linalg.norm(m) < 1095:
                w.plate(m, o, W.unit(np.cross(o, r.normal(size=3))), (56, 10, 78), JADE if q % 4 else W.BLUE)
        w.part = "low leaves"
        for q in range(4):
            m = b - on_(a, 0, 1) * 56 + s * (-60 + 40 * q); w.rod([m, m + UP * 70 + s * 14 * (q - 1.5), m + UP * 96 + s * 46 * (q - 1.5)], 24, 7, 44, JADE, normal=on_(a, 0, 1))
        if i % 2 == 0:
            w.part = "pair of eyes in the forest"; m = b + UP * (150 + 130 * r.random()) - on_(a, 0, 1) * 62 + s * 34
            for e in (-1, 1):
                w.plate(m + s * 13 * e, -on_(a, 0, 1), UP, (15, 7, 15), GOLD); w.plate(m + s * 13 * e - on_(a, 0, 1) * 7, -on_(a, 0, 1), UP, (5, 7, 12), JADE)
    w.part = "liana"
    for i in range(7):
        a = 3.3 + 0.42 * i; b = a + 0.30; p, q = on_(a, -40, 900), on_(b, -20, 900); w.rod([p, (p + q) / 2 - UP * 90, q], 10, 10, 50, JADE, normal=on_(a, 0, 1))


def goings_on(w):
    w.part = "golf flag"; c = np.array([60.0, FL, 660.0]); w.rod([c, c + UP * 150], 6, 6, 50, W.BLUE, normal=Z); w.plate(c + UP * 132 - X * 25, Z, X, (30, 5, 44), RUBY); w.ring(c + UP * 1, UP, 14, 5, 6, 9, RUBY); w.part = "somebody waiting to putt"; c = np.array([190.0, FL + 2, 650.0]); folk(w, c, W.unit(np.array([-0.8, 0, 0.6])), GOLD, 1.0, W.BLUE, ((0.6, -0.4), (0.6, -0.4)), RUBY); w.rod([c + np.array([-24.0, 74, 22]), c + np.array([-46.0, 8, 44])], 6, 6, 40, W.BLUE, normal=Z)
    w.part = "jaguar on the fourth hole"; c = np.array([-40.0, FL + 2, 740.0]); w.plate(c + UP * 22, UP, X, (32, 32, 92), GOLD); w.plate(c + X * 62 + UP * 34, UP, X, (30, 28, 34), GOLD); w.rod([c - X * 46 + UP * 16, c - X * 82 + UP * 14 + Z * 14, c - X * 104 + UP * 30 + Z * 24], 9, 9, 26, GOLD, normal=UP)
    for q in range(7):
        w.plate(c + np.array([-36.0 + 12 * q, 39, 7 * (-1) ** q]), UP, X, (8, 5, 8), RUBY)
    for e in (-1, 1):
        w.plate(c + X * 60 + UP * 52 + Z * 10 * e, X, UP, (9, 6, 9), GOLD); w.plate(c + np.array([44.0, 6, 20 * e]), UP, X, (12, 11, 34), GOLD)
    w.part = "couple square dancing"
    for x, z, t in ((-190.0, 610.0, 0.4), (-300.0, 640.0, -0.5)):
        c = np.array([x, FL + 2, z]); g = np.array([math.cos(t), 0, math.sin(t)])
        for e, T in ((-1, RUBY), (1, W.BLUE)):
            folk(w, c + g * 34 * e, -g * e, T, 0.92, GOLD, ((0.8, 0.8), (0.4, 0.2)), T)
        w.ring(c - g * 34 + UP * 34, UP, 26, 22, 9, 10, RUBY)
    w.part = "man with a fiddle"; c = np.array([-245.0, FL + 2, 790.0]); w.plate(c + UP * 14, UP, X, (60, 26, 60), RUBY); c = c + UP * 28; folk(w, c, Z, JADE, 0.95, GOLD, ((0.6, 0.4), (0.7, 0.2)), W.BLUE); w.plate(c + np.array([20.0, 98, 30]), Z, W.unit(X + UP * 0.2), (17, 8, 34), GOLD); w.plate(c + np.array([18.0, 104, 38]), Z, W.unit(X * 0.3 + UP), (4, 4, 62), W.BLUE)
    w.part = "table with the plates broken"; c = np.array([400.0, FL, 700.0]); g = W.unit(np.array([0.7, 0, -0.7]))
    for q in range(-2, 3):
        w.plate(c + g * 40 * q + UP * 44, UP, g, (52, 8, 38), GOLD)
    for x in (-84, 84):
        w.plate(c + g * x + UP * 20, g, UP, (46, 8, 40), GOLD)
    w.part = "broken plate"; r = np.random.default_rng(4)
    for q in range(20):
        p = c + g * (-90 + 9.5 * q) + np.array([30 * math.sin(2 * q), 54 if q % 3 == 0 else 6, 42 * math.cos(2.3 * q)]); w.plate(p, W.unit(UP + 0.5 * r.normal(size=3)), W.unit(np.cross(UP, r.normal(size=3))), (13, 5, 19), W.BLUE)
    w.part = "cook running"; c = np.array([520.0, FL + 2, 560.0]); folk(w, c, W.unit(np.array([0.9, 0, -0.3])), W.BLUE, 0.98, GOLD, ((0.8, 1.2), (0.8, 1.2)), W.BLUE); w.ring(c + UP * 150, UP, 14, 30, 13, 9, W.BLUE)
    w.part = "sawmill"; a = 3.60; c = on_(a, FL, 760); f = -on_(a, 0, 1); s = np.cross(f, UP); w.plate(c + UP * 46, UP, s, (70, 10, 240), RUBY); w.ring(c + UP * 74 + f * 4, f, 26, 7, 48, 14, W.BLUE)
    for q in range(16):
        b = math.tau * q / 16; w.plate(c + UP * 74 + f * 4 + (s * math.cos(b) + UP * math.sin(b)) * 58, f, W.unit(s * -math.sin(b + 0.5) + UP * math.cos(b + 0.5)), (9, 6, 18), W.BLUE)
    for x in (-92, 92):
        w.plate(c + UP * 72 + s * x, s, UP, (38, 78, 38), GOLD)
    w.part = "ship at the dock"; a = 4.45; c = on_(a, FL + 10, 770); g = on_(a + 1.57, 0, 1); o = on_(a, 0, 1)
    for q in range(3):
        for x in (-1, 0, 1):
            w.plate(c + UP * (14 + 27 * q) + g * x * (72 + 5 * q), o, g, (25, 64, 69 + 5 * q), RUBY if q < 2 else W.BLUE)
    w.plate(c + UP * 108, o, g, (34, 48, 110), W.BLUE); w.ring(c + UP * 160, UP, 16, 66, 10, 9, GOLD); w.part = "river"
    for i in range(24):
        a = 4.0 + 0.052 * i
        for j in range(3):
            w.plate(on_(a, FL + 2 + 4 * math.sin(i + 2 * j), 640 + 74 * j), UP, on_(a + 1.57, 0, 1), (70, 8, 33 + 3 * j), W.BLUE if (i + j) % 3 else JADE)
    w.part = "pink dolphin"; c = on_(5.15, FL + 34, 700); g = on_(5.15 + 1.57, 0, 1)
    for q in range(6):
        w.plate(c + g * (-50 + 20 * q) + UP * 26 * math.sin(math.pi * q / 5), W.unit(UP - g * (0.7 * math.cos(math.pi * q / 5))), g, ((14, 24, 32, 32, 24, 11)[q], (14, 24, 32, 30, 24, 11)[q], 21), RUBY)
    w.part = "street lamp"; c = np.array([250.0, FL, 560.0]); w.rod([c, c + UP * 190], 9, 9, 48, RUBY, normal=Z); w.plate(c + UP * 206, Z, UP, (28, 28, 28), GOLD); w.part = "macaw on the lamp"; p = c + UP * 238; w.plate(p, Z, UP, (18, 20, 34), RUBY); w.plate(p + UP * 24, Z, UP, (17, 18, 16), RUBY); w.plate(p + UP * 22 + Z * 13, Z, UP, (9, 9, 13), W.BLUE); w.plate(p - UP * 40 - Z * 10, Z, UP, (9, 6, 46), JADE)
    for e in (-1, 1):
        w.plate(p + X * 14 * e - UP * 4, X, UP, (18, 6, 34), GOLD)
    w.part = "ice cream cart"; c = np.array([150.0, FL + 2, 850.0]); w.plate(c + UP * 34, UP, X, (38, 36, 66), W.BLUE); w.ring(c + UP * 12 + Z * 22, Z, 10, 7, 6, 8, RUBY); w.plate(c + UP * 60 + X * 18, Z, UP, (14, 14, 18), GOLD); w.plate(c + UP * 74 + X * 18, Z, UP, (18, 18, 14), RUBY); w.part = "ant eater"; p = c - X * 96; w.plate(p + UP * 34, UP, X, (30, 32, 62), RUBY); w.plate(p + X * 48 + UP * 38, UP, W.unit(X + UP * 0.2), (14, 14, 40), RUBY); w.plate(p + X * 76 + UP * 46, UP, W.unit(X + UP * 0.4), (5, 4, 22), GOLD); w.plate(p - X * 54 + UP * 42, W.unit(Z), W.unit(-X + UP * 0.5), (46, 9, 52), W.BLUE)
    for x in (-20, 20):
        w.plate(p + X * x + UP * 9, Z, UP, (11, 22, 18), RUBY)
    w.part = "motor car that is stuck"; c = np.array([-120.0, FL + 10, 850.0]); g = W.unit(np.array([0.93, 0.18, 0.0])); u = np.cross(Z, g); w.plate(c + u * 22, u, g, (38, 22, 104), JADE); w.plate(c + u * 48 - g * 16, u, g, (36, 28, 48), JADE); w.plate(c + u * 66 - g * 16, u, g, (42, 7, 58), W.BLUE)
    for x in (-34, 34):
        w.ring(c + g * x + u * 8 + Z * 24, Z, 13, 8, 8, 9, GOLD)


def build(w):
    tower(w)
    goings_on(w)
    town(w)
    forest(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "water tower", "rivet", "walk round the tower", "pointed cap", "leg of the tower", "ladder of the tower", "small wooden house", "front door", "metal roof", "white fence", "lawn", "red hydrant", "rubber tree in a row", "leaf of a rubber tree", "cup for the rubber", "fat caterpillar", "trunk of the forest", "leaves of the forest", "low leaves", "pair of eyes in the forest", "liana", "golf flag", "somebody waiting to putt", "jaguar on the fourth hole", "couple square dancing", "man with a fiddle", "table with the plates broken", "broken plate", "cook running", "sawmill", "ship at the dock", "river", "pink dolphin", "street lamp", "macaw on the lamp", "ice cream cart", "ant eater", "motor car that is stuck")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Paddlesteamer", "membrane": "Bamboo", "cytoplasm": ("Tropics", "streams"), "sky": "Soot"}
FLORA = [
    {"species": "Rafflesia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Heliconia", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Tapirus", "element": "Mass", "count": 2},
    {"species": "Caligo", "element": "Time", "count": 2},
    {"species": "Opisthocomus", "element": "Charge", "count": 3},
    {"species": "Theraphosa", "element": "Space", "count": 3},
]
HIVES = []
