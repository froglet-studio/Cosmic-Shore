"""The big window at the aquarium, on a Thursday afternoon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "seasonticket"
SEED = 5652
NAME = "He Is Worried About the One in the Red Hat"
DESCRIPTION = "The core is his head. He is a grouper, and he comes on Thursdays. He has a ticket for the season. He likes to get there when it is quiet, and settle down by the glass, and see what they have got in. They have a lot of small ones, that go about in twos with a big one at each end. He is fond of those. There is an attendant, who sleeps with his eyes open. And there is the one in the red hat. She comes and she sits on the bench, and she looks at him, and he does not think that she is well. She has stopped having a sandwich. He has not got a way to ask. So he comes up very close, and he does the thing with his mouth, and she always laughs at that. He would not miss a Thursday."
ORIGIN = {
    "maker": "his head",
    "today": "which has come up very close to the glass",
    "needs": "a grouper with thick lips, big round eyes, spotted scales, side fins and a spiny top fin, a lady in a red hat with a flower and a handbag, an attendant in a cap with a whistle and eyes that are shut, the arched frame of the big window with rivets, a shoal of small fish, a ray, weeds, corals, a sunken pot and strings of bubbles",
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


def grouper(w):
    w.part = "eye of the grouper"; [disc(w, 0.50 * e, 0.27, ((76, 28, W.BLUE), (48, 26, GOLD), (20, 27, RUBY)), 512) for e in (-1, 1)]; [w.ring(F(0.50 * e, 0.27) * 512, F(0.50 * e, 0.27), 98, 28, 16, 25, RUBY) for e in (-1, 1)]
    w.part = "lip of the grouper"
    for r, m, t, b in ((222, 0, RUBY, 42), (168, 1, GOLD, 32)):
        d = F(0, -0.33); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
        for q in range(38): a = 2 * math.pi * q / 38; g = s * math.cos(a) * r + u * math.sin(a) * r * 0.50; w.plate(d * (535 + 24 * m) + g, d, W.unit(-s * math.sin(a) * r + u * math.cos(a) * r * 0.5), (b, 40, 27), t)
    w.part = "tooth of the grouper"; d = F(0, -0.33); [w.plate(d * 520 + X * 30 * i + np.cross(d, X) * 62 * e, d, UP, (17, 16, 26), W.BLUE) for i in range(-3, 4) for e in (-1, 1)]; w.part = "nostril of the grouper"; [w.ring(F(0.10 * e, 0.10) * 515, F(0.10 * e, 0.10), 17, 15, 13, 9, RUBY) for e in (-1, 1)]
    w.part = "side fin"
    for e in (-1, 1):
        o = np.array([e * 500.0, -95.0, 60.0])
        for i in range(8): v = 0.75 - 0.215 * i; d = W.unit(np.array([e * math.cos(v), math.sin(v) - 0.12, 0.12])); L = 285 - 9 * (i - 3) ** 2; [w.plate(o + d * (26 + L * (j + 0.5) / 5), Z, d, (14 + 6.6 * j, 11, L / 5 - 4), RUBY if (i + j) % 3 == 0 else GOLD) for j in range(5)]
    w.part = "top fin"
    for i in range(-6, 7): d = W.unit(np.array([0.10 * i, 1.0, 0.0])); L = 210 - 3.4 * i * i; w.rod([d * 505, d * (505 + L)], 11, 11, 48, W.BLUE, normal=Z); (w.plate(W.unit(np.array([0.10 * i + 0.05, 1.0, 0.0])) * 575, Z, d, (43, 9, 118), RUBY if i % 2 else GOLD) if i < 6 else None)
    w.part = "scale of the grouper"; r = np.random.default_rng(3); spots = [W.unit(r.normal(size=3)) for _ in range(46)]
    for q, d in enumerate(W.fibonacci(900)):
        if d[1] > 0.985: continue
        g = W.unit(np.cross(np.cross(d, W.unit(Z * -1 + UP * 0.01)), d)); w.plate(d * 484, W.unit(d + g * 0.16), g, (47, 13, 53), GOLD if min(np.linalg.norm(d - p) for p in spots) < 0.16 else JADE)


def people(w):
    k = 1.42; h = np.array([-358.0, -195.0, 655.0]); f, s, u = look(w, h, (0.40, 0.30, 0.86), k, GOLD, JADE, "o"); w.part = "red hat"; [w.ring(h + u * (46 + 19 * m) * k, W.unit(u + s * 0.12), (86, 60, 56, 40)[m] * k, 17 if m == 0 else 27, 44 if m == 0 else 20, (22, 18, 17, 13)[m], RUBY if m != 1 else W.BLUE) for m in range(4)]; w.part = "flower on the hat"; o = h + (u * 70 + s * 52 + f * 40) * k; [w.plate(o + (s * math.cos(a) + u * math.sin(a)) * 24, f, s * math.cos(a) + u * math.sin(a), (20, 11, 25), GOLD) for a in 2 * math.pi * np.arange(6) / 6]; w.ring(o + f * 9, f, 8, 12, 9, 6, W.BLUE); w.part = "hair of the lady"; [w.ring(h + (s * e * 60 - u * (6 + 23 * m)) * k, W.unit(s * e + f * 0.4), 25, 20, 19, 9, W.BLUE) for e in (-1, 1) for m in range(3)]
    w.part = "lady in the red hat"; coat(w, h, k, 6, W.BLUE, (42, 60, 68, 74, 88, 100), RUBY); arm(w, h, s, 1, f, k, (110, -124, 24), (42, -170, 108), W.BLUE); arm(w, h, s, -1, f, k, (110, -124, 24), (42, -170, 108), W.BLUE); w.part = "handbag"; c = h - UP * 292 + W.unit(np.array([f[0], 0, f[2]])) * 150; [w.plate(c + s * 33 * i + UP * 30 * j, f, UP, (30, 36, 27), RUBY if j else GOLD) for i in (-1, 0, 1) for j in (0, 1)]
    h = np.array([356.0, -190.0, 655.0]); f, s, u = look(w, h, (-0.36, 0.10, 0.92), k, GOLD, RUBY, "shut"); w.part = "moustache of the attendant"; [w.plate(h + (f * 64 + s * e * (15 + 21 * m) - u * (30 + 7 * m * m)) * k, f, W.unit(s * e - u * 0.35 * m), (24 - 4 * m, 14, 25), W.BLUE) for e in (-1, 1) for m in range(3)]; w.part = "cap of the attendant"; [w.ring(h + u * (48 + 20 * m) * k, u, (56, 66, 46)[m] * k, 27, 20 if m < 2 else 42, (18, 20, 14)[m], (GOLD, JADE, JADE)[m]) for m in range(3)]; [w.plate(h + (u * 45 + f * 78 + s * 26 * q) * k, W.unit(u + f * 0.35), f, (32, 12, 42), JADE) for q in (-1, 0, 1)]
    w.part = "button of the attendant"; g0 = W.unit(np.array([f[0], 0, f[2]])); [w.ring(h - UP * (150 + 44 * m) + g0 * (116 + 5 * m) + s * 27 * e, g0, 11, 11, 11, 7, GOLD) for m in range(4) for e in (-1, 1)]; w.part = "whistle"; w.rod([h - UP * 96 + g0 * 70 + s * 50, h - UP * 168 + g0 * 122 + s * 58], 7, 7, 34, W.BLUE, normal=g0); w.ring(h - UP * 190 + g0 * 126 + s * 58, s, 15, 21, 13, 8, W.BLUE); w.part = "attendant"; coat(w, h, k, 6, JADE, (44, 64, 72, 76, 80, 84), GOLD); arm(w, h, s, 1, f, k, (112, -126, 16), (86, -196, 96), JADE); arm(w, h, s, -1, f, k, (112, -126, 16), (86, -196, 96), JADE)


def tank(w):
    w.part = "frame of the window"; R = 925
    for q in range(46):
        a = math.pi * (-0.17 + 1.34 * q / 45); p = np.array([R * math.cos(a), R * math.sin(a) * 0.93, 150.0]); t = np.array([-math.sin(a), math.cos(a), 0]); (w.plate(p, Z, t, (70, 52, 57), RUBY if q % 6 else GOLD) if np.linalg.norm(p) + 45 < 1000 else None); w.part = "rivet"; (w.ring(p + Z * 36, Z, 15, 14, 13, 7, W.BLUE) if q % 2 == 0 else None); w.part = "frame of the window"
    r = np.random.default_rng(8); w.part = "small fish"
    for q in range(64):
        a = -0.5 + 1.0 * (q % 16) / 15 + (0 if q < 32 else math.pi); y = 60 + 30 * (q // 16 % 2) * 4 + 95 * math.sin(a * 3 + q // 16) + 40 * (q % 3); R_ = 730 + 40 * (q % 4); p = np.array([R_ * math.cos(a), y, -R_ * abs(math.sin(a)) * 1.0 - 60]); d = W.unit(np.array([-math.sin(a), 0.2 * math.cos(q), 0.3])) ; [w.plate(p + d * x, W.unit(np.cross(d, UP)), d, (b, 11, 18), t) for x, b, t in ((20, 14, RUBY), (0, 27, GOLD if q % 3 else RUBY), (-20, 18, GOLD), (-38, 28, RUBY))]
    w.part = "ray"; c = np.array([640.0, 430.0, -230.0]); d = W.unit(np.array([-0.8, 0.15, 0.5])); s = W.unit(np.cross(UP, d)); [[w.plate(c + d * (30 * (2 - i) - 12 * abs(j)) + s * 37 * j + UP * 5 * j * j * 0.7, W.unit(UP - s * 0.25 * j), d, (33, 12, 28), W.BLUE if (i + j) % 2 else JADE) for j in range(-(4 - abs(i - 2)), 5 - abs(i - 2))] for i in range(5)]; w.rod([c - d * 74, c - d * 170 + UP * 14, c - d * 260 - UP * 8], 10, 10, 36, JADE, normal=UP)
    w.part = "weed"
    for q, p, n in back(860.0, 26, 0.92, 2.08): s = np.cross(UP, n); L = 5 + (q * 5) % 6; P = [p + UP * (-575 + 78 * m) + s * 34 * math.sin(m * 0.95 + q) for m in range(L)]; w.rod(P, 27, 11, 50, JADE if q % 3 else W.BLUE, normal=n); [w.plate(P[m] + s * 25 * (-1) ** m, n, W.unit(UP + s * (-1) ** m), (15, 9, 40), JADE) for m in range(1, L)]
    w.part = "coral"
    for q, (x, z) in enumerate(((-620, 330), (640, 300), (-760, 60), (770, 20), (-560, -480), (580, -470))):
        o = np.array([float(x), GROUND + 10, float(z)]); [w.rod([o, o + np.array([30 * math.cos(a), 70.0, 30 * math.sin(a)]), o + np.array([80 * math.cos(a), 150 + 30 * math.sin(3 * a), 80 * math.sin(a)])], 23, 23, 40, RUBY if q % 2 else GOLD, normal=UP + X * 0.1) for a in 2 * math.pi * np.arange(6) / 6]
    w.part = "sunken pot"; o = np.array([-690.0, -470.0, 230.0]); d = W.unit(np.array([0.5, 0.45, 0.6])); [w.ring(o + d * (-70 + 34 * m), d, (30, 56, 68, 66, 48, 32, 42)[m], 31, 15, (9, 15, 18, 17, 13, 9, 12)[m], GOLD if m % 2 else RUBY) for m in range(7)]
    w.part = "bubble"
    for q, (x, z) in enumerate(((-600, 420), (610, 420), (-780, -40), (790, -120))):
        for m in range(11): k = 9 + 2.3 * m; c = np.array([x + 26 * math.sin(m * 1.1 + q), -400 + 92 * m, float(z)]); (w.ring(c, Z, k, 7, 7, 5 + m, W.BLUE) if np.linalg.norm(c) < 985 else None)
    w.part = "floor of the tank"; ground(w, lambda m, q: GOLD if (q + 2 * m) % 5 == 0 else W.BLUE if (q + m) % 2 else JADE)


def build(w):
    grouper(w)
    people(w)
    tank(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the grouper", "lip of the grouper", "tooth of the grouper", "nostril of the grouper", "side fin", "top fin", "scale of the grouper", "flower on the hat", "red hat", "hair of the lady", "handbag", "lady in the red hat", "moustache of the attendant", "cap of the attendant", "whistle", "button of the attendant", "attendant", "rivet", "frame of the window", "small fish", "ray", "sunken pot", "coral", "weed", "bubble", "floor of the tank")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bones", "membrane": "Fishbones", "cytoplasm": ("Bubbles", "braid"), "sky": "Windowopen"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Pike", "element": "Mass", "count": 4},
    {"species": "Otter", "element": "Time", "count": 3},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Pelican", "element": "Space", "count": 3},
]
HIVES = []
