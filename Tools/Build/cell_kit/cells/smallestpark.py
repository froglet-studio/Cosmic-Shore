"""The middle of a very wide road in Portland, Oregon, in the spring of 1948."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "smallestpark"
SEED = 5327
NAME = "There Was Going to Be a Lamp Post"
DESCRIPTION = "They dug a hole for a lamp post, and the lamp post did not come. After a time there were weeds in the hole. A man on the newspaper could see it from his desk, on the second floor. He did not think much of it, so he went down and planted flowers. Then he wrote in the paper that he had looked out of the window and seen a leprechaun digging, and had run down and caught it, and had wished for a park. He had not said how big. So the leprechaun gave him the hole. It is two feet across. He wrote about it for the rest of his life, the leprechauns who lived there, and the snail races they had, and the mayor of the city, who was told not to shut it at night. It is a proper city park now. It has had a swimming pool, with a diving board, for butterflies. It has had a very small big wheel, that was put there by a very large crane. People come from all over the world, and wait for the lights, and look down. The core is the park. From in there it is quite a good size, and the cars are weather."
ORIGIN = {
    "maker": "a hole that was left over",
    "today": "if there is only room for a very little of it then have that",
    "needs": "a round park with a kerb about it and grass and flowers and a tree on top, a big wheel no higher than a flower pot, a swimming pool with a diving board and a butterfly on the end of it, a wide road with six white lines, cars as big as houses going by on both sides, a crane that lets down a bench, traffic lights, a crossing with people waiting to come over and look down, a newspaper man at his window with a typewriter, leprechauns with a spade and a pipe and a flag, a snail race with numbers on the shells, a policeman holding up the traffic for a snail, a lamp post lying on a lorry, and tall buildings with their windows lit",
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

FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
def ground(p):
    """A point on the round top of the park; p is x and z, the answer is the place and its up."""
    y = math.sqrt(max(1.0, 500 ** 2 - p[0] ** 2 - p[1] ** 2)); q = np.array([p[0], y, p[1]]); return q, W.unit(q)


def park(w):
    r = np.random.default_rng(43); w.part = "grass of the park"; n = 900
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)])
        if abs(y - 0.02) < 0.13:
            continue
        w.part = "grass of the park" if y > 0 else "earth of the park"; w.plate(d * (482 + 5 * r.random()), W.unit(d + 0.12 * r.normal(size=3)), W.unit(np.cross(UP, d) + 0.001 * X), (33, 12, 48), (JADE if i % 5 else W.BLUE) if y > 0 else (W.BLUE if i % 7 else RUBY))
    w.part = "kerb of the park"
    for q in range(30):
        a = math.tau * q / 30; w.plate(on_(a, 8, 530), on_(a, 0, 1), on_(a + 1.57, 0, 1), (112, 46, 102), W.BLUE if q % 2 else GOLD)
    w.part = "flower of the park"
    for i in range(30):
        a = 2.399963 * i; R = 200 + 240 * ((i * 7) % 30) / 30; p = (R * math.cos(a), R * math.sin(a))
        if (abs(p[0]) < 150 and p[1] > 120) or math.hypot(p[0] + 230, p[1] - 200) < 120 or math.hypot(p[0] - 230, p[1] - 200) < 120:
            continue
        b, u = ground(p); h = 60 + 30 * (i % 3); w.plate(b + u * h / 2, W.unit(np.cross(u, Z)), u, (8, 8, h), JADE); f, g = W.tangent_pair(u); T = (RUBY, GOLD, RUBY)[i % 3]
        for q in range(5):
            t = math.tau * q / 5; o = f * math.cos(t) + g * math.sin(t); w.plate(b + u * (h + 8) + o * 21, W.unit(u - o * 0.4), o, (21, 7, 28), T)
        w.plate(b + u * (h + 8), u, f, (15, 13, 15), GOLD if T != GOLD else RUBY)
    for i in range(58):
        lat = 0.24 + 0.62 * ((i * 0.754878) % 1); a = math.tau * ((i * 0.569840) % 1); u = W.unit(on_(a, math.tan(lat), 1)); b = u * 494; f, g = W.tangent_pair(u); T = (RUBY, GOLD)[i % 2]; w.plate(b + u * 30, f, u, (10, 10, 60), JADE)
        for q in range(6):
            t = math.tau * q / 6; o = f * math.cos(t) + g * math.sin(t); w.plate(b + u * 68 + o * 33, W.unit(u - o * 0.4), o, (28, 9, 42), T)
        w.ring(b + u * 74, u, 9, 15, 9, 7, GOLD if T != GOLD else RUBY)
    w.part = "tree of the park"; b, u = ground((0.0, -60.0)); w.rod([b, b + UP * 170], 40, 40, 56, RUBY, normal=Z)
    for x, y, z, k in ((0, 250, 0, 88), (-84, 200, 20, 62), (86, 206, 10, 64), (0, 200, -80, 60), (30, 320, 0, 56)):
        leafy(w, b + np.array([x, y, z]), k, 34, JADE, k / 62)
    w.part = "very small big wheel"; c = np.array([255.0, 575.0, 150.0]); f = W.unit(np.array([0.25, 0, 1.0])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.ring(c + f * 17 * e, f, 132, 9, 11, 26, GOLD)
        for x in (-1, 1):
            w.plate(c + f * 30 * e + s * 34 * x - UP * 72, f, W.unit(UP - s * 0.46 * x), (12, 9, 150), RUBY)
    for q in range(10):
        t = math.tau * q / 10; d = s * math.cos(t) + UP * math.sin(t); w.plate(c + d * 68, f, d, (7, 9, 108), RUBY); w.plate(c + d * 146 - UP * 14, UP, s, (28, 22, 28), (JADE, RUBY, W.BLUE)[q % 3])
    w.part = "swimming pool"; b, u = ground((-225.0, 215.0)); w.ring(b + u * 14, u, 84, 24, 18, 20, GOLD); f, g = W.tangent_pair(u)
    for i in range(20):
        t = math.sqrt((i + 0.5) / 20); a = 2.399963 * i; w.plate(b + u * 16 + (f * math.cos(a) + g * math.sin(a)) * 66 * t, u, f, (27, 6, 27), JADE)
    w.part = "diving board"; o = W.unit(np.array([-1.0, 0, 0.1])); q = b + o * 104; w.plate(q + UP * 60, o, UP, (18, 13, 150), RUBY); w.plate(q + UP * 136 - o * 46, UP, o, (27, 7, 124), W.BLUE)
    for y in range(4):
        w.plate(q + UP * (18 + 28 * y) + o * 13, UP, np.cross(UP, o), (9, 7, 36), GOLD)
    w.part = "butterfly on the diving board"; q = q + UP * 176 - o * 100; w.plate(q, Z, UP, (10, 10, 50), GOLD)
    for e in (-1, 1):
        w.plate(q + X * 33 * e + UP * 21, W.unit(Z + X * 0.35 * e), W.unit(UP + X * 0.8 * e), (42, 6, 50), RUBY); w.plate(q + X * 27 * e - UP * 17, W.unit(Z + X * 0.35 * e), W.unit(-UP + X * 0.8 * e), (30, 6, 34), RUBY)


def leprechaun(w, c, f, k, what):
    s = np.cross(UP, f); w.part = "leprechaun"; folk(w, c, f, JADE, k, GOLD, ((0.7, 0.4), (0.4, -0.4)), RUBY); w.plate(c + UP * 146 * k, UP, f, (62 * k, 8 * k, 62 * k), JADE); w.plate(c + UP * 169 * k, UP, f, (40 * k, 34 * k, 40 * k), JADE); w.plate(c + UP * 158 * k + f * 22 * k, f, UP, (14 * k, 6 * k, 13 * k), GOLD); w.plate(c + UP * 104 * k + f * 21 * k, W.unit(f + UP * 0.2), UP, (32 * k, 11 * k, 32 * k), GOLD)
    if what == "spade":
        w.plate(c + f * 62 * k + UP * 66 * k, f, UP, (8 * k, 8 * k, 104 * k), RUBY); w.plate(c + f * 62 * k + UP * 8 * k, f, UP, (34 * k, 7 * k, 34 * k), W.BLUE)
    if what == "flag":
        w.plate(c + f * 62 * k + UP * 100 * k, f, UP, (8 * k, 8 * k, 190 * k), RUBY)
        for q in range(8):
            w.plate(c + f * 62 * k + s * (18 + 22 * (q // 2)) * k + UP * (176 - 22 * (q % 2)) * k, f, s, (21 * k, 6 * k, 21 * k), GOLD if (q // 2 + q) % 2 else W.BLUE)


def snail(w, c, f, k, T, number):
    s = np.cross(UP, f); w.part = "snail in the race"; w.plate(c + UP * 9 * k, UP, f, (30 * k, 17 * k, 118 * k), W.BLUE); w.plate(c + f * 56 * k + UP * 30 * k, f, UP, (24 * k, 20 * k, 40 * k), W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * 60 * k + s * 9 * e * k + UP * 64 * k, f, W.unit(UP + s * 0.3 * e), (6 * k, 6 * k, 30 * k), W.BLUE); w.plate(c + f * 60 * k + s * 15 * e * k + UP * 84 * k, f, UP, (10 * k, 10 * k, 9 * k), GOLD)
    m = c + UP * 58 * k - f * 10 * k; w.ring(m, s, 38 * k, 42 * k, 16 * k, 13, T); w.ring(m, s, 18 * k, 46 * k, 13 * k, 8, GOLD if T != GOLD else RUBY); w.part = "number on a snail"
    for e in (-1, 1):
        write_(w, number, m + s * 30 * e * k, s * e, UP, 4.6 * k, 5 * k, JADE if T != JADE else RUBY)


def road(w):
    w.part = "road"
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i, 80.0 * j
            if x * x + z * z < 900 ** 2:
                line = i in (-6, -3, 3, 6) and j % 2; w.part = "white line" if line else "road"; w.plate(np.array([x, FL - 14 + 6 * bool(line), z]), UP, Z, (26 if line else 77, 13, 77), GOLD if line else W.BLUE)
    w.part = "tall building"
    for q in range(26):
        a = math.tau * q / 26
        if math.sin(a) > 0.80:
            continue
        h = 6 + (q * 5) % 7
        for y in range(h):
            for i in (-1, 0, 1):
                p = on_(a, FL + 32 + 62 * y, 985) + on_(a + 1.57, 0, 72 * i); w.plate(p, on_(a, 0, 1), UP, (68, 20, 56), W.BLUE)
                if (q + y * 3 + i) % 4 == 0:
                    w.plate(p - on_(a, 0, 15), on_(a, 0, 1), UP, (26, 7, 30), GOLD)


def car(w, c, f, k, T):
    s = np.cross(UP, f); w.part = "car as big as a house"; w.plate(c + UP * 62 * k, UP, f, (120 * k, 52 * k, 300 * k), T); w.plate(c + UP * 122 * k - f * 24 * k, UP, f, (104 * k, 64 * k, 150 * k), W.BLUE); w.plate(c + UP * 160 * k - f * 24 * k, UP, f, (110 * k, 10 * k, 160 * k), T)
    for e in (-1, 1):
        for x in (-92, 92):
            w.ring(c + f * x * k + s * 68 * e * k + UP * 33 * k, s, 26 * k, 22 * k, 14 * k, 11, RUBY if T != RUBY else JADE); w.plate(c + f * x * k + s * 68 * e * k + UP * 33 * k, s, UP, (22 * k, 20 * k, 22 * k), GOLD)
        w.plate(c + f * 154 * k + s * 40 * e * k + UP * 66 * k, f, UP, (24 * k, 9 * k, 24 * k), GOLD)


def everybody(w):
    for x, z, e, k, T in ((-520, 520, 1, 1.0, RUBY), (-700, 60, 1, 1.0, JADE), (520, 480, -1, 1.0, JADE), (700, 80, -1, 1.0, RUBY), (-600, -400, 1, 1.0, JADE), (600, -420, -1, 1.0, RUBY)):
        car(w, np.array([float(x), FL, float(z)]), Z * e, k, T)
    for x, z, f, k, what in ((-60.0, 215.0, Z, 0.62, "spade"), (62.0, 230.0, Z, 0.62, "flag")):
        b, u = ground((x, z)); leprechaun(w, b - UP * 4, W.unit(np.array([0.35 if x < 0 else -0.35, 0, 1.0])), k * 1.5, what)
    for q, (x, z) in enumerate(((-150.0, 700.0), (20.0, 640.0), (150.0, 745.0))):
        snail(w, np.array([x, FL, z]), W.unit(np.array([1.0, 0, 0.12])), 1.15, (RUBY, JADE, GOLD)[q], "174"[q])
    w.part = "policeman holding up the traffic"; c = np.array([300.0, FL + 2, 700.0]); f = W.unit(np.array([0.9, 0, -0.6])); folk(w, c, f, W.BLUE, 1.25, GOLD, ((1.0, 1.0), (0.5, 0.0)), RUBY); w.plate(c + UP * 180, UP, f, (50, 20, 54), RUBY); w.plate(c + f * 64 + UP * 150, f, UP, (28, 9, 34), W.BLUE)
    leprechaun(w, np.array([-290.0, FL + 2, 760.0]), W.unit(np.array([0.9, 0, 0.3])), 1.0, "flag")
    w.part = "traffic lights"
    for x, z in ((-380.0, 740.0), (400.0, 780.0)):
        c = np.array([x, FL, z]); w.plate(c + UP * 80, Z, UP, (11, 11, 160), RUBY); w.plate(c + UP * 200, Z, UP, (42, 26, 108), W.BLUE)
        for q, T in enumerate((JADE, GOLD, RUBY)):
            w.ring(c + UP * (168 + 32 * q) + Z * 17, Z, 9, 10, 9, 8, T)
    w.part = "somebody who has come to look"
    for q in range(6):
        c = np.array([-270.0 + 56 * q, FL + 2, 850.0 + 14 * (q % 2)]); folk(w, c, -Z, (JADE, RUBY, W.BLUE)[q % 3], 0.9 + 0.1 * (q % 2), GOLD, ((0.3, -0.7), (0.5, 0.9 if q % 2 else -0.5)), W.BLUE)
    w.part = "crane"; c = np.array([-640.0, FL, -80.0]); w.plate(c + UP * 34, UP, X, (120, 66, 170), GOLD); P = [c + UP * 60, np.array([-420.0, 760.0, 60.0])]; g = W.unit(P[1] - P[0]); s = W.unit(np.cross(g, Z)); L = np.linalg.norm(P[1] - P[0])
    for e in (-1, 1):
        w.rod([P[0] + s * 22 * e, P[1] + s * 22 * e], 13, 13, 74, GOLD, normal=Z)
    for q in range(18):
        w.plate(P[0] + g * L * (q + 0.5) / 18, Z, W.unit(s + g * (1 if q % 2 else -1)), (7, 9, 50), GOLD)
    j = np.array([-130.0, 800.0, 130.0]); w.rod([P[1], j], 18, 18, 60, GOLD, normal=Z); w.rod([j, j - UP * 130], 6, 6, 42, W.BLUE, normal=Z); w.part = "bench on a hook"; b = j - UP * 170
    for q in range(3):
        w.plate(b + Z * (-14 + 14 * q), UP, X, (11, 7, 96), RUBY); w.plate(b - Z * 26 + UP * (14 + 15 * q), Z, X, (11, 7, 96), RUBY)
    w.part = "newspaper man at his window"; a = 2.62; c = on_(a, FL + 250, 850); f = -on_(a, 0, 1); s = np.cross(f, UP); w.plate(c - UP * 8, UP, s, (110, 14, 190), W.BLUE)
    for e in (-1, 1):
        w.plate(c + s * 92 * e + UP * 84, f, UP, (15, 60, 168), RUBY)
    w.plate(c + UP * 174, UP, s, (60, 15, 200), RUBY); folk(w, c - f * 10, f, RUBY, 1.05, GOLD, ((0.6, -0.1), (0.6, -0.1)), W.BLUE); w.plate(c + f * 40 + UP * 34, UP, s, (44, 60, 130), GOLD); w.plate(c + f * 40 + UP * 76, UP, s, (32, 22, 44), JADE); w.plate(c + f * 26 + UP * 100, f, UP, (28, 4, 28), W.BLUE)
    w.part = "lamp post on a lorry"; c = np.array([265.0, FL, 875.0]); w.plate(c + UP * 40, UP, X, (70, 13, 240), RUBY); w.plate(c + X * 96 + UP * 78, UP, X, (68, 66, 50), RUBY); w.rod([c - X * 150 + UP * 62, c + X * 60 + UP * 62], 15, 15, 66, GOLD, normal=UP); w.plate(c - X * 164 + UP * 62, X, UP, (40, 40, 32), GOLD)
    for e in (-1, 1):
        for x in (-80, 80):
            w.ring(c + X * x + Z * 40 * e + UP * 20, Z, 17, 14, 10, 9, W.BLUE)


def build(w):
    park(w)
    everybody(w)
    road(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "grass of the park", "earth of the park", "kerb of the park", "flower of the park", "tree of the park", "very small big wheel", "swimming pool", "diving board", "butterfly on the diving board", "leprechaun", "snail in the race", "number on a snail", "road", "white line", "tall building", "car as big as a house", "policeman holding up the traffic", "traffic lights", "somebody who has come to look", "crane", "bench on a hook", "newspaper man at his window", "lamp post on a lorry")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rushhour", "membrane": "Middleoftheroad", "cytoplasm": ("Firstouting", "clumps"), "sky": "Streetlamps"}
FLORA = [
    {"species": "Daffodil", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.48},
    {"species": "Strawberry", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [
    {"species": "Helix", "element": "Mass", "count": 2},
    {"species": "Threskiornis", "element": "Time", "count": 2},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
