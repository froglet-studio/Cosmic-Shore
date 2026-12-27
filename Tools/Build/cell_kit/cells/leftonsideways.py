"""The works, a long way down, where gravity is kept going."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "leftonsideways"
SEED = 5736
NAME = "Somebody Has Left It on Sideways"
DESCRIPTION = "The core is the weight. Everything else that is heavy gets it from this one. It is wound up on Mondays, with the big handle, and as a rule it needs no looking after. But there is a lever for which way, and last night the new boy gave the room a clean, and he leant on it. So the typing pool is on the left hand wall. They have been very good about it. They came in, and they sat down, and they carried on. Accounts is on the ceiling, and Accounts says that it has always been on the ceiling. There is a man on the right with a cup of tea who would like it put on record that he has not spilt any. Nobody wants to be the one to put it back. It will all come down at once, and there are eleven filing cabinets."
ORIGIN = {
    "maker": "the weight",
    "today": "that everything heavy gets it from",
    "needs": "a great round iron weight with a handle on top, a gold band and rivets, on a thick chain, a room like the inside of a box with an office on the floor and one on each wall and one on the ceiling, each the right way up for itself, desks with lamps and typewriters, chairs, filing cabinets, hat stands, people at the desks, a big lever on a stand with an arrow, a boy seen from behind with a mop",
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


class Tilt:
    """The same drawing tools, with the floor somewhere else: v becomes M v + o."""
    def __init__(self, w, M, o): self.__dict__.update(w=w, M=M, o=o)
    def __setattr__(self, k, v): setattr(self.w, k, v)
    def plate(self, c, n, a, size, t): self.w.plate(self.M @ np.asarray(c, float) + self.o, self.M @ np.asarray(n, float), self.M @ np.asarray(a, float), size, t)
    def ring(self, c, ax, *a): self.w.ring(self.M @ np.asarray(c, float) + self.o, self.M @ np.asarray(ax, float), *a)
    def rod(self, L, *a, normal=UP): self.w.rod([self.M @ np.asarray(p, float) + self.o for p in L], *a, normal=self.M @ np.asarray(normal, float))


def weight(w):
    w.part = "band of the weight"; [w.ring(UP * y, UP, math.sqrt(512 ** 2 - y * y), 56, 28, 56, GOLD) for y in (-40, 20)]; w.part = "rivet of the weight"; [w.plate(np.array([math.sin(a) * 543, y, math.cos(a) * 543]), np.array([math.sin(a), 0, math.cos(a)]), UP, (24, 18, 24), RUBY) for a in 2 * math.pi * np.arange(26) / 26 for y in (-40, 20)]
    w.part = "handle of the weight"; L = [np.array([math.cos(q) * 200, 430 + math.sin(q) * 190, 0]) for q in np.linspace(0.05, math.pi - 0.05, 17)]; [w.rod([p + Z * z for p in L], 50, 44, 42, GOLD, normal=Z) for z in (-24, 24)]
    w.part = "weight"; shell(w, lambda d: W.BLUE, 27, 480.0, 58)


def desk(v, c, f, k, t, j):
    f = W.unit(np.array(f, float)); s = np.cross(UP, f); v.part = "desk"; [v.plate(c + UP * 96 * k + s * 46 * u * k + f * q * k, UP, s, (42 * k, 15, 88 * k), t) for u in (-1, 1) for q in (-22, 22)]; [v.rod([c + s * 82 * u * k + f * q * k + UP * 8, c + s * 82 * u * k + f * q * k + UP * 84 * k], 18, 18, 38, t, normal=f) for u in (-1, 1) for q in (-30, 30)]
    v.part = "typewriter" if j % 3 else "cup of tea"; q = c + UP * 108 * k
    if j % 3: [v.plate(q + UP * (12 + 20 * m) * k - f * (12 - 16 * m) * k, W.unit(UP - f * 0.5), s, (28 * k, 15, (66 - 14 * m) * k), RUBY) for m in range(2)]; v.plate(q + UP * 62 * k + f * 14 * k, f, UP, (46 * k, 9, 40 * k), W.BLUE)
    else: [v.ring(q + UP * 17 * m * k, UP, (17 + 4 * m) * k, 15, 12, 8, W.BLUE) for m in range(2)]
    v.part = "lamp of a desk"; b = c + s * 74 * k + UP * 104 * k; v.rod([b, b + UP * 58 * k, b + UP * 84 * k - s * 30 * k], 11, 11, 26, W.BLUE, normal=f); v.ring(b + UP * 80 * k - s * 44 * k, UP, 20 * k, 20, 18, 7, GOLD)
    walker(v, c - f * 74 * k, f, 0.86 * k, (RUBY, JADE, GOLD)[j % 3], W.BLUE, (GOLD, RUBY, JADE)[j % 3], (55, 55), "clerk")


def office(v, t, places, cabinets, j):
    [desk(v, np.array([x, 0, z], float), (0.15 * ((i % 3) - 1), 0, 1), 1.35, t, i + j) for i, (x, z) in enumerate(places)]
    for i, (x, z) in enumerate(cabinets):
        c = np.array([x, 0, z], float); v.part = "filing cabinet"; [[v.plate(c + UP * (44 + 72 * m) + n * 42, n, UP, (76, 14, 64), JADE if t is not JADE else RUBY) for m in range(3)] for n in (X, -X, Z, -Z)]; v.part = "handle of a drawer"; [v.rod([c + UP * (50 + 72 * m) + Z * 56 - X * 20, c + UP * (50 + 72 * m) + Z * 56 + X * 20], 11, 12, 26, GOLD, normal=Z) for m in range(3)]
    v.part = "hat stand"; x, z = cabinets[0]; c = np.array([x + 120.0, 0, z]); v.rod([c, c + UP * 220], 15, 15, 48, RUBY, normal=Z); [v.rod([c + UP * 196, c + UP * 212 + np.array([math.cos(b), 0, math.sin(b)]) * 44], 12, 12, 24, RUBY, normal=UP) for b in (0.3, 2.4, 4.5)]; v.ring(c + UP * 240, UP, 24, 28, 22, 7, GOLD); v.ring(c + UP * 226, UP, 40, 28, 11, 10, GOLD)


def rooms(w):
    D = 622.0; E = np.eye(3); sides = (("floor", np.stack([X, UP, Z], 1), -UP * D, (GOLD, W.BLUE)), ("wall on the left", np.stack([UP, -X, Z], 1), X * D, (RUBY, W.BLUE)), ("wall on the right", np.stack([-UP, X, Z], 1), -X * D, (JADE, W.BLUE)), ("ceiling", np.stack([-X, -UP, Z], 1), UP * D, (GOLD, JADE)), ("far wall", np.stack([X, Z, -UP], 1), -Z * D, (RUBY, JADE)))
    P = ([(-330, -120), (330, -120), (-430, 250), (440, 230), (0, -540)], [(-20, 480), (-400, 330), (400, 330), (-400, -300), (400, -300)], [(-20, 480), (-400, 330), (400, 330), (-400, -300), (400, -300)], [(-330, 330), (330, 330), (0, -520), (-430, -260), (420, -260)], [(-420, -420), (420, -420), (420, 400), (-420, 400)])
    C = ([(-500, -420), (400, -440)], [(-250, 500), (420, -40)], [(-250, 500), (420, -40)], [(-540, 60), (440, -20)], [(-90, 500), (-90, -500)])
    for j, (name, M, o, tt) in enumerate(sides):
        v = Tilt(w, M, o); v.part = "tile of the " + name; G = 13; h = 97.0
        for a in range(G):
            for b in range(G):
                x, z = (a - 6) * h, (b - 6) * h
                if math.sqrt((abs(x) + 48) ** 2 + (abs(z) + 48) ** 2 + (D + 14) ** 2) > 1165: continue
                if abs(x) > 580 or abs(z) > 580 and j != 0 and False: continue
                v.plate(np.array([x, 0, z]), UP, X, (h - 7, 24, h - 7), tt[(a + b) % 2])
        office(Tilt(w, M, o + M @ (UP * 14)), (JADE, GOLD, RUBY, JADE, GOLD)[j], P[j], C[j], j)


def lever(w):
    walker(w, np.array([-330.0, GROUND + 6, 745.0]), np.array([0.42, 0, -0.9]), 1.5, JADE, RUBY, GOLD, (-10, 40), "new boy"); w.part = "mop"; w.rod([np.array([-205.0, -560, 730]), np.array([-215.0, -260, 690])], 15, 15, 46, GOLD, normal=Z); [w.rod([np.array([-205.0, -550, 730]), np.array([-205.0 + math.cos(b) * 50, GROUND + 6, 730 + math.sin(b) * 50])], 17, 15, 34, W.BLUE, normal=Z) for b in np.arange(8) * 0.785]
    c = np.array([345.0, -420.0, 700.0]); g = W.unit(np.array([-0.2, 0.18, 1])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "stand of the lever"; w.ring(c, g, 104, 44, 30, 16, W.BLUE); [w.ring(c, g, r, 40, 20, max(5, int(r / 6.6)), JADE) for r in (22, 62)]; [w.rod([c - u * 120 + s * 60 * v, c - u * 176 + s * 78 * v], 30, 30, 48, W.BLUE, normal=g) for v in (-1, 1)]
    w.part = "lever"; q = W.unit(s * 1.0 + u * 0.12); w.rod([c + g * 34, c + g * 40 + q * 172], 28, 24, 44, RUBY, normal=g); w.ring(c + g * 40 + q * 196, g, 19, 40, 36, 7, RUBY); w.part = "arrow of the lever"; [(w.rod([c + a * 128 + g * 10, c + a * 176 + g * 10], 16, 13, 30, GOLD, normal=g), [w.rod([c + a * 192 + g * 10, c + a * 162 + b * 24 * v + g * 10], 15, 13, 28, GOLD, normal=g) for v in (-1, 1)]) for a, b in ((u, s), (-s, u))]


def build(w):
    weight(w)
    lever(w)
    rooms(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rivet of the weight", "handle of the weight", "band of the weight", "weight", "mop", "head of a new boy", "hat of a new boy", "new boy", "leg of a new boy", "arm of a new boy", "arrow of the lever", "lever", "stand of the lever", "cup of tea", "typewriter", "lamp of a desk", "head of a clerk", "hat of a clerk", "clerk", "leg of a clerk", "arm of a clerk", "desk", "handle of a drawer", "filing cabinet", "hat stand", "tile of the floor", "tile of the wall on the left", "tile of the wall on the right", "tile of the ceiling", "tile of the far wall")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Pendulums", "cytoplasm": ("Pencil", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
