"""A front room in Rockport, in Massachusetts, in 1924, that is made of the news."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "readthewalls"
SEED = 5232
NAME = "You Can Still Read the Walls If You Have Time"
DESCRIPTION = "He was a person who designed machines for making paper clips, and he wanted a summer house. He had the wood for the floor and the roof. For the walls he thought that he would try newspapers, just to see. He put them on flat, a hundred and more thick, with paste made out of flour and water and apple peel, and varnish on the outside, and he was going to put proper boards over it later on. It did not leak. So he left it. He had a lot of newspapers left over, so he rolled them up very tight, like sticks, and he cut them with a knife, and he made a chair. Then he made a table and a lamp. He made a desk out of the ones about a man who flew over the sea by himself. He made a clock with a paper from the capital of every state. He made a bookcase, and a cot, and some curtains, and he covered the piano. The neighbours used to leave him theirs on the step. The fireplace is bricks. He did think about that. It is a hundred years old now and the varnish has gone brown, and on the walls the top layer is peeling, so you can read a bit of the one underneath, and it is a Tuesday, and somebody has lost a dog. The core is all the ones that he has not used yet, with a string round them."
ORIGIN = {
    "maker": "a man who wanted to see if it would work",
    "today": "if you have finished with that then he will have it",
    "needs": "a small room with walls made of flat sheets of newspaper one on top of the other, all columns and headlines and small square pictures, with the corners peeling, a ball of rolled up papers in the middle as big as a house, tied up with string, chairs and a table and a desk made out of paper sticks laid side by side, a tall clock made out of them too, a lamp, a piano, curtains made of beads that are rolled out of the colour pages, a brick fireplace with a real fire in it, and a bucket next to it, a man on his knees with a paste brush, a wife who is trying to find Tuesday, and a dog",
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


def bundle(w):
    """rolls of paper, end on and side on, packed into a ball"""
    w.part = "rolled up paper"; r = np.random.default_rng(5); ax = [W.unit(v) for v in (np.array([1.0, 0.25, 0.1]), np.array([0.2, 1.0, 0.1]), np.array([0.15, -0.1, 1.0]))]
    for i, d in enumerate(W.fibonacci(420)):
        k = int(np.argmax([abs(float(d @ a)) for a in ax])); a = ax[(k + 1) % 3]; t = (GOLD, GOLD, RUBY, GOLD, JADE)[i % 5]
        if abs(float(d @ ax[2])) > 0.80:
            m = 6; R = 27
            for q in range(m):
                g = math.tau * q / m; e1 = W.unit(np.cross(d, UP + X * 0.1)); e2 = np.cross(d, e1); o = e1 * math.cos(g) + e2 * math.sin(g); w.plate(d * 512 + o * R, o, d, (26, 9, 50), t)
        else:
            v = W.unit(a - d * float(a @ d)); s = np.cross(d, v)
            for e in (-1, 1):
                w.plate(d * 510 + s * 15 * e, W.unit(d + s * e * 0.9), v, (34, 12, 84), t)
    w.part = "string"
    for n in (W.unit(np.array([1.0, 0.1, 0.0])), W.unit(np.array([0.05, 1.0, 0.0]))):
        w.ring(np.zeros(3), n, 556, 24, 18, 78, RUBY)
    w.part = "bow in the string"
    c = Z * 574 + X * -30
    for e in (-1, 1):
        w.ring(c + X * 58 * e + UP * 24, W.unit(Z + X * 0.2 * e), 46, 20, 14, 12, RUBY); w.rod([c, c + X * 40 * e - UP * 70, c + X * 86 * e - UP * 130], 18, 14, 46, RUBY, normal=Z)
    w.plate(c, Z, UP, (36, 30, 36), RUBY)


def news(w):
    n = 17; r = np.random.default_rng(12)
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.76:
            continue
        o = on_(a, 0, 1); s = np.cross(UP, o); W2 = math.tau * 870 / n
        for j in range(4):
            y = FL + 170 + 330 * j
            if y > 520:
                continue
            fire = abs(k - 12) < 1 and j == 0
            if fire or (k == 10 and j < 2):
                continue
            tilt = r.uniform(-0.05, 0.05); u = W.unit(UP + s * tilt); v = np.cross(u, o); c = on_(a, y, 872); w.part = "sheet of newspaper"
            for i in range(-1, 2):
                for q in range(-1, 2):
                    w.plate(c + v * W2 / 3.1 * i + u * 108 * q, o, u, (W2 / 3.1 * 0.98, 10, 106), W.BLUE)
            p = c - o * 14; w.part = "headline"
            for i in range(5):
                w.plate(p + u * 134 + v * (-92 + 46 * i + r.uniform(-6, 6)), o, v, (24, 7, 26 + 12 * r.random()), RUBY if (k + j) % 3 == 0 else GOLD)
            w.part = "column of small print"; pic = int(r.integers(0, 3))
            for q in range(3):
                x = -84 + 84 * q
                for i in range(9):
                    if q == pic and i < 4:
                        continue
                    L = 66 if i % 4 != 3 else 34; w.plate(p + u * (100 - 27 * i) + v * (x + (66 - L) / 2), o, v, (7, 6, L), JADE)
            w.part = "square picture"; w.plate(p + u * 60 + v * (-84 + 84 * pic), o, u, (68, 7, 92), GOLD if (k + j) % 3 == 0 else RUBY)
            if (k * 3 + j) % 4 == 1:
                w.part = "corner that is peeling"; q = c + v * W2 * 0.40 + u * 130 - o * 62; w.plate(q, W.unit(o + v * 0.9 + u * 0.7), W.unit(u - v), (62, 8, 62), W.BLUE)
    w.part = "roof board"
    for k in range(40):
        a = math.tau * (k + 0.5) / 40
        if math.sin(a) > 0.80:
            continue
        for j in range(4):
            t = (j + 0.5) / 4; w.plate(on_(a, 560 + 270 * t, 880 - 560 * t), W.unit(on_(a, 0, 0.45) + UP), W.unit(on_(a, 270, -560)), (math.tau * (880 - 560 * t) / 40 * 0.94, 16, 148), W.BLUE)
    w.part = "floor board"
    for i in range(-8, 9):
        x = 98.0 * i; half = math.sqrt(max(0, 840 ** 2 - x * x)); m = max(1, int(2 * half / 210))
        for j in range(m):
            w.plate(np.array([x, FL - 14, -half + 2 * half * (j + 0.5) / m]), UP, Z, (92, 18, 2 * half / m * 0.96), W.BLUE)


def slab(w, c, a, b, n, k, t, t2):
    """paper sticks laid side by side: a is along them, b is across"""
    L = float(np.linalg.norm(a)); B = float(np.linalg.norm(b))
    for i in range(k):
        w.plate(c + b * ((i + 0.5) / k - 0.5), n, a / L, (B / k * 0.86, B / k * 0.7, L), t if i % 3 else t2)


def furniture(w):
    for x, z, g in ((420.0, 650.0, 2.5), (-430.0, 640.0, 0.6)):
        w.part = "chair made of paper sticks"; c = np.array([x, FL, z]); f = on_(g, 0, 1); s = np.cross(UP, f); slab(w, c + UP * 100, f * 130, s * 150, UP, 7, GOLD, RUBY); slab(w, c + UP * 210 - f * 72, UP * 200, s * 150, W.unit(f + UP * 0.15), 7, GOLD, RUBY)
        for e in (-1, 1):
            slab(w, c + UP * 48 + s * 84 * e, UP * 92, f * 130, s, 6, GOLD, RUBY); slab(w, c + UP * 168 + s * 86 * e, f * 130, UP * 46, s, 2, RUBY, GOLD)
    w.part = "desk made of one man's flight"
    c = np.array([-700.0, FL, 260.0]); f = W.unit(np.array([1.0, 0, 0.1])); s = np.cross(UP, f); slab(w, c + UP * 190, s * 260, f * 130, UP, 6, JADE, GOLD); slab(w, c + UP * 92 - f * 50, UP * 170, s * 250, f, 11, JADE, GOLD); slab(w, c + UP * 262 - f * 52, UP * 110, s * 250, f, 11, JADE, GOLD)
    w.part = "tall clock made of newspapers"
    a = 0.02; c = on_(a, 0, 790); o = -on_(a, 0, 1); s = np.cross(UP, o); slab(w, np.array([c[0], FL + 215, c[2]]), UP * 410, s * 150, o, 8, JADE, W.BLUE); w.ring(np.array([c[0], FL + 510, c[2]]), o, 78, 34, 24, 16, GOLD); q = np.array([c[0], FL + 510, c[2]]); w.plate(q + UP * 22 + o * 10, o, UP, (11, 10, 54), RUBY); w.plate(q + s * 16 + o * 10, o, s, (11, 10, 34), RUBY)
    w.part = "piano that is only covered"
    c = np.array([-760.0, FL, -160.0]); f = W.unit(np.array([1.0, 0, 0.25])); s = np.cross(UP, f); slab(w, c + UP * 150, UP * 290, s * 330, f, 13, RUBY, GOLD); slab(w, c + UP * 150 + f * 70, s * 330, f * 90, UP, 4, RUBY, GOLD)
    for i in range(14):
        w.plate(c + UP * 176 + f * 92 + s * (-150 + 23 * i), UP, f, (20, 10, 52), W.BLUE if i % 3 else JADE)
    w.part = "lamp"
    c = np.array([640.0, FL, 400.0]); slab(w, c + UP * 150, UP * 300, X * 40, Z, 3, GOLD, RUBY); w.plate(c + UP * 8, UP, X, (120, 16, 120), GOLD)
    for i in range(10):
        g = math.tau * i / 10; w.plate(c + UP * 350 + on_(g, 0, 66), W.unit(on_(g, 0.4, 1)), W.unit(UP - on_(g, 0, 0.4)), (40, 9, 104), JADE if i % 2 else W.BLUE)
    w.part = "fireplace made of bricks"
    a = math.tau * 12.5 / 17; o = -on_(a, 0, 1); s = np.cross(UP, o); b = on_(a, 0, 830)
    for j in range(7):
        for i in range(-3, 4):
            if abs(i) < 2 and j < 4:
                continue
            w.plate(np.array([b[0], FL + 32 + 52 * j, b[2]]) + s * (54 * i + 27 * (j % 2)), o, s, (46, 66, 50), RUBY)
    for i in range(7):
        w.plate(np.array([b[0], FL + 60 + 14 * (i % 3), b[2]]) + s * (-60 + 20 * i), o, W.unit(UP + s * 0.3 * (-1) ** i), (24, 14, 88), GOLD)
    w.part = "curtain of paper beads"
    a = math.tau * 10.5 / 17; o = -on_(a, 0, 1); s = np.cross(UP, o); b = on_(a, 0, 850)
    for i in range(9):
        for j in range(13):
            if (i * 5 + j * 3) % 7:
                w.plate(np.array([b[0], -90 - 44 * j, b[2]]) + s * (-120 + 30 * i), o, UP, (15, 15, 35), (RUBY, GOLD, JADE)[(i + j) % 3])


def household(w):
    w.part = "man with a paste brush"
    c = np.array([110.0, FL, 760.0]); f = W.unit(np.array([0.8, 0, -0.5])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([c + s * 26 * e + UP * 22, c + s * 26 * e + UP * 22 - f * 96], 34, 34, 46, JADE, normal=UP); w.rod([c + s * 26 * e + UP * 28, c + s * 26 * e + UP * 96], 36, 36, 34, JADE, normal=f); w.rod([c + f * 66 + UP * 176 + s * 46 * e, c + f * 112 + UP * 110 + s * 44 * e, c + f * 150 + UP * 62 + s * 26 * e], 22, 22, 36, RUBY, normal=s)
    for j in range(3):
        w.plate(c + f * (6 + 26 * j) + UP * (118 + 28 * j), W.unit(f * 0.7 - UP * 0.5), W.unit(UP + f * 0.8), (86, 46, 36), RUBY)
    ball(w, c + f * 96 + UP * 218, 34, UP, GOLD, 19, 11); w.plate(c + f * 172 + UP * 40, s, W.unit(f - UP * 0.6), (18, 18, 54), GOLD)
    w.part = "wife who is looking for Tuesday"
    p, f, u, s = man(w, np.array([-240.0, FL, 700.0]), W.unit(np.array([0.3, 0, 0.8])), RUBY, 0.80, GOLD, ((0.8, 0.2), (0.8, 0.2)), RUBY); w.ring(p(0, 60, 0), u, 66, 100, 13, 12, RUBY)
    for i in (-1, 1):
        w.plate(p(124, 262, 40 * i), W.unit(-f + s * 0.25 * i + u * 0.3), u, (76, 7, 104), W.BLUE)
        for j in range(5):
            w.plate(p(134, 296 - 15 * j, 40 * i), W.unit(f), s, (6, 6, 54), JADE)
    w.part = "dog on the sports page"
    c = np.array([560.0, FL, 160.0]); w.plate(c + UP * 8, UP, X, (190, 8, 150), W.BLUE); w.plate(c + UP * 38, UP, X, (62, 48, 110), GOLD); ball(w, c + np.array([-76.0, 46, 20]), 27, UP, GOLD, 17, 10)
    for e in (-1, 1):
        w.plate(c + np.array([-80.0, 46, 20 + 30.0 * e]), Z, UP, (20, 9, 42), RUBY)
    w.rod([c + np.array([56.0, 40, 0]), c + np.array([92.0, 30, 30]), c + np.array([96.0, 24, 76])], 12, 12, 34, GOLD, normal=UP)
    w.part = "bucket next to the fire"
    a = math.tau * 11.6 / 17; c = on_(a, FL + 40, 740)
    for i in range(9):
        g = math.tau * i / 9; w.plate(c + on_(g, 0, 40), on_(g, 0, 1), W.unit(UP + on_(g, 0, 0.18)), (27, 9, 74), JADE)


def build(w):
    bundle(w)
    news(w)
    furniture(w)
    household(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rolled up paper", "string", "bow in the string", "sheet of newspaper", "headline", "column of small print", "square picture", "corner that is peeling", "roof board", "floor board", "chair made of paper sticks", "desk made of one man\'s flight", "tall clock made of newspapers", "piano that is only covered", "lamp", "fireplace made of bricks", "curtain of paper beads", "man with a paste brush", "wife who is looking for Tuesday", "dog on the sports page", "bucket next to the fire")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Circuit", "cytoplasm": ("Splinter", "layers"), "sky": "Seaside"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "WhipSpider", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Rootvole", "element": "Space", "count": 4},
]
HIVES = []
