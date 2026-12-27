"""The inside of a cardboard tube, third class post, somewhere past Crewe."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "saysdonotbend"
SEED = 5459
NAME = "It Says Do Not Bend"
DESCRIPTION = "She is four hundred years old. She has hung in a castle, and over a fire, and for one bad winter in front of a hole. She has never been rolled up before. The core is the Countess. She has come round until her face is looking down the tube, and that is where she has stopped. She has got her best collar on. They have put a stamp on her for a parcel under two pounds. It says do not bend, and it says it on all of the sides, and somebody has sat on it. There is a little spider in here with her. He got in at the framer's. He is the first person she has talked to since sixteen forty one. It has gone round a corner now. She has told him that in her day they sent a man with a horse."
ORIGIN = {
    "maker": "the spider",
    "today": "who is the first person since sixteen forty one",
    "needs": "an old painted lady's face with a high collar of pleats, hair done up in pearls, earrings, eyebrows that have gone up, lips pressed together, a painting rolled round her in a spiral with the cloth showing and a painted edge, a tube of cardboard wound in one long band that runs away behind, a lid at the end with a rim, fingers of light through a bent place, a spider on a thread with a bag, a dead fly, a ball of tissue paper, a pencil that the framer lost, a sweet, a price, a letter with a seal, and flakes of gold paint",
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
def countess(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    w.part = "eye of the Countess"
    for e in (-1, 1):
        d = f(0.37 * e, 0.12); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 516; w.ring(c + d * 34 + s * 14, d, 20, 14, 38, 9, RUBY)
        for q in range(9):
            t = -1 + 2 * q / 8.0; h = 58 * (1 - t * t) + 10; w.plate(c + d * 14 + s * 112 * t, d, u, (26, 18, 1.6 * h), W.BLUE); w.plate(c + d * 26 + s * 116 * t + u * (h + 4), d, W.unit(s - u * 0.95 * t), (22, 24, 32), RUBY); w.plate(c + d * 22 + s * 112 * t - u * (h * 0.85 + 6), d, W.unit(s + u * 0.8 * t), (11, 18, 30), RUBY)
        w.part = "eyebrow gone up"
        for q in range(8):
            t = -1 + 2 * q / 7.0; w.plate(c + d * 16 + s * 120 * t + u * (118 + (48 if e > 0 else 22) * (1 - t * t)), d, W.unit(s - u * 0.7 * t), (20, 18, 36), RUBY)
        w.part = "eye of the Countess"
    w.part = "long nose"
    for m in range(7):
        c = f(0.0, 0.17 - 0.068 * m) * (520 + 7.5 * m)
        for q in (-1, 1):
            w.plate(c + X * (15 + 2.6 * m) * q + Z * 12, W.unit(Z + X * 0.75 * q), UP, (34 + 4 * m, 26, 33), GOLD)
    w.part = "lips pressed together"
    for q in range(9):
        t = -1 + 0.25 * q
        for v in (-1, 1):
            d = f(0.22 * t, -0.50 + 0.042 * v * (1 - 0.7 * t * t)); w.plate(d * 526, d, W.unit(np.cross(UP, d)), (24 - 10 * t * t, 24, 27), RUBY)
    w.part = "pearl in her hair"
    for m in range(3):
        b = 0.70 + 0.24 * m; n = (17, 13, 9)[m]
        for q in range(n):
            a = -1.35 + 2.7 * (q + 0.5) / n; orb(w, f(a, b) * 548, 21, 10, W.BLUE, 9)
    w.part = "hair done up"
    for m in range(8):
        b = 0.53 + 0.125 * m; n = max(6, int(2 * math.pi * 512 * math.cos(b) / 62))
        for q in range(n):
            d = f(2 * math.pi * (q + 0.5 * (m % 2)) / n, b); w.plate(d * 510, W.unit(d + UP * 0.2), W.unit(np.cross(UP, d) + UP * 0.35 * (-1) ** m + 1e-6 * X), (54, 24, 58), RUBY)
    w.part = "earring"
    for e in (-1, 1):
        c = f(1.12 * e, -0.16) * 560; w.ring(c, W.unit(c), 17, 10, 9, 9, GOLD); orb(w, c - UP * 46, np.array([19, 28, 19]), 13, W.BLUE, 9)
    w.part = "pleated collar"; n = 58
    for q in range(n):
        a = 2 * math.pi * q / n; o = np.array([math.sin(a), 0, math.cos(a)]); g = W.unit(o + UP * -0.12)
        for m in range(3):
            c = o * (470 + 62 * m) + UP * (-318 - 7 * m + 26 * (-1) ** q); w.plate(c, W.unit(np.array([math.cos(a), 0.9 * (-1) ** q, -math.sin(a)])), g, (50, 9, 60), W.BLUE if m < 2 else GOLD)
    w.part = "painted face"
    for i in range(420):
        v = 1 - 2 * (i + 0.5) / 420; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 482, d, W.unit(np.cross(d, UP) + 0.01 * X), (63, 16, 66), GOLD if v > -0.66 else JADE)


def canvas(w):
    """The painting: a spiral, seen a little from its end, that goes once and three quarters round her."""
    n = 62
    for i in range(n):
        t = i / (n - 1.0); a = -2.2 + 2 * math.pi * 1.7 * t; R = 640 + 96 * t; o = np.array([math.cos(a), math.sin(a), 0]); T = np.array([-o[1], o[0], 0.0]); L = 2 * math.pi * 1.7 * R / n - 5
        for k in range(5):
            z = 330.0 - 150 * k - 40 * math.sin(a * 0.5); p = o * R + Z * z
            if np.linalg.norm(p) < 1070:
                w.part = "painted edge" if k == 0 else "rolled painting"; w.plate(p, o, T if k == 0 else Z, (34, 15, L) if k == 0 else (L, 11, 142), GOLD if k == 0 else (RUBY if (i // 4 + k) % 3 else JADE))


def tube(w):
    """One long band of card, wound round and round."""
    n = 30; turns = 9; w.part = "wound cardboard"
    for i in range(n * turns):
        a = 2 * math.pi * i / n; z = 690.0 - 1370.0 * i / (n * turns); o = np.array([math.cos(a), math.sin(a), 0]); T = W.unit(np.array([-o[1], o[0], 0]) - Z * 1370.0 / (turns * 2 * math.pi * 850)); R = 850.0; bent = 1.0 < (a % (2 * math.pi)) < 1.7 and -100 < z < 330
        p = o * (R - (70 if bent else 0)) + Z * z
        if np.linalg.norm(p) > 1100:
            continue
        w.plate(p, W.unit(o + Z * (0.4 if bent else 0)), T, (104, 15, 2 * math.pi * R / n - 6), JADE if (i // n) % 3 else RUBY)
        if i % 2 == 0:
            w.part = "seam of the card"; w.plate(p - Z * 76, o, W.unit(T + Z * 0.4), (9, 12, 74), W.BLUE); w.part = "wound cardboard"
    w.part = "lid at the end"
    for m in range(3):
        k = 34 - 6 * m; R = 720 - 90 * m
        for q in range(k):
            a = 2 * math.pi * (q + 0.5) / k; o = np.array([math.cos(a), math.sin(a), 0]); p = o * R - Z * 770
            if np.linalg.norm(p) < 1100:
                w.plate(p, Z, np.array([-o[1], o[0], 0]), (78, 14, 2 * math.pi * R / k - 6), JADE)


def oddments(w):
    r = np.random.default_rng(41); w.part = "spider with a bag"; c = np.array([-440.0, 330.0, 700.0]); w.rod([c + UP * 40, c + UP * 330 - X * 60], 5, 5, 60, W.BLUE, normal=Z); orb(w, c, np.array([32, 40, 30]), 20, GOLD, 10); orb(w, c - UP * 46 + Z * 12, 24, 14, GOLD, 9)
    for e in (-1, 1):
        w.ring(c + np.array([10.0 * e, -44, 40]), Z, 8, 8, 9, 7, W.BLUE)
        for q in range(4):
            w.rod([c + np.array([26.0 * e, 10 - 12 * q, 0]), c + np.array([72.0 * e, 52 - 26 * q, 12]), c + np.array([98.0 * e, 10 - 36 * q, 4])], 8, 8, 28, RUBY, normal=Z)
    w.part = "bag"; b = c + np.array([112.0, -96, 6]); w.plate(b - UP * 26, Z, UP, (54, 26, 40), JADE); w.rod([b + np.array([-14.0, -4, 0]), b + UP * 14, b + np.array([14.0, -4, 0])], 7, 7, 18, GOLD, normal=Z)
    w.part = "dead fly"; c = np.array([330.0, -600.0, 720.0]); orb(w, c, np.array([34, 22, 24]), 14, RUBY, 9)
    for e in (-1, 1):
        w.plate(c + np.array([20.0, 26, 30 * e]), UP, W.unit(X + Z * 0.8 * e), (26, 6, 62), W.BLUE)
        for q in range(3):
            w.rod([c + np.array([-16.0 + 16 * q, 20, 10 * e]), c + np.array([-20.0 + 20 * q, 50, 18 * e])], 5, 5, 20, RUBY, normal=X)
    w.part = "ball of tissue paper"; c = np.array([-560.0, -440.0, 600.0])
    for i in range(44):
        d = W.unit(r.uniform(-1, 1, 3)); w.plate(c + d * r.uniform(44, 82), W.unit(d + r.uniform(-0.8, 0.8, 3)), W.unit(np.cross(d, UP) + 0.01 * X), (r.uniform(34, 56), 7, r.uniform(34, 60)), W.BLUE if i % 3 else JADE)
    w.part = "pencil the framer lost"; a, b = np.array([140.0, -640.0, 660.0]), np.array([-280.0, -600.0, 760.0]); g = W.unit(b - a); w.rod([a, b], 34, 34, 60, GOLD, normal=UP); w.rod([b, b + g * 60], 28, 28, 28, W.BLUE, normal=UP, taper=lambda t: 1 - 0.7 * t); w.rod([a - g * 36, a], 36, 36, 32, RUBY, normal=UP); w.part = "sweet"; c = np.array([540.0, -420.0, 620.0]); orb(w, c, 34, 20, RUBY, 11)
    for e in (-1, 1):
        for q in (-1, 0, 1):
            w.plate(c + np.array([58.0 * e, 15 * q, 0]), Z, W.unit(X * e + UP * 0.5 * q), (15, 7, 42), W.BLUE)
    w.part = "price"; c = np.array([560.0, 380.0, 640.0]); f = W.unit(np.array([-0.4, -0.2, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, s, (84, 9, 160), W.BLUE); write_(w, "4/6", c + f * 8, f, u, 7.0, 7, RUBY); w.part = "letter with a seal"; c = np.array([-620.0, 30.0, 640.0]); f = W.unit(np.array([0.4, 0.1, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, s, (130, 9, 190), W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * 8 + s * 46 * e + u * 26, f, W.unit(s * e + u * 0.8), (6, 6, 116), GOLD)
    w.ring(c + f * 14 - u * 8, f, 22, 13, 24, 10, RUBY); w.part = "flake of gold paint"
    for q in range(44):
        a = r.uniform(0, 6.28); R = r.uniform(520, 790); z = r.uniform(430, 700); p = np.array([math.cos(a) * R, math.sin(a) * R, z])
        if np.linalg.norm(p) < 1070:
            w.plate(p, W.unit(r.uniform(-1, 1, 3) + Z), W.unit(r.uniform(-1, 1, 3)), (r.uniform(9, 18), 6, r.uniform(9, 20)), GOLD)
    w.part = "light through the bent place"
    for q in range(5):
        w.rod([np.array([330.0 + 40 * q, 800.0 - 26 * q, 330.0 - 60 * q]), np.array([300.0 + 60 * q, 640.0 - 34 * q, 430.0 - 30 * q])], 9, 7, 60, W.BLUE, normal=Z)


def build(w):
    countess(w)
    oddments(w)
    canvas(w)
    tube(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the Countess", "eyebrow gone up", "long nose", "lips pressed together", "pearl in her hair", "hair done up", "earring", "pleated collar", "painted face", "painted edge", "rolled painting", "wound cardboard", "seam of the card", "lid at the end", "spider with a bag", "bag", "dead fly", "ball of tissue paper", "pencil the framer lost", "sweet", "price", "letter with a seal", "flake of gold paint", "light through the bent place")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Masks", "membrane": "Script", "cytoplasm": ("Envelope", "streams"), "sky": "Smoke"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
