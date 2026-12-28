"""The window of Marchmont and Daughters, Evening Wear, seen from inside it, at a quarter past seven."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "untilsix"
SEED = 5548
NAME = "They Are Not Allowed to Move Until Six"
DESCRIPTION = "The core is the policeman's lamp. It has come up to the glass and it has stopped. It was a very good evening, up to now. The shop shuts at six, and Miss Marchmont puts out the lights, and she counts to ten on the stairs because she knows, and then everybody can sit down. Bernard had got as far as taking his head off. Celia was pouring the tea. The two at the back had been dancing, and they have stopped on one leg each, and it is not a good leg. There is a hand of cards on the floor and the little one was winning. Nobody has moved for four minutes. They have not got any faces, but you can see how they feel. Constable Dunn has looked at Bernard, and he has looked at what Bernard is holding, and he has written something down, and he has crossed it out. A drop of tea is hanging on the end of the pot."
ORIGIN = {
    "maker": "Constable Dunn",
    "today": "who has crossed it out",
    "needs": "a big round lamp behind a shop window with a gold frame and small panes at the top, the word SALE on the glass from the back, a policeman's helmet over the lamp, a blind with a fringe, dummies with plain round heads and no faces in long coats and evening dress, one who holds his own head, one who pours tea, two who were dancing, a small one with cards on the floor, a tea table, hats on stands, a gramophone with a horn, price cards on strings and a floor in squares",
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
GROUND = -600.0


def lantern(w):
    w.part = "beam of the lamp"
    for q in range(16):
        a = 2 * math.pi * (q + 0.5) / 16; d = np.array([math.cos(a), math.sin(a), 0]); w.plate(d * 300 + Z * 404, W.unit(d * 300 + Z * 404), d, (30, 12, 120 if q % 2 else 84), W.BLUE)
    w.part = "ring of the lamp"
    for r, k, t in ((120.0, 34, W.BLUE), (415.0, 60, RUBY)):
        w.ring(np.array([0, 0, math.sqrt(512 ** 2 - r * r)]), Z, r, k, 30, max(16, int(r / 11)), t)
    w.part = "lamp"
    for m in range(14):
        b = -1.35 + 0.207 * m; R = 486 * math.cos(b); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)]); w.plate(d * 478, d, np.array([-math.sin(a), math.cos(a), 0]), (92, 11, 2 * math.pi * R / n - 6), GOLD if m > 6 else JADE)
    w.part = "helmet of the policeman"; c = np.array([0, 520.0, -60.0])
    for m in range(5):
        w.ring(c + UP * 46 * m, UP, 150 * math.sqrt(1 - (m / 5.4) ** 2) + (34 if m == 0 else 0), 44, 22, 17 - 2 * m, JADE if m != 1 else W.BLUE)
    orb(w, c + UP * 244, 22, 10, W.BLUE, 9); w.plate(c + np.array([0, 78.0, 156]), Z, UP, (60, 13, 74), W.BLUE)


def glass(w):
    w.part = "letter"; write_(w, "SALE", np.array([0, 560.0, 300.0]), -Z, UP, 21, 18, W.BLUE); w.part = "frame of the shop window"
    for e in (-1, 1):
        w.rod([np.array([760.0 * e, y, 240.0]) for y in (-560.0, -280.0, 0.0, 280.0, 560.0)], 58, 50, 92, GOLD, normal=Z)
    for y in (440.0, 690.0):
        w.rod([np.array([x, y, 240.0]) for x in (-740.0, -370.0, 0.0, 370.0, 740.0)], 40, 44, 92, GOLD, normal=Z)
    for x in (-500.0, 500.0):
        w.rod([np.array([x, 470.0, 240.0]), np.array([x, 660.0, 240.0])], 24, 30, 60, GOLD, normal=Z)
    w.part = "fringe of the blind"
    for q in range(17):
        x = -680.0 + 85 * q; p = np.array([x, 728.0, 420.0])
        if np.linalg.norm(p) < 1060:
            w.plate(p, Z, UP, (58, 14, 66), RUBY if q % 2 else W.BLUE)


def dummy(w, c, f, k, t, coat, head=True):
    """A shop dummy with its middle at C, looking along F; gives the place of the neck."""
    s = W.unit(np.cross(UP, f)); w.part = "head with no face"; h = c + UP * 220 * k
    if head:
        orb(w, h, np.array([42, 54, 44]) * k, 22, W.BLUE, 11)
    w.part = "neck"; w.ring(c + UP * 158 * k, UP, 17 * k, 30 * k, 12 * k, 8, GOLD); w.part = coat
    for m in range(4):
        w.ring(c + UP * (116 - 38 * m) * k, UP, (58, 64, 52, 46)[m] * k, 35 * k, 16 * k, 13, t)
    for m in range(5):
        w.ring(c - UP * (38 + 44 * m) * k, UP, (56, 68, 80, 92, 104)[m] * (k if coat == "evening dress" else k * 0.62), 41 * k, 15 * k, 11 + m, t if m % 2 == 0 or coat != "evening dress" else W.BLUE)
    w.part = "front of a shirt"; w.plate(c + UP * 88 * k + f * 74 * k, f, UP, (34 * k, 11, 84 * k), W.BLUE if t != W.BLUE else GOLD)
    return h, s


def arm(w, *P):
    w.part = "arm of a dummy"; w.rod([np.array(p, float) for p in P], 25, 24, 48, W.BLUE, normal=Z)


def party(w):
    c = np.array([-520.0, -290.0, 560.0]); f = W.unit(np.array([0.45, 0, 0.9])); h, s = dummy(w, c, f, 1.15, JADE, "long coat", False); g = c + np.array([70.0, 10.0, 130.0]); w.part = "head that he holds"; orb(w, g, np.array([44, 56, 46]), 22, GOLD, 11); w.ring(g + UP * 44, UP, 58, 14, 24, 13, RUBY); w.ring(g + UP * 76, UP, 38, 50, 14, 10, RUBY); arm(w, c + s * 72 + UP * 118, c + s * 112 + UP * 40 + f * 30, g + X * 40 - UP * 24); arm(w, c - s * 72 + UP * 118, c - s * 112 + UP * 40 + f * 30, g - X * 44 - UP * 24)
    c = np.array([500.0, -300.0, 580.0]); f = W.unit(np.array([-0.55, 0, 0.8])); h, s = dummy(w, c, f, 1.12, RUBY, "evening dress"); p = np.array([330.0, -190.0, 690.0]); arm(w, c - s * 70 + UP * 116, c - s * 118 + UP * 84 + f * 40, p + np.array([48.0, 10, -10])); arm(w, c + s * 70 + UP * 116, c + s * 126 + UP * 50, c + s * 92 - UP * 10 + f * 50); w.part = "tea pot"; orb(w, p, np.array([44, 36, 40]), 18, GOLD, 10); w.rod([p + np.array([-38.0, -6, 0]), p + np.array([-74.0, 10, 0]), p + np.array([-94.0, 30, 0])], 16, 15, 28, GOLD, normal=Z); w.ring(p + UP * 40, UP, 17, 14, 14, 8, GOLD); w.part = "drop of tea"; w.plate(p + np.array([-100.0, -6, 0]), Z, UP, (13, 13, 30), RUBY); w.part = "tea table"; q0 = np.array([220.0, -430.0, 690.0])
    for m in range(2):
        w.ring(q0, UP, 34 + 52 * m, 16, 48, 9 + 6 * m, W.BLUE)
    w.rod([q0 - UP * 24, q0 - UP * 90, q0 - UP * 150], 24, 24, 48, GOLD, normal=Z); w.part = "cup"
    for x in (-50.0, 26.0):
        w.ring(q0 + np.array([x, 28, 10]), UP, 18, 26, 10, 8, RUBY); w.ring(q0 + np.array([x, 13, 10]), UP, 27, 8, 14, 9, GOLD)
    c = np.array([690.0, -120.0, 180.0]); h, s = dummy(w, c, W.unit(np.array([-0.2, 0, 1.0])), 1.05, JADE, "evening dress"); arm(w, c + X * 66 + UP * 118, c + X * 130 + UP * 190, c + X * 150 + UP * 290); arm(w, c - X * 66 + UP * 118, c - X * 150 + UP * 120, c - X * 200 + UP * 190)
    c = np.array([-720.0, -120.0, 150.0]); h, s = dummy(w, c, W.unit(np.array([0.2, 0, 1.0])), 1.05, RUBY, "long coat"); arm(w, c - X * 66 + UP * 118, c - X * 130 + UP * 190, c - X * 120 + UP * 290); arm(w, c + X * 66 + UP * 118, c + X * 150 + UP * 120, c + X * 190 + UP * 200); w.part = "leg in the air"; w.rod([c - UP * 200, c - UP * 260 + X * 50, c - UP * 230 + X * 160], 36, 34, 52, JADE, normal=Z)
    c = np.array([-190.0, -500.0, 700.0]); w.part = "head with no face"; orb(w, c + UP * 118, np.array([30, 37, 31]), 14, W.BLUE, 9); w.part = "long coat"
    for m in range(3):
        w.ring(c + UP * (62 - 34 * m), UP, 34 + 10 * m, 31, 14, 10, GOLD)
    w.part = "card"
    for q in range(4):
        o = c + np.array([54.0 + 15 * q, 66 - 4 * q, 62.0 + 6 * q]); w.plate(o, W.unit(Z + X * 0.2 * (q - 2)), W.unit(UP + X * 0.24 * (q - 1.5) * -1), (28, 6, 46), RUBY if q % 2 else W.BLUE)
    for q in range(5):
        w.plate(np.array([-70.0 + 46 * q, GROUND + 22, 730.0 + 22 * (q % 2)]), UP, W.unit(np.array([0.3 * (q - 2), 0, 1.0])), (34, 7, 50), RUBY if q % 2 else W.BLUE)


def shop(w):
    w.part = "horn of the gramophone"; d = W.unit(np.array([-0.55, 0.45, 0.6]))
    c = np.array([800.0, -180.0, 440.0])
    for m in range(5):
        w.ring(c + d * 40 * m, d, 18 + 7 * m + 3.2 * m * m, 40, 13, 9 + 2 * m, GOLD)
    w.part = "gramophone"
    for i in range(3):
        w.plate(np.array([740.0 + 62 * i, -290.0, 480.0]), Z, UP, (96, 16, 58), RUBY)
    w.ring(np.array([800.0, -232.0, 430.0]), UP, 52, 12, 44, 13, JADE); w.part = "hat on a stand"
    for q, (x, y, z, t) in enumerate(((-850.0, -60.0, 440.0, RUBY), (-790.0, 130.0, 480.0, JADE), (800.0, 190.0, 470.0, GOLD))):
        o = np.array([x, y, z]); w.ring(o, UP, 66, 13, 36, 14, t)
        for m in range(2):
            w.ring(o + UP * (24 + 28 * m), UP, 42 - 4 * m, 28, 14, 11, t if m else W.BLUE)
        w.rod([o - UP * 20, o - UP * 90, o - UP * 170], 13, 13, 50, W.BLUE, normal=Z)
    w.part = "price card"
    for q in range(5):
        o = np.array([-440.0 + 220 * q, 400.0 - 50 * (q % 2), 610.0])
        if q == 2:
            continue
        w.plate(o, W.unit(Z + X * 0.2 * (-1) ** q), UP, (92, 9, 60), W.BLUE); w.plate(o + Z * 12, W.unit(Z + X * 0.2 * (-1) ** q), X, (12, 8, 54), RUBY); w.rod([o + UP * 40, o + UP * 130, o + UP * 230], 6, 6, 48, GOLD, normal=Z)
    w.part = "side of the shop"
    for e in (-1, 1):
        for i in range(6):
            for j in range(9):
                p = np.array([960.0 * e, GROUND + 60 + 118 * j, 440.0 - 118 * i])
                if np.linalg.norm(p) < 1075:
                    w.plate(p, X, UP, (112, 16, 112), RUBY if (i % 2) == 0 else JADE)
    w.part = "square of the floor"
    for i in range(-7, 8):
        for j in range(8):
            p = np.array([i * 116.0, GROUND, 820.0 - 116 * j])
            if 560 < np.linalg.norm(p) < 1075:
                w.plate(p, UP, X, (110, 15, 110), W.BLUE if (i + j) % 2 else GOLD)


def build(w):
    lantern(w)
    glass(w)
    party(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "beam of the lamp", "ring of the lamp", "lamp", "helmet of the policeman", "letter", "frame of the shop window", "fringe of the blind", "head with no face", "neck", "long coat", "evening dress", "front of a shirt", "arm of a dummy", "head that he holds", "tea pot", "drop of tea", "tea table", "cup", "leg in the air", "card", "horn of the gramophone", "gramophone", "hat on a stand", "price card", "side of the shop", "square of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Stitches", "cytoplasm": ("Moth", "streams"), "sky": "Windowopen"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
