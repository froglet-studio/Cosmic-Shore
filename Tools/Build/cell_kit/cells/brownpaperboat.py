"""The river Thames, on a Saturday evening in 1619, a few miles after London, and it has started to rain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "brownpaperboat"
SEED = 5314
NAME = "By Half Past Three the Bottom Had Gone Soft"
DESCRIPTION = "He was a waterman and a poet, and he would do anything for a bet. He had made a boat out of brown paper. For oars he had two canes, with a dried fish tied on the end of each one with string. He asked a friend who sold wine to come with him, and the friend said yes, and nobody has ever found out why. There were thousands of people on the banks. They were not in it for half an hour before the bottom of the boat went to pulp and fell out. But he had thought about that. He had got eight bladders from a butcher and blown them up and tied them on, four down each side, and that was what they were sitting on now, up to their middles, with the paper hanging round them like a wet skirt. They rowed all Saturday night, and all Sunday, and on Monday morning they got to Queenborough, which is forty miles. The mayor gave them a very good dinner. While they were having it, the people of the town pulled what was left of the boat to pieces, and put the bits in their hats. The core is the rest of the brown paper, in a ball, with the string round it. He had bought too much."
ORIGIN = {
    "maker": "a poet and a man who sold wine",
    "today": "if the bottom has gone then sit on the bladders",
    "needs": "a great crumpled ball of brown paper tied up with string and a bow, a paper boat with pointed ends and folds in it and the wet edge hanging down, two men in tall hats sitting in it, two long canes with a flat dried fish tied to each, eight round bladders, a river with waves going all the way round, a bridge with houses on it and arches under it, a church with a square tower, crowds on both banks with their arms up, swans, a bottle and two cups, a table of dinner with a mayor at the end of it, hats with bits of paper in, a windmill, a big ship with three masts, reeds, a real fish who is looking at the dried one, rain, and a cloud",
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



FL = -560.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)


def paper(w):
    r = np.random.default_rng(1619); w.part = "crumpled brown paper"; n = 430; F = [W.unit(r.normal(size=3)) for _ in range(74)]; H = [r.random() for _ in F]
    for i in range(n * 2):
        y = 1 - 2 * (i + 0.5) / (n * 2); q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); k = max(range(74), key=lambda j: F[j] @ d); o = W.unit(F[k] * 1.0 + d * 0.35); R = (476 + 26 * H[k]) / max(0.86, o @ d) * 0.985; w.plate(d * R, o, W.unit(np.cross(o, F[(k + 1) % 74]) + 0.001 * X), (39, 8, 44), GOLD if k % 9 else W.BLUE)
    w.part = "string round the paper"
    for ax in (W.unit(np.array([1.0, 0.12, 0.10])), W.unit(np.array([0.10, 1.0, -0.25]))):
        w.ring(np.zeros(3), ax, 532, 17, 15, 62, RUBY)
    w.part = "bow in the string"; c = np.array([0.0, 100.0, 548.0])
    for e in (-1, 1):
        w.rod([c, c + np.array([70.0 * e, 60, 16]), c + np.array([150.0 * e, 58, 6]), c + np.array([146.0 * e, 6, 2]), c + np.array([66.0 * e, -4, 10]), c + np.array([12.0 * e, -4, 8])], 20, 16, 40, RUBY, normal=Z); w.rod([c + np.array([12.0 * e, -18, 4]), c + np.array([58.0 * e, -96, -4]), c + np.array([72.0 * e, -178, -34])], 20, 15, 44, RUBY, normal=Z)
    w.plate(c + Z * 14, Z, UP, (44, 30, 40), RUBY)


def boat(w):
    C = np.array([0.0, FL + 34, 655.0]); g = W.unit(np.array([1.0, 0, 0.10])); s = np.cross(UP, g); k = 0.80; B = lambda x, y, z: C + (g * x + UP * y + s * z) * k; half = lambda x: 74 * (1 - (abs(x) / 262) ** 2.2); w.part = "paper boat"
    for q in range(13):
        x = -240 + 40 * q
        for e in (-1, 1):
            h = half(x); top = 44 + 62 * (abs(x) / 250) ** 3; t = W.unit(g + s * e * (half(x + 8) - half(x - 8)) / 16); w.part = "paper boat"; w.plate(B(x, top / 2 + 6, e * h), W.unit(np.cross(t, UP)), UP, (31, 7, (top + 4) * k), GOLD)
            w.part = "fold along the edge"; w.plate(B(x, top + 14, e * h), W.unit(np.cross(t, UP)), t, (11, 14, 28), W.BLUE); w.part = "wet edge hanging down"; L = 24 + 13 * math.sin(2.7 * q + e); w.plate(B(x, 2 - L / 2, e * (h + 9)), W.unit(np.cross(t, UP) + UP * 0.3 * e), UP, (25, 5, L * k), W.BLUE)
    w.part = "bladder that is holding them up"
    for x in (-150, -52, 52, 150):
        for e in (-1, 1):
            c = B(x, 2, e * (half(x) + 42))
            for i in range(26):
                y = 1 - 2 * (i + 0.5) / 26; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); w.plate(c + d * 23, d, W.unit(np.cross(d, UP) + 0.01 * X), (15, 7, 15), RUBY)
    w.part = "man in the boat"
    for x, T in ((-82, JADE), (92, RUBY)):
        c = B(x, 8, 0); f = g; w.part = "man in the boat"; folk(w, c, f, T, 0.90, W.BLUE, ((0.9, 0.0), (0.9, 0.2)), T); w.part = "tall hat"; w.plate(c + UP * 121, UP, g, (54, 7, 54), GOLD); w.plate(c + UP * 146, UP, g, (31, 40, 31), GOLD); w.part = "cane for an oar"
        e = 1 if x < 0 else -1; a0 = B(x + 34, 84, 14 * e); a1 = B(x + 96, 16, 190 * e) if e > 0 else B(x + 70, 20, -170); w.rod([a0 - (a1 - a0) * 0.25, (a0 + a1) / 2, a1], 9, 9, 48, W.BLUE, normal=UP); w.part = "dried fish on the end"; v = W.unit(a1 - a0)
        for q in range(5):
            w.plate(a1 + v * (14 + 21 * q), W.unit(np.cross(v, g)), v, ((26, 46, 50, 38, 20)[q], 8, 20), GOLD)
        w.plate(a1 + v * 122, W.unit(np.cross(v, g)), v, (46, 7, 16), GOLD); w.part = "string on the fish"; w.ring(a1 + v * 2, v, 9, 9, 6, 7, RUBY)
    w.part = "bottle and two cups"; c = B(8, 56, 0); w.plate(c + UP * 18, Z, UP, (18, 18, 36), JADE); w.plate(c + UP * 46, Z, UP, (8, 8, 20), JADE)
    for e in (-1, 1):
        w.ring(c + g * 26 * e + UP * 8, UP, 8, 18, 5, 7, W.BLUE)


def river(w):
    w.part = "wave"
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 78.0 * i + 39 * (j % 2), 78.0 * j
            if x * x + z * z > 890 ** 2:
                continue
            y = 9 * math.sin(x / 58 + z / 95); w.plate(np.array([x, FL + y - 6, z]), W.unit(UP - X * 0.14 * math.cos(x / 58 + z / 95)), X, (70, 8, 74), JADE if (i + 2 * j) % 3 else W.BLUE)
    w.part = "bank of the river"; n = 52
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.80:
            continue
        for j in range(2):
            w.plate(on_(a, FL + 24 + 42 * j, 925 + 40 * j), W.unit(on_(a, 0.8, -1)), on_(a + 1.57, 0, 1), (58, 24, math.tau * 940 / n * 0.95), W.BLUE if (i + j) % 6 else RUBY)
    w.part = "somebody on the bank"
    for i in range(40):
        a = -0.62 + 0.052 * i if i < 20 else 2.72 + 0.052 * (i - 20)
        if 0.55 < a < 1 or -0.18 < a < 0.06:
            continue
        c = on_(a, FL + 74, 905 - 8 * (i % 2)); f = -on_(a, 0, 1); s = np.cross(UP, f); T = (RUBY, W.BLUE, JADE)[i % 3]; w.plate(c + UP * 34, f, UP, (30, 20, 62), T); w.plate(c + UP * 80, f, UP, (19, 18, 23), GOLD); w.plate(c + UP * 95, UP, s, (32, 6, 32), T)
        for e in (-1, 1):
            w.plate(c + UP * 82 + s * 26 * e, f, W.unit(UP + s * 0.35 * e), (8, 8, 44), T)
        if i % 3 == 0:
            w.part = "bit of paper in a hat"; w.plate(c + UP * 112 + s * 8, f, W.unit(UP + s * 0.4), (13, 5, 28), GOLD); w.part = "somebody on the bank"
    w.part = "rain"; r = np.random.default_rng(30)
    for i in range(110):
        d = W.unit(r.normal(size=3)); p = d * (640 + 420 * r.random())
        if p[1] > -360 and not (p[2] > 400 and abs(p[0]) < 320):
            w.plate(p, Z, W.unit(np.array([0.16, -1.0, 0])), (5, 5, 44), JADE)


def far(w):
    w.part = "bridge with houses on it"
    for i in range(9):
        a = 3.62 + 0.235 * i; c = on_(a, FL, 870); f = -on_(a, 0, 1); s = np.cross(f, UP); w.part = "bridge with houses on it"; w.plate(c + UP * 62 - s * 98, f, UP, (52, 84, 124), W.BLUE)
        for q in range(6):
            b = math.pi * (q + 0.5) / 6; w.plate(c + UP * (92 + 54 * math.sin(b)) + s * 66 * math.cos(b), f, s * -math.sin(b) + UP * math.cos(b), (22, 80, 38), W.BLUE)
        w.plate(c + UP * 176, UP, s, (88, 18, 200), RUBY); w.part = "house on the bridge"
        for x in (-1, 0, 1):
            h = 2 + (i * 2 + x) % 3
            for y in range(h):
                w.plate(c + UP * (208 + 50 * y) + s * 62 * x, f, UP, (56, 54, 47), W.BLUE if (x + y + i) % 3 else GOLD)
            for e in (-1, 1):
                w.plate(c + UP * (194 + 50 * h) + s * (62 * x + 16 * e), W.unit(UP + s * 1.1 * e), f, (42, 8, 60), RUBY)
    w.part = "church with a square tower"; a = 2.55; c = on_(a, FL + 80, 930); f = -on_(a, 0, 1); s = np.cross(f, UP)
    for y in range(6):
        for x in (-0.5, 0.5):
            w.plate(c + UP * (34 + 64 * y) + s * 62 * x, f, UP, (58, 44, 60), W.BLUE if (y, x) not in ((2, 0.5), (4, -0.5)) else GOLD)
    for x in (-54, -18, 18, 54):
        w.plate(c + UP * 398 + s * x, f, UP, (20, 40, 24), W.BLUE)
    w.part = "windmill"; a = 0.40; c = on_(a, FL + 90, 900); f = W.unit(-on_(a, 0, 1) + 0.4 * Z); s = W.unit(np.cross(f, UP))
    for q in range(5):
        w.ring(c + UP * (22 + 42 * q), UP, 50 - 6 * q, 40, 16, 12 - q, RUBY if q % 2 else W.BLUE)
    m = c + UP * 226 + f * 50
    for q in range(4):
        b = 0.4 + math.pi / 2 * q; g = s * math.cos(b) + UP * math.sin(b); t = np.cross(f, g); w.rod([m + g * 12, m + g * 140], 8, 8, 44, GOLD, normal=f)
        for k in range(3):
            w.plate(m + g * (48 + 32 * k) + t * 18, f, g, (26, 5, 28), W.BLUE)
    w.part = "big ship with three masts"; a = 5.95; c = on_(a, FL + 10, 760); g = on_(a + 1.57, 0, 1); o = on_(a, 0, 1)
    for q in range(3):
        w.plate(c + UP * (16 + 26 * q), o, g, (24, 64 + 6 * q, 190 + 22 * q), RUBY if q % 2 else GOLD)
    w.plate(c + UP * 100 + g * 92, o, g, (34, 62, 52), RUBY)
    for x, h in ((-74, 250), (0, 310), (74, 240)):
        w.rod([c + UP * 80 + g * x, c + UP * h + g * x], 10, 10, 50, RUBY, normal=o)
        for q in range(2):
            w.plate(c + UP * (h - 40 - 82 * q) + g * x, W.unit(o + UP * 0.15), g, (66, 7, 58 + 12 * q), W.BLUE)
    w.part = "cloud"
    for a, y in ((0.75, 420), (2.35, 460), (4.4, 520)):
        c = on_(a, y, 830); s = on_(a + 1.57, 0, 1)
        for q in range(5):
            w.ring(c + s * (-120 + 60 * q) + UP * 18 * (q % 2), UP, 40 + 8 * (2 - abs(q - 2)), 26, 26, 11, W.BLUE)


def close(w):
    w.part = "swan"
    for x, z, e in ((-330.0, 640.0, 1), (-450.0, 560.0, 1), (400.0, 620.0, -1)):
        c = np.array([x, FL + 14, z])
        for q in range(4):
            w.plate(c + X * e * (-32 + 21 * q) + UP * (8 + 5 * abs(q - 2)), UP, X, (50 - 8 * abs(q - 1.5), 30, 20), W.BLUE)
        for k in (-1, 1):
            w.plate(c + UP * 36 - X * e * 8 + Z * 22 * k, W.unit(Z * k + UP * 0.4), W.unit(X * -e + UP * 0.5), (34, 7, 62), W.BLUE)
        w.rod([c + X * e * 38 + UP * 20, c + X * e * 58 + UP * 54, c + X * e * 46 + UP * 92, c + X * e * 62 + UP * 112], 14, 14, 26, W.BLUE, normal=Z); w.plate(c + X * e * 84 + UP * 108, UP, X, (11, 9, 26), GOLD)
    w.part = "table of dinner"; c = np.array([-560.0, FL + 40, 640.0]); g = W.unit(np.array([0.8, 0, 0.5])); s = np.cross(UP, g)
    for q in range(-1, 2):
        w.plate(c + g * 58 * q, UP, g, (76, 9, 56), RUBY)
    w.plate(c - UP * 24, UP, g, (90, 9, 200), GOLD); w.part = "dinner"
    for q in range(3):
        w.ring(c + g * (-56 + 56 * q) + UP * 10, UP, 19, 7, 15, 10, W.BLUE); w.plate(c + g * (-56 + 56 * q) + UP * 24, UP, g, (22, 20, 30), (GOLD, JADE, GOLD)[q])
    w.part = "mayor"; folk(w, c + g * 128 - UP * 34, -g, JADE, 0.86, GOLD, ((0.8, 0.7), (0.8, 0.7)), RUBY); w.plate(c + g * 128 + UP * 88, UP, g, (58, 9, 44), GOLD)
    w.part = "reed"
    for i in range(34):
        a = (0.12 if i % 2 else 2.95) + 0.020 * (i % 17) - 0.1; b = on_(a, FL + 6, 800 + 22 * (i % 4)); h = 110 + 50 * math.sin(3.1 * i); w.rod([b, b + UP * h * 0.6, b + UP * h + X * 16 * math.sin(i)], 8, 7, 44, JADE, normal=Z)
        if i % 3 == 0:
            w.plate(b + UP * (h + 20), Z, UP, (13, 13, 36), RUBY)
    w.part = "real fish"; c = np.array([330.0, FL + 34, 800.0]); g = W.unit(np.array([-0.8, 0.55, -0.1])); u = W.unit(np.cross(Z, g))
    for q in range(6):
        w.plate(c + g * (-44 + 17 * q), Z, g, ((16, 30, 40, 44, 36, 22)[q], 22 if 0 < q < 5 else 12, 16), RUBY)
    w.plate(c - g * 64, Z, g, (46, 7, 18), RUBY); w.plate(c + g * 30 + u * 8 + Z * 13, Z, g, (9, 6, 9), GOLD)


def build(w):
    paper(w)
    boat(w)
    close(w)
    far(w)
    river(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crumpled brown paper", "string round the paper", "bow in the string", "paper boat", "fold along the edge", "wet edge hanging down", "bladder that is holding them up", "man in the boat", "tall hat", "cane for an oar", "dried fish on the end", "string on the fish", "bottle and two cups", "wave", "bank of the river", "somebody on the bank", "bit of paper in a hat", "rain", "bridge with houses on it", "house on the bridge", "church with a square tower", "windmill", "big ship with three masts", "cloud", "swan", "table of dinner", "dinner", "mayor", "reed", "real fish")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Eights", "membrane": "Mindthewetink", "cytoplasm": ("Boat", "streams"), "sky": "Ifyouwouldntmind"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Bladderwrack", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Egret", "element": "Mass", "count": 4},
    {"species": "Podiceps", "element": "Time", "count": 3},
    {"species": "Swan", "element": "Charge", "count": 4},
    {"species": "Gerris", "element": "Space", "count": 3},
]
HIVES = []
