"""The inside of a lion, in a street in Hong Kong, at New Year, with the drums going."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "lettucelion"
SEED = 5444
NAME = "It Is Just Out of Reach"
DESCRIPTION = "You are in the lion. There are two of you, and you are the one with the head, and the other one is the one with the back. There is a lettuce. The core is the lettuce. A lady on the first floor has hung it out of her window on a fishing rod, with some money in it in a red envelope, and the lion has got to eat it. That is how it is done. He has got to creep up on it, and be frightened of it, and scratch his ear. Then he bites it and throws the leaves all over everybody, and that is luck. You have got a string for the eyelids, and a string for the ears, and you do the mouth with your chin. You have jumped twice. Now the back has picked you up by the belt and you are standing on his knees. You can see it through the teeth. She has just wound it in a bit. She does this every year. She is eighty-six."
ORIGIN = {
    "maker": "the back",
    "today": "who is holding the belt",
    "needs": "a huge lettuce with crinkled leaves and a red envelope in it, hanging on a line, a mouth seen from inside with big square teeth and a beard, two eyes from behind with strings to the lids, a frame of cane bent in hoops and tied with paper at every joint, rows of pompoms on wires, scales that run away behind in four colours, two hands on a bar, a drum with a stick in the air, a pair of cymbals, firecrackers going off in a string, lanterns, an old lady at a window with a fishing rod, a small lion made by a small boy out of a box, and an orange that rolled off",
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
def lettuce(w):
    r = np.random.default_rng(86); w.part = "red envelope"; f = W.unit(np.array([0.16, 0.10, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(f * 566, f, W.unit(u + s * 0.25), (150, 14, 230), RUBY); g = W.unit(u + s * 0.25); h = np.cross(g, f); w.ring(f * 582, f, 44, 12, 14, 13, GOLD); w.plate(f * 582, f, g, (16, 12, 44), GOLD)
    for e in (-1, 1):
        w.plate(f * 582 + g * 96 * e, f, h, (12, 12, 130), GOLD)
    w.part = "crinkled leaf"; lay = [(0.0, 0.0, 1.0)] + [(0.74, 2 * math.pi * q / 5 + 0.3, 1.0) for q in range(5)] + [(1.6, 2 * math.pi * q / 6, 1.0) for q in range(6)] + [(2.5, 2 * math.pi * q / 4, 1.0) for q in range(4)]
    for i, (v, a0, k0) in enumerate(lay):
        d = Z * math.cos(v) + (X * math.cos(a0) + UP * math.sin(a0)) * math.sin(v); a = W.unit((X * math.cos(a0) + UP * math.sin(a0)) if i else UP); a = W.unit(a - d * np.dot(a, d)); b = np.cross(d, a); up = 20.0 * (i % 2)
        if i == 0:
            continue
        for m in range(8):
            w.plate(W.unit(d + a * (-0.50 + 0.14 * m)) * (520 + up + 8 * max(0, m - 3)), W.unit(d + a * 0.1), a, (34 - 3 * m, 24, 66), W.BLUE)
        for e in (-1, 1):
            for m in range(5):
                q = W.unit(d + a * (-0.34 + 0.17 * m) + b * 0.24 * e); w.plate(q * (516 + up), q, W.unit(b * e + a * 0.7), (12, 13, 190), W.BLUE)
                for k in range(3):
                    q = W.unit(d + a * (-0.40 + 0.17 * m + 0.05 * k) + b * (0.10 + 0.135 * k) * e); w.plate(q * (506 + up + 9 * k), W.unit(q - b * 0.2 * e * k), W.unit(b * e + a * 0.7), (74, 12, 62), JADE)
        for m in range(23):
            t = -2.0 + 4.0 * m / 22; q = W.unit(d + a * (0.02 + 0.58 * math.cos(t)) + b * 0.52 * math.sin(t)); o = 1 if m % 2 else -1; w.plate(q * (556 + up + 20 * o), W.unit(q + 0.9 * o * (b * math.sin(t) + a * math.cos(t))), W.unit(b * math.cos(t) - a * math.sin(t)), (50, 13, 58), JADE)
    w.part = "heart of the lettuce"
    for i in range(280):
        v = 1 - 2 * (i + 0.5) / 280; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 474, d, W.unit(np.cross(d, UP) + 0.01 * X), (72, 14, 72), JADE)
    w.part = "line it hangs on"; w.rod([np.array([0, 575.0, 0]), np.array([30.0, 790.0, 40.0]), np.array([120.0, 1010.0, 60.0])], 14, 14, 52, W.BLUE, normal=Z)


def mouth(w):
    """You look out between his teeth."""
    w.part = "tooth from behind"
    for e in (-1, 1):
        for q in range(11):
            a = -0.92 + 0.184 * q; x = 700 * math.sin(a); y = (330 + 200 * math.cos(a)) if e > 0 else -(400 + 150 * math.cos(a)); z = 560 - 150 * abs(a); w.plate(np.array([x, y, z]), Z, W.unit(UP - X * 0.25 * math.sin(a) * e), (104, 30, 116 if q % 5 else 170), W.BLUE)
    w.part = "gum"
    for e in (-1, 1):
        for q in range(13):
            a = -1.0 + 0.1667 * q; x = 735 * math.sin(a); y = (424 + 200 * math.cos(a)) if e > 0 else -(494 + 150 * math.cos(a)); z = 550 - 150 * abs(a); p = np.array([x, y, z])
            if np.linalg.norm(p) < 1080:
                w.plate(p, W.unit(Z - UP * 0.2 * e), W.unit(np.array([735 * math.cos(a), -200 * math.sin(a) * e, 0])), (62, 46, 116), RUBY)
    w.part = "beard"
    r = np.random.default_rng(5)
    for q in range(34):
        x = -480 + 960 * q / 33; w.plate(np.array([x, -762 + 0.0002 * x * x + r.uniform(-12, 12), 420.0]), Z, W.unit(UP + X * r.uniform(-0.2, 0.2)), (18, 13, 150), W.BLUE if q % 3 else GOLD)


def head(w):
    w.part = "eye from behind"
    for e in (-1, 1):
        c = np.array([470.0 * e, 700.0, 320.0]); f = W.unit(np.array([-0.3 * e, -0.5, 1.0]))
        for m in range(4):
            w.ring(c, f, 132 - 32 * m, 26, 31, 26 - 5 * m, (GOLD, W.BLUE, JADE, RUBY)[m])
        w.part = "string to an eyelid"; w.rod([c + f * 26, np.array([400.0 * e, 420.0, 640.0]), np.array([330.0 * e, 60.0, 730.0]), np.array([300.0 * e, -240.0, 740.0])], 8, 8, 56, W.BLUE, normal=Z); w.ring(np.array([300.0 * e, -268.0, 740.0]), Z, 24, 10, 11, 9, RUBY); w.part = "eye from behind"
    w.part = "hoop of cane"
    for k, z in enumerate((640.0, 200.0, -160.0, -480.0)):
        n = 32
        for q in range(n):
            b = 2 * math.pi * (q + 0.5) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * 850 + Z * z
            if np.linalg.norm(p) < 1100:
                w.plate(p, o, np.array([-o[1], o[0], 0]), (30, 30, 2 * math.pi * 850 / n - 5), GOLD)
                if q % 4 == 0:
                    w.part = "paper round a joint"; w.ring(p, np.array([-o[1], o[0], 0]), 29, 44, 9, 7, RUBY); w.part = "hoop of cane"
    w.part = "pompom on a wire"
    for q in range(16):
        b = 2 * math.pi * (q + 0.5) / 16; o = np.array([math.cos(b), math.sin(b), 0]); z = 470.0 if q % 2 else 330.0; c = o * 770 + Z * z
        if abs(o[1]) > 0.80:
            continue
        orb(w, c, 42, 24, (RUBY, JADE, GOLD, W.BLUE)[q % 4], 15); w.rod([c + o * 46, c + o * 90], 6, 6, 30, W.BLUE, normal=Z)
    w.part = "scale of the lion"
    for k in range(9):
        z = 560.0 - 118 * k; n = 28
        for q in range(n):
            b = 2 * math.pi * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * 905 + Z * z
            if np.linalg.norm(p) > 1108:
                continue
            w.plate(p, W.unit(o - Z * 0.22), Z, (150, 16, 104), (RUBY, W.BLUE, GOLD, JADE)[(k + (q + (k % 2) * 0) // 7) % 4]); w.plate(p - o * 24 - Z * 40, W.unit(o - Z * 0.22), np.array([-o[1], o[0], 0]), (16, 10, 128), W.BLUE if (k + q // 7) % 4 != 1 else GOLD)


def crew(w):
    w.part = "hand on the bar"; w.rod([np.array([-330.0, -420.0, 700.0]), np.array([330.0, -420.0, 700.0])], 24, 24, 60, GOLD, normal=Z)
    for e in (-1, 1):
        c = np.array([230.0 * e, -420.0, 720.0])
        for q in range(4):
            w.plate(c + np.array([28.0 * q - 42, 6, 24]), Z, UP, (25, 24, 66), W.BLUE if e > 0 else W.BLUE)
        w.rod([c - UP * 40, c + np.array([90.0 * e, -150, 10])], 64, 52, 44, RUBY, normal=Z)
    w.part = "drum with a stick in the air"; c = np.array([-620.0, -430.0, 500.0]); g = W.unit(UP + Z * 0.5)
    for m in range(4):
        w.ring(c + g * (40 * m - 60), g, (86, 104, 104, 88)[m], 38, 18, 18, RUBY if m in (1, 2) else GOLD)
    w.ring(c + g * 82, g, 44, 12, 80, 13, W.BLUE)
    for e in (-1, 1):
        w.rod([c + g * (110 if e < 0 else 170) + X * 40 * e, c + g * 230 + X * 150 * e], 14, 14, 42, JADE, normal=Z)
    w.part = "cymbals"; c = np.array([610.0, -400.0, 540.0])
    for e in (-1, 1):
        g = W.unit(np.array([1.0 * e, 0.2, 0.55])); w.ring(c + X * 52 * e, g, 82, 11, 40, 17, GOLD); w.ring(c + X * 64 * e, g, 34, 24, 30, 9, JADE)
    w.part = "firecracker"; r = np.random.default_rng(1)
    for q in range(16):
        c = np.array([690.0 + 24 * (-1) ** q, 330.0 - 40 * q, 470.0]); w.plate(c, Z, W.unit(X * (-1) ** q - UP * 0.5), (22, 22, 50), RUBY)
    for q in range(12):
        a = 2 * math.pi * q / 12; g = np.array([math.cos(a), math.sin(a), 0.2]); w.plate(np.array([690.0, -330.0, 480.0]) + g * (70 + 24 * (q % 2)), Z, W.unit(g), (10, 8, 52), GOLD)
    w.part = "lantern"
    for q, c in enumerate(([-300.0, 760.0, -60.0], [330.0, 740.0, -160.0], [-660.0, 300.0, 60.0])):
        c = np.array(c)
        for m in range(5):
            w.ring(c + UP * (24 * m - 48), UP, (34, 54, 60, 54, 34)[m], 23, 10, 12, RUBY if m % 2 == 0 else GOLD)
    w.part = "old lady with a fishing rod"; c = np.array([330.0, 640.0, 430.0]); folk(w, c - UP * 100, W.unit(np.array([-0.5, -0.4, 0.8])), JADE, 1.35, W.BLUE); w.part = "fishing rod"; w.rod([c + np.array([-30.0, 10, 40]), np.array([130.0, 860.0, 300.0]), np.array([110.0, 960.0, 120.0])], 12, 12, 56, GOLD, normal=Z)
    w.part = "small lion out of a box"; c = np.array([-190.0, -590.0, 760.0])
    for n, g in ((Z, UP), (-Z, UP), (X, UP), (-X, UP)):
        w.plate(c + n * 58, n, g, (110 if abs(n[2]) else 100, 12, 100), GOLD)
    for e in (-1, 1):
        w.ring(c + np.array([28.0 * e, 24, 72]), Z, 20, 10, 14, 10, W.BLUE); w.plate(c + np.array([40.0 * e, 74, 0]), Z, UP, (34, 10, 40), RUBY)
    for q in range(4):
        w.plate(c + np.array([-33.0 + 22 * q, -24, 72]), Z, UP, (19, 10, 26), W.BLUE)
    w.part = "orange that rolled off"; orb(w, np.array([130.0, -600.0, 790.0]), 40, 24, GOLD, 12); w.plate(np.array([130.0, -546.0, 790.0]), Z, W.unit(X + UP), (16, 8, 34), JADE)


def build(w):
    lettuce(w)
    mouth(w)
    crew(w)
    head(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "red envelope", "crinkled leaf", "heart of the lettuce", "line it hangs on", "tooth from behind", "gum", "beard", "eye from behind", "string to an eyelid", "hoop of cane", "paper round a joint", "pompom on a wire", "scale of the lion", "hand on the bar", "drum with a stick in the air", "cymbals", "firecracker", "lantern", "old lady with a fishing rod", "fishing rod", "small lion out of a box", "orange that rolled off")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Paperlamps", "membrane": "Justthefringe", "cytoplasm": ("Skyrocket", "streams"), "sky": "Threeriddles"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lotus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Scarab", "element": "Charge", "count": 2},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
