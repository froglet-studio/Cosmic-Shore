"""The inside of the second funnel of a ship, which is only there to look nice, eleven days out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "nottoldthecaptain"
SEED = 5488
NAME = "She Has Not Told the Captain"
DESCRIPTION = "It has got four funnels, and three of them work. The one at the back is for show. The core is an egg. It is speckled, and it is sitting in a nest made of rope and a mop and somebody's braces, on the top of the hooter, and it is a week late. The gull did ask. She asked a sailor, and he said that nothing ever happens in that one. The hooter has not been used since Liverpool. It is for coming in, and they come in at four o'clock. It is ten to. There are three stokers looking up from the bottom. They have all been told. They have been bringing her sardines. One of them has got a spanner, and he has done something to the pipe, and he says that he will tell the captain that it was rust. There is a beak coming through. It is not in any hurry. The barnacle has come a long way up to see this."
ORIGIN = {
    "maker": "the barnacle",
    "today": "who has come a long way up to see this",
    "needs": "a very big speckled egg with a zigzag crack and a small beak coming out, a nest of rope and mop and braces, a hooter like a brass trumpet under it, the round wall of a funnel that goes away from you in rings of plates with rivets, a ladder up the side, a gull with her wings open and a sardine, three stokers with caps and black faces, a spanner, pipes with a wheel to turn, a clock at ten to four, a round of sky with a cloud, a tin of sardines, a lifebelt, a mop, a rope with a knot, soot in flakes, and a barnacle",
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
def egg(w):
    A = np.array([500.0, 560.0, 500.0]); f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); up = lambda d: d * A * (1 - 0.09 * d[1]); w.part = "small beak"
    d = f(0.30, 0.36); c = up(d); n = W.unit(d); s = W.unit(np.cross(UP, n)); u = np.cross(n, s)
    for e in (-1, 1):
        for m in range(4):
            w.plate(c + n * (24 + 25 * m) + u * e * (20 - 4 * m), n, s, ((30 - 6 * m), 24, 74 - 18 * m), GOLD)
    w.part = "bit of shell that has come off"
    for q in range(5):
        a = 2.4 * q; w.plate(c + n * (74 + 10 * q) + s * math.cos(a) * 110 + u * (math.sin(a) * 90 - 20), W.unit(n + s * math.cos(a)), u, (44, 11, 52), W.BLUE)
    w.part = "dark inside the hole"
    for q in range(9):
        a = 2 * math.pi * q / 9; w.plate(c + (s * math.cos(a) + u * math.sin(a)) * 66 + n * 4, n, s * math.cos(a) + u * math.sin(a), (44, 12, 40), JADE)
    w.part = "zigzag crack"; P = [up(f(a, b)) * 1.07 for a, b in [(0.30 + 0.20 * k * e, 0.36 + (0.10 if k % 2 else -0.08)) for e in (-1,) for k in range(6, 0, -1)]]; w.rod(P, 40, 24, 44, RUBY, normal=Z)
    P = [up(f(0.30 + 0.20 * k, 0.36 + (0.10 if k % 2 else -0.08))) * 1.07 for k in range(1, 6)]; w.rod(P, 40, 24, 44, RUBY, normal=Z); r = np.random.default_rng(4); w.part = "speckle"
    for q in range(120):
        d = W.unit(r.normal(size=3)); k = r.uniform(20, 52)
        if d[1] > -0.6 and not (d[2] > 0 and 0.18 < d[1] < 0.56):
            w.plate(up(d) * 1.022, d, W.unit(np.cross(d, r.normal(size=3))), (k, 11, k * r.uniform(0.7, 1.3)), JADE if q % 3 else RUBY)
    w.part = "eggshell"
    for m in range(14):
        b = -1.30 + 0.20 * m; R = 500 * math.cos(b); n = max(5, int(2 * math.pi * R / 112))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = f(a, b); w.plate(up(d) * 0.975, W.unit(d / A), np.array([math.cos(a), 0, -math.sin(a)]), (104, 17, 2 * math.pi * R / n - 5), W.BLUE)


def nest(w):
    r = np.random.default_rng(9); w.part = "nest of rope and mop"
    for m in range(5):
        R = 500.0 + 34 * m; y = -330.0 - 30 * m + 0
        for q in range(26):
            a = 2 * math.pi * (q + 0.4 * m) / 26 + r.uniform(-0.05, 0.05); o = np.array([math.sin(a), 0, math.cos(a)]); p = o * R + UP * (y + r.uniform(-18, 18)); w.plate(p, o, W.unit(np.cross(UP, o) + UP * r.uniform(-0.35, 0.35)), (32, 26, 150), GOLD if (m + q) % 3 else RUBY)
    w.part = "somebody's braces"
    for e in (-1, 1):
        w.rod([np.array([150.0 * e, -330, 640]), np.array([190.0 * e, -470, 660]), np.array([130.0 * e, -590, 640])], 42, 11, 48, RUBY, normal=Z); w.ring(np.array([128.0 * e, -606, 646]), Z, 22, 10, 9, 9, W.BLUE)
    w.part = "hooter"
    for m in range(6):
        w.ring(UP * (-520.0 - 84 * m), UP, (430, 300, 210, 150, 116, 96)[m], 80, 24, (30, 22, 16, 12, 10, 9)[m], GOLD if m % 2 else W.BLUE)


def funnel(w):
    for k in range(9):
        z = 560.0 - 135 * k; R = 965.0 * (0.92 if abs(z) > 440 else 1.0)
        for q in range(24):
            a = 2 * math.pi * (q + 0.5 * (k % 2)) / 24; o = np.array([math.cos(a), math.sin(a), 0]); p = o * R + Z * z
            if k > 6 and a > 3.3:
                continue
            if 640 < np.linalg.norm(p) < 1092:
                w.part = "iron plate of the funnel"; w.plate(p, o, Z, (234, 13, 126), RUBY if k % 4 < 2 else JADE); w.part = "rivet"; t = np.cross(o, Z)
                if q % 2 == 0:
                    for m in (-1, 1):
                        w.plate(p - o * 16 + t * 76 * m + Z * 44, o, Z, (15, 13, 15), W.BLUE)
    w.part = "ladder up the side"
    for e in (-1, 1):
        w.rod([np.array([-850.0, 70.0 + 62 * e, 560.0 - 60 * k]) for k in range(16)], 17, 17, 86, W.BLUE, normal=X)
    for k in range(13):
        w.plate(np.array([-850.0, 70.0, 540.0 - 74 * k]), X, UP, (15, 15, 116), W.BLUE)
    w.part = "pipe"
    for y, T in ((-250.0, GOLD), (-330.0, W.BLUE)):
        for k in range(9):
            p = np.array([830.0, y, 540.0 - 120 * k])
            if 660 < np.linalg.norm(p) < 1080:
                w.ring(p, Z, 27, 114, 12, 9, T)
    w.part = "wheel to turn"; c = np.array([770.0, -170.0, 520.0]); g = W.unit(np.array([-0.6, 0, 1.0])); w.ring(c, g, 74, 20, 18, 16, RUBY); s = W.unit(np.cross(UP, g))
    for m in range(3):
        a = math.pi * m / 3; w.plate(c, g, s * math.cos(a) + UP * math.sin(a), (14, 13, 126), RUBY)
    r = np.random.default_rng(55); w.part = "flake of soot"
    for q in range(70):
        a = r.uniform(0, 6.28); p = np.array([math.cos(a), math.sin(a), 0]) * r.uniform(620, 840) + Z * r.uniform(-300, 560)
        if 680 < np.linalg.norm(p) < 1000:
            w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (17, 6, 24), RUBY if q % 2 else JADE)


def stoker(w, c, f, k, spanner):
    s = W.unit(np.cross(UP, f)); u = np.cross(f, s); R = 92.0 * k; w.part = "eye of a stoker"
    for e in (-1, 1):
        p = c + (s * 0.40 * e + u * 0.20 + f) * R; w.ring(p + f * 9, f, 9 * k, 11, 16, 8, RUBY); w.ring(p, f, 25 * k, 11, 16 * k, 11, W.BLUE)
    w.part = "neckerchief"; w.ring(c - u * R * 1.12, u, R * 0.78, 28, 26, 14, RUBY); w.part = "face black with soot"; w.plate(c + (f * 1.08 - u * 0.12) * R, f, u, (25 * k, 23, 38 * k), GOLD); w.plate(c + (f * 1.02 - u * 0.50) * R, f, s, (14, 15, 58 * k), W.BLUE); orb(w, c, np.array([88, 96, 84]) * k, 46, JADE, 13); w.part = "cap of a stoker"
    w.ring(c + u * R * 0.72, u, R * 0.88, 34, 15, 16, GOLD); w.ring(c + u * R * 0.98, u, R * 0.50, 13, R * 0.82, 12, GOLD); w.plate(c + u * R * 0.64 + f * R * 1.10, W.unit(u + f * 0.4), s, (40, 11, 96 * k), GOLD)
    if spanner:
        a, b = c - s * 150 - u * 90, c - s * 170 + u * 120; w.part = "spanner"; w.rod([a, b], 30, 17, 52, W.BLUE, normal=f); g = W.unit(b - a)
        for e in (-1, 1):
            w.rod([b + g * 10 + s * 20 * e, b + g * 40 + s * 40 * e, b + g * 84 + s * 28 * e], 27, 18, 30, W.BLUE, normal=f)


def gull(w):
    c = np.array([-330.0, 620.0, 600.0]); f = W.unit(np.array([0.5, -0.4, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); h = c + f * 96 + u * 20; w.part = "eye of the gull"
    for e in (-1, 1):
        w.ring(h + s * 34 * e + f * 22 + u * 12, W.unit(s * e + f * 0.8), 8, 10, 14, 8, RUBY)
    w.part = "beak of the gull"
    for m in range(3):
        w.plate(h + f * (52 + 24 * m) - u * (4 + 6 * m), f, s, (30 - 7 * m, 23, 34 - 9 * m), GOLD)
    w.part = "sardine"; p = h + f * 120 - u * 30; w.rod([p - s * 74, p, p + s * 74], 32, 17, 36, JADE, normal=f, taper=lambda t: 0.5 + 2.0 * t * (1 - t)); w.plate(p + s * 94, f, u, (12, 11, 44), JADE); w.part = "gull"; orb(w, h, np.array([46, 44, 46]), 26, W.BLUE, 11); orb(w, c, np.array([72, 60, 84]), 36, W.BLUE, 12); w.part = "wing of the gull"
    for e in (-1, 1):
        for q in range(9):
            t = q / 8; p = c + s * e * (70 + 260 * t) + u * (40 + 80 * math.sin(math.pi * t * 0.9)) - f * 30 * t; w.plate(p - f * 34, W.unit(u + s * e * 0.3 * (t - 0.4)), W.unit(f + s * e * 0.45 * t), (30, 10, 150 - 80 * t), W.BLUE if q < 7 else RUBY)


def things(w):
    w.part = "clock at ten to four"; c = np.array([560.0, 470.0, 640.0]); g = W.unit(np.array([-0.35, -0.2, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); hr = lambda a: u * math.cos(a) - s * math.sin(a) * np.sign(s[0]); w.ring(c, g, 116, 26, 22, 24, GOLD); w.part = "hand of the clock"
    for a, L in ((2 * math.pi * 3.83 / 12, 56), (2 * math.pi * 50 / 60, 88)):
        w.plate(c + g * 13 + hr(a) * L / 2, g, hr(a), (15, 8, L), RUBY)
    w.part = "mark on the clock"
    for q in range(12):
        a = 2 * math.pi * q / 12; w.plate(c + g * 11 + hr(a) * 94, g, hr(a), (9 if q % 3 else 15, 8, 20), JADE)
    w.part = "face of the clock"; w.ring(c, g, 52, 10, 98, 16, W.BLUE); w.part = "tin of sardines"; c = np.array([-610.0, -420.0, 660.0]); g = W.unit(np.array([0.3, 0.7, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for q in range(5):
        w.rod([c + s * (34 * q - 68) - u * 56 + g * 16, c + s * (34 * q - 68) + u * 56 + g * 16], 27, 17, 54, W.BLUE if q % 2 else JADE, normal=g)
    for e in (-1, 1):
        w.plate(c + s * 100 * e, s, u, (52, 13, 170), GOLD); w.plate(c + u * 80 * e, u, s, (52, 13, 184), GOLD)
    w.ring(c + u * 112 + g * 26, s, 24, 176, 11, 9, GOLD); w.part = "lifebelt"; c = np.array([-740.0, 330.0, 480.0]); w.ring(c, W.unit(np.array([0.7, 0, 1.0])), 88, 38, 44, 16, RUBY); w.ring(c, W.unit(np.array([0.7, 0, 1.0])), 112, 50, 10, 4, W.BLUE); w.part = "mop"; w.rod([np.array([520.0, -560.0, 690.0]), np.array([700.0, -60.0, 690.0])], 18, 18, 62, GOLD, normal=Z)
    for q in range(11):
        a = -0.9 + 0.18 * q; b = np.array([520.0, -560.0, 690.0]); w.rod([b, b + np.array([math.sin(a) * 60 - 16, -60, 10]), b + np.array([math.sin(a) * 110 - 30, -120, 14])], 14, 14, 34, W.BLUE, normal=Z)
    w.part = "cloud in the round of sky"
    for x, y, R in ((40.0, 950.0, 62), (-60.0, 930.0, 50), (140.0, 925.0, 46)):
        orb(w, np.array([x, y, 260.0]), np.array([R, R * 0.7, R * 0.7]), 32, W.BLUE, 11)
    w.part = "rope with a knot"; P = [np.array([360.0, 860.0, 480.0]), np.array([350.0, 700.0, 540.0]), np.array([300.0, 640.0, 560.0]), np.array([360.0, 590.0, 580.0]), np.array([400.0, 650.0, 580.0]), np.array([330.0, 690.0, 600.0]), np.array([310.0, 560.0, 620.0])]; w.rod(P, 25, 25, 36, GOLD, normal=Z); w.part = "barnacle who has come a long way"; c = np.array([240.0, -470.0, 770.0])
    for m in range(4):
        w.ring(c + UP * (22 * m), UP, 56 - 11 * m, 26, 13, 11 - 2 * m, W.BLUE if m % 2 else JADE)
    for q in range(7):
        a = -1.1 + 0.37 * q; b = c + UP * 88; w.rod([b, b + np.array([math.sin(a) * 36, 40, 6]), b + np.array([math.sin(a) * 74, 66 - 20 * abs(a), 12])], 8, 8, 28, RUBY, normal=Z)


def build(w):
    egg(w)
    gull(w)
    stoker(w, np.array([-300.0, -560.0, 680.0]), W.unit(np.array([0.2, 0.6, 1.0])), 1.0, False)
    stoker(w, np.array([20.0, -590.0, 720.0]), W.unit(np.array([0.0, 0.6, 1.0])), 0.95, False)
    stoker(w, np.array([370.0, -545.0, 680.0]), W.unit(np.array([-0.2, 0.6, 1.0])), 1.0, True)
    nest(w)
    things(w)
    funnel(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small beak", "bit of shell that has come off", "dark inside the hole", "zigzag crack", "speckle", "eggshell", "nest of rope and mop", "hooter", "iron plate of the funnel", "rivet", "ladder up the side", "pipe", "wheel to turn", "flake of soot", "eye of a stoker", "neckerchief", "face black with soot", "cap of a stoker", "spanner", "eye of the gull", "beak of the gull", "sardine", "gull", "wing of the gull", "clock at ten to four", "hand of the clock", "mark on the clock", "face of the clock", "tin of sardines", "lifebelt", "mop", "cloud in the round of sky", "rope with a knot", "barnacle who has come a long way")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Shipyard", "cytoplasm": ("Gull", "rings"), "sky": "Vigil"}
FLORA = [
    {"species": "Bladderwrack", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Padina", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.48},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Osprey", "element": "Space", "count": 4},
]
HIVES = []
