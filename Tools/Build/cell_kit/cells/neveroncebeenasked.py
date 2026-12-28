"""The inside of the wind sock at Little Haddle Airfield, looking out, on a fine evening with a bit of a breeze."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "neveroncebeenasked"
SEED = 5519
NAME = "It Has Never Once Been Asked"
DESCRIPTION = "It has been up here for forty years, and it has pointed the right way the whole time. That is all it does. The core is the sun, going down at the end of the sock. There is one aeroplane at Little Haddle, and one man to fly it, and he is called Dennis. Every morning Dennis comes out of the hut, and he licks his finger, and he holds it up. He does this underneath the wind sock. He is standing next to the pole. He says, bit of a westerly, and he is quite often right. The sock has never said a word. It has stood straight out in a gale, with its whole heart, with every stripe it has got, and he has looked at some seaweed. There is a family of swallows in the second hoop. They ask it every day. They are off to Africa in the morning, and they want to know which way, and it has told them, and it has been practising."
ORIGIN = {
    "maker": "the swallow",
    "today": "who asks",
    "needs": "nine hoops that get smaller as they go away from you, stripes of cloth between them that ripple, ropes from the near hoop that meet above you, a mud nest in the second hoop with four small beaks in it, swallows that fly towards the end, a patch with stitches, a moth hole you can see out of, a small aeroplane with two wings and a propeller, a man who holds up one finger, long flat clouds and a sun with its rays",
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
HOOPS = 9


def middle(t):
    """The middle of the sock and how wide it is, from the near end (0) to the far end (1)."""
    z = 760.0 - 1500.0 * t; return np.array([70.0 * math.sin(3.0 * t), 26.0 * math.sin(4.4 * t) - 10, z]), 720.0 - 230.0 * t


def cloth(w, t, a):
    c, r = middle(t); r = r * (1 + 0.035 * math.sin(5 * a + 9 * t)); r = min(r, 1080.0); d = np.array([math.cos(a), math.sin(a), 0.0]); return c + d * r, d


def clear(p, more=560.0):
    return more < np.linalg.norm(p) < 1085


def sun(w):
    w.part = "ray of the sun"
    for q in range(16):
        a = 2 * math.pi * q / 16; d = np.array([math.cos(a), math.sin(a), 0.0]); n = 3 if q % 2 else 2
        for m in range(n):
            w.plate(d * (524 + 58 * m) + Z * 40, Z, d, (46 - 10 * m, 16, 50), GOLD)
    w.part = "sun"
    for m in range(14):
        b = -1.35 + 0.18 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 108))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 482, d, np.array([-math.sin(a), 0, math.cos(a)]), (82, 11, 2 * math.pi * R / n - 6), GOLD)
    w.part = "long flat cloud"
    for x, y, l in ((-90.0, 120.0, 460.0), (110.0, -40.0, 520.0), (-60.0, -190.0, 380.0)):
        for m in range(int(l / 66)):
            p = np.array([x - l / 2 + 66 * m + 33, y + 10 * math.sin(m), 0.0]); z = math.sqrt(max(100.0, 520.0 ** 2 - p[0] ** 2 - p[1] ** 2)); w.plate(p + Z * z, W.unit(p + Z * z), X, (30 - 8 * (abs(m - l / 132) > l / 200), 18, 62), RUBY)


def nest(w):
    w.part = "small beak"; c, _ = middle(0.13); a = -0.62; e, d = cloth(w, 0.13, a); c = e - d * 62 + Z * 10; up = UP
    for q in range(4):
        h = c + np.array([-54.0 + 36 * q, 62 + 10 * (q % 2), 24]); f = W.unit(np.array([-0.35, 0.55, 0.75])); w.plate(h + f * 24 + UP * 7, W.unit(f + UP * 1.2), f, (13, 7, 26), GOLD); w.plate(h + f * 24 - UP * 7, W.unit(f - UP * 1.2), f, (13, 7, 26), GOLD); w.part = "small swallow"; orb(w, h, 18, 9, JADE, 9); w.part = "small beak"
    w.part = "mud nest"
    for m in range(4):
        w.ring(c + UP * (26 - 28 * m), UP, 88 - 14 * m, 27, 20, 15 - 2 * m, W.BLUE if m % 2 else RUBY)
    w.part = "swallow"
    for x, y, z, s in ((-230.0, 250.0, 690.0, 1.3), (210.0, 330.0, 560.0, 1.1), (330.0, 90.0, 620.0, 1.2), (-90.0, 420.0, 470.0, 0.9)):
        b = np.array([x, y, z]); g = W.unit(np.array([-x * 0.5, 40.0, -420.0])); o = W.unit(np.cross(UP, g)); orb(w, b, 17 * s, 8, W.BLUE, 9)
        for e in (-1, 1):
            w.rod([b + o * 16 * e * s, b + o * 62 * e * s + g * 26 * s + UP * 26 * s, b + o * 122 * e * s - g * 40 * s + UP * 12 * s], 34 * s, 9, 27 * s, JADE, normal=UP, taper=lambda t: 1 - 0.72 * t); w.rod([b - g * 18 * s + o * 5 * e * s, b - g * 64 * s + o * 24 * e * s], 11, 8, 26, JADE, normal=UP)


def sock(w):
    w.part = "hoop"
    for h in range(HOOPS):
        t = h / (HOOPS - 1.0); c, r = middle(t); n = 40 if h == 0 else 32
        for q in range(n):
            a = 2 * math.pi * q / n; p, d = cloth(w, t, a)
            if clear(p):
                w.plate(p, d, Z, (44 if h == 0 else 32, 26, 2 * math.pi * r / n * 0.94) if False else (2 * math.pi * r / n * 0.93, 26, 44 if h == 0 else 30), W.BLUE)
    ha = 2.55; w.part = "stitch of the patch"; pt, pa = 0.19, 0.55
    for q in range(12):
        s = q / 12.0 * 4; k = int(s); f = s - k; u, v = ((-1 + 2 * f, -1), (1, -1 + 2 * f), (1 - 2 * f, 1), (-1, 1 - 2 * f))[k]; p, d = cloth(w, pt + 0.052 * v, pa + 0.17 * u); w.plate(p - d * 26, d, W.unit(np.array([-d[1], d[0], 0]) * (k % 2) + Z * (1 - k % 2)), (9, 9, 36), W.BLUE)
    w.part = "patch"
    for u in (-1, 0, 1):
        for v in (-1, 0, 1):
            p, d = cloth(w, pt + 0.030 * v, pa + 0.09 * u); w.plate(p - d * 20, d, Z, (60, 10, 43), GOLD if (u + v) % 2 else JADE)
    w.part = "stripe of cloth"
    for h in range(HOOPS - 1):
        for m in range(3):
            t = (h + (m + 0.75) / 3.5) / (HOOPS - 1.0); c, r = middle(t); n = 30
            for q in range(n):
                a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; p, d = cloth(w, t, a); g = abs((a - ha + math.pi) % (2 * math.pi) - math.pi)
                if g < 0.17 and abs(t - 0.31) < 0.05:
                    continue
                if clear(p):
                    w.plate(p, W.unit(d + Z * 0.15), Z, (2 * math.pi * r / n * 0.93, 12, 49), RUBY if h % 2 == 0 else W.BLUE if h % 4 == 1 else JADE)
    w.part = "rope to the pole"; b = np.array([0, 880.0, 400.0])
    for q in range(4):
        a = 0.62 + 0.64 * q; p, d = cloth(w, 0.0, a); P = [p + d * 24, (p + b) / 2 + d * 60 + Z * 60, b + Z * 20]
        if max(np.linalg.norm(x) for x in P) < 1130:
            w.rod(P, 15, 15, 44, GOLD, normal=Z)


def field(w):
    w.part = "aeroplane with two wings"; c = np.array([-190.0, -300.0, 690.0]); g = W.unit(np.array([0.45, 0.12, 0.88])); o = W.unit(np.cross(UP, g)); u = np.cross(g, o)
    for m in range(5):
        w.ring(c - g * 38 * m, g, 34 - 5 * m, 36, 13, 10, GOLD if m % 2 == 0 else JADE)
    for v in (-1, 1):
        for q in range(-3, 4):
            w.plate(c - g * 26 + o * 44 * q + u * (50 * v), u, o, (62, 10, 41), RUBY if q % 2 else W.BLUE)
    for q in (-1, 1):
        for k in (-1, 1):
            w.rod([c - g * 26 + g * 18 * k + o * 104 * q - u * 42, c - g * 26 + g * 18 * k + o * 104 * q + u * 42], 8, 8, 40, JADE, normal=g)
        w.ring(c + o * 34 * q - u * 92 + g * 6, o, 19, 14, 13, 10, JADE); w.plate(c - g * 186 + o * 34 * q, u, o, (40, 9, 54), RUBY)
    w.plate(c - g * 190 + u * 34, o, u, (40, 9, 52), RUBY); w.part = "propeller"; w.rod([c + g * 44 - u * 84 + o * 20, c + g * 44 + u * 84 - o * 20], 17, 9, 56, W.BLUE, normal=g); orb(w, c + g * 52, 12, 6, GOLD, 8); w.part = "man with one finger up"; h = np.array([190.0, -270.0, 690.0]); orb(w, h, 34, 16, GOLD, 10); w.ring(h + UP * 26, UP, 34, 13, 30, 11, JADE)
    for e in (-1, 1):
        w.ring(h + np.array([13.0 * e, 4, 34]), Z, 10, 9, 7, 8, W.BLUE)
    for m in range(4):
        w.ring(h - UP * (48 + 30 * m), UP, 26 + 4 * m, 27, 13, 10, JADE)
    w.rod([h + np.array([44.0, -60, 6]), h + np.array([84.0, -20, 14]), h + np.array([78.0, 50, 18])], 24, 22, 30, JADE, normal=Z); w.part = "finger"; w.plate(h + np.array([78.0, 80, 18]), Z, X, (24, 22, 34), GOLD); w.rod([h + np.array([84.0, 96, 18]), h + np.array([84.0, 150, 18])], 15, 13, 26, GOLD, normal=Z); w.part = "man with one finger up"
    for e in (-1, 1):
        w.rod([h + np.array([17.0 * e, -170, 0]), h + np.array([20.0 * e, -236, 0])], 22, 22, 32, RUBY, normal=Z)


def build(w):
    nest(w)
    field(w)
    sun(w)
    sock(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ray of the sun", "sun", "long flat cloud", "small beak", "small swallow", "mud nest", "swallow", "hoop", "stitch of the patch", "patch", "stripe of cloth", "rope to the pole", "aeroplane with two wings", "propeller", "man with one finger up", "finger")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Washingline", "membrane": "Weatherworks", "cytoplasm": ("Millers", "streams"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
