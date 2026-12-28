"""A farm yard near Olympia Springs in Kentucky, on the third of March 1876, at about eleven in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "itrainedmeat"
SEED = 5318
NAME = "It Was Either Mutton or It Was Venison"
DESCRIPTION = "The sky was completely clear. She was in the yard making soap. Then something hit the ground next to her with a slap, and then something else did, and it went on for some minutes, over a strip as long as a football pitch and half as wide. It was meat. It was in flakes, mostly about as big as a playing card, and it was fresh, and it was on the grass and it was hanging on the fence. The cat did not ask any questions. The next day two gentlemen came, and each of them picked up a piece and ate it, and they said that it was either mutton or it was venison. After that it was put in jars and sent to people. One man said that it was frog spawn. One man said that there must be a ring of meat round the world, like the ones that Saturn has, and that a bit had come loose. It was the hog farmers who knew. If you have a lot of buzzards together, very high up, and they have all had an enormous dinner, and one of them feels unwell, then all of the rest of them will too. You would not see them from the ground. Nobody much wanted it to be that one. The core is the pot of soap, and it has got a bit in it."
ORIGIN = {
    "maker": "somebody in Kentucky making soap",
    "today": "if the sky is clear then look higher",
    "needs": "a great black iron pot on three legs with its bottom red hot and a fire under it and thick soap in the top and a long wooden paddle, flakes of meat falling everywhere out of the sky, more of them on the ground and hung on the rails of a fence, a woman with an apron holding her hands out, a small boy looking up with his mouth open, a cat eating, a wooden house with a porch and a rocking chair, a barn, two gentlemen in tall hats with a fork each, a row of jars with labels, hogs in a pen, bare trees, hills, a ring round a small planet on a chart, and a wheel of buzzards going round and round at the very top",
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


def pot(w):
    w.part = "iron pot"
    for j in range(16):
        t = -1.42 + 1.90 * (j + 0.5) / 16; R = 480 * math.cos(t); n = max(5, int(math.tau * R / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; d = on_(a, math.sin(t), math.cos(t)); w.plate(d * 478, d, W.unit(UP - d * d[1] + 0.001 * X), (58, 13, 55), GOLD if j < 4 or j == 4 and i % 2 else RUBY if j < 5 or j == 5 and i % 3 else JADE if (2 * i + 3 * j) % 7 and (i, j) not in ((5, 9), (12, 9), (22, 9), (30, 9), (9, 11), (17, 11), (26, 11), (2, 8), (14, 8), (20, 8), (33, 8)) else W.BLUE)
    w.part = "rim of the pot"; w.ring(UP * 236, UP, 468, 40, 46, 54, JADE); w.ring(UP * -60, UP, 508, 22, 14, 60, W.BLUE); w.part = "soap in the pot"
    r = np.random.default_rng(3)
    for i in range(170):
        t = math.sqrt((i + 0.5) / 170); a = 2.399963 * i; q = 420 * t; y = math.sqrt(max(0, 474 ** 2 - q * q)) if q > 300 else 474 - 105 * (q / 300) ** 2; y = min(y, 330 + 60 * math.sin(3 * t + a)); p = on_(a, y, q); L = np.linalg.norm(p); p = p * max(1.0, 474 / L); w.plate(p, W.unit(UP + 0.4 * r.normal(size=3)), W.unit(np.cross(p, X)), (62, 14, 62), W.BLUE)
    w.part = "bubble in the soap"
    for i in range(15):
        a = 2.399963 * i; q = 90 + 22 * i; p = on_(a, 0, q); p[1] = math.sqrt(max(0, 545 ** 2 - q * q)) if q < 430 else 330; w.ring(p, W.unit(p), 19 + 5 * (i % 3), 11, 9, 9, W.BLUE)
    w.part = "bit of meat in the soap"; p = np.array([-90.0, 480, 210.0]); w.plate(p * 1.02, W.unit(p), X, (84, 16, 116), RUBY)
    w.part = "wooden paddle"; g = W.unit(np.array([0.42, 1.0, 0.30])); b = np.array([130.0, 430.0, 250.0])
    for q in range(8):
        w.plate(b + g * (40 + 62 * q), W.unit(np.cross(g, X)), g, (24, 24, 60), GOLD)
    w.part = "leg of the pot"
    for i in range(3):
        a = 0.52 + math.tau / 3 * i; w.rod([on_(a, -330, 372), on_(a, -460, 440), on_(a, FL + 6, 480)], 56, 50, 60, JADE, normal=on_(a, 0, 1))
    w.part = "handle of the pot"
    for e in (-1, 1):
        w.ring(np.array([520.0 * e, 150.0, 0]), Z, 48, 20, 20, 13, W.BLUE)
    w.part = "fire under the pot"
    for i in range(38):
        a = 2.399963 * i; R = 60 + 8.4 * i; h = 60 + 34 * abs(math.sin(1.9 * i)); p = on_(a, FL + 10 + h / 2, R)
        if np.linalg.norm(p + UP * h / 2) > 494:
            w.plate(p, W.unit(on_(a, 0.2, 1)), W.unit(UP + 0.25 * on_(a + 1.57, 0, 1) * math.sin(3 * i)), (26, 11, h), GOLD)
    w.part = "log on the fire"
    for i in range(9):
        a = math.tau * i / 9 + 0.2; w.rod([on_(a, FL + 12, 250), on_(a, FL + 18, 400)], 26, 24, 50, RUBY, normal=UP)


def meat(w):
    r = np.random.default_rng(1876); w.part = "flake of meat coming down"; k = 0
    while k < 190:
        d = W.unit(r.normal(size=3)); p = d * (620 + 460 * r.random() ** 0.8)
        if p[1] < -430 or (p[2] > 480 and abs(p[0]) < 210 and p[1] > -260 and p[1] < 260) or p[2] > 700 and abs(p[0]) < 520:
            continue
        n = W.unit(r.normal(size=3)); t = W.unit(np.cross(n, r.normal(size=3))); L = 30 + 34 * r.random(); w.plate(p, n, t, (L * 0.66, 8, L), RUBY); k += 1
    w.part = "flake on the ground"
    for i in range(80):
        a = 6.283 * r.random(); R = 530 + 320 * r.random(); w.plate(on_(a, FL + 3, R), UP, on_(a + r.random() * 3, 0, 1), (28 + 14 * r.random(), 7, 44), RUBY)


def farm(w):
    r = np.random.default_rng(11); w.part = "yard"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 88.0 * i, 88.0 * j + 44 * (i % 2)
            if x * x + z * z < 880 ** 2:
                w.plate(np.array([x, FL - 14, z]), W.unit(UP + 0.05 * r.normal(size=3)), Z, (85, 16, 85), W.BLUE if (i + 2 * j) % 5 else JADE)
    w.part = "hill"; n = 58
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.76:
            continue
        h = 110 + 90 * abs(math.sin(1.7 * a + 0.5)) + 40 * abs(math.sin(4 * a))
        for j in range(int(h / 66) + 1):
            w.plate(on_(a, FL + 34 + 66 * j, 990), on_(a, 0.3, 1), on_(a + 1.57, 0, 1), (61, 24, math.tau * 990 / n * 0.92), W.BLUE if (i + j) % 6 else JADE)
    w.part = "wooden house"; a = 2.86; c = on_(a, FL, 810); f = -on_(a, 0, 1); s = np.cross(f, UP)
    for y in range(6):
        for x in range(-2, 3):
            if y < 4 and x == 0 or y in (2, 3) and abs(x) == 2:
                continue
            w.plate(c + UP * (20 + 38 * y) + s * 62 * x, f, s, (35, 22, 60), W.BLUE)
    w.part = "window of the house"
    for x in (-2, 2):
        w.plate(c + UP * 115 + s * 62 * x, f, UP, (52, 10, 70), GOLD)
    w.part = "roof of the house"
    for x in range(-2, 3):
        for e in (-1, 1):
            w.plate(c + UP * 286 + s * 68 * x + f * 46 * e, W.unit(UP + f * 0.75 * e), s, (118, 12, 65), GOLD)
    w.part = "porch"
    for x in range(-2, 3):
        w.plate(c + UP * 5 + s * 62 * x + f * 62, UP, f, (58, 10, 92), GOLD)
    for x in (-150, -50, 50, 150):
        w.plate(c + UP * 112 + s * x + f * 100, f, UP, (12, 12, 205), W.BLUE)
    w.part = "rocking chair"; b = c + s * 96 + f * 60 + UP * 14; w.plate(b + UP * 34, UP, f, (44, 7, 44), RUBY); w.plate(b + UP * 70 - f * 24, W.unit(f + UP * 0.25), UP, (44, 7, 72), RUBY)
    for e in (-1, 1):
        w.rod([b + s * 20 * e - f * 38 + UP * 8, b + s * 20 * e, b + s * 20 * e + f * 38 + UP * 8], 6, 7, 26, RUBY, normal=UP); w.plate(b + s * 20 * e + UP * 18, f, UP, (6, 6, 26), RUBY)
    w.part = "barn"; a = 0.10; c = on_(a, FL, 840); f = -on_(a, 0, 1); s = np.cross(f, UP)
    for y in range(5):
        for x in range(-2, 3):
            if y < 3 and abs(x) < 1:
                continue
            w.plate(c + UP * (32 + 58 * y) + s * 58 * x, f, UP, (55, 24, 55), RUBY)
    for q, b in ((0, 176), (1, 112), (2, 50)):
        w.plate(c + UP * (322 + 42 * q), f, s, (40, 24, b), RUBY)
    w.part = "roof of the barn"
    for e in (-1, 1):
        for q in range(2):
            w.plate(c + UP * (418 - 84 * q) + s * e * (40 + 74 * q) + f * -30, W.unit(UP + s * e * (0.9 + 0.2 * q)), f, (104, 12, 116), JADE)
    w.part = "bare tree"
    for a, R in ((2.45, 850), (3.45, 850), (4.2, 860), (5.5, 860), (0.55, 860)):
        b = on_(a, FL, R); s = on_(a + 1.57, 0, 1); w.rod([b, b + UP * 90 + s * 8, b + UP * 170 - s * 4], 30, 28, 46, GOLD, normal=on_(a, 0, 1))
        for q in range(6):
            e = 1 if q % 2 else -1; t = b + UP * (110 + 18 * q); w.rod([t, t + s * 52 * e + UP * 44, t + s * (74 - 6 * q) * e + UP * 104], 12, 11, 36, GOLD, normal=on_(a, 0, 1)); m = t + s * 52 * e + UP * 44; w.rod([m, m + s * 44 * e + UP * 22], 8, 8, 34, GOLD, normal=on_(a, 0, 1))
    w.part = "buzzard"
    for i in range(16):
        a = math.tau * i / 16; R = 300 + 70 * (i % 2); c = on_(a, 860 + 60 * (i % 2), R); g = on_(a + 1.5708, 0, 1); s = W.unit(np.cross(UP, g) + UP * 0.25); u = np.cross(g, s); w.plate(c, u, g, (17, 13, 52), JADE); w.plate(c + g * 34, u, g, (11, 11, 15), RUBY); w.plate(c - g * 38, u, g, (28, 5, 24), JADE)
        for e in (-1, 1):
            w.plate(c + s * 34 * e + u * 6, W.unit(u - s * 0.2 * e), s, (30, 6, 50), JADE); w.plate(c + s * 80 * e + u * 16, W.unit(u - s * 0.25 * e), W.unit(s * e - g * 0.25), (24, 5, 44), W.BLUE)


def everybody(w):
    c = np.array([-160.0, FL + 2, 640.0]); f = W.unit(np.array([0.2, 0, 0.98])); s = np.cross(f, UP); w.part = "woman with an apron"
    for q in range(4):
        w.ring(c + UP * (18 + 34 * q), UP, 54 - 9 * q, 32, 12, 13 - 2 * q, JADE)
    w.plate(c + UP * 62 + f * 50, W.unit(f + UP * 0.25), UP, (56, 7, 104), W.BLUE); w.plate(c + UP * 164, f, UP, (52, 32, 58), JADE); w.plate(c + UP * 212, f, UP, (34, 32, 36), GOLD); w.plate(c + UP * 236 - f * 4, UP, f, (42, 16, 42), RUBY)
    for e in (-1, 1):
        w.rod([c + UP * 184 + s * 30 * e, c + UP * 170 + s * 66 * e + f * 16, c + UP * 206 + s * 98 * e + f * 24], 14, 14, 34, JADE, normal=f); w.plate(c + UP * 220 + s * 106 * e + f * 26, UP, s, (17, 9, 20), GOLD)
    w.part = "small boy looking up"; c = np.array([20.0, FL + 2, 690.0]); folk(w, c, W.unit(np.array([0.1, 0, 1.0])), RUBY, 0.72, GOLD, ((0.3, -0.9), (0.3, -0.9)), W.BLUE); w.plate(c + UP * 104, UP, X, (44, 8, 44), JADE)
    w.part = "cat eating"; c = np.array([140.0, FL + 4, 790.0]); w.plate(c + UP * 20, W.unit(UP + X * 0.3), X, (28, 28, 52), GOLD); w.plate(c + X * 38 + UP * 16, UP, X, (24, 22, 24), GOLD); w.rod([c - X * 26 + UP * 28, c - X * 48 + UP * 56, c - X * 40 + UP * 82], 8, 8, 26, GOLD, normal=Z)
    for e in (-1, 1):
        w.plate(c + X * 36 + UP * 32 + Z * 8 * e, X, UP, (8, 5, 12), GOLD)
    w.part = "fence with some on it"
    for i in range(12):
        a = 1.02 - 0.115 * i; p = on_(a, FL, 850)
        if i < 3:
            continue
        w.plate(p + UP * 50, on_(a, 0, 1), UP, (15, 13, 100), GOLD)
        for y in (34, 72):
            w.plate(p + UP * y + on_(a + 1.57, 0, 1) * 48, on_(a, 0, 1), on_(a + 1.57, 0, 1), (14, 9, 74), GOLD)
        w.plate(p + UP * 88 + on_(a + 1.57, 0, 1) * 44 - on_(a, 0, 1) * 9, on_(a, 0, 1), UP, (28, 6, 34), RUBY)
    w.part = "gentleman with a fork"
    for x, z, d in ((330.0, 640.0, 1), (450.0, 610.0, -1)):
        c = np.array([x, FL + 2, z]); f = W.unit(np.array([0.7 * d, 0, 0.7])); folk(w, c, f, W.BLUE, 1.08, GOLD, ((0.8, 0.9), (0.3, -0.9)), RUBY); w.plate(c + UP * 152, UP, f, (48, 7, 48), RUBY); w.plate(c + UP * 178, UP, f, (30, 42, 30), RUBY); p = c + UP * 146 + f * 54; w.plate(p, f, UP, (6, 6, 44), JADE); w.plate(p + UP * 34, f, UP, (20, 8, 24), RUBY)
    w.part = "jar with a label"
    for i in range(6):
        c = np.array([-420.0 + 48 * i, FL + 44, 790.0 + 9 * i]); w.ring(c + UP * 20, UP, 17, 34, 5, 9, W.BLUE); w.plate(c + UP * 42, UP, X, (36, 9, 36), GOLD); w.plate(c + UP * 18, UP, X, (17, 14, 19), RUBY); w.plate(c + UP * 20 + Z * 23, Z, X, (15, 4, 21), GOLD)
    w.part = "table for the jars"
    for i in range(5):
        w.plate(np.array([-396.0 + 48 * i, FL + 36, 795.0 + 9 * i]), UP, X, (54, 9, 46), RUBY)
    for x, z in ((-410.0, 792.0), (-200.0, 830.0)):
        w.plate(np.array([x, FL + 16, z]), X, UP, (44, 8, 30), RUBY)
    w.part = "hog in a pen"
    for a, R in ((3.38, 690.0), (3.60, 740.0), (3.30, 780.0)):
        c = on_(a, FL + 2, R); g = W.unit(np.array([0.8, 0, 0.6])); s = np.cross(UP, g); w.plate(c + UP * 46, UP, g, (52, 50, 92), GOLD); w.plate(c + UP * 46 + g * 62, UP, g, (38, 38, 30), GOLD); w.plate(c + UP * 42 + g * 83, g, UP, (18, 12, 18), RUBY)
        for x in (-30, 30):
            for e in (-1, 1):
                w.plate(c + g * x + s * 16 * e + UP * 10, s, UP, (12, 12, 19), GOLD)
        for e in (-1, 1):
            w.plate(c + UP * 70 + g * 60 + s * 13 * e, g, UP, (13, 6, 18), RUBY)
    w.part = "chart of a planet with a ring"; a = 2.40; o = -on_(a, 0, 1); s = np.cross(o, UP); c = on_(a, 60, 900)
    for i in range(4):
        for j in range(3):
            w.plate(c + s * 56 * (i - 1.5) + UP * 56 * (j - 1), o, s, (54, 8, 54), W.BLUE)
    for i in range(20):
        t = math.sqrt((i + 0.5) / 20); b = 2.399963 * i; w.plate(c + o * 9 + (s * math.cos(b) + UP * math.sin(b)) * 34 * t, o, UP, (15, 7, 15), GOLD)
    for i in range(22):
        b = math.tau * i / 22; p = s * math.cos(b) * 88 + UP * (math.sin(b) * 17 + math.cos(b) * 26); q = s * -math.sin(b) * 88 + UP * (math.cos(b) * 17 - math.sin(b) * 26)
        if not (math.sin(b) > 0 and abs(math.cos(b)) < 0.45):
            w.plate(c + o * 19 + p, o, W.unit(q), (9, 6, 19), RUBY)


def build(w):
    pot(w)
    everybody(w)
    farm(w)
    meat(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "iron pot", "rim of the pot", "soap in the pot", "bubble in the soap", "bit of meat in the soap", "wooden paddle", "leg of the pot", "handle of the pot", "fire under the pot", "log on the fire", "flake of meat coming down", "flake on the ground", "yard", "hill", "wooden house", "window of the house", "roof of the house", "porch", "rocking chair", "barn", "roof of the barn", "bare tree", "buzzard", "woman with an apron", "small boy looking up", "cat eating", "fence with some on it", "gentleman with a fork", "jar with a label", "table for the jars", "hog in a pen", "chart of a planet with a ring")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Jaws", "membrane": "Fishbones", "cytoplasm": ("Feeding", "streams"), "sky": "Twentytofive"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Raphus", "element": "Mass", "count": 2},
    {"species": "Vulture", "element": "Time", "count": 3},
    {"species": "Skunk", "element": "Charge", "count": 4},
    {"species": "Stethacanthus", "element": "Space", "count": 3},
]
HIVES = []
