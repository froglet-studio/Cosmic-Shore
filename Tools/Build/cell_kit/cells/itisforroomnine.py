"""The telephone exchange of the Hotel Splendide, down in the basement, at five past seven in the evening."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "itisforroomnine"
SEED = 5521
NAME = "It Is Always for Room Nine"
DESCRIPTION = "Splendide, good evening, will you hold. The core is Miss Octavia, who has been on the switchboard since the hotel opened. Before her they had eight girls, and there was a lot of talking. She has a receiver in every arm. Two of them are the same person, who has got lost in the building and is ringing from both ends of a corridor. One of them is the kitchen, about the fish, and she has asked them not to go into it. All the others are for room nine. It is always for room nine. She has no idea what he does. He is a very small man with a very small bag, and in eleven years he has never once picked it up. So she takes a message. She has got four thousand and six messages, in her best writing, on a spike. Tonight there was a light on the board that has never come on before. It was room nine. He said, hello, is there anything for me?"
ORIGIN = {
    "maker": "the mouse",
    "today": "who plugs in the ones at the bottom",
    "needs": "an octopus with a big round head, two wide eyes with flat pupils, a small patient mouth, a headset with a horn to talk into, freckles, eight arms with suckers that curl out in every direction and hold a telephone receiver each, two walls of a switchboard that run away from you with rows of holes and small lights, plugs with cords that cross over from one wall to the other, a desk with a bell, a spike full of messages, a cup of tea, a clock, a board with keys on hooks and pipes along the ceiling",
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
def octavia(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "wide eye"
    for e in (-1, 1):
        p = f(150.0 * e, 84.0, 540); g = W.unit(p + Z * 320); w.plate(p + g * 22, g, X, (28, 18, 90), RUBY); w.ring(p + g * 8, g, 66, 22, 46, 16, W.BLUE); w.ring(p - g * 2, g, 100, 20, 17, 20, GOLD)
        w.rod([p + g * 24 + np.array([x * e, 104.0 - 0.10 * x - 0.0016 * x * x, 0]) for x in (-74.0, -24.0, 26.0, 76.0)], 24, 20, 46, JADE, normal=g)
    w.part = "small patient mouth"; w.rod([f(-56.0, -112.0, 530), f(0, -124.0, 534), f(56.0, -112.0, 530)], 26, 22, 36, W.BLUE, normal=Z); w.part = "freckle"
    for e in (-1, 1):
        for q in range(5):
            p = f((222.0 + 34 * (q % 3)) * e, -40.0 - 36 * (q // 2) - 12 * (q % 2), 512); w.plate(p, W.unit(p), UP, (17, 9, 17), GOLD)
    w.part = "headset"
    w.rod([np.array([538.0 * math.cos(a), 538.0 * math.sin(a), 30.0]) for a in np.linspace(0.12, math.pi - 0.12, 14)], 44, 24, 78, W.BLUE, normal=Z)
    for e in (-1, 1):
        w.ring(np.array([540.0 * e, 6.0, 40.0]), X, 74, 48, 34, 15, JADE); w.ring(np.array([562.0 * e, 6.0, 40.0]), X, 30, 22, 44, 9, GOLD)
    w.rod([np.array([-552.0, -40.0, 90.0]), np.array([-500.0, -190.0, 330.0]), np.array([-330.0, -230.0, 520.0]), np.array([-160.0, -206.0, 610.0])], 20, 20, 52, W.BLUE, normal=UP); g = W.unit(np.array([0.8, 0.35, -0.3]))
    for m in range(3):
        w.ring(np.array([-140.0, -198.0, 616.0]) + g * 20 * m, g, 18 + 10 * m, 20, 10, 10, JADE)
    w.part = "head of the octopus"
    for m in range(15):
        b = -1.40 + 0.186 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (86, 11, 2 * math.pi * R / n - 6), RUBY)


def receiver(w, c, u, n, t):
    """A telephone receiver along u, that faces n."""
    w.part = "telephone receiver"; o = W.unit(np.cross(n, u)); w.rod([c - u * 62 + o * 14, c - u * 30 - o * 4, c + u * 30 - o * 4, c + u * 62 + o * 14], 30, 27, 32, t, normal=n)
    for e in (-1, 1):
        for m in range(2):
            w.ring(c + u * 74 * e + o * (18 + 20 * m), o, 20 + 8 * m, 20, 13, 9, t)


def arms(w):
    """Eight arms: root angle, then way points on the screen side."""
    A = [((330.0, -400.0, 330.0), (480.0, -470.0, 520.0), (600.0, -330.0, 650.0), (520.0, -210.0, 700.0), (440.0, -250.0, 730.0)),
         ((400.0, -330.0, 200.0), (640.0, -200.0, 400.0), (690.0, 20.0, 520.0), (600.0, 110.0, 600.0), (520.0, 60.0, 640.0)),
         ((440.0, -290.0, 40.0), (740.0, -60.0, 200.0), (740.0, 300.0, 330.0), (610.0, 420.0, 440.0), (500.0, 360.0, 520.0)),
         ((180.0, -470.0, 300.0), (260.0, -560.0, 520.0), (200.0, -450.0, 720.0), (90.0, -390.0, 790.0), (150.0, -330.0, 810.0))]
    for k, L in enumerate(A):
        for e in (-1, 1):
            P = [np.array([x * e, y + (24 if e < 0 else 0), z]) for x, y, z in L]; w.part = "arm with suckers"; Q = []
            for i in range(4):
                a, b = P[max(i - 1, 0)], P[min(i + 2, 4)]
                for s in (0.0, 0.25, 0.5, 0.75):
                    h = s * s * (3 - 2 * s); Q.append(P[i] * (1 - s) + P[i + 1] * s + ((P[i] - a) * (1 - s) - (b - P[i + 1]) * s) * s * (1 - s) * 0.5)
            Q.append(P[4]); w.rod(Q, 96, 40, 40, RUBY, normal=Z, taper=lambda t: 1 - 0.62 * t); w.part = "sucker"
            for i in range(2, 16):
                s = W.unit(Q[i + 1] - Q[i - 1]) if i < 16 else X; o = W.unit(np.cross(s, Z)); o = o if o @ (np.zeros(3) - Q[i] + Z * 600) > 0 else -o; r = 18 * (1 - 0.045 * i); w.ring(Q[i] + Z * (27 - 1.0 * i), Z, r, r * 1.15, 9, 7, GOLD)
            u = W.unit(np.array([0.35 * e, 1.0, 0.0]) if k != 3 else np.array([1.0, 0.15 * e, 0.0])); receiver(w, P[4] + Z * 34, u, Z, W.BLUE if (k + (e > 0)) % 2 else JADE)


def board(w):
    r = np.random.default_rng(4); w.part = "cord across"
    for q in range(9):
        z = 500.0 - 130 * q; y0, y1 = r.uniform(-120, 340), r.uniform(-120, 340); P = [np.array([-770.0 + 1540 * s, y0 + (y1 - y0) * s + 560 * (4 * s * (1 - s)) ** 0.7 * (0.75 if abs(z) < 420 else 0.5), z]) for s in np.linspace(0, 1, 11)]
        P = [p * (max(1.0, 640 / np.linalg.norm(p))) for p in P]
        if max(np.linalg.norm(p) for p in P) < 1090 and q % 2 == 0:
            w.rod(P, 17, 17, 62, (GOLD, JADE, W.BLUE)[q // 2 % 3], normal=Z)
    for e in (-1, 1):
        for i in range(7):
            for j in range(11):
                p = np.array([806.0 * e, 380.0 - 104 * i, 600.0 - 108 * j]); 
                if np.linalg.norm(p) > 1080:
                    continue
                n = -X * e; w.part = "hole of the switchboard"
                if (i + j) % 3 == 0:
                    w.part = "small light"; w.plate(p + n * 26, n, UP, (30, 20, 30), GOLD if i % 6 else W.BLUE)
                elif (i * 3 + j * 5) % 7 == 0:
                    w.part = "plug"; w.rod([p + n * 14, p + n * 80], 24, 24, 32, W.BLUE, normal=UP); w.rod([p + n * 90, p + n * 130 - UP * 40, p + n * 120 - UP * 120], 11, 11, 34, GOLD, normal=Z)
                else:
                    w.ring(p + n * 22, n, 20, 17, 12, 8, W.BLUE)
                w.part = "wall of the switchboard"; w.plate(p, n, UP, (98, 14, 102), JADE if i % 6 else GOLD)


def desk(w):
    w.part = "message on the spike"; c = np.array([390.0, -470.0, 640.0]); r = np.random.default_rng(3)
    for m in range(9):
        a = r.uniform(0, 3); w.plate(c + UP * (17 * m - 60), W.unit(UP + np.array([r.uniform(-0.1, 0.1), 0, 0.1])), np.array([math.cos(a), 0, math.sin(a)]), (76, 7, 96), W.BLUE if m % 3 else GOLD)
    w.part = "spike"; w.rod([c + UP * 92, c + UP * 142], 9, 9, 46, JADE, normal=Z); w.part = "bell on the desk"; c = np.array([-370.0, -480.0, 650.0])
    for m in range(4):
        w.ring(c + UP * 20 * m, UP, (56, 52, 38, 18)[m], 21, 13, (14, 13, 10, 7)[m], GOLD)
    orb(w, c + UP * 90, 9, 6, RUBY, 7); w.part = "cup of tea"; c = np.array([-500.0, -440.0, 560.0])
    for m in range(3):
        w.ring(c + UP * 24 * m, UP, 34 + 9 * m, 23, 11, 12, W.BLUE)
    w.ring(c - UP * 20, UP, 52, 10, 50, 13, RUBY); w.part = "desk"
    for q in range(11):
        for m in range(3):
            p = np.array([-500.0 + 100 * q, -590.0, 640.0 - 96 * m])
            if np.linalg.norm(p) < 1080:
                w.plate(p, UP, X, (92, 20, 96), GOLD if (q + m) % 2 else JADE)
    w.part = "clock"; c = np.array([0, 660.0, 540.0]); g = W.unit(np.array([0, -0.35, 1.0])); u = W.unit(np.cross(g, X)) * -1; u = u if u[1] > 0 else -u; w.ring(c, g, 96, 30, 24, 20, GOLD)
    for q in range(12):
        a = math.pi * q / 6; w.plate(c + (X * math.cos(a) + u * math.sin(a)) * 70, g, X * math.cos(a) + u * math.sin(a), (8, 9, 18), W.BLUE)
    w.plate(c + u * 22 + g * 8, g, u, (12, 9, 50), RUBY); w.plate(c - (X * 0.5 + u * 0.86) * 18 + g * 18, g, X * 0.5 + u * 0.86, (12, 9, 40), RUBY); w.part = "key on a hook"
    for i in range(3):
        for j in range(7):
            p = np.array([-330.0 + 110 * j, 380.0 - 150 * i, -780.0])
            if np.linalg.norm(p) < 1050:
                w.ring(p, Z, 17, 15, 10, 8, GOLD); w.plate(p - UP * 52, Z, UP, (11, 9, 58), GOLD); w.plate(p + np.array([13.0, -72, 0]), Z, X, (10, 9, 18), GOLD)
    w.part = "pipe along the ceiling"
    for x in (-300.0, -200.0, 220.0, 330.0):
        w.rod([np.array([x, 850.0 - abs(x) * 0.2, 440.0 - 100 * q]) for q in range(10)], 46, 46, 84, W.BLUE if abs(x) > 250 else JADE, normal=X)


def build(w):
    octavia(w)
    arms(w)
    desk(w)
    board(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wide eye", "small patient mouth", "freckle", "headset", "head of the octopus", "telephone receiver", "arm with suckers", "sucker", "cord across", "hole of the switchboard", "small light", "plug", "wall of the switchboard", "message on the spike", "spike", "bell on the desk", "cup of tea", "desk", "clock", "key on a hook", "pipe along the ceiling")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Script", "cytoplasm": ("Envelope", "streams"), "sky": "Callboxes"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Pike", "element": "Space", "count": 4},
]
HIVES = []
