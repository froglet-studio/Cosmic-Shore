"""The inside of the bandages of a mummy, in a drawing room in London, in about 1850."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, picture, line

KEY = "unrolledathalfpast"
SEED = 5443
NAME = "To Be Unrolled at Half Past Two"
DESCRIPTION = "This is true. There was a card, and it had a gold edge. It said that Lord Somebody would be at home, and that there would be a mummy from Thebes, to be unrolled at half past two. Everybody came. There was sherry. The core is his face. He is a doctor, and he has got an eyeglass in, and he has been at it for an hour with a pair of nail scissors. He says that it is most interesting. The ladies have got their fans up, and they are looking through them. In here there are three thousand years of very good folding. There is a beetle for the heart, and an eye for luck, and a little blue hippopotamus that was somebody's favourite. She had thought that it would be the gods. She had practised what to say. She has listened to them for a bit. She has decided to wait for whoever comes after."
ORIGIN = {
    "maker": "the lady inside",
    "today": "who has decided to wait",
    "needs": "bands of cloth that cross over each other and go away all round, a gap that has been cut with a big face in it, an eyeglass, whiskers, a pair of scissors, loose ends that hang down, a gold beetle with wings, a painted eye with a curl under it, a small blue hippopotamus, a row of picture writing with a bird and a snake, two ladies with fans, a glass of sherry, a card with an edge, a cat done up in cloth, and dust that has not been anywhere since Thebes",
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
def doctor(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); w.part = "eyeglass"; d = f(-0.38, 0.16); w.ring(d * 526, d, 138, 26, 24, 32, RUBY); w.part = "eye behind the glass"; w.ring(d * 514, d, 92, 24, 34, 22, W.BLUE); w.ring(d * 518, d, 54, 24, 30, 15, JADE); w.plate(d * 522, d, UP, (56, 24, 56), RUBY); w.plate(d * 540 + np.array([18.0, 18, 0]), d, UP, (22, 9, 22), W.BLUE); w.part = "his other eye"; d = f(0.38, 0.14); w.ring(d * 512, d, 50, 22, 24, 15, W.BLUE); w.plate(d * 516, d, UP, (36, 22, 36), RUBY); w.part = "his brow"
    for e in (-1, 1):
        for q in range(7):
            t = (q - 3) / 3; g = f(0.38 * e + 0.25 * t, (0.56 if e < 0 else 0.38) - 0.08 * t * t); w.plate(g * 514, g, W.unit(np.cross(UP, g) + UP * 0.6 * math.sin(3 * t)), (40, 28, 48), W.BLUE)
    w.part = "his nose"; w.rod([f(0, 0.22) * 505, f(0, 0.06) * 530, f(0, -0.08) * 542], 70, 62, 46, GOLD, normal=Z, taper=lambda t: 0.55 + 0.6 * t); w.part = "his whiskers"; r = np.random.default_rng(1850)
    for e in (-1, 1):
        for q in range(46):
            a = r.uniform(0.62, 1.25) * e; b = r.uniform(-0.75, 0.12); d = f(a, b); w.plate(d * r.uniform(506, 528), W.unit(d + 0.3 * r.normal(size=3)), W.unit(-UP + X * 0.7 * e + 0.25 * r.normal(size=3)), (26, 18, 70), W.BLUE)
        for q in range(7):
            g = f((0.05 + 0.075 * q) * e, -0.25 - 0.012 * q * q * 0.6); w.plate(g * 520, g, W.unit(-UP + X * (0.4 + 0.25 * q) * e), (30, 24, 66), W.BLUE)
    w.part = "his mouth"
    for q in range(9):
        d = f(-0.16 + 0.04 * q, -0.45 + 0.6 * (-0.16 + 0.04 * q) ** 2); w.plate(d * 510, d, X, (24, 22, 21), RUBY)
    w.part = "his face"; N = 520
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); hair = d[2] < 0.05; w.plate(d * (494 if hair else 484), d, W.unit(np.cross(d, UP) + 0.01 * X), (54, 18 if hair else 15, 58), W.BLUE if hair else GOLD)


def bands(w):
    """Cloth in two slants that cross over each other, with the ends hanging where he has cut."""
    r = np.random.default_rng(3000); w.part = "band of cloth"
    for layer, (R, sl, T) in enumerate(((812.0, 0.62, (W.BLUE, GOLD)), (862.0, -0.62, (JADE, RUBY)))):
        for h in range(9):
            for q in range(46):
                b = 2 * math.pi * q / 46; o = np.array([math.cos(b), math.sin(b), 0]); t = np.array([-o[1], o[0], 0]); z = 700.0 - 236 * h + (sl * 300 * math.sin(b) if layer == 0 else -300 * 0.62 * math.sin(b + 0.6)); p = o * R + Z * z
                if np.linalg.norm(p) > 1108 or z < -560:
                    continue
                dz = (sl * 300 * math.cos(b) if layer == 0 else -300 * 0.62 * math.cos(b + 0.6)) / R; w.plate(p, o, W.unit(t + Z * dz), (104, 18, 2 * math.pi * R / 46 * math.sqrt(1 + dz * dz) - 5), T[h % 2])
    w.part = "edge of a band"
    for h in range(6):
        for q in range(40):
            b = 2 * math.pi * q / 40; o = np.array([math.cos(b), math.sin(b), 0]); t = np.array([-o[1], o[0], 0]); z = 700.0 - 236 * h + 186 * math.sin(b); p = o * 796 + Z * (z + 44); dz = 186 * math.cos(b) / 796
            if np.linalg.norm(p) < 1090 and q % 5:
                w.plate(p, o, W.unit(t + Z * dz), (12, 9, 2 * math.pi * 796 / 40 - 14), RUBY)
    w.part = "end that hangs down"
    for q, x in enumerate((-560.0, -330.0, 250.0, 520.0)):
        L = 230 + 60 * (q % 2); y0 = math.sqrt(780.0 ** 2 - x * x); P = [np.array([x + 26 * math.sin(4 * t + q), y0 - L * t, 560.0 + 40 * math.sin(3 * t)]) for t in np.linspace(0, 1, 7)]; w.rod(P, 74, 10, 46, W.BLUE if q % 2 else GOLD, normal=Z)
        for m in range(4):
            w.plate(P[-1] + np.array([-27.0 + 18 * m, -34, 0]), Z, UP, (7, 6, 40), RUBY)


def scissors(w):
    w.part = "scissors"; c = np.array([540.0, -120.0, 620.0]); g = W.unit(np.array([-0.55, 0.85, 0.1])); s = W.unit(np.cross(Z, g))
    for e in (-1, 1):
        d = W.unit(g + s * 0.22 * e); w.rod([c + Z * 11 * e, c + d * 240 + Z * 11 * e], 34, 14, 58, W.BLUE, normal=Z, taper=lambda t: 1 - 0.6 * t); k = c - W.unit(g - s * 0.42 * e) * 150 + Z * 11 * e; w.rod([c + Z * 11 * e, k + W.unit(g - s * 0.42 * e) * 50], 22, 16, 44, GOLD, normal=Z); w.ring(k, Z, 50, 16, 18, 14, GOLD)
    w.plate(c, Z, g, (26, 50, 26), RUBY); w.part = "his hand"
    for q in range(4):
        w.plate(c - g * (118 + 24 * q) - s * 10 + Z * 44, Z, s, (22, 34, 120), GOLD)
    w.rod([c - g * 190 + Z * 10, c - g * 330 - Z * 60 + X * 60], 90, 70, 46, RUBY, normal=Z)


def treasures(w):
    c = np.array([0, -500.0, 640.0]); f = W.unit(np.array([0, 0.55, 1.0])); u = W.unit(UP - f * f[1]); s = X; w.part = "gold beetle with wings"; orb(w, c, np.array([62, 78, 40]), 46, GOLD, 14)
    w.plate(c + f * 42, f, u, (7, 12, 120), RUBY); w.ring(c + u * 104, f, 40, 18, 16, 14, RUBY)
    for e in (-1, 1):
        for m in range(8):
            a = 0.95 - 0.16 * m; g = s * math.cos(a) * e + u * math.sin(a)
            for k in range(3):
                w.plate(c + s * 62 * e + g * (58 + 62 * k) - u * 10, f, g, (15 + 9 * k, 9, 58), (JADE, RUBY, GOLD)[k] if m % 2 else W.BLUE)
        for m in range(3):
            w.rod([c + s * 54 * e + u * (30 - 34 * m), c + s * 96 * e + u * (40 - 52 * m) + f * 16], 9, 9, 40, RUBY, normal=f)
    w.part = "painted eye"; c = np.array([-560.0, 290.0, 580.0]); f = W.unit(np.array([0.45, -0.1, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(9):
        t = (q - 4) / 4; w.plate(c + s * 110 * t + u * 46 * (1 - t * t), f, W.unit(s - u * 0.8 * t), (18, 16, 32), RUBY); w.plate(c + s * 110 * t - u * 34 * (1 - t * t), f, W.unit(s + u * 0.6 * t), (13, 16, 32), RUBY); w.plate(c + s * 118 * t + u * (92 - 34 * t * t), f, W.unit(s - u * 0.6 * t), (22, 16, 34), JADE)
    w.ring(c, f, 28, 16, 20, 10, JADE); w.plate(c, f, u, (24, 18, 24), RUBY); w.rod([c - u * 34 + s * 10, c - u * 130 + s * 20], 16, 14, 34, RUBY, normal=f)
    for q in range(12):
        t = 0.52 * q; w.plate(c - u * (96) - s * (60 + (30 - 2.2 * q) * math.cos(t)) + u * (30 - 2.2 * q) * math.sin(t) - u * 10, f, W.unit(s * math.sin(t) + u * math.cos(t)), (11, 14, 16), RUBY)
    w.part = "small blue hippopotamus"; c = np.array([-480.0, -400.0, 690.0]); orb(w, c, np.array([88, 56, 52]), 44, JADE, 14); h = c + np.array([96.0, 14, 16]); orb(w, h, np.array([50, 40, 42]), 26, JADE, 13); w.plate(h + np.array([44.0, -8, 6]), X, UP, (62, 26, 48), JADE)
    for q in range(4):
        w.plate(c + np.array([-52.0 + 36 * q, -66, 20 * (-1) ** q]), Z, UP, (28, 28, 40), JADE)
    for e in (-1, 1):
        w.plate(h + np.array([-14.0 + 20 * e, 48, 10]), Z, UP, (13, 10, 20), JADE)
    w.ring(h + np.array([6.0, 12, 46]), Z, 11, 9, 9, 8, W.BLUE); L = c + np.array([-16.0, 6, 54])
    for q in range(6):
        a = 2 * math.pi * q / 6; g = np.array([math.cos(a), math.sin(a), 0]); w.plate(L + g * 20, Z, g, (10, 7, 24), GOLD)
    w.part = "picture writing"
    for q in range(6):
        c = np.array([720.0 - 10 * abs(q - 2), 430.0 - 118 * q, 340.0]); f = W.unit(np.array([-0.85, 0, 0.6])); s = W.unit(np.cross(UP, f))
        if q == 0:
            orb(w, c, np.array([18, 26, 26]), 12, RUBY, 9); w.plate(c + UP * 34 + s * 16, f, UP, (20, 12, 22), RUBY); w.plate(c - s * 38 - UP * 8, f, s, (12, 9, 44), RUBY)
        elif q == 1:
            w.rod([c + s * (22 * m - 55) + UP * 13 * (-1) ** m for m in range(6)], 12, 12, 22, RUBY, normal=f)
        elif q == 2:
            w.ring(c, f, 34, 14, 14, 12, GOLD); w.plate(c, f, UP, (15, 14, 15), RUBY)
        elif q == 3:
            w.ring(c + UP * 26, f, 18, 13, 10, 9, GOLD); w.plate(c - UP * 26, f, UP, (11, 13, 62), GOLD); w.plate(c - UP * 4 + s * 25, f, s, (11, 13, 32), GOLD); w.plate(c - UP * 4 - s * 25, f, s, (11, 13, 32), GOLD)
        elif q == 4:
            for m in range(3):
                w.rod([c + s * (20 * k - 50) + UP * (8 * (-1) ** k + 22 * (m - 1)) for k in range(6)], 7, 12, 18, JADE, normal=f)
        else:
            w.plate(c, f, UP, (30, 13, 68), RUBY); w.plate(c + UP * 42, f, s, (12, 13, 52), RUBY)


def party(w):
    for q, (x, T, H) in enumerate(((-390.0, RUBY, GOLD), (390.0, JADE, RUBY))):
        w.part = "lady with a fan"; c = np.array([x * 1.18, 560.0, 330.0]); orb(w, c, 62, 34, GOLD, 13); orb(w, c + UP * 56, np.array([56, 40, 52]), 26, H, 15); w.ring(c - UP * 78, UP, 58, 26, 34, 14, T)
        for e in (-1, 1):
            w.ring(c + np.array([22.0 * e, 12, 62]), Z, 16, 12, 14, 9, W.BLUE)
        w.part = "fan"
        for m in range(9):
            a = math.pi * (0.12 + 0.76 * m / 8); g = np.array([math.cos(a), math.sin(a), 0]); w.plate(c + np.array([0, -122.0, 96]) + g * 72, W.unit(Z + np.cross(Z, g) * 0.35), g, (20, 7, 104), T if m % 2 else W.BLUE)
    w.part = "glass of sherry"; c = np.array([560.0, 330.0, 640.0])
    for m in range(4):
        w.ring(c + UP * 24 * m, UP, 18 + 9 * m, 21, 7, 9 + m, W.BLUE if m == 3 else GOLD)
    w.rod([c - UP * 12, c - UP * 84], 9, 9, 34, W.BLUE, normal=Z); w.ring(c - UP * 90, UP, 26, 8, 20, 10, W.BLUE); w.part = "card with an edge"; c = np.array([330.0, -420.0, 760.0]); f = W.unit(np.array([-0.2, 0.3, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, s, (116, 8, 180), W.BLUE)
    for e in (-1, 1):
        w.plate(c + u * 66 * e, f, s, (12, 13, 208), GOLD); w.plate(c + s * 98 * e, f, u, (12, 13, 116), GOLD)
    write_(w, "2.30", c + f * 9, f, u, 8.0, 7, RUBY); w.part = "cat done up in cloth"; c = np.array([-690.0, -190.0, 480.0])
    for m in range(8):
        w.ring(c + UP * (26 * m - 110), W.unit(UP + X * 0.3 * (-1) ** m), 30 + 14 * math.sin(math.pi * (m + 1) / 9), 21, 12, 11, RUBY if m % 2 else W.BLUE)
    orb(w, c + UP * 116, 36, 20, W.BLUE, 11)
    for e in (-1, 1):
        w.plate(c + np.array([20.0 * e, 160, 0]), Z, UP, (18, 10, 34), RUBY); w.plate(c + np.array([13.0 * e, 122, 38]), Z, UP, (9, 8, 13), JADE)
    w.part = "dust from Thebes"; r = np.random.default_rng(230)
    for q in range(40):
        p = np.array([r.uniform(-560, 560), r.uniform(-420, 560), r.uniform(600, 760)])
        if math.hypot(p[0], p[1]) > 300:
            w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (8, 6, 12), GOLD)


def build(w):
    doctor(w)
    scissors(w)
    treasures(w)
    party(w)
    bands(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eyeglass", "eye behind the glass", "his other eye", "his brow", "his nose", "his whiskers", "his mouth", "his face", "band of cloth", "edge of a band", "end that hangs down", "scissors", "his hand", "gold beetle with wings", "painted eye", "small blue hippopotamus", "picture writing", "lady with a fan", "fan", "glass of sherry", "card with an edge", "cat done up in cloth", "dust from Thebes")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Nolongertired", "cytoplasm": ("Sherd", "layers"), "sky": "Pyramids"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Thistledown", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Marram", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Scarab", "element": "Mass", "count": 2},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
