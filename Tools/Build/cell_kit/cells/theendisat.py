"""The corner of Station Road and the High Street, on a Wednesday, at ten past."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "theendisat"
SEED = 5610
NAME = "The End Is at Half Past Four"
DESCRIPTION = "For eleven years his board said that the end was near. The trouble is that people ask. They would like to know if it is before the shops shut, and whether to put the potatoes on. So he has gone into it properly, and it is at half past four. The core is what it is the end of. Somebody has tied a label on it. On the whole people have taken it very well. The number nine will run as far as the library. Mrs Oakes has moved her hair to the morning. Then today a man has come and stood on the other corner, in a better coat, and his board says that it is at five. Neither of them has looked across the road. It is very awkward, because they are brothers. The lady in the middle has got her diary open and she has only got the one pencil. She would like five, if it is all the same to them, because her programme is on at half past four, and it is the last one."
ORIGIN = {
    "maker": "the lady with the diary",
    "today": "who would like five, if it is all the same to them",
    "needs": "the world on a string with a label, two men with boards on front and back, the time in big figures, a lady with a hat and a diary, two rows of houses with windows and chimneys, a bus, lamps, a bell on a post, a dog with a small board of its own, a crossing with stripes, clouds and a road",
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


def world(w):
    w.part = "string of the world"; w.rod([UP * 520, UP * 600, UP * 690, UP * 780, UP * 870, UP * 960], 16, 16, 84, W.BLUE, normal=Z); w.ring(UP * 512, UP, 74, 26, 40, 14, GOLD); w.part = "label on the world"; c = np.array([330.0, 380.0, 420.0]); n = W.unit(np.array([0.1, 0.0, 1.0])); s = np.cross(UP, n)
    w.rod(W.resample([UP * 530 + Z * 60, np.array([170.0, 545.0, 260.0]), np.array([330.0, 470.0, 420.0])], 60), 9, 9, 56, W.BLUE, normal=UP); w.plate(c, n, UP, (170, 12, 112), W.BLUE); w.plate(c + UP * 66, n, UP, (110, 12, 18), W.BLUE); w.part = "writing on the label"
    for m in range(3): w.plate(c + n * 13 + UP * (28 - 28 * m), n, s, (10, 8, 126 - 30 * (m == 2)), RUBY)
    L = [(0.55, 0.35, 0.50), (0.30, 0.85, 0.36), (1.25, 0.75, 0.42), (1.75, 0.55, 0.46), (2.35, 0.80, 0.50), (2.0, 0.15, 0.30), (-0.62, 0.60, 0.44), (-1.05, 0.85, 0.38), (-0.42, 0.05, 0.36), (-0.55, -0.32, 0.30), (0.75, -0.10, 0.34), (0.85, -0.42, 0.24), (3.0, -0.35, 0.30), (-2.3, 0.3, 0.36), (-1.7, -0.2, 0.3), (0.05, 0.62, 0.14)]
    C = [np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]) for a, b, _ in L]
    for m in range(1, 27):
        v = math.pi * m / 27; r = 488 * math.sin(v); n = max(6, int(2 * math.pi * r / 66))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]); land = any(math.acos(max(-1, min(1, d @ e))) < k[2] * (0.86 + 0.14 * math.sin(7 * a + 3 * m)) for e, k in zip(C, L)); ice = abs(d[1]) > 0.93
            w.part = "ice of the world" if ice else "land" if land else "sea"; w.plate(d * (500 if land and not ice else 486), d, UP, (2 * math.pi * r / n - 3, 24 if land and not ice else 13, 54), W.BLUE if ice else GOLD if land else JADE)


def prophet(w, h, d, t, sk, text, sm, hat):
    f, s, u = look(w, h, d, 1.12, sk, JADE if t != JADE else RUBY, sm); fl = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, fl); w.part = "beard of the man"
    for i in range(-3, 4):
        a = 0.34 * i; o = f * math.cos(a) + s * math.sin(a); w.rod([h + (o * 50 - u * 40) * 1.12, h + (o * 60 - u * (84 + 12 * (3 - abs(i)))) * 1.12], 21, 14, 52, W.BLUE, normal=f)
    w.part = "hat of the man"; brim(w, h, u, f, 1.12, hat, W.BLUE, 60, 9, 2)
    w.part = "time on the board"; c = h - UP * 300 + fl * 128; write_(w, text, c + fl * 17, fl, UP, 19, 14, RUBY); w.part = "board of the man"
    for b in (128, -112):
        for i in (-1, 0, 1):
            for j in range(4):
                w.plate(h - UP * (168 + 88 * j) + fl * b + s * 82 * i, fl * (1 if b > 0 else -1), UP, (79, 13, 85), GOLD if j in (0, 3) and b > 0 else W.BLUE)
    for e in (-1, 1): w.rod([h + fl * 122 - UP * 124 + s * 54 * e, h - UP * 74 + s * 56 * e + fl * 10, h - fl * 106 - UP * 124 + s * 54 * e], 20, 11, 60, RUBY if t != RUBY else JADE, normal=s)
    w.part = "man with a board"; coat(w, h, 1.12, 9, t, (46, 70, 76, 78, 78, 78, 78, 76, 74), t)
    for e in (-1, 1):
        arm(w, h, s, e, fl, 1.12, (146, -130, 0), (142, -210, 70), t)


def street(w):
    prophet(w, np.array([350.0, -130.0, 610.0]), (-0.46, 0.10, 0.88), RUBY, GOLD, "4.30", "flat", JADE); prophet(w, np.array([-350.0, -130.0, 610.0]), (0.46, 0.10, 0.88), JADE, GOLD, "5.00", "smile", RUBY)
    w.part = "lady with the diary"; h = np.array([0.0, -330.0, 730.0]); f, s, u = look(w, h, (0.0, 0.42, 0.91), 0.95, GOLD, JADE, "o"); w.part = "hat of the lady"; brim(w, h, u, f, 0.95, RUBY, GOLD, 56, 8, 1); orb(w, h + u * 62 + s * 30 + f * 20, 17, 7, JADE, 8); w.part = "lady with the diary"; coat(w, h, 0.95, 5, W.BLUE, (42, 60, 66, 72, 78), RUBY); arm(w, h, s, 1, f, 0.95, (92, -110, 34), (48, -110, 104), W.BLUE); g = arm(w, h, s, -1, f, 0.95, (92, -100, 34), (50, -80, 104), W.BLUE); w.part = "diary"; p = h - UP * 96 + f * 108
    for e in (-1, 1): w.plate(p + X * 34 * e, W.unit(UP * 0.7 + Z * 0.7 - X * 0.25 * e), W.unit(UP - Z), (64, 11, 84), GOLD)
    w.part = "pencil"; w.rod([g - UP * 10, g + UP * 50 - X * 20], 9, 9, 58, RUBY, normal=f)
    for e in (-1, 1):
        for j in range(5):
            z = 350.0 - 225 * j; x = 900.0 * e * (1 if j < 3 else 0.93 - 0.13 * (j - 3)); H = (6, 7, 6, 8, 7)[(j + (e > 0)) % 5]; t = (W.BLUE, RUBY, JADE, W.BLUE, GOLD)[(j * 2 + (e > 0)) % 5]
            for m in range(H):
                for i in (-1, 1):
                    p = np.array([x, GROUND + 60 + 104 * m, z + 53 * i]) 
                    if np.linalg.norm(p) < 1040:
                        w.part = "house in the road"; w.plate(p, -X * e, UP, (102, 18, 100), t)
                        if m and m < H - 0: w.part = "window of a house"; w.plate(p - X * e * 15, -X * e, UP, (46, 10, 60), GOLD if t != GOLD else W.BLUE); w.plate(p - X * e * 22, -X * e, UP, (7, 6, 60), RUBY if t != RUBY else JADE)
                        elif i > 0: w.part = "door of a house"; w.plate(p - X * e * 15, -X * e, UP, (54, 10, 88), RUBY if t != RUBY else JADE)
            for i in (-1, 1):
                p = np.array([x + 10 * e, GROUND + 60 + 104 * H + 6, z + 46 * i])
                if np.linalg.norm(p) < 1030: w.part = "roof of a house"; w.plate(p, W.unit(UP + Z * 0.75 * i), W.unit(Z * i - UP * 0.75), (92, 16, 118), JADE if t != JADE else RUBY)
            p = np.array([x, GROUND + 60 + 104 * H + 74, z + 58])
            if np.linalg.norm(p) < 1020:
                w.part = "chimney"
                for m in range(2): w.ring(p + UP * 34 * m, UP, 20, 32, 14, 8, GOLD if m else RUBY)
    w.part = "bus"; c = np.array([-190.0, 0.0, -640.0])
    for i in range(3):
        for m in range(5):
            p = c + np.array([110.0 * i - 110, GROUND + 80 + 88 * m, 0]); w.plate(p, Z, UP, (107, 16, 84), RUBY if m in (0, 2, 4) else GOLD)
    w.part = "lamp in the road"
    for x, z in ((585.0, 440.0), (-585.0, 440.0), (640.0, -330.0), (-640.0, -330.0)):
        for m in range(7): w.ring(np.array([x, GROUND + 50 + 92 * m, z]), UP, 14 if m else 22, 90, 14, 8, W.BLUE)
        w.ring(np.array([x, GROUND + 700, z]), UP, 40, 14, 30, 11, JADE); w.ring(np.array([x, GROUND + 734, z]), UP, 32, 52, 10, 10, GOLD); w.ring(np.array([x, GROUND + 772, z]), UP, 40, 14, 30, 11, JADE)
    w.part = "dog"; h = np.array([175.0, -500.0, 830.0]); f = W.unit(np.array([-0.2, 0.45, 0.87])); s = W.unit(np.cross(UP, f)); orb(w, h, 34, 14, GOLD, 10); w.ring(h + f * 38 - UP * 8, f, 17, 26, 12, 8, W.BLUE); w.plate(h + f * 55 - UP * 4, f, s, (12, 9, 17), RUBY)
    for e in (-1, 1): w.plate(h + s * 37 * e - UP * 2, W.unit(s * e + f * 0.3), UP, (22, 10, 46), RUBY); w.plate(h + f * 32 + s * 14 * e + UP * 15, f, UP, (9, 9, 12), JADE)
    w.part = "crossing"
    for i in range(-4, 5):
        for j in range(2):
            p = np.array([88.0 * i, GROUND - 6, 690.0 + 126 * j]); w.plate(p, UP, Z, (74, 14, 122), W.BLUE if i % 2 else RUBY)
    w.part = "road"
    for i in range(-9, 10):
        for j in range(16):
            p = np.array([i * 106.0, GROUND - 8, 830.0 - 106 * j])
            if np.linalg.norm(p) < 1050:
                w.plate(p, UP, X, (102, 14, 102), W.BLUE if abs(i) > 5 or (i == 0 and j % 2) else (JADE if abs(i) % 2 else RUBY))


def build(w):
    world(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "string of the world", "label on the world", "writing on the label", "ice of the world", "land", "sea", "man with a board", "beard of the man", "hat of the man", "time on the board", "board of the man", "lady with the diary", "hat of the lady", "diary", "pencil", "house in the road", "window of a house", "door of a house", "roof of a house", "chimney", "bus", "lamp in the road", "dog", "crossing", "road")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Script", "cytoplasm": ("Zipalong", "streams"), "sky": "Heardaboutyou"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
