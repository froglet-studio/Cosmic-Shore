"""Hopkinson's Famous Faces in Wax, at two minutes past closing time."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onehassneezed"
SEED = 5609
NAME = "One of Them Has Just Sneezed"
DESCRIPTION = "Mr Dobbs counts them every night before he puts the lights out. The core is the spare wax. It is what was left over when they had finished, and somebody puts a new nose on it now and then to keep their hand in. There are eleven. There is the king, and there is the Viking, and there is the lady with the snake, and the first man on the moon, and so on down to the baker, who won a competition. Tonight he has got to twelve. So he has gone back to the door and begun again. The twelfth is between the king and the Viking. He is in a striped jersey and he has got a small black mask, and he is holding a feather duster up in the air like a torch, and there is a card round his neck in pencil that says that he is Lord Nelson. He is really very good. He has not breathed out since ten to. Mr Dobbs has got his lamp right up to his face now, and it is the duster that has done it."
ORIGIN = {
    "maker": "the twelfth figure",
    "today": "who has not breathed out since ten to",
    "needs": "a great ball of wax with drips and a nose on it, a burglar in a striped jersey with a duster and a card round his neck, a guard with a cap and a lamp, a king with a crown, a Viking with horns, a lady with a tall hat and a snake, a man in a space suit, a baker, round stands, ropes on posts, a sack, a door with a sign, lamps and a floor of squares",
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


def wax(w):
    w.part = "spare nose"; c = np.array([0.0, 20.0, 520.0])
    for m in range(4):
        w.ring(c + Z * (8 + 26 * m) - UP * 16 * m, W.unit(Z - UP * 0.5), (74, 62, 52, 40)[m], 27, 20, (16, 14, 12, 9)[m], RUBY)
    for e in (-1, 1):
        w.ring(np.array([170.0 * e, 150.0, 470.0]), W.unit(np.array([0.34 * e, 0.28, 0.9])), 52, 24, 16, 16, JADE); w.plate(np.array([170.0 * e, 150.0, 480.0]), W.unit(np.array([0.34 * e, 0.28, 0.9])), UP, (40, 14, 40), RUBY)
    w.part = "drip of wax"
    for q in range(18):
        a = 2 * math.pi * (q + 0.5) / 18; d = np.array([math.cos(a), 0, math.sin(a)]); n = 3 + (q * 7) % 5
        for m in range(n):
            v = 0.62 - 0.155 * m; o = d * math.cos(v) + UP * math.sin(v); w.plate(o * 508, o, W.unit(UP * math.cos(v) - d * math.sin(v)), (56 if m < n - 1 else 74, 20, 72), GOLD)
    w.part = "ball of wax"
    for m in range(1, 23):
        v = math.pi * m / 23; r = 486 * math.sin(v); y = 486 * math.cos(v); n = max(6, int(2 * math.pi * r / 92))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]); w.plate(d * 486, d, UP, (2 * math.pi * r / n - 3, 14, 63), GOLD if m < 6 else W.BLUE)
    w.part = "pot of the wax"
    for m in range(2):
        w.ring(UP * (-452 - 50 * m), UP, 330 + 40 * m, 46, 30, 32, RUBY if m else JADE)


def round_stand(w, h, r, t):
    w.part = "round stand"; c = np.array([h[0], GROUND + 26, h[2]]); w.ring(c, UP, r, 34, 24, 18, t); w.ring(c + UP * 24, UP, r * 0.55, 12, r * 0.8, 12, W.BLUE)


def figures(w):
    h = np.array([335.0, -150.0, 640.0]); f, s, u = look(w, h, (-0.42, 0.16, 0.89), 1.15, GOLD, JADE, "flat"); w.part = "mask of the twelfth figure"
    for e in (-1, 1):
        w.ring(h + (s * 21 * e + u * 8 + f * 52) * 1.15, W.unit(f + s * 0.3 * e), 25, 16, 11, 9, JADE)
    w.part = "cap of the twelfth figure"; w.ring(h + u * 46 - f * 6, u, 56, 24, 14, 14, JADE); w.ring(h + u * 70 - f * 6, u, 34, 22, 20, 11, JADE); w.part = "twelfth figure"
    for m in range(9):
        w.ring(h - UP * (78 + 42 * m), UP, (50, 72, 78, 78, 76, 74, 74, 74, 74)[m], 40, 17, 16, (W.BLUE if m % 2 else RUBY) if m < 6 else JADE)
    for e in (-1, 1):
        P = [h + s * 80 * e - UP * 100, h + s * (118 + 10 * (e < 0)) * e - UP * (30 if e < 0 else 160) + f * 20, h + s * (118 if e < 0 else 74) * e + UP * (72 if e < 0 else -210) + f * 40]; P = W.resample([np.array(p) for p in P], 40)
        for m in range(len(P) - 1):
            w.ring((P[m] + P[m + 1]) / 2, W.unit(P[m + 1] - P[m]), 23, 38, 14, 9, RUBY if m % 2 else W.BLUE)
        orb(w, P[-1], 19, 7, GOLD, 8)
        if e < 0: g = P[-1]
    w.part = "feather duster"; w.rod([g - UP * 34, g + UP * 26, g + UP * 74], 12, 12, 52, JADE, normal=f)
    for m in range(4):
        for q in range(7):
            a = 2 * math.pi * q / 7 + m * 0.4; o = f * math.cos(a) + s * math.sin(a); w.plate(g + UP * (92 + 30 * m) + o * (24 + 10 * (m in (1, 2))), W.unit(o - UP * 0.4), W.unit(UP + o * 0.5), (22, 9, 40), GOLD if m % 2 else RUBY)
    w.part = "card round his neck"; fl = W.unit(np.array([f[0], 0, f[2]])); w.plate(h - UP * 186 + fl * 104, fl, s, (74, 9, 118), W.BLUE)
    for m in (-1, 1):
        w.plate(h - UP * (186 + 16 * m) + fl * 113, fl, s, (9, 7, 78 - 14 * (m > 0)), JADE); w.rod([h - UP * 148 + fl * 100 + s * 44 * m, h - UP * 66 + fl * 60 + s * 40 * m], 6, 6, 80, JADE, normal=fl)
    round_stand(w, h, 118, GOLD); w.part = "sack"; c = h + s * 150 - UP * 0; c = np.array([c[0] - 40, GROUND + 70, c[2] + 60])
    w.part = "guard"; h = np.array([-340.0, -170.0, 640.0]); f, s, u = look(w, h, (0.50, 0.14, 0.86), 1.15, GOLD, JADE, "o"); w.part = "cap of the guard"; w.ring(h + u * 46 - f * 6, u, 60, 26, 14, 14, JADE); w.ring(h + u * 70 - f * 8, u, 72, 18, 22, 16, JADE); w.plate(h + u * 84 - f * 8, u, f, (104, 13, 104), JADE); w.plate(h + u * 40 + f * 72, W.unit(u + f * 0.4), s, (44, 11, 76), RUBY); w.plate(h + u * 60 + f * 64, f, u, (22, 11, 26), GOLD); w.part = "moustache of the guard"
    for e in (-1, 1):
        w.rod([h + f * 68 - u * 20 + s * 6 * e, h + f * 62 - u * 30 + s * 36 * e], 20, 14, 34, RUBY, normal=f)
    w.part = "guard"; coat(w, h, 1.15, 9, JADE, (48, 72, 80, 86, 88, 86, 82, 78, 76), W.BLUE); w.part = "button of the guard"; fl = W.unit(np.array([f[0], 0, f[2]]))
    for m in range(5):
        w.plate(h - UP * (120 + 42 * m) + fl * 114, fl, UP, (18, 12, 18), GOLD)
    w.part = "guard"; g = arm(w, h, s, 1, f, 1.15, (108, -70, 40), (124, 0, 100), JADE); arm(w, h, s, -1, f, 1.15, (112, -124, 0), (70, -170, 70), JADE); w.part = "lamp of the guard"; w.ring(g + UP * 40, f, 20, 12, 8, 9, RUBY); w.ring(g + f * 10 + UP * 6, UP, 32, 11, 22, 10, RUBY); w.ring(g + f * 10 - UP * 26, UP, 28, 46, 10, 10, GOLD); w.ring(g + f * 10 - UP * 60, UP, 34, 12, 26, 10, RUBY)
    F = [(700.0, 390.0, RUBY, GOLD, 0), (-700.0, 390.0, W.BLUE, GOLD, 1), (840.0, 130.0, JADE, GOLD, 2), (-840.0, 130.0, W.BLUE, W.BLUE, 3), (870.0, -150.0, W.BLUE, GOLD, 4), (-870.0, -150.0, RUBY, GOLD, 0), (790.0, -430.0, RUBY, W.BLUE, 1), (-790.0, -430.0, JADE, GOLD, 2), (590.0, -690.0, W.BLUE, GOLD, 3), (-590.0, -690.0, GOLD, W.BLUE, 4), (0.0, -850.0, RUBY, GOLD, 0)]
    for q, (x, z, t, sk, kind) in enumerate(F):
        k = 1.0; h = np.array([x, -90.0, z]); w.part = "wax figure"; d = W.unit(np.array([-x * 0.6, 0.0, 900.0 - z])); f, s, u = look(w, h, tuple(d), k, sk, JADE if t != JADE else RUBY, "flat"); w.part = ("crown", "helmet with horns", "tall hat of the queen", "space helmet", "hat of the baker")[kind]
        if kind == 0:
            w.ring(h + u * 46, u, 50, 24, 13, 13, GOLD)
            for m in range(6):
                a = m * 1.047; o = f * math.cos(a) + s * math.sin(a); w.plate(h + u * 78 + o * 52, o, u, (22, 11, 38), GOLD if m % 2 else W.BLUE)
        elif kind == 1:
            w.ring(h + u * 40, u, 54, 24, 14, 13, RUBY); w.ring(h + u * 64, u, 36, 24, 18, 11, RUBY)
            for e in (-1, 1): w.rod([h + u * 46 + s * 56 * e, h + u * 56 + s * 94 * e, h + u * 108 + s * 108 * e], 24, 22, 42, GOLD, normal=f, taper=lambda v: 1 - 0.6 * v)
        elif kind == 2:
            for m in range(3): w.ring(h + u * (42 + 30 * m) - f * 10 * m, W.unit(u - f * 0.3), 52 + 9 * m, 29, 14, 13, GOLD if m % 2 else RUBY)
        elif kind == 3:
            w.ring(h + f * 34, f, 66, 26, 14, 16, GOLD); w.ring(h + f * 4, f, 74, 30, 14, 16, W.BLUE); w.ring(h - f * 30, f, 62, 32, 16, 14, W.BLUE)
        else:
            for m in range(3): w.ring(h + u * (44 + 31 * m), u, (50, 60, 54)[m], 30, 14, 13, W.BLUE if t != W.BLUE else RUBY)
        w.part = "wax figure"; coat(w, h, k, 11, t, (44, 66, 72, 72, 70, 74, 80, 86, 90, 92, 94), GOLD if t != GOLD else RUBY); arm(w, h, s, 1, f, k, (96, -120, 20), (70, -180, 60), t); arm(w, h, s, -1, f, k, (100, -90, 20), (110, -30, 60) if q % 2 else (60, -110, 90), t); round_stand(w, h, 110, (GOLD, JADE, RUBY)[q % 3]); w.part = "name on a card"; w.plate(np.array([x, GROUND + 120, z]) + W.unit(np.array([d[0], 0, d[2]])) * 134, W.unit(np.array([d[0], 0.5, d[2]])), UP, (76, 10, 46), W.BLUE)
    w.part = "post for the rope"
    for e in (-1, 1):
        P = [np.array([(500.0 + 60 * math.sin(j * 0.8)) * e, 0.0, 470.0 - 150 * j]) for j in range(6)]
        for j, p in enumerate(P):
            if np.linalg.norm(p + UP * (GROUND + 100)) < 520: p = p * np.array([1.12, 1, 1])
            w.part = "post for the rope"; w.ring(p + UP * (GROUND + 20), UP, 34, 16, 26, 10, GOLD)
            for m in range(3): w.ring(p + UP * (GROUND + 58 + 58 * m), UP, 13, 56, 12, 7, GOLD)
            orb(w, p + UP * (GROUND + 210), 20, 7, GOLD, 8); w.part = "rope"
            if j: 
                a, b = P[j - 1] + UP * (GROUND + 180), p + UP * (GROUND + 180); w.rod(W.resample([a, (a + b) / 2 - UP * 60, b], 46), 16, 16, 43, RUBY, normal=X)
    w.part = "lamp of the museum"
    for e in (-1, 1):
        for j in range(4):
            c = np.array([(640.0 - 20 * j) * e, 560.0 - 20 * j, 380.0 - 250 * j])
            if np.linalg.norm(c) < 960:
                w.rod([c + UP * 90, c + UP * 34], 9, 9, 54, W.BLUE, normal=Z)
                for m in range(2): w.ring(c + UP * (22 - 28 * m), UP, 34 + 32 * m, 28, 13, 12 + 4 * m, JADE if j % 2 else RUBY)
                orb(w, c - UP * 34, 24, 8, GOLD, 9)
    w.part = "floor of the museum"
    for i in range(-9, 10):
        for j in range(16):
            p = np.array([i * 106.0, GROUND - 8, 830.0 - 106 * j])
            if np.linalg.norm(p) < 1050:
                w.plate(p, UP, X, (102, 14, 102), (JADE, RUBY)[(i // 2 + j // 2) % 2] if (i + j) % 2 else W.BLUE)


def build(w):
    wax(w)
    figures(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "spare nose", "drip of wax", "ball of wax", "pot of the wax", "mask of the twelfth figure", "cap of the twelfth figure", "twelfth figure", "feather duster", "card round his neck", "guard", "cap of the guard", "moustache of the guard", "button of the guard", "lamp of the guard", "wax figure", "crown", "helmet with horns", "tall hat of the queen", "space helmet", "hat of the baker", "round stand", "name on a card", "post for the rope", "rope", "lamp of the museum", "floor of the museum")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Masks", "membrane": "Filmstudio", "cytoplasm": ("Candlelit", "layers"), "sky": "Undertheotherarm"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
