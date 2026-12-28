"""The Scout hut, Thursday, seven o'clock, bring a towel."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "holdinghisbreath"
SEED = 5597
NAME = "One of Them Is Holding His Breath"
DESCRIPTION = "It is only once a week and it is all friends. The core is the dial. You take your shoes off, if you have got shoes, and you get up on the plate, and Mrs Pym moves the small weight along with one finger, and everybody looks at the ceiling. Dennis has lost eleven pounds. They clapped. It is about the same as an ear. Maureen has taken out her ear rings and put them in a saucer, and after that she took off her hat, and she has asked if the hut is on a slope. The one on the plate now has breathed in as far as he can. He has got his trunk straight up, because he read that it helps. Mrs Pym says to take as long as he likes. She has got a card for each of them, with a star on it, and she has never once said a number out loud. There is a table by the door with a cloth over it, and nobody has mentioned the table. It is somebody's birthday. You can smell the buns."
ORIGIN = {
    "maker": "the one on the plate",
    "today": "who has breathed in as far as he can",
    "needs": "a great dial with a pointer and marks, a plate on a base, an elephant on it with his trunk straight up, a row of elephants with towels, a lady with a card and spectacles, a saucer with ear rings, a hat, a table with a cloth over some buns, chairs, windows, a wall of boards, a row of flags and a floor of boards",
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


def dial(w):
    w.part = "pointer of the dial"; a = 0.95; d = np.array([-math.sin(a), math.cos(a), 0]); w.rod([d * -90 + Z * 545, d * 120 + Z * 545, d * 310 + Z * 545], 34, 18, 200, RUBY, normal=Z, taper=lambda t: 1.0 - 0.6 * t); w.ring(Z * 550, Z, 52, 24, 34, 12, RUBY); w.part = "mark on the dial"
    for q in range(40):
        a = 2 * math.pi * q / 40; d = np.array([math.sin(a), math.cos(a), 0]); big = q % 5 == 0; w.plate(d * (352 if big else 366) + Z * 390, W.unit(d * 0.62 + Z * 0.78), d, (24 if big else 12, 14, 76 if big else 42), RUBY if big else JADE)
    w.part = "rim of the dial"; w.ring(Z * 250, Z, 470, 70, 64, 44, GOLD); w.part = "face of the dial"
    for m in range(1, 9):
        r = 52 * m; z = math.sqrt(max(1, 484 ** 2 - r * r)); n = max(6, int(2 * math.pi * r / 84))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * r, math.sin(a) * r, z]); w.plate(d, d / np.linalg.norm(d), np.array([-math.sin(a), math.cos(a), 0]), (min(92, 52 * 484 / z), 12, 2 * math.pi * r / n - 5), W.BLUE)
    w.part = "back of the scale"
    for m in range(1, 9):
        v = math.pi - 0.19 * m; r = 480 * math.sin(v); n = max(5, int(2 * math.pi * r / 118))
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.cos(a) * math.sin(v), math.sin(a) * math.sin(v), math.cos(v)]); w.plate(d * 480, d, np.array([-math.sin(a), math.cos(a), 0]), (88, 14, 2 * math.pi * r / n - 6), JADE if m % 2 else GOLD)


def elephant(w, c, f, k, t, trunk, towel=None, hat=None, puff=1.0, cheek=False):
    """An elephant that stands on its back legs like a person, c on the floor under it. trunk gives its line as (sideways, up, forwards) from the face."""
    fl = W.unit(np.array([f[0], 0, f[2]], float)); s = np.cross(UP, fl); g = W.unit(np.array(f, float)); u = np.cross(g, s); u = u if u[1] > 0 else -u; h = c + (UP * 400 + fl * 30) * k; w.part = "face of an elephant"
    for e in (-1, 1):
        w.ring(h + (g * 74 + s * 42 * e + u * 22) * k, W.unit(g + s * 0.3 * e), 17 * k, 13, 10 * k, 11, W.BLUE); w.plate(h + (g * 78 + s * 43 * e + u * 22) * k, W.unit(g + s * 0.3 * e), u, (12 * k, 12, 12 * k), RUBY if t != RUBY else GOLD)
        if cheek:
            orb(w, h + (g * 66 + s * 58 * e - u * 30) * k, 27 * k, 9, RUBY if t != RUBY else GOLD, 9)
    P = [h + (s * a + u * b + g * z) * k for a, b, z in trunk]; w.part = "trunk"; w.rod(W.resample(P, 36 * k), 46 * k, 44, 34 * k, t, normal=s, taper=lambda q: 1.0 - 0.45 * q)
    for e in (-1, 1):
        w.part = "tusk"; w.rod([h + (g * 72 + s * 38 * e - u * 42) * k, h + (g * 108 + s * 46 * e - u * 58) * k, h + (g * 140 + s * 48 * e - u * 48) * k], 17 * k, 16, 36 * k, W.BLUE, normal=u, taper=lambda q: 1.0 - 0.5 * q); w.part = "ear of an elephant"
        for q in range(5):
            a = 0.95 - 0.52 * q
            for m in range(2):
                r = (100 + 54 * m) * k * (1.0 if q < 4 else 0.85); o = s * e * math.cos(a) + u * math.sin(a); w.plate(h + o * r - g * (6 + 10 * m) * k, W.unit(g + s * 0.25 * e), o, ((50 + 26 * m) * k, 12, 50 * k), t if m else (GOLD if t != GOLD else JADE))
    w.part = "elephant"
    for m in range(6):
        v = -1.15 + 0.46 * m; w.ring(h + u * 74 * math.sin(v) * k, u, 74 * math.cos(v) * k, 33 * k, 15, max(7, int(16 * math.cos(v))), t)
    if hat is not None:
        w.part = "hat of an elephant"; w.ring(h + (u * 78 - g * 6) * k, u, 62 * k, 12, 34 * k, 14, hat); w.ring(h + (u * 102 - g * 6) * k, u, 38 * k, 36 * k, 14, 11, hat); w.part = "elephant"
    if towel is not None:
        w.part = "towel"; w.ring(c + UP * 312 * k, UP, 86 * k, 30 * k, 22, 15, towel)
        for e in (-1, 1):
            for m in range(3):
                w.plate(c + (UP * (276 - 40 * m) + fl * (102 + 14 * m) + s * 44 * e) * k, W.unit(fl + UP * 0.25), UP, (44 * k, 13, 37 * k), towel if m != 1 else W.BLUE)
        w.part = "elephant"
    for m, (y, r) in enumerate(((286, 78), (250, 98), (214, 110), (178, 114), (142, 112), (106, 102))):
        r = r * (1 + (puff - 1) * (1.0 if m < 2 else -0.6)); w.ring(c + UP * y * k, UP, r * k, 34 * k, 18, 17, t)
    for e in (-1, 1):
        for m in range(2):
            w.ring(c + (s * 52 * e + UP * (64 - 38 * m)) * k, UP, 44 * k, 35 * k, 17, 10, t)
        for q in (-1, 0, 1):
            w.plate(c + (s * (52 * e + 22 * q) + fl * 50 + UP * 14) * k, fl, UP, (18 * k, 13, 22 * k), W.BLUE)
        w.rod([c + (s * 100 * e + UP * 258) * k, c + (s * 142 * e + UP * 200 + fl * 26) * k, c + (s * 100 * e + UP * 168 + fl * 92) * k], 46 * k, 42, 56 * k, t, normal=fl)


UPWARDS = ((0, -10, 78), (0, 6, 122), (0, 70, 146), (0, 140, 140), (0, 200, 120)); DOWN = ((0, -14, 78), (0, -36, 116), (0, -92, 134), (0, -146, 132), (0, -182, 156)); ASIDE = ((0, -14, 78), (0, -40, 118), (30, -92, 138), (74, -112, 134), (104, -84, 128))


def hut(w):
    w.part = "plate of the scale"; C = np.array([330.0, GROUND + 60, 520.0])
    for m in range(2):
        w.ring(C - UP * (34 * m - 0), UP, 176 + 22 * m, 32, 22, 26, GOLD if m == 0 else JADE)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if math.hypot(i, j) < 3.1:
                w.plate(C + np.array([46.0 * i, 12, 46.0 * j]), UP, X, (44, 13, 44), W.BLUE)
    elephant(w, C + UP * 22, (-0.48, 0.12, 0.86), 1.0, JADE, UPWARDS, None, None, 1.22, True); w.part = "lady with a card"; h = np.array([75.0, -285.0, 690.0]); f, s, u = look(w, h, (0.62, 0.34, 0.70), 1.0, GOLD, W.BLUE); w.part = "spectacles"
    for e in (-1, 1):
        w.ring(h + f * 60 + s * 19 * e + u * 9, f, 19, 8, 7, 12, RUBY)
    w.part = "hair of the lady"; w.ring(h + u * 28 - f * 14, u, 48, 28, 16, 14, W.BLUE); orb(w, h + u * 62 - f * 26, 24, 9, W.BLUE, 9); w.part = "lady with a card"; coat(w, h, 1.0, 7, RUBY, (42, 56, 60, 58, 66, 72, 78), W.BLUE); g = arm(w, h, s, -1, f, 1.0, (92, -128, 20), (40, -136, 92), RUBY); w.part = "card with a star"; n = W.unit(-f * 0.4 + UP * 0.6 + Z * 0.6); w.plate(g + UP * 34, n, s, (92, 10, 66), W.BLUE)
    for q in range(5):
        a = 1.2566 * q; r2 = np.cross(n, s); w.plate(g + UP * 34 + n * 12 + (r2 * math.cos(a) + s * math.sin(a)) * 14, n, r2 * math.cos(a) + s * math.sin(a), (10, 8, 20), GOLD)
    Q = ((-330.0, 575.0, RUBY, ASIDE, GOLD, None, (0.36, 0.14, 0.92)), (-560.0, 400.0, GOLD, DOWN, RUBY, JADE, (0.45, 0.08, 0.88)), (-725.0, 160.0, W.BLUE, DOWN, JADE, None, (0.55, 0.03, 0.83)), (-800.0, -120.0, RUBY, ASIDE, W.BLUE, None, (0.55, 0.0, 0.83)), (690.0, 150.0, GOLD, DOWN, JADE, RUBY, (-0.55, 0.03, 0.83)), (790.0, -140.0, W.BLUE, ASIDE, RUBY, None, (-0.5, 0, 0.86)))
    for q, (x, z, t, tr, tw, hat, f) in enumerate(Q):
        elephant(w, np.array([x, GROUND + 14, z]), f, 0.98 if q == 0 else 1.05, t, tr, tw, hat)
    w.part = "saucer with ear rings"; c = np.array([-140.0, GROUND + 30, 740.0]); w.ring(c, UP, 54, 13, 20, 14, JADE); w.plate(c, UP, X, (64, 11, 64), W.BLUE)
    for e in (-1, 1):
        w.ring(c + X * 20 * e + UP * 22, W.unit(UP + X * 0.4 * e), 15, 9, 9, 9, GOLD)
    w.part = "cloth over the buns"; c = np.array([640.0, -360.0, -330.0])
    for i in range(-2, 3):
        for j in range(3):
            b = 34 * max(0.0, 1 - (abs(i) / 2.4) ** 2) * (1 if j == 1 else 0.4); w.plate(c + np.array([74.0 * j - 74, b, 88.0 * i]), W.unit(np.array([0.3 * (j - 1), 1, 0.25 * i])), X, (86, 12, 74), W.BLUE if (i + j) % 2 else RUBY)
        w.plate(c + np.array([-118.0, -42, 88.0 * i]), X, UP, (86, 12, 78), RUBY if i % 2 else W.BLUE)
    for i in (-1, 1):
        for j in (-1, 1):
            w.rod([c + np.array([74.0 * j, y, 170.0 * i]) for y in (-40, -120, -205)], 18, 18, 78, GOLD, normal=Z)
    w.part = "window of the hut"
    for e in (-1, 1):
        for j in range(3):
            c = np.array([905.0 * e, 60.0, 210.0 - 340 * j])
            for a in (-1, 1):
                for b in (-1, 1):
                    w.plate(c + Z * 50 * a + UP * 60 * b, X, UP, (94, 10, 114), JADE)
            for q in (-1, 0, 1):
                w.plate(c - X * 14 * e + UP * 124 * q, X, Z, (15, 18, 222), GOLD); w.plate(c - X * 14 * e + Z * 104 * q, X, UP, (15, 18, 232), GOLD)
    w.part = "wall of boards"
    for e in (-1, 1):
        for m in range(8):
            for j in range(8):
                p = np.array([918.0 * e, -530 + 100.0 * m, 360.0 - 170 * j + (85 if m % 2 else 0)])
                if np.linalg.norm(p) < 1055 and not (-90 < p[1] < 210 and min(abs(p[2] - (210.0 - 340 * q)) for q in range(3)) < 150):
                    w.plate(p, X, Z, (94, 12, 164), GOLD if m == 0 else W.BLUE if (m + j) % 3 else JADE)
    w.part = "row of flags"
    for k in (-1, 0, 1):
        P = [np.array([x, 600.0 - 60 * (1 - (x / 760) ** 2) + 30 * abs(k), 300.0 * k + 100]) for x in np.linspace(-700, 700, 15)]
        for q in range(14):
            c = (P[q] + P[q + 1]) / 2; d = P[q + 1] - P[q]; w.plate(c, Z, d, (7, 8, np.linalg.norm(d) - 6), W.BLUE)
            for m in range(3):
                w.plate(c - UP * (20 + 25 * m), Z, X, (24, 9, 74 - 23 * m), (RUBY, GOLD, JADE)[(q + k) % 3])
    w.part = "floor of the hut"
    for i in range(-14, 15):
        for j in range(8):
            z = 730 - 216.0 * j + (108 if i % 2 else 0); p = np.array([70.0 * i, GROUND, z])
            if np.linalg.norm(p) < 1040 and z < 800:
                w.plate(p, UP, Z, (65, 14, 210), GOLD if (i + 2 * j) % 6 == 0 else W.BLUE)


def build(w):
    dial(w)
    hut(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "pointer of the dial", "mark on the dial", "rim of the dial", "face of the dial", "back of the scale", "plate of the scale", "face of an elephant", "trunk", "tusk", "ear of an elephant", "elephant", "hat of an elephant", "towel", "lady with a card", "spectacles", "hair of the lady", "card with a star", "saucer with ear rings", "cloth over the buns", "window of the hut", "wall of boards", "row of flags", "floor of the hut")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Bunting", "cytoplasm": ("Pappus", "streams"), "sky": "Attheplugend"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
