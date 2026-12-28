"""The inside of the drum of a cement lorry, on a warm day, on a hill."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "cementmixer"
SEED = 5415
NAME = "Do Not Stop It Now"
DESCRIPTION = "There is only one rule. You can do anything you like with it, but you can not stop. Desmond has stopped. It was for ninety nine seconds, and he got a cornet with a flake in it. The core is what you get. It is a ball, and it is as hard as a bank, and it is going round and round in there now and knocking. It has picked things up. There is his other glove. There is a spade that three men have been blamed for. There is a cone off the by pass, and a sandwich in its paper that will be there when the pyramids have gone. The two blades go round the wall like the thread of a screw. They will push it out if it turns one way and keep it in if it turns the other, and nobody has ever told Desmond which. He has put his head in at the hole to look. So has his mate. The ice cream has started to run down his arm. There is a school waiting for a floor."
ORIGIN = {
    "maker": "Desmond",
    "today": "very sorry",
    "needs": "a steel drum from inside in rings with bolts, two blades going round it like a screw, a great hard ball with things stuck in it, a spade, a striped cone, a glove, a sandwich in paper, wet concrete at the bottom in waves, stones and splashes, a wheel barrow handle, a man with a hard hat and an ice cream looking in at the hole and his mate, a ladder, water from a hose, a pigeon, and dust in the light",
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
def rad(z):
    """the drum is fat in the middle and gets narrow at both ends"""
    return 925 * math.sqrt(max(0.05, 1 - ((z - 160) / 1150) ** 2)) - 30


def lump(w):
    """A ball of hard concrete; what is stuck in it is laid first."""
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    w.part = "striped cone"; d = f(-0.75, 0.42)
    for m in range(6):
        w.ring(d * (500 + 48 * m), d, 104 - 16 * m, 45, 18, max(8, 20 - 2 * m), GOLD if m % 2 == 0 else W.BLUE)
    w.part = "spade"; d = f(0.62, 0.38); g = W.unit(np.array([0.75, 0.75, 0.35])); w.rod([d * 500, d * 500 + g * 270], 26, 26, 66, GOLD, normal=Z); e = d * 500 + g * 300; s = W.unit(np.cross(Z, g)); w.plate(e, Z, s, (24, 24, 130), RUBY); w.plate(e + g * 62, Z, s, (22, 24, 130), RUBY)
    for h in (-1, 1):
        w.plate(e + g * 30 + s * 54 * h, Z, g, (22, 24, 42), RUBY)
    w.part = "glove"; d = f(0.10, 0.05); u = UP
    for x in range(-1, 2):
        for y in range(-1, 2):
            w.plate(d * 505 + X * 40 * x + UP * 40 * y, d, UP, (37, 26, 37), GOLD)
    for q in range(4):
        w.plate(d * 520 + X * 46 * (q - 1.5) + UP * 104, W.unit(d + UP * 0.1), W.unit(UP + X * 0.3 * (q - 1.5)), (26, 26, 92), GOLD)
    w.plate(d * 512 - X * 88 - UP * 10, d, W.unit(UP - X * 0.8), (28, 26, 78), GOLD); w.plate(d * 508 - UP * 82, d, X, (32, 30, 128), RUBY); w.part = "sandwich in its paper"; d = f(-0.55, -0.45); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
    for m, (T, a) in enumerate(((W.BLUE, 170), (GOLD, 150), (JADE, 158), (RUBY, 146), (GOLD, 150), (W.BLUE, 170))):
        w.plate(d * 515 + u * (52 - 21 * m), u, s, (70, 18, a), T)
    w.part = "tin mug"; d = f(0.75, -0.42)
    for m in range(3):
        w.ring(d * (505 + 34 * m), d, 58, 31, 15, 14, RUBY)
    w.part = "hard ball"; N = 520; r = np.random.default_rng(3)
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * (492 + 9 * r.random()), W.unit(d + 0.12 * r.normal(size=3)), W.unit(np.cross(d, r.normal(size=3))), (52, 26, 50), W.BLUE if r.random() < 0.8 else JADE)


def drum(w):
    w.part = "blade of the drum"
    for h in (0, 1):
        n = 62
        for q in range(n):
            t = q / (n - 1); a = math.pi * h + 0.5 + t * 2.5 * math.pi; z = 640 - 940 * t; o = np.array([math.cos(a), math.sin(a), 0]); g = W.unit(np.array([-math.sin(a), math.cos(a), 0]) * rad(z) * 2.5 * math.pi - Z * 940)
            for m in range(2):
                p = o * (rad(z) - 34 - 56 * m) + Z * z; w.plate(p, W.unit(np.cross(g, o)), g, (54, 20, 104), GOLD if m else RUBY)
    w.part = "wall of the drum"
    for k in range(9):
        z = 640.0 - 122 * k; R = rad(z) + 32; n = 27
        for q in range(n):
            b = 2 * math.pi * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * R + Z * z
            if np.linalg.norm(p) < 1118:
                w.plate(p, o, Z, (2 * math.pi * R / n - 5, 18, 117), JADE if k % 3 == 1 else W.BLUE)
        if k % 3 == 0:
            w.part = "bolt"
            for q in range(n):
                b = 2 * math.pi * (q + 0.5 + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * (R - 26) + Z * z
                if np.linalg.norm(p) < 1118:
                    w.plate(p, o, Z, (20, 20, 20), RUBY)
            w.part = "wall of the drum"


def wet(w):
    w.part = "wet concrete"; r = np.random.default_rng(19)
    for k in range(10):
        z = 780.0 - 100 * k
        for x in range(-5, 6):
            p = np.array([98.0 * x, -640.0 + 0.00042 * (98 * x) ** 2 * 1.6 + 34 * math.sin(0.9 * x + 1.4 * k), z])
            if np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(UP + Z * (0.3 + 0.25 * math.sin(1.4 * k + x)) - X * 0.0010 * 98 * x), Z, (94, 34, 96), W.BLUE if (x + 2 * k) % 5 else JADE)
    w.part = "stone in the concrete"
    for q in range(38):
        p = np.array([r.uniform(-470, 470), -575 + r.uniform(-10, 40), r.uniform(330, 800)]); w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (34, 28, 38), RUBY if q % 2 else GOLD)
    w.part = "splash of concrete"
    for q in range(30):
        a = r.uniform(0, math.pi); p = np.array([math.cos(a) * r.uniform(560, 720), -300 + r.uniform(-120, 260), 180 + 260 * r.random()]); w.plate(p, W.unit(r.normal(size=3)), UP, (24, 20, 34), W.BLUE)
    w.part = "wheel barrow that went in"; c = np.array([430.0, -470.0, 690.0]); s = W.unit(np.array([1.0, 0.5, -0.1])); u = W.unit(np.array([-0.5, 1.0, 0.1]))
    for e in (-1, 1):
        w.rod([c + s * 60 + u * 40 * e * 0 + Z * 74 * e, c + s * 270 + u * 40 + Z * 80 * e], 20, 20, 70, W.BLUE, normal=u); w.rod([c + s * 280 + u * 42 + Z * 80 * e, c + s * 350 + u * 54 + Z * 80 * e], 32, 32, 34, RUBY, normal=u)
    w.plate(c + u * 50, u, s, (160, 16, 190), JADE); w.plate(c + u * 78 + s * 104, W.unit(s + u * 0.4), Z, (74, 15, 160), JADE); w.plate(c + u * 78 - s * 104, W.unit(-s + u * 0.4), Z, (74, 15, 160), JADE); w.ring(c - s * 170 + u * 6, Z, 56, 30, 24, 16, RUBY)


def men(w):
    for i, (x, y, z) in enumerate(((-420.0, 610.0, 560.0), (430.0, 600.0, 540.0))):
        c = np.array([x, y, z]); f = W.unit(np.array([-x * 0.5, -y * 0.45, 700.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "face looking in at the hole"
        for e in (-1, 1):
            w.ring(c + s * 43 * e + u * 14 + f * 108, f, 28, 17, 18, 13, W.BLUE); w.plate(c + s * 43 * e + u * 14 + f * 114, f, u, (23, 16, 23), RUBY); w.plate(c + s * 45 * e + u * 62 + f * 104, f, W.unit(s - u * (0.45 if i == 0 else -0.3) * e), (17, 16, 54), RUBY)
        w.plate(c - u * 16 + f * 118, f, u, (24, 28, 34), GOLD)
        if i == 0:
            w.ring(c - u * 58 + f * 98, f, 23, 18, 18, 11, RUBY)
        else:
            w.plate(c - u * 58 + f * 104, f, s, (18, 18, 74), RUBY)
        orb(w, c, np.array([104, 116, 102]), 74, GOLD, 13); w.part = "hard hat"
        for m in range(4):
            w.ring(c + u * (74 + 22 * m), u, 112 - 6 * m * m - 6 * m, 23, 20, 18, JADE if i else RUBY)
        w.plate(c + u * 70 + f * 128, W.unit(u + f * 0.3), s, (44, 11, 130), JADE if i else RUBY); w.plate(c + u * 122 + f * 30, W.unit(u + f * 0.4), f, (22, 14, 150), W.BLUE); w.part = "arm over the edge"; w.rod([c + s * 170 * (1 if i else -1) - u * 60, c + s * 200 * (1 if i else -1) - u * 170 + f * 90], 62, 54, 56, JADE if i else RUBY, normal=f)
    w.part = "ice cream"; c = np.array([-660.0, 440.0, 640.0])
    c = np.array([-665.0, 400.0, 655.0])
    for m in range(5):
        w.ring(c - UP * 30 * m, UP, 48 - 10 * m, 28, 13, max(7, 14 - 2 * m), GOLD)
    for m in range(4):
        w.ring(c + UP * (30 + 25 * m), W.unit(UP + X * 0.15 * (-1) ** m), 54 - 13 * m, 23, 26, max(7, 15 - 3 * m), W.BLUE)
    w.plate(c + np.array([34.0, 104, 20]), Z, W.unit(UP + X * 0.4), (24, 22, 110), RUBY)
    for q in range(5):
        w.plate(c + np.array([20.0 * (q - 2), -70 - 26 * (q % 3), 50]), Z, UP, (14, 13, 40), W.BLUE)
    w.part = "water from a hose"; p0 = np.array([760.0, 330.0, 560.0]); w.rod([p0 + np.array([90.0, 150, -60]), p0 + np.array([30.0, 60, 0]), p0], 34, 34, 44, RUBY, normal=Z); w.ring(p0 - np.array([14.0, 22, 0]), W.unit(np.array([0.5, 0.8, 0])), 24, 30, 14, 9, GOLD)
    for q in range(3):
        w.rod([p0 + np.array([-30.0 - (70 + 40 * q) * t, -40 - 560 * t * t, 60 * t + 24 * q]) for t in np.linspace(0, 1, 11)], 9, 9, 42, W.BLUE, normal=Z)
    w.part = "pigeon"; c = np.array([0, 660.0, 640.0]); orb(w, c, np.array([72, 46, 46]), 34, JADE, 12); h = c + np.array([62.0, 52, 12]); orb(w, h, 30, 16, W.BLUE, 10); w.plate(h + np.array([34.0, -6, 4]), UP, X, (12, 11, 26), GOLD); w.plate(h + np.array([10.0, 8, 28]), Z, UP, (9, 8, 9), RUBY); w.plate(c + np.array([-90.0, 4, 0]), UP, X, (44, 13, 66), W.BLUE); w.plate(c + np.array([-12.0, 8, 48]), Z, W.unit(X - UP * 0.2), (46, 11, 82), W.BLUE)


def build(w):
    lump(w)
    men(w)
    wet(w)
    drum(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "striped cone", "spade", "glove", "sandwich in its paper", "tin mug", "hard ball", "blade of the drum", "wall of the drum", "bolt", "wet concrete", "stone in the concrete", "splash of concrete", "wheel barrow that went in", "face looking in at the hole", "hard hat", "arm over the edge", "ice cream", "water from a hose", "pigeon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cranes", "membrane": "Itisallintheneck", "cytoplasm": ("Brick", "streams"), "sky": "Sunburst"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Thistledown", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Dachshund", "element": "Time", "count": 2},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
