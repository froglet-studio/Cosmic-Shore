"""The country between one ring of the alarm clock and the next."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "snoozebutton"
SEED = 5778
NAME = "He Said Nine Minutes"
DESCRIPTION = "The core is the button. He has hit it with the flat of his hand, and he never even looked. That is how you get in. It is nine minutes long, and it has got its own weather. There is a beach, and it is always about a quarter to four, and there are forty hammocks, and every one of them is the best one. People have built houses here. There was a man last week who got as far as the hills, and he had a wife and a boat and a very nice dog, and then it rang. Nobody can take anything back with them. They do try. You see them come up to the gate with their arms full. The two guards are very sorry about it. They have both got their eye on the big bell, and there is somebody up there already, rubbing his hands. Nobody in the hammocks has looked. One of them has just said, in his sleep, just one more."
ORIGIN = {
    "maker": "the button",
    "today": "that he has hit without looking",
    "needs": "a great round button with a big nine on it in a metal rim, palm trees all the way round with hammocks slung between them and somebody asleep in each one, letter Zs that go up from the sleepers and get bigger, rings of waves behind them, two great alarm bells up above with a hammer between, a guard seen from behind in a tall hat, a striped gate, a sand castle",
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
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2 if hat is not None else 0)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def digit(w, bars, r=508, name="number"):
    w.part = name; H = [(0.24 - 0.155 * m if m < 3 else -0.225, y, 0) for k, y in (("t", 0.41), ("m", 0.0), ("b", -0.41)) if k in bars for m in range(4)]; V = [(x, v * (0.140 + 0.137 * m), 1) for k, x, v in (("ru", -0.31, 1), ("rl", -0.31, -1), ("lu", 0.32, 1), ("ll", 0.32, -1)) if k in bars for m in range(2)]
    for x, y, h in H + V: d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); a = UP if h else X; a = W.unit(a - d * (a @ d)); w.plate(d * r, d, a, (74, 30, 66 if h else 62 if y else 74), RUBY)


def button(w):
    digit(w, ("t", "m", "b", "ru", "rl", "lu"), name="number nine"); w.part = "rim of the button"; w.ring(Z * 205, Z, 522, 54, 34, 66, W.BLUE); w.part = "button"; shell(w, lambda d: GOLD, 27, 480.0, 58); w.part = "alarm bell"
    for v in (-1, 1):
        e = W.unit(np.array([0.42 * v, 1.0, 0.0])); c = np.array([330.0 * v, 690, 0]); [w.ring(c + e * (40 * m), e, (166, 158, 132, 88, 34)[m], 42, 24, (30, 28, 23, 15, 7)[m], RUBY if m else GOLD) for m in range(5)]
    w.part = "hammer of the alarm"; w.rod([UP * 570, UP * 790], 32, 28, 52, W.BLUE, normal=Z); [w.ring(UP * (820 + 30 * m), UP, (44, 58, 44)[m], 28, 26, (9, 11, 9)[m], JADE) for m in range(3)]


def beach(w):
    n = 15
    for i in range(n):
        a = 2 * math.pi * i / n; d = (a + math.pi) % (2 * math.pi) - math.pi; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o)
        if abs(d) > 0.60:
            c = o * 860 + UP * (GROUND + 20); w.part = "trunk of a palm"; P = [c + UP * h + s * 34 * math.sin(h / 170.0 + i) for h in range(0, 560, 62)]; w.rod(P, 38, 34, 50, JADE if i % 2 else W.BLUE, normal=o); t = P[-1]; w.part = "leaf of a palm"
            for q in range(7):
                b = 2 * math.pi * q / 7 + 0.3 * i; g = np.array([math.cos(b), 0, math.sin(b)]); w.rod([t + g * (28 + 34 * h) + UP * (34 + 30 * math.sin(h * 0.62) - 6 * h * h * 0.8) for h in range(6)], 46, 13, 36, JADE, normal=UP)
        b = 2 * math.pi * (i + 0.5) / n; d = (b + math.pi) % (2 * math.pi) - math.pi
        if abs(d) < 0.68: continue
        o = np.array([math.sin(b), 0, math.cos(b)]); s = np.cross(UP, o); c = o * 800 + UP * (GROUND + 250); w.part = "hammock"
        for m in range(-4, 5): [w.plate(c + s * 32 * m + o * 34 * z + UP * (5.0 * m * m + 6 * z * z), W.unit(UP - s * 0.3 * m / 4), s, (31, 12, 30), (GOLD, RUBY)[(m + i) % 2]) for z in (-1, 0, 1)]
        t = (W.BLUE, JADE, RUBY)[i % 3]; w.part = "sleeper"; [w.ring(c + s * (34 * m - 48) + UP * 52, s, (24, 34, 36, 28)[m], 31, 17, (7, 9, 10, 8)[m], t) for m in range(4)]; w.part = "head of a sleeper"; [w.ring(c + s * (98 + 19 * m) + UP * 74, s, 24 - 5 * m, 17, 17, 7, GOLD) for m in range(2)]; w.part = "letter Z"
        for q in range(3): k = 0.62 + 0.42 * q; z = c + s * (74 + 34 * (q % 2)) + UP * (200 + 150 * q + 24 * q * q) + o * (24 + 0 * q); [w.rod([z + (s * x0 + UP * y0) * k, z + (s * x1 + UP * y1) * k], 21 * k, 16, 60 * k, (W.BLUE, GOLD, RUBY)[q], normal=o) for x0, y0, x1, y1 in ((-50, 52, 50, 52), (36, 30, -36, -30), (-50, -52, 50, -52))]
    for j, (R, y) in enumerate(((965.0, GROUND + 34), (1000.0, GROUND + 120), (1035.0, GROUND + 214))):
        m = 64
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / m; d = (a + math.pi) % (2 * math.pi) - math.pi; o = np.array([math.sin(a), 0, math.cos(a)]); h = 20 * math.sin(i * 0.9 + j)
            if abs(d) > 0.60 and math.hypot(R + 24, abs(y + h) + 45) < 1165: w.part = "wave"; w.plate(o * R + UP * (y + h), W.unit(o - UP * 0.4), UP, (84, 20, 78), (W.BLUE, JADE)[(i // 2 + j) % 2]); w.part = "foam"; w.plate(o * (R - 30) + UP * (y + h + 50), UP, np.cross(UP, o), (22, 13, 72), GOLD if i % 4 == 0 else W.BLUE)


def border(w):
    walker(w, np.array([-345.0, GROUND + 16, 725.0]), np.array([0.42, 0, -0.9]), 1.5, RUBY, W.BLUE, None, (0, 0), "guard"); w.part = "tall hat"; [w.ring(np.array([-345.0, GROUND + 16 + 304 + 29 * m, 725.0]), UP, 44 + 3 * m, 28, 24, 10, JADE) for m in range(4)]; w.part = "gate"; h = np.array([395.0, GROUND + 20, 650.0]); [w.plate(h + UP * (36 + 62 * m), Z, UP, (74, 66, 58), W.BLUE if m % 2 else RUBY) for m in range(4)]; e = W.unit(np.array([-1.0, 0.30, 0.0])); [w.plate(h + UP * 196 + Z * 52 + e * (58 * m - 20), Z, e, (36, 24, 54), RUBY if m % 2 else W.BLUE) for m in range(8)]; w.part = "lamp of the gate"; [w.ring(h + UP * (270 + 22 * m), UP, (34, 34, 18)[m], 20, 16, (10, 10, 6)[m], GOLD) for m in range(3)]
    c = np.array([30.0, GROUND + 24, 730.0]); w.part = "sand castle"; [w.ring(c + UP * (17 + 30 * m), UP, 66 - 8 * m, 28, 22, 16 - 2 * m, GOLD) for m in range(3)]; [[w.ring(c + np.array([94 * x, 17 + 28 * m, 30 * z]), UP, 24 - 3 * m, 26, 15, 7, GOLD) for m in range(4)] for x, z in ((-1, 0.4), (1, 0.4))]; w.part = "flag of the castle"; w.rod([c + UP * 104, c + UP * 186], 10, 10, 40, W.BLUE, normal=Z); w.plate(c + UP * 166 - X * 26, Z, X, (30, 10, 38), RUBY); w.part = "sand"; ground(w, lambda m, q: GOLD if (m + q) % 2 else RUBY if m % 2 else W.BLUE)


def build(w):
    button(w)
    border(w)
    beach(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "number nine", "rim of the button", "button", "hammer of the alarm", "alarm bell", "head of a guard", "tall hat", "guard", "leg of a guard", "arm of a guard", "lamp of the gate", "gate", "flag of the castle", "sand castle", "head of a sleeper", "sleeper", "hammock", "letter Z", "trunk of a palm", "leaf of a palm", "foam", "wave", "sand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moon", "membrane": "Clockwork", "cytoplasm": ("Feather", "streams"), "sky": "Hundredandfour"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Egret", "element": "Space", "count": 4},
]
HIVES = []
