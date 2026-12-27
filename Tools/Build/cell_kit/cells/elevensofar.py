"""The palace pond, Wednesday, by appointment."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "elevensofar"
SEED = 5598
NAME = "She Has Kissed Eleven of Them So Far"
DESCRIPTION = "They have all got a number. It is done in the garden now, at a small desk, with a cloth on it, because of the carpets. The core is the golden ball, which started it. The princess has been at it since ten. She takes the next one, and reads the card, and shuts her eyes, and does it, and waits for as long as it says in the book, and then she says thank you for coming. The footman has a towel and a glass of water and a small mint. Eleven frogs have gone home by the side gate and they were very nice about it. One of them asked if there was anything in writing. There are thirty four to go. Number twelve is a toad. He has not said that he is a toad. He has come in a collar, with some duckweed in a jar, because you should not come with nothing. The one behind him has been round three times. Her father can see it all from the window and has said that there is always the archduke. She has told him that she would sooner have a frog."
ORIGIN = {
    "maker": "the princess at the desk",
    "today": "who says thank you for coming",
    "needs": "a great golden ball with bands, a pond with lily pads and flowers, a small desk with a cloth and a stamp, a princess with a crown and shut eyes, a toad with a collar and a jar, a long queue of frogs with numbers, a footman with a towel and a glass, a king at a window, a palace with towers and flags, bulrushes, a garden wall and a path",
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
GROUND = -590.0


def look(w, h, f, k, skin, eye_t, mouth="smile", nose=True):
    """A head at h that faces f: eyes, nose and mouth first, then the ball. Gives its three directions."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + (f * 46 + s * 18 * e + u * 9) * k, f, 15.5 * k, 10, 9 * k, 11, eye_t); w.plate(h + (f * 46 + s * 18 * e + u * 9) * k, f, u, (12.5 * k, 8, 12.5 * k), W.BLUE)
    if nose:
        w.plate(h + (f * 59 - u * 6) * k, f, u, (17 * k, 14, 14 * k), skin)
    if mouth == "smile":
        for q in (-1, 0, 1):
            w.plate(h + (f * 47 + s * 13 * q - u * (28 - 6 * abs(q))) * k, f, W.unit(s + u * 0.4 * q), (8, 9, 12 * k), RUBY if skin != RUBY else JADE)
    elif mouth == "o":
        w.ring(h + (f * 47 - u * 26) * k, f, 10 * k, 9, 8, 8, RUBY if skin != RUBY else JADE)
    else:
        w.plate(h + (f * 47 - u * 26) * k, f, s, (8, 9, 24 * k), RUBY if skin != RUBY else JADE)
    orb(w, h, 41 * k, 18, skin, 10); return f, s, u


def coat(w, h, k, n, t, radii=(44, 60, 64, 66, 70, 74, 78, 82), neck=None):
    for m in range(n):
        w.ring(h - UP * (62 + 35 * m) * k, UP, radii[min(m, len(radii) - 1)] * k, 32 * k, 17, 14, (neck if neck is not None else t) if m == 0 else t)


def arm(w, h, s, e, f, k, elbow, hand, t):
    """Elbow and hand are (along s times e, up, forwards) from the middle of the head."""
    P = [h + (s * v[0] * e + UP * v[1] + f * v[2]) * k for v in ((62, -86, 0), elbow, hand)]; w.rod(P, 26 * k, 24, 48 * k, t, normal=f); return P[-1]


def brim(w, h, u, f, k, t, band, r=66, back=8, tall=2):
    w.ring(h + (u * 38 - f * back) * k, u, r * k, 11, 30 * k, 15, t)
    for m in range(tall):
        w.ring(h + (u * (60 + 32 * m) - f * back) * k, u, 41 * k, 30 * k, 14, 12, band if m == 0 else t)
    w.plate(h + (u * (48 + 32 * tall) - f * back) * k, u, f, (56 * k, 11, 56 * k), t)


def golden(w):
    w.part = "band of the golden ball"
    for ax in (UP, X, Z):
        a1 = W.unit(np.cross(ax, np.array([0.3, 0.4, 0.86]))); a2 = np.cross(ax, a1)
        for q in range(40):
            a = 2 * math.pi * q / 40; d = a1 * math.cos(a) + a2 * math.sin(a); w.plate(d * 502, d, a2 * math.cos(a) - a1 * math.sin(a), (38, 16, 74), RUBY if q % 2 else W.BLUE)
    w.part = "jewel on the ball"
    for d in (X, -X, UP, -UP, Z, -Z):
        w.ring(d * 522, d, 52, 22, 24, 12, JADE); w.plate(d * 530, d, W.unit(np.cross(d, np.array([0.3, 0.5, 0.8]))), (52, 20, 52), W.BLUE)
    w.part = "golden ball"
    for m in range(1, 17):
        v = m * math.pi / 17; r = 482 * math.sin(v); n = max(6, int(2 * math.pi * r / 88))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]); w.plate(d * 482, d, np.array([-math.sin(a), 0, math.cos(a)]), (84, 13, 2 * math.pi * r / n - 5), GOLD)


