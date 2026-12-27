"""The top of a rock in the middle of Rome, on a very dark night, about three hundred and ninety years before nought."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "geeseheardthem"
SEED = 5330
NAME = "The Dogs Did Not Say Anything"
DESCRIPTION = "The Gauls had got the whole of the city except for this one rock, and everybody who was left was on it. There was hardly any food. There were some geese, but they belonged to a goddess, so nobody had eaten them, although it had been talked about. In the middle of the night the Gauls began to come up the cliff. They did it very well. They went one at a time, and handed up their swords, and nobody heard them, not the guards, who were asleep, and not the dogs, who were awake. Then the first of them put his hand on the top of the wall, and he trod on a goose. You have never heard anything like it. A man called Marcus Manlius came out in his night things with a shield, and pushed, and the first one went down on to the second one, and so on. After that the geese were kept for ever at the public expense. Once a year one of them was carried through the streets on a cushion of purple and gold, and the dogs had to watch. The core is the goose."
ORIGIN = {
    "maker": "a goddess who kept geese",
    "today": "if nobody is to know then do not tread on a goose",
    "needs": "the head of a very large goose seen from the side, with its beak open and a wreath on, a long neck with every feather on end, geese all along the wall with their wings out, a cliff with a ladder of Gauls climbing up it, big moustaches and winged hats, a man in his night shirt with a shield, a wall with a gate, guards asleep on their spears, dogs who are looking somewhere else, a temple with a row of columns and a goddess in it, a goose on a purple cushion carried on poles, a cook who has put his knife away, torches, camp fires a long way down, feathers in the air, and a thin moon",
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


def goose_head(w):
    r = np.random.default_rng(46); w.part = "feathers of the head"; n = 860
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); back = W.unit(np.array([0.0, 0.25, -1.0])); u = W.unit(back - d * (back @ d) + 0.12 * r.normal(size=3)); w.plate(d * (483 + 5 * r.random()), W.unit(d - 0.22 * u), W.unit(u + 0.22 * d), (31, 10, 52), W.BLUE)
    w.part = "beak"; F = W.unit(np.array([0.88, 0.0, 0.48])); L = W.unit(np.cross(UP, F))
    for up in (1, -1):
        g = W.unit(F + UP * (0.16 if up > 0 else -0.46)); n = W.unit(np.cross(g, L)) * up; n = n if n[1] * up > 0 else -n; b = F * 474 + UP * (34 if up > 0 else -92); h = 1.0 if up > 0 else 0.62
        for q in range(8):
            k = 1 - 0.095 * q; c = b + g * (30 + 58 * q); w.part = "beak"; w.plate(c + n * 122 * k * h, n, g, (96 * k, 17, 55), GOLD)
            for e in (-1, 1):
                w.plate(c + n * 60 * k * h + L * 76 * k * e, W.unit(L * e + n * 0.3), g, (118 * k * h, 15, 55), GOLD)
            w.part = "tooth of the beak"
            for e in (-1, 1):
                w.plate(c - n * 14 + L * 74 * k * e, L * e, n, (15, 9, 20), W.BLUE)
    w.part = "nostril"
    for e in (-1, 1):
        w.plate(F * 640 + UP * 128 + L * 80 * e, W.unit(L * e + UP * 0.3), F, (20, 13, 56), RUBY)
    w.part = "tongue"; g = W.unit(F - UP * 0.13)
    for q in range(7):
        w.plate(F * 480 - UP * 30 + g * (30 + 50 * q), W.unit(np.cross(g, L)), g, (92 - 8 * q, 19, 47), RUBY)
    w.part = "cross eye"
    for d in (np.array([0.16, 0.40, 0.90]), np.array([0.80, 0.40, -0.44])):
        d = W.unit(d); p = d * 512; w.ring(p, d, 78, 30, 16, 24, GOLD); u = W.unit(UP - d * d[1]); v = W.unit(F - d * (F @ d) - u * (F @ u)); w.plate(p, d, u, (70, 16, 70), RUBY); w.plate(d * 524 + u * 14 + v * 14, d, u, (22, 16, 22), W.BLUE); w.plate(d * 552 + u * 104, d, W.unit(v - u * 0.5), (30, 36, 200), JADE)
    w.part = "wreath"
    for q in range(30):
        a = math.tau * (q + 0.5) / 30; h = W.unit(np.array([-0.46, 0.88, 0.0])); u, v = W.tangent_pair(h); o = u * math.cos(a) + v * math.sin(a); g = -u * math.sin(a) + v * math.cos(a); b = h * 300 + o * 446
        for e in (-1, 1):
            w.plate(b + h * 26 * e, W.unit(o + h * 0.5 * e), W.unit(g + h * 0.7 * e), (26, 9, 62), JADE)
    w.part = "neck"
    for y in range(7):
        t = y / 6; c = np.array([-150.0 - 120 * t + 60 * t * t, -395.0 - 180 * t, 250.0 + 40 * t])
        for q in range(13):
            a = math.tau * q / 13; o = on_(a, 0, 1); p = c + o * (150 + 30 * t)
            if np.linalg.norm(p) > 500 and p[1] > FL + 6:
                w.plate(p, W.unit(o - UP * 0.3), W.unit(UP + o * 0.4), (62, 11, 52), W.BLUE if (q + y) % 3 else JADE)


def goose(w, c, f, k=1.0, wings=True):
    s = np.cross(UP, f); w.part = "goose on the wall"
    for q in range(5):
        h = (30, 50, 58, 46, 22)[q] * k; w.ring(c + UP * (46 + 3 * q) * k + f * (40 - 21 * q) * k, f, h * 0.5, 20 * k, 9 * k, 8, W.BLUE)
    w.rod([c + f * 44 * k + UP * 52 * k, c + f * 62 * k + UP * 84 * k, c + f * 58 * k + UP * 120 * k, c + f * 70 * k + UP * 138 * k], 16 * k, 16 * k, 34 * k, W.BLUE, normal=s); w.plate(c + f * 78 * k + UP * 146 * k, UP, f, (20 * k, 22 * k, 30 * k), W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * 106 * k + UP * (147 + 7 * e) * k, UP, W.unit(f + UP * 0.35 * e), (14 * k, 6 * k, 30 * k), GOLD); w.plate(c + s * 11 * e * k + UP * 12 * k, f, UP, (7 * k, 7 * k, 25 * k), GOLD); w.plate(c + s * 11 * e * k + f * 10 * k + UP * 2 * k, UP, f, (16 * k, 4 * k, 24 * k), GOLD)
        if wings:
            for q in range(4):
                w.plate(c + s * (32 + 26 * q) * e * k + UP * (74 + 17 * q) * k - f * 6 * q * k, W.unit(f + UP * 0.4), W.unit(UP + s * (0.9 - 0.2 * q) * e), (24 * k, 6 * k, (66 + 8 * q) * k), W.BLUE if q % 2 else JADE)


def gaul(w, c, f, T, k=1.0, arms=((0.6, 1.2), (0.6, 0.8))):
    s = np.cross(UP, f); w.part = "Gaul on the cliff"; folk(w, c, f, T, k, GOLD, arms, W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 113 * k + f * 27 * k + s * 13 * e * k, f, W.unit(s * e - UP * 0.8), (9 * k, 9 * k, 34 * k), GOLD if T != GOLD else RUBY); w.plate(c + UP * 162 * k + s * 24 * e * k, f, W.unit(UP + s * 0.35 * e), (17 * k, 6 * k, 44 * k), JADE if T != JADE else W.BLUE)
    w.ring(c + UP * 146 * k, UP, 21 * k, 20 * k, 11 * k, 8, RUBY if T != RUBY else JADE)


def rock(w):
    r = np.random.default_rng(47)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i + 40 * (j % 2), 80.0 * j
            if x * x + z * z < 860 ** 2 and not (z > 600 and x < -130):
                w.part = "top of the rock"; w.plate(np.array([x, FL - 16 + 8 * r.random(), z]), W.unit(UP + 0.07 * r.normal(size=3)), W.unit(Z + 0.2 * r.normal() * X), (76, 16, 76), W.BLUE if (2 * i + j) % 4 else JADE)
    w.part = "cliff"
    for i in range(16):
        x = -150 - 44 * i; z = 604 - 6 * i + 14 * (i % 2)
        for y in range(4):
            p = np.array([x, FL - 40 - 60 * y, z + 8 * y])
            if np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(Z + 0.2 * r.normal(size=3)), UP, (43, 30, 58), W.BLUE if (i + y) % 5 else RUBY)
    w.part = "wall on the rock"; n = 40
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.52:
            continue
        for y in range(3):
            w.plate(on_(a + 0.5 * (y % 2) * math.tau / n, FL + 26 + 52 * y, 940), on_(a, 0, 1), on_(a + 1.57, 0, 1), (49, 32, math.tau * 940 / n * 0.95), W.BLUE if (i + y) % 6 else JADE)
        if i % 2:
            w.part = "tooth of the wall"; w.plate(on_(a, FL + 176, 940), on_(a, 0, 1), UP, (62, 32, 40), W.BLUE); w.part = "wall on the rock"


def everybody(w):
    for q, (a, R, k) in enumerate(((0.62, 700, 1.1), (0.34, 800, 1.2), (0.10, 760, 1.1), (2.70, 760, 1.2), (2.98, 700, 1.1), (3.24, 780, 1.2), (5.9, 760, 1.1), (4.2, 780, 1.1), (5.1, 780, 1.2), (0.95, 760, 0.9))):
        goose(w, on_(a, FL + 2, R), W.unit(np.array([0.2 - 0.9 * math.cos(a), 0, 1.0])), k, q % 3 != 2)
    for q in range(5):
        x, y, z = -238.0 - 62 * q, FL - 34 - 78 * q, 690.0 - 4 * q
        gaul(w, np.array([x, max(y, FL - 330), z]), -Z, (RUBY, JADE, GOLD, RUBY, JADE)[q], 0.95)
    gaul(w, np.array([-150.0, FL + 6, 660.0]), W.unit(np.array([0.8, 0, -0.5])), RUBY, 1.1, ((0.8, 1.5), (-0.6, 1.4)))
    w.part = "man in his night shirt with a shield"; c = np.array([-20.0, FL + 2, 640.0]); f = W.unit(np.array([-1.0, 0, 0.15])); s = np.cross(UP, f); folk(w, c, f, W.BLUE, 1.25, GOLD, ((0.9, 0.2), (0.5, 0.6)), GOLD); w.ring(c + UP * 38, UP, 34, 70, 9, 11, W.BLUE); w.plate(c + UP * 178 - f * 22, W.unit(UP - f * 0.5), W.unit(-f + UP * 0.3), (32, 26, 62), RUBY)
    p = c + f * 74 + UP * 92; w.ring(p, f, 58, 17, 17, 18, RUBY); w.ring(p, f, 30, 20, 17, 11, GOLD); w.plate(p + f * 6, f, UP, (24, 20, 24), RUBY)
    w.part = "guard asleep on his spear"
    for x, z in ((150.0, 700.0), (330.0, 640.0)):
        c = np.array([x, FL + 2, z]); f = W.unit(np.array([-0.2, 0, 1.0])); folk(w, c, f, JADE, 1.05, GOLD, ((0.4, 0.2), (0.4, 0.2)), W.BLUE); w.plate(c + f * 40 + UP * 100, f, UP, (9, 9, 200), GOLD); w.plate(c + f * 40 + UP * 214, f, UP, (22, 7, 34), W.BLUE); w.ring(c + UP * 140, UP, 21, 24, 11, 8, RUBY)
        for q in range(4):
            w.plate(c + UP * 168 + f * (26 - 17 * q), np.cross(UP, f), UP, (15, 8, 36), RUBY)
        for q in range(3):
            w.plate(c + X * (30 + 16 * q) + UP * (190 + 24 * q), Z, X, (6, 5, 17 + 3 * q), W.BLUE); w.plate(c + X * (30 + 16 * q) + UP * (190 + 24 * q - 14), Z, X, (6, 5, 17 + 3 * q), W.BLUE)
    w.part = "dog looking somewhere else"
    for x, z, a in ((40.0, 800.0, 0.7), (180.0, 830.0, 0.2), (-70.0, 790.0, 1.2)):
        c = np.array([x, FL + 2, z]); f = on_(a, 0, 1); s = np.cross(UP, f); w.plate(c + UP * 34, W.unit(UP + f * 0.7), W.unit(f - UP * 0.7), (30, 30, 62), RUBY); w.plate(c + UP * 72 + f * 22, UP, f, (30, 28, 34), RUBY); w.plate(c + UP * 66 + f * 48, UP, f, (17, 16, 22), GOLD)
        for e in (-1, 1):
            w.plate(c + UP * 70 + f * 14 + s * 19 * e, s, UP, (15, 6, 28), W.BLUE); w.plate(c + f * 24 + s * 10 * e + UP * 17, f, UP, (10, 10, 34), RUBY)
        w.rod([c - f * 32 + UP * 8, c - f * 58 + UP * 7, c - f * 70 + s * 18 + UP * 7], 9, 9, 26, RUBY, normal=UP)
    w.part = "temple"; C = on_(2.50, FL, 770); f = W.unit(np.array([0.62, 0, 0.5])); s = np.cross(f, UP)
    for q in range(3):
        w.plate(C + UP * (9 + 17 * q) + f * (40 - 16 * q), UP, s, (150 - 32 * q, 16, 330 - 24 * q), W.BLUE)
    for q in range(6):
        for y in range(4):
            w.ring(C + f * 46 + s * (-125 + 50 * q) + UP * (74 + 42 * y), UP, 13, 40, 10, 7, W.BLUE)
    w.plate(C + f * 40 + UP * 250, UP, s, (64, 24, 320), GOLD)
    for q in range(4):
        w.plate(C + f * 40 + UP * (274 + 22 * q), f, s, (21, 40, 280 - 76 * q), W.BLUE)
    for e in (-1, 1):
        w.plate(C + f * 40 + s * 84 * e + UP * 318, W.unit(UP + s * 0.6 * e), W.unit(s * e - UP * 0.6), (76, 11, 206), RUBY)
    w.part = "goddess"; folk(w, C - f * 10 + UP * 46, f, JADE, 1.2, GOLD, ((0.4, 0.8), (0.3, -0.5)), JADE); w.ring(C - f * 10 + UP * 208, UP, 24, 22, 8, 9, GOLD)
    w.part = "goose on a purple cushion"; c = np.array([420.0, FL + 2, 780.0]); f = W.unit(np.array([-1.0, 0, 0.2])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([c + f * 130 + s * 34 * e + UP * 86, c - f * 60 + s * 34 * e + UP * 86], 11, 11, 62, GOLD, normal=UP)
    w.plate(c + f * 20 + UP * 100, UP, f, (84, 20, 100), RUBY); goose(w, c + f * 14 + UP * 112, f, 0.7, False); folk(w, c + f * 118, f, W.BLUE, 0.8, GOLD, ((0.2, -0.6), (0.2, -0.6)), RUBY)
    w.part = "cook who has put his knife away"; c = np.array([240.0, FL + 2, 530.0]); f = W.unit(np.array([-0.3, 0, 1.0])); folk(w, c, f, GOLD, 1.1, GOLD, ((-0.4, -0.7), (-0.4, -0.7)), W.BLUE); w.plate(c + f * 26 + UP * 50, f, UP, (44, 5, 66), W.BLUE); w.plate(c - f * 34 + UP * 60, W.unit(X), UP, (16, 5, 52), JADE)
    w.part = "torch"
    for a, R in ((0.80, 640), (2.32, 640), (0.22, 900), (3.0, 880), (5.4, 880), (4.6, 880)):
        c = on_(a, FL, R); w.plate(c + UP * 78, Z, UP, (13, 13, 156), RUBY); w.ring(c + UP * 160, UP, 15, 20, 8, 8, RUBY)
        for q in range(3):
            w.plate(c + UP * (184 + 24 * q) + on_(2.1 * q, 0, 4), on_(2.1 * q, 0, 1), UP, (24 - 7 * q, 18 - 5 * q, 30), GOLD)
    w.part = "camp fire a long way down"
    for x, y, z in ((-420, -850, 560), (-560, -800, 480), (-300, -880, 620), (-660, -760, 330)):
        c = np.array([float(x), float(y), float(z)])
        for q in range(5):
            w.plate(c + on_(1.26 * q, 9, 10), W.unit(on_(1.26 * q, 0.4, 1)), UP, (10, 6, 26), GOLD)
    w.part = "feather in the air"; r = np.random.default_rng(23)
    for q in range(48):
        a = r.uniform(0, math.tau); y = r.uniform(-420, 760); R = r.uniform(620, 860)
        if math.sin(a) > 0.66 and abs(y) < 460:
            continue
        g = W.unit(r.normal(size=3)); u, v = W.tangent_pair(g); w.plate(on_(a, y, R), g, u, (13, 4, 40), W.BLUE); w.plate(on_(a, y, R) - u * 27, g, u, (5, 4, 13), W.BLUE)
    w.part = "thin moon"; c = on_(0.62, 560, 780); o = W.unit(-c); s = W.unit(np.cross(UP, o)); u = np.cross(o, s)
    for q in range(11):
        t = -1.25 + 0.25 * q; w.plate(c + (s * math.cos(t) + u * math.sin(t)) * 84, o, -s * math.sin(t) + u * math.cos(t), (30 * math.cos(t * 1.15) + 7, 10, 22), GOLD)


def build(w):
    goose_head(w)
    everybody(w)
    rock(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "feathers of the head", "beak", "tongue", "nostril", "tooth of the beak", "cross eye", "wreath", "neck", "goose on the wall", "Gaul on the cliff", "top of the rock", "cliff", "wall on the rock", "tooth of the wall", "man in his night shirt with a shield", "guard asleep on his spear", "dog looking somewhere else", "temple", "goddess", "goose on a purple cushion", "cook who has put his knife away", "torch", "camp fire a long way down", "feather in the air", "thin moon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Swings", "membrane": "Chariots", "cytoplasm": ("Nightwatch", "clumps"), "sky": "Galleries"}
FLORA = [
    {"species": "Papyrus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.55},
    {"species": "Artichoke", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Gallus", "element": "Time", "count": 3},
    {"species": "Vipera", "element": "Charge", "count": 2},
    {"species": "Wolf", "element": "Space", "count": 4},
]
HIVES = []
