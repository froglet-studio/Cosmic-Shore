"""The tunnel under an old temple, at ten past nine on a Thursday, just after somebody got away."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "putsitback"
SEED = 6260
NAME = "It Has to Go Back Up Before Lunch"
DESCRIPTION = "The core is the stone. It is forty tons and it is perfectly round. It sits in a hole at the top, and a person comes and they pick up the gold frog, and it rolls, and they run, and they lose their hat. Everybody has seen that part. Nobody has ever asked how it gets back up. That is Norris. He has been there for thirty one years. He spits on his hands and he puts his shoulder to it, and it takes him till one. It goes round eleven times. He stops at the half way for his flask. He puts the darts back in and he dusts the spikes, and he hangs up the hat. He has got nine hundred hats and they are all the same hat. And it was a Thursday, and it was a young lady, a Miss Corbett. She got right out. She was in the sun, she had got the frog, and she put up her hand and she had not got her hat. So she went back in for it. And there he was at the bottom, with his sleeves rolled up. He said, they do not generally come back. She looked at the stone, and she looked at how far it was. And she put down the frog and she got next to him, and she pushed. They were done by a quarter to twelve. He did not know what to do with himself. He gave her half of his egg sandwich. She put the frog back on its stand, and she did it so gently that nothing went off. He had never seen that done. She comes on Thursdays. She has got her own peg."
ORIGIN = {
    "maker": "a round stone that rolls after people",
    "today": "a tunnel under a temple, and the man who has to push the stone back up afterwards",
    "needs": "a very large round stone with cracks in it and a worn band all the way round, a path of stones that winds up round it with a wall at its edge, a great many hats that are all the same, hanging on pegs in rows, darts in the wall, blocks of a temple, a man from behind with his sleeves rolled up and a broom, a gold frog on a stand, a flask",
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


def stone(w):
    def edge(a, b, t, wd):
        L = math.dist(a, b); m = max(1, round(L * 500 / 56)); [on(w, a[0] + (b[0] - a[0]) * (i + 0.5) / m, a[1] + (b[1] - a[1]) * (i + 0.5) / m, math.atan2(b[1] - a[1], b[0] - a[0]), (wd, 16, L * 500 / m * 0.95), t, 497) for i in range(m)]
    w.part = "worn band of the stone"; sl = 0.30; [on(w, x, sl * x + 0.115 * j, math.atan(sl), (48, 16, 52), GOLD if j else W.BLUE, 497) for j in (-1, 0, 1) for x in np.linspace(-0.86, 0.86, 17) if math.hypot(x, sl * x + 0.115 * j) < 0.94]
    w.part = "crack in the stone"; C = (((-0.62, 0.30), (-0.44, 0.42), (-0.40, 0.58), (-0.20, 0.66), (-0.12, 0.82)), ((-0.44, 0.42), (-0.22, 0.38), (-0.10, 0.48)), ((0.30, 0.74), (0.42, 0.60), (0.38, 0.46), (0.56, 0.42)), ((-0.72, -0.42), (-0.50, -0.46), (-0.44, -0.62), (-0.22, -0.58), (-0.12, -0.74), (0.04, -0.78)), ((0.20, -0.22), (0.34, -0.34), (0.30, -0.50), (0.50, -0.60), (0.52, -0.74)), ((0.34, -0.34), (0.56, -0.30), (0.70, -0.38)))
    [edge(a, b, RUBY, 24) for q in C for a, b in zip(q, q[1:])]; w.part = "side of the stone"; shell(w, lambda d: JADE, 27, 474.0, 56)


def path(w):
    N = 210; P = lambda t: (1.15 + 2 * math.pi * 3.0 * t, GROUND + 40 + 1010 * t); rad = lambda y: min(800.0, math.sqrt(960 ** 2 - y * y) - 105) if abs(y) < 940 else 0
    for i in range(N):
        t = (i + 0.5) / N; a, y = P(t); r = rad(y); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o)
        if r < 585 and y < 380: continue
        if math.hypot(r, y) > 1040 or math.hypot(r - 70, y) < 560 or o[2] * r > 500: continue
        st = 2 * math.pi * 3.0 * r / N; v = W.unit(g + UP * 1010 / N / st); w.part = "path that winds up"; w.plate(o * r + UP * y, np.cross(v, o) * (1 if np.cross(v, o)[1] > 0 else -1), v, (136, 18, st * 0.93), W.BLUE if i % 4 else GOLD); w.part = "wall at the edge of the path"; i % 2 and w.plate(o * (r - 74) + UP * (y + 22), o, v, (40, 17, st * 0.9), JADE if i % 4 == 1 else RUBY)


def hat(w, c, o, t):
    g = np.cross(UP, o); n = W.unit(-o * 0.9 + UP * 0.42); u = W.unit(np.cross(n, g)); u = u if u[1] > 0 else -u; w.part = "hat on a peg"; [w.plate(c + n * 8 + g * 25 * v, n, u, (47, 9, 66), t) for v in (-1, 1)]; w.ring(c + n * 28, n, 19, 24, 20, 7, t); w.part = "band of a hat"; w.plate(c + n * 45, n, g, (24, 9, 31), RUBY)


def wall(w):
    M, R = 25, 1008.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 136))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th)
            if d[2] > 0.60 or d[1] * R < GROUND + 24: continue
            w.part = "block of the temple"; w.plate(d * (R + 8 * math.sin(5 * i + 2 * k)), d, np.cross(UP, o), (math.pi * R / M * 0.90, 20, 2 * math.pi * R * cr / n * 0.92), W.BLUE if (2 * i + 3 * k) % 9 else RUBY)
    k = 0
    for q, th in enumerate((-0.44, -0.27, -0.10, 0.07, 0.24, 0.41, 0.58, 0.75)):
        cr = math.cos(th); n = int(2 * math.pi * 962 * cr / 122)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); k += 1
            if d[2] > 0.55 or d[1] * 962 < GROUND + 60: continue
            if (i * 7 + q * 3) % 23 == 0: w.part = "dart in the wall"; [w.rod([d * 985 + UP * 20 * v + np.cross(UP, o) * 14 * v, d * 885 + UP * 26 * v + np.cross(UP, o) * 14 * v], 9, 9, 48, RUBY) for v in (-1, 0, 1)]; continue
            hat(w, d * 966, o, GOLD if k % 5 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "boot of Norris"; [w.plate(c + s * 28 * v + UP * 12 + f * 8, UP, f, (38, 24, 74), W.BLUE) for v in (-1, 1)]; w.part = "leg of Norris"; [w.ring(c + s * 27 * v + UP * (44 + 35 * j), UP, 21, 34, 22, 7, RUBY) for v in (-1, 1) for j in range(2)]; w.part = "shirt of Norris"; [w.ring(c + UP * (116 + 35 * j), UP, (52, 54, 60, 54)[j], 34, 28, (12, 12, 13, 12)[j], RUBY if j == 0 else W.BLUE) for j in range(4)]; w.part = "brace of Norris"; [w.plate(c - f * 74 + s * 22 * v + UP * (170 + 40 * j), f, UP, (15, 10, 38), RUBY) for v in (-1, 1) for j in range(2)]
    w.part = "arm of Norris"; w.rod([c + s * 64 + UP * 214, c + s * 112 + UP * 176], 23, 23, 40, W.BLUE); w.rod([c + s * 112 + UP * 176, c + s * 150 + UP * 214 + f * 14], 19, 19, 40, GOLD); w.rod([c - s * 64 + UP * 214, c - s * 112 + UP * 170], 23, 23, 40, W.BLUE); w.rod([c - s * 112 + UP * 170, c - s * 72 + UP * 134], 19, 19, 40, GOLD); w.part = "head of Norris"; [w.ring(c + UP * (262 + 28 * j), UP, (31, 34, 25)[j], 27, 27, (8, 8, 7)[j], (GOLD, GOLD, JADE)[j]) for j in range(3)]; w.part = "broom"; g = c + s * 162 + f * 18; w.rod([g + UP * 74, g + UP * 306], 13, 13, 46, JADE); [w.plate(g + s * 18 * (j - 1.5) + UP * 40, f, W.unit(UP - s * 0.16 * (j - 1.5)), (16, 26, 66), GOLD) for j in range(4)]
    p = np.array([385.0, GROUND + 24, 650.0]); w.part = "stand of the frog"; q = p + X * 22; [w.ring(q + UP * (16 + 32 * j), UP, (74, 52, 46, 46, 70)[j], 30, 24, (13, 10, 9, 9, 13)[j], JADE if j in (0, 4) else W.BLUE) for j in range(5)]
    w.part = "gold frog"; b = q + UP * 170; [w.ring(b + UP * (16 + 27 * j), UP, (58, 54, 38)[j], 26, 28, (11, 10, 8)[j], GOLD) for j in range(3)]; [w.ring(b + X * 30 * v + UP * 106 + Z * 14, Z, 17, 26, 17, 6, GOLD) for v in (-1, 1)]; [w.plate(b + X * 72 * v + UP * 18 + Z * 14, W.unit(X * v + Z * 0.4), W.unit(UP * 0.5 + Z), (44, 20, 66), GOLD) for v in (-1, 1)]; w.part = "look of the frog"; [w.plate(b + X * 30 * v + UP * 106 + Z * 34, Z, UP, (16, 10, 16), RUBY) for v in (-1, 1)]; [w.plate(b + X * 23 * (j - 1) + UP * (62 - 5 * (j == 1)) + Z * 60, Z, X, (9, 9, 21), RUBY) for j in range(3)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "flask"; [w.ring(q + UP * (14 + 26 * j), UP, 24 if j < 3 else 17, 25, 18, 7 if j < 3 else 6, JADE if j < 3 else RUBY) for j in range(4)]
    w.part = "floor of the tunnel"; ground(w, lambda m, q: GOLD if (m * 3 + q) % 13 == 0 else RUBY if (m + 2 * q) % 9 == 0 else W.BLUE)


def build(w):
    stone(w)
    front(w)
    path(w)
    wall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "worn band of the stone", "crack in the stone", "side of the stone", "look of the frog", "gold frog", "stand of the frog", "head of Norris", "arm of Norris", "brace of Norris", "shirt of Norris", "leg of Norris", "boot of Norris", "broom", "flask", "wall at the edge of the path", "path that winds up", "band of a hat", "hat on a peg", "dart in the wall", "block of the temple", "floor of the tunnel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boots", "membrane": "Masonry", "cytoplasm": ("Sherd", "rays"), "sky": "Shafts"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