def frog(w, c, f, k, t, num=None, toad=False):
    """A frog that sits up, c on the ground under it."""
    fl = W.unit(np.array([f[0], 0, f[2]], float)); s = np.cross(UP, fl); g = W.unit(np.array(f, float)); u = np.cross(g, s); u = u if u[1] > 0 else -u; h = c + (UP * 150 + fl * 14) * k; w.part = "toad" if toad else "frog"; name = w.part; pale = W.BLUE if t != W.BLUE else JADE; w.part = "eye of a frog"
    for e in (-1, 1):
        o = h + (u * 46 + s * 36 * e + g * 14) * k; w.ring(o + g * 24 * k, g, 17 * k, 13, 10 * k, 10, GOLD if t != GOLD else RUBY); w.plate(o + g * 27 * k, g, s, (11 * k, 11, 18 * k), W.BLUE); orb(w, o, 25 * k, 9, t, 9)
    w.part = "mouth of a frog"
    for q in range(-3, 4):
        a = q * 0.36; w.plate(h + (g * 62 * math.cos(a) + s * 74 * math.sin(a) - u * (8 - 10 * abs(q) / 3)) * k, W.unit(g * math.cos(a) + s * math.sin(a)), W.unit(s * math.cos(a) - g * math.sin(a)), (9, 11, 24 * k), RUBY if t != RUBY else GOLD)
    w.part = name
    for m, (y, a, b) in enumerate(((26, 58, 44), (2, 70, 54), (-24, 62, 50))):
        for q in range(14):
            v = 2 * math.pi * q / 14; o = g * math.cos(v) * b + s * math.sin(v) * a; w.plate(h + (o + u * y) * k, W.unit(g * math.cos(v) / b + s * math.sin(v) / a + u * (0.006 if m == 0 else 0)), u, (2 * math.pi * (a + b) / 2 / 14 * k - 3, 13, 25 * k), t if m < 2 or math.cos(v) < 0.4 else pale)
    for m, r in enumerate((52, 66, 72)):
        for q in range(14):
            v = 2 * math.pi * q / 14; d = fl * math.cos(v) + s * math.sin(v); w.plate(c + (d * r + UP * (98 - 33 * m)) * k, d, UP, (2 * math.pi * r / 14 * k - 3, 13, 31 * k), pale if math.cos(v) > 0.5 else t)
    for e in (-1, 1):
        w.rod([c + (s * 62 * e + UP * 84 + fl * 10) * k, c + (s * 74 * e + UP * 48 + fl * 50) * k, c + (s * 46 * e + UP * 12 + fl * 84) * k], 21 * k, 20, 42 * k, t, normal=fl); w.rod([c + (s * 62 * e + UP * 30 - fl * 20) * k, c + (s * 118 * e + UP * 56 + fl * 20) * k, c + (s * 112 * e + UP * 12 + fl * 66) * k], 30 * k, 26, 52 * k, t, normal=UP)
        for q in (-1, 0, 1):
            w.plate(c + (s * (116 * e + 15 * q) + UP * 10 + fl * 98) * k, UP, fl, (12 * k, 10, 34 * k), t)
    if num is not None:
        w.part = "number of a frog"; p = c + (fl * 100 + UP * 96) * k; n = W.unit(fl + UP * 0.3); w.plate(p, n, UP, (62 * k, 10, 52 * k), W.BLUE if pale != W.BLUE else RUBY); write_(w, str(num), p + n * 12, n, W.unit(UP - fl * 0.3), 7.5 * k, 8, GOLD if t != GOLD else JADE)


