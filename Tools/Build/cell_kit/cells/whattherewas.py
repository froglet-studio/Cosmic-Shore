"""The sky over a village called Nether Piddock, at noon, a little to the left."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "whattherewas"
SEED = 5505
NAME = "They Had to Use What There Was"
DESCRIPTION = "The teddy bear is going to be the first one from the village to come down slowly. He was volunteered. The core is the bear. Everybody gave something for the parachute. There are nine sheets and a table cloth. There is a wedding dress, because she said that she was not going to do that again. There are the vicar's spotted pants, and he thought nobody would know, and everybody knew. They sewed it all together in the hall in one night, and they threw him off the church tower, and it opened. It was the best thing they had ever seen. There was one small mistake. They had tested it with a brick. A bear is much lighter than a brick. He has not come down. That was on Saturday. He went over the shop, and he went over the hill, and he has been going up ever since, and he can see the sea from here. He has never seen the sea. Down there somebody small is running along underneath him with her arms out, and she has not stopped."
ORIGIN = {
    "maker": "the swift",
    "today": "who has never seen one stay up without trying",
    "needs": "a very big teddy bear's head with round ears, button eyes and a stitched nose, a parachute over it sewn from patches with spots and stripes and crosses with stitches along each seam, strings that come down all round to a belt with a buckle, the bear's paws, clouds that go away from you, a church tower with a clock, small houses with chimneys, a girl with her arms out, a dog who runs, a brick with a label, a washing line with only the pegs left, and three swifts",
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
def bear(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))])
    w.part = "button eye"
    for e in (-1, 1):
        p = f(170.0 * e, 120.0, 566); g = W.unit(p); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.ring(p, g, 58, 27, 22, 14, JADE); w.ring(p, g, 26, 18, 32, 10, W.BLUE)
        for a in (-1, 1):
            w.plate(p + g * 16, g, W.unit(s + u * a), (9 if a > 0 else 8, 9, 46), RUBY)
    w.part = "stitched nose"
    for m in range(4):
        L = 164 - 40 * m; p = f(0, 6 - 27 * m, 628); w.plate(p, W.unit(p), X, (24, 26, L), RUBY)
    w.part = "stitched smile"; w.rod([f(0, -100.0, 622), f(0, -160.0, 606)], 17, 17, 26, RUBY, normal=Z)
    for e in (-1, 1):
        w.rod([f(e * 168 * t, -160 - 54 * math.sin(math.pi * t) + 40 * t, 600 - 26 * t) for t in np.linspace(0.02, 1, 7)], 17, 17, 34, RUBY, normal=Z)
    w.part = "muzzle of the bear"; c = np.array([0, -70.0, 430.0])
    for i in range(110):
        v = 1 - 2 * (i + 0.5) / 110; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); p = c + d * np.array([200, 152, 166])
        if np.linalg.norm(p) > 506 and d[2] > -0.2:
            w.plate(p, W.unit(d), W.unit(np.cross(d, UP) + 0.01 * X), (47, 15, 47), W.BLUE)
    w.part = "seam of the bear"
    for q in range(22):
        b = -0.2 + 1.5 * q / 21; p = np.array([0, math.sin(b), math.cos(b)]) * 507
        if b > 0.24:
            w.plate(p, W.unit(p), X, (11, 12, 40), RUBY)
    w.part = "ear of the bear"
    for e in (-1, 1):
        c = np.array([410.0 * e, 420.0, 60.0]); g = W.unit(np.array([0.25 * e, 0.1, 1.0])); w.ring(c, g, 142, 66, 78, 18, GOLD); w.ring(c + g * 6, g, 70, 64, 44, 12, RUBY)
    w.part = "fur of the bear"
    for m in range(17):
        b = -1.32 + 0.165 * m; R = 484 * math.cos(b); n = max(6, int(2 * math.pi * R / 86))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (77, 18, 2 * math.pi * R / n - 5), GOLD)
    w.part = "paw of the bear"
    for e in (-1, 1):
        c = np.array([600.0 * e, -80.0, 330.0]); orb(w, c, np.array([92, 84, 92]), 42, GOLD, 14); w.ring(c + np.array([0, -4.0, 96]), Z, 24, 14, 40, 9, RUBY)
        for k in range(3):
            w.ring(c + np.array([34.0 * k - 34, 48 - 8 * abs(k - 1), 88]), Z, 8, 12, 16, 7, RUBY)


def chute(w):
    n = 20; b = [0.50 + 0.155 * m for m in range(7)]; P = lambda a, t: np.array([math.cos(a) * math.sin(t) * 1000, 60 + math.cos(t) * 960, math.sin(a) * math.sin(t) * 1000]); r = np.random.default_rng(9); w.part = "stitch along the seam"
    for m in range(1, 6):
        for q in range(n):
            for h in (0.25, 0.75):
                p = P(2 * math.pi * (q + h) / n, b[m]); o = W.unit(p); a = 2 * math.pi * (q + h) / n; w.plate(p - o * 17, o, W.unit(W.unit(P(a, b[m] + 0.05) - p) + 0.5 * np.array([-math.sin(a), 0, math.cos(a)]) * (-1) ** int(h * 4 + 1)), (10, 9, 38), W.BLUE)
    for m in range(6):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; t = (b[m] + b[m + 1]) / 2; p = P(a, t); g = W.unit(P(a, b[m + 1]) - P(a, b[m])); s = np.array([-math.sin(a), 0, math.cos(a)]); o = W.unit(np.cross(g, s)); o = o if np.dot(o, p) < 0 else -o; L = np.linalg.norm(P(a, b[m + 1]) - P(a, b[m])) - 9; wd = 2 * math.pi * 1000 * math.sin(t) / n - 9; k = (q * 7 + m * 5) % 9; T = (RUBY, JADE, GOLD)[(q + 2 * m) % 3]
            if np.linalg.norm(p) > 1080 or (p[2] > 560 and p[1] < 480):
                continue
            w.part = "patch with a pattern"
            if k in (0, 4):
                for x in (-0.28, 0, 0.28):
                    for y in (-0.28, 0.28):
                        w.ring(p + o * 14 + s * x * wd + g * (y + (0.1 if x == 0 else 0)) * L, o, 10, 9, 14, 7, W.BLUE)
            elif k in (1, 6):
                for x in (-0.3, 0, 0.3):
                    w.plate(p + o * 13 + s * x * wd, o, g, (wd * 0.13, 9, L * 0.86), W.BLUE)
            elif k == 3:
                for e in (-1, 1):
                    w.plate(p + o * 13, W.unit(o), W.unit(s + g * e), (15, 9 if e > 0 else 10, wd * 0.8), RUBY if T != RUBY else GOLD)
            w.part = "patch of the parachute"; w.plate(p, o, g, (wd, 13, L), W.BLUE if k in (3, 8) else T)
    w.part = "string of the parachute"
    for q in range(n):
        a = 2 * math.pi * q / n; p = P(a, 1.40)
        if p[2] < 520:
            w.rod([p, np.array([math.cos(a) * 600, -436.0, math.sin(a) * 600])], 11, 11, 120, W.BLUE, normal=W.unit(np.array([math.cos(a), 0, math.sin(a)])))
    w.part = "belt with a buckle"; w.ring(np.array([0, -420.0, 0]), UP, 560, 42, 24, 38, RUBY); c = np.array([0, -420.0, 596.0])
    for e in (-1, 1):
        w.plate(c + X * 46 * e, Z, UP, (17, 24, 92), JADE); w.plate(c + UP * 38 * e, Z, X, (17, 24, 72), JADE)


def below(w):
    w.part = "clock on the church tower"; c = np.array([640.0, -430.0, 580.0]); w.ring(c + np.array([0, 56.0, 52]), Z, 33, 13, 13, 12, W.BLUE); w.plate(c + np.array([0, 66.0, 60]), Z, UP, (8, 9, 28), RUBY); w.plate(c + np.array([10.0, 50.0, 60]), Z, X, (8, 9, 20), RUBY); w.part = "church tower"
    for m in range(4):
        w.ring(c + UP * (62 * m - 130), UP, 62, 57, 24, 8, JADE if m % 2 else GOLD)
    for m in range(4):
        w.ring(c + UP * (112 + 34 * m), UP, 56 - 14 * m, 32, 18, 8, RUBY)
    w.part = "small house"
    for k, (x, y, z) in enumerate(((-560.0, -540.0, 580.0), (-720.0, -470.0, 470.0), (-400.0, -620.0, 560.0), (420.0, -610.0, 580.0), (-800.0, -540.0, 230.0), (800.0, -560.0, 200.0), (770.0, -560.0, -180.0), (-760.0, -590.0, -200.0))):
        c = np.array([x, y, z]); T = (W.BLUE, JADE, GOLD)[k % 3]; w.plate(c + np.array([0, -14.0, 48]), Z, UP, (24, 9, 46), RUBY); w.plate(c, Z, X, (76, 78, 108), T)
        for e in (-1, 1):
            w.plate(c + np.array([32.0 * e, 58, 0]), W.unit(UP + X * 0.9 * e), W.unit(X * e - UP * 0.9), (96, 13, 84), RUBY if T != RUBY else JADE)
    w.part = "girl with her arms out"; c = np.array([110.0, -560.0, 690.0]); h = c + UP * 72
    for e in (-1, 1):
        w.ring(h + np.array([12.0 * e, 6, 32]), Z, 5, 8, 9, 6, RUBY); w.rod([c + np.array([22.0 * e, 26, 0]), c + np.array([72.0 * e, 58, 14]), c + np.array([110.0 * e, 104, 14])], 17, 17, 28, GOLD, normal=Z); w.rod([c + np.array([12.0 * e, -44, 0]), c + np.array([30.0 * e, -92, 14 * e])], 17, 17, 26, W.BLUE, normal=Z); w.rod([h + np.array([28.0 * e, 8, 0]), h + np.array([60.0 * e, 0, -10])], 15, 13, 22, RUBY, normal=Z)
    orb(w, h, 32, 16, GOLD, 9)
    for m in range(4):
        w.ring(c + UP * (34 - 22 * m), UP, 18 + 9 * m, 20, 12, 9, JADE)
    w.part = "dog who runs"; c = np.array([-130.0, -580.0, 690.0]); orb(w, c, np.array([54, 28, 26]), 18, RUBY, 10); h = c + np.array([-62.0, 30, 6]); orb(w, h, 25, 11, RUBY, 9); w.plate(h + np.array([-30.0, -4, 6]), Z, X, (15, 17, 26), W.BLUE); w.rod([c + np.array([54.0, 10, 0]), c + np.array([94.0, 52, 0])], 10, 10, 26, RUBY, normal=Z)
    for x, a in ((-40.0, -0.8), (-22.0, -0.5), (34.0, 0.7), (48.0, 1.0)):
        w.plate(c + np.array([x + 24 * a, -40, 4]), Z, W.unit(np.array([a, -1.0, 0])), (12, 12, 42), RUBY)


def sky_(w):
    w.part = "brick with a label"; c = np.array([-660.0, 60.0, 620.0]); g = W.unit(np.array([0.4, -0.1, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "OK", c + g * 48, g, u, 8, 11, GOLD); w.part = "red brick"
    w.plate(c, g, s, (100, 74, 196), RUBY); w.part = "washing line"; a, b = np.array([430.0, 60.0, 720.0]), np.array([800.0, 160.0, 470.0]); w.rod([a, (a + b) / 2 - UP * 26, b], 8, 8, 40, W.BLUE, normal=Z); w.part = "peg"
    for q in range(6):
        p = a + (b - a) * (q + 0.7) / 6.6 - UP * (8 + 80 * (q + 0.7) / 6.6 * (1 - (q + 0.7) / 6.6)); w.plate(p - UP * 22, Z, UP, (15, 13, 44), GOLD if q % 2 else JADE)
    w.part = "cloud"
    for k, (x, y, z, R) in enumerate(((-820.0, 260.0, 160.0, 66), (850.0, -210.0, 60.0, 60), (-860.0, -130.0, -180.0, 70), (820.0, 160.0, -330.0, 74), (-560.0, -330.0, 700.0, 40), (-640.0, 60.0, -640.0, 80), (560.0, -140.0, -720.0, 74))):
        for m, q in ((-1.1, 0.62), (0, 1.0), (1.1, 0.7)):
            orb(w, np.array([x + m * R * 1.05, y + (q - 1) * 20, z + 10 * m]), np.array([R * q, R * q * 0.72, R * q * 0.7]), 13, W.BLUE, 11)
    w.part = "swift"
    for x, y, z, k in ((330.0, 420.0, 780.0, 1.0), (-330.0, 380.0, 800.0, 0.8), (460.0, 330.0, 780.0, 0.6)):
        c = np.array([x, y, z]); w.rod([c + np.array([-14.0 * k, -26 * k, 0]), c + np.array([10.0 * k, 34 * k, 0])], 17 * k, 15 * k, 22, RUBY, normal=Z)
        for e in (-1, 1):
            w.rod([c + np.array([12.0 * e * k, 10 * k, 0]), c + np.array([66.0 * e * k, 34 * k, 0]), c + np.array([124.0 * e * k, -6 * k, 0])], 22 * k, 9, 26, JADE, normal=Z, taper=lambda t: 1 - 0.7 * t)


def build(w):
    bear(w)
    below(w)
    sky_(w)
    chute(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "button eye", "stitched nose", "stitched smile", "muzzle of the bear", "seam of the bear", "ear of the bear", "fur of the bear", "paw of the bear", "stitch along the seam", "patch with a pattern", "patch of the parachute", "string of the parachute", "belt with a buckle", "clock on the church tower", "church tower", "small house", "girl with her arms out", "dog who runs", "brick with a label", "red brick", "washing line", "peg", "cloud", "swift")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Parasols", "membrane": "Secretbase", "cytoplasm": ("Chimneys", "streams"), "sky": "Foothills"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Gallus", "element": "Mass", "count": 3},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Osprey", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
