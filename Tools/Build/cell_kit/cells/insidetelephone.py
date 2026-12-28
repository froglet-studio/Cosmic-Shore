"""The inside of an old black telephone, in a hall, while somebody is on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "insidetelephone"
SEED = 6123
NAME = "He Would Like Them to Stop Shouting"
DESCRIPTION = "The core is the bell. It is about four feet from his bed. People think that it goes down the wire. It does not go down the wire, it goes as far as Mr Tanner. He has a listen, with the trumpet, and he writes it on a slip, and he runs round to the other side, up all the steps, and he says it into the holes. He does the voice. He has done it for thirty one years, and he does your sister so well that you have never noticed. You do not need to shout. He is right there. He has had it with the weather. He could tell you what everybody in this road is having done to their knees. And he has never put a word in, he wants that known, he has always just said what was said. But there was one on Sunday. It was him from number six, and he said, well, I will let you go, then. And there was a bit where nobody said anything. It was a long bit. She was still there. Mr Tanner stood at the top of the steps with his pencil, and he looked at the slip, and it was blank. And he thought about it. And he leaned in, and he said, I do not want you to. It was his voice to the life."
ORIGIN = {
    "maker": "the bell",
    "today": "in a telephone with a small man in it who passes on the words",
    "needs": "a very large round bell with a hammer beside it, the inside of a telephone that closes in all round with coils of wire and a big wheel with ten finger holes, light that comes through the holes, wires with plugs, steps that go up on both sides, shelves of paper slips, a small bed, a man seen from behind with an ear trumpet and a slip of paper, a mouthpiece with holes, a pencil",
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


def stone(w, base, up, n, r, h, t, name):
    w.part = name
    for j in range(n): q = j / max(1, n - 1); w.ring(base + up * h * (j + 0.5), up, max(12, r * (1 - q) ** 0.8 * (1 + 0.16 * math.sin(j * 2.3 + r)) + 8), h * 0.93, max(12, 26 * (1 - 0.5 * q)), max(5, round(3 + r * (1 - q) / 9)), t[j % len(t)])


def on(w, x, y, a, size, t, n=508):
    d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)


def pixels(w, rows, q, y0, t, tall=1.0, n=512):
    mid = (len(rows[0]) - 1) / 2; [on(w, (mid - i) * q, y0 - j * q * tall, 0, (q * 508 * 0.95 * tall, 26, q * 508 * 0.95), t, n) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch == '#']


def hanging(w, teams=((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, GOLD)), low=0.80):
    for i, d in enumerate(W.fibonacci(520)):
        if d[1] > low and math.hypot(d[0], d[2]) > 0.36 and not (d[2] > 0 and abs(d[0]) < 0.32): stone(w, d * 1085, -UP, 2 + (i * 7) % 4, 32 + 6 * (i % 3), 48, teams[i % 2], "stone that hangs")


def bell(w):
    w.part = "shine on the bell"; [on(w, 0.56 * math.cos(h), 0.56 * math.sin(h), h + math.pi / 2, (40, 30, 62), W.BLUE, 512) for h in np.linspace(1.9, 3.3, 8)]; [on(w, 0.30 * math.cos(h), 0.30 * math.sin(h), h + math.pi / 2, (52, 32, 58), RUBY, 512) for h in np.arange(16) * math.pi / 8]; on(w, 0, 0, 0, (74, 40, 74), RUBY, 518)
    w.part = "rim of the bell"; [w.plate(np.array([math.cos(h) * 545, math.sin(h) * 545, -20]), np.array([math.cos(h), math.sin(h), 0]), np.array([-math.sin(h), math.cos(h), 0]), (110, 34, 78), JADE) for h in np.arange(44) * math.pi / 22 if math.sin(h) * 545 > GROUND + 66]
    w.part = "side of the bell"; shell(w, lambda d: GOLD, 27, 474.0, 56)
    w.part = "hammer of the bell"; w.rod([np.array([640.0, 640, 60]), np.array([560.0, 420, 60])], 26, 26, 60, W.BLUE); [w.ring(np.array([540.0, 360 + 34 * (j - 1), 60]), UP, (22, 36, 22)[j], 33, 26, 10, RUBY) for j in range(3)]


def dial(w):
    R = 905
    for i in range(10):
        a = 0.62 + (2 * math.pi - 1.24) * (i + 0.5) / 10 - math.pi; h = a + math.pi / 2 + math.pi; c = np.array([math.cos(h) * 0, 0, 0])
    w.part = "finger hole"; n = 10
    for i in range(n):
        h = -0.62 + (math.pi + 1.24) * i / (n - 1); o = np.array([math.cos(h), math.sin(h), 0]); c = o * 800 + Z * 330; [w.plate(c + (o * math.cos(g) + np.array([-o[1], o[0], 0]) * math.sin(g)) * 92, W.unit(Z - 0.35 * o), W.unit(-o * math.sin(g) + np.array([-o[1], o[0], 0]) * math.cos(g)), (40, 34, 62), RUBY if i % 2 else GOLD) for g in np.arange(10) * math.pi / 5]; w.part = "light through a hole"; [w.plate(c + (o * math.cos(g) + np.array([-o[1], o[0], 0]) * math.sin(g)) * 32 + Z * 6, W.unit(Z - 0.35 * o), o, (34, 10, 34), JADE if i % 2 else W.BLUE) for g in np.arange(4) * math.pi / 2]; w.part = "finger hole"
    w.part = "rim of the wheel"
    for r, z, n, t in ((935, 330, 60, W.BLUE), (668, 330, 44, W.BLUE)):
        for i in range(n): h = 2 * math.pi * i / n; p = np.array([math.cos(h) * r, math.sin(h) * r, z]); (p[1] > GROUND + 40 and np.linalg.norm(p) < 1085) and w.plate(p, Z, np.array([-math.sin(h), math.cos(h), 0]), (60, 40, 2 * math.pi * r / n * 0.95), t)


def coils(w):
    H = 9
    for k in range(H):
        z = 190 - 124 * k; M = math.sqrt(1078 ** 2 - (abs(z) + 60) ** 2) - 34; R = min(M, 940)
        n = 40 if R > 700 else 26
        for i in range(n):
            h = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.cos(h), math.sin(h), 0]); s = np.array([-math.sin(h), math.cos(h), 0]); p = o * R + Z * z
            if p[1] < GROUND + 40 or np.linalg.norm(p) < 640: continue
            w.part = "coil of wire"; [w.plate(p + Z * 31 * v, W.unit(o + 0.3 * v * Z), W.unit(s + 0.10 * Z), (56, 40, 2 * math.pi * R / n * 0.97), (GOLD if k % 3 == 1 and v > 0 and i % 2 else JADE if k % 3 == 2 and v > 0 else W.BLUE)) for v in (-1, 1)]
    w.part = "wire with a plug"
    for i, (a, y0, L) in enumerate(((1.2, 420, 9), (1.9, 500, 11), (2.7, 470, 8), (3.6, 500, 12), (4.4, 470, 9), (5.1, 420, 10))):
        o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); P = [o * (700 - 8 * j) + s * 40 * math.sin(j * 0.9 + i) + UP * (y0 - 58 * j) for j in range(L)]; w.rod(P, 18, 18, 50, RUBY if i % 2 else W.BLUE); w.ring(P[-1] - UP * 40, UP, 15, 44, 18, 8, GOLD)


def office(w):
    for v in (-1, 1):
        w.part = "step"
        for j in range(15): a = 1.12 + 1.75 * j / 14; o = np.array([math.sin(a) * v, 0, math.cos(a)]); w.plate(o * 655 + UP * (GROUND + 60 + 36 * j), UP, np.cross(UP, o), (120, 24, 78), RUBY if j % 2 else W.BLUE)
        w.part = "shelf of slips"
        for q, y in enumerate((-200, 20, 240)):
            for i in range(4):
                a = 1.35 + 0.42 * i; o = np.array([math.sin(a) * v, 0, math.cos(a)]); s = np.cross(UP, o); c = o * 790 + UP * y; w.plate(c, UP, s, (110, 18, 250 if False else 236), JADE); w.part = "slip of paper"; [w.plate(c + s * (-88 + 22 * j) + UP * (36 + 4 * (j % 3)), W.unit(s + 0.12 * (-1) ** j * o), UP, (44, 8, 50), (W.BLUE, GOLD, W.BLUE, RUBY)[(j + i) % 4]) for j in range(9)]; w.part = "shelf of slips"


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); walker(w, c, f, 1.45, W.BLUE, JADE, None, (78, 128), "man"); w.part = "hair of a man"; w.ring(c + UP * 320, UP, 40, 20, 22, 12, RUBY); w.part = "ear trumpet"; d = W.unit(s * 0.8 + UP * 0.55 + 0.1 * f); [w.ring(c + UP * 268 + s * 60 + d * (20 + 36 * j), d, 9 + 13 * j, 35, 11, 8 + j, GOLD) for j in range(5)]; w.part = "slip in his hand"; w.plate(c - s * 62 + f * 140 + UP * 214, W.unit(-f + 0.5 * UP), UP, (66, 9, 84), GOLD)
    k = np.array([395.0, GROUND + 24, 640.0]); q = W.unit(Z + 0.35 * UP); u = W.unit(np.cross(q, X)); u = u if u[1] > 0 else -u; w.part = "hole in the mouthpiece"; [w.plate(k + UP * 190 + (X * math.cos(h) + u * math.sin(h)) * r + q * 34, q, X, (26, 14, 26), GOLD) for r, n in ((0, 1), (44, 6), (86, 12)) for h in np.arange(n) * 2 * math.pi / n]; w.part = "mouthpiece"; w.plate(k + UP * 190 + q * 8, q, X, (150, 26, 150), RUBY); [w.plate(k + UP * 190 + (X * math.cos(h) + u * math.sin(h)) * 124, W.unit(q - 0.5 * (X * math.cos(h) + u * math.sin(h))), -X * math.sin(h) + u * math.cos(h), (44, 40, 62), RUBY) for h in np.arange(12) * math.pi / 6]; w.part = "neck of the mouthpiece"; w.rod([k - Z * 40, k - Z * 30 + UP * 130], 56, 56, 60, W.BLUE)
    b = np.array([75.0, GROUND + 24, 735.0]); d = W.unit(X + 0.5 * Z); w.part = "pencil"; w.rod([b - d * 90 + UP * 14, b + d * 66 + UP * 14], 24, 24, 50, JADE); w.plate(b + d * 84 + UP * 14, UP, d, (14, 14, 26), GOLD)
    g = np.array([600.0, GROUND + 30, 330.0]); w.part = "small bed"; w.plate(g + UP * 34, UP, Z, (110, 34, 220), W.BLUE); w.plate(g + UP * 60 + Z * 30, UP, Z, (116, 14, 150), RUBY); w.plate(g + UP * 62 - Z * 84, UP, X, (44, 20, 84), GOLD); w.plate(g + UP * 70 - Z * 118, Z, X, (120, 14, 116), GOLD)
    w.part = "floor of the telephone"; ground(w, lambda m, q: JADE if (m * 2 + q) % 6 == 0 else W.BLUE)


def build(w):
    bell(w)
    front(w)
    office(w)
    dial(w)
    coils(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shine on the bell", "rim of the bell", "side of the bell", "hammer of the bell", "ear trumpet", "hair of a man", "head of a man", "man", "leg of a man", "arm of a man", "slip in his hand", "hole in the mouthpiece", "mouthpiece", "neck of the mouthpiece", "pencil", "small bed", "slip of paper", "shelf of slips", "step", "finger hole", "light through a hole", "rim of the wheel", "wire with a plug", "coil of wire", "floor of the telephone")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Telegraph", "cytoplasm": ("Bolt", "rings"), "sky": "Beacon"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
