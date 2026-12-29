"""The big square in front of the town hall, at eleven in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "theirteabreak"
SEED = 5606
NAME = "It Is Their Tea Break"
DESCRIPTION = "They get fifteen minutes. It is in the agreement, and it has been since eighteen seventy one. The core is the urn. On the stroke of eleven they put down what they are holding, and they get down off their stands, and they come across the square rather stiffly for a cup of tea. The General takes four sugars. Justice has pushed her blind fold up on to her forehead, and she has got the biscuits in one side of her scales and the sugar lumps in the other, so that nobody can say it is not fair. The Thinker has been asked if he would like the ginger nut or the shortbread, and it will be a while. Now the pigeons know perfectly well that the stands must not be left empty. So they have gone up. There is a pigeon with one wing out, leading a charge, and there is a pigeon looking a long way out to sea. A man from Leicester has been taking a picture of it. He says it is a very good likeness."
ORIGIN = {
    "maker": "the pigeon who is the General",
    "today": "who is leading a charge",
    "needs": "a very large tea urn with a tap, a lid and two handles, a stone General with a cup, a bronze lady with scales, a stone man with his chin on his hand, a horse of bronze that drinks from a bucket, tall stands with pigeons on them, a man with a camera, cups on a table, a town hall with pillars, lamps and a floor of stones",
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


def urn(w):
    w.part = "tap of the urn"; c = np.array([0.0, -130.0, 0.0]); w.ring(c + Z * 540, Z, 40, 80, 18, 11, W.BLUE); w.rod([c + Z * 585, c + Z * 625, c + Z * 638 - UP * 42, c + Z * 638 - UP * 88], 32, 30, 40, W.BLUE, normal=X); w.plate(c + Z * 612 + UP * 50, Z, UP, (20, 20, 60), RUBY); w.plate(c + Z * 612 + UP * 88, Z, X, (22, 22, 100), RUBY)
    w.part = "dial of the urn"; w.ring(UP * 170 + Z * 492, Z, 88, 34, 22, 20, RUBY); w.ring(UP * 170 + Z * 484, Z, 48, 18, 44, 12, W.BLUE); w.plate(UP * 188 + X * 14 + Z * 512, Z, W.unit(UP + X * 0.8), (12, 10, 74), RUBY)
    w.part = "handle of the urn"
    for e in (-1, 1):
        w.rod(W.resample([np.array([478.0 * e, 190, 0]), np.array([600.0 * e, 220, 0]), np.array([650.0 * e, 110, 0]), np.array([610.0 * e, -10, 0]), np.array([486.0 * e, -10, 0])], 66), 42, 38, 64, RUBY, normal=Z)
    w.part = "lid of the urn"
    for m in range(4):
        w.ring(UP * (472 + 42 * m), UP, (330, 270, 170, 70)[m], 40, 34, (34, 28, 18, 9)[m], (RUBY, GOLD, GOLD, RUBY)[m])
    orb(w, UP * 670, 48, 16, RUBY, 12); w.part = "body of the urn"
    for m in range(16):
        y = -442 + 58 * m; r = math.sqrt(max(0, 494 ** 2 - y * y)) if abs(y) > 260 else 494 * math.cos(math.asin(260 / 494.0)) + (494 - 494 * math.cos(math.asin(260 / 494.0))) * (1 - (y / 260.0) ** 2); r = max(r, math.sqrt(max(0, 484 ** 2 - y * y))); n = 40 if r > 300 else 24
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.sin(a), 0, math.cos(a)]); w.plate(d * r + UP * y, W.unit(d + UP * y / 700.0), UP, (2 * math.pi * r / n - 3, 15, 56), JADE if m in (4, 11) else (RUBY if q % 8 == 0 else GOLD))
    w.part = "foot of the urn"
    for m in range(3):
        w.ring(UP * (-500 - 32 * m), UP, (170, 200, 250)[m], 30, 40, 22, (GOLD, RUBY, W.BLUE)[m])


def pigeon(w, c, f, k, t, pose):
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); w.part = "pigeon"; ax = W.unit(f * 0.55 + UP * 0.8)
    for m in range(4):
        w.ring(c + ax * (24 * m - 30) * k, ax, (24, 36, 36, 27)[m] * k, 23 * k, 15, 11, t)
    h = c + ax * 70 * k + UP * 14 * k; orb(w, h, 22 * k, 10, JADE if t != JADE else RUBY, 9); w.plate(h + f * 30 * k, W.unit(UP + f * 0.2), f, (10 * k, 9, 24 * k), GOLD)
    for e in (-1, 1):
        w.plate(h + s * 19 * k * e + f * 10 * k + UP * 5 * k, W.unit(s * e + f * 0.6), UP, (9 * k, 8, 9 * k), GOLD); w.rod([c - ax * 40 * k + s * 12 * e * k, c - UP * 66 * k + s * 14 * e * k], 9 * k, 9 * k, 30 * k, GOLD, normal=f)
    for m in range(2):
        w.plate(c - ax * (52 + 24 * m) * k - f * 16 * k, W.unit(UP * 0.8 - f * -0.4), W.unit(f * 0.9 + UP * 0.4), (34 * k, 9, 26 * k), W.BLUE)
    for e in (-1, 1):
        up = pose == 1 and e == 1 or pose == 2
        for m in range(3):
            if up: w.plate(c + ax * 18 * k + s * (48 + 30 * m) * e * k + UP * (12 + 22 * m) * k, W.unit(f + UP * 0.3), W.unit(s * e + UP * 0.8), (52 - 10 * m, 10, 36 * k), W.BLUE)
            else: w.plate(c + s * 40 * e * k - ax * (22 * m - 16) * k, s * e, ax, (34 * k, 9, 21 * k), W.BLUE)


def stand(w, x, z, H, f, t, pose, q):
    w.part = "stand for a statue"; b = np.array([x, 0.0, z]); f = W.unit(np.array(f, float)); s = np.cross(UP, f)
    for m in range(int(H / 62)):
        for i in range(4):
            a = i * math.pi / 2; d = f * math.cos(a) + s * math.sin(a); w.plate(b + UP * (GROUND + 40 + 62 * m) + d * 66, d, UP, (118, 18, 58), W.BLUE if m % 3 else JADE)
    top = GROUND + 40 + 62 * int(H / 62) - 20; w.plate(b + UP * top, UP, f, (172, 22, 172), GOLD); w.part = "name on a stand"; w.plate(b + UP * (GROUND + 130) + f * 80, f, UP, (84, 9, 50), RUBY); pigeon(w, b + UP * (top + (134 if pose == 1 else 118)), f, 1.85 if pose == 1 else 1.55, t, pose); w.part = "hat of a pigeon"
    if pose == 1:
        p = b + UP * (top + (134 if pose == 1 else 118)) + W.unit(f * 0.55 + UP * 0.8) * 130 + UP * 62
        for i in (-1, 0, 1): w.plate(p + s * 30 * i + UP * (8 if i == 0 else 0), f, s, (30, 13, 32), RUBY)


def square(w):
    w.part = "stone General"; h = np.array([345.0, -160.0, 640.0]); f, s, u = look(w, h, (-0.44, 0.18, 0.88), 1.2, W.BLUE, RUBY, "smile"); w.part = "moustache of the General"
    for e in (-1, 1):
        w.rod([h + f * 72 - u * 18 + s * 8 * e, h + f * 68 - u * 24 + s * 34 * e, h + f * 56 - u * 8 + s * 58 * e], 15, 13, 28, RUBY, normal=f)
    w.part = "hat of the General"
    for i in range(-3, 4):
        for e in (-1, 1):
            w.plate(h + u * (74 + 8 * (3 - abs(i))) + s * 34 * i + f * 24 * e - f * 6, W.unit(f * e + u * 0.3), u, (33, 13, 66 - 9 * abs(i)), W.BLUE if i % 2 else JADE)
    w.part = "stone General"; coat(w, h, 1.2, 9, W.BLUE, (50, 80, 88, 92, 90, 94, 94, 92, 90), GOLD); w.part = "medal"
    fl = W.unit(np.array([f[0], 0, f[2]]))
    for i in range(3):
        a = 0.28 + 0.22 * i; o = fl * math.cos(a) + s * math.sin(a); w.plate(h - UP * 158 + o * 124, o, UP, (22, 10, 40), RUBY); w.ring(h - UP * 192 + o * 126, o, 13, 12, 11, 7, GOLD)
    w.part = "stone General"; arm(w, h, s, 1, f, 1.2, (118, -120, 10), (90, -210, 50), W.BLUE); g = arm(w, h, s, -1, f, 1.2, (108, -100, 40), (34, -78, 112), W.BLUE); w.part = "cup of tea"; w.ring(g + UP * 30, UP, 28, 38, 11, 10, GOLD); w.ring(g + UP * 8, UP, 40, 11, 18, 11, RUBY)
    w.part = "bronze lady"; h = np.array([-345.0, -140.0, 630.0]); f, s, u = look(w, h, (0.44, 0.16, 0.88), 1.15, JADE, RUBY); w.part = "blind fold"; w.ring(h + u * 46 - f * 6, W.unit(u - f * 0.25), 58, 24, 14, 15, W.BLUE); w.part = "bronze lady"; w.ring(h + u * 66 - f * 20, u, 40, 26, 16, 11, JADE); orb(w, h + u * 30 - f * 74, 30, 9, JADE, 11); coat(w, h, 1.15, 9, JADE, (46, 64, 66, 62, 70, 80, 88, 94, 98), GOLD); w.part = "drape"
    for m in range(6):
        w.plate(h - UP * (86 + 30 * m) + f * (84 + 1 * m) + s * (56 - 22 * m), f, W.unit(s + UP * 1.2), (30, 13, 44), W.BLUE)
    w.part = "bronze lady"; g = arm(w, h, s, 1, f, 1.15, (112, -60, 20), (140, 24, 60), JADE); arm(w, h, s, -1, f, 1.15, (108, -120, 0), (90, -200, 40), JADE); w.part = "scales"; w.rod([g, g + UP * 40], 13, 13, 40, GOLD, normal=f); w.rod([g + UP * 48 - s * 84, g + UP * 48 + s * 84], 14, 14, 80, GOLD, normal=f)
    for e in (-1, 1):
        p = g + UP * 48 + s * 80 * e
        for q in (-1, 1):
            w.rod([p, p - UP * 66 + s * 26 * q], 6, 6, 66, GOLD, normal=f)
        w.ring(p - UP * 76, UP, 38, 12, 34, 11, GOLD)
        for q in range(4):
            a = 1.57 * q; w.plate(p - UP * (56 - 5 * q) + (s * math.cos(a) + f * math.sin(a)) * 17, UP, s, (22, 14 if e > 0 else 20, 22), RUBY if e > 0 else W.BLUE)
    w.part = "stone Thinker"; c = np.array([-740.0, -330.0, 330.0]); f = W.unit(np.array([0.62, 0.0, 0.78])); s = np.cross(UP, f); h = c + UP * 200 + f * 60; f2, s2, u2 = look(w, h, tuple(W.unit(f - UP * 0.15)), 1.1, W.BLUE, RUBY, "flat")
    for m in range(4):
        w.ring(c + UP * (22 + 40 * m) + f * 10 * m, W.unit(UP + f * 0.25), (74, 78, 78, 62)[m], 38, 18, 14, W.BLUE)
    for e in (-1, 1):
        w.rod([c + s * 42 * e - UP * 6 + f * 40, c + s * 48 * e + f * 140 + UP * 14, c + s * 48 * e + f * 146 - UP * 100, c + s * 48 * e + f * 140 - UP * 210], 42, 40, 70, W.BLUE, normal=s)
    w.rod([c + UP * 130 + s * 84, c + s * 66 + f * 130 + UP * 58, h - UP * 62 + f * 40], 28, 26, 62, W.BLUE, normal=s); w.rod([c + UP * 130 - s * 84, c - s * 72 + f * 110 + UP * 50], 28, 26, 62, W.BLUE, normal=s); w.part = "block to sit on"
    for m in range(3):
        for i in range(4):
            a = i * math.pi / 2; d = f * math.cos(a) + s * math.sin(a); w.plate(c - UP * (54 + 74 * m) + d * 84, d, UP, (156, 18, 70), JADE if m % 2 else GOLD)
    w.part = "horse of bronze"; c = np.array([760.0, -330.0, 210.0]); d = W.unit(np.array([-0.45, 0.0, 0.89])); s = np.cross(UP, d)
    for m in range(6):
        w.ring(c - d * (62 * m - 90), d, (82, 92, 90, 88, 92, 74)[m], 59, 18, 15, JADE)
    for m in range(4):
        w.ring(c + d * (150 + 44 * m) + UP * (54 - 34 * m), W.unit(d - UP * 0.6), (60, 50, 44, 42)[m], 48, 17, 12, JADE)
    p = c + d * 330 - UP * 92; w.ring(p, W.unit(d * 0.5 - UP), 40, 50, 16, 11, JADE); w.ring(p + d * 16 - UP * 46, W.unit(d * 0.4 - UP), 32, 44, 16, 10, JADE)
    for e in (-1, 1):
        w.plate(p + s * 24 * e + UP * 52 - d * 14, d, UP, (18, 13, 44), JADE); w.plate(p + s * 41 * e + d * 10, s * e, UP, (14, 9, 14), GOLD)
        for q in (150, -200):
            b = c + d * q * 0.62 + s * 50 * e; w.rod([b - UP * 80, b - UP * 160, np.array([b[0], GROUND + 24, b[2]])], 30, 28, 76, JADE, normal=d)
    for m in range(5):
        w.plate(c + d * (120 + 42 * m) + UP * (126 - 30 * m), W.unit(UP + d * 0.7), d, (18, 28, 40), RUBY); w.plate(c - d * (290 + 6 * m) + UP * (50 - 44 * m), -d, UP, (36 - 3 * m, 15, 42), RUBY)
    w.part = "bucket of the horse"
    for m in range(2):
        w.ring(np.array([p[0], GROUND + 34 + 44 * m, p[2]]) + d * 26, UP, 50 + 7 * m, 41, 13, 14, GOLD if m else RUBY)
    stand(w, -10.0, 655.0, 62 * 4 + 10, (0.0, 0, 1.0), RUBY, 1, 0)
    for q, (x, z, H, f, t, pose) in enumerate(((830.0, -190.0, 520, (-0.6, 0, 0.8), RUBY, 0), (680.0, -560.0, 640, (-0.4, 0, 0.9), GOLD, 2), (-840.0, -120.0, 540, (0.6, 0, 0.8), GOLD, 2), (-700.0, -520.0, 660, (0.4, 0, 0.9), RUBY, 0))):
        stand(w, x, z, H, f, t, pose, q)
    w.part = "man with a camera"; h = np.array([-215.0, -430.0, 850.0]); f, s, u = look(w, h, (0.75, 0.10, -0.20), 0.8, GOLD, JADE); w.ring(h + u * 28, u, 44, 22, 13, 12, RUBY); w.plate(h + u * 26 + f * 52, u, s, (46, 9, 36), RUBY); coat(w, h, 0.8, 3, RUBY, (38, 56, 60), W.BLUE); w.part = "camera"; c = h + f * 88 - u * 8; w.plate(c, f, s, (38, 26, 58), JADE); w.ring(c + f * 24, f, 15, 24, 10, 9, W.BLUE)
    w.part = "town hall"
    for i in range(-4, 5):
        for m in range(8):
            p = np.array([132.0 * i, GROUND + 120 + 96 * m, -780.0]); 
            if np.linalg.norm(p) < 1035: w.ring(p, UP, 34, 92, 16, 9, W.BLUE if i % 2 else GOLD)
    for m in range(5):
        for i in range(-5 + m, 6 - m):
            p = np.array([112.0 * i, GROUND + 890 + 62 * m, -770.0])
            if np.linalg.norm(p) < 1035: w.plate(p, Z, X, (58, 20, 108), JADE if (i + m) % 2 else RUBY)
    w.part = "floor of stones"
    for m in range(10):
        R = 60 + 104.0 * m; n2 = max(6, int(2 * math.pi * R / 108))
        for q in range(n2):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n2; p = np.array([R * math.cos(a), GROUND - 6, R * math.sin(a)])
            if np.linalg.norm(p) < 1048 and p[2] < 880:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (98, 14, 2 * math.pi * R / n2 - 6), (JADE if q % 2 else W.BLUE) if m % 3 else GOLD)


def build(w):
    urn(w)
    square(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "tap of the urn", "dial of the urn", "handle of the urn", "lid of the urn", "body of the urn", "foot of the urn", "stone General", "moustache of the General", "hat of the General", "medal", "cup of tea", "bronze lady", "blind fold", "drape", "scales", "stone Thinker", "block to sit on", "horse of bronze", "bucket of the horse", "stand for a statue", "name on a stand", "pigeon", "hat of a pigeon", "man with a camera", "camera", "town hall", "floor of stones")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Chimneytops", "cytoplasm": ("Feather", "whorl"), "sky": "Vigil"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
