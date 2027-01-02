"""A front room on the sea bed, with everything out of the cupboards."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "everywherebutup"
SEED = 5672
NAME = "She Has Looked Everywhere but Up"
DESCRIPTION = "The core is the head of an octopus who has lost her glasses. She has got eight arms, and it still takes all morning. She has been through the boots and the teapots and down the back of the anchor. She has looked in the chest twice, and there was only gold in it. She has had the lodger out of his shell and she has shaken it. She has asked the crab if he has seen them, and he has said that it depends what is meant by seen. The flatfish has tried to help. He has both of his eyes on the top of his head, so he spotted them at once, and he keeps on pointing up, and she has told him that this is no time for games. She will sit down in a minute, to think, and she will put her hand to her forehead."
ORIGIN = {
    "maker": "an octopus who has lost her glasses",
    "today": "with her glasses on the top of it",
    "needs": "an octopus with screwed up eyes and a pair of glasses pushed up on her forehead, eight arms with suckers holding a boot, a teapot, a key, a lamp and a spoon, a crab with a claw over his mouth, a flatfish pointing up, an open chest with coins, an anchor, kelp, shells and the sand",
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


def octopus(w):
    w.part = "glasses on her forehead"
    for e in (-1, 1): d = F(0.29 * e, 0.60); [w.ring(d * (536 + 5 * m), d, 104 - 30 * m, 30 - 14 * m, 24, 24 - 4 * m, (GOLD, W.BLUE)[m]) for m in range(2)]; [w.plate(d * 536 + W.unit(X + UP * 0.5) * (18 * v) - UP * 10 * v, d, W.unit(UP + X * 0.8), (10, 9, 58), W.BLUE) for v in (-1, 1)]
    w.rod([F(-0.09, 0.64) * 548, F(0, 0.67) * 550, F(0.09, 0.64) * 548], 25, 25, 34, GOLD, normal=Z); [w.rod([F(0.50 * e, 0.60) * 536, F(0.66 * e, 0.52) * 532, F(0.76 * e, 0.40) * 528], 20, 20, 44, GOLD, normal=Z) for e in (-1, 1)]
    w.part = "screwed up eye"
    for e in (-1, 1): [w.plate(F(0.30 * e + 0.17 * v, 0.02 + 0.085 * (1 - v * v) * k) * 516, F(0.30 * e, 0.02), W.unit(X - UP * 0.6 * v * k), (26, 20, 28), W.BLUE) for k in (-1, 1) for v in np.linspace(-1, 1, 7)]; w.ring(F(0.30 * e, 0.02) * 512, F(0.30 * e, 0.02), 17, 20, 18, 9, GOLD); w.part = "frown"; lay(w, [(0.12 * e, 0.14), (0.24 * e, 0.24), (0.42 * e, 0.24)], 24, JADE, 516); w.part = "screwed up eye"
    w.part = "mouth of the octopus"; d = F(0.02, -0.36); w.ring(d * 516, d, 40, 24, 24, 14, JADE); w.part = "spot on the octopus"; [disc(w, x, y, ((R, 16, GOLD),), 508) for x, y, R in ((0.62, -0.12, 34), (-0.64, -0.16, 30), (0.5, -0.46, 26), (-0.46, -0.48, 34), (-0.30, -0.70, 24), (0.28, -0.70, 30), (0.0, 0.32, 22))]
    w.part = "octopus"; shell(w, lambda d: RUBY if d[1] > -0.82 else JADE, 25, 482.0, 60)
    HOLD = []; BZ = [([(330, -430), (560, -520), (770, -400), (800, -160), (690, 40), (740, 230)], 150, "boot"), ([(-330, -430), (-560, -520), (-770, -400), (-800, -160), (-690, 40), (-740, 230)], 150, "teapot"), ([(410, -300), (640, -330), (650, -100), (560, 120), (610, 330), (560, 520)], -160, "key"), ([(-410, -300), (-640, -330), (-650, -100), (-560, 120), (-610, 330), (-560, 520)], -160, "lamp")]
    for P2, z, what in BZ:
        z = z + 60
        P = [np.array([x, y, z + 30.0 * math.sin(i)]) for i, (x, y) in enumerate(P2)]; Q = []
        for i in range(5):
            p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(5, i + 2)]
            for q in range(6): t = q / 6; Q.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        for i, p in enumerate(Q): d = W.unit(Q[min(i + 1, 29)] - Q[max(i - 1, 0)]); R = 82 - 1.7 * i; w.part = "arm of the octopus"; w.ring(p, d, R, 42, 17, max(8, int(R / 4.4)), RUBY if i % 4 else JADE); w.part = "sucker"; (w.ring(p + Z * (R + 12), Z, 10 + (30 - i) * 0.2, 10, 9, 7, GOLD) if i % 2 else None)
        HOLD.append((Q[-1], what))
    for e in (-1, 1): P = [np.array([e * (120 + 40 * i), GROUND + 34, 520.0 + 62 * i]) if i < 5 else np.array([e * (300 - 40 * (i - 5)), GROUND + 34, 850.0 + 14 * (i - 5)]) for i in range(8)]; w.part = "arm of the octopus"; [w.ring(p, W.unit(P[min(i + 1, 7)] - P[max(i - 1, 0)]), 46 - 3.4 * i, 48, 16, 12, RUBY if i % 3 else JADE) for i, p in enumerate(P)]
    for c, what in HOLD:
        w.part = "thing she has looked in"; c = c + UP * 46 + Z * 10
        if what == "boot": [w.ring(c + UP * (20 + 50 * m), UP, 56 + 5 * m, 48, 20, 16, GOLD if m == 2 else JADE) for m in range(3)]; [w.ring(c - UP * 20 + X * (50 + 50 * m), X, 50 - 7 * m, 46, 20, 14 - 2 * m, JADE) for m in range(3)]
        if what == "teapot": [w.ring(c + UP * (32 * m), UP, (56, 78, 82, 62, 30)[m], 31, 18 if m < 4 else 34, (15, 21, 22, 17, 9)[m], W.BLUE if m % 2 else GOLD) for m in range(5)]; w.rod([c + X * 88 + UP * 34, c + X * 138 + UP * 62, c + X * 160 + UP * 112], 28, 28, 36, GOLD, normal=Z)
        if what == "key": w.ring(c + UP * 160, Z, 54, 22, 24, 17, GOLD); w.rod([c - UP * 50, c + UP * 104], 25, 20, 50, GOLD, normal=Z); [w.plate(c + X * 38 + UP * (-32 + 42 * i), Z, X, (25, 20, 50), GOLD) for i in (0, 1)]
        if what == "lamp": [w.ring(c + UP * (8 + 46 * m), UP, (60, 48, 48, 60)[m], 44, 15, (17, 14, 14, 17)[m], GOLD if m in (0, 3) else W.BLUE) for m in range(4)]; w.ring(c + UP * 206, Z, 36, 15, 14, 14, GOLD)

def helpers(w):
    h = np.array([362.0, -250.0, 670.0]); f = W.unit(np.array([-0.36, 0.2, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the crab"
    for e in (-1, 1): tip = h + s * 58 * e + UP * 126; w.ring(tip + f * 38, f, 27, 17, 18, 12, W.BLUE); w.plate(tip + f * 50 - s * 8, f, UP, (15, 13, 20), RUBY); w.part = "stalk of the crab"; orb(w, tip, 36, 18, GOLD, 12); w.rod([h + s * 46 * e + UP * 56, tip - UP * 36], 21, 21, 26, GOLD, normal=f); w.part = "eye of the crab"
    w.part = "crab"; [w.plate(h + s * 138 * math.sin(b) * math.cos(a) + u * 92 * math.sin(b) * math.sin(a) + f * 92 * math.cos(b), W.unit(s * math.sin(b) * math.cos(a) / 138 + u * math.sin(b) * math.sin(a) / 92 + f * math.cos(b) / 92), W.unit(-s * 138 * math.sin(a) + u * 92 * math.cos(a)), (40, 22, max(18, 2 * math.pi * math.sin(b) * math.hypot(138 * math.sin(a), 92 * math.cos(a)) / n_ * 0.93)), GOLD if j != 2 else JADE) for j, (b, n_) in enumerate(((0.25, 7), (0.60, 14), (0.95, 20), (1.28, 24), (1.6, 26), (1.95, 24))) for a in 2 * math.pi * np.arange(n_) / n_]
    w.part = "claw of the crab"; c = h + f * 150 - u * 14 + s * 10; w.rod([h - s * 134 - u * 10 + f * 30, h - s * 144 - u * 40 + f * 110, c - s * 66 - u * 16], 28, 28, 36, GOLD, normal=u); [w.plate(c - s * (44 - 26 * i) + u * v * (19 + 10 * math.sin(i * 1.1)), W.unit(f), W.unit(s - u * v * (0.5 - 0.4 * i)), (25 - 4 * i, 25, 28), GOLD) for i in range(4) for v in (-1, 1)]; a = h + s * 188 + u * 96 + f * 10; w.rod([h + s * 134 + f * 10, h + s * 190 + f * 10, a], 28, 28, 36, GOLD, normal=f); [w.plate(a + u * (26 + 26 * i) + s * v * (19 + 10 * math.sin(i * 1.1)), f, W.unit(u - s * v * (0.5 - 0.4 * i)), (25 - 4 * i, 25, 28), GOLD) for i in range(4) for v in (-1, 1)]; w.part = "leg of the crab"; [w.rod([h + s * e * (100 - 16 * i) - u * 74 + f * (50 - 60 * i), h + s * e * (166 - 16 * i) - u * 84 + f * (50 - 60 * i), h + s * e * (180 - 16 * i) - UP * 226 + f * (50 - 60 * i)], 20, 20, 44, GOLD, normal=f) for e in (-1, 1) for i in range(3)]
    b = np.array([-372.0, -240.0, 680.0]); n = W.unit(np.array([0.32, 0.26, 0.91])); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.part = "eye of the flatfish"; [(w.ring(b + n * 26 + s * x + u * y, n, 25, 20, 17, 12, W.BLUE), w.plate(b + n * 38 + s * x + u * (y + 8), n, u, (14, 13, 16), RUBY)) for x, y in ((-18, 112), (44, 96))]; w.part = "mouth of the flatfish"; [w.plate(b + n * 24 + s * (12 + 13 * q) + u * (48 - 2 * q * q), n, s, (10, 14, 14), RUBY) for q in range(-2, 3)]
    w.part = "spot of the flatfish"; [w.ring(b + n * 22 + s * x + u * y, n, R, 12, 11, int(R / 3), RUBY) for x, y, R in ((-60, 10, 20), (30, -30, 24), (-20, -90, 18), (80, 20, 16), (54, -96, 15))]; w.part = "flatfish"; [w.plate(b + s * 34 * i + u * 38 * j, n, u, (32, 26, 36), JADE if (i * i + j * j) % 5 else W.BLUE) for i in range(-4, 5) for j in range(-5, 5) if (34 * i / 142) ** 2 + (38 * j / 190) ** 2 < 1]
    w.part = "fin of the flatfish"; [w.plate(b + s * 162 * math.cos(a) + u * 212 * math.sin(a), n, W.unit(s * math.cos(a) * 1.2 + u * math.sin(a)), (22, 11, 44), GOLD if q % 2 else JADE) for q, a in enumerate(np.linspace(-0.9, math.pi + 0.9, 28)) if abs(a - math.pi / 2) > 0.35]; [w.plate(b - u * (226 + 32 * i) + s * 26 * v * (1 + i * 0.7), n, W.unit(u + s * 0.4 * v), (26, 12, 34), GOLD) for i in range(3) for v in (-1, 0, 1)]
    w.part = "fin that points up"; a = b + s * 150 + n * 24; w.rod([a - u * 10, a + s * 34 + u * 70, a + s * 24 + UP * 176], 32, 20, 40, GOLD, normal=n); w.plate(a + s * 24 + UP * 206, n, UP, (17, 17, 50), GOLD); [w.plate(a + s * (24 + 34 * v) + UP * 252, n, W.unit(UP + s * 0.8 * v), (9, 9, 30), W.BLUE) for v in (-1, 0, 1)]


def sea(w):
    c = np.array([0.0, -540.0, 830.0]); r = np.random.default_rng(5); w.part = "coin"; [w.ring(c + np.array([r.uniform(-74, 74), 44 + r.uniform(0, 34), r.uniform(-24, 34)]), W.unit(np.array([r.uniform(-0.5, 0.5), 1, r.uniform(0, 0.9)])), 12, 7, 11, 7, GOLD) for _ in range(26)]; w.part = "chest"; [w.plate(c + np.array([44.0 * i, -14.0 + 36 * j, 52.0]), Z, X, (33, 15, 41), RUBY if i % 2 else JADE) for i in range(-2, 3) for j in (0, 1)]; [w.plate(c + np.array([44.0 * i, 78.0 + 27 * j - 0.0, -46.0 - 14 * j]), W.unit(Z + UP * 0.5), X, (27, 13, 41), JADE if i % 2 else RUBY) for i in range(-2, 3) for j in (0, 1, 2)]
    for e in (-1, 1): c = np.array([e * 560.0, -440.0, 380.0]); w.part = "anchor" if e < 0 else "boot on the sand"; ((w.rod([c + UP * 210, c - UP * 90], 28, 28, 50, GOLD, normal=Z), w.ring(c + UP * 238, Z, 26, 17, 15, 11, GOLD), w.rod([c + UP * 156 - X * 74, c + UP * 156 + X * 74], 24, 24, 46, GOLD, normal=Z), w.rod([c - X * 122 - UP * 16, c - X * 76 - UP * 76, c - UP * 98, c + X * 76 - UP * 76, c + X * 122 - UP * 16], 28, 28, 40, GOLD, normal=Z)) if e < 0 else ([w.ring(c + UP * (-100 + 38 * m), UP, 46 + 4 * m, 36, 19, 14, W.BLUE if m == 4 else JADE) for m in range(5)], [w.ring(c + np.array([-54.0 - 40 * m, -112.0, 10.0]), X, 42 - 6 * m, 38, 19, 13 - 2 * m, JADE) for m in range(3)]))
    w.part = "kelp"
    for q, p, n in back(880.0, 24, 0.94, 2.06):
        for v in (0, 1): b = p + np.cross(UP, n) * (-40 + 80 * v) - n * 50 * v; H = int(5 + (q * 5 + v * 3) % 5); [w.plate(b + UP * (GROUND + 50 + 92 * j) + np.cross(UP, n) * 26 * math.sin(j * 0.9 + q), W.unit(n + np.cross(UP, n) * 0.5 * math.sin(j + q)), W.unit(UP + np.cross(UP, n) * 0.28 * math.cos(j * 0.9 + q)), (46 - 3 * j, 12, 88), (JADE, W.BLUE, JADE, GOLD)[(q + v) % 4]) for j in range(H) if np.linalg.norm(b + UP * (GROUND + 50 + 92 * j)) < 1000]
    w.part = "sand"; ground(w, lambda m, q: W.BLUE if (q + m) % 2 else JADE if q % 2 else GOLD)


def build(w):
    octopus(w)
    helpers(w)
    sea(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "glasses on her forehead", "screwed up eye", "frown", "mouth of the octopus", "spot on the octopus", "octopus", "eye of the crab", "stalk of the crab", "claw of the crab", "crab", "leg of the crab", "eye of the flatfish", "mouth of the flatfish", "spot of the flatfish", "flatfish", "fin that points up", "fin of the flatfish", "thing she has looked in", "sucker", "arm of the octopus", "coin", "chest", "anchor", "boot on the sand", "kelp", "sand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scallops", "membrane": "Starfish", "cytoplasm": ("Onlyatlowtide", "rays"), "sky": "Straightthrough"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Pike", "element": "Time", "count": 4},
    {"species": "Pelican", "element": "Charge", "count": 3},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
