"""The inside of a guitar, on a bed, in a house with thin walls."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "guitarinside"
SEED = 5392
NAME = "He Only Knows Three of Them"
DESCRIPTION = "It is a nice dry room, and the light is good, and there is only the one window. The rent is nothing at all. The trouble is upstairs. He got it for his birthday. He knows three chords, and one of those is still coming. He starts at four, when he gets in from school, and he does the first bit, and he stops, and he says a word, and he does the first bit again. The mice have knocked on the ceiling with a broom. The moth has moved to the wardrobe. The spider has learned to feel which string is about to go. There is a plectrum on the floor the size of a door, and he has been looking for that since June, and nobody has said anything, because he is worse without it. The core is him. He has got his tongue out. He is nearly there."
ORIGIN = {
    "maker": "somebody's grandfather, out of one good spruce",
    "today": "that was nearly it",
    "needs": "a boy's face as big as the window with his tongue out at the corner and one eye shut, a round hole with a ring of small coloured tiles, six strings across it with one of them still shaking, a hand with a thumb and four fingers feeling for the place, a wooden room with ribs across the back and sides that go in at the waist, a paper label with a signature, a lost plectrum as big as a door, a mouse in curlers with a broom, a mouse in bed with a pillow over its ears, a baby mouse who likes it and is dancing, a spider in ear muffs, a woodlouse with a suitcase, a beetle asking for quiet, a sixpence, a hairgrip, a burnt match, a dust ball with a face, a coil of old string, a post holding the roof up, notes in the air, some of them bent, and a crack where the light gets in",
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


def boy(w):
    N = 450
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); hair = d[2] < 0.12 or d[1] > 0.66 + 0.10 * math.sin(7 * d[0]); w.part = "hair of the boy" if hair else "boy"; w.plate(d * (500 if hair else 486), d, W.unit(-UP + d * d[1] + 0.25 * X) if hair else W.unit(np.cross(d, UP) + 0.01 * X), (48, 22, 84) if hair else (58, 13, 58), RUBY if hair else GOLD)
    w.part = "eye he is looking with"; d = W.unit(np.array([0.36, 0.14, 0.92])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 512; w.ring(c, d, 108, 28, 26, 22, RUBY); w.ring(c + d * 4, d, 72, 14, 40, 15, W.BLUE); w.plate(c + d * 18 - u * 24, d, u, (60, 18, 64), JADE); w.plate(c + d * 30 - u * 26, d, u, (30, 14, 34), RUBY); w.part = "eye that is shut"; d = W.unit(np.array([-0.36, 0.13, 0.92])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 516
    for q in range(7):
        t = q / 3 - 1; w.plate(c + s * 100 * t + u * (18 - 40 * t * t) + d * 8, d, W.unit(s - u * 0.8 * t), (36, 32, 42), RUBY)
    for q in range(3):
        w.plate(c + s * (100 + 9 * q) * -1 + u * (30 - 30 * q), d, W.unit(s + u * 0.4 * (q - 1)), (12, 18, 44), RUBY)
    w.part = "eyebrow of the boy"
    for e in (-1, 1):
        for q in range(5):
            p = W.unit(np.array([(0.20 + 0.085 * q) * e, 0.40 + 0.05 * math.sin(math.pi * q / 4) + (0.06 if e > 0 else -0.06), 0.86])); w.plate(p * 520, p, W.unit(X + UP * 0.25 * e * (1 - 0.5 * q)), (40, 32, 50), RUBY)
    w.part = "nose of the boy"; orb(w, np.array([0, -40.0, 520.0]), np.array([68, 72, 66]), 40, GOLD, 13)
    w.part = "mouth of the boy"
    for q in range(10):
        t = q / 4.5 - 1; p = W.unit(np.array([0.36 * t, -0.42 + 0.12 * t * t, 0.86])); w.plate(p * 522, p, W.unit(X + UP * 0.6 * t), (36, 34, 46), RUBY)
    w.part = "tongue out at the corner"; p = W.unit(np.array([0.26, -0.48, 0.85]))
    for q in range(3):
        g = W.unit(p + np.array([0.0, -0.085 * q, 0])); w.plate(g * (536 + 8 * q), g, X, (50, 30, 108 - 20 * q), JADE)


def front(w):
    """The table of the guitar seen from behind: a wall with a round hole, its ring, and the strings the other side of it."""
    w.part = "back of the sound board"
    for i in range(-9, 10):
        for j in range(-7, 8):
            x, y = 88.0 * i, 88.0 * j; p = np.array([x, y, 330.0])
            if math.hypot(x, y) > 650 and np.linalg.norm(p) < 1090:
                w.plate(p, Z, UP, (83, 20, 84), W.BLUE if (i * 2 + 5 * j) % 9 else GOLD)
    for k, (R, wide, n) in enumerate(((604, 20, 96), (628, 24, 72), (654, 20, 96))):
        w.part = "ring of small tiles"
        for q in range(n):
            a = math.tau * q / n; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(o * R + Z * (350 + 8 * (k == 1)), Z, o, (R * math.tau / n - 4, 20, wide), (JADE if q % 2 else GOLD) if k != 1 else (RUBY if q % 3 else W.BLUE))
    w.part = "brace"
    for e in (-1, 1):
        for q in range(9):
            w.plate(np.array([(700.0 - 12 * q) * e, -340 + 85.0 * q, 384.0]), X, UP, (62, 26, 82), GOLD)


def strings(w):
    for k in range(6):
        x = (-500.0, -315.0, -150.0, 150.0, 315.0, 500.0)[k]; thick = 7 + 3.2 * k
        for q in range(16):
            y = -620 + 80.0 * q; shake = (30 * math.sin(math.pi * (q + 0.5) / 16)) if k == 4 else 0
            for e in ((-1, 1) if k == 4 else (0,)):
                p = np.array([x + shake * e, y + 10, 585.0]); w.part = "string that is still shaking" if k == 4 else "string"; w.plate(p, Z, W.unit(UP + X * 0.1 * e * math.cos(math.pi * (q + 0.5) / 16)), (thick, thick, 76), GOLD if k > 2 else W.BLUE)
    w.part = "hand feeling for the place"; c = np.array([660.0, -290.0, 610.0])
    for q in range(4):
        y = 110.0 - 84 * q; L = (250, 300, 290, 220)[q]; P = [c + np.array([20.0, y - 20, 0]), c + np.array([-L * 0.5, y + 22, 58]), c + np.array([-L, y - 6, 6])]; w.rod(P, 66, 62, 52, GOLD, normal=Z, taper=lambda t: 1 - 0.22 * t); w.plate(P[2] + np.array([-2.0, 0, 32]), Z, X, (36, 9, 38), W.BLUE)
    for i in range(2):
        for j in range(-2, 3):
            w.plate(c + np.array([62.0 + 74 * i, 78.0 * j - 20, 0]), Z, UP, (70, 64, 74), GOLD)


def body(w):
    """Ribs and sides: the walls come in at the waist, and the back of the guitar is behind you."""
    side = lambda y: 800.0 - 90 * math.exp(-((y - 60) / 170) ** 2)
    w.part = "side of the guitar"
    for e in (-1, 1):
        for j in range(-6, 7):
            y = 92.0 * j
            for k in range(4):
                p = np.array([side(y) * e, y, 430.0 + 112 * k])
                if np.linalg.norm(p) < 1105:
                    n = W.unit(np.array([1.0 * e, (side(y - 20) - side(y + 20)) / 40 * 1.0, 0])); w.plate(p, n, Z, (87, 16, 107), W.BLUE if (j + k) % 4 else JADE)
        w.part = "lining with teeth"
        for j in range(-13, 14):
            y = 43.0 * j; p = np.array([(side(y) - 34) * e, y, 396.0])
            if np.linalg.norm(p) < 1090:
                w.plate(p, Z, UP, (34, 32, 31), GOLD)
        w.part = "side of the guitar"
    w.part = "floor of the guitar"
    for i in range(-7, 8):
        for k in range(5):
            p = np.array([96.0 * i, -640.0 - 0.00006 * (96 * i) ** 2, 420.0 + 100 * k])
            if np.linalg.norm(p) < 1108:
                w.plate(p, UP, Z, (91, 16, 95), W.BLUE if (i + k) % 5 else JADE)
    w.part = "post holding the roof up"
    for q in range(12):
        w.ring(np.array([-560.0, -590.0 + 100 * q, 600.0]), UP, 30, 94, 13, 9, GOLD if q % 4 else RUBY)


def mouse(w, c, f, k, T, name):
    f = W.unit(f); s = np.cross(UP, f); w.part = name; orb(w, c + UP * 60 * k, np.array([44, 58, 44]) * k, 28, T, 11); h = c + UP * 134 * k + f * 14 * k; orb(w, h, np.array([38, 36, 38]) * k, 22, T, 10); w.plate(h + f * 48 * k - UP * 6 * k, UP, f, (22 * k, 20 * k, 36 * k), T); w.plate(h + f * 70 * k - UP * 3 * k, f, UP, (13 * k, 9, 13 * k), RUBY if T != RUBY else GOLD)
    for e in (-1, 1):
        w.ring(h + s * 40 * e * k + UP * 34 * k, W.unit(f + s * 0.3 * e), 21 * k, 10, 20 * k, 9, T); w.plate(h + f * 36 * k + s * 16 * e * k + UP * 12 * k, f, UP, (10 * k, 9, 13 * k), RUBY if T != RUBY else W.BLUE); w.plate(c + s * 20 * e * k + f * 16 * k + UP * 5 * k, UP, f, (20 * k, 12 * k, 44 * k), T)
    w.rod([c - f * 36 * k + UP * 14 * k, c - f * 90 * k + UP * 10 * k, c - f * 120 * k + s * 40 * k + UP * 34 * k], 9 * k, 9 * k, 30 * k, T, normal=UP)
    return h, s


def tenants(w):
    y = -628.0; c = np.array([-300.0, y, 640.0]); h, s = mouse(w, c, np.array([0.6, 0, 0.7]), 1.25, JADE, "mouse in curlers"); w.part = "curler"
    for q in range(5):
        b = 0.4 + 0.58 * q; w.ring(h + s * math.cos(b) * 44 + UP * (46 + 20 * math.sin(b)), s, 13, 26, 8, 7, RUBY)
    w.part = "broom"; w.plate(c + np.array([70.0, 200, 40]), Z, UP, (12, 12, 330), GOLD); w.part = "head of the broom"
    for q in range(7):
        w.plate(c + np.array([70.0 + 14 * (q - 3), 394, 40]), Z, W.unit(UP + X * 0.12 * (q - 3)), (10, 26, 62), RUBY)
    c = np.array([400.0, y, 640.0]); w.part = "small bed"; w.plate(c + UP * 34, UP, X, (150, 26, 280), RUBY); w.plate(c + UP * 74 + X * 146, X, UP, (150, 14, 130), GOLD); w.plate(c + UP * 54 - X * 146, X, UP, (150, 14, 90), GOLD); w.part = "blanket"
    for i in range(3):
        for j in range(2):
            w.plate(c + np.array([-96.0 + 66 * i, 74, 36.0 * (2 * j - 1)]), W.unit(UP + Z * 0.5 * (2 * j - 1)), X, (76, 14, 62), JADE if (i + j) % 2 else W.BLUE)
    w.part = "mouse with a pillow over its ears"; p = c + np.array([92.0, 78, 0]); w.plate(p + UP * 46, UP, Z, (74, 30, 130), W.BLUE); orb(w, p, np.array([38, 34, 36]), 20, GOLD, 10); w.plate(p - X * 42 - UP * 4, UP, X, (17, 16, 24), GOLD); w.part = "baby mouse who likes it"; c = np.array([60.0, y, 760.0]); h, s = mouse(w, c + UP * 28, np.array([-0.3, 0, 1.0]), 0.72, GOLD, "baby mouse who likes it")
    for e in (-1, 1):
        w.plate(c + UP * 82 + s * 48 * e, np.array([0, 0, 1.0]), W.unit(s * e + UP * 1.2), (11, 11, 50), GOLD)
    w.part = "spider in ear muffs"; c = np.array([-430.0, 330.0, 640.0]); w.plate(c + UP * 160, Z, UP, (4, 4, 230), W.BLUE); orb(w, c, np.array([48, 44, 44]), 26, RUBY, 11); orb(w, c - UP * 58, 31, 18, RUBY, 10)
    for e in (-1, 1):
        w.ring(c - UP * 56 + X * 38 * e, X, 21, 18, 14, 9, JADE); w.plate(c - UP * 62 + X * 11 * e + Z * 33, Z, UP, (10, 8, 13), W.BLUE)
        for q in range(4):
            b = 0.8 - 0.5 * q; g = X * math.cos(b) * e + UP * math.sin(b); o = c + g * 46; w.plate(o + g * 36, Z, g, (8, 8, 68), RUBY); w.plate(o + g * 72 - UP * 28 + X * 9 * e, Z, W.unit(UP - X * 0.3 * e), (7, 7, 62), RUBY)
    for q in range(7):
        b = math.pi * q / 6; w.plate(c - UP * 56 + (X * math.cos(b) + UP * math.sin(b)) * 44, Z, -X * math.sin(b) + UP * math.cos(b), (7, 9, 22), JADE)
    w.part = "woodlouse with a suitcase"; c = np.array([-90.0, y + 4, 640.0])
    for q in range(7):
        b = math.pi * (q + 0.5) / 7
        for m in range(4):
            w.plate(c + np.array([28.0 * m - 42, 42 * math.sin(b), 42 * math.cos(b)]), np.array([0, math.sin(b), math.cos(b)]), X, (18, 10, 25), W.BLUE if m % 2 else JADE)
    w.plate(c + np.array([104.0, 27, 0]), Z, X, (46, 20, 62), RUBY); w.ring(c + np.array([104.0, 58, 0]), Z, 13, 7, 7, 8, GOLD); w.part = "beetle asking for quiet"; c = np.array([-640.0, -430.0, 760.0]); w.plate(c, W.unit(X + Z), UP, (84, 48, 110), JADE); w.plate(c + UP * 78, W.unit(X + Z), UP, (54, 42, 38), RUBY); w.plate(c + W.unit(X + Z) * 40 + UP * 50, W.unit(X + Z), UP, (10, 10, 74), RUBY)


def lost(w):
    y = -628.0; w.part = "paper label"
    for i in range(-1, 2):
        w.plate(np.array([84.0 * i + 160, y + 5, 520.0]), UP, X, (120, 6, 82), W.BLUE)
    w.part = "signature"
    for q in range(12):
        w.plate(np.array([76.0 + 15 * q, y + 11, 520.0 + 15 * math.sin(1.7 * q)]), UP, W.unit(X + Z * 1.2 * math.cos(1.7 * q)), (5, 6, 21), RUBY)
    w.part = "lost plectrum"; c = np.array([210.0, y + 34, 790.0]); u = W.unit(np.array([0.2, 0.32, -1.0])); s = W.unit(np.cross(UP, u)); f = np.cross(u, s)
    for k in range(6):
        wide = (40, 92, 142, 178, 186, 150)[k]
        for e in (-1, 0, 1):
            w.plate(c + u * (31 * k - 80) + s * wide / 3 * e, f, u, (wide / 3 - 3, 13, 29), RUBY if (k + e) % 4 else GOLD)
    w.part = "sixpence"; w.ring(np.array([-420.0, y + 9, 800.0]), UP, 44, 11, 40, 14, W.BLUE); w.part = "hairgrip"; c = np.array([-200.0, y + 14, 820.0]); g = W.unit(np.array([1.0, 0, 0.35])); s = np.cross(UP, g)
    for e in (-1, 1):
        w.plate(c + s * 11 * e, UP, g, (9, 11, 150), GOLD)
    w.plate(c + g * 78, UP, s, (9, 11, 30), GOLD); w.part = "match"; g = W.unit(np.array([0.9, 0, -0.5])); c = np.array([440.0, y + 16, 830.0]); w.plate(c, UP, g, (18, 18, 190), W.BLUE); w.plate(c + g * 108, UP, g, (28, 28, 36), RUBY); w.part = "ball of dust with a face"; c = np.array([640.0, y + 60, 560.0]); r = np.random.default_rng(6)
    for i in range(50):
        d = W.unit(r.normal(size=3)); w.plate(c + d * r.uniform(40, 66), d, W.unit(np.cross(d, r.normal(size=3))), (7, 7, 58), W.BLUE)
    for e in (-1, 1):
        w.plate(c + np.array([21.0 * e - 14, 14, 76]), Z, UP, (14, 9, 20), RUBY)
    w.part = "coil of old string"; c = np.array([-660.0, y + 10, 520.0])
    for k in range(4):
        w.ring(c + UP * 15 * k, UP, 66 - 5 * k, 11, 11, 15, GOLD if k % 2 else JADE)
    w.part = "note in the air"
    for q in range(16):
        a = 0.25 + 2.65 * q / 15; p = np.array([math.cos(a) * (560 + 60 * (q % 2)), 330 * math.sin(a) + 150 + 40 * math.sin(2.1 * q), 700.0 + 40 * (q % 3)])
        if np.linalg.norm(p) > 1080:
            continue
        T = (JADE, RUBY, GOLD)[q % 3]; bent = 0.5 * (q % 4 == 1); g = W.unit(UP + X * bent); w.plate(p, Z, W.unit(X + UP * 0.35), (25, 14, 34), T); w.plate(p + X * 14 + g * 42, Z, g, (7, 8, 84), T); w.plate(p + X * 14 + g * 80 + X * 14, Z, W.unit(X - UP * 0.8), (13, 8, 32), T)
    w.part = "crack where the light gets in"
    for q in range(9):
        w.plate(np.array([-330.0 + 74 * q, 655.0, 560.0 + 12 * (-1) ** q]), UP, W.unit(X + Z * 0.3 * (-1) ** q), (15, 9, 76), GOLD)


def build(w):
    boy(w)
    front(w)
    strings(w)
    body(w)
    tenants(w)
    lost(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "boy", "hair of the boy", "eye he is looking with", "eye that is shut", "eyebrow of the boy", "nose of the boy", "mouth of the boy", "tongue out at the corner", "back of the sound board", "ring of small tiles", "brace", "string", "string that is still shaking", "hand feeling for the place", "side of the guitar", "lining with teeth", "floor of the guitar", "post holding the roof up", "mouse in curlers", "curler", "broom", "head of the broom", "small bed", "blanket", "mouse with a pillow over its ears", "baby mouse who likes it", "spider in ear muffs", "woodlouse with a suitcase", "beetle asking for quiet", "paper label", "signature", "lost plectrum", "sixpence", "hairgrip", "match", "ball of dust with a face", "coil of old string", "note in the air", "crack where the light gets in")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Croziers", "membrane": "Musicfestival", "cytoplasm": ("Campfire", "rings"), "sky": "Bedroom"}
FLORA = [
    {"species": "Lemon", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Cedar", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [
    {"species": "Weta", "element": "Mass", "count": 4},
    {"species": "Merops", "element": "Time", "count": 2},
    {"species": "Laphria", "element": "Charge", "count": 2},
    {"species": "Lycosa", "element": "Space", "count": 3},
]
HIVES = []
