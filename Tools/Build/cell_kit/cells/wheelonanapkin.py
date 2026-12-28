"""A fair in Chicago, in the summer of 1893, on the first day that it went round."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "wheelonanapkin"
SEED = 5352
NAME = "They Hardly Changed It After the Napkin"
DESCRIPTION = "Paris had built a tower for theirs, and the people in Chicago wanted something that would make everybody forget it. They got a great many drawings of towers. A man who built bridges was having his dinner, and he drew a wheel on the napkin. They told him that it would fall down, and that it would blow away, and that nobody would get in. It had thirty six cars, and sixty people could stand in every one, and there was a band in one of them on the first day, and a counter for lunch in some of the others. It went round twice for fifty cents. Then there was a storm, and he took his wife and a man from the newspaper up to the top of it, to show them, and it hardly moved. More than a million people had been up by the end. The core is the middle of it, and it has kept the napkin."
ORIGIN = {
    "maker": "a man who built bridges, at dinner",
    "today": "draw it before the pudding comes",
    "needs": "a very big wheel with cars as large as railway carriages hanging all round it, people at the windows of every one, a band in the lowest, spokes with lamps on them, two iron towers that hold it up, a napkin with the wheel drawn on it, a queue with fifty cents each, a ticket hut, the man who drew it holding his hat, a man from the newspaper, a little model of a tower that nobody is looking at, balloons, a popcorn cart, a boy with a hoop, a dog who has got the hoop, a steam engine that turns it all, and flags",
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
GROUND = -915.0
RIM = 790.0


def napkin(w):
    w.part = "napkin"; f = W.unit(Z + UP * 0.12); u = W.unit(UP - f * f[1])
    for i in range(-4, 5):
        for j in range(-4, 5):
            x, y = 62.0 * i, 62.0 * j; r2 = x * x + y * y; z = max(math.sqrt(max(0, 486 ** 2 - r2)), 330) + 8; w.plate(X * x + u * y + f * z, W.unit(f * z + (X * x + u * y) * 0.7), u, (57, 6, 57), RUBY if max(abs(i), abs(j)) == 4 and (i + j) % 2 else W.BLUE)

    def on(x, y):
        return X * x + u * y + f * (math.sqrt(486 ** 2 - x * x - y * y) + 20)
    w.part = "drawing of the wheel"
    for R, n in ((165, 34), (128, 26)):
        for q in range(n):
            a = math.tau * q / n; w.plate(on(R * math.cos(a), 18 + R * math.sin(a)), W.unit(on(R * math.cos(a), R * math.sin(a))), -X * math.sin(a) + u * math.cos(a), (8, 6, math.tau * R / n * 0.8), GOLD)
    for q in range(12):
        a = math.tau * q / 12; g = X * math.cos(a) + u * math.sin(a)
        for r in (42, 84):
            w.plate(on(r * math.cos(a), 18 + r * math.sin(a)), f, g, (6, 5, 32), GOLD)
        w.plate(on(196 * math.cos(a), 18 + 196 * math.sin(a)), W.unit(on(196 * math.cos(a), 196 * math.sin(a))), u, (22, 6, 20), RUBY)
    for e in (-1, 1):
        for k in range(5):
            w.plate(on(e * (12 + 22 * k), -2 - 44 * k), W.unit(on(e * 60, -100)), W.unit(X * e * 0.45 - u), (9, 6, 38), JADE)
    w.part = "gravy on the napkin"; w.plate(on(-196, -196), W.unit(on(-196, -196)), u, (44, 6, 38), GOLD); w.plate(on(-160, -214), W.unit(on(-160, -214)), u, (16, 6, 16), GOLD)


def hub(w):
    w.part = "middle of the wheel"
    for e in (-1, 1):
        for R, y in ((478, 105), (452, 175)):
            w.ring(Z * y * e, Z, R + 8, 38, 26, 56, JADE if y == 105 else W.BLUE)
        for q in range(36):
            a = math.tau * (q + 0.5) / 36; w.plate(np.array([math.cos(a) * 500, math.sin(a) * 500, 150 * e]), on_(0, 0, 1) * 0 + np.array([math.cos(a), math.sin(a), 0.2 * e]), Z, (22, 12, 22), GOLD)


def wheel(w):
    n = 24
    for e in (-1, 1):
        w.part = "rim of the wheel"; w.ring(Z * 120 * e, Z, RIM, 22, 26, 96, JADE); w.ring(Z * 120 * e, Z, RIM - 74, 16, 18, 90, GOLD)
        for q in range(96):
            a = math.tau * (q + 0.5) / 96; s = 0.62 if q % 2 else -0.62; g = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-g[1], g[0], 0]); w.plate(g * (RIM - 37) + Z * 120 * e, Z, W.unit(g + t * s), (8, 8, 58), W.BLUE)
        for q in range(n):
            a = math.tau * q / n; g = np.array([math.cos(a), math.sin(a), 0]); w.part = "spoke"; w.rod([g * 520 + Z * 120 * e, g * 610 + Z * 120 * e, g * (RIM - 88) + Z * 120 * e], 9, 9, 60, W.BLUE, normal=Z); w.part = "lamp"
            for k in range(3):
                w.plate(g * (560 + 56 * k) + Z * (134 * e), Z * e, g, (17, 9, 17), GOLD)
    w.part = "bar across the wheel"
    for q in range(n * 2):
        a = math.tau * (q + 0.5) / (n * 2); w.plate(np.array([math.cos(a), math.sin(a), 0]) * (RIM - 74), np.array([math.cos(a), math.sin(a), 0]), Z, (12, 12, 200), RUBY)


def cars(w):
    n = 24
    for q in range(n):
        a = math.tau * q / n + math.pi / 2; c = np.array([math.cos(a), math.sin(a), 0]) * (RIM + 40) - UP * 22; low = q == n // 2; w.part = "car"
        w.plate(c + UP * 34, UP, Z, (112, 9, 222), RUBY); w.plate(c - UP * 42, UP, Z, (100, 9, 212), RUBY)
        for e in (-1, 1):
            w.plate(c + Z * 104 * e - UP * 27, Z, X, (22, 8, 98), W.BLUE); w.plate(c + X * 48 * e - UP * 27, X, Z, (22, 8, 200), W.BLUE)
            for k in range(-2, 3):
                w.plate(c + Z * 104 * e + X * 22 * k + UP * 9, Z, UP, (5, 7, 42), W.BLUE)
            for k in range(-2, 3):
                w.plate(c + X * 48 * e + Z * 42 * k + UP * 9, X, UP, (6, 7, 42), W.BLUE)
        w.part = "band in the lowest car" if low else "person at a window"
        for k in range(4):
            T = (GOLD, JADE, W.BLUE, RUBY)[(q + k) % 4]; p = c + X * (22 * k - 33) + Z * 88; w.plate(p + UP * 9, Z, UP, (13, 11, 13), GOLD); w.plate(p - UP * 9, Z, UP, (18, 12, 20), T)
            if low:
                w.ring(p + Z * 34 - UP * 2, W.unit(Z + UP * 0.2), 9, 24, 6, 8, GOLD)


def towers(w):
    w.part = "iron tower"
    for e in (-1, 1):
        for s in (-1, 1):
            top = np.array([26.0 * s, -10, 265 * e]); top = top * (500 / np.linalg.norm(top)) if np.linalg.norm(top) < 500 else top
            f = np.array([330.0 * s, GROUND, 330 * e]); h = np.array([40.0 * s, -420, 292 * e]) if e < 0 else np.array([300.0 * s, -420, 300 * e]); w.rod([h, (h + f) / 2, f], 24, 24, 74, W.BLUE, normal=Z)
        for k in range(5) if e < 0 else (1, 4):
            y = -500 - 78 * k; t = (y + 420) / (GROUND + 420); x = (300 + 30 * t) if e > 0 else (40 + 290 * t); w.plate(np.array([0, y, (300 + 30 * t) * e]), Z, X, (13, 11, 2 * x), JADE)


def fair(w):
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 72.0 * i, 72.0 * j
            if math.hypot(x, z) < 690:
                w.part = "ground"; w.plate(np.array([x, GROUND - 10, z]), UP, X, (68, 12, 68), W.BLUE if (i * i + j) % 7 else GOLD)
    y = GROUND; w.part = "somebody in the queue"
    for q in range(9):
        c = np.array([500.0 - 62 * q, y, 430 + 40 * math.sin(q)]); folk(w, c, W.unit(np.array([1.0, 0, 0.35])), (RUBY, JADE, GOLD)[q % 3], 0.85, GOLD, ((0.8, 0.0), (0.1, -0.2)), W.BLUE); w.plate(c + np.array([44.0, 78, 22]), X, UP, (11, 5, 11), GOLD)
    w.part = "ticket hut"; c = np.array([590.0, y, 330.0]); w.plate(c + UP * 34, Z, X, (68, 60, 78), RUBY); w.plate(c + UP * 118, UP, X, (96, 9, 104), JADE); w.plate(c + UP * 84 + Z * 18, Z, UP, (15, 13, 15), GOLD); w.plate(c + UP * 62 + Z * 18, Z, UP, (26, 14, 22), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 90 + X * 36 * e, X, UP, (56, 8, 46), W.BLUE)
    w.part = "man who drew it"; c = np.array([-80.0, y, 600.0]); folk(w, c, W.unit(np.array([0.15, 0, -1.0])), JADE, 1.05, GOLD, ((0.6, 1.0), (0.2, -0.1)), W.BLUE); w.plate(c + np.array([62.0, 172, -10]), UP, X, (30, 7, 36), RUBY); w.plate(c + np.array([62.0, 186, -10]), UP, X, (20, 20, 22), RUBY)
    w.part = "man from the newspaper"; c = np.array([60.0, y, 620.0]); folk(w, c, W.unit(np.array([-0.5, 0, -0.8])), RUBY, 1.0, GOLD, ((0.8, 0.2), (0.8, 0.3)), W.BLUE); w.plate(c + np.array([-34.0, 92, -36]), W.unit(UP + Z * 0.5), X, (38, 5, 30), W.BLUE)
    w.part = "little model of a tower"; c = np.array([320.0, y, 590.0]); w.plate(c + UP * 12, UP, X, (92, 24, 92), GOLD)
    for k in range(6):
        h, r = 28 + 34 * k, 36 * (1 - k / 6) ** 1.5 + 5
        for q in range(4):
            a = math.pi / 4 + math.pi / 2 * q; w.plate(c + on_(a, h + 17, r), on_(a, 0, 1), UP, (9, 9, 36), JADE)
        if k in (1, 3):
            w.plate(c + UP * h, UP, X, (2.1 * r, 6, 2.1 * r), JADE)
    w.part = "popcorn cart"; c = np.array([-400.0, y, 500.0]); w.plate(c + UP * 52, UP, X, (62, 40, 104), RUBY); w.plate(c + UP * 142, UP, X, (78, 9, 122), GOLD)
    for e in (-1, 1):
        w.ring(c + X * 34 * e + UP * 24 + Z * 36, Z, 24, 13, 7, 12, GOLD); w.plate(c + X * 50 * e + UP * 104, Z, UP, (7, 7, 66), GOLD)
    for q in range(14):
        w.plate(c + np.array([13.0 * (q % 6) - 33, 80 + 15 * (q // 6), 8 * (q % 3)]), W.unit(np.array([q % 3 - 1, 1, 0.5])), X, (12, 11, 12), W.BLUE)
    folk(w, c - Z * 58, Z, W.BLUE, 0.95, GOLD, ((0.7, 0.4), (0.7, 0.4)), JADE); w.part = "boy with a hoop"; c = np.array([-250.0, y, 590.0]); folk(w, c, -X, GOLD, 0.65, GOLD, ((0.9, 0.1), (0.2, 0.6)), RUBY); w.part = "hoop"; w.ring(c + np.array([-112.0, 38, 0]), W.unit(Z + X * 0.3), 36, 13, 7, 16, JADE)
    w.part = "dog who has got the hoop"; d = c + np.array([-190.0, 0, 14]); w.plate(d + UP * 28, UP, X, (22, 20, 54), RUBY); w.plate(d + UP * 46 + X * 34, UP, X, (19, 20, 30), RUBY); w.plate(d + UP * 48 - X * 36, Z, W.unit(UP - X * 0.7), (7, 7, 30), RUBY)
    for e in (-1, 1):
        w.plate(d + X * 18 * e + UP * 9, Z, UP, (9, 16, 18), RUBY)
    w.part = "steam engine"; c = np.array([-560.0, y, 250.0]); w.ring(c + UP * 60 - X * 40, X, 40, 42, 10, 14, JADE); w.ring(c + UP * 60 + X * 4, X, 40, 42, 10, 14, JADE); w.ring(c + UP * 66 + X * 62 + Z * 30, Z, 56, 16, 14, 18, RUBY)
    for k in range(3):
        w.ring(c + UP * (116 + 30 * k) - X * 44, UP, 15, 27, 7, 9, GOLD); w.ring(c + UP * (220 + 44 * k) - X * (50 + 18 * k), UP, 20 + 9 * k, 15, 13, 9, W.BLUE)
    w.part = "balloon"
    for q, (x, h, z) in enumerate(((180, 300, 640), (215, 340, 620), (150, 345, 625), (188, 385, 610))):
        p = np.array([x, y + h * 0.75, z], float)
        for i in range(12):
            v = 1 - 2 * (i + 0.5) / 12; s = math.sqrt(1 - v * v); a = 2.399963 * i; g = np.array([s * math.cos(a), v * 1.15, s * math.sin(a)]); w.plate(p + g * 20, W.unit(g), W.unit(np.cross(g, UP) + 0.01 * X), (18, 6, 18), (RUBY, GOLD, JADE, W.BLUE)[q])
        w.rod([p - UP * 26, (p + np.array([190.0, y + 60, 640])) / 2, np.array([190.0, y + 78, 640])], 3, 3, 50, W.BLUE, normal=Z)
    folk(w, np.array([172.0, y, 640.0]), Z, GOLD, 0.7, GOLD, ((0.4, 0.6), (0.1, -0.2)), JADE); w.part = "flag"
    for q in range(14):
        a = math.tau * q / 14 + 0.12
        if 1.15 < a < 2.0:
            continue
        b = on_(a, GROUND, 650); w.rod([b, b + UP * 90, b + UP * 175], 8, 8, 60, W.BLUE, normal=on_(a, 0, 1)); w.plate(b + UP * 150 + on_(a + 1.57, 0, 34), on_(a, 0, 1), on_(a + 1.57, 0, 1), (42, 5, 60), (RUBY, JADE, GOLD)[q % 3])


def build(w):
    napkin(w)
    hub(w)
    wheel(w)
    cars(w)
    towers(w)
    fair(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "napkin", "drawing of the wheel", "gravy on the napkin", "middle of the wheel", "rim of the wheel", "spoke", "lamp", "bar across the wheel", "car", "person at a window", "band in the lowest car", "iron tower", "ground", "somebody in the queue", "ticket hut", "man who drew it", "man from the newspaper", "little model of a tower", "popcorn cart", "boy with a hoop", "hoop", "dog who has got the hoop", "steam engine", "balloon", "flag")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balconyscene", "membrane": "Bigdipper", "cytoplasm": ("Balloon", "rays"), "sky": "Switchback"}
FLORA = [
    {"species": "Magnolia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Equus", "element": "Mass", "count": 2},
    {"species": "Meleagris", "element": "Time", "count": 2},
    {"species": "Phoenicopterus", "element": "Charge", "count": 3},
    {"species": "Hydrochoerus", "element": "Space", "count": 2},
]
HIVES = []
