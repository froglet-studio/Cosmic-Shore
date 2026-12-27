"""The inside of a pram, lying down, in a park, on the first nice Sunday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "pramview"
SEED = 5389
NAME = "They Cannot Agree Whose Nose It Is"
DESCRIPTION = "You were asleep. Now there is a face where the sky was. It is a very big face, and it is coming closer, and it is making a noise at you that is not a word. This is Auntie. She has come a long way on two buses. She says you have got your father's nose. Somebody else says no, that is his mother's nose. Somebody at the back says all of them have that nose at that age. Nobody asks you. There is a hat, with cherries on it, and they are nearly near enough. Your feet are down at the other end where you left them. The duck on the string goes round one way and then it goes round the other way, and you have a good deal of respect for the duck. The core is Auntie. In a minute she is going to kiss you, and there is nothing you can do."
ORIGIN = {
    "maker": "a whole family, all at once",
    "today": "look at the duck",
    "needs": "an aunt as big as the sky with round glasses and her lips ready and a hat with cherries and a bird on it, the hood of a pram all round with ribs and a frill, a string of beads across the front, a duck and a moon and a star and a fish going round on threads, two small feet sticking up out of a blanket made of squares, two small hands, a rattle, an uncle with a moustache, a grandfather in a cap, a sister pulling a face, a neighbour in curlers, a dog with its chin on the edge, a cat who wants to get in, a knitted bear with one ear, a bottle of milk, trees with the sun behind them, a kite, a balloon, and butterflies",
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

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
def orb(w, c, R, n, T, thick=12, k=1.0):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); size = np.asarray(R, float).max() * 3.1 / math.sqrt(n) * k; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (size, thick, size), T)


def auntie(w):
    N = 470
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); hair = d[2] < 0.22 or (d[1] > 0.52 and abs(d[0]) > 0.16) or d[1] > 0.66
        w.part = "hair of Auntie" if hair else "Auntie"; w.plate(d * 486, d, W.unit(np.cross(d, UP) + 0.01 * X), (57, 13, 57), W.BLUE if hair else GOLD)
    w.part = "curl of Auntie"
    for q in range(11):
        a = -0.35 + (math.pi + 0.7) * q / 10; d = W.unit(np.array([math.cos(a) * 0.95, math.sin(a) * 0.80, 0.34])); w.ring(d * 545, W.unit(d * 0.4 + Z), 56, 26, 17, 13, JADE if q % 2 else W.BLUE); w.ring(d * 545 + Z * 6, W.unit(d * 0.4 + Z), 27, 24, 15, 8, JADE if q % 2 else W.BLUE)
    w.part = "glasses of Auntie"
    for e in (-1, 1):
        d = W.unit(np.array([0.36 * e, 0.17, 0.92])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 548; w.ring(c, d, 122, 24, 24, 28, RUBY); w.part = "eye of Auntie"; w.ring(c - d * 22, d, 66, 12, 34, 16, W.BLUE); w.plate(c - d * 12 + s * -14 * e - u * 8, d, u, (62, 18, 72), JADE); w.plate(c - d * 1 + s * -14 * e - u * 8, d, u, (30, 14, 36), RUBY)
        for q in range(5):
            b = 0.75 + 0.41 * q; w.plate(c - d * 12 + (s * math.cos(b) + u * math.sin(b)) * 92, d, s * math.cos(b) + u * math.sin(b), (10, 14, 30), RUBY)
        w.part = "glasses of Auntie"
    w.plate(np.array([0, 100.0, 552.0]), Z, X, (22, 22, 84), RUBY); w.part = "nose of Auntie"; orb(w, np.array([0, -34.0, 520.0]), np.array([62, 74, 80]), 40, GOLD, 13); w.part = "cheek of Auntie"
    for e in (-1, 1):
        d = W.unit(np.array([0.56 * e, -0.22, 0.80]))
        for k in range(3):
            w.ring(d * (508 - 2 * k), d, 22 + 26 * k, 12, 24, 7 + 6 * k, RUBY)
    w.part = "lips of Auntie"; c = np.array([0, -196.0, 520.0]); d = W.unit(np.array([0, -0.16, 1.0])); u = W.unit(np.cross(d, X))
    for k in range(3):
        for q in range(15):
            a = math.tau * q / 15; R = 30 + 25 * k; o = X * math.cos(a) * 1.18 + u * math.sin(a) * 0.86; w.plate(c + o * R + d * (74 - 9 * k * k), W.unit(d + o * 0.45 * k), W.unit(o), (R * math.tau / 15 * 0.9, 30, 23), RUBY)
    w.part = "earring"
    for e in (-1, 1):
        for q in range(4):
            w.plate(np.array([505.0 * e, -130.0 - 36 * q, 150]), Z, W.unit(X + UP), (19 + 5 * q, 17, 19 + 5 * q), JADE if q % 2 else GOLD)
    w.part = "hat of Auntie"
    for k in range(4):
        R = 330 - 6 * k; n = 34
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; w.plate(np.array([0, 445.0 + 52 * k, -10]) + on_(a, 0, R - (k == 3) * 60), on_(a, 0.1 + (k == 3), 1), UP, (R * math.tau / n - 5, 15, 48), JADE if k != 1 else RUBY)
    w.part = "brim of her hat"
    for k in range(3):
        R = 380 + 58 * k; n = int(R * math.tau / 74)
        for q in range(n):
            a = math.tau * q / n; w.plate(np.array([0, 428.0 - 7 * k * k, -10]) + on_(a, 0, R), on_(a, 1, 0.12 * k), on_(a + 1.57, 0, 1), (54, 14, R * math.tau / n - 5), JADE)
    w.part = "cherry on her hat"
    for x, y in ((-150.0, 520.0), (-84.0, 478.0), (-206.0, 470.0), (-28.0, 530.0)):
        orb(w, np.array([x, y, 385.0]), 38, 24, RUBY, 11); w.plate(np.array([x + 18, y + 62, 385.0]), Z, W.unit(UP + X * 0.5), (7, 7, 58), W.BLUE)
    w.part = "bird on her hat"; c = np.array([170.0, 520.0, 385.0]); w.plate(c, Z, W.unit(X + UP * 0.3), (56, 46, 92), W.BLUE); w.plate(c + np.array([-54.0, 34, 0]), Z, X, (42, 40, 42), W.BLUE); w.plate(c + np.array([-86.0, 32, 0]), Z, X, (12, 12, 30), GOLD); w.plate(c + np.array([82.0, 44, 0]), Z, W.unit(X + UP), (26, 12, 84), RUBY); w.plate(c + np.array([-58.0, 40, 24]), Z, UP, (10, 8, 11), RUBY)


def hood(w):
    """The hood goes over the top and down both sides; the frill is its front edge."""
    w.part = "hood of the pram"
    for k in range(5):
        z = 760.0 - 74 * k; R = 770 + 22 * k; n = 40
        for q in range(n + 1):
            a = -0.42 + (math.pi + 0.84) * q / n; p = np.array([math.cos(a) * R, math.sin(a) * R * 0.92 - 30, z])
            if np.linalg.norm(p) < 1112:
                w.plate(p, np.array([math.cos(a), math.sin(a), 0]), Z, (R * (math.pi + 0.84) / n - 5, 14, 70), W.BLUE if k % 2 else JADE)
    w.part = "rib of the hood"
    for k in (0, 2, 4):
        z = 797.0 - 74 * k; R = 744 + 22 * k
        for q in range(47):
            a = -0.42 + (math.pi + 0.84) * q / 46; p = np.array([math.cos(a) * R, math.sin(a) * R * 0.92 - 30, z]); w.plate(p, np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a) * 0.92, 0]), (17, 20, R * (math.pi + 0.84) / 46 - 3), GOLD)
    w.part = "frill"
    for q in range(74):
        a = -0.42 + (math.pi + 0.84) * q / 73; R = 700 + 15 * (q % 2); w.plate(np.array([math.cos(a) * R, math.sin(a) * R * 0.92 - 30, 792 + 9 * (q % 2)]), W.unit(Z + 0.5 * np.array([-math.sin(a), math.cos(a), 0]) * (-1) ** q), np.array([math.cos(a), math.sin(a), 0]), (33, 7, 58), W.BLUE)
    w.part = "string of beads"
    for q in range(23):
        t = q / 22 * 2 - 1; p = np.array([630.0 * t, -250 - 105 * (1 - t * t), 700 + 60 * (1 - t * t)]); w.plate(p, Z, W.unit(np.array([1, 0.33 * t, 0])), (38, 34, 38), (RUBY, GOLD, JADE, W.BLUE)[q % 4])
    w.part = "side of the pram"
    for e in (-1, 1):
        for i in range(5):
            for j in range(3):
                p = np.array([(735.0 - 26 * j) * e, -390.0 - 76 * j, 400.0 + 88 * i])
                if np.linalg.norm(p) < 1105:
                    w.plate(p, W.unit(X * e - UP * 0.3), Z, (72, 18, 84), RUBY)


def baby(w):
    w.part = "blanket made of squares"
    for i in range(-6, 7):
        for j in range(7):
            x = 92.0 * i; z = 330.0 + 88 * j; y = -640 + 26 * math.cos(0.012 * x * 2) + 34 * math.exp(-((z - 560) / 120) ** 2) * (abs(x) < 240); p = np.array([x, y, z])
            if np.linalg.norm(p) < 1105:
                w.plate(p, UP, Z, (87, 18, 83), (RUBY, W.BLUE, GOLD, JADE, W.BLUE)[(i * 2 + j) % 5]); w.plate(p + UP * 12, UP, W.unit(X + Z), (13, 8, 40), W.BLUE if (i * 2 + j) % 5 in (0, 2, 3) else RUBY)
    w.part = "small foot"
    for e in (-1, 1):
        c = np.array([104.0 * e, -545.0, 610.0]); w.rod([c - UP * 60 - Z * 10, c + UP * 34], 58, 56, 46, GOLD, normal=Z); w.plate(c + UP * 74 + Z * 18, Z, W.unit(UP + X * 0.12 * e), (74, 38, 96), GOLD)
        for q in range(5):
            t = (q - 2) * e; k = 26 - 3.2 * q; w.plate(c + UP * (134 - 5 * q) + X * 17 * t + Z * 24, Z, UP, (15, 24, k), GOLD)
    w.part = "small hand"
    for e in (-1, 1):
        c = np.array([330.0 * e, -470.0, 800.0]); w.rod([c - UP * 90 + X * 40 * e, c - UP * 20], 52, 50, 40, GOLD, normal=Z); w.plate(c + UP * 18, Z, UP, (64, 34, 62), GOLD)
        for q in range(4):
            b = -0.6 + 0.4 * q; g = X * math.sin(b) + UP * math.cos(b); w.plate(c + UP * 30 + g * 46, Z, g, (15, 19, 40), GOLD)
        w.plate(c - X * 44 * e + UP * 14, Z, W.unit(-X * e + UP * 0.8), (17, 19, 40), GOLD)
    w.part = "rattle"; c = np.array([330.0, -380.0, 850.0]); orb(w, c + np.array([20.0, 74, 0]), 46, 30, RUBY, 11); w.plate(c + np.array([2.0, 4, 0]), Z, W.unit(UP + X * 0.2), (15, 15, 88), W.BLUE); w.part = "knitted bear with one ear"; c = np.array([-540.0, -500.0, 620.0]); orb(w, c, np.array([64, 74, 56]), 40, JADE, 12); orb(w, c + UP * 112, np.array([54, 50, 48]), 34, JADE, 12); w.ring(c + np.array([44.0, 164, 0]), Z, 20, 20, 15, 8, JADE)
    for e in (-1, 1):
        w.plate(c + np.array([19.0 * e, 122, 50]), Z, W.unit(X + UP * e), (6, 8, 24), RUBY); w.plate(c + np.array([19.0 * e, 122, 50]), Z, W.unit(X - UP * e), (6, 8, 24), RUBY); w.plate(c + np.array([64.0 * e, 14, 26]), Z, W.unit(X * e + UP * 0.3), (30, 30, 64), JADE)
    w.plate(c + UP * 100 + Z * 52, Z, X, (14, 10, 20), RUBY); w.part = "bottle of milk"; c = np.array([545.0, -520.0, 600.0]); w.ring(c, W.unit(UP + X * 0.3), 42, 124, 12, 12, W.BLUE); w.ring(c + W.unit(UP + X * 0.3) * 78, W.unit(UP + X * 0.3), 34, 24, 15, 10, RUBY); w.plate(c + W.unit(UP + X * 0.3) * 106, Z, W.unit(UP + X * 0.3), (27, 27, 32), GOLD)


def mobile(w):
    o = np.array([0.0, 590.0, 640.0]); w.part = "thread"; hang = ((-330.0, 240.0, "d"), (330.0, 260.0, "m"), (-520.0, 60.0, "s"), (520.0, 50.0, "f"))
    w.plate(o, Z, X, (14, 14, 1060), GOLD)
    for x, y, k in hang:
        top = 575.0; w.plate(np.array([x, (y + top) / 2 + 30, 640]), Z, UP, (4, 4, top - y - 70), W.BLUE); c = np.array([x, y, 640.0])
        if k == "d":
            w.part = "duck on a string"; w.plate(c - UP * 10, Z, X, (62, 48, 120), GOLD); w.plate(c + np.array([46.0, 46, 0]), Z, X, (54, 46, 56), GOLD); w.plate(c + np.array([88.0, 42, 0]), Z, X, (15, 26, 36), RUBY); w.plate(c + np.array([52.0, 54, 26]), Z, UP, (11, 8, 13), RUBY); w.plate(c + np.array([-14.0, -4, 28]), Z, W.unit(X - UP * 0.3), (31, 12, 66), JADE); w.plate(c + np.array([-72.0, 24, 0]), Z, W.unit(UP - X), (24, 26, 44), GOLD)
        elif k == "m":
            w.part = "moon on a string"
            for q in range(13):
                b = 0.9 + 4.5 * q / 12; t = math.sin(math.pi * q / 12); w.plate(c + (X * math.cos(b) + UP * math.sin(b)) * (62 - 8 * t), Z, -X * math.sin(b) + UP * math.cos(b), (12 + 40 * t, 24, 26), W.BLUE)
        elif k == "s":
            w.part = "star on a string"; w.plate(c, Z, UP, (44, 22, 44), RUBY)
            for q in range(5):
                b = math.pi / 2 + math.tau * q / 5; g = X * math.cos(b) + UP * math.sin(b); w.plate(c + g * 40, Z, g, (38, 20, 34), RUBY); w.plate(c + g * 70, Z, g, (17, 18, 27), RUBY)
        else:
            w.part = "fish on a string"
            for q in range(5):
                w.plate(c + X * (24 * q - 48), Z, UP, (22, 24, (34, 62, 70, 52, 26)[q]), JADE if q % 2 else W.BLUE)
            for e in (-1, 1):
                w.plate(c + np.array([84.0, 20 * e, 0]), Z, W.unit(X + UP * 0.8 * e), (20, 14, 48), JADE)
        w.part = "thread"


def relative(w, c, k, hair, name, extra):
    """Somebody leaning over the side: a big round face with its own way of being pleased."""
    f = W.unit(np.array([0, -430.0, 1050.0]) - c); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = name
    for i in range(80):
        v = 1 - 2 * (i + 0.5) / 80; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = s * m * math.cos(a) + u * v + f * m * math.sin(a); w.plate(c + d * 112 * k, d, W.unit(np.cross(d, u) + 0.01 * s), (39 * k, 13, 39 * k), hair if v > 0.5 or (d @ f) < -0.05 else GOLD if hair != GOLD else W.BLUE)
    for e in (-1, 1):
        w.ring(c + (f * 114 + s * 42 * e + u * 22) * k, f, 23 * k, 9, 13 * k, 10, W.BLUE); w.plate(c + (f * 119 + s * 42 * e + u * 18) * k, f, u, (18 * k, 11, 21 * k), RUBY)
    w.plate(c + (f * 126 - u * 10) * k, f, u, (30 * k, 30 * k, 38 * k), GOLD if hair != GOLD else W.BLUE)
    if extra == "moustache":
        for e in (-1, 1):
            for q in range(4):
                w.plate(c + (f * (124 - 4 * q) + s * (14 + 23 * q) * e + u * (-40 + 4.5 * q * q)) * k, f, W.unit(s * e + u * (0.1 + 0.3 * q)), (25 * k, 16, 26 * k), RUBY)
    elif extra == "tongue":
        w.plate(c + (f * 114 - u * 58) * k, f, s, (30 * k, 12, 74 * k), RUBY); w.plate(c + (f * 126 - u * 84) * k, f, u, (34 * k, 11, 46 * k), RUBY)
        for e in (-1, 1):
            for q in range(3):
                w.plate(c + (s * (128 + 34 * q) * e + u * (24 - 30 * q)) * k, f, W.unit(s * e - u * 0.9), (28 * k, 26 * k, 40 * k), RUBY)
    else:
        for q in range(7):
            t = q / 3 - 1; w.plate(c + (f * 114 + s * 48 * t + u * (-62 + 22 * t * t)) * k, f, W.unit(s + u * 0.9 * t), (13 * k, 14, 20 * k), RUBY)
    if extra == "cap":
        for q in range(9):
            b = math.pi * q / 8; w.plate(c + (s * math.cos(b) * 118 + f * math.sin(b) * 128 + u * 66) * k, W.unit(u + s * math.cos(b) + f * math.sin(b)), W.unit(-s * math.sin(b) + f * math.cos(b)), (50 * k, 16, 48 * k), JADE)
        w.plate(c + (f * 162 + u * 58) * k, W.unit(u + f * 0.2), s, (66 * k, 12, 150 * k), JADE)
    if extra == "curlers":
        for q in range(7):
            b = 0.1 + (math.pi - 0.2) * q / 6; w.ring(c + (s * math.cos(b) * 122 + u * (math.sin(b) * 112 + 14)) * k, f, 22 * k, 40, 10, 9, RUBY if q % 2 else JADE)


def others(w):
    relative(w, np.array([-640.0, 90.0, 330.0]), 1.0, RUBY, "uncle with a moustache", "moustache"); relative(w, np.array([650.0, 110.0, 330.0]), 1.0, W.BLUE, "grandfather in a cap", "cap"); relative(w, np.array([-560.0, -250.0, 500.0]), 0.86, RUBY, "sister pulling a face", "tongue"); relative(w, np.array([540.0, 390.0, 200.0]), 0.85, JADE, "neighbour in curlers", "curlers")
    w.part = "dog with its chin on the edge"; c = np.array([600.0, -275.0, 520.0]); f = W.unit(np.array([-0.5, 0.1, 0.85])); s = W.unit(np.cross(UP, f)); w.plate(c, f, UP, (96, 90, 92), RUBY); w.plate(c + f * 80 - UP * 20, UP, f, (52, 46, 90), RUBY); w.plate(c + f * 128 - UP * 4, f, s, (24, 16, 32), W.BLUE); w.plate(c + f * 104 - UP * 48, UP, f, (30, 8, 50), GOLD)
    for e in (-1, 1):
        w.plate(c + s * 62 * e - UP * 8, s, UP, (52, 18, 96), RUBY); w.ring(c + f * 48 + s * 25 * e + UP * 22, f, 14, 8, 8, 8, W.BLUE)
    w.part = "cat who wants to get in"; c = np.array([-330.0, 470.0, 560.0]); f = W.unit(np.array([0.3, -0.5, 1.0])); s = W.unit(np.cross(UP, f)); w.plate(c, f, UP, (84, 70, 72), JADE)
    for e in (-1, 1):
        w.plate(c + s * 26 * e + UP * 52, f, W.unit(UP + s * 0.3 * e), (28, 16, 40), JADE); w.ring(c + f * 38 + s * 19 * e + UP * 9, f, 13, 8, 9, 8, GOLD); w.plate(c + s * 66 * e - UP * 62 + f * 26, f, UP, (28, 28, 60), JADE)
        for q in range(2):
            w.plate(c + f * 42 + s * 56 * e - UP * (10 + 14 * q), f, W.unit(s * e - UP * 0.2 * q), (4, 4, 34), W.BLUE)
    w.plate(c + f * 44 - UP * 13, f, s, (10, 9, 13), RUBY)
    w.part = "tree in the park"
    for a, R, h in ((3.75, 900, 0), (4.35, 940, 60), (5.0, 930, 20), (5.65, 900, 40)):
        c = on_(a, -520.0, R); w.rod([c, c + UP * (420 + h)], 50, 50, 70, GOLD, normal=on_(a, 0, 1)); leafy(w, c + UP * (500 + h), 170, 90, JADE, 1.3)
    w.part = "kite"; c = np.array([-300.0, 760.0, -430.0]); g = W.unit(UP + X * 0.4); s = np.cross(Z, g)
    for q in range(6):
        w.plate(c + g * (50 - 34 * q + 40), Z, s, (31, 9, (50, 120, 150, 110, 70, 30)[q]), RUBY if q % 2 else GOLD)
    for q in range(6):
        w.plate(c - g * (150 + 34 * q) + s * 14 * (-1) ** q, Z, s, (13, 7, 40), RUBY if q % 2 else JADE)
    w.part = "balloon"; c = np.array([390.0, 690.0, -330.0]); orb(w, c, np.array([88, 102, 88]), 56, RUBY, 12); w.plate(c - UP * 190, Z, UP, (5, 5, 160), W.BLUE); w.part = "butterfly"
    for q in range(7):
        a = 0.55 + 0.34 * q; p = np.array([math.cos(a) * 610, 330 * math.sin(a * 1.0) - 60 + 40 * math.sin(3 * q), 660.0])
        for e in (-1, 1):
            w.plate(p + X * 21 * e + UP * 7, W.unit(Z + X * 0.7 * e), W.unit(X * e + UP * 0.7), (27, 5, 38), (RUBY, GOLD)[q % 2]); w.plate(p + X * 15 * e - UP * 15, W.unit(Z + X * 0.7 * e), W.unit(X * e - UP), (18, 5, 25), (RUBY, GOLD)[q % 2])
        w.plate(p, Z, UP, (7, 7, 40), W.BLUE)


def build(w):
    auntie(w)
    hood(w)
    baby(w)
    mobile(w)
    others(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "Auntie", "hair of Auntie", "curl of Auntie", "glasses of Auntie", "eye of Auntie", "nose of Auntie", "cheek of Auntie", "lips of Auntie", "earring", "hat of Auntie", "brim of her hat", "cherry on her hat", "bird on her hat", "hood of the pram", "rib of the hood", "frill", "string of beads", "side of the pram", "blanket made of squares", "small foot", "small hand", "rattle", "knitted bear with one ear", "bottle of milk", "thread", "duck on a string", "moon on a string", "star on a string", "fish on a string", "uncle with a moustache", "grandfather in a cap", "sister pulling a face", "neighbour in curlers", "dog with its chin on the edge", "cat who wants to get in", "tree in the park", "kite", "balloon", "butterfly")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Swings", "membrane": "Mobiles", "cytoplasm": ("Duckling", "rings"), "sky": "Parasol"}
FLORA = [
    {"species": "Daffodil", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.48},
    {"species": "Snowdrop", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Actias", "element": "Mass", "count": 2},
    {"species": "Gallus", "element": "Time", "count": 3},
    {"species": "Cacatua", "element": "Charge", "count": 3},
    {"species": "Betta", "element": "Space", "count": 3},
]
HIVES = []
