"""A fishmonger's on the corner, ten minutes before he shuts."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "inwater"
SEED = 5593
NAME = "They Would Like to See It in Water"
DESCRIPTION = "There are seven of them and they came in off the bus. They have brought a ruler. The core is the big ball of ice that the cod sits on. He has shown them the haddock, and turned it round, and they have asked in a quiet way whether it does anything. He said it was very fresh. They said that they could see it was not in a hurry. The one at the front has got a list from his wife. The one with the bucket would like to see it in water, just once round, before they say. He has been a fishmonger for thirty one years and nobody has ever asked for that. The two lobsters on the slab are holding hands. The smallest one has gone round the back, and has not come out, and there is a good deal less of the whitebait. They are perfectly nice about it. They have money, in a wet purse. They are only used to it being a bit further away and going like that."
ORIGIN = {
    "maker": "the one with a bucket",
    "today": "who would like to see it go once round",
    "needs": "a great ball of ice with fish laid on it, a slab with a striped front and rows of fish, a fishmonger in a straw hat and a striped apron who holds up a haddock, seven penguins, a bucket, a ruler, a list, two lobsters, scales with a dial, lemons, parsley, an awning in stripes, hanging lamps and a floor of wet tiles",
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


def fish(w, c, d, n, k, t, belly, eye_side=1):
    """A fish at c that points along d, with its flat side to n."""
    d = W.unit(d); n = W.unit(n - d * float(n @ d)); v = np.cross(n, d); w.ring(c + (d * 62 + n * 17) * k, n, 9 * k, 9, 8 * k, 7, W.BLUE if t != W.BLUE else GOLD)
    for m, (a, h) in enumerate(((84, 24), (58, 46), (28, 60), (-4, 58), (-34, 44), (-62, 24))):
        for e in (-1, 1):
            w.plate(c + (d * a + v * h * 0.25 * e) * k, W.unit(n + v * 0.25 * e), d, (h * 0.48 * k, 20 * k, 28 * k), t if e > 0 else belly)
    for e in (-1, 1):
        w.plate(c + (d * -92 + v * 20 * e) * k, n, W.unit(-d + v * 0.8 * e), (24 * k, 12, 48 * k), t)
    w.plate(c + (d * 10 + v * 42) * k, n, W.unit(-d + v * 0.5), (20 * k, 10, 52 * k), t)


def ice(w):
    r = np.random.default_rng(14); w.part = "fish on the ice"; put = []
    for x, y, a, t in ((-190.0, 185.0, 0.35, RUBY), (165.0, 175.0, 2.75, GOLD), (-20.0, 25.0, 0.1, RUBY), (-215.0, -110.0, -0.3, GOLD), (225.0, -70.0, 3.35, RUBY), (0.0, 345.0, 3.1, GOLD), (10.0, -230.0, 0.15, GOLD), (-385.0, 30.0, 1.4, GOLD), (395.0, 60.0, 1.7, GOLD)):
        d = W.unit(np.array([x, y, math.sqrt(500 ** 2 - x * x - y * y)])); g = np.array([math.cos(a), math.sin(a), 0]); fish(w, d * 536, g - d * float(g @ d), d, 1.5, t, t)
    w.part = "ball of ice"
    for q in range(250):
        y = 1 - 2 * (q + 0.5) / 250; a = q * 2.399963; h = math.sqrt(1 - y * y); d = np.array([math.cos(a) * h, y, math.sin(a) * h]); g = r.normal(size=3); w.plate(d * (474 + r.uniform(0, 6)), W.unit(d + 0.07 * r.normal(size=3)), g, (86, 16, 86), W.BLUE if q % 5 else (JADE, GOLD, RUBY)[q // 5 % 3] if d[2] < 0 else W.BLUE)


def penguin(w, c, f, k, scarf=None, up=0.15):
    f = W.unit(np.array([f[0], 0, f[2]], float)); s = W.unit(np.cross(UP, f)); g = W.unit(f + UP * up); v = np.cross(g, s); v = v if v[1] > 0 else -v; h = c + UP * 262 * k; w.part = "face of a penguin"
    for e in (-1, 1):
        w.ring(h + (g * 42 + s * 20 * e + v * 10) * k, W.unit(g + s * 0.4 * e), 13 * k, 10, 13 * k, 10, W.BLUE); w.plate(h + (g * 46 + s * 21 * e + v * 10) * k, W.unit(g + s * 0.4 * e), v, (9 * k, 12, 9 * k), RUBY)
    for m in range(2):
        w.plate(h + (g * (58 + 26 * m) - v * (8 + 3 * m)) * k, v, g, ((32 - 13 * m) * k, 15, 27 * k), GOLD)
    w.part = "penguin"; orb(w, h, 43 * k, 18, RUBY, 10)
    if scarf is not None:
        w.ring(h - UP * 54 * k, UP, 52 * k, 26 * k, 20, 13, scarf)
    for m, r in enumerate((52, 72, 82, 84, 74)):
        y = 178 - 36 * m; n = 16
        for q in range(n):
            a = 2 * math.pi * q / n; d = f * math.cos(a) + s * math.sin(a); w.plate(c + (d * r + UP * y) * k, W.unit(d + UP * (0.25 - 0.16 * m)), UP, (2 * math.pi * r / n * k - 3, 15, 34 * k), W.BLUE if math.cos(a) > 0.52 else RUBY)
    for e in (-1, 1):
        w.rod([c + (UP * 176 + s * 78 * e) * k, c + (UP * 118 + s * 112 * e) * k, c + (UP * 60 + s * 122 * e + f * 8) * k], 40 * k, 14, 54 * k, RUBY, normal=s * e); w.plate(c + (s * 34 * e + f * 58 + UP * 12) * k, UP, f, (46 * k, 14, 62 * k), GOLD)


def shop(w):
    w.part = "fishmonger"; h = np.array([-440.0, -120.0, 560.0]); f, s, u = look(w, h, (0.42, 0.10, 0.90), 1.2, GOLD, JADE, "flat")
    for e in (-1, 1):
        w.plate(h + (f * 62 + s * 17 * e - u * 18) * 1.2, f, W.unit(s * e - u * 0.35), (14, 12, 40), RUBY)
    w.part = "straw hat"; brim(w, h, u, f, 1.2, GOLD, RUBY, 72, 8, 1); w.part = "fishmonger"; coat(w, h, 1.2, 6, W.BLUE, neck=RUBY); w.part = "striped apron"; fl = W.unit(np.array([f[0], 0, f[2]]))
    for q in range(-2, 3):
        for m in range(4):
            a = 0.36 * q; d = fl * math.cos(a) + s * math.sin(a); w.plate(h - UP * (128 + 44 * m) + d * 108, d, UP, (36, 12, 42), RUBY if q % 2 else JADE)
    w.part = "fishmonger"; g = arm(w, h, s, 1, f, 1.2, (108, -96, 20), (168, -30, 40), W.BLUE); arm(w, h, s, -1, f, 1.2, (98, -150, 20), (70, -190, 80), W.BLUE); w.part = "haddock"; fish(w, g + UP * 96 + f * 24, np.array([0.12, 1.0, 0.0]), f, 1.25, JADE, W.BLUE); w.part = "slab"
    for q, (x, z, n) in enumerate([(-300.0 - 100 * i, 640.0 - 26 * i, None) for i in range(5)]):
        c = np.array([x + 120, -400.0, z + 20]); nn = W.unit(np.array([0.26, 0, 0.97])); ss = W.unit(np.cross(UP, nn))
        for j in range(2):
            w.plate(c - nn * 82 * j, W.unit(UP + nn * 0.14), ss, (78, 14, 98), W.BLUE)
        for m in range(2):
            w.plate(c + nn * 44 - UP * (46 + 74 * m), nn, UP, (98, 14, 70), RUBY if q % 2 else W.BLUE)
        if q in (0, 2, 4):
            w.part = "fish on the slab"; fish(w, c - nn * 36 + UP * 28, ss + nn * 0.3, W.unit(UP + nn * 0.2), 0.8, GOLD, JADE); w.part = "slab"
    w.part = "lobster"
    for e in (-1, 1):
        c = np.array([-318.0 + 56 * e, -368.0, 668.0 + 0 * e]); d = W.unit(np.array([0.12 * e, 0.0, 1.0]))
        for m in range(4):
            w.plate(c - d * (24 * m - 10) + UP * (12 + 4 * m), W.unit(UP + d * 0.2), X, (38 - 5 * m, 16, 22), RUBY)
        for i in (-1, 1):
            w.rod([c + d * 26 + X * 16 * i + UP * 12, c + d * 50 + X * 26 * i + UP * 22], 12, 12, 26, RUBY, normal=UP); w.plate(c + d * 68 + X * 28 * i + UP * 26, UP, d, (24, 13, 32), RUBY)
    w.part = "lemon"
    for q in range(5):
        orb(w, np.array([-560.0 - 32 * (q % 3), -368.0 + 26 * (q // 3), 560.0 - 12 * q]), 17, 6, GOLD, 7)
    P = ((330.0, 610.0, 1.12, JADE), (520.0, 520.0, 1.0, None), (690.0, 400.0, 1.05, GOLD), (800.0, 220.0, 1.0, None), (870.0, 30.0, 1.1, JADE), (120.0, 720.0, 0.72, GOLD), (-840.0, 60.0, 0.85, None))
    for q, (x, z, k, sc) in enumerate(P):
        penguin(w, np.array([x, GROUND + 18, z]), (-0.55 if q < 5 else 0.2 if q == 5 else 0.75, 0, 0.8), k, sc, 0.12 if q != 5 else 0.5)
    w.part = "bucket"; c = np.array([205.0, GROUND + 60, 640.0]); c = np.array([215.0, GROUND + 50, 590.0])
    for m in range(3):
        w.ring(c + UP * (34 * m - 20), UP, 42 + 7 * m, 31, 13, 12, JADE)
    w.rod(W.resample([c + UP * 62 - X * 58, c + UP * 116 - X * 40, c + UP * 134, c + UP * 116 + X * 40, c + UP * 62 + X * 58], 28), 9, 9, 28, GOLD, normal=Z); w.part = "ruler"; a = np.array([448.0, -330.0, 640.0]); b = np.array([468.0, -90.0, 640.0]); w.rod([a, b], 34, 11, 240, GOLD, normal=Z)
    for m in range(9):
        w.plate(a + (b - a) * (m + 0.5) / 9 + Z * 12, Z, X, (6, 8, 28 if m % 2 else 18), RUBY)
    w.part = "list"; c = np.array([225.0, -300.0, 700.0]); n = W.unit(np.array([-0.3, 0.3, 0.9])); w.plate(c, n, UP, (62, 10, 92), W.BLUE)
    for m in range(4):
        w.plate(c + n * 12 + UP * (30 - 20 * m), n, X, (7, 7, 42 - 8 * (m % 2)), RUBY)
    w.part = "scales with a dial"; c = np.array([-760.0, 40.0, 330.0]); n = W.unit(np.array([0.75, 0, 0.66])); s = W.unit(np.cross(UP, n)); w.rod([c + UP * y for y in (470, 390, 310, 230, 150)], 13, 13, 78, GOLD, normal=n); w.ring(c, n, 104, 28, 26, 20, GOLD); w.rod([c + n * 14, c + n * 14 + s * 44 + UP * 44], 14, 10, 62, RUBY, normal=n)
    for q in range(10):
        a = 0.628 * q; w.plate(c + n * 8 + (s * math.sin(a) + UP * math.cos(a)) * 76, n, s * math.sin(a) + UP * math.cos(a), (9, 9, 18), RUBY)
    for i in (-1, 1):
        for j in (-1, 1):
            w.plate(c + s * 40 * i + UP * 40 * j, n, UP, (76, 10, 76), W.BLUE)
    for e in (-1, 0, 1):
        a = 2.094 * e; d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([c - UP * 112 + d * 18, c - UP * 232 + d * 78], 7, 7, 60, W.BLUE, normal=n)
    for m, r in enumerate((86, 68)):
        w.ring(c - UP * (244 + 20 * m), UP, r, 18, 16, 14, JADE)
    fish(w, c - UP * 216, s, W.unit(n + UP * 0.6), 0.9, RUBY, W.BLUE); w.part = "striped awning"
    for i in range(-8, 9):
        for m in range(3):
            p = np.array([102.0 * i, 640.0 - 40 * m, 300.0 + 78 * m]); n = W.unit(np.array([0, 0.9, 0.46]))
            if np.linalg.norm(p) < 1050:
                w.plate(p, n, X, (84, 14, 97), RUBY if i % 2 else W.BLUE)
        p = np.array([102.0 * i, 508.0, 502.0])
        if np.linalg.norm(p) < 1050:
            w.plate(p, Z, UP, (90, 12, 62), W.BLUE if i % 2 else RUBY)
    w.part = "hanging lamp"
    for x in (-600.0, 600.0):
        for z in (60.0, -300.0):
            w.rod([np.array([x, y, z]) for y in (620, 540, 460, 380)], 9, 9, 78, GOLD, normal=Z)
            for m in range(3):
                w.ring(np.array([x, 350.0 - 26 * m, z]), UP, 24 + 24 * m, 25, 12, 12, JADE)
            orb(w, np.array([x, 268.0, z]), 26, 9, GOLD, 9)
    w.part = "wall of tiles"
    for e in (-1, 1):
        for j in range(9):
            for m in range(6):
                p = np.array([925.0 * e, -520 + 108.0 * m, 330.0 - 112 * j])
                if np.linalg.norm(p) < 1058:
                    w.plate(p, X, UP, (107, 12, 103), GOLD if m == 4 else W.BLUE if (j + m) % 2 else (JADE, RUBY, GOLD)[(j + m) // 2 % 3] if m < 4 else W.BLUE)
    w.part = "wet floor"
    for i in range(-8, 9):
        for j in range(14):
            p = np.array([i * 112.0, GROUND, 800.0 - 112 * j])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, X, (107, 14, 107), W.BLUE if (i + j) % 2 else JADE if j < 8 else (RUBY, GOLD)[(i + j) // 2 % 2])


def build(w):
    ice(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fish on the ice", "ball of ice", "face of a penguin", "penguin", "fishmonger", "straw hat", "striped apron", "haddock", "slab", "fish on the slab", "lobster", "lemon", "bucket", "ruler", "list", "scales with a dial", "striped awning", "hanging lamp", "wall of tiles", "wet floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Thebottomline", "cytoplasm": ("Bubbles", "streams"), "sky": "Rightout"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Pelican", "element": "Time", "count": 3},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
