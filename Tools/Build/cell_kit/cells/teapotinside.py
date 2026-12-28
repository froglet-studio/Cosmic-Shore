"""The inside of a big brown teapot, at the back of a village hall."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "teapotinside"
SEED = 5413
NAME = "It Has Been Stewing Since Ten"
DESCRIPTION = "It was made for the committee. That was at ten, and then somebody brought up the matter of the car park. So nobody has poured. It has gone dark at the bottom, and it is going dark at the top. The core is the tea ball. It hangs down on its little chain, and it has given all that it had to give at about five past, and it has just gone on. You can see out of the spout if you put your eye to the holes, and what you can see is a plate with one biscuit on it that nobody likes to take. There is a spoon in here. They have been looking for that since the flower show. There is a stalk standing up in the middle, and that means there will be a visitor. Somebody has lifted the lid now. It is Mrs Pell. She has looked in. She has not said anything. She has put the lid back on."
ORIGIN = {
    "maker": "Mrs Pell",
    "today": "not saying anything",
    "needs": "the walls of a teapot from within with a dark line where the tea was, a pointed spout with holes at the bottom of it, a ball of wire with tea in it on a chain, tea with rings on it, leaves that have opened, one stalk standing up, a spoon that was lost, a lid held up by its knob, a face with glasses looking in, steam, drips going back down the wall, a crack that was mended, and a small fly on a leaf who can not swim",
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
def infuser(w):
    """A ball of wire: hoops one way and the other, and the tea inside it."""
    w.part = "seam of the tea ball"; w.ring(np.zeros(3), W.unit(UP + X * 0.12), 515, 46, 40, 52, GOLD); w.part = "wire of the tea ball"; A = W.unit(UP + X * 0.12); s = W.unit(np.cross(A, Z)); u = np.cross(s, A)
    for m in range(-5, 6):
        if m:
            t = 0.27 * m; R = 508 * math.cos(t); w.ring(A * 508 * math.sin(t), A, R, 17, 20, max(10, int(R / 11)), JADE)
    for q in range(22):
        a = 2 * math.pi * q / 22; g = s * math.cos(a) + u * math.sin(a)
        for e in (-1, 1):
            w.rod([(g * math.cos(t) + A * math.sin(t)) * 497 for t in np.linspace(0.09 * e, 1.40 * e, 12)], 15, 13, 60, JADE, normal=g)
    w.part = "tea in the ball"; r = np.random.default_rng(6); N = 330
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 462, W.unit(d + 0.35 * r.normal(size=3)), W.unit(np.cross(d, r.normal(size=3))), (28, 12, 62), RUBY)
    w.part = "chain of the tea ball"; p = A * 560
    for m in range(8):
        w.ring(p, X if m % 2 else Z, 26, 11, 12, 11, GOLD); p = p + np.array([-6.0, 41, 14])


def pot(w):
    """Rings that run away from you; the tea has left a dark line."""
    w.part = "wall of the teapot"
    for k in range(10):
        z = 640.0 - 118 * k; R = 905 * math.sqrt(max(0.05, 1 - ((z - 120) / 1180) ** 2)); n = 32
        for q in range(n):
            b = 2 * math.pi * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * R + Z * z
            if np.linalg.norm(p) > 1120 or b > 1.15 and b < 2.0 and k in (1, 2, 3) or abs(b - math.pi) < 0.33 and k in (2, 3, 4):
                continue
            y = p[1]; w.plate(p, W.unit(o - Z * 0.12 * (z - 120) / 600), Z, (2 * math.pi * R / n - 6, 26, 111), RUBY if y < -330 else GOLD if y < -190 else JADE if (q // 2 + k) % 4 else W.BLUE)
    w.part = "crack that was mended"
    for q in range(9):
        z = 600.0 - 96 * q; b = 0.62 + 0.09 * (-1) ** q; R = 905 * math.sqrt(max(0.05, 1 - ((z - 120) / 1180) ** 2)) - 26; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(o * R + Z * z, o, W.unit(Z + np.cross(Z, o) * 0.9 * (-1) ** q), (16, 13, 118), GOLD)
    w.part = "spout"; c0 = np.array([870.0, 30.0, 300.0]); g = W.unit(np.array([1.0, 0.35, -0.12]))
    for m in range(4):
        w.ring(np.array([850.0 + 62 * m, 40.0 + 26 * m, 298.0]), g, 172 - 24 * m, 58, 24, 22, W.BLUE if m % 2 else GOLD)
    w.part = "holes of the spout"
    for x in range(-2, 3):
        for y in range(-2, 3):
            if abs(x) + abs(y) < 4:
                w.ring(np.array([838.0, 36.0 + 60 * y, 300.0 + 60 * x]), g, 20, 13, 14, 9, RUBY)


def tea(w):
    w.part = "tea"
    for m in range(13):
        R = 60 + 66 * m; w.ring(np.array([60.0, -560.0, 230.0]), W.unit(UP + Z * 0.16), R, 12, 54, max(8, int(R / 14)), RUBY if m % 2 else GOLD)
    w.part = "leaf that has opened"; r = np.random.default_rng(15)
    for q in range(16):
        a = 2.4 * q; R = 250 + 330 * math.sqrt(q / 16); c = np.array([R * math.cos(a), -515.0, 420 + 0.72 * R * math.sin(a)]); t = r.uniform(0, 6.28); g = np.array([math.cos(t), 0.1, math.sin(t)]); s = np.cross(UP, g)
        if np.linalg.norm(c) > 1050 or c[2] < 60:
            continue
        for m in range(5):
            ww = (24, 52, 62, 48, 22)[m]; w.plate(c + g * 34 * (m - 2) + UP * 6 * abs(m - 2), W.unit(UP + Z * 0.35), g, (ww, 9, 32), JADE)
    w.part = "stalk standing up"; c = np.array([300.0, -400.0, 760.0]); w.plate(c, Z, UP, (25, 24, 210), W.BLUE); w.plate(c + np.array([22.0, 60, 0]), Z, W.unit(UP + X), (12, 10, 58), W.BLUE); w.ring(c - UP * 112, UP, 44, 9, 16, 12, W.BLUE); w.part = "spoon that was lost"; a = np.array([-300.0, -520.0, 760.0]); b = np.array([-640.0, -30.0, 500.0]); w.rod([a, a * 0.5 + b * 0.5 + UP * 10, b], 34, 15, 62, W.BLUE, normal=Z); w.ring(b + (b - a) * 0.09, W.unit(np.array([0.7, 0, 1.0])), 46, 15, 18, 13, GOLD); w.ring(a + np.array([44.0, -58, 20]), W.unit(UP + Z), 72, 16, 34, 17, W.BLUE); w.ring(a + np.array([44.0, -62, 14]), W.unit(UP + Z), 34, 14, 34, 9, W.BLUE); w.part = "fly on a leaf"; c = np.array([-30.0, -480.0, 860.0])
    for m in range(5):
        w.plate(c + np.array([38.0 * (m - 2), -22 + 5 * abs(m - 2), 0]), W.unit(UP + Z * 0.4), X, (72 - 14 * abs(m - 2), 9, 35), JADE)
    orb(w, c + UP * 18, np.array([32, 20, 22]), 14, RUBY, 9)
    for e in (-1, 1):
        w.plate(c + np.array([12.0, 48, 14 * e]), W.unit(UP + Z * 0.4 * e), W.unit(X + UP * 0.3), (20, 5, 54), W.BLUE); w.ring(c + np.array([-34.0, 24, 12 * e]), W.unit(-X + Z * e), 8, 8, 9, 8, GOLD)


def above(w):
    w.part = "face with glasses"; c = np.array([0, 800.0, 470.0]); f = W.unit(np.array([0, -0.55, 1.0])); s = X; u = np.cross(f, s)
    c = np.array([-40.0, 700.0, 590.0]); f = W.unit(np.array([0, -0.35, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        k = c + s * 86 * e + f * 40; w.ring(k, f, 68, 15, 16, 20, RUBY); w.ring(k, f, 34, 13, 20, 13, W.BLUE); w.plate(k - u * 8, f, u, (28, 15, 28), RUBY); w.plate(k + u * 92, f, W.unit(s - u * 0.25 * e), (18, 16, 88), W.BLUE)
    w.plate(c + f * 40, f, s, (15, 14, 40), RUBY); w.plate(c - u * 62 + f * 56, f, u, (44, 40, 88), GOLD); w.plate(c - u * 142 + f * 24, f, s, (17, 18, 116), RUBY)
    for i in range(110):
        v = 1 - 2 * (i + 0.5) / 110; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); w.plate(c - f * 80 - u * 10 + d * np.array([186, 200, 130]), d, W.unit(np.cross(d, UP) + 0.01 * X), (58, 15, 58), GOLD)
    w.part = "lid held up by its knob"; k = np.array([470.0, 780.0, 430.0]); n = W.unit(np.array([0.5, 0.75, 0.5]))
    for m in range(4):
        w.ring(k + n * (12 * m), n, 172 - 44 * m, 24, 42, max(8, 24 - 5 * m), JADE if m % 2 else GOLD)
    orb(w, k + n * 84, 36, 20, RUBY, 12); w.part = "steam"
    for q, x in enumerate((-560.0, -420.0, 350.0, 640.0)):
        w.rod([np.array([x + 36 * math.sin(4.2 * t + q), 120 + 330 * t, 560.0 - 60 * t]) for t in np.linspace(0, 1, 11)], 11, 9, 34, W.BLUE, normal=Z)
    w.part = "drip going back down"
    for q in range(12):
        b = 2.35 + 0.115 * q if q % 2 else 0.05 + 0.08 * q; R = 860; o = np.array([math.cos(b), math.sin(b), 0]); p = o * R * 0.985 + Z * (520 - 40 * (q % 4)); w.plate(p, o, UP, (15, 13, 60), W.BLUE); w.plate(p - UP * 44, o, UP, (24, 18, 26), W.BLUE)


def build(w):
    infuser(w)
    above(w)
    tea(w)
    pot(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "seam of the tea ball", "wire of the tea ball", "tea in the ball", "chain of the tea ball", "wall of the teapot", "crack that was mended", "spout", "holes of the spout", "tea", "leaf that has opened", "stalk standing up", "spoon that was lost", "fly on a leaf", "face with glasses", "lid held up by its knob", "steam", "drip going back down")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boiledegg", "membrane": "Teacupstorm", "cytoplasm": ("Leaf", "rings"), "sky": "Teapots"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
