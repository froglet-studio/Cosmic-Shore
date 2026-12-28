"""The old phone box on the moor road, three miles from anywhere with a name."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "noonenear"
SEED = 5616
NAME = "It Only Rings When Nobody Is Near"
DESCRIPTION = "It has not worked properly since before most people round here were born, and nobody has ever worked out why it does this. The core is the light in the phone box, and on this particular evening the phone is ringing. The fox has been sitting there since the first ring, with his head on one side, waiting to see if it will stop. It will not stop. It will ring on and on and on for hours in the middle of the night if there is truly nobody there at all, except a fox, who apparently does not count, and a sheep, who has been meaning to answer it. The man from the phone company came once, in nineteen seventy four, and stood exactly where the fox is sitting, and it did not ring the entire time he was there. He wrote on his form that there was nothing wrong with it, and he drove home, and it rang the moment his tail lights went over the hill."
ORIGIN = {
    "maker": "the fox",
    "today": "who does not count, apparently",
    "needs": "a great phone box lit from inside with panes on every side, a round roof and a sign, a telephone with a dial and its receiver jumping off the hook, lines of ringing, a fox with his head on one side, a sheep, eleven standing stones, a signpost with nothing left to read and an owl on it, a small car with two red tail lights going away, a thin moon and a floor of heather",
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


def box(w):
    H = 520.0
    w.part = "receiver jumping off"; c = np.array([0.0, 118.0, 640.0]); g = W.unit(X + UP * 0.28)
    P = [c + g * 150 * t + UP * 34 * (1 - t * t) for t in np.linspace(-1, 1, 9)]; w.rod(P, 40, 34, 36, GOLD, normal=Z)
    for e in (-1, 1):
        for m in range(2): w.ring(c + g * 150 * e - UP * (20 + 24 * m), W.unit(UP + g * 0.1), 40 + 9 * m, 23, 20, 11, GOLD)
    w.part = "telephone"; o = np.array([0.0, -80.0, 590.0])
    for q in range(10): a = math.pi * (0.25 + 1.6 * q / 9); d = X * math.cos(a) + UP * math.sin(a); w.ring(o + d * 64 + Z * 40, Z, 13, 13, 9, 8, GOLD)
    for r, t in ((100, JADE), (32, JADE), (12, RUBY)): w.ring(o + Z * 36, Z, r, 20, 17, max(6, r // 5), t)
    for r in (76, 52): w.ring(o + Z * 20, Z, r, 12, 22, r // 4, W.BLUE)
    for m in range(6):
        wd = 190 + 26 * m
        for q in range(4): w.plate(o + X * wd * ((q + 0.5) / 4 - 0.5) + UP * (118 - 48 * m) - Z * 6, Z, UP, (wd / 4 - 3, 20, 45), JADE)
    for e in (-1, 1): w.rod([o + X * 62 * e + UP * 138, o + X * 62 * e + UP * 176], 18, 18, 34, JADE, normal=Z)
    w.part = "cord of the telephone"; w.rod([np.array([-150 - 60 * math.sin(3.1 * t) + 12 * math.sin(26 * t), 40 - 250 * t, 640 - 40 * t]) for t in np.linspace(0, 1, 26)], 11, 11, 20, W.BLUE, normal=Z)
    w.part = "ringing"
    for e in (-1, 1):
        for k in range(3):
            for q in range(-3 - k, 4 + k): a = q * 0.15; d = X * e * math.cos(a) + UP * math.sin(a); w.plate(np.array([0, 110.0, 620.0]) + d * (235 + 62 * k), Z, W.unit(np.cross(Z, d)), (15, 12, 35), (GOLD, RUBY, GOLD)[k])
    for i, n in enumerate((Z, X, -Z, -X)):
        s = np.cross(UP, n); w.part = "corner of the phone box"
        for m in range(17):
            for e in (-1, 1): w.plate(n * (H + 8) + s * (H - 14) * e + UP * (-560 + 70 * m), n, UP, (74, 22, 67), RUBY)
        w.part = "frame of the phone box"
        for y, b in ((-545, 80), (520, 74)):
            for q in range(-5, 6): w.plate(n * H + s * 76 * q + UP * y, n, s, (b, 30, 73), RUBY)
        w.part = "bar of the window"
        for x in (-0.36, 0.36): w.rod([n * H + s * H * x * 1.35 - UP * 500, n * H + s * H * x * 1.35 + UP * 480], 24, 20, 74, W.BLUE, normal=n)
        for k in range(1, 6):
            y = -505 + 165 * k; w.rod([n * H - s * 480 + UP * y, n * H + s * 480 + UP * y], 22, 20, 74, W.BLUE, normal=n)
        w.part = "sign of the phone box"; c = n * (H + 6) + UP * 612
        for q in range(-4, 5): w.plate(c + s * 98 * q, n, s, (104, 18, 95), W.BLUE)
        write_(w, "TELEPHONE", c + n * 22, n, UP, 11.5, 14, GOLD) if i in (0, 1, 3) else None
    w.part = "roof of the phone box"
    for m, (a, y) in enumerate(((560, 690), (470, 725), (370, 757), (260, 782), (150, 800), (50, 808))):
        n = int(2 * a / 84)
        for q in range(n):
            for z, ax in ((Z, X), (-Z, X), (X, Z), (-X, Z)):
                c = z * (a - 25) + ax * (2 * a * ((q + 0.5) / max(1, n) - 0.5)) + UP * y
                if np.linalg.norm(c) < 1040: w.plate(c, W.unit(UP + z * 0.35), ax, (92, 20, 2 * a / max(1, n) - 4), GOLD if m == 0 else RUBY)


def moor(w):
    h = np.array([350.0, -225.0, 640.0]); f = W.unit(np.array([-0.36, 0.20, 0.91])); s0 = W.unit(np.cross(UP, f)); u0 = np.cross(f, s0); s = W.unit(s0 + u0 * 0.30); u = np.cross(f, s); k = 1.45
    for e in (-1, 1):
        w.part = "eye of the fox"; w.ring(h + (f * 44 + s * 23 * e + u * 12) * k, W.unit(f + s * 0.25 * e), 15 * k, 12, 10 * k, 11, JADE); w.plate(h + (f * 47 + s * 23 * e + u * 12) * k, f, u, (9 * k, 9, 16 * k), W.BLUE)
        w.part = "ear of the fox"
        for m in range(5): c = h + (s * (32 + 4 * m) * e + u * (38 + 14 * m) - f * 4) * k; w.plate(c, f, s, (13 * k, 18, (46 - 9.5 * m) * k), RUBY if m == 4 else GOLD); 
        for m in range(3): w.plate(h + (s * (32 + 4 * m) * e + u * (42 + 14 * m) + f * 6) * k, f, s, (12 * k, 10, (24 - 7 * m) * k), RUBY)
        w.part = "white cheek of the fox"
        for m in range(3): w.plate(h + (f * (34 - 9 * m) + s * (40 + 9 * m) * e - u * (17 + 3 * m)) * k, W.unit(f + s * 0.8 * e), W.unit(s * e - u * 0.7), (24 * k, 13, 26 * k), W.BLUE)
    w.part = "nose of the fox"
    for m in range(4): w.ring(h + (f * (46 + 14 * m) - u * (12 + 2 * m)) * k, f, (22 - 4.5 * m) * k, 19, 13 - m, 10 - m, W.BLUE if m > 1 else GOLD)
    w.plate(h + (f * 104 - u * 17) * k, f, s, (13 * k, 15, 17 * k), RUBY)
    w.part = "fox"; orb(w, h, 42 * k, 26, GOLD, 10); coat(w, h, k, 7, GOLD, (42, 50, 54, 60, 66, 72, 76), W.BLUE)
    for m in range(4): w.plate(h - UP * (120 + 36 * m) + W.unit(np.array([f[0], 0, f[2]])) * (84 + 5 * m), W.unit(np.array([f[0], 0, f[2]])), UP, (54 - 9 * m, 13, 34), W.BLUE)
    w.part = "tail of the fox"; P = [np.array(p, float) for p in ((470, -540, 560), (570, -530, 520), (650, -470, 470), (680, -380, 440), (660, -300, 440))]
    for m, p in enumerate(P): d = W.unit((P[min(m + 1, 4)] - P[max(m - 1, 0)])); w.ring(p, d, (34, 48, 56, 50, 28)[m], 84, 20, 12, W.BLUE if m > 2 else GOLD)
    h = np.array([-350.0, -215.0, 640.0]); f, s, u = look(w, h, (0.32, 0.12, 0.94), 1.25, JADE, GOLD, "flat", False); w.part = "wool of the sheep"; r = np.random.default_rng(7)
    for v in W.fibonacci(34):
        if v[1] > 0.15: w.plate(h + u * 22 + (s * v[0] + u * v[1] + f * (v[2] * 0.8 - 0.35)) * 62, W.unit(s * v[0] + u * v[1] + f * v[2]), W.unit(np.cross(v, r.normal(0, 1, 3))), (32, 22, 34), W.BLUE)
    w.part = "sheep"
    for e in (-1, 1):
        w.plate(h + (s * 62 * e + u * 2) * 1.25, f, W.unit(s * e - u * 0.45), (24, 13, 56), JADE); w.plate(h + (f * 58 + s * 8 * e - u * 12) * 1.25, f, u, (7, 9, 12), RUBY)
    w.part = "wool of the sheep"
    for m in range(8):
        R = (56, 84, 100, 108, 112, 112, 106, 96)[m]; n = int(2 * math.pi * R / 34)
        for q in range(n): a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(h - UP * (76 + 36 * m) + d * R, W.unit(d + r.normal(0, 0.28, 3)), UP + r.normal(0, 0.3, 3), (33, 24, 36), W.BLUE)
    w.part = "standing stone"; r = np.random.default_rng(4)
    for q, p, n in back(870.0, 11, 0.93, 2.07):
        H = 4 + (q * 5) % 4; lean = X * r.uniform(-0.12, 0.12); s = np.cross(UP, n)
        for m in range(H):
            for e in (-1, 1): w.plate(p + UP * (GROUND + 44 + 88 * m) + (lean * 88 * m) + s * e * (44 - 4 * m), n, UP + lean, (84 - 8 * m, 56 - 4 * m, 85), JADE if (q + m) % 3 else W.BLUE)
    w.part = "signpost with nothing left"; o = np.array([700.0, GROUND + 10, 130.0]); w.rod([o, o + UP * 640], 26, 26, 64, GOLD, normal=Z)
    for m, (e, y) in enumerate(((1, 560), (-1, 480), (1, 400))):
        for q in range(3): w.plate(o + X * e * (44 + 58 * q) + UP * y + Z * 22, Z, X, (46 if q < 2 else 28, 13, 55), W.BLUE)
    w.part = "owl"; h = o + UP * 720 + Z * 6; f = W.unit(np.array([-0.5, -0.1, 0.86])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1): w.ring(h + f * 34 + s * 18 * e + UP * 6, f, 17, 10, 11, 9, GOLD); w.plate(h + f * 38 + s * 18 * e + UP * 6, f, UP, (10, 10, 10), RUBY); w.plate(h + s * 26 * e + UP * 42, f, W.unit(UP + s * e * 0.5), (14, 11, 30), JADE)
    w.plate(h + f * 46 - UP * 8, f, UP, (9, 14, 18), GOLD); orb(w, h, 34, 18, JADE, 9)
    for m in range(2): w.ring(h - UP * (42 + 28 * m), UP, 34 - 5 * m, 26, 13, 10, JADE)
    w.part = "small car"; o = np.array([-690.0, GROUND + 60, -90.0]); n = W.unit(np.array([0.55, 0.1, 0.83])); s = W.unit(np.cross(UP, n))
    for e in (-1, 1):
        for r2 in (22, 9): w.ring(o + n * 74 + s * 58 * e + UP * 22, n, r2, 16, 14, 8, RUBY)
        w.ring(o + s * 62 * e - UP * 34 + n * 40, s, 30, 24, 16, 11, GOLD)
    for m, (y, b, l) in enumerate(((0, 176, 130), (44, 176, 130), (88, 140, 90), (128, 120, 80))):
        for q in (-1, 1): w.plate(o + UP * y + s * b / 4 * q + n * (l / 2 - 8), n, UP, (b / 2 - 4, 16, 42), GOLD if m != 2 else W.BLUE)
        for q in (-1, 1): w.plate(o + UP * y + s * b / 2 * q, s * q, UP, (l, 16, 42), GOLD if m != 2 else W.BLUE)
    w.plate(o + UP * 154, UP, s, (90, 14, 124), GOLD)
    w.part = "thin moon"; c = np.array([-740.0, 520.0, -260.0]); n = W.unit(-c)
    s = W.unit(np.cross(UP, n)); u = np.cross(n, s)
    for q in range(17): a = -1.45 + 2.9 * q / 16; d = s * math.cos(a) - u * math.sin(a); w.plate(c + d * 108, n, W.unit(s * math.sin(a) + u * math.cos(a)), (8 + 40 * math.cos(a / 1.45 * 1.4), 13, 19), W.BLUE)
    w.part = "tuft of heather"; r = np.random.default_rng(11)
    for q in range(46):
        a = r.uniform(0, 2 * math.pi); R = r.uniform(760, 850); p = np.array([R * math.cos(a), GROUND + 4, R * math.sin(a)])
        if p[2] > 420: continue
        for m in range(4): d = W.unit(UP + r.normal(0, 0.35, 3)); w.rod([p, p + d * 60, p + d * 104], 10, 10, 50, (RUBY, JADE, RUBY, GOLD)[m], normal=X)
    w.part = "floor of heather"; ground(w, lambda m, q: RUBY if (q * 3 + m) % 4 == 0 else JADE)


def build(w):
    box(w)
    moor(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "receiver jumping off", "telephone", "cord of the telephone", "ringing", "corner of the phone box", "frame of the phone box", "bar of the window", "sign of the phone box", "roof of the phone box", "eye of the fox", "ear of the fox", "white cheek of the fox", "nose of the fox", "fox", "tail of the fox", "wool of the sheep", "sheep", "standing stone", "signpost with nothing left", "owl", "small car", "thin moon", "tuft of heather", "floor of heather")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nohurrying", "membrane": "Honeycomb", "cytoplasm": ("Roadworks", "streams"), "sky": "Everythingtheyown"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
