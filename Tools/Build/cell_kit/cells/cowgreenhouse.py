"""The inside of a greenhouse with the door locked, at about teatime."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "cowgreenhouse"
SEED = 5447
NAME = "It Got In Through the Little Window"
DESCRIPTION = "The core is a cow. She is in the greenhouse. The door is locked, and it was locked all day, and the key is on the nail. There is one window open, up at the top, for the air, and it is as big as a tea tray. Mr Pugh has measured the window. Then he measured the cow. Then he did the window again. She has had the tomatoes, and most of a cucumber, and all of the lettuces, and she is wearing one of the pots. She is chewing. She does not look like somebody who has been through a window. The cat was in there the whole time, on the warm pipe, and he saw all of it, and he has gone round to sit by the other window, the one in the pantry. It is a bit smaller."
ORIGIN = {
    "maker": "the cat",
    "today": "who saw all of it",
    "needs": "a cow's long face with a white blaze down it, two dark eyes with lashes, a wide wet nose with two nostrils, two ears with a tag in one, two horns with a flower pot on one of them, a tomato plant hanging out of her mouth, a greenhouse of glazing bars that runs away behind her with a pointed roof, tomatoes on strings, cucumbers, benches with rows of pots, a small window propped open at the top, a man with a tape measure, a cat with his tail down, a watering can, a thermometer, and a key on a nail",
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
def cow(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    w.part = "eye of the cow"
    for e in (-1, 1):
        d = f(0.50 * e, 0.22); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 524; w.plate(c + d * 40 + u * 14 + s * 10, d, u, (16, 10, 16), W.BLUE); w.ring(c + d * 26, d, 26, 18, 48, 12, RUBY); w.ring(c + d * 14, d, 70, 22, 24, 18, W.BLUE); w.part = "lash"
        for q in range(7):
            t = 0.5 + 0.36 * q; o = s * math.cos(t) + u * math.sin(t); w.plate(c + d * 34 + o * 104, W.unit(d + o * 0.2), W.unit(o + d * 0.6), (9, 9, 40), RUBY)
        w.part = "eye of the cow"
    w.part = "nostril"; M = np.array([0, -245.0, 560.0]); m0 = W.unit(np.array([0, -0.22, 1.0]))
    for e in (-1, 1):
        w.ring(M + X * 82 * e + m0 * 102 + UP * 22, W.unit(m0 + X * 0.35 * e), 32, 14, 18, 12, RUBY)
    w.part = "wet nose"; mu = np.cross(m0, X); mu = mu if mu[1] > 0 else -mu
    for i in range(190):
        v = 1 - 2 * (i + 0.5) / 190; q = math.sqrt(1 - v * v); a = 2.399963 * i; h = np.array([q * math.cos(a), v, q * math.sin(a)]); p = M + X * h[0] * 190 + mu * h[1] * 104 + m0 * h[2] * 92; w.plate(p, W.unit(X * h[0] / 190 + mu * h[1] / 104 + m0 * h[2] / 92), W.unit(np.cross(h, UP) + 0.01 * X), (38, 15, 40), GOLD)
    w.part = "tomato plant in her mouth"
    for q, (x, L) in enumerate(((-110, 190), (-30, 250), (60, 210), (130, 150))):
        a = np.array([x, -372.0, 610.0]); b = a + np.array([x * 0.5, -L * 0.8, 20]); w.rod([a, (a + b) / 2 + X * 22 * (-1) ** q, b], 13, 13, 30, JADE, normal=Z); orb(w, b - UP * 34, 34, 18, RUBY, 11) if np.linalg.norm(b - UP * 34) > 460 else None
        for m in range(4):
            c = a + (b - a) * (0.2 + 0.2 * m); w.plate(c + X * 34 * (-1) ** m, Z, W.unit(X * (-1) ** m - UP * 0.5), (22, 8, 48), JADE)
    w.part = "blaze"
    for k in range(11):
        b = 0.78 - 0.105 * k; h = 0.075 + 0.05 * abs(k - 6) / 5
        for q in (-1, 0, 1):
            d = f(q * h * 1.1, b); w.plate(d * 506, d, W.unit(UP - d * d[1]), (h * 520, 16, 48), W.BLUE)
    w.part = "head of the cow"
    for i in range(520):
        v = 1 - 2 * (i + 0.5) / 520; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 486, d, W.unit(np.cross(d, UP) + 0.01 * X), (56, 17, 60), RUBY if math.sin(3.1 * a + 2) + math.sin(5 * v) > 0.5 else GOLD)
    for e in (-1, 1):
        w.part = "ear of the cow"; B = np.array([400.0 * e, 330.0, 290.0]); g = W.unit(np.array([1.0 * e, -0.10, 0.12]))
        for m in range(6):
            w.plate(B + g * (24 + 40 * m), W.unit(Z + UP * 0.2), g, ((74, 114, 134, 128, 98, 56)[m], 22, 37), W.BLUE if m % 5 else GOLD)
            if 0 < m < 5:
                w.plate(B + g * (24 + 40 * m) + Z * 17 + UP * 3, W.unit(Z + UP * 0.2), g, (54 - 6 * abs(m - 2), 9, 32), RUBY)
        w.part = "horn"; w.rod([np.array([190.0 * e, 440.0, 270.0]), np.array([290.0 * e, 540.0, 290.0]), np.array([330.0 * e, 640.0, 320.0]), np.array([290.0 * e, 740.0, 340.0])], 78, 70, 32, W.BLUE, normal=Z, taper=lambda t: 1 - 0.7 * t)
    w.part = "tag in her ear"; w.plate(np.array([560.0, 270.0, 352.0]), Z, UP, (52, 10, 66), JADE); w.part = "pot on her horn"; c = np.array([-285.0, 730.0, 345.0]); g = W.unit(np.array([0.3, -1.0, -0.2]))
    for m in range(4):
        w.ring(c + g * (30 * m - 40), g, 58 + 9 * m + (12 if m == 3 else 0), 28, 13, 13, RUBY)


def house(w):
    """Glazing bars, a hoop of five straight sides, one after the other, that runs away from you."""
    S = [np.array(p) for p in ([-700.0, -500.0], [-700.0, 300.0], [0.0, 770.0], [700.0, 300.0], [700.0, -500.0])]
    for k in range(10):
        z = 650.0 - 128 * k
        for i in range(4):
            a, b = S[i], S[i + 1]; n = 7; o = np.array([b[1] - a[1], a[0] - b[0]]); o = -o / np.linalg.norm(o); o = o if np.dot(o, a + b) > 0 else -o
            for q in range(n):
                p2 = a + (b - a) * (q + 0.5) / n; p = np.array([p2[0], p2[1], z]); L = np.linalg.norm(b - a) / n
                if not 600 < np.linalg.norm(p) < 1095:
                    continue
                t = np.array([*(b - a), 0.0]) / np.linalg.norm(b - a); N = np.array([o[0], o[1], 0.0]); w.part = "glazing bar"; w.plate(p, N, t, (22 if k % 3 else 36, 30, L - 5), JADE if k % 3 else GOLD); c = p - Z * 64
                if np.linalg.norm(c) < 1090:
                    if i == 1 and q == 4 and k == 1:
                        continue
                    w.plate(c - t * L / 2, N, Z, (11, 16, 90), JADE)
                    if (q + k) % 4 == 0:
                        w.part = "shine on the glass"; w.plate(c, N, W.unit(Z + t * 0.8), (11, 7, 92), W.BLUE); w.plate(c + t * 24, N, W.unit(Z + t * 0.8), (9, 7, 54), W.BLUE)
    w.part = "little window"; a = S[1]; b = S[2]; t = np.array([*(b - a), 0.0]) / np.linalg.norm(b - a); N = np.array([-t[1], t[0], 0]); p2 = a + (b - a) * 4.5 / 7; c = np.array([p2[0], p2[1], 458.0]) + N * 55; h = W.unit(N + t * 0.75)
    h2 = W.unit(np.cross(Z, h))
    for e in (-1, 1):
        w.plate(c + Z * 58 * e, h, h2, (17, 16, 134), RUBY); w.plate(c + h2 * 62 * e, h, Z, (17, 16, 98), RUBY)
    w.rod([c - N * 60 - t * 40, c + N * 4 + t * 10], 9, 9, 28, GOLD, normal=Z)


def crop(w):
    r = np.random.default_rng(12)
    for e in (-1, 1):
        w.part = "bench"
        for k in range(7):
            z = 640.0 - 150 * k; c = np.array([590.0 * e, -360.0, z])
            if 660 < np.linalg.norm(c) < 1080:
                for q in range(3):
                    w.plate(c + X * (56 * q - 56), UP, Z, (48, 18, 142), GOLD)
                w.plate(c + np.array([78.0 * e, -80, 0]), X, UP, (26, 26, 132), GOLD); w.part = "pot on the bench"; g = c + np.array([-20.0 * e, 50, 0])
                for m in range(3):
                    w.ring(g + UP * (22 * m - 20), UP, 36 + 7 * m, 20, 11, 11, RUBY)
                w.part = "seedling"
                for q in range(5):
                    a = 2 * math.pi * q / 5 + k; o = np.array([math.cos(a), 1.1, math.sin(a)]); w.plate(g + UP * 58 + o * 24, W.unit(np.cross(o, UP)), W.unit(o), (20, 8, 54), JADE)
                w.part = "bench"
        w.part = "tomato on a string"
        for k in range(6):
            z = 560.0 - 150 * k; x = 560.0 * e
            if np.linalg.norm([x, 0, z]) > 1000 or np.linalg.norm([x, 0, z]) < 600:
                continue
            w.rod([np.array([x, 330.0, z]), np.array([x + 14, 60.0, z]), np.array([x, -200.0, z])], 9, 9, 44, JADE, normal=Z)
            for m in range(5):
                s = (-1) ** m; c = np.array([x + 44 * s, 250.0 - 92 * m, z + 10]); orb(w, c, 31, 16, RUBY if (m + k) % 4 else GOLD, 11); w.plate(c + np.array([0, 40, 0]), W.unit(UP + Z * 0.4), X, (16, 7, 48), JADE); w.plate(np.array([x - 46 * s, 236.0 - 92 * m, z]), W.unit(Z + UP * 0.3), W.unit(-X * s + UP * 0.4), (30, 8, 66), JADE)
    w.part = "cucumber"
    for q, x in enumerate((-480.0, -140.0, 110.0, 470.0)):
        c = np.array([x, 555.0 - 0.45 * abs(x), 520.0]); w.rod([c + UP * 74, c, c - UP * 74 + X * 12], 40, 40, 26, JADE if q % 2 else GOLD, normal=Z, taper=lambda t: 0.6 + 0.4 * math.sin(math.pi * t))
    w.part = "man with a tape measure"; c = np.array([470.0, -300.0, 690.0]); folk(w, c - UP * 120, W.unit(np.array([-0.5, 0, 1.0])), JADE, 1.5, GOLD); w.part = "tape measure"
    for q in range(8):
        p = c + np.array([-60.0 - 42 * q, 26 + 5 * math.sin(q), 40]); w.plate(p, W.unit(Z + UP * 0.4), X, (24, 8, 38), GOLD if q % 2 else W.BLUE)
    w.part = "cat with his tail down"; c = np.array([-600.0, -238.0, 640.0]); orb(w, c, np.array([44, 58, 40]), 26, W.BLUE, 12); h = c + np.array([18.0, 82, 22]); orb(w, h, 34, 18, W.BLUE, 11)
    for e in (-1, 1):
        w.plate(h + np.array([19.0 * e, 38, 0]), Z, W.unit(UP + X * 0.3 * e), (18, 9, 24), W.BLUE); w.plate(h + np.array([13.0 * e, 4, 38]), Z, UP, (8, 8, 15), GOLD)
    w.rod([c + np.array([-34.0, -40, 20]), c + np.array([-70.0, -90, 34]), c + np.array([-50.0, -160, 40])], 14, 14, 30, W.BLUE, normal=Z)
    w.part = "watering can"; c = np.array([-300.0, -500.0, 700.0]); w.ring(c, UP, 62, 92, 14, 14, RUBY); w.rod([c + np.array([60.0, -26, 0]), c + np.array([140.0, 36, 10]), c + np.array([172.0, 74, 14])], 22, 22, 34, RUBY, normal=Z); w.ring(c + np.array([184.0, 88, 16]), W.unit(X + UP), 24, 12, 24, 9, GOLD); w.rod([c + np.array([-40.0, 52, 0]), c + np.array([-60.0, 98, 0]), c + np.array([10.0, 104, 0]), c + np.array([44.0, 52, 0])], 13, 13, 30, GOLD, normal=Z)
    w.part = "thermometer"; c = np.array([640.0, 190.0, 610.0]); f = W.unit(np.array([-1.0, 0, 1.0])); w.plate(c, f, UP, (60, 14, 210), W.BLUE); w.plate(c + f * 13 + UP * 8, f, UP, (13, 9, 150), RUBY); w.ring(c + f * 14 - UP * 82, f, 10, 10, 18, 8, RUBY)
    w.part = "key on a nail"; c = np.array([-640.0, 200.0, 600.0]); f = W.unit(np.array([1.0, 0, 1.0])); s = np.cross(UP, f); w.ring(c, f, 32, 12, 15, 12, GOLD); w.plate(c - UP * 90, f, UP, (15, 13, 112), GOLD)
    for m in (0, 1):
        w.plate(c + s * 24 - UP * (112 + 28 * m), f, s, (14, 12, 34), GOLD)


def build(w):
    cow(w)
    crop(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the cow", "lash", "nostril", "wet nose", "tomato plant in her mouth", "blaze", "head of the cow", "ear of the cow", "horn", "tag in her ear", "pot on her horn", "glazing bar", "shine on the glass", "little window", "bench", "pot on the bench", "seedling", "tomato on a string", "cucumber", "man with a tape measure", "tape measure", "cat with his tail down", "watering can", "thermometer", "key on a nail")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Allotment", "membrane": "Topfloorfront", "cytoplasm": ("Pip", "layers"), "sky": "Shecomesdowneventually"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
