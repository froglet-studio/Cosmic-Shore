"""A desk at the bottom of the sea, on a Sunday evening."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "eightletters"
SEED = 5653
NAME = "They Are All to His Mother"
DESCRIPTION = "The core is his head. He writes on Sundays. He has eight arms, and he used to do one letter and hold his place with the others, but there is such a lot that she ought not to be worried about. So now there is one that says he is eating. There is one for the weather, which is wet. There is one about the ship, that says it was like that when he got there. He makes his own ink, and it comes out best when he is a little bit upset. The turtle takes them round. She has carried that bag for ninety years and she has never lost one, and she has seen his mother, who is a great deal bigger than he is, and who has all of them up on the wall."
ORIGIN = {
    "maker": "his head",
    "today": "which is thinking of what to put",
    "needs": "a giant squid with a pointed top and two flaps, very big eyes, eight arms with suckers that each hold a pen over a letter, a turtle in a postman's cap with a bag of letters, a fish with a lamp on a stalk and a great many teeth, a desk with bottles of ink, a row of pigeonholes, the ribs and the mast of a sunken ship, a letter box and the sea bed",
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


def squid(w):
    w.part = "eye of the squid"; [disc(w, 0.42 * e, 0.02, ((112, 34, W.BLUE), (76, 32, JADE), (42, 30, RUBY), (13, 24, RUBY)), 512) for e in (-1, 1)]; [w.plate(F(0.42 * e - 0.055, 0.11) * 532, F(0.42 * e, 0.1), UP, (22, 13, 22), W.BLUE) for e in (-1, 1)]
    w.part = "eyebrow of the squid"; [w.plate(F(e * (0.22 + 0.075 * t), 0.40 - 0.022 * t) * 520, F(0.42 * e, 0.40), W.unit(X * e - UP * 0.35), (25, 19, 36), RUBY) for t in range(5) for e in (-1, 1)]; w.part = "beak of the squid"; [w.plate(F(x, -0.42 + y) * 522, F(0, -0.42), W.unit(UP + X * x * -5), (24, 24, 34), GOLD) for x, y in ((-0.05, 0.03), (0.05, 0.03), (0, -0.045))]
    w.part = "top of the squid"
    for m in range(7): r = 398 - 62 * m + 2.0 * m * m; y = 356 + 60 * m; n = max(8, int(2 * math.pi * r / 58)); [w.plate(np.array([r * math.cos(a), y, r * math.sin(a)]), W.unit(np.array([math.cos(a), 0.9, math.sin(a)])), W.unit(UP - np.array([math.cos(a), 0, math.sin(a)]) * 0.9), (2 * math.pi * r / n - 4, 18, 78), GOLD if (m + q // 2) % 4 == 0 else RUBY) for q, a in enumerate(2 * math.pi * np.arange(n) / n)]
    w.part = "flap of the squid"; [[w.plate(np.array([e * (300 - 34 * i + (40 + 46 * j)), 478 + 58 * i + 26 * j - 7 * j * j, 0]), Z, W.unit(np.array([e, 0.35 - 0.1 * j, 0])), (54, 16, 42), GOLD if j % 2 else RUBY) for j in range(max(1, 4 - abs(i - 1)))] for i in range(4) for e in (-1, 1)]
    w.part = "squid"; shell(w, lambda d: None if d[1] > 0.70 else GOLD if math.sin(11 * d[0]) * math.sin(9 * d[1] + 2) * math.sin(10 * d[2]) > 0.30 else RUBY, 24, 482.0, 62)


def arms(w):
    H = ((590, 470, 210), (775, 285, 170), (850, 60, 130), (705, -150, 340))
    for e in (-1, 1):
        for q, (x, y, z) in enumerate(H):
            tip = np.array([e * float(x), float(y) + 40, float(z)]); a = np.array([e * (430.0 + 14 * q), -255.0 - 28 * q, 120.0 - 40 * q]); b = np.array([e * (640.0 + 42 * q), -330.0 + 36 * q, 40.0 + 20 * q]); c = np.array([e * (860.0 - 22 * q), tip[1] - 60, z * 0.5]); P = []
            for t in np.linspace(0, 1, 13): P.append((1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t ** 3 * tip)
            w.part = "arm of the squid"
            for i in range(12): o = (P[i] + P[i + 1]) / 2; d = W.unit(P[i + 1] - P[i]); L = np.linalg.norm(P[i + 1] - P[i]); w.ring(o, d, 62 - 3.6 * i, L - 3, 19, max(6, 14 - 2 * i // 3), RUBY if i % 3 else GOLD)
            w.part = "sucker"; [w.ring(P[i] + Z * (82 - 3.6 * i), Z, 13, 13, 11, 7, W.BLUE) for i in range(2, 12, 2)]
            w.part = "letter"; s = W.unit(np.array([1.0, 0, -0.35 * e])); n = W.unit(np.cross(s, UP)); n = n if n[2] > 0 else -n; o = tip + UP * -20 + X * e * 10; [w.plate(o + s * 50 * i + UP * (92 + 48 * j) + n * 14, n, UP, (47, 9, 45), W.BLUE) for i in (-1, 0, 1) for j in range(3)]; w.part = "writing"; [w.plate(o + s * (12 * (-1) ** j) + UP * (88 + 31 * j) + n * 24, n, s, (9, 8, 84 + 9 * ((q + j) % 3)), RUBY) for j in range(4)]
            w.part = "pen"; w.rod([tip + n * 34 + UP * 10, tip + n * 40 + UP * 74 + s * 22, tip + n * 46 + UP * 160 + s * 62], 12, 10, 44, GOLD, normal=n)


def friends(w):
    h = np.array([-352.0, -205.0, 660.0]); f = W.unit(np.array([0.36, 0.20, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the turtle"; [w.ring(h + f * 62 + s * 46 * e + u * 14, W.unit(f + s * 0.4 * e), 22, 17, 17, 11, W.BLUE) for e in (-1, 1)]; [w.plate(h + f * 72 + s * 47 * e + u * 13, W.unit(f + s * 0.4 * e), u, (16, 13, 18), RUBY) for e in (-1, 1)]; w.part = "mouth of the turtle"; [w.plate(h + f * (82 - abs(q)) + s * 13 * q - u * (38 - 1.2 * q * q), f, W.unit(s + u * 0.18 * q), (11, 12, 15), RUBY) for q in range(-3, 4)]
    w.part = "postman's cap"; [w.ring(h + u * (62 + 26 * m), u, (76, 88, 62)[m], 25, 26 if m < 2 else 54, (18, 20, 14)[m], (GOLD, RUBY, RUBY)[m]) for m in range(3)]; [w.plate(h + u * 60 + f * 108 + s * 36 * q, W.unit(u + f * 0.35), f, (43, 12, 52), GOLD) for q in (-1, 0, 1)]; w.part = "turtle"; orb(w, h, 68, 32, JADE, 15); [w.ring(h - UP * (76 + 27 * m) - g0 * 12 * m, UP, 46 + 4 * m, 24, 18, 12, JADE if m % 2 else GOLD) for m in range(3)]
    w.part = "shell of the turtle"; b = h - UP * 265 - g0 * 110; [w.plate(b + d * np.array([170.0, 150.0, 170.0]), W.unit(d * np.array([1, 1.2, 1])), W.unit(np.cross(d, UP + X * 0.01)), (56, 20, 56), GOLD if q % 3 == 0 else JADE) for q, d in enumerate(W.fibonacci(78)) if d[1] > -0.35]; w.ring(b - UP * 62, UP, 184, 22, 26, 30, GOLD); w.part = "flipper of the turtle"; [[w.plate(b + s * e * (180 + 42 * i) - UP * (70 + 22 * i) + g0 * (90 - 6 * i * i), W.unit(UP + s * 0.4 * e), s * e, (74 - 11 * i, 17, 39), JADE if i % 2 == 0 else GOLD) for i in range(4)] for e in (-1, 1)]
    w.part = "bag of letters"; c = h - UP * 250 + g0 * 116 + s * 10; [w.plate(c + s * 40 * i + UP * 40 * j, g0, UP, (37, 34, 37), RUBY) for i in (-1, 0, 1) for j in (-1, 0)]; w.part = "letter in the bag"; [w.plate(c + s * 32 * i + UP * (46 + 9 * (i % 2)), g0, W.unit(UP + s * 0.18 * i), (30, 9, 48), W.BLUE) for i in (-1, 0, 1)]
    h = np.array([358.0, -215.0, 655.0]); f = W.unit(np.array([-0.34, 0.26, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the lamp fish"; [w.ring(h + f * 96 + s * 52 * e + u * 52, f, 25, 17, 18, 12, W.BLUE) for e in (-1, 1)]; [w.plate(h + f * 106 + s * 50 * e + u * 52, f, u, (16, 13, 18), RUBY) for e in (-1, 1)]
    w.part = "tooth of the lamp fish"; [w.plate(h + f * (122 - 0.9 * q * q) + s * 21 * q + u * (4 - 0.7 * q * q) * 1.0 - u * (20 if v else 58), f, W.unit(u + s * 0.05 * q), (11, 11, 34), W.BLUE) for q in range(-5, 6) for v in (0, 1) if (q + v) % 2 == 0]; w.part = "lip of the lamp fish"; [w.plate(h + (f * math.cos(0.17 * q) + s * math.sin(0.17 * q)) * 122 + u * y, W.unit(f + s * 0.17 * q), W.unit(s - f * 0.17 * q), (15, 22, 20), GOLD) for q in range(-6, 7) for y in (14, -88)]
    w.part = "lamp fish"; [w.plate(h - f * 40 + d * np.array([142.0, 128.0, 142.0]), d, W.unit(np.cross(d, UP + X * 0.01)), (44, 17, 44), JADE if q % 4 else W.BLUE) for q, d in enumerate(W.fibonacci(118)) if np.dot(d, f) < 0.80]; w.part = "fin of the lamp fish"; [[w.plate(h - f * 40 + s * e * (152 + 31 * i) - u * (8 * i), f, W.unit(s * e + u * (0.4 * j)), (24, 11, 29), GOLD) for i in range(3) for j in (0,)] for e in (-1, 1)]
    w.part = "stalk of the lamp"; w.rod([h + u * 126, h + u * 210 + f * 24, h + u * 250 + f * 74, h + u * 238 + f * 120], 13, 13, 40, GOLD, normal=s); w.part = "lamp of the fish"; orb(w, h + u * 206 + f * 138, 30, 14, W.BLUE, 13); [w.plate(h + u * 206 + f * 138 + (s * math.cos(a) + u * math.sin(a)) * 62, f, s * math.cos(a) + u * math.sin(a), (8, 8, 30), GOLD) for a in 2 * math.pi * np.arange(8) / 8]


def study(w):
    w.part = "desk"; c = np.array([0.0, -500.0, 700.0]); [w.plate(c + X * 62 * i + Z * 60 * j, UP, X, (55, 20, 58), GOLD if i % 2 else RUBY) for i in range(-3, 4) for j in (-1, 0, 1)]; w.part = "bottle of ink"; [[w.ring(c + np.array([x, 26 + 30 * m, z]), UP, (31, 31, 15)[m], 28, 14, (11, 11, 7)[m], (RUBY, JADE, W.BLUE)[m]) for m in range(3)] for x, z in ((-150.0, 0.0), (0.0, -30.0), (150.0, 0.0))]; w.part = "blot"; [w.ring(c + np.array([x, 15, z]), UP, r, 7, r, 8, W.BLUE) for x, z, r in ((-70.0, 50.0, 17), (70.0, 30.0, 12))]
    for q, p, n in back(880.0, 11, 0.93, 1.42):
        s = np.cross(UP, n); w.part = "pigeonhole"; [w.plate(p + UP * (-520 + 92 * j), UP, s, (74, 13, 126), GOLD) for j in range(5)]; [w.plate(p + s * 64 + UP * (-474 + 92 * j), s, UP, (74, 13, 76), GOLD) for j in range(4)]; w.part = "bundle in the pigeonhole"; [w.plate(p + UP * (-500 + 92 * j + 12 * k_) + s * 8 * math.sin(k_ * 2 + q) + n * 10, UP, s, (44, 8, 72), (W.BLUE, JADE)[k_ % 2]) for j in range(4) if (q + 2 * j) % 4 for k_ in range(1 + (q + j) % 4)]
    for i in range(7):
        z = -170 - 92 * i; w.part = "rib of the ship"; [w.rod([np.array([e * R * math.cos(a), GROUND + 60 + 430 * math.sin(a) * (1.0 - 0.05 * i), z]) for a in np.linspace(0.05, 1.15, 8)], 30, 24, 58, JADE if i % 2 else W.BLUE, normal=Z) for e in (-1, 1) for R in (760 - 34 * i,) if math.hypot(R, z) < 940]
    w.part = "mast"; o = np.array([-690.0, -560.0, -320.0]); d = W.unit(np.array([0.14, 1.0, 0.05])); w.rod([o + d * 60 * i for i in range(17)], 34, 34, 56, GOLD, normal=Z); [w.rod([o + d * y - X * 150, o + d * y + X * 150 + UP * 24], 20, 20, 50, RUBY, normal=Z) for y in (560, 800)]; w.part = "rag of the sail"; [w.plate(o + d * 740 + X * (-120 + 48 * i) - UP * (20 + 48 * j), W.unit(Z + X * 0.2 * math.sin(i + j)), UP, (44, 9, 44), W.BLUE) for i in range(6) for j in range(3) if (i * j) % 3 != 2]
    w.part = "letter box"; c = np.array([-560.0, -590.0, 450.0]); [w.ring(c + UP * (24 + 46 * m), UP, (56, 48, 48, 48, 58, 34)[m], 43, 18, (15, 13, 13, 13, 15, 10)[m], RUBY if m != 4 else GOLD) for m in range(6)]; w.plate(c + UP * 166 + Z * 60, Z, X, (12, 10, 52), W.BLUE); w.part = "sea bed"; ground(w, lambda m, q: JADE if (q * 5 + m) % 7 == 0 else W.BLUE if (q + m) % 2 else JADE if m % 3 == 0 else GOLD)


def build(w):
    squid(w)
    friends(w)
    arms(w)
    study(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the squid", "eyebrow of the squid", "beak of the squid", "top of the squid", "flap of the squid", "squid", "eye of the turtle", "mouth of the turtle", "postman's cap", "turtle", "letter in the bag", "bag of letters", "shell of the turtle", "flipper of the turtle", "eye of the lamp fish", "tooth of the lamp fish", "lip of the lamp fish", "stalk of the lamp", "lamp of the fish", "fin of the lamp fish", "lamp fish", "writing", "letter", "pen", "sucker", "arm of the squid", "bottle of ink", "blot", "desk", "bundle in the pigeonhole", "pigeonhole", "mast", "rag of the sail", "rib of the ship", "letter box", "sea bed")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Jellies", "membrane": "Thisoneisoverdue", "cytoplasm": ("Envelope", "streams"), "sky": "Lastcollection"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Pike", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
