"""The middle of the fair on Cobbler's Green, by the hoopla, on the first Saturday in June."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "onlyaskedtoholdit"
SEED = 5523
NAME = "He Was Only Asked to Hold Them for a Minute"
DESCRIPTION = "She said, could you just hold these for me, love, and she has gone to see a man about some change. The core is the hedgehog. He has got nineteen balloons. He has never been trusted with anything before, and he is very honoured, and he has not breathed since ten past two. The whole fair has stopped to look. The organ has stopped. The man on the coconuts is standing there with a coconut. A mother has put both hands over her little boy's ears. There were twenty balloons to begin with. That was a yellow one, and it was at the very start, when he looked up to say thank you. He has five thousand spines, and he has told all of them to lie down, and most of them are trying. There is a bit of a wind getting up. There is also a wasp. Everybody is thinking the same thing and nobody is going to say it. He can feel a sneeze, a long way off, like a train."
ORIGIN = {
    "maker": "the wasp",
    "today": "who has just arrived",
    "needs": "a hedgehog's face with a long nose that turns up, round frightened eyes and small ears, rows of spines that lie back over his head and stand up at the sides, two small paws that hold on to a bunch of strings, nineteen balloons with knots that lean and jostle all round him, the skin of the one that went, two striped stalls that run away on both sides with scalloped awnings and prizes on shelves, coconuts on posts, a wasp with stripes, a row of small people with round mouths, a helter skelter, a big wheel with seats and trodden grass",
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
def hedgehog(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "frightened eye"
    for e in (-1, 1):
        p = f(158.0 * e, 76.0, 540); g = W.unit(p + Z * 320); w.plate(p + g * 20 + UP * 8, g, UP, (34, 18, 32), RUBY); w.ring(p + g * 6, g, 52, 22, 48, 14, W.BLUE); w.ring(p, g, 88, 22, 20, 18, JADE)
    w.part = "nose of the hedgehog"; orb(w, np.array([0, -20.0, 800.0]), 34, 18, RUBY, 12); w.part = "long nose"
    for m in range(6):
        w.ring(np.array([0, -112.0 + 14 * m, 540.0 + 44 * m]), W.unit(np.array([0, 0.3, 1.0])), 124 - 17 * m, 46, 16, 16 - m, GOLD)
    w.part = "mouth holding its breath"; w.rod([np.array([-62.0, -196.0, 566.0]), np.array([0, -210.0, 590.0]), np.array([62.0, -196.0, 566.0])], 17, 18, 36, RUBY, normal=Z); w.part = "ear"
    for e in (-1, 1):
        p = f(292.0 * e, 296.0, 535); g = W.unit(p + Z * 260); w.ring(p, g, 48, 22, 30, 12, GOLD); w.ring(p - g * 4, g, 17, 12, 28, 7, RUBY)
    w.part = "paw"; c = np.array([0, -300.0, 660.0])
    for e in (-1, 1):
        w.rod([np.array([230.0 * e, -420.0, 420.0]), np.array([190.0 * e, -400.0, 560.0]), c + np.array([50.0 * e, -30, 0])], 62, 56, 46, GOLD, normal=UP)
        for q in range(3):
            w.plate(c + np.array([26.0 * e, 24 - 26 * q, 24]), Z, X, (22, 26, 48), GOLD)
    w.part = "face of the hedgehog"
    for m in range(14):
        b = -1.35 + 0.186 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)])
            if d[2] > 0.42 and d[1] < 0.72:
                w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (86, 11, 2 * math.pi * R / n - 6), GOLD)
            else:
                w.part = "spine"; lie = 0.30 if d[1] > 0.2 else 0.12; o = W.unit(d - Z * lie + UP * 0.10); s = d * 486
                for k in range(-1, 2):
                    t = np.array([-math.sin(a), 0, math.cos(a)]); u = s + t * 34 * k; w.rod([u, u + o * 100, u + o * (184 + 40 * (k == 0))], 29, 22, 62, RUBY if (k + q + m) % 2 else JADE, normal=t, taper=lambda t: 1 - 0.75 * t)
                w.part = "face of the hedgehog"


B = [(-470, 300, 610, 0), (-300, 480, 590, 1), (-90, 560, 560, 2), (130, 540, 600, 0), (330, 440, 610, 3), (490, 260, 600, 2), (-610, 130, 560, 3), (620, 80, 560, 1),
     (-560, 520, 380, 2), (-360, 700, 360, 3), (-120, 780, 330, 1), (110, 760, 380, 3), (340, 680, 380, 2), (560, 500, 380, 0), (-720, 330, 330, 1), (730, 300, 330, 3), (-250, 890, 90, 0), (20, 950, 60, 2), (280, 880, 100, 1)]


def balloons(w):
    hold = np.array([0, -270.0, 690.0])
    for k, (x, y, z, t) in enumerate(B):
        c = np.array([float(x), float(y), float(z)]); s = 1.0 if z > 500 else 1.12; T = (RUBY, JADE, GOLD, W.BLUE)[t]; w.part = "balloon"; orb(w, c, np.array([74, 90, 74]) * s, int(58 * s), T, 11); u = W.unit(hold - c + np.array([0, -300.0, 0])); w.part = "knot of a balloon"; b = c - UP * 102 * s; w.ring(b, UP, 9, 15, 11, 7, T); w.part = "string"
        if k < 16:
            m = (b + hold) / 2 + np.array([x * 0.22, -60.0, 70.0]); P = [b - UP * 10, m, hold + np.array([x * 0.03, 0, 0])]
            if min(np.linalg.norm(p) for p in P) > 560:
                w.rod(P, 7, 7, 58, W.BLUE, normal=Z)
    w.part = "string"
    for q in range(5):
        w.rod([hold + np.array([-24.0 + 12 * q, -70, 0]), hold + np.array([-44.0 + 22 * q, -160, 14 + 6 * (q % 2)])], 8, 8, 44, W.BLUE, normal=Z)
    w.part = "skin of the one that went"; c = np.array([-250.0, -420.0, 710.0])
    for q in range(7):
        a = 2 * math.pi * q / 7 + 0.3; o = np.array([math.cos(a), math.sin(a) * 0.6, math.sin(a) * 0.5]); w.plate(c + o * (30 + 14 * (q % 3)), W.unit(Z + o * 0.4), W.unit(o), (24, 6, 44 + 12 * (q % 2)), GOLD)
    w.part = "wasp"; c = np.array([330.0, -110.0, 760.0]); g = W.unit(np.array([-0.85, 0.1, 0.3]))
    for m in range(6):
        w.ring(c - g * 17 * m, g, (15, 20, 24, 23, 17, 8)[m], 15, 12, (9, 10, 11, 10, 9, 6)[m], GOLD if m % 2 == 0 else RUBY)
    orb(w, c + g * 28, 17, 9, GOLD, 8); w.plate(c - g * 104, UP, g, (6, 6, 24), W.BLUE)
    for e in (-1, 1):
        w.plate(c - g * 20 + UP * 44 + Z * 22 * e, W.unit(Z * e + UP * 0.3), W.unit(UP - g * 0.5), (26, 5, 70), W.BLUE); w.plate(c + g * 40 + UP * 14 + Z * 9 * e, UP, W.unit(g + UP), (5, 5, 26), RUBY)


def fair(w):
    for e in (-1, 1):
        for q in range(7):
            z = 520.0 - 180 * q; p = np.array([850.0 * e, 0, z])
            if np.linalg.norm(p) > 1060:
                continue
            w.part = "awning"; y = 150.0
            for m in range(3):
                for k in (-1, 1):
                    w.plate(np.array([(770.0 + 56 * m) * e, y + 40 * m, z + 45 * k]), W.unit(np.array([-0.55 * e, 0.8, 0])), Z, (66, 13, 84), RUBY if (q + (k > 0)) % 2 else W.BLUE)
            for k in (-1, 1):
                w.ring(np.array([738.0 * e, y - 46, z + 45 * k]), X, 20, 11, 28, 9, RUBY if (q + (k > 0)) % 2 else W.BLUE)
            w.part = "counter"; w.plate(np.array([820.0 * e, -260.0, z]), UP, Z, (110, 18, 172), GOLD)
            for m in range(3):
                w.plate(np.array([772.0 * e, -330.0 - 72 * m, z]), X, Z, (66, 16, 172), JADE if (m + q) % 2 else W.BLUE)
            w.part = "coconut on a post" if q % 2 else "prize on the shelf"
            if q % 2:
                for k in (-1, 1):
                    c = np.array([820.0 * e, -150.0, z + 44 * k]); w.rod([c - UP * 96, c - UP * 40], 18, 18, 30, W.BLUE, normal=X); orb(w, c, 34, 17, GOLD, 10)
            else:
                for k in (-1, 0, 1):
                    c = np.array([840.0 * e, -30.0 - 70 * (k == 0), z + 52 * k]); orb(w, c, 24, 11, JADE if k else RUBY, 9); orb(w, c + UP * 36, 17, 8, JADE if k else RUBY, 8)
    w.part = "person with a round mouth"
    for q in range(10):
        x = -560.0 + 124 * q; z = 600.0 - 0.0010 * x * x if abs(x) > 230 else 0
        if not z:
            continue
        h = np.array([x, -440.0 + 14 * (q % 2), z + 30]); f = W.unit(np.array([-x * 0.5, 420.0, 200.0])); s = W.unit(np.cross(UP, f)); orb(w, h, 32, 16, GOLD, 9); w.ring(h + f * 34 - UP * 4, f, 9, 9, 8, 7, RUBY)
        for m in range(2):
            w.ring(h - UP * (44 + 28 * m), UP, 25 + 5 * m, 26, 13, 9, (RUBY, JADE, W.BLUE)[q % 3])
        w.ring(h + UP * 20 - f * 8, UP, 26, 14, 14, 9, (JADE, W.BLUE, RUBY)[q % 3])
    w.part = "helter skelter"; c = np.array([-430.0, -160.0, -640.0])
    for m in range(8):
        w.ring(c + UP * (60 * m - 200), UP, 104 - 9 * m, 55, 16, 14 - m // 2, RUBY if m % 2 else W.BLUE)
    for q in range(26):
        a = 0.62 * q; r = 158 - 3.4 * q; w.plate(c + np.array([math.cos(a) * r, -230 + 17.5 * q, math.sin(a) * r]), W.unit(UP + 0.3 * np.array([-math.cos(a), 0, -math.sin(a)])), np.array([-math.sin(a), 0.12, math.cos(a)]), (44, 12, 0.62 * r * 0.95), GOLD)
    w.part = "big wheel"; c = np.array([420.0, 100.0, -650.0]); w.ring(c, Z, 230, 20, 22, 32, JADE)
    for q in range(12):
        a = math.pi * q / 6; d = np.array([math.cos(a), math.sin(a), 0]); w.rod([c + d * 24, c + d * 218], 10, 10, 64, W.BLUE, normal=Z); p = c + d * 262
        if np.linalg.norm(p) < 1080:
            w.part = "seat of the wheel"; w.plate(p - UP * 14, UP, X, (40, 11, 50), RUBY); w.plate(p + UP * 6 - Z * 18, Z, X, (34, 9, 50), RUBY); w.part = "big wheel"
    r = np.random.default_rng(12); w.part = "trodden grass"
    for q in range(150):
        a = r.uniform(0, 2 * math.pi); R = 860 * math.sqrt(r.uniform(0.05, 1)); p = np.array([R * math.cos(a), -590.0 + r.uniform(-8, 8), R * math.sin(a)])
        if np.linalg.norm(p) < 1070 and p[2] < 640:
            w.rod([p, p + np.array([r.uniform(-24, 24), 46.0, r.uniform(-24, 24)])], 17, 8, 26, JADE, normal=Z, taper=lambda t: 1 - 0.6 * t)


def build(w):
    hedgehog(w)
    balloons(w)
    fair(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "frightened eye", "nose of the hedgehog", "long nose", "mouth holding its breath", "ear", "paw", "face of the hedgehog", "spine", "balloon", "knot of a balloon", "string", "skin of the one that went", "wasp", "awning", "counter", "coconut on a post", "prize on the shelf", "person with a round mouth", "helter skelter", "big wheel", "seat of the wheel", "trodden grass")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Weighingscales", "membrane": "Streetparty", "cytoplasm": ("Partytrick", "streams"), "sky": "Merrygorounds"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
