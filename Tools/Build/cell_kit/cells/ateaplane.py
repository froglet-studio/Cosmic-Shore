"""A table laid for one, in the south of France, some time between 1978 and 1980."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "ateaplane"
SEED = 5332
NAME = "He Said That It Was the Bananas That Made Him Ill"
DESCRIPTION = "He was called Mister Eats Everything, and he did. The doctors had a look, and said that he had a stomach like a wall, twice as thick as it should be, and that he had better please himself. He had begun with a broken glass when he was nine. After that he had eighteen bicycles, and fifteen shopping trolleys, and seven televisions, and six chandeliers, and two beds, and a pair of skis. He had them cut up small, and he took a little oil first, and a lot of water after. Then somebody asked him about an aeroplane. It was a small one, with two seats. It took him very nearly two years, at about two pounds a day, and he said that the tyres were a trouble but the rest of it was quite all right. They gave him a brass plate to say that he had done it, and he ate the plate. What he could not manage was a boiled egg. Eggs did not agree with him, and bananas were worse. The core is Mister Eats Everything, and that is the tail that is still to come."
ORIGIN = {
    "maker": "a stomach with very thick walls",
    "today": "if you are going to eat an aeroplane then have it cut up small",
    "needs": "a great face with a moustache and a beret and a napkin round its neck, an aeroplane that is going into its mouth nose first, a checked table cloth, an enormous knife and fork, a bicycle on a plate, a television on a plate with a slice gone, a shopping trolley with parsley, a chandelier in a dish, a bed with a fork in it, a bottle of oil and a jug of water, a brass plate with a bite out of it, a waiter with a wheel under a cover, a doctor who is holding up a picture of a stomach with bolts in it, a boiled egg and a banana sent back a long way off, a cook with a saw, people looking over the edge of the table, bolts, and a cat who has been offered a tyre",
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
def on_face(x, y, r):
    """A place on the front of the core, x to the left on the screen and y up, at a distance r from the middle."""
    d = W.unit(np.array([x, y, math.sqrt(max(1.0, 500.0 ** 2 - x * x - y * y))])); return d * r, d


def face(w):
    n = 840
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); p = d * 482
        if y > 0.66 or (d[2] > 0 and (p[0] / 150) ** 2 + ((p[1] + 165) / 105) ** 2 < 1):
            continue
        hair = d[2] < -0.12 and y > -0.35; w.part = "hair" if hair else "face"; w.plate(p, d, W.unit(UP - d * d[1]) if hair else W.unit(np.cross(UP, d) + 0.001 * X), (31, 12, 48) if hair else (34, 11, 46), RUBY if hair and i % 2 else W.BLUE)
    w.part = "beret"
    for i in range(150):
        t = math.sqrt((i + 0.5) / 150); a = 2.399963 * i; R = 440 * t; h = 486 - 120 * t ** 3; w.plate(np.array([R * math.cos(a) + 46, h + 0.10 * R * math.cos(a), R * math.sin(a)]), W.unit(UP + on_(a, 0, 0.8 * t * t)), on_(a, 0, 1), (56, 20, 58), JADE)
    w.ring(np.array([10.0, 326, 0]), W.unit(UP - X * 0.05), 402, 46, 26, 42, RUBY); w.rod([np.array([46.0, 498, 0]), np.array([52.0, 560, 0])], 22, 22, 58, JADE, normal=Z)
    w.part = "eye"
    for e in (-1, 1):
        p, d = on_face(156 * e, 128, 514); u = W.unit(UP - d * d[1]); w.ring(p, d, 60, 24, 13, 20, JADE); w.plate(p - u * 10, d, u, (42, 16, 42), RUBY); w.part = "eyebrow"
        for q in range(5):
            p, d = on_face((80 + 38 * q) * e, 226 + (4, 18, 24, 18, 4)[q], 520); w.plate(p, d, W.unit(UP - d * d[1] + X * 0.25 * e), (33, 24, 36), RUBY)
        w.part = "eye"
    w.part = "nose"
    for y, wide, out in ((120, 40, 18), (72, 50, 32), (24, 74, 48)):
        p, d = on_face(0, y, 486 + out); w.plate(p, d, UP, (wide, 34 + out, 45), GOLD)
    w.part = "moustache"
    for e in (-1, 1):
        for q in range(8):
            x = 24 + 40 * q; y = -34 - 7 * q + 1.9 * q * q; p, d = on_face(x * e, y, 534 - 2 * q); w.plate(p, d, W.unit(np.array([e, (-7 + 3.8 * q) / 40, 0.0])), (52 - 5 * q, 34, 40), RUBY)
    w.part = "lip"
    for q in range(26):
        t = math.tau * q / 26; p, d = on_face(156 * math.cos(t), -165 + 108 * math.sin(t), 508); w.plate(p, d, W.unit(np.array([-156 * math.sin(t), 108 * math.cos(t), 0.0])), (24, 30, 32), GOLD)
    w.part = "napkin round his neck"
    for q in range(15):
        a = math.pi * (q + 0.5) / 15; k = 1 - abs(q - 7) / 9
        for j in range(4):
            p = on_(a, -366 - 48 * j, 392 + 30 * j)
            if k * 4.6 > j:
                w.plate(p, W.unit(on_(a, 0.35, 1)), W.unit(UP - on_(a, 0, 0.5)), (78, 9, 50), W.BLUE if (q + j) % 2 else RUBY)


def aeroplane(w):
    o = np.array([0.0, -165.0, 440.0]); g = W.unit(np.array([0.86, 0.10, 0.44])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "body of the aeroplane"
    for q in range(12):
        k = 1 - 0.055 * q; w.ring(o + g * (60 + 42 * q), g, 72 * k, 39, 13, 14, GOLD if q % 3 else JADE)
    w.part = "window of the aeroplane"
    for q in range(3):
        for e in (-1, 1):
            w.plate(o + g * (150 + 54 * q) + s * 74 * e + u * 22, s * e, g, (30, 9, 34), W.BLUE)
    w.part = "wing of the aeroplane"; b = o + g * 170 + u * 70
    for e in (-1, 1):
        for q in range(6 if e < 0 else 4):
            for j in range(3):
                w.plate(b + s * (40 + 50 * q) * e + g * (-34 + 40 * j) + u * 4 * q, u, s, (38, 13, 48), GOLD if q % 5 != 3 else RUBY)
    w.part = "tail of the aeroplane"; b = o + g * 556
    for e in (-1, 1):
        for q in range(3):
            w.plate(b + s * (44 + 36 * q) * e - g * 6 * q, u, s, (72 - 10 * q, 11, 34), GOLD)
    for q in range(4):
        w.plate(b + u * (48 + 38 * q) - g * (-6 * q), s, u, (84 - 12 * q, 11, 36), RUBY if q == 2 else GOLD)
    w.part = "bite"; r = np.random.default_rng(6)
    for q in range(16):
        d = W.unit(r.normal(size=3) + np.array([0, -0.6, 1.2])); w.plate(np.array([-40.0, -250, 600]) + d * r.uniform(30, 130), d, W.tangent_pair(d)[0], (16, 9, 22), GOLD if q % 3 else JADE)


def dish(w, c, r, T=W.BLUE):
    w.part = "plate"; w.ring(c + UP * 9, UP, r, 13, 34, int(r / 5.5), T); w.ring(c + UP * 5, UP, r - 36, 8, 30, int(r / 7), W.BLUE)
    for i in range(12):
        t = math.sqrt((i + 0.5) / 12); a = 2.399963 * i; w.plate(c + on_(a, 4, (r - 58) * t), UP, on_(a, 0, 1), (30, 7, 30), W.BLUE)


def table(w):
    w.part = "checked table cloth"
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i, 80.0 * j
            if x * x + z * z < 890 ** 2:
                w.plate(np.array([x, FL - 12, z]), UP, X, (78, 10, 78), (RUBY if i % 2 and j % 2 else W.BLUE))
    w.part = "edge of the table cloth"; n = 56
    for i in range(n):
        a = math.tau * i / n
        for j in range(2):
            w.plate(on_(a, FL - 46 - 58 * j, 898 + 12 * math.sin(10 * a)), on_(a, 0, 1), UP, (92, 9, 57), RUBY if (i + j) % 2 else W.BLUE)
    w.part = "enormous fork"; c = np.array([-250.0, FL + 10, 640.0]); g = W.unit(np.array([-0.10, 0, -1.0])); s = np.cross(UP, g); w.rod([c - g * 210, c + g * 10], 30, 14, 56, JADE, normal=UP); w.plate(c + g * 40, UP, s, (56, 14, 112), JADE)
    for q in range(4):
        w.plate(c + g * 116 + s * (-42 + 28 * q), UP, g, (14, 13, 92), JADE)
    w.part = "enormous knife"; c = np.array([250.0, FL + 10, 640.0]); w.rod([c + Z * 210, c + Z * 30], 34, 16, 60, RUBY, normal=UP)
    for q in range(4):
        w.plate(c + Z * (4 - 50 * q) + X * 4 * q, UP, Z, (50 - 7 * q, 12, 48), JADE)


def everybody(w):
    c = np.array([0.0, FL, 670.0]); dish(w, c, 158); w.part = "bicycle on a plate"; b = c + UP * 66
    for e in (-1, 1):
        w.ring(b + X * 66 * e, Z, 46, 11, 9, 18, RUBY)
        for q in range(4):
            a = 0.785 * q; w.plate(b + X * 66 * e, Z, np.array([math.cos(a), math.sin(a), 0]), (4, 3 + q, 74), JADE)
    for P in ((-66, 0, -18, 62), (-18, 62, 48, 62), (48, 62, 66, 0), (-18, 62, 0, 2), (0, 2, 48, 62)):
        w.rod([b + X * P[0] + UP * P[1] + Z * 11, b + X * P[2] + UP * P[3] + Z * 11], 9, 9, 60, GOLD, normal=Z)
    w.plate(b - X * 22 + UP * 78 + Z * 11, UP, X, (18, 9, 36), RUBY); w.plate(b + X * 52 + UP * 80 + Z * 11, UP, Z, (9, 9, 46), RUBY)
    c = on_(0.40, FL, 740); dish(w, c, 120, GOLD); w.part = "television with a slice gone"; f = W.unit(np.array([-0.5, 0, 0.85])); s = np.cross(UP, f)
    for x in range(-2, 3):
        for y in range(4):
            if x + y > 3:
                continue
            w.plate(c + s * 32 * x + UP * (26 + 30 * y), f, UP, (30, 74, 28), RUBY if abs(x) == 2 or y in (0, 3) else JADE)
    c = on_(2.76, FL, 740); dish(w, c, 124, GOLD); w.part = "shopping trolley"; f = W.unit(np.array([0.8, 0, 0.6])); s = np.cross(UP, f)
    for y in range(4):
        for e in (-1, 1):
            w.plate(c + UP * (50 + 24 * y) + s * (30 + 4 * y) * e, s, f, (6, 6, 96 + 8 * y), JADE); w.plate(c + UP * (50 + 24 * y) + f * (50 + 4 * y) * e, f, s, (6, 6, 56 + 8 * y), JADE)
    for q in range(5):
        for e in (-1, 1):
            w.plate(c + UP * 86 + s * 43 * e + f * (-40 + 20 * q), s, UP, (5, 5, 84), JADE)
    w.plate(c - f * 72 + UP * 134, UP, s, (11, 11, 80), RUBY)
    for e in (-1, 1):
        for x in (-34, 34):
            w.ring(c + f * x + s * 28 * e + UP * 24, s, 11, 8, 8, 8, RUBY)
    w.part = "parsley"
    for q in range(6):
        w.plate(c + on_(q, 20, 88), W.unit(UP + on_(q, 0, 0.6)), on_(q, 0, 1), (25, 7, 32), JADE)
    c = on_(0.06, FL, 760); dish(w, c, 116); w.part = "chandelier in a dish"
    for q in range(3):
        w.ring(c + UP * (34 + 40 * q), UP, 74 - 22 * q, 9, 9, 16 - 4 * q, GOLD)
        for i in range(8 - 2 * q):
            a = math.tau * i / (8 - 2 * q); w.plate(c + on_(a, 54 + 40 * q, 74 - 22 * q), on_(a, 0, 1), UP, (9, 9, 26), W.BLUE); w.plate(c + on_(a, 18 + 40 * q, 74 - 22 * q), on_(a, 0, 1), UP, (10, 10, 17), JADE)
    c = on_(3.10, FL, 760); dish(w, c, 126, JADE); w.part = "bed with a fork in it"; f = W.unit(np.array([0.9, 0, 0.4])); s = np.cross(UP, f); w.plate(c + UP * 40, UP, f, (94, 26, 170), W.BLUE); w.plate(c + UP * 59 - f * 26, UP, f, (98, 10, 112), RUBY); w.plate(c + UP * 62 + f * 60, UP, s, (36, 16, 70), W.BLUE); w.plate(c + UP * 70 + f * 92, f, s, (100, 11, 98), GOLD); w.plate(c + UP * 118 - f * 26, W.unit(X), W.unit(UP + s * 0.2), (13, 13, 100), JADE)
    w.part = "bottle of oil"; c = on_(0.72, FL, 690)
    for q, (r_, h) in enumerate(((44, 50), (44, 50), (44, 50), (30, 34), (17, 44), (17, 44))):
        w.ring(c + UP * (28 + (0, 52, 104, 148, 188, 234)[q]), UP, r_, h, 11, 11 if r_ > 20 else 7, GOLD if q in (1, 2) else W.BLUE)
    w.plate(c + UP * 264, UP, X, (26, 18, 26), RUBY); w.part = "jug of water"; c = on_(2.46, FL, 690)
    for q in range(4):
        w.ring(c + UP * (30 + 48 * q), UP, (52, 58, 50, 42)[q], 46, 11, 13, JADE if q < 3 else W.BLUE)
    w.ring(c + UP * 104 - X * 76, Z, 42, 14, 13, 12, W.BLUE)
    w.part = "brass plate with a bite out of it"; c = np.array([-130.0, FL + 60, 860.0]); f = W.unit(np.array([0.1, 0.35, 1.0])); u = W.unit(UP - f * f[1]); s = np.cross(u, f)
    for x in range(5):
        for y in range(3):
            if (x, y) not in ((0, 2), (1, 2), (0, 1)):
                w.plate(c + s * (-56 + 28 * x) + u * (-28 + 28 * y), f, s, (26, 9, 26), GOLD); w.plate(c + s * (-56 + 28 * x) + u * (-28 + 28 * y) + f * 7, f, s, (5, 5, 18), RUBY)
    w.part = "waiter with a wheel under a cover"; c = np.array([150.0, FL + 2, 880.0]); f = W.unit(np.array([-0.8, 0, 0.3])); folk(w, c, f, RUBY, 1.05, GOLD, ((0.9, 0.5), (0.3, -0.7)), W.BLUE); p = c + f * 74 + UP * 112; w.plate(p, UP, f, (76, 6, 76), JADE); w.ring(p + UP * 16, UP, 26, 14, 11, 12, RUBY)
    w.part = "doctor with a picture of a stomach"; a = 0.92; c = on_(a, FL + 2, 830); f = -on_(a, 0, 1); s = np.cross(UP, f); folk(w, c, f, W.BLUE, 1.15, GOLD, ((0.5, 1.4), (0.5, 1.4)), W.BLUE); p = c + UP * 232 + f * 30; w.plate(p, f, UP, (130, 9, 130), W.BLUE); w.part = "stomach with bolts in it"
    for q in range(9):
        t = 0.6 + 0.55 * q; w.plate(p + f * 9 + (s * math.cos(t) * 40 + UP * math.sin(t) * 44), f, -s * math.sin(t) + UP * math.cos(t), (17, 8, 24), RUBY)
    for q in range(4):
        w.plate(p + f * 10 + s * (-15 + 11 * q) + UP * (-12 + 9 * (q % 2)), f, UP, (8, 8, 8), JADE)
    w.part = "boiled egg that was sent back"; c = on_(5.75, FL, 760); w.ring(c + UP * 26, UP, 28, 48, 10, 9, JADE)
    for i in range(26):
        y = 1 - 1.6 * (i + 0.5) / 26; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.plate(c + UP * 74 + d * np.array([36, 50, 36]), d, W.unit(np.cross(d, UP) + 0.01 * X), (22, 8, 24), W.BLUE)
    w.part = "banana that was sent back"; c = on_(3.70, FL + 60, 760); w.rod([c + X * 90 * math.cos(t) - UP * 76 * math.sin(t) + UP * 34 for t in np.linspace(0.15, 3.0, 8)], 40, 38, 40, GOLD, normal=Z)
    w.part = "cook with a saw"; c = np.array([330.0, FL + 2, 830.0]); f = W.unit(np.array([-0.6, 0, 0.6])); folk(w, c, f, W.BLUE, 1.05, GOLD, ((0.9, 0.0), (0.4, 0.4)), W.BLUE); w.ring(c + UP * 158, UP, 26, 34, 12, 9, W.BLUE); w.plate(c + f * 96 + UP * 92, np.cross(UP, f), f, (22, 5, 82), JADE)
    w.part = "somebody looking over the edge"
    for q in range(12):
        a = -0.75 + 0.42 * q + (0.4 if q > 4 else 0)
        if 0.86 < math.sin(a):
            continue
        c = on_(a, FL + 44, 985); f = -on_(a, 0, 1); s = np.cross(UP, f)
        for i in range(24):
            y = 1 - 2 * (i + 0.5) / 24; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + UP * 20 + d * 44, d, W.unit(np.cross(d, UP) + 0.01 * X), (26, 9, 26), GOLD if y < 0.45 else (RUBY, JADE)[q % 2])
        for e in (-1, 1):
            w.plate(c + f * 48 + s * 16 * e + UP * 24, f, UP, (13, 9, 17), JADE if q % 2 == 0 else RUBY); w.plate(on_(a, FL + 6, 912) + s * 48 * e, UP, f, (30, 13, 44), GOLD)
    w.part = "bolt"; r = np.random.default_rng(8)
    for q in range(22):
        a = r.uniform(0, math.tau); R = r.uniform(560, 860); p = on_(a, FL + 13, R); w.ring(p, UP, 9, 13, 8, 6, JADE)
    w.part = "cat who has been offered a tyre"; c = np.array([-330.0, FL + 2, 770.0]); f = W.unit(np.array([0.8, 0, 0.5])); s = np.cross(UP, f); w.plate(c + UP * 36, W.unit(f + UP * 0.3), UP, (42, 40, 70), RUBY); w.plate(c + UP * 88 + f * 6, f, UP, (40, 34, 36), RUBY); w.rod([c - f * 24 + UP * 9, c - f * 54 + UP * 9, c - f * 64 + UP * 40, c - f * 50 + UP * 62], 12, 12, 30, RUBY, normal=s); w.ring(c + f * 74 + UP * 17, UP, 36, 26, 18, 13, W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 113 + f * 4 + s * 13 * e, f, W.unit(UP + s * 0.2 * e), (14, 9, 18), RUBY); w.plate(c + UP * 91 + f * 25 + s * 9 * e, f, UP, (9, 6, 9), JADE)


def build(w):
    face(w)
    aeroplane(w)
    everybody(w)
    table(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hair", "beret", "eye", "eyebrow", "nose", "moustache", "lip", "napkin round his neck", "body of the aeroplane", "window of the aeroplane", "wing of the aeroplane", "tail of the aeroplane", "bite", "plate", "checked table cloth", "edge of the table cloth", "enormous fork", "enormous knife", "bicycle on a plate", "television with a slice gone", "shopping trolley", "parsley", "chandelier in a dish", "bed with a fork in it", "bottle of oil", "jug of water", "brass plate with a bite out of it", "waiter with a wheel under a cover", "doctor with a picture of a stomach", "stomach with bolts in it", "boiled egg that was sent back", "banana that was sent back", "cook with a saw", "somebody looking over the edge", "bolt", "cat who has been offered a tyre")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Molecule", "membrane": "Isthisoneanybodys", "cytoplasm": ("Bolt", "streams"), "sky": "Beingreasonable"}
FLORA = [
    {"species": "Banana", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Artichoke", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Ostrich", "element": "Mass", "count": 4},
    {"species": "Shoebill", "element": "Time", "count": 3},
    {"species": "Balistoides", "element": "Charge", "count": 2},
    {"species": "Weta", "element": "Space", "count": 4},
]
HIVES = []
