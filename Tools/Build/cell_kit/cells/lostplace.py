"""The bandstand in the park, on a Sunday, in a gale."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "lostplace"
SEED = 5487
NAME = "They Have Lost Their Place"
DESCRIPTION = "There are nine of them, and they have practised since March. The core is the big drum. It has got a crown on it, and it is the only one who knows where they are. The music has gone. It went at the end of the second page, all of it at once, over the railings and round the duck pond. They have not stopped. The man with the tuba is playing the hymn. The cornets are playing the one after it. The lady with the triangle is waiting, because hers comes near the end. The deck chairs have gone after the music. One old man is still in his. He says that it is the best thing he has ever heard them do, and he would like it again. The duck has got page eleven, and she thinks it is about bread."
ORIGIN = {
    "maker": "the duck",
    "today": "who has got page eleven",
    "needs": "a very big drum with cords in zigzags and a painted band and two drumsticks, a round bandstand with thin iron pillars that go up to a pointed striped roof, iron lace along the edges, pages of music with notes that fly round in a stream, a tuba with a man's red cheeks behind it, two cornets, a trombone, a triangle, peaked caps in the air, deck chairs blown over, an old man in a deck chair, railings, a ball on top of the roof, leaves, an ice cream upside down, and a duck with a page in its beak",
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
def drum(w):
    w.part = "drumstick"
    for e in (-1, 1):
        a = np.array([230.0 * e, 250.0, 640.0]); b = np.array([560.0 * e, 470.0, 700.0]); w.rod([a, b], 28, 28, 60, GOLD, normal=Z); orb(w, a, 60, 28, W.BLUE, 12)
    w.part = "hoop of the drum"
    for z, T in ((250.0, RUBY), (-250.0, RUBY)):
        w.ring(Z * z, Z, 560, 62, 44, 48, T)
    w.part = "cord in zigzags"; n = 18
    for q in range(n):
        a0, a1, a2 = (2 * math.pi * (q + k) / n for k in (0, 0.5, 1)); f = lambda a, z: np.array([math.cos(a) * 556, math.sin(a) * 556, z])
        for p0, p1 in ((f(a0, 214.0), f(a1, -214.0)), (f(a1, -214.0), f(a2, 214.0))):
            w.rod([p0, p1], 15, 15, 62, W.BLUE, normal=W.unit((p0 + p1) * np.array([1, 1, 0])))
        w.part = "leather tab"; w.plate(W.unit(f(a0, 0.0)) * 588 + Z * 130, W.unit(f(a0, 0.0)), Z, (46, 13, 62), RUBY); w.part = "cord in zigzags"
    w.part = "painted band of the drum"
    for m in range(4):
        w.ring(Z * (-168.0 + 112 * m), Z, 510, 107, 24, 40, JADE if m % 2 else GOLD)
    w.part = "crown painted on the drum"; o = Z * 516.0
    for q in range(5):
        x = -120.0 + 60 * q; h = (92, 66, 104, 66, 92)[q]
        for m in range(3):
            w.plate(o + np.array([x, -34 + h * m / 3.0 + 14, 0]), Z, X, (h / 3 - 3, 20, 46 - 14 * m), RUBY)
        orb(w, o + np.array([x, -34 + h + 20, 0]), 13, 6, GOLD, 8)
    for m in range(2):
        w.plate(o + np.array([0, -58.0 - 32 * m, 0]), Z, X, (28, 22, 296), RUBY if m else GOLD)
    w.part = "skin of the drum"
    for e in (-1, 1):
        for m in range(6):
            R = 478.0 - 82 * m; w.ring(Z * e * 484 * math.sqrt(max(0.1, 1 - (R / 640) ** 2)), W.unit(Z * e), R, 15, 78, max(5, int(R / 13)), W.BLUE if m != 1 else JADE)


def stand(w):
    n = 10
    for q in range(n):
        a = 2 * math.pi * (q + 0.5) / n; o = np.array([math.sin(a), 0, math.cos(a)]); near = o[2] > 0.75; R = 780.0
        if not near:
            w.part = "thin iron pillar"; w.rod([o * R - UP * 520, o * R + UP * 470], 30, 30, 92, JADE, normal=o); w.part = "curl of iron"; t = np.cross(UP, o)
            for e in (-1, 1):
                w.ring(o * R + UP * 400 + t * 66 * e, o, 46, 13, 12, 13, W.BLUE); w.ring(o * R + UP * 330 + t * 40 * e, o, 22, 11, 11, 9, GOLD)
        w.part = "striped roof"
        for m in range(5):
            t0 = m / 5; R1 = 860.0 * (1 - t0) + 90; y = 530.0 + 390 * t0; p = o * R1 * 0.93 + UP * y
            if np.linalg.norm(p) < 1092 and o[2] < 0.75:
                nr = W.unit(o * 0.42 + UP); t = np.cross(UP, o); wd = 2 * R1 * 0.93 * math.tan(math.pi / n)
                for e in (-1, 1):
                    w.plate(p + t * e * wd / 4, nr, W.unit(np.cross(t, nr)), (wd / 2 - 5, 15, 178), RUBY if e > 0 else W.BLUE)
        if not near:
            w.part = "iron lace"; t = np.cross(UP, o); w0 = 2 * 830 * math.tan(math.pi / n)
            for k in range(6):
                w.ring(o * 836 + UP * 478 + t * w0 * ((k + 0.5) / 6 - 0.5), o, 24, 10, 10, 9, GOLD)
            w.part = "railing"
            b = 2 * math.pi * (q + 1.0) / n; o2 = np.array([math.sin(b), 0, math.cos(b)]); t = np.cross(UP, o2)
            if o2[2] < 0.6:
                for y in (-300.0, -480.0):
                    w.plate(o2 * 745 + UP * y, o2, t, (20, 17, 420), JADE)
                for k in range(8):
                    w.plate(o2 * 745 + UP * -390 + t * (48 * k - 168), o2, UP, (12, 12, 156), W.BLUE)
    w.part = "ball on top of the roof"; orb(w, UP * 1000.0, 46, 22, GOLD, 12); w.part = "floor of the bandstand"
    for m in range(4):
        w.ring(UP * -590.0, UP, 860.0 - 150 * m, 20, 142, 32 - 5 * m, GOLD if m % 2 else RUBY)


def sheet(w, c, g, u, k=1.0, seed=0):
    u = W.unit(u - g * np.dot(u, g)); s = np.cross(u, g); r = np.random.default_rng(seed); w.part = "note"
    for m in range(3):
        for q in range(4):
            p = c + g * 11 + u * (46 - 46 * m + r.uniform(-8, 8)) * k + s * (30 * q - 45) * k; w.plate(p, g, W.unit(s + u * 0.4), (13 * k, 8, 17 * k), RUBY); w.plate(p + u * 19 * k + s * 8 * k, g, u, (4, 6, 27 * k), RUBY)
    w.part = "page of music"
    for e in (-1, 1):
        w.plate(c + s * 39 * e * k, W.unit(g + s * 0.16 * e), u, (76 * k, 7, 196 * k), W.BLUE)


def gale(w):
    for q in range(19):
        t = q / 18; a = 0.35 + 5.0 * t; R = 700 + 170 * t; p = np.array([math.cos(a) * R, 70 + 560 * math.sin(a * 1.0) * (0.5 + 0.5 * t), 560 - 240 * t + 160 * math.sin(a)])
        L = np.linalg.norm(p); p = p * min(max(L, 740), 980) / L
        if p[2] > 640 and abs(p[0]) < 420 and abs(p[1]) < 420:
            continue
        sheet(w, p, W.unit(np.array([0.5 * math.sin(q * 1.7), 0.5 * math.cos(q * 2.3), 1.0])), np.array([math.sin(q * 1.1), math.cos(q * 1.1), 0]), 0.8 + 0.2 * (q % 3), q)
    r = np.random.default_rng(77); w.part = "line of the wind"
    for q in range(26):
        y = r.uniform(-500, 640); z = r.uniform(300, 700); x = r.uniform(-760, 760); P = [np.array([x + 70 * k, y + 16 * math.sin(k * 0.9 + q), z]) for k in range(4)]
        if all(700 < np.linalg.norm(p) < 1040 for p in P):
            w.rod(P, 5, 5, 66, W.BLUE, normal=Z)
    w.part = "leaf in the wind"
    for q in range(40):
        d = W.unit(r.normal(size=3)); p = d * r.uniform(720, 980); w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (18, 6, 34), GOLD if q % 2 else JADE)


def band(w):
    w.part = "tuba"; c = np.array([-560.0, -170.0, 640.0]); g = W.unit(np.array([0.35, 0.3, 1.0]))
    for m in range(4):
        w.ring(c + UP * 150 + W.unit(UP + Z * 0.7) * 30 * m, W.unit(UP + Z * 0.7), 40 + 26 * m, 33, 14, 12 + 4 * m, GOLD)
    w.rod([c + np.array([math.cos(a) * 88, math.sin(a) * 140, 0]) for a in np.linspace(0.4 * math.pi, 2.3 * math.pi, 18)], 48, 46, 46, GOLD, normal=Z)
    for q in range(3):
        w.ring(c + np.array([-26.0 + 28 * q, 0, 30]), UP, 11, 92, 9, 7, W.BLUE)
    h = c + np.array([170.0, 150, -10]); w.part = "red cheek"
    for e in (-1, 1):
        orb(w, h + np.array([38.0 * e, -14, 42]), 28, 13, RUBY, 10); w.ring(h + np.array([22.0 * e, 26, 56]), Z, 7, 9, 13, 8, JADE)
    w.part = "man with the tuba"; orb(w, h, np.array([66, 70, 58]), 36, GOLD, 12); w.ring(h + UP * 62, UP, 64, 32, 14, 14, JADE); w.ring(h + UP * 88, UP, 42, 12, 66, 12, JADE); w.plate(h + np.array([0, 52.0, 78]), W.unit(UP + Z * 0.5), X, (36, 10, 84), RUBY)
    w.part = "cornet"
    for c, s in ((np.array([640.0, 100.0, 600.0]), W.unit(np.array([-0.8, 0.4, 0.5]))), (np.array([700.0, -120.0, 560.0]), W.unit(np.array([-0.9, 0.1, 0.5])))):
        w.rod([c + s * 130, c - s * 90], 18, 18, 42, GOLD, normal=UP)
        for m in range(3):
            w.ring(c + s * (130 + 22 * m), s, 18 + 17 * m, 24, 11, 9 + 3 * m, GOLD)
        for q in range(3):
            w.rod([c + s * (30 * q - 30) - UP * 34, c + s * (30 * q - 30) + UP * 44], 15, 15, 30, W.BLUE, normal=Z)
    w.part = "trombone"; a, b = np.array([370.0, -540.0, 700.0]), np.array([640.0, -350.0, 680.0])
    for o in (0, 46):
        w.rod([a + UP * o, b + UP * o], 14, 14, 48, GOLD, normal=Z)
    w.rod([a, a + np.array([-26.0, 20, 0]), a + UP * 46], 14, 14, 22, GOLD, normal=Z)
    for m in range(3):
        w.ring(b + UP * 46 + W.unit(b - a) * (20 + 24 * m), W.unit(b - a), 22 + 22 * m, 26, 11, 10 + 4 * m, GOLD)
    w.part = "triangle"; c = np.array([-690.0, 280.0, 540.0])
    for q in range(3):
        a0, a1 = (math.pi / 2 + 2 * math.pi * (q + k) / 3 for k in (0.03, 0.92)); w.rod([c + np.array([math.cos(a0), math.sin(a0), 0]) * 92, c + np.array([math.cos(a1), math.sin(a1), 0]) * 92], 15, 15, 48, W.BLUE, normal=Z)
    w.part = "peaked cap in the air"
    for x, y, z, t in ((330.0, 690.0, 590.0, 0.5), (-250.0, 700.0, 620.0, -0.6)):
        c = np.array([x, y, z]); g = W.unit(np.array([t, 1.0, 0.3])); w.ring(c, g, 60, 32, 14, 14, JADE); w.ring(c + g * 24, g, 44, 13, 66, 13, RUBY); w.plate(c - g * 12 + W.unit(Z - g * g[2]) * 76, W.unit(g + Z * 0.4), X, (40, 10, 88), RUBY)


def park(w):
    w.part = "old man who would like it again"; c = np.array([-430.0, -470.0, 740.0]); h = c + np.array([10.0, 96, 10]); w.rod([h + np.array([-22.0, -14, 46]), h + np.array([0, -26.0, 50]), h + np.array([22.0, -14, 46])], 11, 10, 20, RUBY, normal=Z)
    for e in (-1, 1):
        w.ring(h + np.array([16.0 * e, 12, 42]), Z, 12, 8, 7, 9, W.BLUE)
    orb(w, h, np.array([44, 48, 42]), 24, GOLD, 11); w.ring(h + UP * 40, UP, 56, 11, 26, 13, W.BLUE); w.ring(h + UP * 58, UP, 30, 26, 11, 9, W.BLUE); orb(w, c, np.array([52, 62, 40]), 26, JADE, 11); w.part = "deck chair"
    def chair(c, a):
        s, u = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        for q in range(5):
            w.plate(c + s * (26 * q - 52) - Z * 24, W.unit(Z + u * 0.4), u, (24, 9, 200), RUBY if q % 2 else W.BLUE)
        for e in (-1, 1):
            w.rod([c + s * 72 * e - u * 130 + Z * 30, c + s * 72 * e + u * 120 - Z * 60], 14, 14, 52, GOLD, normal=s)
    chair(c, 0.0); chair(np.array([700.0, 430.0, 440.0]), 1.0); w.part = "duck with a page"; c = np.array([90.0, -440.0, 730.0]); h = c + np.array([-72.0, 84, 20]); w.ring(h + np.array([-8.0, 12, 34]), Z, 7, 9, 12, 8, W.BLUE); w.plate(h + np.array([-54.0, -8, 6]), UP, X, (32, 13, 52), GOLD); orb(w, h, np.array([38, 36, 34]), 22, JADE, 11); w.ring(c + np.array([-56.0, 42, 12]), W.unit(np.array([-0.3, 1.0, 0])), 22, 13, 13, 10, W.BLUE); orb(w, c, np.array([94, 50, 54]), 40, RUBY, 12)
    w.plate(c + np.array([104.0, 34, 0]), W.unit(UP - X * 0.5), X, (46, 12, 56), RUBY); sheet(w, h + np.array([-120.0, -40, 30]), W.unit(np.array([0.2, 0.2, 1.0])), W.unit(np.array([0.3, 1.0, 0])), 0.7, 11); w.part = "ice cream upside down"; c = np.array([-660.0, -420.0, 600.0])
    for m in range(5):
        w.ring(c + UP * (26 * m), UP, 44 - 9 * m, 24, 9, 12 - 2 * m, GOLD)
    for m in range(2):
        w.ring(c - UP * (24 + 20 * m), UP, 46 + 20 * m, 18, 28, 13 + 3 * m, W.BLUE)


def build(w):
    drum(w)
    park(w)
    band(w)
    gale(w)
    stand(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "drumstick", "hoop of the drum", "cord in zigzags", "leather tab", "painted band of the drum", "crown painted on the drum", "skin of the drum", "thin iron pillar", "curl of iron", "striped roof", "iron lace", "railing", "ball on top of the roof", "floor of the bandstand", "note", "page of music", "line of the wind", "leaf in the wind", "tuba", "red cheek", "man with the tuba", "cornet", "trombone", "triangle", "peaked cap in the air", "old man who would like it again", "deck chair", "duck with a page", "ice cream upside down")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bandstand", "membrane": "Kites", "cytoplasm": ("Sundayclub", "streams"), "sky": "Lessbrass"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Foxglove", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Pelican", "element": "Mass", "count": 3},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
