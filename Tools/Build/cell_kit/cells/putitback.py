"""A harbour inside a mountain, on the day after the sea left, and every day since."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "putitback"
SEED = 5707
NAME = "They Were Going to Put It Back"
DESCRIPTION = "The core is the plug. Somebody pulled it. It was only to see. It took the sea about a week to go down the hole, and it made a noise at the end that people still talk about, and there were nine ships in here at the time. They have put the plug back in, and it fits very nicely, and that is no help to anyone now. So they stay. They have got used to the lean. The captains go across and have supper with each other, with a ladder. There are potatoes on the quarter deck and beans up the mast. Every morning somebody goes to the front with a telescope and has a look at where it was. The ships are tied up very carefully, with two ropes each, to the stones in the roof. It is for when it comes back. You would feel silly."
ORIGIN = {
    "maker": "the plug",
    "today": "that somebody pulled out to see",
    "needs": "a great round plug with a ring on the top and a chain going up, tall wooden ships leaning over on a dry floor with ribs and planks and gun ports, masts with yards and furled sails, ropes tied up to long stones in the roof, potato plants in rows on the decks, washing, ladders from one ship to the next, lines on the wall where the sea was, anchors, a captain with a telescope seen from behind, shells and a starfish",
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


def walker(w, c, f, k, t, t2, hat, arms=(-20, -20), name="walker"):
    """Somebody small, from the feet up: c between the feet, f the way they face."""
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def plug(w):
    w.part = "band of the plug"
    for y, t in ((0.46, RUBY), (0.0, RUBY), (-0.46, RUBY)): R = 512 * math.sqrt(1 - y * y); [w.plate(np.array([math.sin(a) * R, y * 512, math.cos(a) * R]), np.array([math.sin(a), y, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]), (44, 22, 2 * math.pi * R / 40 - 5), t) for a in 2 * math.pi * np.arange(40) / 40]; [w.ring(np.array([math.sin(a) * (R + 18), y * 520, math.cos(a) * (R + 18)]), np.array([math.sin(a), y, math.cos(a)]), 8, 12, 14, 6, GOLD) for a in 2 * math.pi * np.arange(14) / 14]
    w.part = "plug"; shell(w, lambda d: JADE if d[1] > -0.46 else W.BLUE, 25, 482.0, 60); w.part = "ring of the plug"; w.ring(UP * 590 + Z * 0, Z, 78, 34, 30, 20, GOLD); w.part = "chain"; [w.ring(np.array([10.0 * m, 690.0 + 66 * m, -8.0 * m]), X if m % 2 else Z, 38, 25, 20, 12, GOLD) for m in range(5)]; w.part = "rim of the hole"; [w.ring(np.array([0.0, GROUND + 10, 0.0]), UP, R, 30, 36, int(R / 12), W.BLUE if R < 400 else GOLD) for R in (340, 390)]


def ship(w, c, h, k, lean, t, t2, i):
    h = W.unit(np.array([h[0], 0, h[2]])); s0 = np.cross(UP, h); u = W.unit(UP * math.cos(lean) + s0 * math.sin(lean)); s = np.cross(u, h); L = 150.0 * k; w.part = "ship"; N = 9
    for m in range(N):
        x = -1 + 2 * (m + 0.5) / N; W_ = 74 * k * math.sqrt(max(0.05, 1 - (0.92 * x) ** 2)) * (1.0 if x < 0 else 0.92); D = 66 * k; sheer = 26 * k * x * x
        for q, a in enumerate(np.linspace(-1.42, 1.42, 9)):
            if (i * 7 + m * 3 + q * 5) % 13 == 0: continue
            n = s * math.sin(a) - u * math.cos(a); p = c + h * L * x * 1.15 + s * math.sin(a) * W_ + u * (sheer - math.cos(a) * D); w.plate(p, n, h, (0.36 * (W_ + D) / 2 + 2, 13, 2 * L * 1.15 / N - 4), t2 if q in (1, 7) else W.BLUE if q == 4 else t)
        if abs(x) < 0.8: w.part = "deck"; w.plate(c + h * L * x * 1.15 + u * (sheer - 6), u, s, (2 * L * 1.15 / N - 5, 11, 1.6 * W_), GOLD if t != GOLD else W.BLUE); w.part = "potato plant"; [w.rod([c + h * L * x * 1.15 + s * v * W_ * 0.4 + u * sheer, c + h * L * x * 1.15 + s * v * W_ * 0.4 + u * (sheer + 24) + s * 9 * z], 13, 9, 22, JADE, normal=h) for v in (-1, 1) for z in (-1, 1)]; w.part = "ship"
    w.part = "bowsprit"; w.rod([c + h * L * 1.15 + u * 26 * k, c + h * L * 1.65 + u * 56 * k], 16, 16, 40, GOLD, normal=s); w.part = "mast"
    for x, H in ((-0.55, 1.7), (0.05, 2.1), (0.62, 1.6)):
        b = c + h * L * x * 1.1; top = b + u * H * 135 * k
        if np.linalg.norm(top) > 1085: top = b + u * 0.72 * H * 135 * k
        if np.linalg.norm(top) > 1085: continue
        w.part = "mast"; w.rod([b, top], 19, 19, 62, GOLD if t != GOLD else RUBY, normal=h); w.part = "furled sail"; [w.rod([b + (top - b) * z - s * 74 * k * (1.1 - 0.5 * z), b + (top - b) * z + s * 74 * k * (1.1 - 0.5 * z)], 24, 24, 42, W.BLUE, normal=u) for z in (0.50, 0.80)]


def fleet(w):
    S = [(1.02, 740.0, 0.4, 1.10, 0.26), (-1.02, 750.0, -0.5, 1.10, -0.30), (1.62, 760.0, 1.5, 1.05, -0.24), (-1.66, 760.0, -1.3, 1.0, 0.26), (2.3, 750.0, 2.4, 1.0, 0.22), (-2.35, 750.0, -2.0, 1.05, -0.2)]
    for i, (a, R, hd, k, lean) in enumerate(S):
        c = np.array([math.sin(a) * R, GROUND + 100 * k, math.cos(a) * R]); h = np.array([math.sin(hd), 0, math.cos(hd)]); ship(w, c, h, k, lean, (RUBY, GOLD, JADE)[i % 3], (GOLD, RUBY, RUBY)[i % 3], i); w.part = "rope to the roof"; [w.rod([c + h * 150 * k * v + UP * 40, c * np.array([1.02, 0, 1.02]) + h * 70 * v + UP * 560], 10, 10, 66, W.BLUE, normal=Z) for v in (-1, 1) if np.linalg.norm(c * np.array([1.02, 0, 1.02]) + h * 70 * v + UP * 560) < 1080]
    w.part = "ladder between ships"
    for i, j in ((0, 2), (1, 3), (2, 4), (3, 5)):
        A, B = [np.array([math.sin(S[q][0]) * S[q][1], GROUND + 150, math.cos(S[q][0]) * S[q][1]]) for q in (i, j)]; d = W.unit(B - A); L = np.linalg.norm(B - A); A, B = A + d * 110, B - d * 110; s = np.cross(UP, d); [w.rod([A + s * 22 * v, B + s * 22 * v], 11, 11, 44, GOLD, normal=UP) for v in (-1, 1)]; [w.plate(A + (B - A) * t, UP, s, (10, 11, 32), GOLD) for t in np.linspace(0.05, 0.95, max(2, int(L / 34)))]


def shore(w):
    walker(w, np.array([-250.0, GROUND + 18, 730.0]), np.array([0.3, 0, -0.95]), 1.5, JADE, W.BLUE, RUBY, (70, 70), "captain"); w.part = "telescope"; o = np.array([-250.0, GROUND + 335, 690.0]); d = W.unit(np.array([0.3, 0.04, -0.95])); [w.ring(o + d * 40 * m, d, 26 - 4 * m, 37, 13, 9, GOLD if m % 2 else RUBY) for m in range(4)]
    w.part = "anchor"; c = np.array([330.0, GROUND + 26, 740.0]); d = W.unit(np.array([0.35, 0.25, -0.9])); s = W.unit(np.cross(UP, d)); w.rod([c, c + d * 210], 30, 30, 50, RUBY, normal=UP); w.rod([c + d * 170 - s * 70, c + d * 170 + s * 70], 24, 24, 42, GOLD, normal=UP); w.ring(c + d * 236, s, 24, 13, 14, 10, GOLD); w.rod([c + s * 128 + d * 84, c + s * 100 + d * 20, c + s * 40 - d * 14], 30, 28, 42, RUBY, normal=UP); w.rod([c - s * 128 + d * 84, c - s * 100 + d * 20, c - s * 40 - d * 14], 30, 28, 42, RUBY, normal=UP)
    w.part = "starfish"; c = np.array([20.0, GROUND + 30, 820.0]); [w.rod([c + np.array([math.sin(a), 0, math.cos(a)]) * 22, c + np.array([math.sin(a + 0.2), 0.1, math.cos(a + 0.2)]) * 92], 30, 16, 34, GOLD, normal=UP) for a in 2 * math.pi * np.arange(5) / 5]; w.part = "shell on the floor"; [w.ring(np.array([x, GROUND + 24 + 14 * m, z]), UP, 24 - 7 * m, 13, 12, 8 - 2 * m, W.BLUE) for x, z in ((-90.0, 720.0), (160.0, 700.0), (-420.0, 560.0), (440.0, 560.0)) for m in range(3)]
    w.part = "line where the sea was"
    for q, p, n in back(1000.0, 46, 0.58, 2.42):
        for j in range(12):
            y = -520 + 92 * j; c = p * min(1.0, math.sqrt(max(1.0, 1085 ** 2 - y * y)) / 1000) + UP * y
            if y > 720: continue
            line = j in (5, 7, 8); w.part = "line where the sea was" if line else "rock of the harbour"; w.plate(c * (0.985 if line else 1.0), W.unit(n + np.cross(UP, n) * 0.2 * math.sin(q * 1.7 + j) + UP * 0.12 * math.cos(q + j)), np.cross(UP, n), (44 if line else 86, 26, 2 * math.pi * 1000 / 46 * (1 if line else 0.9) - 4), GOLD if line else JADE if j < 5 else RUBY if (q // 3 + j) % 2 else W.BLUE)
    w.part = "stone in the roof"
    for i, p in enumerate(W.fibonacci(130)):
        if p[1] < 0.55 or p[1] > 0.93: continue
        c = p * 1050; L = 3 + i % 3; [w.ring(c - UP * (6 + 48 * m), UP, 50 - 10 * m, 45, 22, max(5, 10 - 2 * m), (RUBY, W.BLUE, JADE)[i % 3]) for m in range(L)]
    w.part = "dry floor of the sea"; ground(w, lambda m, q: GOLD if (q * 2 + m) % 3 == 0 else RUBY if (q + m) % 5 == 0 else W.BLUE)


def build(w):
    plug(w)
    shore(w)
    fleet(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "band of the plug", "plug", "ring of the plug", "chain", "rim of the hole", "telescope", "head of a captain", "hat of a captain", "captain", "leg of a captain", "arm of a captain", "anchor", "starfish", "shell on the floor", "mast", "furled sail", "bowsprit", "potato plant", "deck", "ship", "ladder between ships", "rope to the roof", "stone in the roof", "line where the sea was", "rock of the harbour", "dry floor of the sea")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Oceanliner", "cytoplasm": ("Whelk", "layers"), "sky": "Shafts"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
