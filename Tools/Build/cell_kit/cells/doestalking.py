"""The Palace, second house, Thursdays and matinees."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "doestalking"
SEED = 5611
NAME = "The Small One Does All the Talking"
DESCRIPTION = "His name is not on the poster, and it has been bothering him since nineteen sixty two. The core is the doll, seen from the front row, which is a good deal closer than anybody wants to be. The doll says something rude about the front row, and the front row laughs, as it is paid to. Then it says something about his tie. That was not in the script. Nobody up in the boxes can see what the front row can see, which is that it is not his hand going up the inside of the doll's jacket. It is the doll's hand going up the inside of his. A lady in the third seat has put her programme down. She is not laughing at all. He has got a very fixed smile on, and his mouth has not moved since the overture, and that part of it at least is professional."
ORIGIN = {
    "maker": "the doll",
    "today": "whose hand is up the back of his jacket",
    "needs": "the huge head of a doll with a top hat, a hinged jaw, red cheeks and a spotted bow tie, a striped sleeve that goes round and up the back of a man with a fixed smile, a lady in the front row who has stopped laughing with her programme, others who have not noticed, three rows of boxes full of people, curtains tied back, lights along the front and a floor of boards",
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


def F(x, y):
    """A way out from the middle by its place on the face: x to the left and y up, in radians."""
    return W.unit(X * math.sin(x) * math.cos(y) + UP * math.sin(y) + Z * math.cos(x) * math.cos(y))


def shell(w, colour, rows=23, R=484.0, wide=66):
    for m in range(rows):
        v = math.pi * (m + 0.5) / rows; r = R * math.sin(v); n = max(5, int(2 * math.pi * r / wide))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]); t = colour(d)
            if t is not None:
                w.plate(d * R, d, UP, (2 * math.pi * r / n - 3, 13, math.pi * R / rows - 3), t)


def lay(w, pts, wide, t, R=506.0):
    """A line drawn on the ball through places on its face."""
    P = [F(*p) * R for p in pts]
    for a, b in zip(P, P[1:]):
        c = (a + b) / 2; g = b - a; w.plate(c, W.unit(c), W.unit(g), (wide, 13, np.linalg.norm(g) * 0.94), t)


def disc(w, x, y, rings, R=507.0):
    d = F(x, y)
    for r, b, t in rings:
        w.ring(d * R, d, r, 17, b, max(5, int(2 * math.pi * r / 26)), t)


def ground(w, colour, step=104.0, y=GROUND - 6):
    for m in range(9):
        R = 60 + step * m; n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; p = np.array([R * math.cos(a), y, R * math.sin(a)])
            if np.linalg.norm(p) < 1045:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (step - 6, 13, 2 * math.pi * R / n - 6), colour(m, q))


def back(R, n, lo=1.0, hi=2.0):
    """Places on the far half of a circle: the place on the floor, and the way in from it."""
    for q in range(n):
        a = math.pi * (lo + (hi - lo) * (q + 0.5) / n); d = np.array([math.cos(a), 0, math.sin(a)]); yield q, d * R, -d


def doll(w):
    w.part = "eye of the doll"
    for e in (-1, 1):
        disc(w, 0.36 * e + 0.05, 0.20, ((14, 26, RUBY), (44, 22, JADE)), 520); disc(w, 0.36 * e, 0.20, ((92, 26, W.BLUE), (64, 26, W.BLUE)), 506)
        w.part = "eyebrow of the doll"; lay(w, [(0.36 * e + 0.25 * t, 0.50 + 0.10 * math.cos(1.4 * t) + 0.05 * t) for t in np.linspace(-1, 1, 8)], 30, RUBY, 512); w.part = "eye of the doll"
    w.part = "nose of the doll"; orb(w, F(0, 0.02) * 530, 46, 22, RUBY, 11)
    w.part = "teeth of the doll"
    for q in range(-4, 5):
        d = F(0.064 * q, -0.235 - 0.006 * (16 - q * q) / 4); w.plate(d * 510, d, UP, (27, 14, 38), W.BLUE)
    w.part = "mouth of the doll"; lay(w, [(0.33 * t, -0.18 - 0.05 * (1 - t * t)) for t in np.linspace(-1, 1, 11)], 18, RUBY, 511); lay(w, [(0.30 * t, -0.33 - 0.05 * (1 - t * t)) for t in np.linspace(-1, 1, 11)], 30, RUBY, 511)
    w.part = "hinge of the jaw"
    for e in (-1, 1): lay(w, [(0.36 * e - 0.05 * e * t, -0.16 - 0.52 * t) for t in np.linspace(0, 1, 10)], 15, RUBY, 511)
    w.part = "cheek of the doll"
    for e in (-1, 1): disc(w, 0.62 * e, -0.10, ((68, 24, RUBY), (42, 24, RUBY), (16, 24, RUBY)), 504)
    w.part = "head of the doll"; shell(w, lambda d: JADE if d[1] > 0.72 - 0.16 * abs(math.sin(3 * math.atan2(d[0], d[2]))) or (d[2] < 0.12 and d[1] > -0.25) else GOLD)
    w.part = "hat of the doll"; a = W.unit(UP + X * 0.16)
    for r, b in ((300, 56), (246, 52)): w.ring(a * 462, a, r, 18, b, 30, JADE)
    for m in range(5): w.ring(a * (504 + 52 * m), a, 206 + 5 * m, 48, 17, 24, RUBY if m == 0 else JADE)
    for r in (190, 130, 70): w.ring(a * 742, a, r, 14, 56, max(8, r // 9), JADE)
    w.part = "bow tie of the doll"
    for e in (-1, 1):
        for m in range(4):
            w.plate(np.array([e * (62 + 50 * m), -432.0, 470.0 - 14 * m]), Z, UP, (46, 15, 62 + 34 * m), GOLD)
            w.ring(np.array([e * (62 + 50 * m), -432.0 + (14 * m - 14) * (-1) ** m, 486.0 - 14 * m]), Z, 12, 12, 10, 7, RUBY)
    w.ring(np.array([0, -432.0, 478.0]), Z, 26, 26, 20, 10, RUBY)
    w.part = "jacket of the doll"
    for m in range(3): w.ring(UP * (-478 - 38 * m), UP, 330 + 66 * m, 34, 20, 38, W.BLUE if m % 2 else RUBY)


def front(w):
    h = np.array([345.0, -150.0, 640.0]); f, s, u = look(w, h, (-0.34, 0.08, 0.93), 1.35, GOLD, JADE, "none"); w.part = "fixed smile"
    for q in range(-4, 5): w.plate(h + (f * 58 + s * 9 * q - u * (27 - 0.9 * q * q)) * 1.35, f, W.unit(s + u * 0.12 * q), (20, 11, 12), W.BLUE)
    w.part = "hair of the man"; w.ring(h + u * 50 - f * 16, u, 54, 26, 17, 14, W.BLUE); w.ring(h + u * 74 - f * 16, u, 32, 18, 26, 10, W.BLUE)
    w.part = "sleeve of the doll"
    P = [np.array(p, float) for p in ((470, -430, 90), (610, -440, 230), (660, -450, 400), (600, -460, 540), (480, -450, 610), (430, -420, 620))]
    for m, (a, b) in enumerate(zip(P, P[1:])):
        for q in range(3): c = a + (b - a) * (q + 0.5) / 3; w.ring(c, W.unit(b - a), 52, np.linalg.norm(b - a) / 3 - 5, 19, 12, (RUBY, W.BLUE)[(3 * m + q) % 2])
    w.part = "man with the fixed smile"; coat(w, h, 1.35, 8, JADE, (46, 70, 78, 80, 80, 82, 84, 86), W.BLUE); arm(w, h, s, -1, f, 1.35, (100, -120, 30), (66, -190, 84), JADE); arm(w, h, s, 1, f, 1.35, (100, -120, 30), (66, -190, 84), JADE)
    w.part = "tie of the man"
    for m in range(5): w.plate(h - UP * (92 + 34 * m) + W.unit(np.array([f[0], 0, f[2]])) * 122, W.unit(np.array([f[0], 0, f[2]])), UP, (22 + 4 * m, 12, 30), GOLD if m % 2 else RUBY)
    h = np.array([-345.0, -205.0, 640.0]); f, s, u = look(w, h, (0.30, 0.16, 0.93), 1.25, GOLD, JADE, "o"); w.part = "hat of the lady"; brim(w, h, u, f, 1.25, RUBY, W.BLUE, 82, 10, 1)
    for m in range(5): w.rod([h + u * 80 + s * 46, h + u * (130 + 14 * m) + s * (60 + 22 * m), h + u * (110 + 6 * m) + s * (90 + 30 * m)], 11, 9, 34, W.BLUE, normal=f)
    w.part = "lady who has stopped laughing"; coat(w, h, 1.25, 8, RUBY, (42, 60, 66, 68, 72, 80, 88, 94), GOLD); g = arm(w, h, s, 1, f, 1.25, (96, -110, 30), (34, -72, 92), RUBY); g = arm(w, h, s, -1, f, 1.25, (100, -120, 30), (76, -130, 40), RUBY); w.part = "programme"
    for e in (-1, 1): w.plate(g + f * 20 + s * 34 * e, W.unit(f + s * 0.35 * e), UP, (56, 10, 80), W.BLUE)
    for q, (x, y, z, t, sk) in enumerate(((-585.0, -190.0, 440.0, JADE, GOLD), (-740.0, -150.0, 200.0, GOLD, W.BLUE), (770.0, -150.0, 120.0, W.BLUE, GOLD))):
        h = np.array([x, y, z]); f, s, u = look(w, h, (-x / 1500, 0.12, 0.9), 1.1, sk, RUBY, "smile"); w.part = "people who have not noticed"
        if q != 1: brim(w, h, u, f, 1.1, (JADE, RUBY, JADE)[q], GOLD, 66, 8, 2)
        coat(w, h, 1.1, 9, t, (44, 62, 70, 74, 76, 78, 80, 82, 82), RUBY)


def theatre(w):
    for k, y in enumerate((-170.0, 90.0, 350.0)):
        for q, p, n in back(935.0 - 26 * k, 21, 0.98, 2.02):
            c = p + UP * y; side = np.cross(UP, n); w.part = "front of a box"
            for m in (-1, 1): w.plate(c + UP * 28 * m, n, UP, (128, 16, 52), GOLD if m == 1 else RUBY)
            w.part = "people in the boxes"; b = c + UP * 104 - n * 6; orb(w, b, 25, 11, (GOLD, W.BLUE, JADE)[(q + k) % 3], 8); w.ring(b - UP * 40, UP, 34, 24, 13, 9, (JADE, RUBY, W.BLUE)[(q + 2 * k) % 3])
            if q % 2: w.part = "pillar of a box"; w.plate(c + side * 66 + UP * 140, n, UP, (18, 15, 168), GOLD)
    w.part = "curtain tied back"
    for e in (-1, 1):
        for q in range(6):
            P = [np.array([e * (860 - 74 * q * abs(t) ** 1.3 - 8), 40 + 520 * t, 330.0 + 14 * (q % 2) - 12 * q]) for t in np.linspace(-1, 1, 13)]
            w.rod([p for p in P if np.linalg.norm(p) < 1030], 40, 24, 74, RUBY if q % 2 else GOLD, normal=Z)
    w.part = "light along the front"
    for q in range(13):
        a = math.pi * (0.5 + 0.40 * (q - 6) / 6); c = np.array([880 * math.cos(a), -556.0, 780 * math.sin(a)]); w.ring(c, W.unit(UP + W.unit(c) * -0.5), 26, 24, 13, 9, GOLD)
    w.part = "floor of boards"; ground(w, lambda m, q: GOLD if (q + 2 * m) % 5 == 0 else W.BLUE)


def build(w):
    doll(w)
    front(w)
    theatre(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the doll", "eyebrow of the doll", "nose of the doll", "teeth of the doll", "mouth of the doll", "hinge of the jaw", "cheek of the doll", "head of the doll", "hat of the doll", "bow tie of the doll", "jacket of the doll", "fixed smile", "hair of the man", "sleeve of the doll", "man with the fixed smile", "tie of the man", "hat of the lady", "lady who has stopped laughing", "programme", "people who have not noticed", "front of a box", "people in the boxes", "pillar of a box", "curtain tied back", "light along the front", "floor of boards")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Palazzo", "cytoplasm": ("Drop", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Morel", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Harvestman", "Time"), ("Firefly", "Charge"), ("Silkmoth", "Space"))]
HIVES = []
