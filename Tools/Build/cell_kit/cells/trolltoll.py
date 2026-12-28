"""The underneath of a bridge, with a queue on it, since they stopped using money."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "trolltoll"
SEED = 6031
NAME = "It Is Looking for a Signal"
DESCRIPTION = "The core is the troll. He has had this bridge for eleven hundred years. You stop, and he comes up, and he does the voice, and you give him a penny. It was a good system. And then it was the spring, and there was a lady, and she patted her pockets, and she said, do you take cards. And he did not know what to say. He is a proud person. So he sent off for the thing. It has come in a box. It is about as big as a sandwich, and it has got a small screen, and he holds it up in his big hands, and it says, please wait. It has said that since a quarter past ten. It is the stone. It can't get a signal through a bridge. He has tried it on his head. He has tried it out on the end of an oar. There are forty of them waiting, and three goats, and somebody has got a wedding. They have all got very good at being kind to him. The smallest goat says to try switching it off. And he has gone very red, and it has gone, beep. It says, approved. They have all cheered. It is one down."
ORIGIN = {
    "maker": "a troll",
    "today": "who has started to take cards",
    "needs": "a great round troll with two eyes and a long nose and two tusks and tufts of hair, a big hand with a small machine in it, a stone bridge on arches that goes all the way round, a long queue on top of it with bags and umbrellas and three goats, a river under it, a lady seen from behind who holds out a card, a box with paper in it",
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


def troll(w):
    def on(x, y, a, size, t, n=508): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)
    w.part = "eye of the troll"
    for v in (-1, 1): d = W.unit(np.array([0.30 * v, 0.26, 0.90])); w.ring(d * 520, d, 44, 34, 44, 12, W.BLUE); w.ring(d * 530, d, 10, 46, 20, 6, RUBY)
    w.part = "eyebrow of the troll"; [on(v * (0.30 + 0.085 * i), 0.47 + 0.035 * i, 0.38 * v, (44, 50, 42), RUBY, 516) for v in (-1, 1) for i in (-1.5, -0.5, 0.5, 1.5)]
    w.part = "nose of the troll"; f = W.unit(np.array([0, -0.10, 1.0])); [w.ring(f * (500 + 44 * j) + UP * (40 - 26 * j), W.unit(f - 0.35 * UP), (50, 58, 62, 46)[j], 42, 40, (11, 12, 12, 10)[j], GOLD) for j in range(4)]
    w.part = "mouth of the troll"; [on(x, -0.40 + 0.16 * math.cos(3.4 * x), -0.5 * math.sin(3.4 * x), (32, 28, 44), RUBY) for x in np.linspace(-0.44, 0.44, 11)]; w.part = "tusk of the troll"; [w.rod([W.unit(np.array([0.36 * v, -0.36, 0.86])) * 540, W.unit(np.array([0.42 * v, -0.14, 0.90])) * 570], 34, 34, 40, W.BLUE) for v in (-1, 1)]
    w.part = "hair of the troll"
    for i in range(26): h = 2 * math.pi * i / 26; r = 0.32 + 0.16 * (i % 2); o = np.array([math.sin(h) * r, 0.90, math.cos(h) * r]); d = W.unit(o); w.rod([d * 500, d * 590 + np.array([math.sin(h), 0.4, math.cos(h)]) * 50, d * 610 + np.array([math.sin(h), 0.1, math.cos(h)]) * 120], 26, 26, 44, RUBY if i % 2 else GOLD)
    w.part = "ear of the troll"; [w.ring(np.array([(496 + 36 * j) * v, 90 + 26 * j, 20]), W.unit(X * v + 0.6 * UP), 62 - 20 * j, 34, 34, 12 - 3 * j, JADE if j < 2 else GOLD) for v in (-1, 1) for j in range(3)]
    w.part = "skin of the troll"; shell(w, lambda d: JADE, 27, 474.0, 56)


def bridge(w):
    g = 2 * math.pi - 1.36; a0 = 0.68; R = 860; M = 9
    for i in range(M):
        a1 = a0 + g * i / M; s1 = g / M
        for j in range(11):
            p = math.pi * (j + 0.5) / 11; a = a1 + s1 / 2 - math.cos(p) * s1 * 0.40; y = GROUND + 190 + math.sin(p) * 200; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); w.part = "arch of the bridge"; [w.plate(o * (R + 62 * v) + UP * y, W.unit(s * math.cos(p) + UP * math.sin(p)), o, (52, 46, 116), W.BLUE if j % 2 else GOLD) for v in (-1, 1)]
        for e in (0,) + ((1,) if i == M - 1 else ()):
            a = a1 + s1 * e; o = np.array([math.sin(a), 0, math.cos(a)]); w.part = "leg of the bridge"; [w.plate(o * R + UP * (GROUND + 50 + 74 * j), o, UP, (58, 240, 70), W.BLUE if j % 2 else RUBY) for j in range(3)]
    n = 66; w.part = "top of the bridge"
    for i in range(n):
        a = a0 + g * (i + 0.5) / n; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); y = GROUND + 452 + 34 * math.sin((i + 0.5) / n * math.pi * 3) ** 2; w.part = "top of the bridge"; [w.plate(o * (R + 62 * v) + UP * y, UP, s, (118, 40, g * R / n * 0.92), W.BLUE) for v in (-1, 1)]; w.part = "wall of the bridge"; [w.plate(o * (R + 118 * v) + UP * (y + 44), o, s, (42, 24, g * R / n * 0.86), RUBY if i % 4 == 0 else W.BLUE) for v in (-1, 1)]
    for i in range(34):
        a = a0 + 0.06 + (g - 0.12) * i / 33; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); y = GROUND + 478 + 34 * math.sin((a - a0) / g * math.pi * 3) ** 2; c = o * (R - 20 + 30 * (i % 2)) + UP * y; t = (RUBY, W.BLUE, GOLD, RUBY, JADE)[i % 5]
        if i in (7, 16, 26): w.part = "goat"; [w.ring(c + UP * 58 + s * 32 * (j - 1), s, 22, 30, 20, 8, W.BLUE) for j in range(3)]; [w.rod([c + UP * 36 + s * 28 * v + o * 13 * z, c + UP * 4 + s * 28 * v + o * 13 * z], 11, 11, 30, W.BLUE) for v in (-1, 1) for z in (-1, 1)]; w.ring(c + UP * 96 + s * 64, s, 12, 36, 15, 7, GOLD); w.part = "horn of a goat"; [w.rod([c + UP * 112 + s * 52 + o * 9 * z, c + UP * 152 + s * 34 + o * 15 * z], 9, 9, 34, GOLD) for z in (-1, 1)]; continue
        w.part = "person in the queue"; [w.ring(c + UP * (16 + 38 * j), UP, 28 - 4 * j, 35, 18, 8, t) for j in range(3)]; w.part = "head of a person in the queue"; w.ring(c + UP * 130, UP, 17, 34, 16, 7, GOLD if t != GOLD else W.BLUE); w.part = "bag of a person in the queue"; i % 3 == 0 and w.plate(c - o * 44 + UP * 34, o, s, (34, 20, 38), JADE)
    w.part = "river under the bridge"
    for k in range(5):
        r = 600 + 58 * k; m = round(2 * math.pi * r / 96)
        for i in range(m): a = 2 * math.pi * (i + 0.5 * (k % 2)) / m; o = np.array([math.sin(a), 0, math.cos(a)]); o[2] < 0.66 and w.plate(o * r + UP * (GROUND + 52 + 13 * math.sin(a * 9 + k)), W.unit(UP + 0.2 * np.cross(UP, o) * math.cos(a * 9 + k)), np.cross(UP, o), (50, 11, 2 * math.pi * r / m * 0.86), W.BLUE if (i + k) % 3 else JADE)


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, RUBY, W.BLUE, GOLD, (-20, 88), "lady who pays"); s = np.cross(UP, f); w.part = "card"; h = c + s * 74 + f * 160 + UP * 214; w.plate(h, UP, f, (48, 9, 72), GOLD)
    k = np.array([385.0, GROUND + 24, 655.0]); w.part = "hand of the troll"; [w.plate(k + UP * (60 + 52 * j) + X * 52 * i, W.unit(Z), UP, (49, 62, 49), JADE) for i in (-1, 0, 1) for j in range(2)]; [w.rod([k + X * (46 * i) + UP * 140, k + X * (52 * i) + UP * 196 + Z * 46], 34, 34, 40, JADE) for i in (-1.5, -0.5, 0.5, 1.5)]; w.part = "wrist of the troll"; w.ring(k + UP * 14, UP, 52, 34, 32, 14, RUBY); w.part = "small machine"; m = k + UP * 226 + Z * 62; n = W.unit(Z + 0.6 * UP); u = np.cross(n, X); u = u if u[1] > 0 else -u; [w.plate(m + X * 40 * i + u * 42 * j, n, u, (38, 26, 40), RUBY if j > 0 else W.BLUE) for i in (-1, 0, 1) for j in range(-1, 2)]; w.part = "button of the machine"; [w.plate(m + n * 20 + X * 40 * i + u * (42 * j), n, u, (16, 12, 16), GOLD) for i in (-1, 0, 1) for j in (-1, 0)]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "box that it came in"; [w.plate(b + np.array([44.0 * a, 26, 0]), X, UP, (72, 9, 46), GOLD) for a in (-1, 1)]; [w.plate(b + np.array([0, 26.0, 38 * a]), Z, UP, (80, 9, 46), GOLD) for a in (-1, 1)]; w.part = "paper in the box"; [w.plate(b + np.array([x, 44.0 + y, z]), W.unit(np.array([math.sin(x), 1, math.cos(x)])), W.unit(np.array([1, 0, -math.sin(x)])), (20, 8, 26), W.BLUE) for x, y, z in ((-22, 0, -12), (6, 6, 12), (24, 2, -14), (-8, 22, 0))]; w.part = "bank of the river"; ground(w, lambda m, q: JADE if (m * 2 + q) % 7 == 0 else W.BLUE)


def build(w):
    troll(w)
    front(w)
    bridge(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the troll", "eyebrow of the troll", "tusk of the troll", "nose of the troll", "mouth of the troll", "ear of the troll", "hair of the troll", "skin of the troll", "card", "hat of a lady who pays", "head of a lady who pays", "lady who pays", "leg of a lady who pays", "arm of a lady who pays", "button of the machine", "small machine", "hand of the troll", "wrist of the troll", "paper in the box", "box that it came in", "horn of a goat", "goat", "head of a person in the queue", "person in the queue", "bag of a person in the queue", "wall of the bridge", "top of the bridge", "arch of the bridge", "leg of the bridge", "river under the bridge", "bank of the river")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Railway", "membrane": "Ithasmymoney", "cytoplasm": ("Coin", "streams"), "sky": "River"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
