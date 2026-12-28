"""The front hall at Marchbanks, between the two staircases, on a Thursday in the winter."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "onlyarug"
SEED = 5515
NAME = "It Is Only a Rug"
DESCRIPTION = "He came in out of the rain. That was thirty years ago, and there was a fire, and he lay down in front of it, and he was very flat because he was very tired. The core is the tiger. The Colonel came down in the morning and said good heavens, I had forgotten that one. So he stayed. He keeps very still, and he keeps his mouth a bit open, because they expect it. It is a very nice house. There are kippers. They go down to the kitchen on the silver dish, and some of them do not get there, and the cook thinks that it is the vicar. The dog knows. The dog has always known, and she sleeps on him, because he is warm, and nobody has ever asked why a rug is warm. On Thursdays he has to be beaten. He goes out on the line, and he thinks about something else. The Colonel tells everybody how he shot him. It gets better every year. The tiger looks forward to it."
ORIGIN = {
    "maker": "the moth",
    "today": "who has her own reasons for thinking that he is not a rug",
    "needs": "a very big tiger's head with stripes, round ears, whiskers, a wide nose, an open mouth with teeth and eyes that look to one side, his flat body on the floor behind him with four paws, two staircases with steps and banisters that go up and away on both sides, portraits in frames that go up the wall, a dog asleep, a silver dish of kippers, a tall clock, the head of a stag on the wall, a butler with a carpet beater, and a floor in squares",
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
def tiger(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "eye that looks to one side"
    for e in (-1, 1):
        p = f(156.0 * e, 96.0, 524); g = W.unit(p + Z * 260); w.ring(p + g * 20 + X * 30 - UP * 6, g, 15, 18, 28, 9, RUBY); w.ring(p + g * 5, g, 56, 20, 40, 16, JADE); w.rod([p + g * 18 + np.array([x, 60.0 - 0.006 * (x + 12 * e) ** 2 + 0.16 * x * e, 0]) for x in (-86.0, -30.0, 30.0, 86.0)], 26, 22, 54, RUBY, normal=g)
    w.part = "nose of the tiger"
    for m in range(4):
        y = -34.0 - 25 * m; w.plate(f(0, y, 612), W.unit(Z + UP * 0.2), X, (24, 24, 142 - 34 * m), RUBY)
    w.part = "tooth"
    for e in (-1, 1):
        w.rod([f(e * 104, -216.0, 594), f(e * 106, -262.0, 604), f(e * 100, -304.0, 598)], 34, 30, 34, W.BLUE, normal=Z, taper=lambda t: 1 - 0.72 * t); w.rod([f(e * 84, -386.0, 580), f(e * 86, -346.0, 590), f(e * 84, -318.0, 592)], 28, 26, 28, W.BLUE, normal=Z, taper=lambda t: 1 - 0.7 * t)
    for q in range(6):
        w.plate(f(-55.0 + 22 * q, -224.0, 596), Z, UP, (17, 18, 26), W.BLUE)
    w.part = "tongue"
    for m in range(3):
        w.plate(f(0, -330.0 - 22 * m, 566 + 16 * m), W.unit(UP + Z * 0.7), X, (32, 13, 128 - 26 * m), GOLD)
    w.part = "whisker"
    for e in (-1, 1):
        for m in range(4):
            a = f(e * 176, -118.0 - 24 * m, 576); w.rod([a, a + np.array([e * 110.0, 20.0 - 16 * m, 24]), a + np.array([e * 230.0, 14.0 - 36 * m, 10])], 7, 7, 58, W.BLUE, normal=Z)
    w.part = "muzzle"
    for e in (-1, 1):
        c = np.array([92.0 * e, -138.0, 470.0])
        for i in range(74):
            v = 1 - 2 * (i + 0.5) / 74; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); p = c + d * np.array([116, 88, 112])
            if d[2] > -0.35 and np.linalg.norm(p) > 508:
                w.plate(p, W.unit(d), W.unit(np.cross(d, UP) + 0.01 * X), (35, 15, 36), W.BLUE)
    w.part = "lower jaw"
    for q in range(13):
        a = 0.35 + 2.44 * q / 12; p = np.array([math.cos(a) * 176, -392.0, 390 + math.sin(a) * 172]); w.plate(p, W.unit(np.array([math.cos(a), -0.5, math.sin(a)])), np.array([-math.sin(a), 0, math.cos(a)]), (62, 24, 42), W.BLUE)
    w.part = "stripe of the tiger"
    for e in (-1, 1):
        for m in range(5):
            y = 236.0 + 46 * m; w.rod([f(e * (26 + 0.0 * m), y - 24, 512), f(e * (86 + 8 * m), y + 4, 512), f(e * (150 - 6 * m), y + 2, 510)], 25, 22, 44, RUBY, normal=Z, taper=lambda t: 1 - 0.7 * t)
        for m in range(6):
            b = 0.34 - 0.17 * m; P = [np.array([e * math.sin(a) * math.cos(b), math.sin(b) - 0.07 * (1.7 - a), math.cos(a) * math.cos(b)]) for a in np.linspace(1.6, 0.52, 7)]; w.rod([W.unit(p) * 512 for p in P], 33, 22, 62, RUBY, normal=X * e, taper=lambda t: 1 - 0.75 * t)
    w.part = "ear of the tiger"
    for e in (-1, 1):
        c = np.array([350.0 * e, 430.0, 60.0]); g = W.unit(np.array([0.15 * e, 0.1, 1.0])); w.ring(c, g, 116, 52, 54, 16, GOLD); w.ring(c + g * 6, g, 50, 46, 60, 11, W.BLUE)
    w.part = "fur of the tiger"
    for m in range(17):
        b = -1.34 + 0.166 * m; R = 484 * math.cos(b); n = max(6, int(2 * math.pi * R / 88))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (76, 14, 2 * math.pi * R / n - 5), GOLD)
    w.part = "stripe on the flat body"
    for q in range(6):
        for e in (-1, 1):
            z = -120.0 - 118 * q; p = np.array([150.0 * e, -515.0, z])
            if np.linalg.norm(p) < 1060:
                w.plate(p, UP, W.unit(X * e + Z * 0.35), (36, 12, 210 - 14 * q), RUBY)
    w.part = "flat body on the floor"
    for m in range(-1, 8):
        for q in range(4):
            p = np.array([128.0 * q - 192, -534.0, 60.0 - 112 * m]); L = np.linalg.norm(p)
            if 560 < L < 1070:
                w.plate(p, UP, X, (106, 9, 122), GOLD)
    w.part = "flat paw"
    for e in (-1, 1):
        for z0, x1, z1 in ((330.0, 520.0, 620.0),):
            for m in range(5):
                t = m / 4.0; w.plate(np.array([e * (300 + (x1 - 300) * t), -534.0, z0 + (z1 - z0) * t]), UP, W.unit(np.array([e * (x1 - 300), 0, z1 - z0])), (112, 14, 84), GOLD if m % 2 == 0 else RUBY)
            for k in (-1, 0, 1):
                w.plate(np.array([e * x1 + 38.0 * k + 26 * e, -528.0, z1 + 64 - 8 * abs(k)]), UP, Z, (30, 24, 50), W.BLUE)


def hall(w):
    k = 0
    for e in (-1, 1):
        for q in range(9):
            c = np.array([800.0 * e, -470.0 + 92 * q, 440.0 - 122 * q]); R = np.linalg.norm(c)
            if R < 1060:
                w.part = "carpet on the stairs"; w.plate(c + UP * 17, UP, X, (116, 14, 150), RUBY); w.part = "stair"; w.plate(c, UP, X, (118, 17, 250), JADE); w.plate(c + np.array([0, -46.0, 56]), Z, X, (72, 13, 250), W.BLUE); w.part = "banister"
                for d in (-30.0, 30.0):
                    w.ring(c + np.array([-118.0 * e, 62, d]), UP, 9, 94, 9, 6, W.BLUE)
        w.part = "hand rail"; P = [np.array([682.0 * e, -470.0 + 92 * q + 122, 440.0 - 122 * q]) for q in np.linspace(-0.6, 7.4, 9)]; P = [p for p in P if 620 < np.linalg.norm(p) < 1090]; w.rod(P, 34, 26, 84, GOLD, normal=W.unit(UP + Z * 0.7)); w.part = "knob of the banister"; c = np.array([682.0 * e, -400.0, 540.0]); w.ring(c, UP, 34, 150, 18, 9, JADE); orb(w, c + UP * 112, 40, 18, GOLD, 11)
        for q in range(4):
            c = np.array([(960.0 - 26 * q) * e, 120.0 + 84 * q, 330.0 - 176 * q]); f = X * -e; L = np.linalg.norm(c)
            if L > 1050:
                c = c * 1050 / L
            T = (JADE, RUBY)[(q + (e > 0)) % 2]; w.part = "face in a portrait"; w.ring(c + f * 13 + UP * 26, f, 15, 9, 26, 10, GOLD)
            for d in (-9.0, 9.0):
                w.plate(c + f * 20 + UP * 32 + Z * d, f, UP, (6, 7, 9), RUBY)
            w.plate(c + f * 13 - UP * 40, f, Z, (62, 9, 80), W.BLUE); w.part = "portrait"; w.plate(c, f, UP, (124, 11, 176), T)
            for d in (-1, 1):
                w.plate(c + Z * 74 * d, f, UP, (19, 22, 210), GOLD); w.plate(c + UP * 100 * d, f, Z, (19, 22, 126), GOLD)
    w.part = "square of the floor"
    for i in range(-5, 6):
        for j in range(-6, 7):
            p = np.array([146.0 * i, -574.0, 146.0 * j]); L = np.linalg.norm(p)
            if 590 < L < 1080:
                w.plate(p, UP, X, (138, 15, 138), W.BLUE if (i + j) % 2 else JADE)


def stag(w, c):
    g = W.unit(np.array([0, -0.25, 1.0])); w.part = "stag head on the wall"; s = X
    for e in (-1, 1):
        w.plate(c + np.array([20.0 * e, 16, 42]), Z, UP, (10, 11, 14), RUBY); w.rod([c + np.array([18.0 * e, 50, 0]), c + np.array([60.0 * e, 104, 0]), c + np.array([120.0 * e, 140, 0]), c + np.array([140.0 * e, 204, 0])], 19, 18, 42, GOLD, normal=Z)
        for x, y, h in ((60.0, 104.0, 60.0), (108.0, 136.0, 62.0)):
            w.rod([np.array([x * e, y + 12, 0]) + c, np.array([(x - 6) * e, y + h, 6]) + c], 13, 13, 24, GOLD, normal=Z)
        w.plate(c + np.array([56.0 * e, 24, 0]), Z, W.unit(X + UP * 0.3 * e), (22, 10, 42), JADE)
    orb(w, c, np.array([38, 50, 40]), 20, JADE, 10); w.ring(c + np.array([0, -44.0, 30]), W.unit(Z - UP), 24, 36, 14, 9, W.BLUE); w.ring(c - Z * 44, Z, 74, 18, 24, 14, RUBY)


def household(w):
    stag(w, np.array([0, 660.0, 480.0])); w.part = "dog asleep"; c = np.array([230.0, -480.0, 720.0]); h = c + np.array([-70.0, 10, 20])
    for e in (-1, 1):
        w.rod([h + np.array([15.0 * e + 7 * t, 8.0 - 4 * (1 - t * t), 31]) for t in (-1.0, 0.0, 1.0)], 6, 8, 9, RUBY, normal=Z); w.plate(h + np.array([33.0 * e, -4, 0]), W.unit(X * e + Z * 0.2), UP, (26, 11, 50), RUBY)
    w.plate(h + np.array([-8.0, -10, 42]), Z, X, (18, 22, 28), W.BLUE); w.plate(h + np.array([-8.0, -4, 58]), Z, X, (10, 9, 14), RUBY); orb(w, h, 32, 14, JADE, 9); orb(w, c + np.array([20.0, 0, 0]), np.array([78, 42, 46]), 28, JADE, 11); w.rod([c + np.array([92.0, -20, 14]), c + np.array([84.0, -30, 50]), c + np.array([40.0, -32, 62])], 13, 13, 28, JADE, normal=UP); w.part = "kipper"; c = np.array([-250.0, -450.0, 740.0])
    for k in range(2):
        b = c + np.array([-18.0 + 20 * k, 12 + 15 * k, 14 - 26 * k]); w.rod([b + X * x for x in (-62.0, -20.0, 20.0, 52.0)], 34, 12, 38, GOLD, normal=UP, taper=lambda t: 0.5 + 0.5 * math.sin(math.pi * min(1, t + 0.2)))
        for e in (-1, 1):
            w.plate(b + np.array([72.0, 0, 11.0 * e]), UP, W.unit(X + Z * 0.7 * e), (13, 9, 26), GOLD)
    w.part = "silver dish"; w.ring(c, UP, 66, 11, 60, 16, W.BLUE); w.ring(c + UP * 9, UP, 108, 14, 16, 20, W.BLUE); w.part = "tall clock"; c = np.array([500.0, 330.0, 700.0]); w.ring(c + np.array([0, 70.0, 40]), Z, 42, 12, 15, 14, GOLD); w.ring(c + np.array([0, 70.0, 34]), Z, 18, 9, 34, 10, W.BLUE); w.plate(c + np.array([0, 84.0, 46]), Z, UP, (7, 8, 34), RUBY); w.plate(c + np.array([-12.0, 70.0, 46]), Z, X, (7, 8, 24), RUBY)
    w.plate(c + UP * 70, Z, UP, (124, 34, 122), JADE); w.plate(c - UP * 70, Z, UP, (84, 30, 150), JADE); w.plate(c + np.array([0, -60.0, 24]), Z, UP, (12, 9, 84), GOLD); w.ring(c + np.array([0, -112.0, 26]), Z, 12, 10, 22, 9, GOLD); w.plate(c - UP * 166, Z, UP, (120, 36, 38), JADE)
    for e in (-1, 1):
        w.plate(c + np.array([34.0 * e, 152, 0]), W.unit(UP + X * 0.6 * e), W.unit(X * e - UP * 0.6), (34, 16, 82), RUBY)
    w.part = "face of the butler"; h = np.array([-500.0, 420.0, 690.0])
    for e in (-1, 1):
        w.plate(h + np.array([15.0 * e, 6, 40]), Z, X, (7, 9, 18), RUBY)
    w.plate(h + np.array([0, -20.0, 40]), Z, X, (7, 9, 22), RUBY); w.part = "butler"; orb(w, h, np.array([34, 42, 38]), 18, GOLD, 10); w.ring(h + UP * 34, UP, 27, 18, 16, 9, RUBY); w.plate(h + np.array([0, -92.0, 34]), Z, UP, (34, 11, 84), W.BLUE); w.ring(h + np.array([0, -52.0, 36]), Z, 7, 12, 13, 7, RUBY)
    for m in range(4):
        w.ring(h - UP * (66 + 34 * m), UP, 34 - 2 * m, 32, 15, 11, JADE)
    w.part = "carpet beater"; a = h + np.array([-46.0, -100, 26]); b = a + np.array([-70.0, 90, 40]); w.rod([a, b], 11, 11, 34, GOLD, normal=Z); c = b + np.array([-34.0, 46, 6])
    for q in range(3):
        o = W.unit(np.array([math.cos(2.1 + 0.95 * (q - 1)), math.sin(2.1 + 0.95 * (q - 1)), 0])); w.ring(c + o * 30, Z, 27, 9, 9, 11, GOLD if q != 1 else RUBY)


def build(w):
    tiger(w)
    household(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye that looks to one side", "nose of the tiger", "tooth", "tongue", "whisker", "muzzle", "lower jaw", "stripe of the tiger", "ear of the tiger", "fur of the tiger", "stripe on the flat body", "flat body on the floor", "flat paw", "carpet on the stairs", "stair", "banister", "hand rail", "knob of the banister", "face in a portrait", "portrait", "square of the floor", "stag head on the wall", "dog asleep", "kipper", "silver dish", "tall clock", "face of the butler", "butler", "carpet beater")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Antlers", "membrane": "Castlekeep", "cytoplasm": ("Teacup", "streams"), "sky": "Itwasthisbig"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
