"""The inside of a little pottery castle, in a fish tank, at a dentist's."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "fishtankcastle"
SEED = 5422
NAME = "There Is a Little Castle, and Somebody Is In"
DESCRIPTION = "It came with the tank. It has a tower with a flag on it that does not move, and an arch, and a sign that says No Fishing, and everybody thinks that it is only for show. The shrimp has got it on a long lease. He has an arm chair, which was a cockle, and he has a lamp. He has hung up a picture of the sea. He has never seen it, but it was a nice picture. The core is next door. Next door is a gold fish, and she has come to the window again. She does this. She comes to the window, she looks in, and she is astonished. She has got no idea that anybody lives here. She goes all the way round by the pump and the plastic diver, and she comes to the window, and she looks in. He used to get up. He gives her a wave now, with the small ones at the front, and does not put his paper down. There is a boy on the other side of the glass, who has got to have one out."
ORIGIN = {
    "maker": "a shrimp",
    "today": "in his chair",
    "needs": "a round room of stones from inside with a window like an arch, a great goldfish looking in with her mouth open and her eyes wide, her fins and scales, a shrimp in an arm chair made of a shell with a newspaper and a wave, a lamp, a picture of the sea in a frame, a rug, a stair that goes round the wall, a shelf with cups, a snail doing the wall, coloured gravel, water weed, a chest with bubbles, a little diver, a flag, a kettle on a stove, slippers, and rows of bubbles",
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
def fish(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    w.part = "mouth of the goldfish"; d = f(0, -0.16); w.ring(d * 535, d, 118, 56, 46, 22, RUBY); w.ring(d * 512, d, 66, 40, 40, 14, W.BLUE); w.plate(d * 500, d, UP, (76, 22, 76), W.BLUE); w.part = "eye of the goldfish"
    for e in (-1, 1):
        d = f(0.60 * e, 0.30); c = d * 520; n = W.unit(d + Z * 0.5); w.ring(c, n, 122, 40, 32, 26, W.BLUE); w.ring(c + n * 14, n, 86, 36, 32, 20, JADE); w.ring(c + n * 26, n, 50, 32, 32, 14, RUBY); w.plate(c + n * 30, n, UP, (62, 26, 62), RUBY); w.plate(c + n * 50 + UP * 26 - X * 22, n, UP, (26, 10, 26), W.BLUE)
    w.part = "scale of the goldfish"
    for m in range(-7, 8):
        b = 0.196 * m; n = max(5, int(math.cos(b) * 38))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = f(a, b); g = W.unit(np.cross(d, np.cross(Z, d) + 0.001 * X)); w.plate(d * 490, W.unit(d + g * 0.20), g, (76 * min(1.0, math.cos(b) + 0.15), 16, 88), GOLD if (q + m) % 5 else W.BLUE)
    w.part = "fin of the goldfish"
    for e in (-1, 1):
        for q in range(6):
            t = -0.75 + 0.22 * q; g = W.unit(np.array([math.cos(t) * e, math.sin(t), 0.25])); p = np.array([470.0 * e, -120.0, 180.0])
            for m in range(3):
                w.plate(p + g * (64 + 72 * m), W.unit(np.cross(g, UP) + 0.3 * Z), g, (28 + 9 * m, 13, 69), RUBY if m == 2 else GOLD)
    for q in range(7):
        g = W.unit(np.array([-0.36 + 0.12 * q, 1.0, 0.05])); w.rod([g * 505, g * (640 + 24 * math.sin(q * 0.52))], 38, 14, 46, RUBY if q % 2 else GOLD, normal=Z)


def castle(w):
    """A round room; the far side of it is the arch, and she fills that."""
    w.part = "stone of the castle"; r = np.random.default_rng(16)
    for k in range(9):
        z = 660.0 - 118 * k; n = 30
        for q in range(n):
            b = -0.42 + (math.pi + 0.84) * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * 895 + Z * z
            if np.linalg.norm(p) > 1118:
                continue
            g = r.random(); w.plate(p, W.unit(o + 0.05 * r.normal(size=3)), Z, (122, 44, 110), JADE if g < 0.45 else RUBY if g < 0.62 else W.BLUE)
    w.part = "arch of the window"
    for q in range(23):
        b = -0.35 + (math.pi + 0.7) * q / 22; o = np.array([math.cos(b), math.sin(b), 0]); p = o * 690 - Z * 250; w.plate(p, o, Z, (100, 74, 120), GOLD if q % 2 else RUBY)
    w.part = "stair round the wall"
    for q in range(11):
        t = q / 10; p = np.array([760.0 - 14 * q, -540 + 92 * q, 640.0 - 78 * q])
        if np.linalg.norm(p) < 1110:
            w.plate(p, UP, X, (92, 34, 170), W.BLUE); w.plate(p + np.array([0, -34.0, 34]), Z, X, (56, 16, 170), RUBY)
    w.part = "coloured gravel"
    for x in range(-9, 10):
        for z in range(10):
            p = np.array([88.0 * x + r.uniform(-12, 12), -690 + 0.00016 * (88 * x) ** 2 + r.uniform(-16, 16), 780.0 - 88 * z + r.uniform(-12, 12)])
            if np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(UP + Z * 0.15 + 0.22 * r.normal(size=3)), W.unit(Z + 0.6 * r.normal(size=3)), (r.uniform(56, 80), 40, r.uniform(56, 80)), (JADE, RUBY, GOLD, W.BLUE)[int(r.integers(4))])


def home(w):
    w.part = "arm chair that was a cockle"; c = np.array([-600.0, -390.0, 560.0]); f = W.unit(np.array([0.55, 0.1, 1.0])); s = W.unit(np.cross(UP, f))
    for q in range(9):
        t = -1.15 + 0.2875 * q; g = W.unit(UP * math.cos(t) + s * math.sin(t))
        for m in range(4):
            w.plate(c + g * (50 + 62 * m) - f * (86 - 30 * (m / 3) ** 2 * 1.6), W.unit(f - g * 0.3 * m), g, (24 + 19 * m, 20, 59), W.BLUE if (q + m) % 2 else JADE)
    w.plate(c - UP * 60 + f * 20, UP, f, (190, 46, 150), RUBY); w.part = "shrimp in his chair"; P = [c + s * 10 + UP * 170 + f * 60, c + UP * 100 + f * 20, c + UP * 10 + f * 10, c - UP * 20 + f * 100, c - UP * 90 + f * 190, c - UP * 150 + f * 200]
    w.rod(P, 74, 66, 34, lambda k, n: GOLD if k % 2 else W.BLUE, normal=s, taper=lambda t: 1 - 0.5 * t); h = P[0] + UP * 40 + f * 20; orb(w, h, np.array([52, 46, 60]), 34, GOLD, 12)
    for e in (-1, 1):
        orb(w, h + s * 40 * e + UP * 46 + f * 22, 21, 12, RUBY, 10); w.rod([h + s * 14 * e + f * 50, h + s * 100 * e + f * 120 + UP * 110, h + s * 260 * e + f * 130 + UP * 100, h + s * 370 * e + f * 80 - UP * 30], 7, 7, 46, RUBY, normal=f)
        for m in range(4):
            a = P[2] + UP * (50 - 26 * m) + f * 30; w.rod([a, a + s * 70 * e + f * 60 + UP * 20, a + s * 60 * e + f * 120 - UP * 10], 10, 10, 34, W.BLUE, normal=f)
    a = P[1] + f * 20; w.rod([a, a - s * 120 + UP * 60 + f * 40, a - s * 170 + UP * 160 + f * 50], 16, 15, 40, GOLD, normal=f)
    w.part = "newspaper"; k = P[2] + f * 160 + s * 30 + UP * 6
    for e in (-1, 1):
        n = W.unit(f + s * 0.4 * e + UP * 0.5); w.plate(k + s * 54 * e, n, UP, (104, 9, 136), W.BLUE)
        for m in range(4):
            w.plate(k + s * 54 * e + n * 10 + UP * (42 - 26 * m), n, W.unit(np.cross(n, UP)), (9, 7, 78), RUBY)
    w.part = "slipper"
    for e in (-1, 1):
        w.plate(c + f * 210 - UP * 196 + s * (60 * e + 10), UP, f, (44, 34, 86), RUBY)
    w.part = "lamp"; k = np.array([-800.0, -100.0, 420.0]); w.plate(k - UP * 200, Z, UP, (18, 18, 360), GOLD)
    for m in range(3):
        w.ring(k + UP * (30 + 40 * m), UP, 88 - 24 * m, 38, 13, 15, GOLD if m % 2 == 0 else W.BLUE)
    w.part = "picture of the sea"; c = np.array([-560.0, 480.0, 420.0]); f = W.unit(np.array([0.5, -0.35, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(4):
        n = (s, u, -s, -u)[q]; a = np.cross(f, n); L = (170, 270)[q % 2]; w.plate(c + n * (135 if q % 2 == 0 else 85), f, a, (30, 34, L + 30), GOLD)
    for m in range(4):
        w.plate(c + u * (52 - 35 * m), f, s, (32, 14, 236), W.BLUE if m == 0 else JADE if m % 2 else RUBY)
    w.plate(c + u * 28 + f * 14 + s * 30, f, W.unit(u + s * 0.0), (60, 9, 56), W.BLUE); w.part = "shelf with cups"; c = np.array([640.0, 330.0, 470.0]); w.plate(c, UP, W.unit(X - Z * 0.5), (74, 18, 260), GOLD)
    for q in range(3):
        k = c + W.unit(X - Z * 0.5) * 82 * (q - 1) + UP * 42; w.ring(k, UP, 25, 48, 11, 10, (JADE, RUBY, JADE)[q]); w.ring(k + np.array([38.0, 0, 14]), Z, 13, 9, 9, 8, (JADE, RUBY, JADE)[q])
    w.part = "stove and a kettle"; c = np.array([560.0, -500.0, 640.0]); w.plate(c, UP, X, (120, 150, 130), RUBY); w.plate(c + Z * 64 - UP * 6, Z, X, (62, 12, 82), GOLD); k = c + UP * 118; orb(w, k, np.array([54, 42, 54]), 34, JADE, 12); w.rod([k + X * 46, k + np.array([92.0, 40, 0])], 18, 18, 32, JADE, normal=Z); w.rod([k + np.array([-40.0, 30, 0]), k + np.array([0, 92.0, 0]), k + np.array([40.0, 30, 0])], 11, 11, 34, GOLD, normal=Z)
    w.part = "rug"
    for m in range(4):
        w.ring(np.array([-60.0, -625.0, 700.0]), W.unit(UP + Z * 0.25), 44 + 48 * m, 13, 44, 12 + 7 * m, RUBY if m % 2 else GOLD)


def water(w):
    w.part = "snail doing the wall"; c = np.array([300.0, 740.0, 470.0]); f = W.unit(np.array([-0.2, -0.8, 1.0]))
    for m, R in enumerate((70.0, 46.0, 22.0)):
        w.ring(c + f * (10 + 14 * m), f, R, 28, 24, max(7, int(R / 4.4)), GOLD if m % 2 else RUBY)
    w.plate(c - UP * 60 + f * 6, f, X, (40, 22, 180), W.BLUE); w.part = "chest with bubbles"; c = np.array([260.0, -580.0, 780.0]); w.plate(c, UP, X, (74, 62, 120), GOLD); w.plate(c + np.array([0, 62.0, -36]), W.unit(UP * 0.4 + Z), X, (74, 20, 120), GOLD); w.plate(c + Z * 42, Z, UP, (24, 14, 34), RUBY); w.part = "row of bubbles"
    for x, z, k in ((262.0, 770.0, 9), (-330.0, 700.0, 7), (690.0, 560.0, 6)):
        for q in range(k):
            R = 13 + 3.4 * q; w.ring(np.array([x + 24 * math.sin(1.7 * q), -480 + 105.0 * q, z - 12 * q]), Z, R, 8, 9, max(7, int(R / 2.8)), W.BLUE)
    w.part = "water weed"
    for x, z, H in ((800.0, 330.0, 700), (740.0, 480.0, 520), (-880.0, 300.0, 500), (400.0, 690.0, 200)):
        P = [np.array([x + 30 * math.sin(3.4 * t + x), -650 + H * t, z]) for t in np.linspace(0, 1, 10)]; w.rod(P, 13, 11, 52, JADE, normal=Z)
        for m in range(1, 10):
            w.plate(P[m] + X * 30 * (-1) ** m, W.unit(Z + UP * 0.3), W.unit(X * (-1) ** m + UP * 0.8), (22, 8, 66), JADE)
    w.part = "little diver"; c = np.array([-280.0, -590.0, 800.0]); w.plate(c, Z, UP, (52, 36, 66), RUBY); orb(w, c + UP * 66, 36, 20, GOLD, 11); w.ring(c + UP * 66 + Z * 35, Z, 15, 10, 11, 9, W.BLUE)
    for e in (-1, 1):
        w.plate(c + np.array([15.0 * e, -56, 0]), Z, UP, (22, 24, 48), RUBY); w.plate(c + np.array([38.0 * e, 0, 6]), Z, W.unit(UP + X * 0.5 * e), (18, 20, 56), RUBY)


def build(w):
    fish(w)
    home(w)
    water(w)
    castle(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mouth of the goldfish", "eye of the goldfish", "scale of the goldfish", "fin of the goldfish", "stone of the castle", "arch of the window", "stair round the wall", "coloured gravel", "arm chair that was a cockle", "shrimp in his chair", "newspaper", "slipper", "lamp", "picture of the sea", "shelf with cups", "stove and a kettle", "rug", "snail doing the wall", "chest with bubbles", "row of bubbles", "water weed", "little diver")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Dragons", "membrane": "Jousting", "cytoplasm": ("Bullseye", "layers"), "sky": "Downabitleftabit"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.49},
    {"species": "Halimeda", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Coccolith", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.52},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [
    {"species": "Pagurus", "element": "Mass", "count": 4},
    {"species": "Caddis", "element": "Time", "count": 4},
    {"species": "Triturus", "element": "Charge", "count": 2},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
