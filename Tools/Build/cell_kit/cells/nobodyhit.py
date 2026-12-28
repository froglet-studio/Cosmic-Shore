"""The dodgem cars at the fair, a quarter to nine, the third go."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "nobodyhit"
SEED = 5594
NAME = "He Has Never Hit Anybody"
DESCRIPTION = "He has got driving gloves. He has got a cushion, and a flask, and he looked under the car before he got in. The core is the big ball of lamps over the track. When the music began he put his arm out, and waited for a gap, and pulled off nicely, and he has kept to eight miles an hour and to the left ever since. There is a queue behind him now. The nun has been trying to pass since the second corner. The boy with the candy floss has leaned on his horn, and there is no horn. A sergeant of police has joined on at the back without quite knowing why. He came to the zebra crossing. He brought that himself, in a roll. He has stopped at it, and he is letting a duck go over, and he has lifted one finger from the wheel to the duck. It is sixty years without a scratch. His wife says that he is only happy here. Everywhere else, he says, they drive like lunatics."
ORIGIN = {
    "maker": "the man in the driving gloves",
    "today": "who has let the duck go over",
    "needs": "a great ball of lamps, a ring of dodgem cars with bumpers, poles and sparks, an old man in a cap and gloves with his arm out, a nun, a boy with candy floss, a sergeant with a helmet, a bear in a scarf, a zebra crossing, a duck, a net of wire overhead, a fence with bulbs, a pay box and a floor of steel plates",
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


def lamps(w):
    for q in range(120):
        y = 1 - 2 * (q + 0.5) / 120; a = q * 2.399963; h = math.sqrt(1 - y * y); d = np.array([math.cos(a) * h, y, math.sin(a) * h]); t = (GOLD, RUBY, JADE)[int((math.atan2(d[2], d[0]) + math.pi) / (2 * math.pi) * 12 + 2.2 * y) % 3]; w.part = "lamp of the ball"; g = W.unit(np.cross(d, UP + 0.01 * X)); v = np.cross(d, g)
        for m, (r, z) in enumerate(((27, 14), (16, 32))):
            w.ring(d * (486 + z), d, r, 17, 13, 9 - 2 * m, t)
        w.plate(d * 530, d, g, (18, 11, 18), W.BLUE)
    w.part = "socket of a lamp"
    for q in range(120):
        y = 1 - 2 * (q + 0.5) / 120; a = q * 2.399963; h = math.sqrt(1 - y * y); d = np.array([math.cos(a) * h, y, math.sin(a) * h]); g = W.unit(np.cross(d, UP + 0.01 * X)); w.ring(d * 482, d, 50, 13, 9, 12, W.BLUE)


def car(w, c, d, t, trim, num):
    """A dodgem car at c (floor under its middle) that drives along d. Gives the seat."""
    d = W.unit(np.array([d[0], 0, d[2]], float)); s = np.cross(UP, d); w.part = "bumper"; n = 26
    for q in range(n):
        a = 2 * math.pi * (q + 0.5) / n; o = d * math.cos(a) * 158 + s * math.sin(a) * 104; w.plate(c + o + UP * 34, W.unit(d * math.cos(a) / 158 + s * math.sin(a) / 104), W.unit(-d * math.sin(a) * 158 + s * math.cos(a) * 104), (40, 26, 2 * math.pi * 133 / n - 5), W.BLUE)
    w.part = "dodgem car"
    for m, (a0, b0, y) in enumerate(((132, 82, 74), (122, 76, 112))):
        for q in range(22):
            a = 2 * math.pi * (q + 0.5 * m) / 22; o = d * math.cos(a) * a0 + s * math.sin(a) * b0
            if m == 1 and abs(math.sin(a)) > 0.8:
                continue
            w.plate(c + o + UP * y, W.unit(d * math.cos(a) / a0 + s * math.sin(a) / b0 + UP * 0.002 * m), UP, (2 * math.pi * (a0 + b0) / 2 / 22 - 3, 15, 38), trim if q % 11 == 0 else t)
    for i in (-1, 0, 1):
        for m in range(2):
            w.plate(c + d * (62 + 38 * m) + s * 38 * i * (1 - 0.2 * m) + UP * (138 - 8 * m), W.unit(UP + d * (0.15 + 0.3 * m)), s, (36, 14, 36), t)
    w.part = "head lamp"
    for e in (-1, 1):
        w.ring(c + d * 140 + s * 38 * e + UP * 96, d, 17, 15, 12, 9, GOLD)
    w.part = "pole of the car"; p = c - d * 134; top = 545.0; w.rod([p + UP * y for y in np.linspace(96, top - c[1], 14)], 11, 11, 72, GOLD if t != GOLD else JADE, normal=d); w.part = "spark"
    for q in range(6):
        a = 1.047 * q; o = np.array([math.cos(a), 0.35 * (-1) ** q, math.sin(a)]); w.rod([np.array([p[0], top + 16, p[2]]) + o * 14, np.array([p[0], top + 16, p[2]]) + o * 58], 10, 10, 42, W.BLUE if q % 2 else GOLD, normal=UP)
    w.part = "wheel to steer"; k = W.unit(-d + UP * 0.8); w.ring(c + d * 34 + UP * 168, k, 30, 10, 10, 11, trim); return d, s


def fair(w):
    cars = [((330.0, 600.0), (-0.55, 0, 0.20), JADE, RUBY), ((640.0, 330.0), (-0.65, 0, 0.75), RUBY, GOLD), ((770.0, 0.0), (-0.32, 0, 0.95), GOLD, RUBY), ((700.0, -380.0), (0.25, 0, 0.95), JADE, GOLD), ((-560.0, 520.0), (-0.30, 0, 0.95), GOLD, JADE), ((-770.0, 130.0), (0.25, 0, 0.95), RUBY, JADE), ((-700.0, -330.0), (-0.2, 0, 0.95), W.BLUE, RUBY)]
    who = []
    for q, ((x, z), d, t, tr) in enumerate(cars):
        c = np.array([x, GROUND + 14, z]); dd, s = car(w, c, d, t, tr, q); who.append((c - dd * 34 + UP * 316, dd))
    h, d = who[0]; w.part = "man in the driving gloves"; f, s, u = look(w, h, (-0.46, 0.18, 0.86), 1.15, GOLD, JADE)
    for e in (-1, 1):
        w.plate(h + (f * 62 + s * 15 * e - u * 18) * 1.15, f, W.unit(s * e - u * 0.25), (13, 11, 34), W.BLUE)
    w.part = "flat cap"; w.ring(h + u * 42 - f * 8, u, 58, 22, 24, 15, RUBY); w.plate(h + u * 60 - f * 8, u, s, (78, 14, 78), RUBY); w.plate(h + u * 36 + f * 72, W.unit(u + f * 0.2), s, (36, 11, 82), RUBY); w.part = "man in the driving gloves"; coat(w, h, 1.15, 4, GOLD, neck=W.BLUE); g1 = arm(w, h, s, -1, f, 1.15, (120, -84, 10), (196, -72, 20), GOLD); g2 = arm(w, h, s, 1, f, 1.15, (92, -140, 20), (52, -150, 90), GOLD); w.part = "driving glove"
    for g, a in ((g1, -s), (g2, f)):
        w.plate(g + a * 26, UP, a, (40, 24, 40), RUBY)
        for i in (-1, 0, 1):
            w.plate(g + a * 58 + np.cross(UP, a) * 14 * i, UP, a, (11, 14, 26), RUBY)
    h, d = who[1]; w.part = "nun"; f, s, u = look(w, h, (-0.50, 0.10, 0.86), 1.1, GOLD, JADE, "flat"); w.ring(h + f * 20, f, 54, 34, 13, 16, W.BLUE)
    for m in range(3):
        w.ring(h - f * (12 + 22 * m) - u * 14 * m, f, 70 - 6 * m, 22, 13, 15 - m, RUBY)
    coat(w, h, 1.1, 4, RUBY, neck=W.BLUE); arm(w, h, s, 1, f, 1.1, (96, -130, 20), (56, -140, 90), RUBY); arm(w, h, s, -1, f, 1.1, (110, -80, 10), (128, -4, 40), RUBY)
    h, d = who[2]; w.part = "sergeant"; f, s, u = look(w, h, (-0.45, 0.06, 0.88), 1.1, GOLD, RUBY, "flat"); w.part = "helmet of the sergeant"
    for m in range(4):
        w.ring(h + u * (34 + 24 * m), u, (60, 52, 44, 26)[m], 25, 15, (15, 13, 11, 8)[m], JADE)
    w.plate(h + u * 60 + f * 62, f, u, (28, 11, 34), W.BLUE); w.part = "sergeant"; coat(w, h, 1.1, 4, JADE)
    h, d = who[4]; w.part = "boy with candy floss"; h = h - UP * 24; f, s, u = look(w, h, (0.30, 0.18, 0.92), 1.05, W.BLUE, JADE, "o"); w.ring(h + u * 34 - f * 10, u, 46, 26, 17, 13, RUBY); coat(w, h, 1.05, 4, JADE); g = arm(w, h, s, 1, f, 1.05, (104, -104, 20), (118, -44, 54), JADE); w.part = "candy floss"; w.rod([g - UP * 10, g + UP * 60], 9, 9, 66, GOLD, normal=f); orb(w, g + UP * 108, 52, 24, RUBY, 11)
    h, d = who[5]; w.part = "bear at the wheel"
    f = W.unit(np.array([0.42, 0.06, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + u * 50 + s * 42 * e, f, 21, 16, 13, 9, GOLD); w.ring(h + f * 52 + s * 23 * e + u * 14, f, 12, 10, 9, 8, W.BLUE)
    for m in range(2):
        w.ring(h + f * (58 + 20 * m) - u * 12, f, 26 - 5 * m, 19, 14, 9, W.BLUE)
    w.plate(h + f * 90 - u * 6, f, u, (18, 12, 14), RUBY); orb(w, h, 52, 20, GOLD, 11); w.ring(h - UP * 62, UP, 62, 26, 20, 13, JADE); coat(w, h - UP * 22, 1.2, 4, GOLD)
    for q in (3, 6):
        h, d = who[q]; w.part = "somebody in the queue"; f, s, u = look(w, h, (d[0], 0.05, d[2]), 1.0, GOLD if q == 3 else RUBY, JADE, "flat"); w.ring(h + u * 32 - f * 10, u, 45, 26, 16, 12, RUBY if q == 3 else GOLD); coat(w, h, 1.0, 4, RUBY if q == 3 else JADE)
    w.part = "zebra crossing"
    for i in range(6):
        for j in range(3):
            w.plate(np.array([-75.0 + 0 * i, GROUND + 22, 790.0]) + np.array([-52.0 * (j - 1), 0, -64.0 * i]), UP, X, (34, 13, 50), W.BLUE if i % 2 == 0 else RUBY)
    w.part = "duck"; c = np.array([-90.0, GROUND + 76, 680.0]); f = W.unit(np.array([0.72, 0, 0.65])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.ring(c + f * 46 + s * 20 * e + UP * 74, W.unit(s * e + f * 0.5), 9, 9, 8, 7, W.BLUE); w.plate(c + s * 42 * e + UP * 4, W.unit(s * e + UP * 0.3), f, (28, 11, 72), JADE); w.rod([c + s * 16 * e - UP * 34, c + s * 16 * e - UP * 58], 11, 11, 24, GOLD, normal=f)
    for m in range(2):
        w.plate(c + f * (76 + 20 * m) + UP * (62 - 2 * m), W.unit(UP + f * 0.2), s, (21, 13, 32 + 8 * m), RUBY)
    orb(w, c + f * 38 + UP * 68, 28, 11, GOLD, 9)
    for m, (r, y) in enumerate(((26, 34), (38, 12), (34, -14))):
        for q in range(9):
            a = 0.698 * q; o = f * math.cos(a) * 1.4 + s * math.sin(a); w.plate(c + o * r + UP * y, W.unit(o + UP * (0.6 - 0.5 * m)), UP, (2 * math.pi * r * 1.2 / 9 - 3, 12, 24), GOLD)
    w.part = "net of wire"
    for i in range(-5, 6):
        for a, b in (((150.0 * i, -850.0), (150.0 * i, 520.0)), ((-850.0, 150.0 * i - 160), (850.0, 150.0 * i - 160))):
            for q in range(12):
                p = np.array([a[0] + (b[0] - a[0]) * (q + 0.5) / 12, 590.0, a[1] + (b[1] - a[1]) * (q + 0.5) / 12])
                if 560 < np.linalg.norm(p) < 1030 and math.hypot(p[0], p[2]) > 330:
                    w.plate(p, UP, np.array([b[0] - a[0], 0, b[1] - a[1]]), (8, 8, 108), W.BLUE)
    w.part = "fence with bulbs"
    for q in range(44):
        a = 2 * math.pi * q / 44; p = np.array([945 * math.cos(a), -470.0, 945 * math.sin(a)])
        if p[2] < 420:
            g = np.array([-math.sin(a), 0, math.cos(a)])
            for m in range(2):
                w.plate(p + UP * (62 * m - 60), W.unit(-p * np.array([1, 0, 1])), g, (56, 13, 126), (RUBY, GOLD, JADE)[(q + m) % 3])
            orb(w, p + UP * 58, 16, 6, GOLD if q % 2 else W.BLUE, 7)
    w.part = "pay box"; c = np.array([-560.0, -330.0, -720.0])
    for q in range(6):
        a = 1.047 * q; d = np.array([math.cos(a), 0, math.sin(a)])
        for m in range(5):
            if m != 3 or q not in (1, 2):
                w.plate(c + d * 92 + UP * (88 * m - 200), d, UP, (100, 14, 84), RUBY if (q + m) % 2 else W.BLUE)
        w.plate(c + d * 62 + UP * 236, W.unit(d * 0.6 + UP), np.cross(UP, d), (100, 14, 78), GOLD)
    w.part = "floor of steel"
    for i in range(-8, 9):
        for j in range(14):
            p = np.array([i * 118.0, GROUND, 800.0 - 118 * j])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, X, (113, 14, 113), JADE if (i * 2 + j) % 7 == 0 else W.BLUE)


def build(w):
    lamps(w)
    fair(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lamp of the ball", "socket of a lamp", "bumper", "dodgem car", "head lamp", "pole of the car", "spark", "wheel to steer", "man in the driving gloves", "flat cap", "driving glove", "nun", "sergeant", "helmet of the sergeant", "boy with candy floss", "candy floss", "bear at the wheel", "somebody in the queue", "zebra crossing", "duck", "net of wire", "fence with bulbs", "pay box", "floor of steel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Strongman", "membrane": "Motorworks", "cytoplasm": ("Partytrick", "rings"), "sky": "Twilight"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
