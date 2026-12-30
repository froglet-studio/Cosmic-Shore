"""The top of the highest mountain in Britain, in May 2006, and fifteen people have come up to tidy it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "pianoonthemountain"
SEED = 5337
NAME = "There Was a Biscuit Wrapper Under It"
DESCRIPTION = "They were moving a heap of stones. Somebody put a hand in and felt something flat, and it was a piano. Well, it is four and a half thousand feet up, and there is no road. They took off a few more stones, and it was still a piano. There was a biscuit wrapper under it, and on the wrapper it said to eat them before December 1986, so it had been there for about twenty years. It was in the newspapers. Then a man in Dundee rang up. He said that yes, that was them, they were in the removal business, and there were twenty three of them, and they had carried it up for a hospital. They had thought that if you can get a piano down the stairs of a tenement then you can get it up a mountain. They had played some tunes on the top. It had been a lovely day, and nobody had thought about the way down. So they had put it somewhere safe. The core is the heap of stones, with the front of the piano showing. It is a bit out of tune."
ORIGIN = {
    "maker": "twenty three men from a removal company",
    "today": "it is always worth looking under the stones",
    "needs": "a round cairn of big stones with an upright piano coming out of the front of it, with its keys and strings and candle holders and pedals, the wrapper of some biscuits, people in woolly hats taking stones off, one of them playing it with one finger, a dog who is listening, a wheelbarrow, removal men in caps having a sit down with a flask, a telephone box that is ringing a long way down, the walls of an old weather station, a pillar to say that this is the top, a map that is blowing away, a sheep, an eagle, patches of snow, and the tops of a great many other mountains sticking out of the cloud",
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
def stone(w, c, d, k, T, r):
    s, u = W.tangent_pair(W.unit(d + 0.16 * r.normal(size=3))); w.plate(c, W.unit(d + 0.12 * r.normal(size=3)), s, (k * r.uniform(0.85, 1.1), k * r.uniform(0.34, 0.5), k * r.uniform(1.0, 1.3)), T)


def cairn(w):
    r = np.random.default_rng(56); w.part = "stone of the cairn"; n = 430
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); p = d * 482
        if d[2] > 0 and abs(p[0]) < 300 and -345 < p[1] < 235:
            continue
        stone(w, d * (482 + 26 * r.random()), d, 72, W.BLUE if i % 9 else JADE, r)
    for e in (-1, 1):
        for q in range(64):
            y = -400 + 640 * ((q + 0.5) / 64); out = 330 + (170 - 0.24 * (y + 400)) * ((q * 0.618) % 1); z = 330 + 230 * ((q * 0.414) % 1); p = np.array([out * e, y, z])
            if np.linalg.norm(p) > 520:
                stone(w, p, W.unit(p + UP * 90), 86, W.BLUE if q % 7 else JADE, r)
    w.part = "stone on top of the piano"
    for x, y, z, k in ((-170, 262, 560, 74), (-80, 276, 540, 92), (20, 268, 566, 70), (120, 280, 540, 88), (200, 262, 556, 66), (-30, 334, 500, 80), (80, 340, 490, 74), (-120, 330, 470, 84), (170, 336, 470, 80), (10, 398, 440, 84), (90, 404, 410, 76), (-70, 396, 410, 80), (20, 452, 380, 78)):
        stone(w, np.array([x, y, z], float), UP, k, W.BLUE, r)


def piano(w):
    w.part = "wood of the piano"
    for e in (-1, 1):
        for q in range(6):
            w.plate(np.array([276.0 * e, -290 + 96 * q, 500.0]), X * e, UP, (150, 26, 92), GOLD)
        w.plate(np.array([276.0 * e, -62, 640.0]), X * e, Z, (44, 28, 140), GOLD); w.plate(np.array([262.0 * e, -208, 676.0]), Z, UP, (34, 34, 250), GOLD)
    for q in range(6):
        x = -225.0 + 90 * q; w.plate(np.array([x, 226, 520.0]), UP, X, (150, 24, 86), GOLD); w.plate(np.array([x, -92, 632.0]), UP, X, (166, 22, 86), GOLD); w.plate(np.array([x, -324, 520.0]), UP, X, (120, 24, 86), GOLD)
        for j in range(2):
            w.plate(np.array([x, -260 + 92 * j, 520.0]), Z, X, (86, 16, 84), GOLD if (q + j) % 2 else RUBY)
    w.part = "white key"
    for q in range(26):
        x = -243.0 + 19.4 * q
        if q in (4, 11, 20):
            continue
        dip = 12 if q in (14,) else 0; w.plate(np.array([x, -68 - dip, 642.0]), UP, Z, (16, 15, 118), W.BLUE)
    w.part = "black key"
    for q in range(25):
        if q % 7 not in (2, 6):
            w.plate(np.array([-233.0 + 19.4 * q, -50, 612.0]), UP, Z, (11, 16, 66), RUBY)
    w.part = "string of the piano"
    for q in range(23):
        x = -231.0 + 21 * q; w.rod([np.array([x, 200.0, 518]), np.array([x + 16, 80.0, 518]), np.array([x + 34 - q, -24.0, 518])], 6, 6, 70, JADE if q % 2 else W.BLUE, normal=Z)
    w.part = "iron frame of the piano"
    for (x0, y0), (x1, y1) in (((-246, 196), (246, 150)), ((-246, -12), (246, -36)), ((-120, 190), (-60, -20)), ((90, 170), (140, -26))):
        w.rod([np.array([x0, y0, 500.0]), np.array([(x0 + x1) / 2, (y0 + y1) / 2, 500.0]), np.array([x1, y1, 500.0])], 22, 15, 60, RUBY, normal=Z)
    w.part = "hammer"
    for q in range(16):
        x = -210.0 + 28 * q; w.plate(np.array([x, 30 + 5 * math.sin(q), 552.0]), Z, X, (22, 26, 13), W.BLUE); w.plate(np.array([x, 0, 552.0]), Z, UP, (6, 6, 40), GOLD)
    w.part = "candle holder"
    for e in (-1, 1):
        c = np.array([264.0 * e, 70.0, 640.0]); w.rod([c - Z * 50, c - Z * 20 - UP * 16, c], 9, 9, 30, RUBY, normal=UP); w.ring(c + UP * 4, UP, 24, 9, 11, 11, RUBY); w.plate(c + UP * 38, Z, UP, (15, 15, 58), W.BLUE)
    w.part = "pedal"
    for e in (-1, 1):
        w.plate(np.array([32.0 * e, -330, 616.0]), W.unit(UP + Z * 0.2), Z, (24, 9, 74), JADE)


def mountain(w):
    r = np.random.default_rng(57)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 78.0 * i + 39 * (j % 2), 78.0 * j; R = math.hypot(x, z)
            if R > 850:
                continue
            snow = math.sin(x / 130 + 2) + math.sin(z / 110 - x / 260) > 1.05; w.part = "patch of snow" if snow else "rock of the top"; d = W.unit(UP + (0.04 if snow else 0.16) * r.normal(size=3)); w.plate(np.array([x, FL - 16 + (12 if snow else 14 * r.random()), z]), d, W.unit(np.cross(d, on_(6.28 * r.random(), 0, 1))), (76, 18, 76) if snow else (62, 26, 70), W.BLUE if snow or r.random() < 0.8 else JADE)
    w.part = "top of another mountain"
    for q in range(11):
        a = 2.36 + 0.44 * q; h = 430 + 120 * (q % 3); b = on_(a, FL - 60, 990)
        if math.sin(a) > 0.7:
            continue
        s = on_(a + 1.57, 0, 1); o = on_(a, 0, 1)
        for y in range(5):
            m = 5 - y
            for i in range(m):
                p = b + UP * (30 + h / 5 * y) + s * 66 * (i - (m - 1) / 2) - o * 13 * y
                if np.linalg.norm(p) < 1120:
                    w.plate(p, W.unit(o * -1 + UP * 0.4), W.unit(UP + s * 0.4 * (i - (m - 1) / 2)), (70, 22, h / 5 + 12), W.BLUE if y > 2 else RUBY if (i + q) % 2 else JADE)
    w.part = "cloud"
    for q in range(70):
        a = 2.399963 * q; R = 900 + 90 * ((q * 0.618) % 1)
        if math.sin(a) > 0.80:
            continue
        w.ring(on_(a, FL + 16 + 34 * ((q * 0.37) % 1), R), UP, 40 + 14 * (q % 3), 20, 24, 9, W.BLUE)
    w.part = "wall of the old weather station"
    for a0 in (2.52,):
        c = on_(a0, FL, 760); f = W.unit(np.array([0.8, 0, 0.6])); s = np.cross(UP, f)
        for y in range(5):
            for i in range(-3, 4):
                if (y > 1 and i == 0) or y > 4 - abs(i - 1):
                    continue
                w.plate(c + s * 46 * i + UP * (18 + 34 * y), f, s, (31, 34, 43), W.BLUE if (i + y) % 4 else JADE); w.plate(c + f * 130 + s * 0 + UP * (18 + 34 * y) + s * 46 * i, f, s, (31, 34, 43), W.BLUE) if y < 2 else None
    w.part = "pillar to say that this is the top"; b = on_(0.52, FL, 780)
    for y in range(5):
        w.plate(b + UP * (22 + 42 * y), Z, UP, (72 - 8 * y, 72 - 8 * y, 39), W.BLUE)
    w.ring(b + UP * 216, UP, 20, 10, 9, 10, GOLD)


def everybody(w):
    r = np.random.default_rng(58); w.part = "somebody in a woolly hat"
    for x, z, T, a, arms in ((-330.0, 700.0, JADE, -1.0, ((0.8, 0.7), (0.8, 0.7))), (330.0, 640.0, RUBY, -2.0, ((1.0, 0.9), (1.0, 0.9))), (-440.0, 560.0, GOLD, -0.4, ((0.7, 0.2), (0.7, 0.2)))):
        c = np.array([x, FL + 6, z]); f = W.unit(np.array([math.cos(a), 0, math.sin(a)])); folk(w, c, f, T, 1.25, GOLD, arms, W.BLUE); w.ring(c + UP * 178, UP, 27, 25, 11, 10, (RUBY, GOLD, JADE)[int(abs(x)) % 3]); w.plate(c + UP * 200, UP, X, (17, 17, 17), W.BLUE); w.plate(c + UP * 108 - f * 46, f, UP, (52, 38, 72), RUBY if T != RUBY else GOLD); stone(w, c + f * 74 + UP * 112, UP, 44, W.BLUE, r)
    w.part = "somebody playing it with one finger"; c = np.array([90.0, FL + 6, 740.0]); folk(w, c, -Z, JADE, 1.5, GOLD, ((1.3, 0.5), (0.2, -1.2)), RUBY); w.ring(c + UP * 212, UP, 32, 28, 12, 11, RUBY); w.plate(c + UP * 238, UP, X, (20, 20, 20), W.BLUE)
    w.part = "dog who is listening"; c = np.array([-70.0, FL + 6, 740.0]); f = W.unit(np.array([0.2, 0, -1.0])); s = np.cross(UP, f); w.plate(c + UP * 34, W.unit(f + UP * 0.6), W.unit(UP - f * 0.3), (38, 36, 66), RUBY); w.plate(c + UP * 82 + f * 12, UP, f, (36, 32, 38), W.BLUE); w.plate(c + UP * 76 + f * 40, UP, f, (17, 15, 25), RUBY); w.rod([c - f * 26 + UP * 9, c - f * 60 + UP * 14, c - f * 76 + UP * 38], 11, 11, 30, W.BLUE, normal=s)
    for e in (-1, 1):
        w.plate(c + s * 22 * e + UP * 92, s, UP, (15, 7, 34), RUBY)
    w.part = "wheelbarrow"; c = np.array([-250.0, FL + 6, 820.0]); f = W.unit(np.array([-0.6, 0, -0.8])); s = np.cross(UP, f); w.plate(c + UP * 42, UP, f, (70, 9, 100), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 62 + s * 42 * e, W.unit(s * e - UP * 0.4), f, (32, 8, 100), JADE); w.rod([c - f * 50 + s * 30 * e + UP * 46, c - f * 120 + s * 30 * e + UP * 62], 8, 8, 44, GOLD, normal=UP); w.plate(c - f * 40 + s * 28 * e + UP * 18, s, UP, (8, 8, 34), GOLD)
    w.ring(c + f * 70 + UP * 24, s, 23, 13, 12, 11, RUBY)
    for q in range(4):
        stone(w, c + UP * (62 + 15 * (q % 2)) + f * (-26 + 18 * q), UP, 36, W.BLUE, r)
    w.part = "wrapper of some biscuits"; c = np.array([20.0, FL + 26, 850.0]); w.plate(c, W.unit(UP + Z * 0.5), X, (44, 7, 112), RUBY); w.plate(c + UP * 7 + Z * 3, W.unit(UP + Z * 0.5), X, (17, 7, 84), GOLD)
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + X * 66 * e + Z * (-14 + 14 * q) - UP * (-14 + 14 * q) * 0.5, W.unit(UP + Z * 0.5), W.unit(X * e + Z * (q - 1) * 0.5), (11, 6, 20), W.BLUE)
    w.part = "removal man having a sit down"
    for q in range(4):
        c = np.array([345.0 + 72 * (q % 2) + 24 * q, FL + 6, 800.0 - 62 * q]); f = W.unit(np.array([-0.7, 0, 0.5])); s = np.cross(UP, f); stone(w, c + UP * 14, UP, 60, W.BLUE, r); b = c + UP * 30; T = GOLD if q % 2 else RUBY; w.plate(b + UP * 40, f, UP, (52, 34, 66), T)
        for e in (-1, 1):
            w.plate(b + f * 34 + s * 15 * e + UP * 10, UP, f, (20, 20, 56), W.BLUE); w.plate(b + f * 60 + s * 15 * e - UP * 14, f, UP, (18, 18, 36), W.BLUE); w.plate(b + f * 26 + s * 32 * e + UP * 44, UP, f, (14, 14, 48), T)
        for i in range(16):
            y = 1 - 2 * (i + 0.5) / 16; v = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([v * math.cos(t), y, v * math.sin(t)]); w.plate(b + UP * 92 + d * 17, d, W.unit(np.cross(d, UP) + 0.01 * X), (15, 7, 15), GOLD)
        w.plate(b + UP * 114 + f * 7, W.unit(UP - f * 0.1), f, (42, 10, 54), JADE); w.ring(b + f * 54 + UP * 54, UP, 9, 17, 6, 7, W.BLUE)
    w.part = "flask"; c = np.array([330.0, FL + 6, 860.0]); w.ring(c + UP * 30, UP, 15, 52, 8, 9, JADE); w.ring(c + UP * 64, UP, 11, 14, 8, 8, GOLD)
    w.part = "telephone box that is ringing"; b = on_(5.35, FL, 850)
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(b + X * 34 * e + Z * 34 * g + UP * 82, Z, UP, (12, 12, 160), RUBY)
    w.plate(b + UP * 172, UP, X, (86, 18, 86), RUBY); w.plate(b + UP * 90, Z, UP, (26, 14, 40), GOLD)
    w.part = "map that is blowing away"; c = np.array([-560.0, -250.0, 620.0])
    for q in range(5):
        e = 1 if q % 2 else -1; w.plate(c + X * 30 * q + UP * 9 * q, W.unit(Z + X * 0.5 * e), UP, (33, 5, 96), W.BLUE if q % 2 else GOLD)
    w.part = "sheep"; c = np.array([-560.0, FL + 6, 380.0])
    for i in range(30):
        y = 1 - 2 * (i + 0.5) / 30; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.plate(c + UP * 66 + d * np.array([54, 38, 38]), d, W.unit(np.cross(d, UP) + 0.01 * X), (24, 14, 24), W.BLUE)
    w.plate(c + UP * 84 + X * 66, X, UP, (26, 30, 42), RUBY)
    for x in (-30, 30):
        for e in (-1, 1):
            w.plate(c + X * x + Z * 18 * e + UP * 16, Z, UP, (10, 10, 32), RUBY)
    w.part = "eagle"; c = np.array([560.0, 390.0, 540.0]); w.plate(c, UP, Z, (36, 30, 120), GOLD); w.plate(c + Z * 76, UP, Z, (24, 22, 30), W.BLUE); w.plate(c - Z * 82, UP, Z, (56, 7, 46), RUBY)
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + X * e * (42 + 44 * q) + UP * (9 * q) - Z * 5 * q, W.unit(UP - X * 0.25 * e), Z, (42, 9, 82 - 9 * q), GOLD if q < 3 else RUBY)


def build(w):
    cairn(w)
    piano(w)
    everybody(w)
    mountain(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stone of the cairn", "stone on top of the piano", "wood of the piano", "white key", "black key", "string of the piano", "iron frame of the piano", "hammer", "candle holder", "pedal", "rock of the top", "patch of snow", "top of another mountain", "cloud", "wall of the old weather station", "pillar to say that this is the top", "somebody in a woolly hat", "somebody playing it with one finger", "dog who is listening", "wheelbarrow", "wrapper of some biscuits", "removal man having a sit down", "flask", "telephone box that is ringing", "map that is blowing away", "sheep", "eagle")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Secretbase", "cytoplasm": ("Airlift", "streams"), "sky": "Notoverinthestalls"}
FLORA = [
    {"species": "Thistle", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "CottonGrass", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.65},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.43},
]
FAUNA = [
    {"species": "Megaloceros", "element": "Mass", "count": 3},
    {"species": "Upupa", "element": "Time", "count": 3},
    {"species": "Saiga", "element": "Charge", "count": 2},
    {"species": "Drongo", "element": "Space", "count": 3},
]
HIVES = []
