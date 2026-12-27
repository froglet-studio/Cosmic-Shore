"""A room in a palace in Paris, on one of the bad days, in about 1405."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "madeofglass"
SEED = 5247
NAME = "Please Do Not Bump into the King"
DESCRIPTION = "He was called Charles. On most days he was a perfectly good king, and quite a nice one. On the other days he was made of glass. He was not pretending. He knew it in the way that you know that you have got feet. So he had to be careful. He would not let anybody come near him, in case they knocked him, and he sat very still for hours, wrapped up in blankets. He had a tailor sew iron rods into his clothes, all the way round, so that if he did fall over then he might not break. If you had to go by, you went by on your toes. You did not sneeze. Nobody laughed at him about it. They had tried telling him, and that had not helped, and so after that they just walked round. He was not the only one, either. For about two hundred years there were people who were made of glass, all over Europe, and they were mostly clever people, who read a lot. One had a cushion tied on behind for when he sat down. Then it stopped. Nobody is made of glass now. The core is the king. He is having one of the bad days, and he would like you to go round."
ORIGIN = {
    "maker": "a worry that nobody could talk him out of",
    "today": "if he says that he will break then go round the other way",
    "needs": "a tall room with pointed windows, with cushions all over the floor from one wall to the other, a king in the middle as big as a house, and you can see right into him, with a crown on and a very careful look, and a cage of iron rods all round him, courtiers in pointed shoes, who are going past on their toes along the wall, one of them with a finger up to his lips, one who is about to sneeze and two holding his nose for him, a cat on a high shelf next to a jug, with one paw out, a tailor with a rod and a very long needle, a small dog on a cushion, a lute that nobody is allowed to play, and one crack, a little one, by his ear",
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


def king(w):
    w.part = "king made of glass"
    for j in range(15):
        th = -1.35 + 0.193 * j; m = max(5, int(26 * math.cos(th)))
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m; d = np.array([math.cos(a) * math.cos(th), math.sin(th), math.sin(a) * math.cos(th)]); L = math.tau * 496 * math.cos(th) / m
            w.plate(d * 498, d, W.unit(np.cross(UP, d)), (12, 14, L * 0.80), JADE if (j + k) % 4 else W.BLUE); w.plate(d * 498 + W.unit(np.cross(d, np.cross(UP, d))) * 48, d, W.unit(np.cross(d, np.cross(UP, d))), (12, 14, 78), JADE)
    w.part = "very careful look"
    for e in (-1, 1):
        for q, (R, t, wd) in enumerate(((92, GOLD, 22), (46, RUBY, 26))):
            p, n = spot(Z, 0.36 * e, 0.17, 520 + 6 * q); u = W.unit(UP - n * n[1]); s = np.cross(u, n)
            for i in range(20 if q == 0 else 12):
                m = 20 if q == 0 else 12; g = math.tau * i / m; o = s * math.cos(g) + u * math.sin(g) * 0.78
                tn = W.unit(-s * math.sin(g) + u * math.cos(g) * 0.78); w.plate(p + o * R, n, tn, (wd, 14, math.tau * R / m * 0.88), t)
        p, n = spot(Z, 0.36 * e + 0.03, 0.17, 530); w.plate(p, n, UP, (36, 14, 36), RUBY)
        for i in range(4):
            p, n = spot(Z, (0.20 + 0.11 * i) * e, 0.50 - 0.052 * i + 0.012 * i * i, 526); w.plate(p, n, W.unit(np.cross(UP, n) * e - UP * 0.30), (26, 18, 58), GOLD)
    for i in range(5):
        p, n = spot(Z, 0.02, 0.17 - 0.085 * i, 530 + 11 * i); w.plate(p, n, X, (42, 24, 40 + 13 * i), GOLD)
    for i in range(-3, 4):
        p, n = spot(Z, 0.085 * i, -0.46 - 0.012 * i * i, 524); w.plate(p, n, W.unit(np.cross(UP, n)), (22, 16, 43), RUBY)
    w.part = "beard"
    for i in range(-6, 7):
        for q in range(3):
            p, n = spot(Z, 0.12 * i, -0.66 - 0.16 * q + 0.004 * i * i, 520 + 8 * q); w.plate(p, n, W.unit(-UP + X * 0.1 * i), (46, 15, 84), GOLD)
    w.part = "one small crack"
    P = [spot(Z, x, y, 526)[0] for x, y in ((0.98, 0.42), (0.90, 0.30), (0.99, 0.20), (0.91, 0.07), (0.97, -0.05))]
    for a, b in zip(P, P[1:]):
        w.plate((a + b) / 2, W.unit(a + b), W.unit(b - a), (12, 14, float(np.linalg.norm(b - a)) * 0.94), RUBY)
    w.part = "crown"
    for k in range(26):
        a = math.tau * k / 26; w.plate(on_(a, 452, 366), W.unit(on_(a, 0.10, 1)), UP, (82, 22, 92), GOLD)
        if k % 2 == 0:
            w.plate(on_(a, 548, 372), on_(a, 0, 1), UP, (42, 18, 96), GOLD); w.plate(on_(a, 616, 372), on_(a, 0, 1), W.unit(UP + on_(a + 1.57, 0, 1)), (34, 20, 34), RUBY)
        else:
            w.plate(on_(a, 454, 384), on_(a, 0, 1), W.unit(UP + on_(a + 1.57, 0, 1)), (34, 14, 34), JADE if k % 4 == 1 else RUBY)


def rods(w):
    w.part = "iron rod"
    for k in range(20):
        a = math.tau * (k + 0.5) / 20
        if abs(math.sin(a) - 1) < 0.10:
            continue
        w.rod([on_(a, -560, 640), on_(a, -300, 668), on_(a, 60, 655), on_(a, 330, 575)], 19, 19, 92, W.BLUE, normal=on_(a + 1.57, 0, 1))
    for y, R in ((-420.0, 662.0), (-40.0, 676.0), (330.0, 590.0)):
        n = 44
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) > 0.80 and y > -400:
                continue
            w.plate(on_(a, y, R), on_(a, 0, 1), on_(a + 1.57, 0, 1), (17, 15, math.tau * R / n * 0.94), RUBY)


def cushion(w, c, g, k, t, t2):
    f = on_(g, 0, 1); s = np.cross(UP, f)
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(c + (f * a + s * b) * 30 * k, W.unit(UP + (f * a + s * b) * 0.24), f, (57 * k, 30 * k, 57 * k), t); w.plate(c + (f * a + s * b) * 70 * k, UP, W.unit(f * a + s * b), (11 * k, 11 * k, 20 * k), t2)


def hall(w):
    w.part = "cushion"; r = np.random.default_rng(1405)
    for q in range(64):
        g = 2.39996 * q; R = 830 * math.sqrt((q + 0.7) / 64); c = on_(g, FL + 22 + 5 * (q % 3), R); cushion(w, c, r.uniform(0, 3), 0.78, (RUBY, GOLD, JADE)[q % 3], (GOLD, RUBY, GOLD)[q % 3])
    w.part = "stone wall"; n = 34
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.76:
            continue
        win = k % 5 == 2; o = -on_(a, 0, 1); s = np.cross(UP, o)
        for j in range(12):
            y = FL + 50 + 106 * j; R = min(960, math.sqrt(1128 ** 2 - (abs(y) + 54) ** 2))
            if win and 4 <= j <= 8:
                continue
            w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.95, 14, 101), W.BLUE)
        if win:
            w.part = "pointed window"; W2 = math.tau * 950 / n
            for e in (-1, 0, 1):
                w.plate(on_(a, 20, 945) + s * W2 * 0.42 * e, o, UP, (15, 22, 470 if e else 540), GOLD)
            for e in (-1, 1):
                w.plate(on_(a, 300, 935) + s * W2 * 0.22 * e, o, W.unit(UP - s * 0.95 * e), (15, 22, 116), GOLD)
            for i in range(4):
                for e in (-1, 1):
                    w.plate(on_(a, -170 + 110 * i, 950) + s * W2 * 0.21 * e, o, W.unit(UP + s), (44, 8, 44), (RUBY, JADE, GOLD)[(i + (e > 0) + k) % 3])
            w.part = "stone wall"
    w.part = "floor"
    for R in range(60, 860, 92):
        m = max(5, int(math.tau * R / 100))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 92) % 2)) / m; w.plate(on_(a, FL - 14, R), UP, on_(a, 0, 1), (math.tau * R / m * 0.95, 14, 87), W.BLUE)


def court(w):
    def shoes(p, u, f):
        for e in (-1, 1):
            w.plate(p(44, 7, 30 * e), W.unit(u - f * 0.2), f, (22, 12, 92), GOLD)
    w.part = "courtier on his toes"
    for q, (x, z, dx, dz, t) in enumerate(((-640.0, 470.0, 0.35, 0.9, JADE), (-520.0, 640.0, 0.8, 0.6, RUBY), (620.0, 560.0, -0.5, 0.85, GOLD), (760.0, 330.0, -0.3, 0.9, RUBY))):
        p, f, u, s = man(w, np.array([x, FL + 50, z]), W.unit(np.array([dx, 0, dz])), t, 0.82, GOLD if t != GOLD else RUBY, ((0.9, 1.0), (0.9, 1.0)), (RUBY, JADE, JADE, GOLD)[q]); shoes(p, u, f); w.ring(p(0, 310, 0), u, 46, 26, 30, 11, (RUBY, GOLD, JADE, JADE)[q])
    w.part = "one with a finger up to his lips"
    p, f, u, s = man(w, np.array([130.0, FL + 40, 800.0]), W.unit(np.array([-0.1, 0, 1])), RUBY, 0.78, GOLD, ((0.5, 1.3), (0.2, 0.0)), JADE); shoes(p, u, f); w.plate(p(66, 256, 6), f, u, (12, 13, 46), GOLD)
    w.part = "one who is about to sneeze"
    c = np.array([-190.0, FL + 40, 770.0]); p, f, u, s = man(w, c, W.unit(np.array([0.2, 0, 1])), GOLD, 0.74, GOLD, ((0.2, 0.3), (0.2, 0.3)), RUBY); w.plate(p(54, 266, 0), W.unit(f + u), s, (28, 26, 22), RUBY)
    for e in (-1, 1):
        man(w, c + np.array([108.0 * e, 0, 20]), W.unit(np.array([-1.0 * e, 0, 0.1])), JADE, 0.66, GOLD, ((0.9, 1.7), (0.9, 1.5)), RUBY)
    w.part = "tailor with a very long needle"
    p, f, u, s = man(w, np.array([390.0, FL + 40, 730.0]), W.unit(np.array([-0.2, 0, -1])), JADE, 0.74, GOLD, ((0.9, 1.0), (0.9, 0.5)), GOLD); w.plate(p(110, 270, 30), s, W.unit(f + u * 0.8), (9, 9, 190), GOLD); w.plate(p(90, 180, -30), f, s, (15, 15, 230), W.BLUE)
    w.part = "cat on a high shelf"
    a = 2.72; o = -on_(a, 0, 1); s = np.cross(UP, o); c = on_(a, 60, 850); w.plate(c, UP, s, (96, 14, 270), GOLD); b = c + UP * 46 - s * 50; w.plate(b, UP, s, (44, 58, 84), RUBY); w.plate(b + s * 40 + UP * 52, UP, s, (42, 40, 42), RUBY)
    for e in (-1, 1):
        w.plate(b + s * 40 + UP * 82 + o * 13 * e, s, UP, (14, 9, 24), RUBY); w.plate(b + s * 63 + UP * 56 + o * 10 * e, s, UP, (9, 7, 11), GOLD)
    w.plate(b + s * 84 + UP * 6, UP, s, (15, 14, 68), RUBY); w.rod([b - s * 40, b - s * 92 + UP * 20, b - s * 100 + UP * 70], 12, 12, 40, RUBY, normal=o)
    w.part = "jug"; j = c + s * 98
    for y, R in ((14, 22), (36, 31), (58, 26), (78, 16)):
        w.ring(j + UP * y, UP, R, 20, 9, max(6, int(R / 3)), JADE)
    w.part = "small dog on a cushion"
    c = np.array([-20.0, FL + 60, 890.0]); w.plate(c, UP, X, (40, 34, 74), GOLD); w.plate(c + np.array([44.0, 28, 6]), UP, X, (30, 30, 36), GOLD); w.plate(c + np.array([-46.0, 22, 0]), Z, W.unit(UP - X), (9, 9, 40), GOLD)
    for e in (-1, 1):
        w.plate(c + np.array([38.0, 26, 6 + 19.0 * e]), Z, UP, (18, 7, 34), RUBY)
    w.part = "lute that nobody is allowed to play"
    a = 0.30; o = W.unit(-on_(a, 0, 1) + UP * 0.25); s = W.unit(np.cross(UP, o)); u = np.cross(o, s); c = on_(a, FL + 160, 880)
    for i in range(6):
        h = -100 + 34 * i; wd = 150 * math.sin(math.pi * (0.16 + 0.80 * (5 - i) / 6)) ; w.plate(c + u * h, o, s, (32, 42, max(30, wd)), GOLD)
    w.plate(c + u * 178, o, u, (30, 18, 180), RUBY); w.plate(c + u * 280 - o * 24, W.unit(o + u), s, (28, 13, 60), RUBY); w.ring(c - u * 26 + o * 26, o, 26, 9, 9, 10, RUBY)


def build(w):
    king(w)
    rods(w)
    court(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "king made of glass", "very careful look", "beard", "one small crack", "crown", "iron rod", "cushion", "stone wall", "pointed window", "floor", "courtier on his toes", "one with a finger up to his lips", "one who is about to sneeze", "tailor with a very long needle", "cat on a high shelf", "jug", "small dog on a cushion", "lute that nobody is allowed to play")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Carpets", "membrane": "Chandeliers", "cytoplasm": ("Coronation", "even"), "sky": "Chapel"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "SeaAngel", "element": "Mass", "count": 4},
    {"species": "Glasscud", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Comet", "element": "Space", "count": 4},
]
HIVES = []
