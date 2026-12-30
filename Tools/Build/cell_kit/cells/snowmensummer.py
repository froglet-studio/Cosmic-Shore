"""The deep ice cave where the snowmen go in April, and stay until it is over."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "snowmensummer"
SEED = 5717
NAME = "It Is the Humidity"
DESCRIPTION = "The core is the big lump of ice. They take it in turns to lean on it. They come down at Easter, before it gets silly, with a bag, and they get a chair, and then they sit there until November and say that it is not the heat, it is the humidity. It is four below. One of them did not come one year. Nobody talks about it. He sent a card, with a beach on it, and somebody has put it up, and they do all look at it when the others are not looking. It has got a sun on it, right down to the edge, and people with nothing on their heads. He said that he was having a lovely time. It was a bit smudged. They have kept his chair."
ORIGIN = {
    "maker": "the big lump of ice",
    "today": "that they take turns to lean on",
    "needs": "a great round lump of ice with cracks and clear windows in it, big snowmen sitting in chairs made of ice all round, with hats, carrots, scarves and stick arms, two in front with their hats on, one empty chair with a scarf on it, a postcard of a beach on a stand, icicles in the roof, pillars of ice all round the wall, a stair of ice going up to a warm light, suitcases",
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


def ice(w):
    r = np.random.default_rng(8); w.part = "crack in the ice"
    for q in range(9):
        p = W.unit(r.normal(size=3) + Z * 0.5); L = [p]
        for m in range(6): L.append(W.unit(L[-1] + 0.17 * r.normal(size=3)))
        w.rod([d * 508 for d in L], 16, 20, 48, W.BLUE, normal=p)
    w.part = "window in the ice"
    for p in W.fibonacci(15): s = W.unit(np.cross(p, UP + 0.1 * X)); u = np.cross(p, s); [w.plate(p * 506 + s * x + u * y, p, u, (44, 22, 62), W.BLUE) for x, y in ((-25, 0), (25, 22))]
    w.part = "lump of ice"; shell(w, lambda d: JADE, 27, 480.0, 58)


def chair(w, c, g, k, t):
    s = np.cross(UP, g); w.part = "chair of ice"; [w.plate(c + UP * 62 * k + g * z * k + s * x * k, UP, g, (46 * k, 24 * k, 50 * k), t) for x in (-50, 0, 50) for z in (-28, 26)]; [w.plate(c + UP * y * k - g * 74 * k + s * x * k, g, UP, (46 * k, 24 * k, 56 * k), t) for x in (-50, 0, 50) for y in (92, 152, 212)]; [w.ring(c + UP * y * k + g * z * k + s * x * k, UP, 13 * k, 26 * k, 18 * k, 6, t) for x in (-60, 60) for z in (-46, 40) for y in (12, 38)]


def snowman(w, c, g, k, t, i):
    s = np.cross(UP, g); w.part = "button"; [w.ring(c + UP * y * k + g * z * k, g, 7 * k, 14 * k, 12, 6, RUBY) for y, z in ((110, 86), (142, 88), (176, 78))]; w.part = "carrot"; h = c + UP * 262 * k; [w.ring(h + g * (62 + 23 * m) * k, g, (15 - 4 * m) * k, 24 * k, 12 * k, 7, GOLD) for m in range(3)]
    w.part = "eye of a snowman"; [w.ring(h + g * 55 * k + s * 25 * e * k + UP * 22 * k, g, 8 * k, 14 * k, 13, 6, RUBY) for e in (-1, 1)]; w.part = "scarf"; [w.ring(c + UP * 212 * k, UP, 56 * k, 26 * k, 22 * k, 14, t)]; w.rod([c + UP * 204 * k + g * 62 * k + s * 26 * k, c + UP * 130 * k + g * 92 * k + s * 34 * k], 28 * k, 14 * k, 34 * k, t, normal=g)
    w.part = "hat of a snowman"
    if i % 3: [w.ring(h + UP * (52 + 27 * m) * k, UP, R * k, 26 * k, 20 * k, int(R / 5), RUBY if m != 1 else GOLD) for m, R in enumerate((66, 40, 40, 38))]
    else: [w.ring(h + UP * (48 + 24 * m) * k, UP, (50, 40, 24)[m] * k, 24 * k, 20 * k, (10, 9, 7)[m], t) for m in range(3)]
    w.part = "stick arm"; [w.rod([c + UP * 172 * k + s * 66 * e * k, c + UP * 128 * k + s * 116 * e * k + g * 34 * k, c + UP * 112 * k + s * 92 * e * k + g * 96 * k], 14 * k, 14 * k, 30 * k, GOLD, normal=UP) for e in (-1, 1)]; w.part = "snowman"
    for y, R in ((138, 84), (262, 56)): n = 6 if R > 60 else 5; [w.ring(c + UP * (y + R * math.sin(l)) * k, UP, R * math.cos(l) * k, 2.35 * R / n * k, 20 * k, max(6, int(R * math.cos(l) / 5.2)), W.BLUE) for l in np.linspace(-1.15, 1.15, n)]


def guests(w):
    for i, (a, R, k, turn) in enumerate(((0.70, 760.0, 1.30, -0.45), (-0.70, 760.0, 1.30, 0.45), (1.16, 720.0, 1.0, 0.5), (-1.18, 735.0, 1.0, -0.4), (1.55, 730.0, 1.05, 0.3), (-1.62, 730.0, 0.95, 0.3), (2.10, 730.0, 1.0, -0.3), (-2.15, 735.0, 1.05, 0.2), (2.68, 730.0, 1.0, 0.3), (-2.72, 730.0, 1.0, -0.2))):
        c = np.array([math.sin(a) * R, GROUND + 14, math.cos(a) * R]); b = turn if i < 2 else a + math.pi + turn; g = np.array([math.sin(b), 0, math.cos(b)])
        if i == 3: w.part = "scarf that he left"; s = np.cross(UP, g); w.rod([c + UP * 254 - g * 100 + s * 20, c + UP * 262 - g * 74 + s * 20, c + UP * 250 - g * 48 + s * 20, c + UP * 160 - g * 46 + s * 26], 30, 13, 38, GOLD, normal=s); chair(w, c, g, k, RUBY); continue
        snowman(w, c, g, k, (JADE, GOLD, RUBY)[i % 3], i); chair(w, c, g, k, JADE if i % 2 else W.BLUE)
        w.part = "suitcase"; s = np.cross(UP, g); q = c + s * 150 * k * (1 if i % 2 else -1); [w.plate(q + UP * y, s, g, (40, 44, 104), GOLD if i % 2 else RUBY) for y in (26, 68)]; w.ring(q + UP * 100, s, 17, 13, 12, 8, W.BLUE)


def card(w):
    c = np.array([0.0, -330.0, 660.0]); g = W.unit(np.array([0, 0.34, 0.94])); s = X; u = np.cross(g, s); w.part = "sun on the postcard"; o = c + g * 22 + s * -44 + u * 24; w.ring(o, g, 13, 26, 14, 8, GOLD); [w.plate(o + 38 * (math.cos(z) * s + math.sin(z) * u), g, math.cos(z) * s + math.sin(z) * u, (9, 12, 18), GOLD) for z in 2 * math.pi * np.arange(8) / 8]; w.part = "beach on the postcard"; w.rod([c + g * 20 + s * x + u * (-34 + 8 * math.sin(x / 26)) for x in np.linspace(-92, 92, 9)], 30, 13, 26, GOLD, normal=g); w.part = "sea on the postcard"; w.rod([c + g * 20 + s * x - u * 6 for x in np.linspace(-92, 92, 7)], 16, 13, 30, JADE, normal=g); w.part = "postcard"; [w.plate(c + s * x + u * y, g, s, (38, 14, 49), W.BLUE) for x in (-78, -26, 26, 78) for y in (-41, 0, 41)]; [w.rod([c + g * 4 + s * -108 + u * 66 * v, c + g * 4 + s * 108 + u * 66 * v], 16, 18, 44, RUBY, normal=g) for v in (-1, 1)]; w.part = "stand of the postcard"; w.rod([c - g * 24 - u * 40, c - g * 40 - UP * 225], 20, 20, 42, RUBY, normal=X)


def cave(w):
    w.part = "pillar of ice"
    for i in range(22):
        a = 2 * math.pi * (i + 0.5) / 22; d = (a + math.pi) % (2 * math.pi) - math.pi
        if abs(d) < 0.92: continue
        for j in range(17):
            y = -560 + 76 * j; R = min(955.0, math.sqrt(max(1.0, 1045 ** 2 - y * y))); h = abs(j - 8) / 8
            if y > 720: continue
            w.ring(np.array([math.sin(a) * R, y, math.cos(a) * R]), UP, 44 + 50 * h * h, 72, 24, int(9 + 8 * h * h), RUBY if i % 4 == 1 or i % 8 == 3 else JADE if i % 8 == 0 else W.BLUE)
    w.part = "icicle"
    for i, p in enumerate(W.fibonacci(170)):
        if p[1] < 0.52 or p[1] > 0.96: continue
        c = p * 1050; n = 3 + (i * 7) % 5; [w.ring(c - UP * (10 + 50 * m), UP, (n - m) * 9.0, 47, 16, max(5, 3 + n - m), GOLD if i % 4 == 0 else W.BLUE) for m in range(n)]
    w.part = "stair of ice"; [w.plate(np.array([math.sin(a) * 840, GROUND + 40 + 52 * i, math.cos(a) * 840]), UP, np.array([math.sin(a), 0, math.cos(a)]), (66, 24, 150), JADE) for i, a in enumerate(np.linspace(2.0, 3.9, 23)) if math.hypot(915, GROUND + 40 + 52 * i) < 1140]; w.part = "warm light"; d = W.unit(np.array([math.sin(3.9), 1.02, math.cos(3.9)])); [w.ring(d * 1040, -d, R, 34, 24, int(R / 6), GOLD) for R in (30, 74, 118)]
    w.part = "floor of the cave"; ground(w, lambda m, q: W.BLUE if (m + q) % 2 else GOLD)


def build(w):
    ice(w)
    card(w)
    guests(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crack in the ice", "window in the ice", "lump of ice", "sun on the postcard", "beach on the postcard", "sea on the postcard", "postcard", "stand of the postcard", "button", "carrot", "eye of a snowman", "scarf", "hat of a snowman", "stick arm", "snowman", "scarf that he left", "chair of ice", "suitcase", "warm light", "stair of ice", "icicle", "pillar of ice", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Biggestsnowman", "cytoplasm": ("Hauledout", "layers"), "sky": "Backwards"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
