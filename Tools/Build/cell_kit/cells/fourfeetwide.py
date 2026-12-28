"""The front hall of the White House, on the twenty-second of February 1837, with a smell in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "fourfeetwide"
SEED = 5303
NAME = "It Was Four Feet Wide and Everybody Was Asked"
DESCRIPTION = "A farmer in New York State had a hundred and fifty cows and he thought well of the president. So he made him a cheese. It took four days of milk, and it was four feet wide and two feet thick and as heavy as a horse, and it went by wagon with twenty-four grey horses in front, and then by boat. The president said thank you. He gave a piece to everybody he knew. He had it with his breakfast. A year went by, and then most of another one, and it was still there in the hall, and it was getting stronger. He only had two weeks left in the job. So he put a notice in the newspaper to say that anybody at all could come in and have some. Ten thousand people did. They came with knives, and with bread in their pockets, and they shut the shops, and the senators went. It was gone in two hours. It was trodden into the carpet, and it was on the curtains and the chairs, and you could smell it on the other side of the road. The next president moved in, and he had to have the whole place aired for days, and he made it a rule that there would be nothing to eat at parties. The core is the cheese. You are a bit late."
ORIGIN = {
    "maker": "a farmer who thought big",
    "today": "if you cannot finish it then open the front door",
    "needs": "an enormous round cheese with a cloth band round it and a great wedge cut out of the front, holes in the inside and crumbs falling out, a crowd all round it with knives held up and bits of cheese on them, ladies in wide skirts, men in tall hats, two boys up a column, a ladder against the cheese with a man on it, a hall with white columns and long curtains, a big staircase with more people coming down it, three hanging lamps with candles, a carpet with footprints of cheese going off in every direction, mice in a line, a dog on its back who cannot manage any more, a tall thin old president with a stick who is holding his nose, a clerk with a list, and a wagon outside the door with grey horses",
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


def cheese(w):
    """a round cheese stood on its edge towards the door: rind on the ball, a wedge taken out of the front, holes in what is left"""
    r = np.random.default_rng(1400); hole = [(0.05, 0.56, 0.10), (-0.36, 0.42, 0.085), (0.38, 0.40, 0.11), (0.50, 0.02, 0.09), (-0.52, 0.05, 0.11), (-0.24, -0.02, 0.07), (0.20, 0.17, 0.065), (-0.42, -0.38, 0.09), (0.44, -0.42, 0.08), (-0.05, 0.27, 0.055)]; n = 2000
    wedge = lambda x, y: y < -0.02 and abs(x) < 0.40 * (-0.02 - y) / 0.6 and y > -0.62
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); s = W.unit(np.cross(UP, d))
        if d[2] > 0.42:
            if any((d[0] - x) ** 2 + (d[1] - v) ** 2 < k * k for x, v, k in hole) or wedge(d[0], d[1]):
                w.part = "back of a hole in the cheese"
                if d[2] > 0.5:
                    w.plate(d * 440, d, s, (34, 14, 38), RUBY)
                continue
            w.part = "cut side of the cheese"; w.plate(d * 492, d, s, (32, 22, 38), GOLD)
        else:
            w.part = "cloth round the cheese" if d[2] < 0.36 else "rind"; T = RUBY if d[2] >= 0.30 else (W.BLUE if int((math.atan2(d[1], d[0]) + 4) * 5) % 2 else JADE); w.plate(d * (500 if d[2] < 0.30 else 512), d, s, (32, 22, 38), T)
    w.part = "edge of a hole in the cheese"
    for x, v, k in hole:
        d = W.unit(np.array([x, v, math.sqrt(1 - x * x - v * v)])); w.ring(d * 500, d, k * 500 + 5, 9, 24, max(8, int(k * 160)), GOLD)
    w.part = "side of the missing wedge"
    for e in (-1, 1):
        for i in range(7):
            t = (i + 0.5) / 7; x, y = e * 0.40 * t, -0.02 - 0.6 * t; z = math.sqrt(1 - x * x - y * y); c = np.array([x, y, z]) * 474; w.plate(c, W.unit(np.array([e * 0.83, 0.55, 0])), W.unit(np.array([x, y, z])), (40, 12, 74), GOLD)
    w.part = "crumb"
    for i in range(70):
        a = math.pi / 2 + 0.5 * r.normal(); R = 520 + 230 * r.random(); y = FL + 12 + (300 * r.random() if i % 3 == 0 and R < 640 else 4); w.plate(on_(a, y, R), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (r.uniform(12, 26), 12, r.uniform(12, 26)), GOLD)


def guest(w, c, f, i, r):
    """one of the crowd: a skirt or a coat, a head, a hat, an arm up with a knife"""
    f = W.unit(f); s = np.cross(UP, f); T = (JADE, RUBY, W.BLUE)[i % 3]; w.part = "lady in a wide skirt" if i % 2 else "man in a tall hat"
    if i % 2:
        for q in range(3):
            w.ring(c + UP * (16 + 30 * q), UP, 44 - 12 * q, 29, 9, 9, T)
        w.plate(c + UP * 108, f, UP, (30, 24, 40), T); w.plate(c + UP * 143, f, UP, (22, 22, 24), GOLD); w.plate(c + UP * 158 - f * 8, W.unit(UP - f * 0.7), s, (32, 9, 34), RUBY if T != RUBY else JADE); y = 120
    else:
        for e in (-1, 1):
            w.plate(c + s * 11 * e + UP * 28, f, UP, (16, 16, 54), W.BLUE if T != W.BLUE else RUBY)
        w.plate(c + UP * 84, f, UP, (42, 26, 54), T); w.plate(c + UP * 126, f, UP, (22, 22, 24), GOLD); w.plate(c + UP * 142, UP, f, (42, 6, 42), T if T != W.BLUE else JADE); w.plate(c + UP * 163, UP, f, (26, 32, 26), T if T != W.BLUE else JADE); y = 102
    e = 1 if r.random() < 0.5 else -1; a = c + UP * y + s * 22 * e; b = a + f * 26 + UP * 46 + s * 12 * e; w.rod([a, (a + b) / 2 + s * 9 * e, b], 10, 10, 28, T, normal=f); w.part = "knife held up"
    w.plate(b + UP * 26, s, W.unit(UP + f * 0.3), (9, 5, 40), W.BLUE); w.part = "bit of cheese on a knife"; w.plate(b + UP * 52 + f * 8, f, UP, (17, 14, 15), GOLD)


def crowd(w):
    r = np.random.default_rng(10000); k = 0
    for ring, R in enumerate((590, 690, 790)):
        n = (24, 28, 32)[ring]
        for i in range(n):
            a = math.tau * (i + 0.5 * (ring % 2)) / n + 0.04 * r.normal(); q = abs((a - math.pi / 2 + math.pi) % math.tau - math.pi)
            if q < (0.16, 0.30, 0.46)[ring] or (ring == 2 and abs(a - 3 * math.pi / 2) < 0.34):
                continue
            guest(w, on_(a, FL + 2, R + 9 * r.normal()), -on_(a, 0, 1), k, r); k += 1


def hall(w):
    r = np.random.default_rng(1837); w.part = "carpet"
    for j in range(15):
        R = 40 + 61 * j; n = max(6, int(math.tau * R / 82))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; w.plate(on_(a, FL - 12, R), UP, on_(a, 0, 1), (57, 15, math.tau * R / n * 0.96), RUBY if j % 5 == 3 else W.BLUE if (i + j) % 6 else JADE)
    w.part = "footprint of cheese"
    for a in (0.9, 1.35, 1.8, 2.25, 0.3, 2.9, 3.9, 5.5):
        for q in range(8):
            p = on_(a + 0.05 * math.sin(q), FL + 1, 545 + 42 * q); s = on_(a + 1.5708, 0, 1); w.plate(p + s * (11 if q % 2 else -11), UP, on_(a, 0, 1), (12, 6, 25), GOLD)
    w.part = "white column"
    for i in range(16):
        a = math.pi / 2 + 0.62 + (math.tau - 1.24) * i / 15; b = on_(a, 0, 905); w.part = "white column"
        for q in range(8):
            w.ring(b + UP * (FL + 60 + 84 * q), UP, 34, 80, 16, 9, W.BLUE)
        w.plate(b + UP * (FL + 10), UP, on_(a, 0, 1), (96, 20, 96), W.BLUE); w.plate(b + UP * (FL + 700), UP, on_(a, 0, 1), (100, 24, 100), GOLD); w.part = "long curtain"
        if i < 15 and i != 7:
            m = a + (math.tau - 1.24) / 30; o = -on_(m, 0, 1); s = np.cross(UP, o)
            for v in range(5):
                x = -86 + 43 * v
                for q in range(4):
                    w.plate(on_(m, FL + 88 + 150 * q, 960) + s * x * (1 + (0.12 if q == 0 else 0)) + o * (12 if v % 2 else -8), W.unit(o + s * (0.3 if v % 2 else -0.3)), UP, (40, 11, 146), RUBY if q < 3 else GOLD)
    w.part = "beam round the ceiling"
    for i in range(30):
        a = math.pi / 2 + 0.60 + (math.tau - 1.20) * (i + 0.5) / 30; w.plate(on_(a, FL + 738, 905), UP, on_(a + 1.5708, 0, 1), (112, 34, 158), W.BLUE if i % 2 else JADE)
    w.part = "hanging lamp with candles"
    for a, R, y in ((0.35, 700, 330.0), (math.pi - 0.35, 700, 330.0), (3 * math.pi / 2, 690, 360.0)):
        c = on_(a, y, R); w.rod([c + UP * 260, c], 8, 8, 60, GOLD, normal=X)
        for k, q in ((92, 0), (56, 46)):
            w.ring(c + UP * q, UP, k, 12, 12, 14, GOLD)
            for i in range(8):
                p = c + on_(math.tau * i / 8, q + 26, k); w.plate(p, X, UP, (9, 9, 30), W.BLUE); w.plate(p + UP * 23, X, UP, (8, 8, 12), RUBY)
        for i in range(12):
            w.plate(c + on_(math.tau * i / 12, -28, 74), on_(math.tau * i / 12, 0, 1), UP, (9, 7, 40), JADE)


def bits(w):
    r = np.random.default_rng(22); w.part = "big staircase"
    for q in range(9):
        w.plate(np.array([0.0, FL + 14 + 26 * q, -640.0 - 30 * q]), UP, X, (31, 24, 300 - 8 * q), W.BLUE if q % 2 else JADE)
        if q % 2 == 0:
            guest(w, np.array([-100.0 + 70 * (q // 2 % 4), FL + 28 + 26 * q, -640.0 - 30 * q]), Z, q + (q // 2), r)
    w.part = "ladder against the cheese"; A = np.array([-330.0, FL, 640.0]); B = np.array([-250.0, -120.0, 505.0])
    for e in (-1, 1):
        w.rod([A + X * 19 * e, B + X * 19 * e], 9, 9, 66, JADE, normal=Z)
    for q in range(11):
        w.plate(A + (B - A) * (q + 0.5) / 11, W.unit(B - A), X, (9, 8, 28), JADE)
    p = A + (B - A) * 0.62 + np.array([0, 0, 38.0]); w.part = "man on the ladder"; w.plate(p + UP * 36, Z, UP, (42, 26, 56), RUBY); w.plate(p + UP * 80, Z, UP, (23, 22, 25), GOLD); w.plate(p + UP * 97, UP, X, (42, 6, 42), W.BLUE)
    for e in (-1, 1):
        w.plate(p + X * 11 * e - UP * 20, Z, UP, (15, 15, 50), W.BLUE); w.rod([p + X * 24 * e + UP * 52, p + X * 30 * e + UP * 92 - Z * 24], 10, 10, 26, RUBY, normal=Z)
    w.part = "president holding his nose"; c = np.array([150.0, FL + 2, 820.0]); f = W.unit(np.array([-0.35, 0, -1.0])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.plate(c + s * 13 * e + UP * 46, f, UP, (17, 17, 90), W.BLUE)
    w.plate(c + UP * 134, f, UP, (46, 28, 82), JADE); w.plate(c + UP * 194, f, UP, (24, 26, 34), GOLD); w.plate(c + UP * 222 - f * 4, f, UP, (30, 24, 24), W.BLUE); w.rod([c + s * 28 + UP * 164, c + s * 46 + UP * 156 + f * 26, c + s * 6 + UP * 192 + f * 28], 11, 11, 34, JADE, normal=UP); w.rod([c - s * 28 + UP * 164, c - s * 44 + UP * 122 + f * 12, c - s * 44 + UP * 100 + f * 40], 11, 11, 34, JADE, normal=UP); w.part = "stick"; w.plate(c - s * 44 + UP * 48 + f * 44, f, UP, (8, 8, 94), RUBY)
    w.part = "clerk with a list"; c = np.array([-170.0, FL + 2, 830.0]); man(w, c, Z, RUBY, 0.84, GOLD, ((0.7, 0.4), (0.8, 0.8)), W.BLUE); w.rod([c + np.array([-30.0, 104, 54]), c + np.array([-34.0, 60, 58]), c + np.array([-36.0, 12, 62]), c + np.array([-30.0, 6, 108])], 30, 4, 44, W.BLUE, normal=X)
    w.part = "mouse in a line"
    for q in range(9):
        c = np.array([-30.0 + 24 * q, FL + 12, 740.0 + 12 * math.sin(q)]); w.plate(c, UP, X, (13, 14, 19), JADE); w.plate(c + X * 13 + UP * 3, UP, X, (8, 9, 9), JADE); w.plate(c + UP * 13, UP, X, (10, 9, 11), GOLD)
    w.part = "dog who cannot manage any more"; c = np.array([0.0, FL + 22, 850.0]); w.plate(c, UP, X, (42, 36, 72), RUBY); w.plate(c + X * 54 + UP * 2, UP, X, (28, 26, 34), RUBY); w.plate(c - X * 54, Z, W.unit(-X + UP * 0.4), (7, 7, 34), RUBY)
    for x in (-24, 24):
        for z in (-13, 13):
            w.plate(c + X * x + Z * z + UP * 31, Z, W.unit(UP + X * 0.3 * np.sign(x)), (9, 9, 26), RUBY)
    w.part = "boy up a column"
    for a in (math.pi / 2 + 0.62, math.pi / 2 - 0.62):
        c = on_(a, FL + 330, 852); o = -on_(a, 0, 1); s = np.cross(UP, o); w.plate(c + UP * 20, o, UP, (32, 22, 46), JADE); w.plate(c + UP * 57, o, UP, (21, 21, 22), GOLD)
        for e in (-1, 1):
            w.rod([c + s * 16 * e + UP * 34, c + s * 42 * e + UP * 44 - o * 26], 9, 9, 28, JADE, normal=UP); w.rod([c + s * 9 * e - UP * 4, c + s * 34 * e - UP * 22 - o * 20], 12, 12, 30, RUBY, normal=UP)
    w.part = "wagon outside the door"; c = np.array([-560.0, FL + 6, 560.0]); g = W.unit(np.array([0.7, 0, 0.72])); s = np.cross(UP, g); w.plate(c + UP * 58, UP, g, (84, 14, 130), JADE)
    for e in (-1, 1):
        for x in (-44, 44):
            w.ring(c + g * x + s * 52 * e + UP * 30, s, 27, 15, 9, 10, GOLD)
    w.part = "grey horse"
    for e in (-1, 1):
        b = c + g * 134 + s * 34 * e; w.plate(b + UP * 82, UP, g, (34, 42, 82), W.BLUE); w.plate(b + g * 46 + UP * 118, s, W.unit(UP + g * 0.5), (24, 22, 58), W.BLUE); w.plate(b + g * 74 + UP * 140, UP, W.unit(g - UP * 0.5), (18, 20, 42), W.BLUE)
        for x in (-30, 30):
            for v in (-1, 1):
                w.plate(b + g * x + s * 10 * v + UP * 30, s, UP, (9, 9, 58), W.BLUE)


def build(w):
    cheese(w)
    bits(w)
    crowd(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "back of a hole in the cheese", "cut side of the cheese", "rind", "cloth round the cheese", "edge of a hole in the cheese", "side of the missing wedge", "crumb", "lady in a wide skirt", "man in a tall hat", "knife held up", "bit of cheese on a knife", "carpet", "footprint of cheese", "white column", "long curtain", "beam round the ceiling", "hanging lamp with candles", "big staircase", "ladder against the cheese", "man on the ladder", "president holding his nose", "stick", "clerk with a list", "mouse in a line", "dog who cannot manage any more", "boy up a column", "wagon outside the door", "grey horse")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Oneofyoumustgetout", "cytoplasm": ("Kitchen", "clumps"), "sky": "Whichwayisit"}
FLORA = [
    {"species": "Hops", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.51},
    {"species": "GarlicScape", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Grapevine", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Musca", "element": "Time", "count": 3},
    {"species": "Bactrianus", "element": "Charge", "count": 2},
    {"species": "Rootvole", "element": "Space", "count": 4},
]
HIVES = []
