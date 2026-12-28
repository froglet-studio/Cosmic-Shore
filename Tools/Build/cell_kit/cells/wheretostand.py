"""The milking shed at Lower Piddock, at ten to five in the morning, with the wireless on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "wheretostand"
SEED = 5546
NAME = "They All Know Where to Stand"
DESCRIPTION = "Nobody has to tell them. The core is the big churn. It holds seventeen gallons, and it will be full by six, and it will be in the town before anybody there is awake. There is a place for each of them, and their names are up over the top, and they come in out of the dark and they go straight to it. Doris is on the left. Mabel is across from her, because of what happened. Mr Tuck goes along the row with his stool and his cap on the wrong way round, and he sings to them, and they do not mind. The cat is sitting under the drip. In the second place on the left there is a sheep. She is standing on a box. She has seen how well they are looked after, and she has thought about it all winter, and she has got her own bell. Mr Tuck has nearly finished with Doris. He is going to have to say something, or he is going to have to put up a name."
ORIGIN = {
    "maker": "the sheep",
    "today": "who is standing on a box",
    "needs": "a very big milk churn with a lid, handles and gold bands, two rows of cows from behind who run away from you, each with patches, a swinging tail, two back legs and a pink udder, a board over each one with her name on it, a sheep on a box with a bell round her neck, a farmer with a cap with a bucket, a cat with a saucer, lamps on wires, a floor of bricks, and the posts and beams of a shed",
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
GROUND = -560.0


def churn(w):
    w.part = "knob of the lid"; w.ring(UP * 706, X, 34, 22, 24, 12, GOLD); w.part = "lid of the churn"
    for m in range(3):
        w.ring(UP * (560 + 40 * m), UP, 250 - 74 * m, 58, 46, 22 - 6 * m, W.BLUE if m else GOLD)
    w.part = "neck of the churn"
    for m in range(2):
        w.ring(UP * (500 + 26 * m), UP, 214, 26, 40, 20, RUBY)
    w.part = "handle of the churn"
    for e in (-1, 1):
        w.rod([np.array([330.0 * e, 380.0, 170.0]), np.array([440.0 * e, 420.0, 190.0]), np.array([500.0 * e, 330.0, 190.0]), np.array([470.0 * e, 200.0, 180.0])], 40, 36, 52, GOLD, normal=Z)
    w.part = "gold band of the churn"
    for y in (300.0, -40.0, -330.0):
        w.ring(UP * y, UP, math.sqrt(512 ** 2 - y * y), 44, 24, 36, GOLD)
    w.part = "drop of milk"
    for q in range(5):
        a = 1.1 + 0.24 * q; L = (120, 230, 90, 170, 60)[q]
        for j in range(int(L / 42)):
            b = 0.55 - 0.085 * j; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 504, d, UP, (30, 12, 40), JADE)
    w.part = "churn"
    for m in range(13):
        b = -1.30 + 0.19 * m; R = 486 * math.cos(b); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 482, d, np.array([-math.sin(a), 0, math.cos(a)]), (84, 11, 2 * math.pi * R / n - 6), W.BLUE)


def cow(w, c, e, k, t, q):
    """The back of a cow in her place; E is the side of the shed."""
    f = W.unit(np.array([-0.62 * e, 0, 1.0])); s = W.unit(np.cross(UP, f)); w.part = "tail of a cow"; g = 0.6 * math.sin(q * 2.1 + e); b = c + f * 112 * k + UP * 84 * k; P = [b, b + f * 24 * k + s * 24 * g * k - UP * 60 * k, b + f * 26 * k + s * 70 * g * k - UP * 140 * k, b + f * 20 * k + s * 130 * g * k - UP * 200 * k]; w.rod(P, 17 * k, 15 * k, 38 * k, GOLD if t != GOLD else W.BLUE, normal=f); orb(w, P[-1] - UP * 22 * k, np.array([20, 32, 20]) * k, 9, RUBY, 8); w.part = "patch of a cow"
    for j, (a, y, r) in enumerate(((-0.75, 34.0, 46), (0.62, -20.0, 54), (0.30, 78.0, 34), (-0.35, -58.0, 32))):
        d = W.unit(f * math.cos(a) + s * math.sin(a) + UP * y / 130); w.plate(c + d * np.array([112, 112, 112]) * k * 1.02, d, UP, (r * 1.5 * k, 13, r * 1.7 * k), RUBY if t != RUBY else W.BLUE)
    w.part = "udder"; orb(w, c - UP * 112 * k + f * 66 * k, np.array([44, 34, 40]) * k, 14, GOLD if t != GOLD else RUBY, 9); w.part = "cow"; orb(w, c, np.array([116, 118, 116]) * k, 40, t, 13); orb(w, c - f * 150 * k + UP * 8 * k, np.array([112, 114, 116]) * k, 30, t, 13); w.part = "leg of a cow"
    for j in (-1, 1):
        w.rod([c + s * 62 * j * k + f * 30 * k - UP * 104 * k, c + s * 64 * j * k + f * 22 * k - UP * 178 * k, c + s * 62 * j * k + f * 34 * k - UP * 246 * k], 40 * k, 38 * k, 42 * k, t, normal=f); w.ring(c + s * 62 * j * k + f * 36 * k - UP * 274 * k, UP, 25 * k, 20 * k, 14 * k, 8, RUBY if t != RUBY else W.BLUE)


def shed(w):
    N = {(0, 1): "DORIS", (0, -1): "MABEL", (2, 1): "PEARL", (1, -1): "ROSE", (2, -1): "DAISY", (3, 1): "GRACE", (3, -1): "HOPE"}; zs = [560.0, 280.0, 0.0, -280.0]
    for q, z in enumerate(zs):
        for e in (-1, 1):
            x = (640.0 + 36 * min(q, 2)) * e; c = np.array([x, -250.0, z]); L = np.array([x * 0.98, 130.0 if q else 110.0, z + 70])
            if (q, e) in N:
                w.part = "letter"; write_(w, N[(q, e)], L + Z * 16, Z, UP, 8.4, 12, GOLD)
            w.part = "name board"
            for i in range(4):
                w.plate(L + X * (-102 + 68 * i), Z, UP, (92, 13, 64), W.BLUE)
            for i in (-1, 1):
                w.rod([L + np.array([110.0 * i, 56, 0]), L + np.array([110.0 * i, 250, 0])], 9, 9, 62, GOLD, normal=Z)
            if (q, e) == (1, 1):
                h = c + np.array([-170.0, 60.0, 90.0]); f = W.unit(np.array([-0.35, 0, 1.0])); s = W.unit(np.cross(UP, f)); w.part = "eye of the sheep"
                for i in (-1, 1):
                    w.ring(h + f * 44 + s * 20 * i + UP * 8, f, 11, 10, 10, 8, W.BLUE)
                w.part = "face of the sheep"; orb(w, h, np.array([42, 50, 46]), 18, RUBY, 10)
                for i in (-1, 1):
                    w.rod([h + s * 36 * i + UP * 22, h + s * 86 * i + UP * 10], 26, 14, 36, RUBY, normal=f)
                w.part = "bell of the sheep"; w.ring(h - UP * 78 + f * 40, UP, 17, 32, 11, 8, GOLD); w.part = "wool of the sheep"; o = c + np.array([-90.0, -20, 20])
                for i in range(34):
                    a = 2.4 * i; v = 1 - 2 * (i + 0.5) / 34; d = np.array([math.cos(a) * math.sqrt(1 - v * v), v, math.sin(a) * math.sqrt(1 - v * v)]); w.ring(o + d * np.array([100, 78, 84]), d, 21, 18, 26, 7, W.BLUE)
                w.part = "box"; b = c + np.array([-90.0, -214, 20])
                for i in range(3):
                    w.plate(b + np.array([-66.0 + 66 * i, 0, 72]), Z, UP, (112, 14, 62), GOLD)
                w.part = "leg of the sheep"
                for i in (-1, 1):
                    w.rod([o + np.array([48.0 * i, -84, 40]), o + np.array([48.0 * i, -134, 40])], 18, 18, 46, RUBY, normal=Z)
            else:
                cow(w, c, e, 1.0, (JADE, W.BLUE, JADE, GOLD)[(q + (e > 0)) % 4] if (q, e) != (0, -1) else W.BLUE, q)
            w.part = "post of the shed"; p = np.array([800.0 * e, 0, z - 130])
            for y in range(9):
                r = np.array([p[0], GROUND + 60 + 124 * y, p[2]])
                if np.linalg.norm(r) < 1060:
                    w.plate(r, X, UP, (56, 50, 116), RUBY)
    w.part = "beam of the shed"
    for z in (430.0, 150.0, -130.0, -410.0):
        for e in (-1, 1):
            P = [np.array([(790.0 - 197 * q) * e, 520.0 + 92 * q, z]) for q in range(5)]
            for a, b in zip(P, P[1:]):
                m = (a + b) / 2
                if np.linalg.norm(m) < 1020:
                    w.plate(m, Z, b - a, (50, 44, 200), RUBY)
    w.part = "lamp on a wire"
    for q in range(4):
        c = np.array([0, 700.0, 560.0 - 300 * q]) if q == 0 else np.array([330.0 * (-1) ** q, 600.0, 560.0 - 240 * q]); w.ring(c, UP, 62, 26, 34, 13, JADE); w.ring(c + UP * 30, UP, 30, 26, 24, 8, JADE); orb(w, c - UP * 22, 26, 11, GOLD, 8); w.rod([c + UP * 48, c + UP * 130], 8, 8, 40, W.BLUE, normal=Z)
    w.part = "Mr Tuck"; h = np.array([330.0, -330.0, 690.0]); f = W.unit(np.array([0.45, 0.0, 0.85])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.plate(h + f * 41 + s * 16 * e + UP * 4, f, UP, (12, 9, 11), RUBY)
    w.ring(h + f * 42 - UP * 18, f, 10, 8, 10, 7, RUBY); orb(w, h, 41, 19, GOLD, 10); w.ring(h + UP * 28, UP, 42, 24, 16, 12, JADE); w.plate(h + UP * 30 - f * 54, UP, s, (32, 10, 60), JADE)
    for m in range(3):
        w.ring(h - UP * (58 + 34 * m), UP, 44 + 7 * m, 31, 15, 12, JADE if m % 2 == 0 else W.BLUE)
    for e in (-1, 1):
        w.rod([h - UP * 154 + s * 30 * e, h - UP * 160 + s * 40 * e + f * 74, h - UP * 214 + s * 40 * e + f * 82], 30, 28, 46, RUBY, normal=UP)
    w.part = "bucket"; b = np.array([170.0, -480.0, 720.0])
    for m in range(3):
        w.ring(b + UP * 30 * m, UP, 34 + 6 * m, 28, 12, 11, W.BLUE if m % 2 else GOLD)
    w.part = "cat by the saucer"; k = np.array([-230.0, -470.0, 700.0]); w.rod([k - UP * 26, k + UP * 14, k + UP * 44], 54, 46, 34, RUBY, normal=Z, taper=lambda t: 1.1 - 0.4 * t); h = k + UP * 86; orb(w, h, 31, 14, RUBY, 9)
    for e in (-1, 1):
        w.plate(h + np.array([17.0 * e, 35, 0]), Z, UP, (17, 9, 28), RUBY); w.plate(h + np.array([12.0 * e, 4, 32]), Z, UP, (11, 8, 13), GOLD)
    w.rod([k + np.array([30.0, -30, 0]), k + np.array([74.0, -34, 10]), k + np.array([96.0, 6, 10])], 15, 13, 32, RUBY, normal=Z); w.part = "saucer"; w.ring(k + np.array([-100.0, -56, 20]), UP, 42, 18, 24, 12, W.BLUE); w.part = "brick of the floor"
    for i in range(-5, 6):
        for j in range(17):
            p = np.array([i * 94.0 + 47 * (j % 2), GROUND - 14, 800.0 - 92 * j])
            if 560 < np.linalg.norm(p) < 1070:
                w.plate(p, UP, X, (82, 22, 86), JADE if (i + 2 * j) % 3 else GOLD)


def build(w):
    churn(w)
    shed(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "knob of the lid", "lid of the churn", "neck of the churn", "handle of the churn", "gold band of the churn", "drop of milk", "churn", "tail of a cow", "patch of a cow", "udder", "cow", "leg of a cow", "letter", "name board", "eye of the sheep", "face of the sheep", "bell of the sheep", "wool of the sheep", "box", "leg of the sheep", "post of the shed", "beam of the shed", "lamp on a wire", "Mr Tuck", "bucket", "cat by the saucer", "saucer", "brick of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Cleanover", "cytoplasm": ("Milking", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
