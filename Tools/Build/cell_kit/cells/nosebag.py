"""The inside of a horse's nose bag, in a street in the rain, at a quarter to one."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "nosebag"
SEED = 5407
NAME = "It Is the Bottom of the Bag That He Likes"
DESCRIPTION = "It is oats, with a bit of bran, and he has got to about half way. It is dark, and it is warm, and it smells of him. He breathes out and everything goes up in the air, and he breathes in and most of it comes down again. The core is his nose. It is the softest thing there is. He can pick up one oat with it, and leave the one next to it if there is something wrong with that one. There is a carrot down here. He knows. He has known since breakfast, and he is going round it. There is a sugar lump that a girl put in when nobody was looking. There is a mouse as well, who got in for the bran and has been in here since Pimlico, and every time the nose comes down she goes round to the other side. She has got a system. He knows about her too. He has pushed four oats over to her corner, and he has not said anything about it."
ORIGIN = {
    "maker": "a sack, a strap and a man called Bert",
    "today": "half full",
    "needs": "a horse's nose coming down with two great nostrils, whiskers, soft lips just open and some teeth, the straps of a bridle and a ring, the weave of a bag going round and round, a patch sewn on it, holes for air with rain outside them, oats piled up, oats in the air, bran, a carrot, a sugar lump, half an apple, a mouse with an oat in her arms, four oats in a corner, a beetle, a piece of straw, a hay seed, a brass medal with a sun on it that hangs down, a leather edge with stitches, breath like steam, a sparrow on the edge looking in, and two of the reins",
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
def nose(w):
    N = 640
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); pink = d[2] > 0.45 and abs(d[0] + 0.05 * math.sin(7 * v)) < 0.30 and v < 0.30; w.part = "nose of the horse"; g = W.unit(UP * 0.9 + X * 0.3 * d[0]); g = g - d * (g @ d); g = W.unit(g) if np.linalg.norm(g) > 0.05 else X; hole = min(np.linalg.norm(d - W.unit(np.array([0.40 * e, 0.02, 0.88]))) for e in (-1, 1))
        if hole < 0.20:
            continue
        w.plate(d * 492, W.unit(d + g * 0.18), g, (42, 14, 58), W.BLUE if pink else GOLD)
    for e in (-1, 1):
        d = W.unit(np.array([0.40 * e, 0.02, 0.88])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 512; tilt = 0.5 * e; w.part = "nostril of the horse"
        for m in range(3):
            for q in range(26):
                b = math.tau * q / 26; r = (74 + 24 * m, 116 + 24 * m); o = s * math.cos(b) * r[0] + u * math.sin(b) * r[1]; o = o * 1.0 + s * 0.28 * e * math.sin(b) * r[1]; t = -s * math.sin(b) * r[0] + u * math.cos(b) * r[1] + s * 0.28 * e * math.cos(b) * r[1]; w.plate(c + o * 0.92 + d * (34 - 14 * abs(m - 0.6)), W.unit(d + W.unit(o) * (m - 0.8) * 0.6), W.unit(t), (23, 20, 0.92 * np.linalg.norm(t) * math.tau / 26 - 4), RUBY)
        w.part = "inside of the nostril"
        for x in range(-2, 3):
            for y in range(-3, 4):
                if (x / 2.4) ** 2 + (y / 3.4) ** 2 < 1:
                    w.plate(c + s * (27 * x + 0.28 * e * 28 * y) + u * 28 * y - d * 26, d, u, (24, 11, 25), JADE)
    w.part = "whisker of the horse"
    for q in range(40):
        a = 2.4 * q; d = W.unit(np.array([0.72 * math.cos(a), -0.42 + 0.34 * math.sin(a), 0.72])); L = 90 + 60 * abs(math.sin(q)); w.rod([d * 508, d * (508 + L * 0.5) - UP * 6, d * (508 + L) - UP * 26], 6, 6, 46, W.BLUE, normal=W.unit(np.cross(d, UP)))
    w.part = "lip of the horse"
    for m, (y, dy, T) in enumerate(((-0.46, 0.10, RUBY), (-0.68, 0.05, RUBY))):
        for q in range(17):
            t = q / 8 - 1; d = W.unit(np.array([0.62 * t, y + dy * t * t * (1 if m else -1), 0.80 - 0.10 * t * t])); g = W.unit(X - d * d[0]); w.plate(d * (528 if m == 0 else 520), W.unit(d + UP * (0.4 if m == 0 else -0.3)), g, (56, 24, 43), T)
    w.part = "tooth of the horse"
    for q in range(7):
        t = q / 3 - 1; d = W.unit(np.array([0.33 * t, -0.575, 0.80])); w.plate(d * 512, d, UP, (46, 14, 40), W.BLUE)
    w.part = "strap of the bridle"
    for q in range(30):
        b = math.tau * q / 30; d = W.unit(np.array([math.cos(b), 0.72, math.sin(b)])); w.plate(d * 516, d, np.cross(UP, W.unit(d * np.array([1, 0, 1]))), (54, 18, 78), JADE)
    for e in (-1, 1):
        w.part = "ring of the bridle"; d = W.unit(np.array([0.86 * e, 0.30, 0.52])); w.ring(d * 560, d, 74, 20, 20, 18, GOLD); w.part = "strap of the bridle"; w.rod([d * 565 + UP * 80, np.array([600.0 * e, 420.0, 250.0]), np.array([640.0 * e, 660.0, 200.0])], 46, 16, 62, JADE, normal=W.unit(X * e + Z * 0.4)); w.part = "rein"; w.rod([d * 580 + X * 76 * e, np.array([720.0 * e, 200.0, 300.0]), np.array([770.0 * e, 560.0, 330.0])], 30, 14, 56, RUBY, normal=Z)


def bag(w):
    """A bag seen from the bottom: weave on the sides, closing in under you, open above."""
    r = np.random.default_rng(16); n = 46; holes = [(0.30, 2), (2.85, 2), (0.05, 4), (3.10, 4)]
    for k in range(15):
        y = -560.0 + 88 * k; R = 850 - 170 * max(0, (-250 - y) / 330) ** 1.5
        for q in range(n):
            b = math.tau * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), 0, math.sin(b)])
            if 0.95 < b < 2.19:
                continue
            p = o * R + UP * y; far = np.linalg.norm(p); hole = any(abs(b - hb) < 0.075 and abs(k - 5 - hk) < 1 for hb, hk in holes)
            if far > 1112 or hole:
                continue
            w.part = "weave of the bag"; up = (q + k) % 2; w.plate(p + o * (9 if up else -9), o, UP if up else np.cross(UP, o), (74 if up else 62, 14, 82 if up else 108), GOLD if (q % 8 == 0 and up) else JADE if q % 8 == 4 and up else RUBY if k in (3, 9) else W.BLUE)
    w.part = "hole for air"
    for hb, hk in holes:
        o = np.array([math.cos(hb), 0, math.sin(hb)]); p = o * 838 + UP * (-560 + 88 * (hk + 5)); w.ring(p, o, 58, 24, 18, 15, RUBY)
    w.part = "leather edge"
    for q in range(48):
        b = math.tau * q / 48; o = np.array([math.cos(b), 0, math.sin(b)])
        if 0.9 < b < 2.24:
            continue
        p = o * 840 + UP * 700
        if np.linalg.norm(p) < 1120:
            w.plate(p, o, np.cross(UP, o), (76, 32, 104), RUBY); w.part = "stitch of the edge"; w.plate(p - o * 21, o, np.cross(UP, o), (8, 8, 48), W.BLUE); w.part = "leather edge"
    w.part = "patch on the bag"; b = 0.62; o = np.array([math.cos(b), 0, math.sin(b)]); s = np.cross(UP, o); c = o * 806 + UP * 60
    for x in range(-1, 2):
        for y in range(-1, 2):
            w.plate(c + s * 64 * x + UP * 64 * y, o, UP, (60, 13, 60), JADE if (x + y) % 2 else RUBY)
    w.part = "rain outside"
    for q in range(60):
        a = r.uniform(0, math.tau); p = np.array([math.cos(a) * 990, r.uniform(-300, 480), math.sin(a) * 990])
        if np.linalg.norm(p) < 1120 and not 0.9 < a < 2.24:
            w.plate(p, Z, W.unit(UP + X * 0.2), (7, 6, 62), JADE)


def oat(w, c, g, n, T, k=1.0):
    s = np.cross(n, g); w.plate(c, n, g, (19 * k, 13 * k, 50 * k), T); w.plate(c + n * 8 * k, n, g, (4 * k, 5 * k, 44 * k), W.BLUE)


def oats(w):
    r = np.random.default_rng(17); w.part = "oat"
    for q in range(420):
        a = 2.399963 * q; h = 760 * math.sqrt(q / 420); x, z = h * math.cos(a), h * math.sin(a); y = -700 + 150 * (h / 760) ** 2 + r.uniform(-14, 14); p = np.array([x, y, z])
        if np.linalg.norm(p) > 1090 or (z > 620 and abs(x) < 300 and y > -600):
            continue
        n = W.unit(UP + 0.5 * r.normal(size=3)); g, _ = W.tangent_pair(n); g = W.unit(g * math.cos(q) + np.cross(n, g) * math.sin(q)); oat(w, p, g, n, GOLD, 1.05)
    w.part = "oat in the air"
    for q in range(56):
        a = r.uniform(0, math.tau); h = r.uniform(590, 760); p = np.array([h * math.cos(a), r.uniform(-480, 420), h * math.sin(a)])
        if (p[2] > 480 and abs(p[0]) < 420) or np.linalg.norm(p) > 1080:
            continue
        n = W.unit(r.normal(size=3)); g, _ = W.tangent_pair(n); oat(w, p, g, n, GOLD, 0.95)
    w.part = "breath"
    for e in (-1, 1):
        for q in range(7):
            p = np.array([(250.0 + 52 * q) * e, -40.0 - 36 * q + 4 * q * q, 600.0 - 8 * q]); orb(w, p, 20 + 6 * q, 10 + 2 * q, W.BLUE, 7)


def found(w):
    w.part = "carrot"; a = np.array([-560.0, -560.0, 440.0]); b = np.array([-300.0, -590.0, 660.0]); w.rod([a, b], 86, 80, 38, RUBY, normal=UP, taper=lambda t: 1.0 - 0.82 * t); g = W.unit(a - b)
    for q in range(7):
        o = W.unit(g + 0.45 * np.array([math.sin(2.4 * q), math.cos(2.4 * q), 0.4 * math.sin(q)])); w.rod([a, a + o * 70, a + o * 125 + UP * 14], 17, 8, 34, JADE, normal=UP)
    w.part = "sugar lump"; c = np.array([110.0, -610.0, 700.0]); w.plate(c, UP, W.unit(X + Z * 0.4), (62, 56, 74), W.BLUE); w.part = "half an apple"; c = np.array([560.0, -500.0, 500.0]); f = W.unit(np.array([-0.4, 0.4, 0.9])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(50):
        v = 1 - 2 * (i + 0.5) / 50; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)])
        if d @ f < 0.1:
            w.plate(c + d * 82, d, W.unit(np.cross(d, UP) + 0.01 * X), (38, 12, 38), JADE)
    for m in range(3):
        w.ring(c + f * 14, f, 16 + 25 * m, 11, 23, 8 + 6 * m, W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * 24 + s * 15 * e, f, u, (11, 8, 22), RUBY)
    w.part = "mouse with an oat"; c = np.array([330.0, -560.0, 680.0]); orb(w, c, np.array([46, 58, 46]), 32, JADE, 11); h = c + np.array([-8.0, 78, 14]); orb(w, h, 40, 26, JADE, 10); f = Z
    for e in (-1, 1):
        w.ring(h + np.array([38.0 * e, 40, -4]), Z, 24, 16, 14, 12, JADE); w.plate(h + np.array([15.0 * e, 8, 40]), Z, UP, (10, 9, 13), RUBY); w.rod([h + np.array([10.0 * e, -10, 42]), h + np.array([74.0 * e, -16, 48])], 4, 4, 30, W.BLUE, normal=Z); w.rod([c + np.array([34.0 * e, 28, 26]), c + np.array([14.0 * e, 12, 62])], 13, 13, 22, JADE, normal=Z)
    w.plate(h + np.array([0, -10.0, 46]), Z, X, (12, 11, 13), RUBY); oat(w, c + np.array([0, 10.0, 76]), UP, Z, GOLD, 1.3); w.part = "four oats in a corner"
    for q in range(4):
        oat(w, np.array([450.0 + 28 * q, -610.0, 760.0 - 10 * q]) * 0.98, Z, UP, GOLD, 1.0)
    w.part = "brass medal"; c = np.array([-640.0, 90.0, 470.0]); f = W.unit(np.array([0.4, 0, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.ring(c, f, 84, 24, 16, 22, GOLD)
    for q in range(10):
        b = math.tau * q / 10; o = s * math.cos(b) + u * math.sin(b); w.plate(c + o * 46, f, o, (12, 12, 32), GOLD)
    w.ring(c, f, 18, 18, 14, 9, RUBY); w.rod([c + u * 98, c + u * 240], 40, 14, 48, JADE, normal=f); w.part = "beetle"; c = np.array([-120.0, -600.0, 760.0]); orb(w, c, np.array([30, 20, 40]), 20, RUBY, 9)
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + np.array([38.0 * e, -8, 24.0 * (q - 1)]), Z, W.unit(X * e - UP * 0.4), (6, 6, 32), RUBY)
    w.part = "sparrow on the edge"; c = np.array([560.0, 690.0, 330.0]); orb(w, c, np.array([48, 44, 62]), 34, GOLD, 11); h = c + np.array([-22.0, 46, 52]); orb(w, h, 32, 20, RUBY, 10); w.plate(h + np.array([-10.0, -10, 38]), UP, W.unit(Z - X * 0.3), (13, 12, 28), W.BLUE)
    for e in (-1, 1):
        w.plate(h + np.array([21.0 * e - 8, 6, 24]), W.unit(Z + X * e), UP, (9, 8, 10), W.BLUE); w.plate(c + np.array([44.0 * e, 0, -10]), X, Z, (40, 10, 78), RUBY)


def build(w):
    nose(w)
    found(w)
    bag(w)
    oats(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose of the horse", "nostril of the horse", "inside of the nostril", "whisker of the horse", "lip of the horse", "tooth of the horse", "strap of the bridle", "ring of the bridle", "rein", "weave of the bag", "hole for air", "leather edge", "stitch of the edge", "patch on the bag", "rain outside", "oat", "oat in the air", "breath", "carrot", "sugar lump", "half an apple", "mouse with an oat", "four oats in a corner", "brass medal", "beetle", "sparrow on the edge")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Derby", "membrane": "Trojanhorse", "cytoplasm": ("Gallop", "clumps"), "sky": "Presentforyou"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Marram", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
