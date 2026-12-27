"""The pavement in front of Gammon and Daughters, on a Saturday, at about eleven."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, picture, line

KEY = "waitoutside"
SEED = 5560
NAME = "They Have Been Told to Wait Outside"
DESCRIPTION = "There is a notice on the door with a picture of a dog on it and a line through the picture. So they wait. The core is the ham. It is in the window, on a hook, and it goes round a little when somebody shuts the door. They sit in two rows, the big ones at the back, very straight. Nobody has told them to do this. There are two poodles, one of the long ones, two with spots, and a very big one that belongs to a very small lady. They come at nine and they look at the ham, and at twelve they go home, and they are perfectly happy. At the back, just to the right of the ham, there is one in a collar who sits up even straighter than the others. It has got whiskers. It has practised the face at home. It had to learn to pant. They all know, of course. You would only have to have a nose. But it does like the ham so much, and it always moves up to let people by."
ORIGIN = {
    "maker": "the one beside the ham",
    "today": "who has practised the face at home",
    "needs": "a ham as big as the room with a white cut end, a bone and a net of string, on a hook, two rows of dogs of every sort who sit in collars and look at it, a big one, long ones, a spotted one and a poodle with pompoms, a cat with whiskers in a collar among them, a striped awning with a scalloped edge, strings of sausages in loops, a butcher with a straw hat and a striped apron, tiled walls and a pavement",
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



FL = -690.0
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH.get(ch, "0" * 35)
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e
GROUND = -560.0


def ham(w):
    A = W.unit(np.array([0.30, -0.42, 0.86])); b0 = W.unit(np.cross(A, UP)); b1 = np.cross(A, b0); w.part = "bone"; w.ring(A * 506, A, 40, 30, 22, 9, W.BLUE); w.part = "cut end of the ham"
    for R, n, t in ((94.0, 12, RUBY), (164.0, 18, RUBY), (232.0, 24, RUBY), (296.0, 28, W.BLUE)):
        v = math.asin(R / 490)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (R > 200)) / n; u = b0 * math.cos(a) + b1 * math.sin(a); d = A * math.cos(v) + u * math.sin(v); w.plate(d * 486, d, np.cross(A, u), (62, 14, 2 * math.pi * R / n - 5), t)
    w.part = "string round the ham"
    for q in range(10):
        a = 2 * math.pi * q / 10; u = b0 * math.cos(a) + b1 * math.sin(a); w.rod([(A * math.cos(v) + u * math.sin(v)) * 500 for v in np.linspace(0.78, 2.7, 13)], 13, 12, 74, W.BLUE, normal=A)
    for v in (1.05, 1.5, 1.95):
        w.ring(A * 502 * math.cos(v), A, 502 * math.sin(v), 13, 12, 44, W.BLUE)
    w.part = "ham"
    for m in range(10):
        v = 0.76 + 0.235 * m; R = 482 * math.sin(v); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; u = b0 * math.cos(a) + b1 * math.sin(a); d = A * math.cos(v) + u * math.sin(v); w.plate(d * 476, d, np.cross(A, u), (106, 13, 2 * math.pi * R / n - 6), GOLD)
    w.part = "hook"; w.rod([UP * 510, UP * 570 + X * 30, UP * 640 + X * 20, UP * 690 - X * 20, UP * 650 - X * 60], 24, 24, 56, JADE, normal=Z); w.rod([UP * 706, UP * 800, UP * 900, UP * 990], 18, 18, 90, JADE, normal=Z)


def dog(w, c, k, t, sort):
    """A dog that sits at c (between its feet), k times the usual size, and looks up at the ham."""
    e = 1 if c[0] > 0 else -1; g = W.unit(np.array([-0.0007 * c[0], 0, 0.95])); s = W.unit(np.cross(UP, g)); o = W.BLUE if t != W.BLUE else RUBY; H = 190 * k * (0.72 if sort == "long" else 1.0); h = c + UP * H + g * 22 * k; f = W.unit(g + UP * 0.22); u = np.cross(f, s)
    if u[1] < 0:
        u = -u
    w.part = "collar"; w.ring(h - UP * 50 * k - g * 10 * k, W.unit(UP + g * 0.3), 31 * k, 17 * k, 11, 10, RUBY if t != RUBY else GOLD); w.part = "face of a dog"
    for j in (-1, 1):
        w.plate(h + f * 41 * k + s * 18 * j * k + u * 16 * k, f, u, (13 * k, 9, 14 * k), RUBY if t != RUBY else W.BLUE)
    if sort == "cat":
        w.plate(h + f * 44 * k - u * 4 * k, f, s, (9 * k, 9, 12 * k), RUBY)
        for j in (-1, 1):
            for v in (-1, 0, 1):
                w.plate(h + f * 42 * k + s * 40 * j * k - u * (10 + 9 * v) * k, f, s + u * 0.22 * v * j, (5, 6, 44 * k), W.BLUE)
            w.part = "ear"; w.rod([h + u * 34 * k + s * 26 * j * k, h + u * 68 * k + s * 36 * j * k], 34 * k, 14, 30 * k, t, normal=f, taper=lambda t: 1 - 0.7 * t); w.part = "face of a dog"
        w.plate(h + f * 40 * k - u * 30 * k, f, u, (12 * k, 8, 22 * k), RUBY)
    else:
        w.rod([h + f * 34 * k - u * 8 * k, h + f * 62 * k - u * 10 * k, h + f * (84 if sort != "poodle" else 92) * k - u * 12 * k], 32 * k, 27 * k, 27 * k, o if sort != "big" else t, normal=u); w.plate(h + f * (102 if sort != "poodle" else 110) * k - u * 4 * k, f, s, (15 * k, 13, 18 * k), RUBY if t != RUBY else W.BLUE); w.plate(h + f * 76 * k - u * 40 * k, f + u * 0.4, u, (16 * k, 7, 34 * k), RUBY if t != RUBY else GOLD); w.part = "ear"
        for j in (-1, 1):
            if sort == "poodle":
                orb(w, h + s * 50 * j * k - u * 10 * k, 20 * k, 8, o, 9)
            elif sort in ("long", "spotted"):
                w.rod([h + u * 26 * k + s * 40 * j * k, h - u * 14 * k + s * 58 * j * k, h - u * 62 * k + s * 56 * j * k], 13, 30 * k, 38 * k, o if sort == "spotted" else RUBY if t != RUBY else JADE, normal=s)
            else:
                w.rod([h + u * 36 * k + s * 30 * j * k, h + u * 66 * k + s * 40 * j * k, h + u * 60 * k + s * 58 * j * k], 26 * k, 12, 28 * k, o, normal=f, taper=lambda t: 1 - 0.5 * t)
    w.part = "dog" if sort != "cat" else "cat"; orb(w, h, 39 * k, 16, t, 10)
    if sort == "poodle":
        w.part = "pompom"; orb(w, h + u * 52 * k, 28 * k, 12, o, 10); orb(w, c + UP * 96 * k, 60 * k, 22, o, 12); w.part = "dog"
    for m in range(4):
        y = (0.68 - 0.19 * m) * H; w.ring(c + UP * y - g * (4 + 14 * m) * k, W.unit(UP + g * 0.15), (33, 42, 50, 54)[m] * k, 0.18 * H, 14, 11, t if sort != "spotted" or m % 2 else o)
    for j in (-1, 1):
        w.rod([c + UP * H * 0.52 + g * 40 * k + s * 22 * j * k, c + UP * H * 0.26 + g * 52 * k + s * 22 * j * k, c + UP * 12 * k + g * 54 * k + s * 22 * j * k], 18 * k, 17 * k, 0.24 * H, t, normal=g); w.plate(c + UP * 9 * k + g * 72 * k + s * 22 * j * k, UP, g, (22 * k, 15 * k, 34 * k), o); w.plate(c + UP * 24 * k - g * 6 * k + s * 66 * j * k, UP, g, (22 * k, 42 * k, 74 * k), t)
    w.part = "tail"; w.rod([c + UP * 20 * k - g * 128 * k, c + UP * 34 * k - g * 146 * k + s * 24 * k, c + UP * 74 * k - g * 156 * k + s * 40 * k], 15 * k, 14 * k, 38 * k, t, normal=UP)


def street(w):
    for x, y, z, k, t, sort in ((290.0, -558.0, 640.0, 1.05, RUBY, "long"), (-290.0, -558.0, 640.0, 1.05, W.BLUE, "poodle"), (440.0, -500.0, 440.0, 1.5, GOLD, "big"), (650.0, -500.0, 420.0, 1.4, RUBY, "poodle"), (850.0, -500.0, 330.0, 1.4, W.BLUE, "spotted"), (-440.0, -500.0, 440.0, 1.5, JADE, "cat"), (-650.0, -500.0, 420.0, 1.5, GOLD, "spotted"), (-850.0, -500.0, 330.0, 1.45, RUBY, "big")):
        dog(w, np.array([x, y, z]), k, t, sort)
    w.part = "step of the shop"
    for q in range(15):
        p = np.array([-840.0 + 120 * q, -520.0, 420.0])
        if np.linalg.norm(p) < 1035:
            w.plate(p, UP, X, (170, 28, 114), GOLD if q % 2 else W.BLUE)
    w.part = "stripe of the awning"
    for i in range(-8, 9):
        for m in range(4):
            p = np.array([i * 84.0, 640.0 - 40 * m, 130.0 + 92 * m])
            if np.linalg.norm(p) < 1040:
                w.plate(p, W.unit(np.array([0, 0.92, 0.4])), np.array([0, -40, 92.0]), (79, 14, 95), RUBY if i % 2 else W.BLUE)
        w.part = "scallop of the awning"; p = np.array([i * 84.0, 478.0, 466.0])
        if np.linalg.norm(p) < 1040:
            w.plate(p, Z, UP, (78, 12, 40), RUBY if i % 2 else W.BLUE); w.plate(p - UP * 32, Z, UP, (48, 12, 18), RUBY if i % 2 else W.BLUE)
        w.part = "stripe of the awning"
    w.part = "sausage"
    for v, (x0, x1) in enumerate(((-690.0, -470.0), (-450.0, -250.0), (250.0, 450.0), (470.0, 690.0))):
        P = [np.array([x0 + (x1 - x0) * a, 470.0 - 250 * math.sin(math.pi * a) * (0.8 + 0.2 * (v % 2)), 300.0]) for a in np.linspace(0, 1, 24)]; P = W.resample(np.array(P), 62.0)
        for i in range(len(P) - 1):
            d = P[i + 1] - P[i]; w.rod([P[i] + d * 0.1, P[i] + d * 0.5, P[i] + d * 0.9], 27, 26, 24, RUBY if v % 2 else GOLD, normal=Z); w.plate(P[i], d, Z, (9, 9, 9), W.BLUE)
    w.part = "butcher"; h = np.array([-640.0, 200.0, 330.0]); f = W.unit(np.array([0.5, 0.05, 0.8])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.plate(h + f * 52 + s * 19 * e + UP * 4, f, UP, (12, 9, 14), RUBY)
    w.rod([h + f * 54 + s * k - UP * (20 - 0.012 * k * k) for k in (-26.0, 0.0, 26.0)], 13, 12, 24, RUBY, normal=f); orb(w, h, 48, 20, GOLD, 10); w.part = "straw hat"; w.ring(h + UP * 40, UP, 76, 10, 32, 16, GOLD); w.ring(h + UP * 62, UP, 44, 34, 15, 12, W.BLUE); w.part = "striped apron"
    for m in range(6):
        w.ring(h - UP * (74 + 40 * m), UP, (52, 66, 72, 74, 74, 72)[m], 37, 17, 14, W.BLUE if m % 2 else JADE)
    w.part = "arm of the butcher"
    for e in (-1, 1):
        w.rod([h - UP * 78 + s * 68 * e, h - UP * 130 + s * 104 * e + f * 20, h - UP * 160 + s * 50 * e + f * 84], 30, 28, 46, GOLD, normal=f)
    for e in (-1, 1):
        w.part = "tile of the shop front"
        for q in range(9):
            for m in range(9):
                p = np.array([860.0 * e, GROUND + 60 + 118 * m, 150.0 - 122 * q])
                if np.linalg.norm(p) < 1055:
                    w.plate(p, X, UP, (112, 16, 112), JADE if (q + m) % 2 else W.BLUE)
    w.part = "slab of the pavement"
    for i in range(-5, 6):
        for j in range(12):
            p = np.array([i * 138.0 + 40 * (j % 2), GROUND - 12, 760.0 - 122 * j])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, X, (114, 15, 131), W.BLUE if (i * 2 + j) % 3 else JADE)


def build(w):
    ham(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bone", "cut end of the ham", "string round the ham", "ham", "hook", "collar", "face of a dog", "ear", "dog", "cat", "pompom", "tail", "step of the shop", "stripe of the awning", "scallop of the awning", "sausage", "butcher", "straw hat", "striped apron", "arm of the butcher", "tile of the shop front", "slab of the pavement")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Bunting", "cytoplasm": ("Longago", "clumps"), "sky": "Window"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
