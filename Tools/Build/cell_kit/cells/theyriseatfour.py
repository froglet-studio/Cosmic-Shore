"""The bake house at the bottom of Mill Lane, before anybody else is up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "theyriseatfour"
SEED = 5604
NAME = "They Rise at Four"
DESCRIPTION = "They have been asleep since midnight in their tins, with a cloth over them, and now they are getting up. You cannot hurry them. The core is the oven, and it has been lit since three, and they think that it is the sun. Most of them are up as far as the elbows. The cottage loaf has got her hair done already. The long French ones are out on the floor doing their exercises, one two, one two, touch your toes, and one of them has touched her toes and cannot get back up. There is a plait who has to be done again every morning because she will sleep on it. The baker goes round with the lamp and says good morning to every one of them by name. There are two hundred and six. The big brown farmhouse at the end of the row has pulled the cloth back over his head. He says that he is a slow riser. He has said it every morning for eleven years, and the baker has laughed every time."
ORIGIN = {
    "maker": "the big farmhouse loaf",
    "today": "who has pulled the cloth back over his head",
    "needs": "a round brick oven with a fire in its mouth, a chimney, loaves with faces sitting up in tins with cloths over them, a farmhouse loaf under a cloth, long French loaves with arms doing exercises, a cottage loaf with a bun, a baker in a tall hat with a lamp, a boy with a sack of flour, a long wooden shovel, sacks, a cat, shelves of tins and a floor of flag stones",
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


def oven(w):
    w.part = "fire in the oven"
    for q in range(-4, 5):
        L = (0.62, 0.95, 0.75, 1.15, 0.9, 1.2, 0.7, 1.0, 0.6)[q + 4]
        for m in range(4):
            w.plate(np.array([62.0 * q + 12 * math.sin(m * 2 + q), -150.0 + 62 * m * L, 534.0]), Z, W.unit(np.array([0.25 * math.sin(m * 2.2 + q), 1, 0])), (54 - 12 * m, 14, 60 * L), GOLD if m < 2 else RUBY)
    w.part = "mouth of the oven"
    for q in range(17):
        a = math.pi * q / 16; w.plate(np.array([330 * math.cos(a), -130 + 330 * math.sin(a), 520.0]), Z, np.array([math.cos(a), math.sin(a), 0]), (62, 70, 74), W.BLUE if q % 2 else GOLD)
    for i in range(-5, 6):
        w.plate(np.array([72.0 * i, -196.0, 545.0]), UP, Z, (69, 34, 96), W.BLUE if i % 2 else GOLD)
    w.part = "brick of the oven"
    for m in range(1, 21):
        v = math.pi * m / 21; r = 496 * math.sin(v); y = 496 * math.cos(v); n = max(6, int(2 * math.pi * r / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)])
            if d[2] > 0 and math.hypot(d[0] * 496, max(0, d[1] * 496 + 130)) < 300 and d[1] * 496 > -190:
                w.part = "dark of the oven"; w.plate(d * 482, d, UP, (100, 12, 66), RUBY); w.part = "brick of the oven"
            else:
                w.plate(d * 496, d, UP, (2 * math.pi * r / n - 5, 26, 69), (JADE, W.BLUE, JADE, RUBY)[(q + m * 2) % 4])
    w.part = "chimney"
    for m in range(5):
        for q in range(8):
            a = math.pi * (q + 0.5 * (m % 2)) / 4; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(d * 118 + UP * (545 + 84 * m), d, UP, (88, 24, 80), JADE if (q + m) % 2 else W.BLUE)


def loaf(w, c, f, R, t, eyes, arms, name="loaf getting up", mouth="o", pose=0):
    """A round loaf that sits up in a tin: a ball with two cuts on its head, a face and two short arms."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "face of a loaf"
    for e in (-1, 1):
        if pose == 1 and e == 1 or pose == 2:
            w.plate(c + f * R * 1.02 + s * R * 0.36 * e + u * R * 0.18, f, s, (9, 10, R * 0.36), eyes)
        else:
            w.ring(c + f * R * 1.0 + s * R * 0.36 * e + u * R * 0.18, f, R * 0.15, 12, R * 0.12, 8, W.BLUE if t != W.BLUE else RUBY); w.plate(c + f * (R * 1.0 + 8) + s * R * 0.36 * e + u * R * 0.18, f, u, (R * 0.15, 9, R * 0.17), eyes)
    if mouth == "o":
        w.ring(c + f * R * 0.98 - u * R * 0.30, W.unit(f - u * 0.25), R * 0.20, 13, R * 0.12, 10, eyes)
    else:
        for q in range(-2, 3):
            w.plate(c + f * R * (1.0 - 0.03 * q * q) + s * R * 0.17 * q - u * R * (0.40 - 0.035 * q * q), f, W.unit(s + u * 0.18 * q), (R * 0.09, 10, R * 0.17), eyes)
    w.part = name
    for m in range(3 if R < 100 else 0):
        w.plate(c + W.unit(u * 1.0 + f * (0.55 - 0.5 * m)) * R * 1.03, W.unit(u + f * (0.55 - 0.5 * m)), W.unit(s + f * 0.35), (R * 0.15, 12, R * 0.95), W.BLUE if t != W.BLUE else GOLD)
    orb(w, c, R, 24 if R < 100 else 90, t, 13)
    if arms:
        for e in (-1, 1):
            a = c + s * R * 0.92 * e - u * R * 0.1; w.rod([a, a + s * R * 0.55 * e + u * R * 0.35, a + s * R * (0.50 + 0.2 * (e == 1)) * e + u * R * 1.15], R * 0.24, R * 0.22, R * 0.6, t, normal=f); orb(w, a + s * R * (0.50 + 0.2 * (e == 1)) * e + u * R * 1.35, R * 0.18, 6, t, 8)
    return s


