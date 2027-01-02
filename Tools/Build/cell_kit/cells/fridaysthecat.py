"""The inside of the wall of an old hotel, where it goes round the back of the ballroom."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "fridaysthecat"
SEED = 5618
NAME = "The Cat Comes on Fridays"
DESCRIPTION = "The core is a light bulb that somebody dropped down here in nineteen thirty six, and it still works if you lean on it. The mice have got a dance floor made out of dominoes, and a bar in a sardine tin, and there is a queue every night, past the plug and round the pipe. They dance to whatever the band is playing on the other side of the wall, one beat late, because that is how long it takes to come through the plaster. Upstairs has complained about the scratching. The cat comes on Fridays. He has got a little stamp on the back of his paw, the same as everybody, and he checks his claws in at the door, and he knows perfectly well that he is on his best behaviour. He does a very good foxtrot. The grey one in the blue dress has asked him, twice, and she only comes up to his elbow, and nobody has said a word."
ORIGIN = {
    "maker": "the cat",
    "today": "who checks his claws in at the door",
    "needs": "a huge old light bulb with a glowing coil inside, a cat in a bow tie with his paw held out, a mouse in a dress who is asking him to dance, twelve mice dancing in pairs, a bar in a sardine tin with thimbles on it, a pipe with taps, the back of a wall with laths and posts, a string of small bulbs, the shadow side of a plug and a dance floor of dominoes",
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


def mouse(w, c, f, k, t, name, bow=None, up=True):
    """A mouse that stands up, c on the ground under it."""
    f = W.unit(np.array([f[0], 0, f[2]], float)); s = np.cross(UP, f); h = c + UP * 150 * k; w.part = "ear of a mouse"
    for e in (-1, 1): w.ring(h + (s * 38 * e + UP * 40) * k, f, 24 * k, 11, 21 * k, 11, t); w.plate(h + (s * 38 * e + UP * 40) * k, f, UP, (24 * k, 9, 24 * k), RUBY if t != RUBY else W.BLUE)
    w.part = "face of a mouse"
    for e in (-1, 1): w.ring(h + (f * 30 + s * 15 * e + UP * 10) * k, f, 7 * k, 12, 9 * k, 7, W.BLUE if t != W.BLUE else JADE)
    for m in range(3): w.ring(h + (f * (38 + 13 * m) - UP * 8) * k, f, (19 - 5 * m) * k, 13 * k, 11 * k, 9 - 2 * m, t)
    w.plate(h + (f * 78 - UP * 8) * k, f, UP, (11 * k, 12 * k, 12 * k), RUBY if t != RUBY else W.BLUE); w.part = name; orb(w, h, 34 * k, 16, t, 9)
    for m in range(4): w.ring(h - UP * (48 + 27 * m) * k, UP, (26, 36, 42, 38)[m] * k, 25 * k, 13, 11, bow if bow is not None and m > 0 else t)
    for e in (-1, 1): w.rod([h + (s * 30 * e - UP * 50) * k, h + (s * 52 * e - UP * (56 if up else 84) + f * 26) * k, h + (s * 40 * e - UP * (30 if up else 96) + f * 58) * k], 11 * k, 11, 24 * k, t, normal=f)
    w.part = "tail of a mouse"; w.rod([c - f * 38 * k + UP * 14 * k, c - f * 76 * k + s * 24 * k + UP * 8 * k, c - f * 100 * k + s * 64 * k + UP * 26 * k, c - f * 96 * k + s * 96 * k + UP * 60 * k], 9 * k, 9, 26 * k, RUBY if t != RUBY else GOLD, normal=UP)


def bulb(w):
    w.part = "glass of the bulb"
    for m in range(14):
        a = 2 * math.pi * (m + 0.5) / 14; d = np.array([math.cos(a), 0, math.sin(a)]); P = [d * (520 * math.sin(v)) + UP * 520 * math.cos(v) for v in np.linspace(0.16, 2.35, 20)]
        w.rod(P, 15, 11, 52, W.BLUE, normal=d)
    for v in (0.5, 0.95, 1.5, 2.05): w.ring(UP * 520 * math.cos(v), UP, 520 * math.sin(v), 13, 12, max(12, int(520 * math.sin(v) / 11)), W.BLUE)
    w.part = "pip of the bulb"; w.ring(UP * 542, UP, 34, 40, 18, 10, W.BLUE); w.ring(UP * 575, UP, 14, 30, 13, 7, W.BLUE)
    w.part = "screw of the bulb"
    for m in range(5): w.ring(UP * (-436 - 32 * m), UP, (300, 322, 300, 322, 296)[m], 28, 24, 40, GOLD if m % 2 else JADE)
    w.part = "glow of the bulb"
    for q in range(24):
        a = 2 * math.pi * q / 24; d = np.array([math.cos(a), math.sin(a), 0])
        if d[1] < -0.35: continue
        for m in range(3): c = d * (610 + 52 * m) - Z * 60; w.plate(c, Z, d, (13 + 3 * m, 11, 40), GOLD if q % 2 else RUBY)


def guests(w):
    h = np.array([-345.0, -160.0, 650.0]); f = W.unit(np.array([0.40, -0.10, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); k = 1.55
    for e in (-1, 1):
        w.part = "eye of the cat"; w.ring(h + (f * 45 + s * 20 * e + u * 8) * k, f, 15 * k, 11, 10 * k, 12, GOLD); w.plate(h + (f * 47 + s * 20 * e + u * 8) * k, f, u, (8 * k, 9, 22 * k), RUBY); w.part = "ear of the cat"
        for m in range(5): w.plate(h + (s * (31 + 2.5 * m) * e + u * (38 + 11 * m)) * k, f, s, (10.5 * k, 20, (40 - 8.5 * m) * k), JADE)
        w.part = "whiskers of the cat"
        for m in (-1, 0, 1): w.plate(h + (f * 42 + s * 54 * e - u * (18 + 9 * m)) * k, f, W.unit(s * e - u * 0.22 * m), (5, 6, 50 * k), W.BLUE)
        w.ring(h + (f * 49 + s * 10 * e - u * 19) * k, f, 9 * k, 14, 9 * k, 8, W.BLUE)
    w.part = "cat"; w.plate(h + (f * 59 - u * 7) * k, f, s, (9 * k, 12, 14 * k), RUBY); orb(w, h, 42 * k, 26, JADE, 10); w.part = "bow tie of the cat"
    for e in (-1, 1):
        for m in range(3): w.plate(h - UP * 84 + f * 84 + s * e * (20 + 24 * m), f, UP, (23, 13, 26 + 18 * m), RUBY)
    w.ring(h - UP * 84 + f * 88, f, 12, 14, 11, 8, GOLD); w.part = "cat"; coat(w, h, k, 8, JADE, (42, 54, 60, 62, 64, 68, 72, 74), W.BLUE)
    a1 = arm(w, h, s, 1, f, k, (96, -120, 30), (112, -116, 70), JADE); arm(w, h, s, -1, f, k, (94, -120, 10), (64, -170, 40), JADE); w.part = "stamp on his paw"; orb(w, a1, 34, 14, JADE, 10); w.ring(a1 + f * 40 + UP * 6, f, 13, 9, 9, 8, GOLD)
    mouse(w, np.array([330.0, GROUND + 150, 650.0]), (-0.55, 0, 0.8), 1.75, W.BLUE, "mouse in a dress", RUBY)
    w.part = "dress of the mouse"; c = np.array([330.0, GROUND + 150, 650.0])
    for m in range(5): w.ring(c + UP * (10 - 34 * m), UP, 88 + 15 * m, 32, 17, 17, RUBY if m % 2 else GOLD)
    w.part = "flower on the mouse"; o = c + np.array([-0.55, 0, 0.83]) * 40 + UP * 350
    for m in range(6): a = m * math.pi / 3; w.plate(o + X * 17 * math.cos(a) + UP * 17 * math.sin(a), Z, X * math.cos(a) + UP * math.sin(a), (14, 10, 19), GOLD)
    for q in range(6):
        a = math.pi * (0.99 + 1.02 * q / 5); d = np.array([math.cos(a), 0, math.sin(a)]); s = np.cross(UP, d); c = d * 700 + UP * GROUND; g = W.unit(s + d * 0.4 * (-1) ** q)
        mouse(w, c - g * 74, g, 1.05, (GOLD, JADE, W.BLUE)[q % 3], "mouse who is dancing", (RUBY, W.BLUE, JADE)[q % 3]); mouse(w, c + g * 74, -g, 1.0, (JADE, W.BLUE, GOLD)[q % 3], "mouse who is dancing", (GOLD, RUBY, RUBY)[q % 3])


def wall_(w):
    w.part = "back of the wall"
    for q, p, n in back(955.0, 44, 0.90, 2.10):
        s = np.cross(UP, n)
        if q % 6 == 1:
            w.part = "post in the wall"
            for m in range(11):
                c = p * 0.945 + UP * (-540 + 104 * m)
                if np.linalg.norm(c) < 1035: w.plate(c, n, UP, (62, 44, 100), GOLD)
            w.part = "back of the wall"
        for m in range(18):
            c = p + UP * (-520 + 60 * m)
            if np.linalg.norm(c) < 1040: w.plate(c, n, s, (40, 12, 69), RUBY if (m * 5 + q // 2) % 7 else JADE)
    w.part = "bar in a sardine tin"
    o = np.array([765.0, GROUND + 90, 130.0]); n = W.unit(np.array([-0.8, 0, 0.6])); s = np.cross(UP, n)
    for q in range(-3, 4):
        for m in range(3): w.plate(o + s * 58 * q + UP * (48 * m - 48) + n * (30 - 3.0 * q * q), W.unit(n + s * 0.10 * q), UP, (55, 15, 45), JADE if m != 1 else W.BLUE)
        w.plate(o + s * 58 * q + UP * 82, UP, s, (92, 13, 55), GOLD)
    for m in range(8): a = 0.55 * m; w.plate(o + UP * (190 + 32 * math.sin(a) * (1 + 0.12 * m)) - n * 40 + n * 34 * math.cos(a), W.unit(n * math.cos(a) + UP * math.sin(a)), s, (22, 9, 330), W.BLUE)
    w.part = "thimble on the bar"
    for q in range(-2, 3): w.ring(o + s * 74 * q + UP * 112, UP, 17, 40, 10, 9, RUBY if q % 2 else GOLD)
    w.part = "pipe"
    for x, z in ((-870.0, 60.0), (-800.0, 260.0)):
        for m in range(10):
            c = np.array([x, -540 + 110 * m, z])
            if np.linalg.norm(c) < 1030: w.ring(c, UP, 42, 104, 17, 12, JADE if z < 100 else W.BLUE); 
            if m % 3 == 2 and np.linalg.norm(c) < 1000: w.ring(c + UP * 54, UP, 60, 18, 17, 14, GOLD)
    w.part = "string of small bulbs"
    for k in range(3):
        P = [np.array([-820 + 1640 * t, 600 - 40 * k - 150 * math.sin(math.pi * ((t * 3) % 1)), -160 - 190 * k]) for t in np.linspace(0, 1, 31)]
        for q, p in enumerate(P):
            if np.linalg.norm(p) > 1020 or np.linalg.norm(p) < 545: continue
            w.plate(p, Z, X, (8, 8, 48), W.BLUE); w.ring(p - UP * 26, UP, 15, 30, 13, 7, (GOLD, RUBY, JADE)[q % 3])
    w.part = "pip of a domino"; T = []
    for q in range(-8, 9):
        for j in range(-5, 6):
            v = (q + j) % 2; c = np.array([q * 112.0, GROUND - 8, j * 168.0 + 40])
            if np.linalg.norm(c) > 1010: continue
            T.append((c, v)); 
            for e in (-1, 1):
                k = (q * 3 + j * 5 + e) % 6 + 1
                for x, z in {1: ((0, 0),), 2: ((-1, -1), (1, 1)), 3: ((-1, -1), (0, 0), (1, 1)), 4: ((-1, -1), (1, 1), (1, -1), (-1, 1)), 5: ((-1, -1), (1, 1), (1, -1), (-1, 1), (0, 0)), 6: ((-1, -1), (1, 1), (1, -1), (-1, 1), (-1, 0), (1, 0))}[k]:
                    if np.linalg.norm(c) < 960: w.plate(c + np.array([x * 28.0, 13, e * 40.0 + z * 22]), UP, X, (15, 9, 15), GOLD if v else RUBY)
    w.part = "dance floor of dominoes"
    for c, v in T: w.plate(c, UP, Z, (107, 15, 162), RUBY if v else W.BLUE)


def build(w):
    bulb(w)
    guests(w)
    wall_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "glass of the bulb", "pip of the bulb", "screw of the bulb", "glow of the bulb", "eye of the cat", "ear of the cat", "whiskers of the cat", "bow tie of the cat", "stamp on his paw", "cat", "flower on the mouse", "ear of a mouse", "face of a mouse", "mouse in a dress", "tail of a mouse", "dress of the mouse", "mouse who is dancing", "bar in a sardine tin", "thimble on the bar", "pipe", "string of small bulbs", "post in the wall", "back of the wall", "pip of a domino", "dance floor of dominoes")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Fortuneteller", "membrane": "Dominoes", "cytoplasm": ("Note", "rings"), "sky": "Askingforafriend"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
