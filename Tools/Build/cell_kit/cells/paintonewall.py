"""A village of small grey houses in Taiwan that was going to be knocked down on account of nobody living in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "paintonewall"
SEED = 5299
NAME = "He Only Meant to Paint the One Wall"
DESCRIPTION = "There had been twelve hundred houses, for old soldiers who had come over the sea with nothing and could not go back. By the end there were eleven. Everybody else had taken the money and gone to live in a flat. He was eighty six, and he was the last one in his street, and a letter came to say that he should go too. He could not sleep. So he got up in the night, and he got some paint, and he painted a bird on the wall of his bedroom. He had not painted anything since his father showed him how when he was five. Then he did a cat. Then he did the outside. He went on getting up at three every morning, and he did the house next door, and all down the street, and the ground as well, and a dog, and some people he had known, and an aeroplane. Some students came by and saw it, and told everybody. Then eighty thousand people wrote to the mayor about it. A million people come every year now, and nobody is going to knock it down. He was still painting it when he was a hundred. If you had asked him he would have said that he had a bit more to do. The core is the wall of his bedroom. That is the first bird, there in the middle."
ORIGIN = {
    "maker": "an old man who could not sleep",
    "today": "if they are coming to knock it down then paint a bird on it",
    "needs": "a great round wall that is painted all over with a big bird in the middle and wavy stripes round it, and cats, flowers, faces and a sun, small houses with sloping roofs that crowd round it with every wall in stripes, dots and squares, a street with painted waves on it, an old man on a stool with a brush, a row of paint tins, a digger that has stopped and has a flower painted on its scoop, visitors with cameras, a bed with nobody in it, washing on a line, painted fish that swim up some steps, a real cat beside a painted cat, a postman with a very large bag, paper lamps on strings, and one wall that is still grey",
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
TEAM = (GOLD, JADE, RUBY)
BIRD = ("......cc.......gg...",
        "......ccc.....gggg..",
        ".......ccc....gvggvv",
        ".......cccc...gggg..",
        "vv.....ccccc..gggg..",
        "vvvv...cccccgggggg..",
        ".vvvvggccccccggggg..",
        "..vvvgggcccccggggg..",
        ".vvvvggggcccgggggg..",
        "vvv...ggggggggggg...",
        ".......ggggggggg....",
        ".........ggggg......",
        "..........v..v......",
        ".........vv.vv......")


def core_wall(w):
    """rings of wavy stripes round the middle of the front; the bird stands in a plain place"""
    r = np.random.default_rng(1924); w.part = "wavy stripe"

    def paint(x, y, d):
        a = math.atan2(d[1], d[0]); t = math.acos(max(-1, min(1, d[2]))) + 0.055 * math.sin(7 * a); k = int(t / 0.10)
        if t < 0.56:
            return W.BLUE
        return (GOLD, W.BLUE, JADE, W.BLUE, RUBY, W.BLUE)[k % 6]
    coat(w, paint, 1900, 486, size=(38, 22, 38)); K = lambda x, y: W.unit(np.array([x, y, math.sqrt(max(0.02, 1 - x * x - y * y))])); w.part = "the first bird"
    for j, row in enumerate(BIRD):
        for i, q in enumerate(row):
            if q != ".":
                p = K(-0.040 * (i - 9.5), 0.040 * (6.5 - j)); w.plate(p * (548 if q == "c" else 530), p, UP, (19, 18 if q != "c" else 14, 19), {"g": GOLD, "c": JADE, "v": RUBY}[q])
    w.part = "painted cat"
    for a in (0.6, 2.4, 3.6, 5.6):
        d = W.unit(np.array([math.cos(a) * 0.80, math.sin(a) * 0.80, 0.60])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 536; w.plate(c, d, s, (52, 16, 62), RUBY); w.plate(c + u * 48, d, s, (38, 16, 46), RUBY)
        for e in (-1, 1):
            w.plate(c + u * 74 + s * 16 * e, d, u, (13, 14, 16), RUBY); w.plate(c + u * 52 + s * 11 * e + d * 12, d, u, (9, 7, 9), GOLD)
        w.rod([c + s * 34 - u * 16, c + s * 62, c + s * 66 + u * 34], 9, 12, 28, RUBY, normal=d)
    w.part = "painted flower"
    for i in range(18):
        y = r.uniform(-0.8, 0.85); a = 2.4 * i; q = math.sqrt(1 - y * y); d = np.array([q * math.cos(a), y, q * math.sin(a)])
        if d[2] > 0.55:
            continue
        s = W.unit(np.cross(UP, d)); u = np.cross(d, s); T = TEAM[i % 3]; w.plate(d * 536, d, s, (26, 16, 26), TEAM[(i + 1) % 3])
        for z in range(6):
            b = math.tau * z / 6; v = s * math.cos(b) + u * math.sin(b); w.plate(d * 534 + v * 32, d, v, (24, 13, 32), T)


def pattern(k, i, j):
    """which team a bit of a house's wall is: k picks the pattern"""
    return (TEAM[j % 3], TEAM[i % 3], TEAM[(i + j) % 3], GOLD if (i + j) % 2 else RUBY, JADE if (i % 3 == 1 and j % 2) else W.BLUE, TEAM[(i // 2 + j // 2) % 3] if (i + j) % 3 else W.BLUE)[k]


def houses(w):
    r = np.random.default_rng(86); n = 15
    for ring in range(2):
        for h in range(n):
            a = math.pi / 2 + 0.60 + (math.tau - 1.20) * (h + 0.5 * ring) / (n - (0 if ring else 1)); o = -on_(a, 0, 1); s = np.cross(UP, o); R = 800 if ring == 0 else 985; b = on_(a, FL + (0 if ring == 0 else 190), R); k = int(r.integers(6)); wd, m = 210 if ring == 0 else 230, 7; g = wd / m; grey = ring == 0 and h == 2
            if ring and math.sin(a) > 0.62:
                continue
            w.part = "wall that is still grey" if grey else "painted house"
            for j in range(4):
                for i in range(m):
                    if j < 3 and i == 3:
                        continue
                    w.plate(b + s * (-wd / 2 + g * (i + 0.5)) + UP * (20 + 38 * j), o, s, (36, 16, g * 0.94), W.BLUE if grey else pattern(k, i, j))
            for e in (-1, 1):
                for j in range(4):
                    w.plate(b + s * (wd / 2 - 8) * e - o * 46 + UP * (20 + 38 * j), s, o, (36, 14, 72), W.BLUE)
            w.part = "door"; w.plate(b + UP * 56 - o * 4, o, UP, (g * 0.88, 9, 104), TEAM[(h + 1) % 3]); w.part = "window"
            for e in (-1, 1):
                w.plate(b + s * g * 2 * e + UP * 76 + o * 13, o, UP, (30, 8, 32), GOLD if h % 2 else JADE)
            w.part = "sloping roof"
            for e in (-1, 1):
                for i in range(5):
                    w.plate(b + s * (-wd / 2 + wd / 5 * (i + 0.5)) - o * (30 - 36 * e) + UP * 186, W.unit(UP + o * 0.55 * e), s, (78, 12, wd / 5 * 0.95), RUBY if i % 2 else W.BLUE)
            if ring:
                w.part = "bank under the upper street"; w.plate(b - o * 30 - UP * 12, UP, s, (150, 18, wd), W.BLUE)


def street(w):
    r = np.random.default_rng(10); w.part = "street with painted waves"
    for j in range(12):
        R = 60 + 58 * j; n = max(6, int(math.tau * R / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; f = R / 58 + 0.9 * math.sin(6 * a); w.plate(on_(a, FL - 12, R), UP, on_(a, 0, 1), (54, 16, math.tau * R / n * 0.95), (W.BLUE, JADE, W.BLUE, GOLD, W.BLUE, RUBY)[int(f) % 6])
    w.part = "steps"
    for q in range(8):
        c = on_(0.62, FL + 12 + 24 * q, 640 + 32 * q); w.plate(c, UP, on_(0.62 + 1.5708, 0, 1), (31, 20, 150), W.BLUE)
        if q % 2:
            w.part = "fish that swims up the steps"; s = on_(0.62 + 1.5708, 0, 1); p = c + UP * 14 + s * (28 if q % 4 == 1 else -28); w.plate(p, UP, s, (21, 7, 44), GOLD if q % 4 == 1 else JADE); w.plate(p - s * 32, UP, s, (24, 7, 14), RUBY); w.part = "steps"
    w.part = "paper lamp on a string"
    for e in (-1, 1):
        A = on_(math.pi / 2 + 0.70 * e, -290, 860); B = on_(math.pi / 2 + 1.9 * e, -250, 860); P = [A + (B - A) * t - UP * 90 * math.sin(math.pi * t) + on_(math.pi / 2 + 1.3 * e, 0, 170) * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)]; w.part = "string"; w.rod(P, 6, 6, 60, W.BLUE, normal=UP); w.part = "paper lamp on a string"
        for q, p in enumerate(P[1:-1]):
            w.ring(p - UP * 36, UP, 20, 36, 8, 8, TEAM[q % 3])


def people(w):
    f = lambda p: W.unit(np.array([-p[0], 0, -p[2]])); w.part = "old man on a stool"; c = np.array([150.0, FL, 700.0]); w.plate(c + UP * 40, UP, X, (52, 9, 52), RUBY)
    for x in (-18, 18):
        for z in (-18, 18):
            w.plate(c + X * x + Z * z + UP * 17, X, UP, (7, 7, 34), RUBY)
    w.plate(c + UP * 76, Z, UP, (54, 38, 60), JADE); w.plate(c + UP * 124, Z, UP, (30, 30, 31), GOLD); w.plate(c + UP * 144, UP, X, (44, 8, 44), W.BLUE); w.rod([c + np.array([-30.0, 96, 0]), c + np.array([-62.0, 92, -20]), c + np.array([-92.0, 124, -34])], 13, 13, 40, JADE, normal=Z); w.part = "brush"; w.plate(c + np.array([-104.0, 148, -40]), Z, W.unit(UP - X * 0.5), (7, 7, 44), RUBY); w.plate(c + np.array([-120.0, 178, -40]), Z, W.unit(UP - X * 0.5), (13, 11, 20), GOLD)
    for e in (-1, 1):
        w.rod([c + np.array([16.0 * e, 52, 14]), c + np.array([20.0 * e, 50, 56]), c + np.array([20.0 * e, 8, 60])], 15, 15, 42, W.BLUE, normal=X)
    w.part = "tin of paint"
    for q in range(6):
        p = np.array([30.0 - 48 * q, FL, 770.0 - 8 * q]); w.ring(p + UP * 18, UP, 17, 34, 7, 9, TEAM[q % 3]); w.plate(p + UP * 30, UP, X, (22, 5, 22), TEAM[(q + 1) % 3])
    w.part = "visitor with a camera"
    for x, z, T in ((-380.0, 560.0, RUBY), (-320.0, 620.0, GOLD), (400.0, 540.0, JADE), (-60.0, 640.0, JADE)):
        c = np.array([x, FL + 2, z]); g = f(c); man(w, c, g, T, 0.78, GOLD if T != GOLD else JADE, ((0.7, 1.4), (0.7, 1.4)), W.BLUE); w.plate(c + UP * 122 + g * 46, g, np.cross(UP, g), (18, 14, 28), RUBY if T != RUBY else JADE)
    w.part = "digger that has stopped"; c = np.array([-230.0, FL, 700.0]); g = W.unit(np.array([0.8, 0, 0.6])); s = np.cross(UP, g)
    for e in (-1, 1):
        w.plate(c + s * 40 * e + UP * 20, UP, g, (24, 38, 134), W.BLUE)
    w.plate(c + UP * 62, UP, g, (92, 36, 108), GOLD); w.plate(c + UP * 110 - g * 18, UP, g, (62, 54, 52), JADE); w.rod([c + UP * 84 + g * 40, c + UP * 170 + g * 84, c + UP * 104 + g * 146], 18, 18, 56, GOLD, normal=s); w.plate(c + UP * 72 + g * 156, W.unit(g + UP * 0.3), s, (54, 28, 74), RUBY); w.part = "flower on its scoop"; p = c + UP * 78 + g * 176; w.plate(p, W.unit(g + UP * 0.3), s, (13, 9, 13), JADE)
    for z in range(5):
        b = math.tau * z / 5; v = s * math.cos(b) + UP * math.sin(b); w.plate(p + v * 17, W.unit(g + UP * 0.3), v, (12, 7, 16), GOLD)
    w.part = "bed with nobody in it"; c = np.array([310.0, FL, 690.0]); w.plate(c + UP * 30, UP, Z, (76, 20, 136), W.BLUE); w.plate(c + UP * 47 + Z * 20, UP, Z, (80, 10, 90), RUBY); w.plate(c + UP * 48 - Z * 48, UP, X, (28, 12, 56), JADE); w.plate(c + UP * 52 - Z * 76, Z, X, (74, 10, 84), GOLD)
    w.part = "real cat beside a painted one"; c = np.array([60.0, FL, 640.0]); w.plate(c + UP * 22, Z, UP, (28, 28, 40), W.BLUE); w.plate(c + UP * 54, Z, UP, (23, 22, 22), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 71 + X * 8 * e, Z, UP, (7, 7, 11), W.BLUE); w.plate(c + UP * 56 + X * 6 * e + Z * 14, Z, UP, (5, 5, 5), JADE)
    w.part = "postman with a very large bag"; c = np.array([-450.0, FL + 2, 430.0]); g = W.unit(np.array([1.0, 0, 0.5])); man(w, c, g, JADE, 0.84, GOLD, ((0.2, 0.3), (0.6, 0.9)), RUBY); w.plate(c + UP * 76 - g * 48, g, UP, (84, 52, 92), W.BLUE)
    for q in range(5):
        w.plate(c + UP * (132 + 6 * (q % 2)) - g * (30 + 9 * q), W.unit(g + 0.2 * UP), UP, (44, 4, 30), GOLD if q % 2 else RUBY)
    w.part = "washing on a line"; A = np.array([440.0, -430.0, 520.0]); B = np.array([590.0, -430.0, 330.0]); d = W.unit(B - A); o = W.unit(np.cross(UP, d)); w.rod([A, (A + B) / 2 - UP * 8, B], 6, 6, 56, W.BLUE, normal=UP)
    for q in range(4):
        w.plate(A + (B - A) * (q + 0.5) / 4 - UP * 42, o, UP, (40, 6, 56), TEAM[q % 3])


def build(w):
    core_wall(w)
    people(w)
    street(w)
    houses(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wavy stripe", "the first bird", "painted cat", "painted flower", "wall that is still grey", "painted house", "door", "window", "sloping roof", "bank under the upper street", "street with painted waves", "steps", "fish that swims up the steps", "string", "paper lamp on a string", "old man on a stool", "brush", "tin of paint", "visitor with a camera", "digger that has stopped", "flower on its scoop", "bed with nobody in it", "real cat beside a painted one", "postman with a very large bag", "washing on a line")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Inthepalm", "cytoplasm": ("Chimneys", "clumps"), "sky": "Fromtheroof"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.44},
    {"species": "Peacock", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.4},
    {"species": "Banksia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bamboo", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "PeacockSpider", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Quetzal", "element": "Charge", "count": 3},
    {"species": "StalkEyedFly", "element": "Space", "count": 4},
]
HIVES = []