def tin(w, c, f, R, t, cloth):
    f = W.unit(np.array([f[0], 0.0, f[2]])); s = np.cross(UP, f); w.part = "tin"
    for m in range(2):
        for e in (-1, 1):
            for i in (-1, 0, 1):
                w.plate(c + f * e * R * (1.05 + 0.06 * m) + s * i * R * 0.80 + UP * (R * 0.5 * m - R * 1.05), f * e, UP, (R * 0.77, 11, R * 0.48), t)
            w.plate(c + s * e * R * (1.22 + 0.06 * m) + UP * (R * 0.5 * m - R * 1.05), s * e, UP, (R * 1.9, 11, R * 0.48), t)
    if cloth is not None:
        w.part = "cloth over a loaf"
        for i in range(-2, 3):
            w.plate(c + f * R * 1.26 + s * i * R * 0.50 - UP * R * (0.62 + 0.10 * (i % 2)), W.unit(f + UP * 0.25), UP, (R * 0.48, 10, R * 0.66), cloth)


def bake_house(w):
    c = np.array([300.0, -300.0, 690.0]); w.part = "cloth over the farmhouse"; f = W.unit(np.array([-0.46, 0.44, 0.77])); s = W.unit(np.cross(UP, f))
    for m in range(4):
        v = 0.25 + 0.36 * m; n = max(5, int(2 * math.pi * 132 * math.sin(v) / 50))
        for q in range(n):
            a = 2 * math.pi * q / n; o = UP * math.cos(v) + (f * math.cos(a) + s * math.sin(a)) * math.sin(v)
            if not (v > 0.6 and o @ f > 0.35): w.plate(c + o * 138, o, W.unit(np.cross(o, UP + 0.01 * X)), (49, 10, 2 * math.pi * 132 * math.sin(v) / n - 3), JADE)
    u = np.cross(f, s); w.part = "sleepy face"
    for e in (-1, 1):
        for q in range(-3, 4):
            b = 0.40 * e + 0.075 * q; v = 0.12 - 0.045 * (9 - q * q) / 3; o = W.unit(f + s * math.tan(b) + u * v); w.plate(c + o * 128, o, W.unit(s + u * 0.12 * q), (17, 17, 15), W.BLUE)
        for q in (-1, 0, 1):
            o = W.unit(f + s * math.tan(0.40 * e + 0.15 * q) - u * 0.17); w.plate(c + o * 127, o, W.unit(-u + s * 0.4 * q), (9, 14, 22), W.BLUE)
    for q in range(-4, 5):
        o = W.unit(f + s * 0.10 * q - u * (0.52 - 0.013 * q * q)); w.plate(c + o * 128, o, W.unit(s + u * 0.12 * q), (17, 17, 15), W.BLUE)
    w.part = "big farmhouse loaf"; orb(w, c, 118, 90, GOLD, 13); tin(w, c, f, 118, RUBY, W.BLUE)
    w.part = "hand that holds the cloth"
    for e in (-1, 1):
        orb(w, c + s * 86 * e + UP * 74 + f * 104, 24, 9, GOLD, 9)
    R = 70.0
    for q, (x, y, z, t, cl, arms, mo, po, tt) in enumerate(((560.0, -320.0, 510.0, GOLD, W.BLUE, True, "o", 2, JADE), (740.0, -300.0, 310.0, W.BLUE, RUBY, True, "smile", 0, GOLD), (820.0, -280.0, 90.0, GOLD, W.BLUE, True, "o", 2, RUBY), (850.0, -260.0, -140.0, GOLD, JADE, True, "smile", 0, JADE), (810.0, -240.0, -370.0, W.BLUE, RUBY, True, "o", 2, GOLD))):
        c = np.array([x, y, z]); f = W.unit(np.array([-0.55, 0.15, 0.80])); loaf(w, c, f, R + 8 * (q == 0), t, RUBY if t != RUBY else JADE, arms, "loaf getting up", mo, po); tin(w, c, f, R + 8 * (q == 0), tt, cl); w.part = "bench"
        for i in (-1, 0, 1):
            w.plate(c + np.array([70.0 * i, -132.0, -40.0 * i]), UP, Z, (68, 20, 170), GOLD if q % 2 else W.BLUE)
        for i in (-1, 1):
            w.rod([c + np.array([70.0 * i, -150.0, 0.0]), np.array([x + 70.0 * i, GROUND + 26, z])], 22, 22, 60, JADE, normal=Z)
    for e, y0 in ((1, 120.0), (-1, 120.0)):
        for k in range(2):
            for j in range(5):
                x = 870.0 * e; z = 300.0 - 170 * j; y = y0 + 230 * k; p = np.array([x, y, z])
                if np.linalg.norm(p) < 985:
                    w.part = "shelf of tins"; w.plate(p - UP * 72, UP, Z, (150, 16, 166), JADE); f = W.unit(np.array([-0.7 * e, -0.15, 0.70])); q = j + k
                    loaf(w, p, f, 46, (GOLD, W.BLUE, GOLD)[q % 3], RUBY, q % 2 == 0, "loaf on the shelf", "o" if q % 2 else "smile", (0, 2)[q % 2]); tin(w, p, f, 46, (RUBY, GOLD, W.BLUE)[q % 3], None)
    for q, (x, z, bend) in enumerate(((-40.0, 760.0, 0), (-560.0, 420.0, 1), (-700.0, 330.0, 0), (-810.0, 90.0, 0))):
        w.part = "long French loaf"; f = W.unit(np.array([0.30 + 0.1 * q, 0.10, 0.90])); s = W.unit(np.cross(UP, f)); b = np.array([x, GROUND + 70, z]); L = 6 if q else 5; P = []
        for m in range(L):
            if bend and m > 2:
                P.append(b + UP * (46 * 3 - 4 - 24 * (m - 3) ** 2 * 0.5) + s * (52 * (m - 2)))
            else:
                P.append(b + UP * 48 * m + s * (0 if bend else 14 * math.sin(m * 0.6)))
        for m in range(L):
            d = W.unit(P[min(m + 1, L - 1)] - P[max(m - 1, 0)]); w.ring(P[m], d, 44 - 8 * (m == 0) - 10 * (m == L - 1), 45, 17, 12, GOLD)
            if m % 2 and not bend:
                w.plate(P[m] + f * 48, f, W.unit(s + UP * 0.6), (15, 13, 58), W.BLUE)
        d = W.unit(P[-1] - P[-2]); orb(w, P[-1] + d * 26, 32, 8, GOLD, 10); w.part = "face of a loaf"; h = P[-1] - d * 6
        for e in (-1, 1):
            t2 = s if not bend else UP; w.ring(h + f * 42 + t2 * 17 * e, f, 9, 13, 9, 7, W.BLUE); w.plate(h + f * 50 + t2 * 17 * e, f, UP, (8, 9, 10), RUBY)
        w.ring(h + f * 44 - d * 30, f, 10, 13, 9, 7, RUBY); w.part = "arm of a French loaf"; sh = P[-2] if not bend else P[2]
        for e in (-1, 1):
            if bend: w.rod([P[4] + f * 44 * e, P[4] + f * 48 * e - UP * 60 + s * 20, P[4] + f * 46 * e - UP * 120 + s * 30], 16, 15, 58, GOLD, normal=s)
            else: w.rod([sh + s * 46 * e, sh + s * 92 * e + UP * 30, sh + s * (62 if e > 0 else 100) * e + UP * 104], 16, 15, 58, GOLD, normal=f)
        for e in (-1, 1):
            w.rod([b + s * 20 * e - UP * 20, b + s * 24 * e - UP * 50], 16, 16, 28, RUBY, normal=f)
    w.part = "baker"; h = np.array([-330.0, -150.0, 660.0]); f, s, u = look(w, h, (0.42, 0.18, 0.88), 1.15, W.BLUE, JADE); w.part = "tall hat of the baker"
    for m in range(4):
        w.ring(h + u * (42 + 34 * m) - f * 8, u, (54, 54, 68, 58)[m], 33, 14, 14, GOLD)
    w.part = "baker"; coat(w, h, 1.15, 9, RUBY, (48, 74, 84, 92, 96, 96, 94, 92, 90), W.BLUE); w.part = "apron of the baker"; fl = W.unit(np.array([f[0], 0, f[2]]))
    for i in (-1, 0, 1):
        for m in range(5):
            a = 0.42 * i; o = fl * math.cos(a) + s * math.sin(a); w.plate(h - UP * (166 + 48 * m) + o * 134, o, UP, (46, 11, 45), W.BLUE)
    w.part = "baker"; g = arm(w, h, s, 1, f, 1.15, (110, -70, 24), (128, 6, 84), RUBY); arm(w, h, s, -1, f, 1.15, (112, -124, 0), (78, -176, 56), RUBY); w.part = "lamp of the baker"; w.ring(g + UP * 34, f, 20, 12, 8, 9, JADE); w.ring(g - UP * 4 + f * 10, UP, 32, 11, 24, 10, JADE); w.ring(g - UP * 36 + f * 10, UP, 30, 44, 10, 10, GOLD); w.ring(g - UP * 68 + f * 10, UP, 34, 12, 28, 10, JADE)
    w.part = "cat"; h = np.array([-560.0, -500.0, 700.0]); f = W.unit(np.array([0.1, 0.55, 0.85])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    orb(w, h, 36, 16, JADE, 10)
    for e in (-1, 1):
        w.plate(h + u * 38 + s * 22 * e, f, W.unit(u + s * 0.35 * e), (20, 12, 28), JADE); w.plate(h + f * 40 + s * 14 * e + u * 6, f, u, (10, 9, 14), GOLD)
    w.plate(h + f * 41 - u * 8, f, s, (8, 9, 12), RUBY); w.part = "sack of flour"
    for q, (x, z) in enumerate(((-560.0, -330.0), (-690.0, -260.0), (-620.0, -430.0))):
        for m in range(4):
            w.ring(np.array([x, GROUND + 44 + 52 * m, z]), UP, (66, 74, 70, 42)[m], 50, 16, 13, W.BLUE if m != 1 else RUBY)
    w.part = "wooden shovel"; w.rod(W.resample([np.array([-470.0, GROUND + 30, 330.0]), np.array([-545.0, 180.0, 300.0])], 88), 20, 20, 86, GOLD, normal=Z)
    for i in (-1, 0, 1):
        for m in range(2):
            w.plate(np.array([-556.0 - 14 * m + 46 * i, 224.0 + 76 * m, 298.0]), Z, UP, (44, 14, 74), GOLD)
    w.part = "floor of flag stones"
    for i in range(-8, 9):
        for j in range(14):
            p = np.array([i * 114.0 + 40 * (j % 2), GROUND - 6, 810.0 - 114 * j])
            if np.linalg.norm(p) < 1050:
                w.plate(p, UP, X, (109, 14, 109), (JADE, W.BLUE, RUBY)[(i * 2 + j * 3) % 5 % 3])


def build(w):
    oven(w)
    bake_house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fire in the oven", "mouth of the oven", "brick of the oven", "dark of the oven", "chimney", "cloth over the farmhouse", "big farmhouse loaf", "sleepy face", "face of a loaf", "hand that holds the cloth", "tin", "cloth over a loaf", "loaf getting up", "bench", "shelf of tins", "loaf on the shelf", "long French loaf", "arm of a French loaf", "baker", "tall hat of the baker", "apron of the baker", "lamp of the baker", "cat", "sack of flour", "wooden shovel", "floor of flag stones")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Lampions", "cytoplasm": ("Petal", "streams"), "sky": "Bothsides"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
