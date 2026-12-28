"""The hall at Pennyworth House, a minute after eleven at night."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "livesineleven"
SEED = 5612
NAME = "He Lives in the Eleven"
DESCRIPTION = "The clock has struck eleven every night for a hundred and four years, and for a hundred and four years somebody has been inside it. The core is the clock, and there is a door in it where the eleven ought to be, which nobody but him ever opens. He has got a bunk behind there, and a kettle on the pendulum, and on the hour he comes out with an oil can and does the works, and shouts at them, because one of the wheels has got a will of its own. Everybody in the house can hear him and nobody will say so. The cat has known for years. Grandmother winds the clock every Sunday, and she always waits a moment at the end, with the key still in her hand, and says goodnight to it. She says it quietly, so that he will not have to answer. Tonight he forgot to shut the door."
ORIGIN = {
    "maker": "the small man in the eleven",
    "today": "who forgot to shut the door",
    "needs": "a great clock face with every number but one, a door open where the eleven should be and a small man leaning out of it with an oil can and a lamp, two hands, ten wheels with teeth, a pendulum with a kettle on it, two twisted columns, a scroll with three balls on top, a grandmother in a nightcap with a huge key, a cat looking up, wallpaper, family pictures and a floor of tiles",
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


def dial(a, r):
    """A place on the clock face: a in hours, r out from the middle in radians."""
    a = a * math.pi / 6; return W.unit(Z * math.cos(r) + (UP * math.cos(a) - X * math.sin(a)) * math.sin(r))


def clock(w):
    w.part = "small man in the eleven"; d = dial(11, 0.55); h = d * 600 + UP * 40; f, s, u = look(w, h, (-0.10, -0.12, 0.98), 0.86, GOLD, JADE, "o"); w.part = "cap of the small man"
    for m in range(4): w.ring(h + u * (30 + 20 * m) + s * 5 * m * m * 0.6, u, 36 - 8 * m, 18, 11, 10 - 2 * m, RUBY)
    w.part = "small man in the eleven"; coat(w, h, 0.86, 3, RUBY, (38, 50, 54), W.BLUE); g = arm(w, h, s, 1, f, 0.86, (92, -84, 20), (112, -20, 40), RUBY); g2 = arm(w, h, s, -1, f, 0.86, (92, -80, 20), (116, -90, 50), RUBY)
    w.part = "lamp of the small man"; w.ring(g + UP * 30, UP, 20, 36, 9, 8, W.BLUE); w.ring(g + UP * 56, UP, 13, 12, 10, 7, GOLD)
    w.part = "oil can"; w.ring(g2, UP, 24, 34, 11, 9, JADE); w.rod([g2 + UP * 16, g2 + UP * 44 - s * 26, g2 + UP * 30 - s * 74], 9, 9, 26, JADE, normal=f)
    w.part = "door of the eleven"; o = d * 512; s1 = W.unit(np.cross(UP, d)); u1 = np.cross(d, s1)
    for e in (-1, 1): w.plate(o + s1 * 62 * e, d, u1, (17, 24, 140), GOLD); w.plate(o + u1 * 70 * e, d, s1, (17, 24, 106), GOLD)
    n2 = W.unit(s1 + d * 0.3); c = o + s1 * 78 + d * 56
    for i in (-1, 1):
        for j in (-1, 1): w.plate(c + u1 * 32 * i + W.unit(d - s1 * 0.3) * 26 * j, n2, u1, (47, 14, 60), GOLD if i * j > 0 else JADE)
    w.part = "number on the clock"
    for q in range(1, 13):
        if q != 11: d = dial(q, 0.55); write_(w, str(q), d * 511, d, UP, 15.5 if q < 10 else 12.0, 15, GOLD)
    w.part = "hand of the clock"
    for a, r1, b in ((11.0, 0.25, 28), (0.2, 0.40, 20)):
        for q in range(7):
            p = dial(a, r1 * (q + 0.9) / 7); g = dial(a, r1 * (q + 1.4) / 7) - dial(a, r1 * (q + 0.4) / 7); w.plate(p * (522 if a > 5 else 536), p, W.unit(g), (b * (1.5 if q == 5 else 1), 11, r1 * 506 / 7 * 0.95), JADE)
    for r, t in ((34, GOLD), (14, RUBY)): w.ring(Z * 550, Z, r, 18, 18, max(6, r // 3), t)
    w.part = "winding hole"
    for e in (-1, 1): d = dial(6 + 1.4 * e, 0.27); w.ring(d * 510, d, 19, 16, 13, 10, GOLD)
    w.part = "minute mark"
    for q in range(60):
        d = dial(q / 5, 0.70); w.plate(d * 509, d, W.unit(d - Z * (d @ Z) ** -1), (12 if q % 5 else 22, 14, 34), JADE if q % 5 else RUBY)
    w.part = "rim of the clock"
    for q in range(48):
        d = dial(q / 4, 0.84); g = W.unit(np.cross(Z, d)); w.plate(d * 512, d, g, (64, 30, 2 * math.pi * 512 * math.sin(0.84) / 48 - 4), GOLD)
    w.part = "face of the clock"; shell(w, lambda d: W.BLUE if d[2] > 0.72 else JADE if d[2] < 0.6 else None, 24)


def case(w):
    w.part = "wheel of the clock"
    for q, (a, R, r, z) in enumerate(((0.35, 700, 118, -60), (1.45, 690, 96, 20), (2.45, 700, 124, -90), (3.4, 690, 84, 10), (4.2, 700, 104, -60), (7.8, 700, 104, -60), (8.6, 690, 84, 10), (9.55, 700, 124, -90), (10.55, 690, 96, 20), (11.65, 700, 118, -60))):
        a = a * math.pi / 6; c = np.array([-math.sin(a) * R, math.cos(a) * R, z]); t = (GOLD, RUBY, JADE)[q % 3]; n = int(r / 6)
        w.ring(c, Z, r, 20, 24, n + 4, t); w.ring(c, Z, 22, 26, 18, 8, W.BLUE)
        for m in range(n): b = 2 * math.pi * m / n; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(c + o * (r + 24), Z, o, (14, 18, 22), t)
        for m in range(5): b = 2 * math.pi * m / 5 + q; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(c + o * (r * 0.5 + 6), Z, o, (14, 14, r - 52), t)
    w.part = "twisted column"
    for e in (-1, 1):
        o = np.array([e * 610.0, 0, 330.0])
        for m in range(26):
            for k in range(3): a = 0.42 * m + k * 2.094; w.plate(o + UP * (-520 + 36 * m) + np.array([math.cos(a), 0, math.sin(a)]) * 27, np.array([math.cos(a), 0, math.sin(a)]), UP + np.array([-math.sin(a), 0, math.cos(a)]) * 0.5, (28, 14, 42), (GOLD, JADE, RUBY)[k])
        for y in (-560, 425): w.ring(o + UP * y, UP, 50, 26, 26, 14, GOLD)
    w.part = "scroll on the top"
    for e in (-1, 1):
        P = [np.array([e * (610 - 480 * t), 480 + 250 * math.sin(t * 1.5) ** 1.6, 330.0 - 90 * t]) for t in np.linspace(0, 1, 13)]; w.rod(P, 46, 40, 52, GOLD, normal=Z); w.ring(P[-1] - UP * 10, Z, 40, 40, 20, 12, RUBY)
        w.part = "ball on the top"; orb(w, np.array([e * 610.0, 530.0, 330.0]), 44, 18, RUBY, 11); w.part = "scroll on the top"
    w.part = "ball on the top"; orb(w, np.array([0, 700.0, 260.0]), 56, 22, RUBY, 11)
    w.part = "pendulum"; c = np.array([0, -500.0, 480.0]); w.ring(c, Z, 66, 22, 22, 18, GOLD); w.ring(c, Z, 38, 22, 22, 12, RUBY); w.part = "kettle on the pendulum"; k = c + UP * 98
    for m, r in enumerate((34, 40, 30)): w.ring(k + UP * 22 * m, UP, r, 20, 13, 11, JADE)
    w.rod([k + X * 40 + UP * 14, k + X * 74 + UP * 50], 13, 13, 24, JADE, normal=Z); w.ring(k + UP * 76, Z, 26, 10, 9, 12, W.BLUE)


def hall(w):
    h = np.array([375.0, -200.0, 640.0]); f, s, u = look(w, h, (-0.42, 0.22, 0.88), 1.3, GOLD, JADE, "smile"); w.part = "nightcap"
    for m in range(5): w.ring(h + u * (44 + 28 * m) + s * 5 * m * m, u, 62 - 11 * m, 27, 14, 15 - 2 * m, RUBY if m % 2 else W.BLUE)
    orb(w, h + u * 184 + s * 112, 17, 8, GOLD, 8); w.part = "grandmother"; coat(w, h, 1.3, 8, W.BLUE, (46, 66, 72, 76, 80, 86, 92, 98), RUBY); g = arm(w, h, s, -1, f, 1.3, (100, -110, 34), (76, -96, 100), W.BLUE); arm(w, h, s, 1, f, 1.3, (100, -120, 30), (50, -150, 96), W.BLUE)
    w.part = "huge key"
    for e in (-1, 1): w.ring(g + UP * 118 + s * 26 * e, f, 25, 14, 13, 11, GOLD)
    w.rod([g - UP * 74, g + UP * 92], 20, 18, 42, GOLD, normal=f)
    for m in range(2): w.plate(g - UP * (40 + 30 * m) - s * 28, f, UP, (40, 15, 18), GOLD)
    w.part = "cat"; h = np.array([-375.0, -250.0, 640.0]); f = W.unit(np.array([0.30, 0.34, 0.89])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); k = 1.45
    for e in (-1, 1):
        w.part = "eye of the cat"; w.ring(h + (f * 47 + s * 20 * e + u * 8) * k, f, 17 * k, 11, 10 * k, 12, GOLD); w.plate(h + (f * 47 + s * 20 * e + u * 8) * k, f, u, (8 * k, 9, 24 * k), RUBY); w.part = "cat"
        for m in range(4): w.plate(h + (s * (30 + 2 * m) * e + u * (38 + 13 * m)) * k, f, s, (12 * k, 20, (40 - 11 * m) * k), JADE)
        for m in (-1, 0, 1): w.plate(h + (f * 44 + s * 52 * e - u * (18 + 9 * m)) * k, f, W.unit(s * e - u * 0.22 * m), (5, 6, 46 * k), W.BLUE)
        w.ring(h + (f * 50 + s * 10 * e - u * 19) * k, f, 9 * k, 14, 9 * k, 8, W.BLUE)
    w.plate(h + (f * 60 - u * 7) * k, f, s, (9 * k, 12, 14 * k), RUBY); orb(w, h, 42 * k, 24, JADE, 10); coat(w, h, k, 7, JADE, (42, 50, 56, 62, 68, 74, 78), RUBY)
    for e in (-1, 1): w.rod([h + (s * 24 * e + f * 56) * k - UP * 130, h + (s * 24 * e + f * 74) * k - UP * 300], 34, 26, 42, W.BLUE, normal=f)
    w.rod([np.array(p, float) for p in ((-500, -540, 600), (-590, -520, 560), (-640, -440, 520), (-620, -350, 500), (-570, -320, 500))], 30, 28, 34, JADE, normal=Z)
    w.part = "family picture"
    for q, p, n in back(905.0, 7, 1.0, 2.0):
        c = p + UP * (60 + 70 * (q % 2)); s = np.cross(UP, n)
        for e in (-1, 1): w.plate(c + s * 74 * e, n, UP, (20, 20, 214), GOLD); w.plate(c + UP * 97 * e, n, s, (20, 20, 128), GOLD)
        orb(w, c + UP * 24 + n * 10, 27, 13, (RUBY, W.BLUE)[q % 2], 8); w.ring(c - UP * 40 + n * 6, UP, 44, 44, 13, 10, (JADE, RUBY)[q % 2])
    w.part = "wallpaper"
    for m in range(9):
        for q, p, n in back(948.0, 30, 0.95, 2.05):
            c = p + UP * (-520 + 104 * m)
            if np.linalg.norm(c) < 1040: w.plate(c, n, UP, (94, 13, 98), JADE if (q + m) % 4 == 0 else W.BLUE if q % 2 else RUBY)
    w.part = "floor of tiles"; ground(w, lambda m, q: (JADE, W.BLUE)[(m + q) % 2])


def build(w):
    clock(w)
    case(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small man in the eleven", "cap of the small man", "lamp of the small man", "oil can", "door of the eleven", "number on the clock", "hand of the clock", "winding hole", "minute mark", "rim of the clock", "face of the clock", "wheel of the clock", "twisted column", "scroll on the top", "ball on the top", "pendulum", "kettle on the pendulum", "nightcap", "grandmother", "huge key", "eye of the cat", "cat", "family picture", "wallpaper", "floor of tiles")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Veins", "cytoplasm": ("Drop", "clumps"), "sky": "Goingover"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Morel", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Harvestman", "Time"), ("Firefly", "Charge"), ("Silkmoth", "Space"))]
HIVES = []
