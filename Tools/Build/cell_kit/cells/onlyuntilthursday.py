"""A monster's cave, on the Tuesday of the week that the monster is away."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, picture, line

KEY = "onlyuntilthursday"
SEED = 6272
NAME = "He Is Only Here until Thursday"
DESCRIPTION = "The core is his shadow. It is very good, it has got horns. The monster has gone to the seaside. He had not had a week off for six hundred years, and his back was bad. So he got his cousin to come and mind the place. That is Norbert. He is about as big as a loaf. And he was left a list. It says, roar at six. It says, bones out on Wednesday, and do not let anybody have the gold. And nobody comes at that time of year. And it was the Tuesday, and there was a lady at the door in a tin suit, a Dame Winifred, with a sword that was as long as a bus. She said, come out, foul beast. And Norbert came out. He had forgotten what he was meant to say. He held up the list. She got her glasses out, and she read it right through, and she looked at him, and she looked at the time. She said, well, it is ten to. So they waited. And at six he roared. She did not laugh. She said that it wanted to come from lower down. And she had a think, and she moved the lamp, and she stood him on a box. And it went right up the wall, it was forty feet high and it had got teeth like doors, and Norbert looked at it and he screamed. She wrote him a note for his cousin. It says that she barely got away with her life. She came back on Thursday to see how he was getting on."
ORIGIN = {
    "maker": "the shadow of a very small monster",
    "today": "a monster's cave, with somebody else looking after it for a week",
    "needs": "a very large round light on a wall with a dreadful shadow on it that has horns and teeth, shields all the way round a cave in rows with crosses and stripes and lions on them, heaps of gold and bones, hanging stones, a lady knight from behind with a plume and a long sword, a lamp on the floor with a very small monster standing on a box in front of it, a picture post card",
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


DARK = ("#...............#", "##.............##", ".##...........##.", ".###.#######.###.", "..#############..", "..#############..", ".####..###..####.", ".####...#...####.", ".#####.###.#####.", ".###############.", ".###############.", "..#...........#..", "..##.#.#.#.#.##..", "..#############..", "...###########...", ".....#######.....")


def shadow(w):
    Q = 0.0635; n = len(DARK[0]); w.part = "shadow with horns"; [on(w, ((n - 1) / 2 - i) * Q, (7.6 - j) * Q, 0.0, (30.3, 16, 30.3), JADE, 497) for j, r in enumerate(DARK) for i, ch in enumerate(r) if ch == "#"]; w.part = "light on the wall"; shell(w, lambda d: GOLD, 27, 474.0, 56)


def shield(w, c, n, u, k, S):
    g = np.cross(u, n); T = (RUBY, GOLD, JADE); a, b = T[k % 3], (W.BLUE, T[(k + 1) % 3])[(k // 3) % 2]; w.part = "shield of somebody"; R = ("######", "######", "######", "######", ".####.", "..##.."); m = (k * 5) % 6
    for j, r in enumerate(R):
        for i, ch in enumerate(r):
            if ch != "#": continue
            on2 = (i in (2, 3) or j in (1, 2), (i // 1) % 2 == 0, (j - abs(i - 2.5) + 0.5) % 4 < 2, (i + j) % 2 == 0, i + j in (4, 5, 6), (i, j) in ((1, 1), (4, 1), (2, 3), (3, 3)))[m]; w.plate(c + g * S * (2.5 - i) + u * S * (2.5 - j) - n * 1.6 * abs(i - 2.5) ** 1.6, W.unit(n + g * (2.5 - i) * 0.10), u, (S * 0.95, 13, S * 0.95), b if on2 else a)


def wall(w):
    M, R = 27, 1010.0; bump = lambda a, th: 16 * math.sin(3 * a + 5 * th) + 10 * math.sin(8 * a - 4 * th)
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 98))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + bump(a, th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the monster's cave"; w.plate(d * r, W.unit(d + np.cross(UP, o) * 0.10 * math.sin(3 * i + k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), W.BLUE if (2 * i + 5 * k) % 13 or th < 0.6 else RUBY)
    k = 0
    for q, th in enumerate((-0.30, -0.06, 0.18, 0.42)):
        cr = math.cos(th); r = 955; n = int(2 * math.pi * r * cr / 196)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); k += 1
            if d[2] < 0.53: shield(w, d * r, -d, W.unit(W.unit(UP - d * d[1]) + np.cross(UP, o) * 0.12 * math.sin(4 * k)), k, 24)
    w.part = "stone that hangs in the cave"
    for i, d in enumerate([d for d in W.fibonacci(180) if d[1] > 0.70 and d[2] < 0.42]): p = d * 950; m = 3 + (i * 5) % 5; [w.ring(p - UP * 36 * j, UP, 7 + 26 * (1 - j / m), 34, 15, 4 + int(5 * (1 - j / m)), JADE if j < m - 1 else W.BLUE) for j in range(m) if np.linalg.norm(p - UP * 36 * j) > 620]
    for i in range(170):
        a = 1.06 + 4.16 * ((i * 0.618) % 1); g = abs(math.sin(3 * a)); r = 850 - 190 * ((i * 0.37) % 1); o = np.array([math.sin(a), 0, math.cos(a)]); h = (1 - abs(r - 770) / 110) * 74 * g; c = o * r + UP * (GROUND + 28 + max(0, h) * ((i * 0.23) % 1)); t = np.array([math.cos(2.1 * i), 0, math.sin(2.1 * i)])
        if i % 5: w.part = "gold on the floor"; w.ring(c, W.unit(UP + t * 0.5), 14, 11, 12, 6, GOLD)
        else: w.part = "bone on the floor"; w.rod([c - t * 34 + UP * 8, c + t * 34 + UP * 8], 13, 13, 34, W.BLUE); [w.plate(c + t * 46 * v + UP * (8 + 9 * z), t, UP, (17, 14, 15), W.BLUE) for v in (-1, 1) for z in (-1, 1)]


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "tin leg of Dame Winifred"; [w.ring(c + s * 28 * v + UP * (18 + 34 * j), UP, (25, 21, 23)[j], 33, 23, 7, W.BLUE if j != 1 else JADE) for v in (-1, 1) for j in range(3)]; w.part = "tin suit of Dame Winifred"; [w.ring(c + UP * (114 + 32 * j), UP, (60, 50, 54, 60)[j], 31, 28, (13, 11, 12, 13)[j], (JADE, W.BLUE, JADE, W.BLUE)[j]) for j in range(4)]; [w.ring(c + s * 74 * v + UP * 218, W.unit(s * v + UP * 0.5), 26, 30, 24, 7, JADE) for v in (-1, 1)]
    w.part = "helmet of Dame Winifred"; [w.ring(c + UP * (250 + 27 * j), UP, (34, 38, 30)[j], 26, 28, (8, 9, 7)[j], W.BLUE if j != 1 else JADE) for j in range(3)]; w.part = "plume of Dame Winifred"; [w.plate(c - f * (10 + 20 * j) + UP * (334 + (18, 34, 38, 26, 0, -30)[j]), s, W.unit(-f + UP * (1.2 - 0.5 * j)), (34, 20, 32), RUBY) for j in range(6)]; w.part = "arm of Dame Winifred"; w.rod([c + s * 84 + UP * 206, c + s * 124 + UP * 170, c + s * 118 + UP * 220 + f * 24], 21, 21, 36, W.BLUE); w.rod([c - s * 84 + UP * 206, c - s * 126 + UP * 176 + f * 14, c - s * 150 + UP * 160 + f * 40], 21, 21, 36, W.BLUE)
    w.part = "long sword"; g = c + s * 120 + UP * 236 + f * 28; u = W.unit(UP - f * 0.30 + s * 0.12); w.rod([g - u * 40, g + u * 6], 14, 14, 40, RUBY); w.plate(g + u * 18, u, s, (18, 16, 84), GOLD); [w.plate(g + u * (48 + 46 * j), f, u, (24 if j < 5 else 14, 10, 43), W.BLUE) for j in range(6)]
    p = np.array([385.0, GROUND + 24, 650.0]); w.part = "lamp on the floor"; q = p + X * 60 + Z * 20; w.ring(q + UP * 14, UP, 54, 26, 26, 10, RUBY); [w.ring(q + UP * (44 + 36 * j), UP, 40, 34, 16, 9, GOLD) for j in range(3)]; w.ring(q + UP * 150, UP, 52, 20, 26, 10, RUBY); w.ring(q + UP * 176, UP, 30, 24, 22, 7, RUBY); w.rod([q - X * 44 + UP * 160, q - X * 40 + UP * 224, q + X * 40 + UP * 224, q + X * 44 + UP * 160], 10, 10, 36, W.BLUE)
    b = p - X * 74 - Z * 10; w.part = "box that he is standing on"; [w.plate(b + UP * (22 + 40 * j) + n * 46, n, UP, (88, 14, 37), W.BLUE if j else JADE) for j in range(2) for n in (X, -X, Z, -Z)]; w.plate(b + UP * 90, UP, X, (92, 13, 92), JADE); w.part = "very small monster"; [w.ring(b + UP * (112 + 27 * j), UP, (32, 34, 28)[j], 26, 24, (8, 8, 7)[j], RUBY) for j in range(3)]; [w.plate(b + X * 25 * v + UP * 192, Z, W.unit(UP + X * 0.5 * v), (14, 13, 34), GOLD) for v in (-1, 1)]; [w.plate(b + X * 14 * v + UP * 160 + Z * 40, Z, UP, (13, 11, 13), W.BLUE) for v in (-1, 1)]; [w.rod([b + X * 44 * v + UP * 134, b + X * 74 * v + UP * 168], 12, 12, 34, RUBY) for v in (-1, 1)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "picture post card"; n = W.unit(Z + UP * 0.5); u = W.unit(UP - n * n[1]); [w.plate(q + UP * 44 + X * 28 * (i - 1) + u * 26 * (j - 0.5) * 1.05, n, u, (26, 11, 26), GOLD if (i, j) == (0, 1) else W.BLUE if j else JADE) for i in range(3) for j in range(2)]
    w.part = "floor of the monster's cave"; ground(w, lambda m, q: RUBY if (m * 3 + q) % 9 == 0 else W.BLUE)


def build(w):
    shadow(w)
    front(w)
    wall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shadow with horns", "light on the wall", "very small monster", "box that he is standing on", "lamp on the floor", "long sword", "plume of Dame Winifred", "helmet of Dame Winifred", "arm of Dame Winifred", "tin suit of Dame Winifred", "tin leg of Dame Winifred", "picture post card", "shield of somebody", "bone on the floor", "gold on the floor", "stone that hangs in the cave", "rock of the monster's cave", "floor of the monster's cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shields", "membrane": "Fangs", "cytoplasm": ("Coin", "layers"), "sky": "Lanterns"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Lycosa", "element": "Charge", "count": 3},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
