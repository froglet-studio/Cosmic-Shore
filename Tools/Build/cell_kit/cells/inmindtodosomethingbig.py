"""A small back garden in Los Angeles, next to the tram lines, after thirty-three years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "inmindtodosomethingbig"
SEED = 5264
NAME = "He Had in Mind to Do Something Big"
DESCRIPTION = "He put tiles on for a living. When he came home he had his tea and then he went out in the garden and did this. He did it for thirty-three years. He bent the iron under the tram rails, because it was a good place to bend iron, and he tied it with wire, and put cement on, and then he pushed things into the cement before it dried. He used plates. He used green bottles, and shells, and a teapot, and seventy-five thousand bits of tile, and one boot. He paid the children a penny for a broken cup, and there got to be a great many broken cups. He had no ladder, because he was on it, it was the towers. When he had finished he gave it to the man next door and he went away and he never came back to look. Then the city said that it was not safe. They tied a cable round the tallest and they got a crane and they pulled. The tower did not move. The crane bent. The core is the middle of it. If you ever dropped a cup in Los Angeles then have a look, it might be in there."
ORIGIN = {
    "maker": "one man, a window cleaner's belt and a bucket",
    "today": "if you are not sure if it is strong then pull it",
    "needs": "tall towers made of nothing but hoops, thin as lace, with rings that get smaller all the way up and spokes and a knob on each top, flying arches between them, a wall round the garden with plates and bottles and shells and hearts pushed into it, a fountain, a ship made of cement, a small man very high up with a bucket and a belt, children with broken cups in a pram, a tram, a crane with a bent arm and a cable tied to the biggest tower, three men from the city with papers, and in the middle a ball with flowers all over it made out of dinner plates",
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


def plates(w):
    r = np.random.default_rng(33); K = list(W.fibonacci(46)); used = []; w.part = "ball of broken plates"
    for i, k in enumerate(K):
        s = W.unit(np.cross(UP, k) + 1e-3 * X); u = np.cross(k, s); T = [(GOLD, W.BLUE, RUBY), (JADE, GOLD, W.BLUE), (RUBY, JADE, GOLD), (W.BLUE, RUBY, JADE)][i % 4]
        for q, (R, m, L) in enumerate(((0, 1, 40), (40, 7, 40), (84, 12, 44), (126, 17, 38))):
            for g in range(m):
                a = math.tau * g / m + 0.3 * q; p = W.unit(k * 500 + (s * math.cos(a) + u * math.sin(a)) * R); t = W.unit(np.cross(k, p - k) + 1e-6 * s) if R else s; T_ = T[0] if q == 0 else T[1] if q == 2 else T[2] if q == 1 else T[0]
                if q == 3 and any(float(p @ b) > math.cos(0.245) for b in K if b is not k):
                    continue
                w.plate(p * (504 + r.uniform(-3, 6)), W.unit(p + 0.05 * r.normal(size=3)), t, (L * 0.94, 17, math.tau * R / m * 0.92 if R else 40), T_)


def lace(w, a, R, H, b, team, two):
    """a tower of hoops: legs that lean in, a hoop every so often, and spokes"""
    c = on_(a, FL, R); m = 10; n = int(H / 62); prof = lambda t: b * (1 - t) ** 0.72 * (1 + 0.10 * math.sin(t * 15)) + 7; w.part = "tower made of hoops"
    top = min(H, math.sqrt(1135 ** 2 - R * R) - FL - 60); n = int(top / 60)
    for j in range(n):
        t = j / n; r = prof(t); y = 30 + top * t; k = max(6, int(math.tau * r / 42))
        for q in range(k):
            g = math.tau * q / k; w.plate(c + UP * y + on_(g, 0, r), on_(g, 0, 1), on_(g + 1.5708, 0, 1), (12, 11, math.tau * r / k * 0.94), team if j % 3 else two)
        t2 = (j + 1) / n; r2 = prof(t2)
        for q in range(0, m, 1 if r > 60 else 2):
            g = math.tau * q / m; A = c + UP * (y + 6) + on_(g, 0, r); B = c + UP * (30 + top * t2 - 6) + on_(g, 0, r2); w.plate((A + B) / 2, on_(g, 0, 1), W.unit(B - A), (9, 9, float(np.linalg.norm(B - A)) * 0.96), W.BLUE)
        if j % 3 == 0 and r > 40:
            for q in range(5):
                g = math.tau * q / 5 + j; w.plate(c + UP * y + on_(g, 0, r * 0.5), UP, on_(g, 0, 1), (9, 9, r * 0.8), GOLD if team != GOLD else JADE)
    w.part = "knob on the top"; q = c + UP * (30 + top + 14); ball(w, q, 19, UP, two, 13, 9)
    return c, top


def towers(w):
    for i, (a, R, H, b, t, u) in enumerate(((0.44, 790, 1200, 118, GOLD, RUBY), (math.pi - 0.40, 800, 1100, 112, JADE, GOLD), (-0.18, 830, 1000, 100, RUBY, JADE), (math.pi + 0.22, 830, 1000, 100, GOLD, JADE), (-0.95, 840, 1150, 115, JADE, RUBY), (-1.72, 840, 1200, 110, GOLD, RUBY), (-2.45, 850, 1050, 105, RUBY, GOLD))):
        lace(w, a, R, H, b, t, u)
    w.part = "flying arch"; L = [0.44, -0.18, -0.95, -1.72, -2.45, math.pi + 0.22 - math.tau, math.pi - 0.40 - math.tau]
    for i in range(6):
        for y in (150, 380):
            for q in range(11):
                f = (q + 0.5) / 11; a = L[i] * (1 - f) + L[i + 1] * f; R = 815; z = y + 74 * math.sin(math.pi * f); sl = 74 * math.pi * math.cos(math.pi * f) / (abs(L[i + 1] - L[i]) * R); w.plate(on_(a, FL + z, R), on_(a, 0, 1), W.unit(on_(a - 1.5708, 0, 1) + UP * sl), (17, 15, abs(L[i + 1] - L[i]) * R / 11 * 0.98), (GOLD, RUBY, JADE)[(q + i) % 3])


def garden(w):
    r = np.random.default_rng(1921); w.part = "garden wall"
    n = 40
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.80:
            continue
        o = -on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); h = 150 + 34 * abs(math.sin(i * math.pi / 4)); c = on_(a, FL, 955); w.part = "garden wall"
        for j in range(2):
            w.plate(c + UP * h * (0.25 + 0.5 * j), o, s, (h * 0.49, 20, math.tau * 955 / n * 0.96), W.BLUE)
        w.part = "things pushed into the wall"; k = i % 4; p = c + o * 17 + UP * h * 0.52
        if k == 0:
            w.ring(p, o, 40, 24, 12, 10, GOLD); w.ring(p, o, 17, 17, 14, 6, RUBY)
        elif k == 1:
            for q in range(4):
                b = p + s * (-48 + 32 * q); w.plate(b - UP * 10, o, UP, (19, 13, 58), JADE); w.plate(b + UP * 32, o, UP, (9, 11, 24), JADE)
        elif k == 2:
            for q in range(7):
                g = math.pi * (q + 0.5) / 7; w.plate(p - UP * 26 + (s * math.cos(g) + UP * math.sin(g)) * 36, o, s * math.cos(g) + UP * math.sin(g), (15, 12, 56), RUBY if q % 2 else GOLD)
        else:
            for e in (-1, 1):
                w.plate(p + s * 15 * e - UP * 5, o, W.unit(UP + s * e * 0.8), (30, 13, 62), RUBY)
    w.part = "garden path"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 103.0 * i, 103.0 * j
            if x * x + z * z < 850 ** 2:
                w.plate(np.array([x, FL - 10, z]), UP, W.unit(X * (-1) ** (i + j) + Z), (68, 17, 68), GOLD if (i * i + j * j) % 9 == 4 else W.BLUE)
    w.part = "ship made of cement"; c = np.array([-330.0, FL + 6, 640.0]); f = W.unit(np.array([0.9, 0, 0.35])); s = np.cross(UP, f)
    for k in range(-4, 5):
        b = 50 * math.sqrt(max(0.05, 1 - (k / 4.7) ** 2)); u = 1.9 * k * k
        for e in (-1, 1):
            w.plate(c + f * 34 * k + s * b * e + UP * (38 + u), W.unit(s * e - UP * 0.25), f, (70, 13, 33), JADE if k % 2 else GOLD)
        w.plate(c + f * 34 * k + UP * (66 + u), UP, f, (2 * b * 0.86, 10, 33), W.BLUE)
    for x, h in ((-60, 190), (40, 230)):
        w.rod([c + f * x + UP * 70, c + f * x + UP * h], 13, 13, 40, RUBY, normal=f)
        for q in range(3):
            w.ring(c + f * x + UP * (h - 24 - 34 * q), UP, 15 + 9 * q, 15, 9, 9, GOLD)


def people(w):
    w.part = "small man very high up"; c = on_(0.44, FL + 560, 790 - 98); o = on_(0.44, 0, 1); man(w, c, o, RUBY, 0.56, GOLD, ((0.3, 0.9), (0.6, 0.0)), JADE); w.ring(c + UP * 62, UP, 34, 22, 10, 9, W.BLUE); s = np.cross(UP, o); w.rod([c + UP * 62 + s * 34, c + UP * 14 + s * 44], 8, 8, 26, W.BLUE, normal=o); w.ring(c + s * 46 - UP * 2, UP, 15, 26, 8, 8, GOLD)
    w.part = "child with a broken cup"
    for i, x in enumerate((60.0, 130.0, 215.0)):
        p = np.array([x, FL + 4, 700.0 + 34 * i]); man(w, p, W.unit(np.array([-0.6, 0, 0.5])), (JADE, RUBY, GOLD)[i], 0.44, GOLD if i != 2 else JADE, ((0.8, 0.2), (0.2, -0.7)), W.BLUE); w.ring(p + np.array([-34.0, 62, 30]), UP, 13, 17, 7, 6, GOLD if i != 2 else RUBY)
    w.part = "pram full of cups"; c = np.array([10.0, FL + 6, 800.0]); f = X
    for q in range(6):
        g = math.pi + math.pi * (q + 0.5) / 6; w.plate(c + UP * 76 + (X * math.cos(g) + UP * math.sin(g)) * 48, X * math.cos(g) + UP * math.sin(g), Z, (27, 10, 62), RUBY)
    for e in (-1, 1):
        for q in (-1, 1):
            w.ring(c + X * 32 * e + Z * 30 * q + UP * 14, Z, 14, 10, 8, 8, JADE)
        w.rod([c + X * 48 + Z * 24 * e + UP * 76, c + X * 94 + Z * 24 * e + UP * 118], 8, 8, 30, JADE, normal=Z)
    r = np.random.default_rng(9)
    for q in range(9):
        w.plate(c + np.array([r.uniform(-36, 36), 84 + 9 * (q % 3), r.uniform(-22, 22)]), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (22, 9, 24), GOLD if q % 2 else W.BLUE)
    w.part = "crane with a bent arm"; c = np.array([330.0, FL + 6, 690.0]); f = W.unit(np.array([0.75, 0, -0.55])); s = np.cross(UP, f)
    for e in (-1, 1):
        for q in range(4):
            w.ring(c + f * (-66 + 44 * q) + s * 46 * e + UP * 20, s, 19, 13, 14, 9, W.BLUE)
        w.plate(c + s * 38 * e + UP * 70, s, f, (66, 12, 150), RUBY)
    w.plate(c + UP * 108, UP, f, (76, 12, 150), RUBY); w.plate(c - f * 40 + UP * 134, f, s, (44, 60, 64), JADE)
    P = [c + f * 50 + UP * 104, c + f * 74 + UP * 210, c + f * 70 + UP * 318, c + f * 20 + UP * 372, c - f * 50 + UP * 350]
    for e in (-1, 1):
        w.rod([p + s * 15 * e for p in P], 12, 14, 36, GOLD, normal=s)
    for i in range(4):
        for q in range(3):
            t = (q + 0.5) / 3; w.plate(P[i] * (1 - t) + P[i + 1] * t, W.unit(np.cross(s, P[i + 1] - P[i])), W.unit(s + 0.6 * (-1) ** q * W.unit(P[i + 1] - P[i])), (9, 9, 34), GOLD)
    w.part = "cable"; w.rod([P[4], P[4] - UP * 60 + f * 60, on_(0.44, FL + 300, 690)], 8, 8, 44, W.BLUE, normal=s)
    w.part = "man from the city with papers"
    for i in range(3):
        p = np.array([560.0 + 58 * i, FL + 4, 560.0 - 74 * i]); man(w, p, W.unit(-p * np.array([1.0, 0, 1.0]) + Z * 500), JADE, 0.60, GOLD, ((0.6, 0.1), (0.6, 0.0)), W.BLUE); w.plate(p + UP * 158, UP, X, (50, 11, 50), RUBY); w.plate(p + W.unit(np.array([-0.5, 0, 0.8])) * 46 + UP * 92, W.unit(np.array([-0.5, 0.7, 0.8])), X, (42, 8, 32), W.BLUE)


def build(w):
    plates(w)
    people(w)
    towers(w)
    garden(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball of broken plates", "tower made of hoops", "knob on the top", "flying arch", "garden wall", "things pushed into the wall", "garden path", "ship made of cement", "small man very high up", "child with a broken cup", "pram full of cups", "crane with a bent arm", "cable", "man from the city with papers")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Trams", "cytoplasm": ("Barrowload", "even"), "sky": "Allpoints"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Peafowl", "element": "Mass", "count": 2},
    {"species": "Gecko", "element": "Time", "count": 4},
    {"species": "Hummingbird", "element": "Charge", "count": 4},
    {"species": "Weaver", "element": "Space", "count": 4},
]
HIVES = []
