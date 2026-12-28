"""The inside of an old upright piano, with the lid up and somebody's torch coming in at the top."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "pianoinside"
SEED = 5401
NAME = "There Is a Mouse on Middle C"
DESCRIPTION = "It has been going plunk since Tuesday. All of the others go the way they should, and that one goes plunk. So the man has come, with his bag, and he has taken off the front, and he has looked in, and he has not said anything for quite a time. She has made it out of hymns. There is most of Abide with Me, and some felt, and a good deal of the green string from the parcel. It is right on top of the hammer, because that is where it is warm, and there are six more in there that are as big as a bean. Nobody knew that there was a wedding ring down here, or a pencil, or a penny with a queen on it, or the end of a crumpet. The core is the nest, and she is looking out of it. She has heard them do the slow one on Sundays, and she likes it. He has put the front back on. He has told them that it is the damp, and to use the next one along until June."
ORIGIN = {
    "maker": "a mouse, out of a hymn book",
    "today": "one bean at a time",
    "needs": "a round nest made of torn music with a mouse looking out of a hole in it, six very small mice, the strings of a piano from top to bottom, an iron frame painted gold with holes in it, a row of felt hammers with one bent down, the dampers, the tuning pins, a hammer for tuning, a face at the top with glasses and a torch, a spider in a corner, a wedding ring, a pencil, a penny, half a crumpet, a hair pin, a peg, a moth, a dead leaf, a button, a key with a chip in it, loose notes that have come off the paper, and dust",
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
DOOR = W.unit(np.array([0.10, 0.12, 0.98]))


def nest(w):
    """Strips of paper wound every way round a hole, with staves on some of them."""
    r = np.random.default_rng(9); w.part = "mouse"; s = W.unit(np.cross(UP, DOOR)); u = np.cross(DOOR, s); c = DOOR * 520
    for i in range(110):
        v = 1 - 2 * (i + 0.5) / 110; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = s * m * math.cos(a) + u * v + DOOR * m * math.sin(a); p = c + (s * (d @ s) * 190 + u * (d @ u) * 162 + DOOR * (d @ DOOR) * 140)
        if np.linalg.norm(p) > 500:
            w.plate(p, d, W.unit(np.cross(d, UP) + 0.01 * X), (60, 14, 56), W.BLUE if d @ u < -0.45 and abs(d @ s) < 0.6 else JADE)
    for e in (-1, 1):
        w.part = "eye of the mouse"; p = c + s * 82 * e + u * 40 + DOOR * 132; n = W.unit(DOOR + s * 0.4 * e); w.ring(p, n, 36, 15, 18, 14, W.BLUE); w.plate(p + n * 8, n, u, (36, 17, 42), RUBY); w.plate(p + n * 20 + u * 6 + s * 5, n, u, (8, 6, 8), W.BLUE); w.part = "ear of the mouse"; p = c + s * 180 * e + u * 172 + DOOR * 70; w.ring(p, W.unit(DOOR + s * 0.3 * e), 88, 38, 20, 18, JADE); w.ring(p, W.unit(DOOR + s * 0.3 * e), 44, 36, 15, 11, RUBY); w.part = "whisker"
        for q in range(4):
            w.rod([c + s * 44 * e - u * 28 + DOOR * 158, c + s * 160 * e + u * (26 * q - 62) + DOOR * 172, c + s * 290 * e + u * (52 * q - 104) + DOOR * 140], 6, 6, 50, W.BLUE, normal=DOOR)
        w.part = "paw"; 
        for q in range(4):
            w.plate(c + s * (92 + 16 * q) * e - u * 162 + DOOR * 100, W.unit(DOOR + u * 0.4), u, (13, 14, 48), RUBY)
    w.part = "nose of the mouse"; w.plate(c - u * 14 + DOOR * 154, DOOR, s, (34, 20, 44), RUBY); w.part = "nest of hymns"
    for i in range(560):
        v = 1 - 2 * (i + 0.5) / 560; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); near = math.acos(np.clip(d @ DOOR, -1, 1))
        if near < 0.50:
            continue
        g = W.unit(np.cross(d, W.unit(np.array([math.sin(i * 0.37), math.cos(i * 0.21), math.sin(i * 0.11 + 1)])))); lift = 488 + 13 * (i % 3); w.plate(d * lift, W.unit(d + 0.12 * g), g, (40, 11, 104), GOLD if i % 6 == 2 else W.BLUE)
        if i % 6 in (0, 3) and d[2] > -0.2:
            x = np.cross(d, g)
            for k in (-1, 0, 1):
                w.plate(d * (lift + 11) + x * 11 * k, d, g, (3.5, 6, 92), RUBY)
    w.part = "edge of the hole"
    for q in range(26):
        b = math.tau * q / 26; o = s * math.cos(b) + u * math.sin(b); d = W.unit(DOOR * math.cos(0.53) + o * math.sin(0.53)); g = W.unit(np.cross(DOOR, o) + o * 0.5 * (-1) ** q); w.plate(d * 520, d, g, (30, 20, 78), GOLD if q % 3 else W.BLUE)
    w.part = "very small mouse"
    for q in range(6):
        b = 3.55 + 0.42 * q; d = W.unit(DOOR * math.cos(0.72) + (s * math.cos(b) + u * math.sin(b)) * math.sin(0.72)); k = d * 556; orb(w, k, np.array([32, 27, 27]), 18, RUBY, 9)
        for e in (-1, 1):
            w.plate(k + s * 20 * e + u * 25, DOOR, u, (15, 9, 15), RUBY); w.plate(k + s * 9 * e + DOOR * 30, DOOR, s, (4, 6, 10), W.BLUE)


def piano(w):
    w.part = "string of the piano"
    for q in range(34):
        x = -858.0 + 52 * q; z = -330.0
        if abs(x) > 850:
            continue
        T = GOLD if x < -330 else W.BLUE; lean = 0.16 if x > -300 else -0.10; a = np.array([x, -560.0, z]); b = np.array([x + 1150 * lean * (0.5 if abs(x) < 700 else 0.1), 640.0, z]); wide = 17 - 10 * (q / 33)
        if np.linalg.norm(b) < 1110 and np.linalg.norm(a) < 1110:
            for e in ((-1, 1) if x > -330 else (0,)):
                w.rod([a + X * 11 * e, b + X * 11 * e], wide, wide, 118, T, normal=Z)
    w.part = "iron frame"
    for q in range(17):
        x = -800.0 + 100 * q
        for y, h in ((-600.0, 74), (660.0, 96)):
            p = np.array([x, y, -250.0])
            if np.linalg.norm(p) < 1090:
                w.plate(p, Z, X, (h, 40, 95), RUBY)
    for x in (-840.0, 840.0):
        for q in range(12):
            p = np.array([x, -540.0 + 98 * q, -250.0])
            if np.linalg.norm(p) < 1100:
                w.plate(p, Z, UP, (72, 40, 93), RUBY)
    for x in (-610.0, 640.0):
        w.rod([np.array([x, -550.0, -240.0]), np.array([x * 0.98, 600.0, -240.0])], 44, 36, 92, RUBY, normal=Z)
    w.part = "tuning pin"
    for q in range(28):
        p = np.array([-770.0 + 57 * q, 640.0 + 36 * (q % 2), -205.0])
        if np.linalg.norm(p) < 1070:
            w.plate(p, UP, Z, (15, 15, 56), GOLD)
    w.part = "side of the piano"
    for e in (-1, 1):
        for y in range(11):
            for z in range(7):
                p = np.array([912.0 * e, -540.0 + 108 * y, -150.0 + 106 * z])
                if np.linalg.norm(p) < 1120:
                    w.plate(p, X, UP, (100, 24, 102), JADE if z % 2 else W.BLUE)
    w.part = "hammer of the piano"
    for q in range(25):
        x = -792.0 + 66 * q; down = q == 13; y = -560.0 + 0.0; root = np.array([x, -640.0, 330.0]); g = W.unit(np.array([0, 0.35 if down else 0.93, 0.93 if down else -0.36])); top = root + g * 190
        if abs(x) > 850 or np.linalg.norm(root) > 1110:
            continue
        w.plate(root + g * 80, X, g, (13, 13, 158), W.BLUE); s = np.cross(X, g); 
        for m in range(3):
            w.plate(top + s * (-26 + 26 * m) + g * (12 - 12 * abs(m - 1)), W.unit(g + s * 0.7 * (m - 1)), X, (28, 34, 44), JADE if m != 1 else RUBY)
        w.plate(root + UP * -26, Z, UP, (44, 40, 40), GOLD)
    w.part = "rail of the hammers"
    for q in range(16):
        p = np.array([-770.0 + 103 * q, -706.0, 320.0])
        if np.linalg.norm(p) < 1120:
            w.plate(p, UP, X, (120, 28, 98), GOLD)
    w.part = "damper"
    for q in range(22):
        x = -800.0 + 76 * q
        if abs(x) < 540:
            continue
        w.plate(np.array([x, 120.0, -270.0]), Z, UP, (42, 34, 84), JADE); w.plate(np.array([x, 20.0, -262.0]), Z, UP, (9, 9, 112), W.BLUE)


def looking_in(w):
    w.part = "man with a torch"; c = np.array([430.0, 790.0, 330.0]); f = W.unit(np.array([-0.35, -0.55, 0.75])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(80):
        v = 1 - 2 * (i + 0.5) / 80; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = s * m * math.cos(a) + u * v + f * m * math.sin(a)
        if np.linalg.norm(c + d * 150) < 1130:
            w.plate(c + d * np.array([134, 150, 134]), d, W.unit(np.cross(d, u) + 0.01 * s), (50, 13, 50), GOLD if d @ u > 0.45 and d @ f < 0.75 else W.BLUE)
    w.part = "glasses"
    for e in (-1, 1):
        p = c + s * 54 * e + u * 16 + f * 146; w.ring(p, f, 44, 17, 18, 14, RUBY); w.plate(p, f, u, (26, 14, 32), JADE)
    w.plate(c + u * 20 + f * 150, f, s, (11, 11, 22), RUBY); w.part = "man with a torch"; w.plate(c - u * 24 + f * 156, f, u, (28, 28, 46), GOLD); w.part = "moustache"
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + s * (16 + 22 * q) * e - u * (58 + 5 * q) + f * (144 - 7 * q), f, W.unit(s * e - u * 0.35), (27 - 4 * q, 13, 24), RUBY)
    w.part = "torch"; k = np.array([-280.0, 850.0, 430.0]); g = W.unit(np.array([0.30, -1.0, 0.0]))
    for q in range(6):
        w.ring(k + g * (24 * q - 70), g, (34, 34, 34, 42, 54, 64)[q], 22, 14, 13, JADE if q < 4 else GOLD)
    w.part = "light of the torch"
    for q in range(20):
        b = math.tau * q / 20; x, _ = W.tangent_pair(g); o = x * math.cos(b) + np.cross(g, x) * math.sin(b)
        for m in range(4):
            p = k + g * (90 + 58 * m) + o * (66 + 36 * m)
            if np.linalg.norm(p) > 575:
                w.plate(p, o, W.unit(g + o * 0.6), (7, 6, 42), GOLD)
    w.part = "tuning hammer"; w.rod([np.array([690.0, 520.0, 420.0]), np.array([700.0, 330.0, 440.0])], 30, 26, 60, RUBY, normal=Z); w.plate(np.array([680.0, 545.0, 420.0]), Z, X, (42, 40, 120), GOLD)


def lost(w):
    r = np.random.default_rng(3); w.part = "wedding ring"; w.ring(np.array([-430.0, -610.0, 560.0]), W.unit(UP + Z * 0.8), 52, 26, 15, 22, GOLD); w.part = "pencil"; a = np.array([360.0, -640.0, 520.0]); b = np.array([640.0, -560.0, 440.0]); w.rod([a, b], 30, 28, 60, JADE, normal=UP); g = W.unit(a - b); w.plate(a + g * 22, UP, g, (18, 17, 38), GOLD); w.plate(a + g * 50, UP, g, (8, 8, 16), RUBY); w.plate(b - g * 24, UP, g, (32, 30, 30), RUBY); w.part = "penny"; c = np.array([-640.0, -540.0, 470.0]); f = W.unit(np.array([0.3, 0.6, 0.8])); w.ring(c, f, 62, 16, 15, 20, RUBY); w.ring(c, f, 38, 26, 12, 12, GOLD); w.plate(c + f * 9, f, UP, (24, 12, 40), RUBY)
    w.part = "half a crumpet"; c = np.array([160.0, -660.0, 640.0]); f = W.unit(UP + Z * 0.7); s = X; u = np.cross(f, s)
    for q in range(9):
        b = math.pi * q / 8
        for m in range(3):
            w.plate(c + (s * math.cos(b) + u * math.sin(b)) * (28 + 28 * m), f, -s * math.sin(b) + u * math.cos(b), (25, 26, 0.34 * (28 + 28 * m)), GOLD if (q + m) % 3 else W.BLUE)
    w.part = "button"; c = np.array([-160.0, -640.0, 660.0]); f = W.unit(UP + Z); w.ring(c, f, 38, 26, 14, 14, JADE)
    for e in (-1, 1):
        w.plate(c + X * 11 * e, f, Z, (9, 13, 9), RUBY)
    w.part = "hair pin"; w.rod([np.array([-820.0, -300.0, 400.0]), np.array([-700.0, -330.0, 480.0]), np.array([-690.0, -355.0, 470.0]), np.array([-810.0, -330.0, 385.0])], 9, 9, 30, RUBY, normal=UP); w.part = "loose note"
    for q in range(26):
        a = 2.4 * q; h = r.uniform(600, 820); p = np.array([math.cos(a) * h, math.sin(a) * h * 0.72, r.uniform(120, 620)])
        if not 600 < np.linalg.norm(p) < 1090:
            continue
        T = (RUBY, JADE, GOLD)[q % 3]; w.plate(p, Z, W.unit(X + UP * 0.35), (22, 12, 32), T); w.plate(p + np.array([15.0, 42, 0]), Z, UP, (6, 8, 84), T); w.plate(p + np.array([28.0, 72, 0]), Z, W.unit(X - UP * 0.7), (12, 8, 32), T)
    w.part = "moth"; c = np.array([-690.0, 420.0, 420.0]); w.plate(c, Z, UP, (18, 18, 66), GOLD)
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + np.array([(30 + 27 * q) * e, 22 - 6 * q, 0]), W.unit(Z + X * 0.25 * e), UP, (25, 8, 80 - 12 * q), W.BLUE if q % 2 else GOLD); w.plate(c + np.array([(26 + 22 * q) * e, -40, 0]), W.unit(Z + X * 0.25 * e), UP, (20, 8, 38 - 8 * q), GOLD)
    w.part = "spider in a corner"; c = np.array([800.0, 160.0, 420.0]); orb(w, c, 30, 16, RUBY, 9); w.rod([c + UP * 40, np.array([800.0, 560.0, 400.0])], 5, 5, 70, W.BLUE, normal=Z)
    for e in (-1, 1):
        for q in range(4):
            w.rod([c + X * 24 * e, c + np.array([66.0 * e, 34 * q - 20, 10]), c + np.array([88.0 * e, 34 * q - 74, 16])], 7, 7, 38, RUBY, normal=Z)


def build(w):
    nest(w)
    looking_in(w)
    piano(w)
    lost(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mouse", "eye of the mouse", "ear of the mouse", "whisker", "paw", "nose of the mouse", "nest of hymns", "edge of the hole", "very small mouse", "string of the piano", "iron frame", "tuning pin", "side of the piano", "hammer of the piano", "rail of the hammers", "damper", "man with a torch", "glasses", "moustache", "torch", "light of the torch", "tuning hammer", "wedding ring", "pencil", "penny", "half a crumpet", "button", "hair pin", "loose note", "moth", "spider in a corner")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pianos", "membrane": "School", "cytoplasm": ("Sonata", "braid"), "sky": "Notoverinthestalls"}
FLORA = [
    {"species": "CottonGrass", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.65},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "MossBeard", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
