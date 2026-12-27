"""The pan of a very good set of kitchen scales, which has been to more places than most people."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "gnomegravity"
SEED = 5384
NAME = "The Same Gnome Weighs Less in Lima"
DESCRIPTION = "Things do not weigh the same everywhere. The world is a bit fat round the middle, so at the South Pole you are nearer to the inside of it than you are in Lima, and it pulls harder. Everybody who does sums knows this and nobody had seen it. So in 2012 somebody put a garden gnome in a case with a set of scales, and posted him. People took him out, weighed him, wrote it down, had their picture taken with him, and posted him on. He went down a mine. He went up a mountain. At the Pole he came to nearly three grams more than he did in Kenya, and he had not eaten anything. He had been chosen because he does not chip. The core is the gnome. He is not going to say what he weighs."
ORIGIN = {
    "maker": "a gnome, a case and a great many stamps",
    "today": "stand still while the needle settles",
    "needs": "a garden gnome as big as a hill with a pointed hat and a beard down to his boots, a pan and a dial with a needle that will not settle, a case with a hole in the padding the shape of a gnome, a scientist in a big coat with a striped pole and three penguins, a giraffe and an elephant with a red line painted across the ground between them, a llama in a hat, a lift going down a mine with a lamp on it, a mountain with a flag, a bridge with two towers, a girl writing it down, a man taking a photograph, a customs officer with a rubber stamp, a parcel van, an aeroplane going right round, stamps as big as doors, a second gnome who has never been anywhere, a snail, toadstools, brass weights in a row, and an apple coming down",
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


PANTOP = -640.0


def gnome(w):
    """The core is his face. The beard is laid in long locks that go down to the pan; the hat is a cone that bends at the top."""
    N = 430
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.part = "face of the gnome" if d[2] > 0.1 and d[1] > -0.2 else "back of his head"; w.plate(d * 487, d, W.unit(np.cross(d, UP) + 0.01 * X), (62, 13, 62), GOLD if w.part[0] == "f" else W.BLUE)
    w.part = "eye of the gnome"
    for e in (-1, 1):
        d = W.unit(np.array([0.36 * e, 0.20, 0.90])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 516; w.ring(c, d, 58, 22, 24, 15, W.BLUE); w.plate(c + d * 8 + u * 4 + s * 9 * e, d, u, (58, 20, 66), RUBY); w.part = "eyebrow of the gnome"
        for q in range(5):
            w.plate(c + u * (104 - 6 * (q - 2) ** 2) + s * 36 * (q - 2) + d * 8, d, W.unit(s - u * 0.3 * (q - 2)), (40, 26, 44), W.BLUE)
        w.part = "cheek of the gnome"; d = W.unit(np.array([0.52 * e, -0.08, 0.84])); orb(w, d * 505, np.array([66, 62, 60]), 26, RUBY, 12); w.part = "ear of the gnome"; o = np.array([500.0 * e, 60.0, 40.0]); w.ring(o + X * 24 * e, X, 60, 46, 26, 14, GOLD); w.part = "eye of the gnome"
    w.part = "nose of the gnome"; orb(w, np.array([0, 20.0, 540.0]), np.array([92, 84, 88]), 60, GOLD, 14); w.part = "moustache"
    for e in (-1, 1):
        for k in range(3):
            for q in range(6):
                t = q / 5; p = np.array([(26 + 300 * t) * e, -88 - 34 * k + 54 * math.sin(math.pi * t) * -1 + 90 * t * t, 566 - 150 * t * t - 10 * k]); w.plate(p, W.unit(Z + X * 0.7 * t * e), W.unit(X * e + UP * (-0.5 + 1.2 * t)), (31 * (1 - 0.5 * t), 24, 62), W.BLUE)
    w.part = "beard"
    for q in range(-9, 10):
        b = 0.115 * q; R = 535; n = 8 - abs(q) // 3
        for k in range(n):
            t = k / 7; a = math.pi / 2 - b * (1 - 0.42 * t); y = -175 - 62 * k + 26 * abs(q) * 0.6; r = 505 + 30 * math.sin(math.pi * min(1, t * 1.1)) - 46 * t * t + 8 * (q % 2); w.plate(on_(a, y, r), W.unit(on_(a, 0.12 * t, 1)), W.unit(UP + 0.10 * math.sin(1.7 * k + q) * np.cross(UP, on_(a, 0, 1))), (52 * (1 - 0.3 * t), 17, 58), JADE if (q * 2 + k) % 7 == 0 else W.BLUE)
    w.part = "hat of the gnome"
    for k in range(13):
        t = k / 12; R = 408 * (1 - t) ** 0.92 + 14; y = 352 + 55.0 * k; c = np.array([190 * t * t, y, -20 * t]); n = max(4, int(math.tau * R / 74)); lean = W.unit(np.array([0.12 + 0.62 * t, 1, 0]))
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; o = on_(a, 0, 1); w.plate(c + o * R, W.unit(o + UP * 0.6), W.unit(np.cross(UP, o)), (68, 16, math.tau * R / n - 5), RUBY)
    w.part = "brim of the hat"
    for q in range(40):
        a = math.tau * q / 40; w.plate(on_(a, 306, 486), on_(a, 0.8, 1), on_(a + 1.57, 0, 1), (54, 34, 66), GOLD if q % 2 else RUBY)
    w.part = "boot of the gnome"
    for e in (-1, 1):
        orb(w, np.array([150.0 * e, PANTOP + 74, 400.0]), np.array([88, 66, 132]), 64, RUBY, 13, 0.85)


def scales(w):
    w.part = "pan of the scales"
    for k in range(9):
        R = 36 + 74.0 * k; n = max(5, int(R * math.tau / 80))
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; w.plate(on_(a, PANTOP - 10 + 0.00005 * R * R, R), UP, on_(a + 1.57, 0, 1), (70, 13, R * math.tau / n - 5), W.BLUE if k % 4 else JADE)
    w.part = "rim of the pan"
    for q in range(54):
        a = math.tau * q / 54; w.plate(on_(a, PANTOP + 36, 668), on_(a, 0.25, 1), on_(a + 1.57, 0, 1), (30, 26, 72), GOLD)
    w.part = "body of the scales"
    for k in range(3):
        for q in range(38):
            a = math.tau * (q + 0.5 * k) / 38; R = 560 + 34 * k; w.plate(on_(a, PANTOP - 74 - 66 * k, R), on_(a, 0.4, 1), on_(a + 1.57, 0, 1), (62, 18, R * math.tau / 38 - 5), RUBY)
    w.part = "dial"; d = W.unit(np.array([0, 0.10, 1.0])); c = np.array([0.0, PANTOP - 118, 690.0]); u = np.cross(d, X)
    for k in range(4):
        for q in range(max(1, 7 * k)):
            a = math.tau * q / max(1, 7 * k); w.plate(c + (X * math.cos(a) + u * math.sin(a)) * 42 * k, d, u, (39, 13, 39), W.BLUE)
    w.ring(c, d, 158, 34, 17, 26, GOLD); w.part = "mark on the dial"
    for q in range(12):
        a = math.tau * q / 12; o = X * math.cos(a) + u * math.sin(a); w.plate(c + o * 128 + d * 14, d, o, (9, 10, 25), RUBY)
    w.part = "needle that will not settle"
    for q, T in ((1.20, RUBY), (1.38, JADE)):
        o = X * math.cos(q) + u * math.sin(q); w.plate(c + o * 46 + d * (22 + 9 * (T == JADE)), d, o, (13, 9, 112), T)


def ground(w):
    w.part = "ground of all the places"
    for k in range(4):
        R = 740 + 68.0 * k; n = int(R * math.tau / 92)
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; ice = 2.35 < a < 3.35; p = on_(a, -470, R)
            if abs(a - 1.571) > 0.52:
                w.plate(p, UP, on_(a + 1.57, 0, 1), (63, 15, R * math.tau / n - 5), W.BLUE if ice or (q + k) % 4 else JADE if a > 3.4 else GOLD)


def places(w):
    G = -460.0; w.part = "scientist in a big coat"; c = on_(2.62, G, 850); f = W.unit(np.array([0.5, 0, 0.8])); folk(w, c, f, RUBY, 1.15, RUBY, ((0.5, 0.9), (0.4, 0.2)), GOLD); w.part = "striped pole"; p = on_(2.42, G, 860)
    for q in range(8):
        w.plate(p + UP * (16 + 27 * q), Z, UP, (21, 21, 25), RUBY if q % 2 else W.BLUE)
    orb(w, p + UP * 246, 28, 18, W.BLUE, 10); w.part = "penguin at the pole"
    for a, R in ((2.80, 800), (2.92, 880), (2.76, 930)):
        c = on_(a, G, R); f = W.unit(np.array([0.5, 0, 0.7])); s = np.cross(UP, f); w.plate(c + UP * 42, f, UP, (40, 34, 72), RUBY); w.plate(c + UP * 40 + f * 24, f, UP, (28, 10, 58), W.BLUE); w.plate(c + UP * 96, f, UP, (28, 27, 29), RUBY); w.plate(c + UP * 92 + f * 22, UP, f, (9, 8, 18), GOLD)
        for e in (-1, 1):
            w.plate(c + UP * 45 + s * 34 * e, s, W.unit(UP - s * 0.4 * e), (18, 7, 52), RUBY); w.plate(c + s * 11 * e + f * 17 + UP * 4, UP, f, (16, 8, 25), GOLD)
    w.part = "giraffe"; c = on_(0.42, G, 900); g = W.unit(np.array([-0.8, 0, 0.5])); s = np.cross(UP, g); w.plate(c + UP * 150, UP, g, (56, 62, 104), GOLD)
    for q in range(6):
        w.plate(c + g * (58 + 12 * q) + UP * (196 + 42 * q), s, W.unit(UP + g * 0.28), (34 - 2 * q, 28, 41), GOLD if q % 2 else RUBY)
    w.plate(c + g * 158 + UP * 440, UP, W.unit(g - UP * 0.3), (31, 31, 66), GOLD)
    for e in (-1, 1):
        w.plate(c + g * 132 + s * 9 * e + UP * 470, g, UP, (6, 6, 26), RUBY); w.plate(c + g * 122 + s * 27 * e + UP * 452, g, s, (13, 7, 28), GOLD)
        for m in (-1, 1):
            w.plate(c + g * 42 * m + s * 18 * e + UP * 58, g, UP, (14, 14, 116), GOLD)
    w.part = "elephant"; c = on_(0.80, G, 880); g = W.unit(np.array([0.35, 0, 0.9])); s = np.cross(UP, g); orb(w, c + UP * 108, np.array([72, 66, 84]), 54, W.BLUE, 13); orb(w, c + UP * 142 + g * 92, np.array([44, 48, 42]), 30, W.BLUE, 12)
    for e in (-1, 1):
        w.plate(c + g * 78 + s * 68 * e + UP * 142, W.unit(g + s * 0.3 * e), UP, (62, 9, 84), JADE)
        for m in (-1, 1):
            w.plate(c + g * 46 * m + s * 34 * e + UP * 30, g, UP, (31, 31, 62), W.BLUE)
        w.plate(c + g * 142 + s * 25 * e + UP * 104, s, W.unit(g + UP * 0.2), (9, 9, 50), GOLD)
    w.rod([c + g * 134 + UP * 132, c + g * 160 + UP * 78, c + g * 168 + UP * 26, c + g * 196 + UP * 18], 22, 22, 27, W.BLUE, normal=s); w.part = "red line of the equator"
    for q in range(10):
        a = 0.60; w.plate(on_(a, G + 5, 735 + 24.5 * q), UP, on_(a, 0, 1), (22, 9, 23), RUBY)
    w.part = "llama in a hat"; c = on_(1.02, G + 0, 800); c = np.array([590.0, G, 640.0]); g = W.unit(np.array([-0.4, 0, 0.8])); s = np.cross(UP, g); orb(w, c + UP * 74, np.array([38, 34, 56]), 34, JADE, 12); w.rod([c + g * 46 + UP * 92, c + g * 58 + UP * 176], 28, 28, 28, JADE, normal=s); w.plate(c + g * 74 + UP * 184, UP, g, (27, 27, 50), JADE); w.ring(c + g * 60 + UP * 204, UP, 34, 7, 15, 10, RUBY); w.ring(c + g * 60 + UP * 222, UP, 15, 29, 9, 7, GOLD)
    for e in (-1, 1):
        for m in (-1, 1):
            w.plate(c + g * 34 * m + s * 17 * e + UP * 22, g, UP, (13, 13, 44), JADE)
    w.part = "mountain with a flag"; c = on_(3.62, G, 900)
    for j in range(8):
        for i in range(-(7 - j), 8 - j):
            a = 3.62 + 0.056 * i; w.plate(on_(a, G + 28 + 50 * j, 930 - 14 * j), on_(a, 0.2, 1), UP, (50, 13, 46), W.BLUE if j > 4 else JADE)
    w.plate(on_(3.62, G + 440, 830), Z, UP, (8, 8, 74), GOLD); w.plate(on_(3.62, G + 460, 830) + X * 30, Z, X, (30, 7, 52), RUBY); w.part = "bridge with two towers"
    for a in (4.45, 5.05):
        for e in (-1, 1):
            w.rod([on_(a, G, 900 + 30 * e), on_(a, G + 420, 900 + 30 * e)], 24, 24, 58, RUBY, normal=on_(a, 0, 1))
        for y in (160, 280, 400):
            w.plate(on_(a, G + y, 900), UP, on_(a, 0, 1), (22, 18, 50), RUBY)
    for q in range(30):
        a = 4.05 + 1.4 * q / 29; t = (a - 4.75) / 0.30; y = 160 + 250 * min(1, t * t) if abs(t) < 1 else 410 - 330 * (abs(t) - 1) / 1.34; w.plate(on_(a, G + 96, 900), UP, on_(a + 1.57, 0, 1), (70, 13, 40), W.BLUE); w.plate(on_(a, G + y, 900), on_(a, 0, 1), on_(a + 1.57, 0, 1), (9, 9, 42), GOLD); w.plate(on_(a, G + (y + 100) / 2, 900), on_(a, 0, 1), UP, (5, 5, max(6, y - 116)), GOLD)
    w.part = "lift going down a mine"; c = on_(3.12, G, 830)
    for x in (-1, 1):
        w.rod([c + Z * 40 * x, c + Z * 40 * x + UP * 250], 15, 15, 48, GOLD, normal=X)
    w.ring(c + UP * 268, X, 44, 13, 11, 16, RUBY); w.plate(c + UP * 160, Z, UP, (7, 7, 150), W.BLUE); w.plate(c + UP * 70, X, UP, (62, 56, 84), RUBY); w.plate(c + UP * 128 + X * 20, X, Z, (21, 21, 26), GOLD)


def others(w):
    G = -460.0; w.part = "case with a hole the shape of a gnome"; c = np.array([-560.0, -330.0, 690.0]); d = W.unit(np.array([0.45, 0.1, 1.0])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
    for i in range(-2, 3):
        for j in range(-3, 4):
            if abs(i) <= (1 if j < 1 else 0) and -2 <= j <= 2:
                continue
            w.plate(c + s * 42 * i + u * 42 * j, d, u, (39, 26, 39), JADE)
    for i in range(-2, 3):
        for e in (-1, 1):
            w.plate(c + s * 42 * i + u * 153 * e, d, s, (19, 42, 40), GOLD)
    for j in range(-3, 4):
        for e in (-1, 1):
            w.plate(c + s * 111 * e + u * 42 * j, d, u, (19, 42, 40), GOLD)
    w.part = "girl writing it down"; c = np.array([-330.0, PANTOP + 8, 520.0]); folk(w, c, W.unit(np.array([0.5, 0, 0.7])), JADE, 0.85, GOLD, ((0.8, 0.4), (0.7, 0.2)), RUBY); w.plate(c + np.array([28.0, 62, 38]), W.unit(UP + Z * 0.4), X, (42, 6, 32), W.BLUE); w.part = "man taking a photograph"; c = np.array([330.0, PANTOP + 8, 520.0]); f = W.unit(np.array([-0.6, 0, 0.5])); folk(w, c, f, GOLD, 0.95, W.BLUE, ((0.9, 0.8), (0.9, 0.8)), JADE); w.plate(c + f * 46 + UP * 118, f, UP, (44, 25, 30), RUBY); w.part = "customs officer with a rubber stamp"; c = np.array([-700.0, G, 560.0]); f = W.unit(np.array([0.8, 0, 0.5])); folk(w, c, f, W.BLUE, 1.1, RUBY, ((0.8, 0.5), (0.6, 0.0)), GOLD); w.plate(c + f * 58 + UP * 104, UP, f, (26, 36, 26), RUBY)
    w.part = "parcel van"; c = np.array([780.0, G, 330.0]); g = W.unit(np.array([-0.35, 0, 0.9])); s = np.cross(UP, g)
    for i in range(3):
        for e in (-1, 1):
            for j in range(2):
                w.plate(c - g * 44 * i + s * 44 * e + UP * (44 + 46 * j), s, g, (41, 11, 41), RUBY)
        w.plate(c - g * 44 * i + UP * 122, UP, g, (98, 12, 41), RUBY)
    w.plate(c + g * 54 + UP * 50, g, UP, (88, 50, 54), RUBY); w.plate(c + g * 46 + UP * 101, W.unit(g + UP * 0.4), UP, (76, 10, 38), W.BLUE)
    for m in (-88, 40):
        for e in (-1, 1):
            w.ring(c + g * m + s * 62 * e + UP * 14, s, 21, 14, 10, 9, GOLD)
    w.part = "aeroplane"; c = np.array([-430.0, 620.0, 560.0]); g = W.unit(np.array([0.9, 0.22, 0.3])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for q in range(6):
        w.ring(c + g * (62 - 42 * q), g, (18, 30, 32, 30, 24, 15)[q], 38, 11, 8, W.BLUE if q % 2 else RUBY)
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + s * (48 + 34 * q) * e - g * (8 + 15 * q), u, s, (52 - 8 * q, 10, 32), JADE)
        w.plate(c - g * 142 + s * 32 * e, u, s, (29, 8, 48), JADE)
    w.plate(c - g * 144 + u * 34, s, W.unit(u - g * 0.4), (34, 8, 58), RUBY); w.part = "line he left behind"
    for q in range(56):
        a = 2.35 + 5.6 * q / 56; p = on_(a, 560 + 130 * math.sin(a * 2 + 0.4), 780)
        if np.linalg.norm(p - c) > 230:
            w.plate(p, on_(a, 0, 1), on_(a + 1.57, 0.33 * math.cos(2 * a + 0.4), 1), (8, 8, 42), GOLD)
    w.part = "stamp as big as a door"
    for q in range(8):
        a = (0.50, 0.68, 0.86, 1.04, 2.10, 2.28, 2.46, 2.64)[q]; y = 170 + 90 * math.sin(2.2 * q); d = -on_(a, 0, 1); d = W.unit(Z * 0.8 + X * (-0.3 if a < 1.5 else 0.3)); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = on_(a, y, 850); T = (RUBY, JADE, GOLD)[q % 3]; w.plate(c, d, u, (84, 8, 108), W.BLUE); w.plate(c + d * 9, d, u, (62, 8, 84), T); w.plate(c + d * 18 - u * 13, d, s, (13 + 9 * (q % 3), 7, 46), W.BLUE); w.plate(c + d * 18 + u * 16, d, u, (24, 7, 26 + 6 * (q % 2)), W.BLUE)
        for m in range(4):
            for e in (-1, 1):
                w.plate(c + s * 47 * e + u * (27 * m - 40), d, u, (7, 8, 12), W.BLUE)
    w.part = "gnome who has never been anywhere"; c = np.array([470.0, PANTOP + 4, 400.0]); f = W.unit(np.array([-0.2, 0, 1.0])); orb(w, c + UP * 34, np.array([36, 36, 34]), 26, JADE, 11); orb(w, c + UP * 84, 25, 18, GOLD, 10); w.plate(c + UP * 66 + f * 26, f, UP, (31, 10, 42), W.BLUE)
    for q in range(5):
        w.ring(c + UP * (106 + 17 * q), UP, 25 - 5 * q, 16, 8, max(4, 8 - q), RUBY)
    w.part = "toadstool"
    for x, z, k in ((-450.0, 380.0, 1.2), (-510.0, 300.0, 0.8), (540.0, 250.0, 1.0)):
        c = np.array([x, PANTOP + 6, z]); w.ring(c + UP * 30 * k, UP, 13 * k, 58 * k, 10, 6, W.BLUE); w.ring(c + UP * 62 * k, UP, 42 * k, 11, 26 * k, 12, RUBY); w.ring(c + UP * 80 * k, UP, 21 * k, 11, 26 * k, 8, RUBY); w.plate(c + UP * 91 * k, UP, X, (20 * k, 10, 20 * k), W.BLUE)
    w.part = "brass weight"
    for q in range(6):
        a = 1.05 + 0.0 * q; c = np.array([250.0 - 62 * q * (1 - 0.03 * q), PANTOP + 4, 600.0]); R = 27 - 3.2 * q; w.plate(c + UP * R, UP, X, (1.6 * R, 2 * R, 1.6 * R), GOLD); w.plate(c + UP * (2 * R + 9), UP, X, (R * 0.7, 15, R * 0.7), GOLD)
    w.part = "apple coming down"; c = np.array([400.0, 380.0, 620.0]); orb(w, c, 44, 30, RUBY, 12); w.plate(c + UP * 54, Z, W.unit(UP + X * 0.3), (7, 7, 30), GOLD); w.plate(c + UP * 58 + X * 24, W.unit(Z + UP), X, (17, 6, 32), JADE)
    for q in range(3):
        w.plate(c + np.array([-26.0 + 26 * q, 88 + 14 * (q % 2), 0]), Z, UP, (6, 6, 42), W.BLUE)
    w.part = "snail on the pan"; c = np.array([90.0, PANTOP + 8, 640.0]); w.plate(c + UP * 6, UP, X, (17, 13, 74), JADE); w.ring(c + UP * 33 - X * 6, Z, 20, 21, 14, 9, GOLD); w.plate(c + X * 38 + UP * 25, Z, W.unit(UP + X * 0.3), (12, 12, 30), JADE)


def build(w):
    gnome(w)
    scales(w)
    ground(w)
    places(w)
    others(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face of the gnome", "back of his head", "eye of the gnome", "eyebrow of the gnome", "cheek of the gnome", "ear of the gnome", "nose of the gnome", "moustache", "beard", "hat of the gnome", "brim of the hat", "boot of the gnome", "pan of the scales", "rim of the pan", "body of the scales", "dial", "mark on the dial", "needle that will not settle", "ground of all the places", "scientist in a big coat", "striped pole", "penguin at the pole", "giraffe", "elephant", "red line of the equator", "llama in a hat", "mountain with a flag", "bridge with two towers", "lift going down a mine", "case with a hole the shape of a gnome", "girl writing it down", "man taking a photograph", "customs officer with a rubber stamp", "parcel van", "aeroplane", "line he left behind", "stamp as big as a door", "gnome who has never been anywhere", "toadstool", "brass weight", "apple coming down", "snail on the pan")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Caps", "membrane": "Toadstools", "cytoplasm": ("Toadwood", "clumps"), "sky": "Winterroom"}
FLORA = [
    {"species": "GreatCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "SpiralAloe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Llama", "element": "Mass", "count": 2},
    {"species": "Helix", "element": "Time", "count": 2},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Polliwog", "element": "Space", "count": 4},
]
HIVES = []