def garden(w):
    w.part = "stamp and book"; D = np.array([-250.0, -400.0, 640.0]); n = W.unit(np.array([0.40, 0, 0.92])); s = W.unit(np.cross(UP, n)); w.plate(D + UP * 24 + n * 10 - s * 30, W.unit(UP + n * 0.2), s, (58, 14, 84), W.BLUE); w.rod([D + UP * 20 + s * 70, D + UP * 58 + s * 70], 22, 22, 40, RUBY, normal=n); w.part = "small desk"
    for i in (-1, 0, 1):
        for j in (0, 1):
            w.plate(D + s * 82 * i + n * (62 * j - 30), UP, s, (60, 14, 79), RUBY)
        for m in range(2):
            w.plate(D + s * 82 * i + n * 70 - UP * (42 + 66 * m), n, UP, (79, 12, 62), GOLD if m else RUBY)
    w.part = "princess"; h = np.array([-330.0, -190.0, 520.0]); f = W.unit(np.array([0.58, 0.14, 0.80])); s1 = W.unit(np.cross(UP, f)); u = np.cross(f, s1); w.part = "shut eye"
    for e in (-1, 1):
        for q in range(4):
            a = (q - 1.5) * 0.45; w.plate(h + (f * 58 + s1 * (23 * e + 19 * math.sin(a)) + u * (14 - 13 * math.cos(a))), W.unit(f + s1 * 0.2 * e), W.unit(s1 * math.cos(a) + u * math.sin(a)), (8, 11, 11), RUBY)
    w.part = "princess"; w.ring(h + f * 62 - u * 28, f, 12, 13, 9, 8, RUBY); w.plate(h + f * 72 - u * 4, f, u, (15, 14, 14), GOLD); orb(w, h, 52, 22, GOLD, 11); w.part = "crown"; w.ring(h + u * 50 - f * 8, u, 50, 24, 13, 14, W.BLUE)
    for q in range(7):
        a = 0.8976 * q; o = f * math.cos(a) + s1 * math.sin(a); w.plate(h + u * 80 - f * 8 + o * 50, o, u, (17, 12, 34), W.BLUE); orb(w, h + u * 106 - f * 8 + o * 50, 9, 5, RUBY, 6)
    w.part = "hair of the princess"
    for q in range(9):
        a = math.pi * (0.55 + 0.9 * q / 8); o = f * math.cos(a) + s1 * math.sin(a); w.rod([h + o * 62 + u * 24, h + o * 74 - u * 40, h + o * 80 - UP * 110, h + o * 76 - UP * 160], 28, 16, 62, RUBY, normal=o)
    w.part = "princess"; coat(w, h - UP * 8, 1.2, 8, JADE, (42, 58, 56, 52, 62, 74, 86, 96)); arm(w, h, s1, 1, f, 1.2, (92, -128, 26), (60, -146, 92), JADE); arm(w, h, s1, -1, f, 1.2, (92, -128, 26), (50, -146, 92), JADE)
    frog(w, np.array([40.0, GROUND + 90, 690.0]), (-0.70, 0.30, 0.62), 1.0, RUBY, 12, True); w.part = "stool of the toad"
    for m in range(2):
        w.ring(np.array([40.0, GROUND + 70 - 36 * m, 690.0]), UP, 74 + 6 * m, 32, 20, 15, GOLD if m == 0 else W.BLUE)
    w.part = "collar of the toad"; c = np.array([40.0, GROUND + 90, 690.0]); fl = W.unit(np.array([-0.70, 0, 0.62])); w.ring(c + UP * 118 + fl * 6, UP, 68, 13, 18, 14, W.BLUE); w.part = "jar of duckweed"; c = np.array([-90.0, GROUND + 40, 760.0])
    for m in range(3):
        w.ring(c + UP * 30 * m, UP, 32 if m < 2 else 24, 27, 10, 10, W.BLUE if m != 1 else JADE)
    for q, (x, z, k, t) in enumerate(((255.0, 640.0, 1.05, JADE), (425.0, 560.0, 1.05, GOLD), (575.0, 440.0, 1.1, JADE), (690.0, 290.0, 1.15, W.BLUE), (770.0, 110.0, 1.2, JADE), (810.0, -90.0, 1.25, GOLD), (800.0, -300.0, 1.3, JADE), (720.0, -500.0, 1.35, RUBY))):
        frog(w, np.array([x, GROUND + 20 + 14 * q, z]), (-0.45, 0.24 - 0.03 * q, 0.85), k, t, 13 + q if q < 5 else None)
    w.part = "footman"; h = np.array([-590.0, -110.0, 400.0]); f, s2, u = look(w, h, (0.55, 0.06, 0.82), 1.1, GOLD, JADE, "flat"); w.part = "wig of the footman"; w.ring(h + u * 28 - f * 12, u, 54, 32, 17, 15, W.BLUE)
    for e in (-1, 1):
        for m in range(2):
            w.ring(h + s2 * 56 * e - u * (2 + 26 * m), s2, 15, 24, 9, 8, W.BLUE)
    w.part = "footman"; coat(w, h, 1.1, 10, RUBY, (44, 60, 62, 60, 60, 64, 58, 54, 52, 50), W.BLUE)
    for m in range(4):
        w.plate(h - UP * (108 + 40 * m) + W.unit(np.array([f[0], 0, f[2]])) * 90, W.unit(np.array([f[0], 0, f[2]])), UP, (15, 11, 15), GOLD)
    g1 = arm(w, h, s2, -1, f, 1.1, (98, -136, 24), (76, -128, 92), RUBY); g2 = arm(w, h, s2, 1, f, 1.1, (98, -130, 24), (90, -92, 92), RUBY); w.part = "towel and glass"
    for m in range(4):
        w.plate(g1 + f * 14 - UP * (32 * m - 14), W.unit(f + UP * 0.1), UP, (64, 14, 30), W.BLUE if m != 2 else JADE)
    for m in range(2):
        w.ring(g2 + UP * (26 + 28 * m), UP, 17 + 3 * m, 26, 8, 9, JADE)
    w.part = "tower of the palace"
    for x, z, H, r in ((-820.0, -320.0, 7, 98), (-520.0, -760.0, 9, 92), (420.0, -830.0, 9, 92)):
        for m in range(H):
            p = np.array([x, GROUND + 66 + 92 * m, z])
            if np.linalg.norm(p) < 1050:
                w.ring(p, UP, r, 88, 18, 14, W.BLUE if m % 3 else JADE)
        for m in range(4):
            p = np.array([x, GROUND + 66 + 92 * H + 44 * m - 20, z])
            if np.linalg.norm(p) < 1060:
                w.ring(p, UP, (118, 88, 58, 28)[m], 46, 18, (15, 12, 9, 6)[m], RUBY)
    w.part = "king at the window"; c = np.array([-735.0, 10.0, -250.0]); n = W.unit(np.array([0.75, 0, 0.66])); h = c + n * 62; f, s3, u = look(w, h, (0.75, -0.05, 0.66), 0.9, GOLD, RUBY, "flat"); w.ring(h + u * 44, u, 42, 26, 12, 11, GOLD)
    for q in range(3):
        w.plate(h + f * 44 - u * (40 + 8 * (q == 1)) + s3 * 24 * (q - 1), f, u, (22, 12, 34), W.BLUE)
    w.part = "lily pad and flower"
    for q, (x, z) in enumerate(((120.0, 430.0), (-120.0, 470.0), (260.0, 300.0), (-60.0, 300.0), (330.0, 60.0), (-380.0, 180.0), (180.0, -420.0), (-240.0, -430.0))):
        c = np.array([x, GROUND + 22, z])
        for m in range(8):
            a = 2 * math.pi * m / 9 + q; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + d * 44, UP, d, (30, 11, 62), JADE)
        if q % 2 == 0:
            for m in range(7):
                a = 0.8976 * m; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + d * 22 + UP * 34, W.unit(d + UP * 0.3), UP, (18, 9, 38), RUBY)
            orb(w, c + UP * 32, 10, 5, GOLD, 6)
    w.part = "bulrush"; r = np.random.default_rng(9)
    for q in range(22):
        a = r.uniform(math.pi * 1.05, math.pi * 1.95); R = r.uniform(620, 720); p = np.array([R * math.cos(a), GROUND + 24, R * math.sin(a)]); H = r.uniform(160, 280); w.rod([p, p + UP * H * 0.5, p + UP * H], 10, 10, 72, JADE, normal=Z); w.rod([p + UP * (H + 8), p + UP * (H + 70)], 24, 24, 62, GOLD, normal=Z)
    w.part = "garden wall"
    for q in range(48):
        a = 2 * math.pi * q / 48; d = np.array([math.cos(a), 0, math.sin(a)])
        for m in range(2):
            p = d * 955 + UP * (GROUND + 64 + 74 * m)
            if p[2] < 380:
                w.plate(p, d, UP, (119, 16, 70), RUBY if (q + m) % 4 == 0 else W.BLUE)
    w.part = "pond"
    for m in range(5):
        R = 60 + 104.0 * m; n2 = max(6, int(2 * math.pi * R / 112))
        for q in range(n2):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n2; w.plate(np.array([R * math.cos(a), GROUND - 6, R * math.sin(a)]), UP, np.array([-math.sin(a), 0, math.cos(a)]), (66 if m % 2 else 98, 12, 2 * math.pi * R / n2 - 8), W.BLUE)
    w.part = "garden path"
    for m in range(4):
        R = 590 + 112.0 * m; n2 = int(2 * math.pi * R / 116)
        for q in range(n2):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n2; p = np.array([R * math.cos(a), GROUND + 4, R * math.sin(a)])
            if np.linalg.norm(p) < 1052 and p[2] < 860:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (106, 14, 2 * math.pi * R / n2 - 7), JADE if (q + m) % 3 == 0 else W.BLUE)


def build(w):
    golden(w)
    garden(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "band of the golden ball", "jewel on the ball", "golden ball", "stamp and book", "small desk", "princess", "shut eye", "crown", "hair of the princess", "toad", "frog", "eye of a frog", "mouth of a frog", "number of a frog", "stool of the toad", "collar of the toad", "jar of duckweed", "footman", "wig of the footman", "towel and glass", "tower of the palace", "king at the window", "lily pad and flower", "bulrush", "garden wall", "pond", "garden path")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Castle", "membrane": "Pines", "cytoplasm": ("Leapyear", "clumps"), "sky": "Stillwater"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Egret", "element": "Space", "count": 4},
]
HIVES = []
