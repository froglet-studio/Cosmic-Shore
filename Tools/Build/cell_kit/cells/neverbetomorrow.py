"""The inside of an hour glass, at what has been ten to five for some time."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "neverbetomorrow"
SEED = 5705
NAME = "They Are Putting It Back In at the Top"
DESCRIPTION = "The core is one grain of sand, and it is a big one, and it has got stuck. That is why it is such a long afternoon. A few come by at the sides. There is a gang down at the bottom with shovels, and they fill up the barrows, and they take it all up the planks and they tip it in again at the top. It is so that it will not be tomorrow. Nobody can say what it is about tomorrow. The foreman had it from the man before him. They have got very good at it. The planks have been worn into a groove. It has been the same hour since before any of them came, and nobody has got any older, and there is always the same cake for tea. It is the birthday of the smallest one in the morning. He is going to be nine. He has been pushing rather slowly, and he has been looking at the big one, and he has got a hairpin."
ORIGIN = {
    "maker": "one grain of sand",
    "today": "that has got stuck in the neck",
    "needs": "a great square cut grain of sand jammed in the neck of an hour glass, curved glass with a shine down it, a heap of sand below and a funnel of sand above, planks going round and up the inside with people pushing barrows, grains falling past, a frame with turned posts, the foreman with a watch, a small boy with a hairpin, shovels in the heap, a cake with nine candles and a table",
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


def grain(w):
    w.part = "edge of the grain"; r = np.random.default_rng(3); G = [W.unit(p + 0.12 * r.normal(size=3)) for p in W.fibonacci(12)]
    for i in range(12):
        for j in range(i):
            if np.linalg.norm(G[i] - G[j]) > 1.3: continue
            m = W.unit(G[i] + G[j]); t = W.unit(np.cross(G[i] - G[j], m))
            for k in range(-7, 8):
                p = W.unit(m + t * 0.066 * k)
                if max(p @ g for g in G) <= (p @ G[i]) + 1e-6: w.plate(p * 510, p, t, (17, 17, 30), W.BLUE)
    w.part = "grain of sand"; shell(w, lambda d: (GOLD, RUBY, GOLD)[int(np.argmax([d @ g for g in G])) % 3], 27, 482.0, 60)


GR = lambda y: 548 + 372 * min(1.0, abs(y) / 620.0) ** 1.7


def hourglass(w):
    N = 40
    for m in range(15):
        y = -610 + 87 * m; R = GR(y); 
        if math.hypot(R, y) > 1090: continue
        sl = (GR(y + 10) - GR(y - 10)) / 20
        for q in range(N):
            a = 2 * math.pi * (q + 0.5) / N; fr = abs((a + math.pi) % (2 * math.pi) - math.pi)
            if fr < (0.62 if abs(y) > 200 else 0.95) : continue
            o = np.array([math.sin(a), 0, math.cos(a)]); shine = q in (8, 9, 31); w.part = "shine on the glass" if shine else "glass"; w.plate(o * R + UP * y, W.unit(o - UP * sl), W.unit(UP + o * sl), (2 * math.pi * R / N - (6 if not shine else 14), 11, 78 * math.hypot(1, sl) * (0.98 if q % 2 else 0.80)), W.BLUE if shine else JADE)
    w.part = "neck ring"; [w.ring(UP * y, UP, 592, 26, 28, 44, GOLD) for y in (-46, 46)]; w.part = "sand in the top"
    for m, (R, y) in enumerate(((540, 250), (590, 330), (655, 410), (725, 490))): [w.plate(np.array([math.sin(a) * R, y, math.cos(a) * R]), W.unit(np.array([-math.sin(a) * 0.75, 1, -math.cos(a) * 0.75])), np.array([math.cos(a), 0, -math.sin(a)]), (102, 22, 2 * math.pi * R / 34 - 6), GOLD if (q + m) % 3 else RUBY) for q, a in enumerate(2 * math.pi * (np.arange(34) + 0.5 * (m % 2)) / 34) if abs((a + math.pi) % (2 * math.pi) - math.pi) > 0.85]
    w.part = "heap of sand"
    for m, (R, y) in enumerate(((150, -520), (232, -530), (318, -540), (404, -552), (490, -565), (576, -578), (662, -590), (748, -602), (834, -614))): [w.plate(np.array([math.sin(a) * R, y + 8 * math.sin(3 * a + m), math.cos(a) * R]), W.unit(np.array([math.sin(a) * 0.14, 1, math.cos(a) * 0.14])), np.array([math.cos(a), 0, -math.sin(a)]), (80, 22, 2 * math.pi * R / max(9, int(R / 13)) - 6), GOLD if (q + m) % 4 else RUBY) for q, a in enumerate(2 * math.pi * np.arange(max(9, int(R / 13))) / max(9, int(R / 13)))]
    w.part = "falling grain"; r = np.random.default_rng(9)
    for i in range(150):
        a = r.uniform(0, 6.28); y = r.uniform(-470, 420); R = max(530.0, GR(y) - r.uniform(60, 260)) if abs(y) > 120 else 534.0
        if math.hypot(R, y) < 530: continue
        w.plate(np.array([math.sin(a) * R, y, math.cos(a) * R]), W.unit(r.normal(size=3)), W.unit(r.normal(size=3) + 0.01), (13, 13, 17), GOLD)
    w.part = "frame"; [w.ring(UP * y, UP, 950, 44, 90, 60, RUBY) for y in (-640,) if math.hypot(995, 660) < 1200]; [w.ring(UP * 640, UP, 880, 44, 90, 56, RUBY)]
    for a in (0.86, -0.86, 2.3, -2.3): o = np.array([math.sin(a), 0, math.cos(a)]) * 985; [w.ring(o + UP * (-440 + 63 * m), UP, 46 + 22 * abs(math.sin(m * 0.62)), 60, 26, 10, GOLD if m % 5 == 2 else RUBY) for m in range(15)]


def gang(w):
    n = 150
    for i in range(n):
        t = i / n; a = 0.72 + 9.4 * t; y = -540 + 960 * t; R = GR(y) - 74; fr = abs((a + math.pi) % (2 * math.pi) - math.pi)
        if fr < 0.66 or math.hypot(R - 50, y) < 540: continue
        o = np.array([math.sin(a), 0, math.cos(a)]); d = np.array([math.cos(a), 0.10, -math.sin(a)]); p = o * R + UP * y; w.part = "plank"; w.plate(p, UP, d, (92, 14, 2 * math.pi * R * 9.4 / 6.283 / n - 5), W.BLUE if i % 2 else JADE)
        if i % 9 == 4:
            up = (i // 9) % 3 != 2; e = d if up else -d; walker(w, p + UP * 10 - e * 20, e, 0.62, (RUBY, JADE, GOLD)[(i // 9) % 3], W.BLUE, GOLD if (i // 9) % 3 != 2 else RUBY, (-30, -30), "barrow man"); w.part = "barrow"; b = p + e * 50 + UP * 46; [w.plate(b + UP * (4 + 14 * m), UP, e, (38 + 8 * m, 12, 54 + 10 * m), RUBY) for m in range(2)]; w.ring(b + e * 38 - UP * 24, W.unit(np.cross(UP, e)), 13, 11, 11, 8, W.BLUE); (w.ring(b + UP * 38, UP, 15, 20, 22, 7, GOLD) if up else None)
    walker(w, np.array([345.0, GROUND + 26, 690.0]), np.array([-0.5, 0, -0.8]), 1.45, RUBY, W.BLUE, JADE, (30, -20), "foreman"); w.part = "watch"; c = np.array([215.0, -385.0, 690.0]); n_ = W.unit(np.array([-0.1, 0.3, 0.95])); w.ring(c, n_, 40, 16, 13, 14, GOLD); w.ring(c - n_ * 3, n_, 16, 9, 32, 8, W.BLUE)
    walker(w, np.array([-250.0, GROUND + 26, 640.0]), np.array([0.5, 0, -0.8]), 0.95, JADE, W.BLUE, RUBY, (120, -20), "smallest one"); w.part = "hairpin"; q = np.array([-215.0, -285.0, 575.0]); [w.rod([q + X * 9 * v, q + X * 9 * v + UP * 96 - Z * 20], 8, 8, 32, W.BLUE, normal=Z) for v in (-1, 1)]
    w.part = "table"; c = np.array([-330.0, -500.0, 780.0]); w.ring(c, UP, 62, 16, 118, 15, RUBY); w.ring(c - UP * 44, UP, 18, 70, 18, 7, RUBY); w.part = "cake"; [w.ring(c + UP * (24 + 24 * m), UP, 62 - 14 * m, 23, 40, 14, W.BLUE if m else GOLD) for m in range(2)]; w.part = "candle on the cake"; [w.rod([c + UP * 62 + np.array([math.cos(a), 0, math.sin(a)]) * 44, c + UP * 98 + np.array([math.cos(a), 0, math.sin(a)]) * 44], 8, 8, 30, JADE, normal=Z) for a in 2 * math.pi * np.arange(9) / 9]
    w.part = "shovel in the heap"; [(w.rod([np.array([x, -500.0, z]), np.array([x + 30, -350.0, z - 20])], 13, 13, 48, W.BLUE, normal=Z), w.plate(np.array([x + 34, -334.0, z - 22]), Z, X, (12, 12, 44), W.BLUE)) for x, z in ((110.0, 760.0), (480.0, 540.0), (-520.0, 480.0), (30.0, 860.0))]


def build(w):
    grain(w)
    gang(w)
    hourglass(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "edge of the grain", "grain of sand", "watch", "head of a foreman", "hat of a foreman", "foreman", "leg of a foreman", "arm of a foreman", "hairpin", "head of a smallest one", "hat of a smallest one", "smallest one", "leg of a smallest one", "arm of a smallest one", "candle on the cake", "cake", "table", "shovel in the heap", "barrow", "head of a barrow man", "hat of a barrow man", "barrow man", "leg of a barrow man", "arm of a barrow man", "plank", "neck ring", "shine on the glass", "glass", "sand in the top", "falling grain", "frame", "heap of sand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Labyrinths", "cytoplasm": ("Grain", "whorl"), "sky": "Whichwayisit"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
