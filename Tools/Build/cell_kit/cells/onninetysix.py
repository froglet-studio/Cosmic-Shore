"""The inside of the big bass drum, at the back of the orchestra, in the slow movement."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "onninetysix"
SEED = 5454
NAME = "He Comes In on Ninety Seven"
DESCRIPTION = "There is a family of mice in here. It is a very nice drum. It is dry, and there is a lot of room, and for nearly all of the evening nothing happens. But there is one bang. It is in the slow movement. He sits there with the stick on his knee and he counts ninety six bars, and then he does it. The core is the stick. That is the soft end. They have been keeping count too, on the wall, in fives, and it is ninety four now. Everything that can fall has been tied on. The cups are down. The baby has got his ear muffs on. Grandmother is under the bed, and she has been there since sixty. He was early once, in Leeds, and nobody in here has ever really got over it."
ORIGIN = {
    "maker": "Grandmother",
    "today": "who has been there since sixty",
    "needs": "the soft end of a drum stick in tufts of wool with stitches round it and a handle going back, a drum from the inside in long staves with hoops and rods and screws, scratches on the wall in fives, seven mice with their paws in their ears, a baby in a cradle with ear muffs, four beds in a row with blankets, a grandmother's tail coming out from under one, a table tied down with string, cups on hooks, a dresser with plates, a stove made out of a tin, a line of washing, a clock with a pillow round it, and a small dog who likes the bang",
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
def stick(w):
    r = np.random.default_rng(96); w.part = "stitches round the stick"
    for q in range(44):
        a = 2 * math.pi * q / 44; d = W.unit(np.array([math.cos(a), math.sin(a), 0.22])); w.plate(d * 566, d, W.unit(np.cross(d, Z) + Z * 0.8 * (-1) ** q), (16, 13, 74), RUBY)
    w.part = "tuft of wool"; N = 250
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), q * math.sin(a), v])
        if abs(v - 0.22) < 0.07:
            continue
        s = W.unit(np.cross(d, UP) + 0.01 * X); u = np.cross(d, s)
        for m in range(3):
            b = 2 * math.pi * m / 3 + i; g = W.unit(d + (s * math.cos(b) + u * math.sin(b)) * 0.62); w.plate(d * 520 + (s * math.cos(b) + u * math.sin(b)) * 24 + d * r.uniform(-6, 26), W.unit(np.cross(g, d)), g, (22, 13, r.uniform(56, 88)), W.BLUE if (i + m) % 5 else GOLD)
    w.part = "felt under the wool"
    for i in range(300):
        v = 1 - 2 * (i + 0.5) / 300; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), q * math.sin(a), v]); w.plate(d * 466, d, W.unit(np.cross(d, UP) + 0.01 * X), (68, 13, 70), W.BLUE)


def drum(w):
    n = 30; R = 830; w.part = "hoop of the drum"
    for z in (600.0, -640.0):
        for m in range(2):
            for q in range(n):
                a = 2 * math.pi * (q + 0.5 * m) / n; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(o * (R + 34 * m) + Z * (z + (50 * m if z > 0 else -50 * m)), o, np.array([-o[1], o[0], 0]), (50, 34, 2 * math.pi * R / n - 6), RUBY if m else GOLD)
    w.part = "stave of the drum"
    for q in range(n):
        a = 2 * math.pi * (q + 0.5) / n; o = np.array([math.cos(a), math.sin(a), 0])
        for k in range(8):
            z = 516.0 - 142 * k
            if (q * 5 + k * 3) % 11 == 0:
                continue
            w.plate(o * (R + 8 * (q % 2)) + Z * z, o, Z, (118 if q % 2 else 60, 22, 134), JADE if q % 2 else GOLD)
    w.part = "rod with a screw"
    for q in range(10):
        a = 2 * math.pi * (q + 0.25) / 10; o = np.array([math.cos(a), math.sin(a), 0]); w.rod([o * 930 + Z * 560, o * 930 - Z * 540], 18, 18, 96, W.BLUE, normal=o); w.ring(o * 915 + Z * 600, Z, 26, 34, 14, 8, RUBY)


def folkmouse(w, c, f, T, k=1.0, dog=False):
    """Paws in its ears."""
    c = np.array(c, float); f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); orb(w, c + UP * 36 * k, np.array([27, 38, 25]) * k, 18, T, 10); h = c + UP * 92 * k + f * 6; orb(w, h, 27 * k, 16, T, 9); w.plate(h + f * 38 * k - UP * 4, f, UP, (11, 18, 11), RUBY)
    for e in (-1, 1):
        w.plate(h + f * 25 * k + s * 12 * e * k + UP * 9, f, UP, (7, 9, 10), RUBY if T != RUBY else GOLD)
        if dog:
            w.plate(h + s * 30 * e * k - UP * 2, s, W.unit(UP * -1 + s * 0.3 * e), (22, 10, 42), GOLD)
        else:
            w.ring(h + s * 27 * e * k + UP * 26 * k, f, 20 * k, 9, 12 * k, 9, T); w.rod([c + s * 24 * e * k + UP * 50 * k, c + s * 60 * e * k + UP * 66 * k + f * 10, h + s * 40 * e * k + UP * 12 * k + f * 14], 10 * k, 10 * k, 22, T, normal=f)
    w.rod([c - f * 22 + UP * 10, c - f * 60 + s * 30 + UP * 6, c - f * 60 + s * 80 + UP * 26], 7, 7, 26, RUBY if T != RUBY else GOLD, normal=UP)


def home(w):
    for i, (c, f, T, k) in enumerate((([-330.0, -640.0, 520.0], [0.5, 0, 1.0], JADE, 1.35), ([-170.0, -665.0, 610.0], [0.2, 0, 1.0], GOLD, 1.15), ([-20.0, -680.0, 560.0], [0, 0, 1.0], W.BLUE, 1.0), ([110.0, -680.0, 630.0], [-0.2, 0, 1.0], JADE, 0.95), ([240.0, -665.0, 570.0], [-0.3, 0, 1.0], RUBY, 1.2), ([-560.0, -440.0, 600.0], [0.8, 0.1, 1.0], RUBY, 1.2))):
        w.part = "mouse with paws in its ears"; folkmouse(w, c, f, T, k)
    w.part = "small dog who likes the bang"; folkmouse(w, [360.0, -640.0, 640.0], [-0.3, 0, 1.0], W.BLUE, 1.1, True)
    w.part = "bed with a blanket"
    for q in range(4):
        a = -0.28 + 0.36 * q; o = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-o[1], o[0], 0]); c = o * 735 + Z * (420 - 60 * q); w.plate(c, -o, Z, (120, 14, 230), GOLD); w.plate(c - o * 30 - Z * 30, -o, Z, (112, 34, 150), (RUBY, JADE, W.BLUE, RUBY)[q]); w.plate(c - o * 30 + Z * 82, -o, t, (44, 26, 92), W.BLUE)
        for e in (-1, 1):
            w.plate(c - o * 34 + Z * 116 * e, Z, t, (76, 12, 118), GOLD)
    w.part = "tail of a grandmother"; w.rod([np.array([690.0, -300.0, 560.0]), np.array([640.0, -340.0, 640.0]), np.array([560.0, -330.0, 690.0]), np.array([520.0, -260.0, 710.0])], 15, 15, 28, RUBY, normal=UP)
    w.part = "cradle"; c = np.array([500.0, -500.0, 660.0]); g = W.unit(np.array([-0.5, 0, 1.0])); s = np.cross(UP, g)
    for e in (-1, 1):
        w.plate(c + s * 44 * e, W.unit(s * e - UP * 0.4), g, (60, 11, 128), GOLD); w.rod([c - UP * 52 + g * 50 * e - s * 60, c - UP * 66 + g * 50 * e, c - UP * 52 + g * 50 * e + s * 60], 13, 13, 34, RUBY, normal=g)
    w.plate(c - UP * 20, UP, g, (70, 11, 120), GOLD); w.part = "baby in ear muffs"; h = c + UP * 26 + g * 30; orb(w, h, 27, 18, JADE, 9)
    for e in (-1, 1):
        w.ring(h + s * 38 * e, s, 13, 14, 25, 8, RUBY)
    for q in range(5):
        a = 0.45 + 0.56 * q; w.plate(h + (s * math.cos(a) + UP * math.sin(a)) * 40, W.unit(s * math.cos(a) + UP * math.sin(a)), W.unit(-s * math.sin(a) + UP * math.cos(a)), (9, 8, 21), RUBY)
    w.plate(c - g * 24 + UP * 6, UP, g, (62, 30, 60), W.BLUE)


def wall(w):
    w.part = "scratches in fives"
    for k in range(19):
        a = 2.02 + 0.105 * (k % 10); z = 520.0 if k < 10 else 360.0; o = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-o[1], o[0], 0]); c = o * 800 + Z * z; m = 4
        for q in range(4):
            w.plate(c + t * (14 * q - 21), -o, Z, (7, 9, 100), W.BLUE)
        if k < 18:
            w.plate(c - o * 10, -o, W.unit(t + Z * 0.9), (8, 8, 92), RUBY)
    w.part = "table tied down"; c = np.array([-690.0, -150.0, 480.0]); o = W.unit(np.array([c[0], c[1], 0])); t = np.array([-o[1], o[0], 0]); w.plate(c - o * 0, -o, Z, (150, 14, 210), GOLD)
    for i in (-1, 1):
        for j in (-1, 1):
            w.plate(c + o * 46 + t * 58 * i + Z * 86 * j, t, o, (15, 15, 76), GOLD)
        w.rod([c - o * 14 + t * 80 * i, c + o * 30 + t * 130 * i, c + o * 90 + t * 160 * i], 7, 7, 34, RUBY, normal=Z)
    w.part = "cup on a hook"
    for q in range(6):
        a = 0.98 + 0.13 * q; o = np.array([math.cos(a), math.sin(a), 0]); c = o * 735 + Z * 600; w.ring(c, W.unit(Z + UP * 0.3), 26, 34, 9, 10, (JADE, W.BLUE, GOLD)[q % 3]); w.ring(c + X * 38, Z, 13, 8, 7, 7, (JADE, W.BLUE, GOLD)[q % 3]); w.plate(c + o * 46, Z, o, (8, 8, 32), RUBY)
    w.part = "dresser with plates"; a = 2.95; o = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-o[1], o[0], 0]); c = o * 760 + Z * 250
    for m in range(4):
        w.plate(c - o * 14 + Z * (84 - 56 * m), Z, t, (44, 10, 210), GOLD)
        if m < 3:
            for q in range(4):
                w.ring(c - o * 14 + Z * (57 - 56 * m) + t * (50 * q - 75), -o, 17, 9, 15, 9, W.BLUE if (q + m) % 2 else JADE)
    w.part = "stove out of a tin"; c = np.array([-500.0, 520.0, 520.0]); o = W.unit(np.array([c[0], c[1], 0]));
    for m in range(3):
        w.ring(c + o * (38 * m - 20), o, 60, 34, 14, 14, RUBY if m != 1 else W.BLUE)
    w.rod([c - o * 40, c - o * 110 + Z * 20, c - o * 130 - Z * 80], 26, 26, 34, GOLD, normal=Z); w.part = "washing on a line"; w.rod([np.array([-330.0, 700.0, 640.0]), np.array([0.0, 655.0, 690.0]), np.array([330.0, 700.0, 640.0])], 7, 7, 60, RUBY, normal=UP)
    for q in range(7):
        x = -240.0 + 80 * q; w.plate(np.array([x, 618.0 + 0.0004 * x * x, 688.0]), W.unit(Z + X * 0.1 * (-1) ** q), UP, (50, 9, 62 - 14 * (q % 2)), (JADE, W.BLUE, RUBY, GOLD)[q % 4])
    w.part = "clock with a pillow round it"; c = np.array([640.0, 480.0, 520.0]); f = W.unit(np.array([-0.5, -0.4, 1.0])); w.ring(c, f, 52, 12, 24, 16, GOLD); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c + u * 16 + f * 4, f, u, (8, 8, 40), RUBY); w.plate(c + s * 14 + f * 4, f, s, (8, 8, 30), RUBY); w.ring(c - f * 6, f, 92, 40, 38, 16, W.BLUE)


def build(w):
    stick(w)
    home(w)
    wall(w)
    drum(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stitches round the stick", "tuft of wool", "felt under the wool", "hoop of the drum", "stave of the drum", "rod with a screw", "mouse with paws in its ears", "small dog who likes the bang", "bed with a blanket", "tail of a grandmother", "cradle", "baby in ear muffs", "scratches in fives", "table tied down", "cup on a hook", "dresser with plates", "stove out of a tin", "washing on a line", "clock with a pillow round it")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Drums", "membrane": "Eighthands", "cytoplasm": ("Marchpast", "rings"), "sky": "Settingthepace"}
FLORA = [
    {"species": "Cotton", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Marram", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
