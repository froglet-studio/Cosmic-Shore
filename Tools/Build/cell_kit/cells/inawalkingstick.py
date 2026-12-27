"""The palace in Constantinople, in about the year 552, and two monks have come in out of the rain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "inawalkingstick"
SEED = 5285
NAME = "There Was Something in the Walking Sticks"
DESCRIPTION = "Everybody wanted silk, and nobody knew what it was. Some people thought that it was combed off a tree. The people who made it knew what it was, and they had known for three thousand years, and if you told anybody they cut your head off. It came six thousand miles on a camel, and it cost the same as gold. Then two old monks came to see the emperor. They said that it was a worm. He said that he did not believe them. They said that they could get him one. So he sent them back, all the way, on foot, and it took them two years, and when they came out again the guards went through the bags. They looked in the shoes. They looked in the bread. Nobody looked at the walking sticks, because they were old men and it was a long way. The sticks were bamboo, and bamboo is hollow. There were eggs in there, packed in warm dung, no bigger than the full stop at the end of this. They were just beginning to hatch when they got there. Luckily somebody had planted a mulberry tree. The core is a cocoon. It is all one thread and there is about a mile of it. Somebody has found the end."
ORIGIN = {
    "maker": "a small white moth that cannot fly",
    "today": "if they are looking in the bags then do not use a bag",
    "needs": "one enormous cocoon wound from a single thread that goes over and over itself, with the loose end drawn off on to a wooden reel, a moth with thick feathery horns sitting on top, two giant bamboo sticks cut open down one side to show rows of tiny eggs and a worm looking out, mulberry trees with worms on the leaves, long ribbons of silk hung across under the roof in three colours, a ring of round arches on striped marble columns, an emperor on a throne with rays round the head, two old monks leaning on their sticks, a row of camels with bundles going round the edge, a guard with one arm right down in a bag, a loaf cut in half, and one shoe",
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


def cocoon(w):
    """one thread laid on in long loops from end to end, every loop turned a little on from the last"""
    w.part = "inside of the cocoon"; coat(w, lambda x, y, d: W.BLUE, 520, 452, size=(58, 10, 76)); w.part = "single thread"
    for layer, (R, T, tilt, m) in enumerate(((478, W.BLUE, 0.95, 26), (500, GOLD, 0.60, 13), (520, W.BLUE, 0.28, 13), (538, JADE, 1.15, 6))):
        for k in range(m):
            a = math.pi * k / m + 0.2 * layer; ax = W.unit(np.array([math.sin(a) * math.sin(tilt + 0.7), math.cos(tilt), math.cos(a) * math.sin(tilt + 0.7)])); s = W.unit(np.cross(ax, UP + 0.01 * X)); t = np.cross(ax, s); n = 40
            for i in range(n):
                g = math.tau * i / n; g2 = math.tau * (i + 1) / n; f = lambda q: (s * math.cos(q) + t * math.sin(q)) * R * (1 + 0.012 * math.sin(3 * q + k)); A, B = f(g), f(g2); w.plate((A + B) / 2, W.unit(A + B), W.unit(B - A), (17, 13, float(np.linalg.norm(B - A)) * 0.97), T)


def moth(w):
    w.part = "small white moth"; c = np.array([0.0, 586.0, 130.0]); f = W.unit(np.array([0.15, 0.10, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(5):
        w.ring(c - f * (28 * q - 40), f, (24, 31, 33, 27, 16)[q], 25, 22, 10, W.BLUE if q % 2 == 0 else JADE)
    ball(w, c + f * 72, 25, f, W.BLUE, 17, 11)
    for e in (-1, 1):
        w.plate(c + f * 86 + s * 19 * e + u * 6, W.unit(f + s * e), u, (15, 8, 17), RUBY)
        for i in range(4):
            v = W.unit(s * e * (1.0 - 0.10 * i) - f * (-0.34 + 0.44 * i)); w.plate(c + v * 92 - f * 5 * i + u * (10 + 3 * i), W.unit(u - s * e * 0.18), v, (50, 9, 128 - 12 * i), W.BLUE if i % 2 == 0 else JADE)
        w.part = "feathery horn"; P = [c + f * 84 + s * 14 * e + u * 20, c + f * 112 + s * 44 * e + u * 52, c + f * 116 + s * 84 * e + u * 66]; w.rod(P, 8, 8, 24, GOLD, normal=f)
        for i in range(8):
            t = i / 7; p = P[0] + (P[2] - P[0]) * t + u * 14 * math.sin(math.pi * t); w.plate(p + u * 12, f, W.unit(u + s * e * 0.3), (6, 6, 26), GOLD)
        w.part = "small white moth"


def stick(w, a, b, open_, seed):
    """a hollow bamboo cane, open along the side that looks towards open_"""
    r = np.random.default_rng(seed); d = W.unit(b - a); L = float(np.linalg.norm(b - a)); s = W.unit(open_ - d * float(open_ @ d)); t = np.cross(d, s); R = 58.0; m = 9
    for q in range(m):
        c = a + d * L * (q + 0.5) / m; w.part = "bamboo stick cut open"
        for i in range(12):
            g = math.tau * (i + 0.5) / 12; v = s * math.cos(g) + t * math.sin(g)
            if v @ s > 0.62:
                continue
            w.plate(c + v * R, v, d, (29, 11, L / m * 0.94), GOLD if q % 3 else JADE)
        if q:
            w.part = "joint in the bamboo"
            for i in range(12):
                g = math.tau * (i + 0.5) / 12; v = s * math.cos(g) + t * math.sin(g)
                if v @ s < 0.62:
                    w.plate(a + d * L * q / m + v * (R + 9), v, np.cross(d, v), (15, 11, 32), RUBY)
        w.part = "tiny egg"
        for i in range(9):
            w.plate(c + d * L / m * (i % 3 - 1) * 0.29 + t * 25 * (i // 3 - 1) - s * (24 - 7 * abs(i // 3 - 1)) , W.unit(s + 0.2 * r.normal(size=3)), d, (15, 13, 18), W.BLUE if r.random() < 0.7 else JADE)
    return d, s, t


def worm(w, c, d, u, k=1.0, T=None):
    w.part = "worm"; d = W.unit(d)
    for q in range(6):
        w.ring(c + d * 15 * k * q + u * 10 * k * math.sin(1.3 * q), d, 9 * k, 14 * k, 8 * k, 7, (T or W.BLUE) if q % 2 else JADE)
    w.plate(c + d * 92 * k, d, u, (17 * k, 17 * k, 13 * k), RUBY)


def sticks(w):
    for e in (-1, 1):
        a, b = np.array([e * 560.0, FL + 40, 520.0]), np.array([e * 690.0, 420.0, 190.0]); d, s, t = stick(w, a, b, np.array([-e * 0.55, 0.0, 1.0]), 552 + e); c = a + d * 640 + s * 52; worm(w, c, W.unit(s + t * 0.4 * e), d, 1.25)


def court(w):
    r = np.random.default_rng(6000); w.part = "marble floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 98.0 * i, 98.0 * j; rr = math.hypot(x, z)
            if rr < 870:
                w.plate(np.array([x, FL - 14, z]), UP, W.unit(X + Z) if (i + j) % 2 else Z, (68 if (i + j) % 2 else 93, 18, 68 if (i + j) % 2 else 93), W.BLUE if (i + j) % 2 == 0 or (i * j) % 3 else RUBY)
    n = 18; R = 900.0
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.72:
            continue
        w.part = "striped marble column"; p = on_(a, 0, R)
        for q in range(7):
            w.ring(p + UP * (FL + 40 + 66 * q), UP, 29, 63, 13, 9, W.BLUE if q % 2 else RUBY)
        w.plate(p + UP * (FL + 484), UP, on_(a, 0, 1), (96, 22, 96), GOLD); b = a + math.tau / n
        if math.sin(b) > 0.72:
            continue
        w.part = "round arch"; t = W.unit(on_(b, 0, R) - p); H = np.linalg.norm(on_(b, 0, R) - p) / 2; M = (p + on_(b, 0, R)) / 2 + UP * (FL + 500)
        for z in range(13):
            g = math.pi * (z + 0.5) / 13; v = UP * math.sin(g) + t * math.cos(g); w.plate(M + v * (H - 16), v, W.unit(np.cross(v, np.cross(UP, t))), (74, 26, math.pi * H / 13 * 0.9), GOLD if z % 2 else W.BLUE)
    w.part = "ribbon of silk"
    for k in range(9):
        a = math.pi + 0.42 + (math.pi - 0.84) * k / 8; b = a + (0.85 if k % 2 else -0.85); A, B = on_(a, 330, 860), on_(b, 470, 620); T = (RUBY, JADE, GOLD)[k % 3]; m = 15
        for q in range(m):
            f = lambda z: A + (B - A) * z - UP * 210 * z * (1 - z) + UP * 14 * math.sin(9 * z + k); P, Q = f(q / m), f((q + 1) / m)
            if min(np.linalg.norm(P), np.linalg.norm(Q)) < 660:
                continue
            d = W.unit(Q - P); w.plate((P + Q) / 2, W.unit(np.cross(d, np.cross(UP, d))), d, (74, 7, float(np.linalg.norm(Q - P)) * 0.98), T)


def camels(w):
    w.part = "camel with bundles"
    for i in range(9):
        a = 0.36 - 0.42 * i
        if math.sin(a) > 0.66:
            continue
        c = on_(a, FL, 770); f = on_(a - 1.5708, 0, 1); s = np.cross(UP, f); k = 0.86; w.part = "camel with bundles"
        for q in range(3):
            w.plate(c + (f * (-38 + 38 * q) + UP * 98) * k, f, UP, (48 * k, 34 * k, 50 * k), GOLD)
        for q in (-1, 1):
            w.plate(c + (f * 25 * q + UP * 136) * k, W.unit(UP), f, (28 * k, 30 * k, 26 * k), GOLD)
        w.rod([c + (f * 58 + UP * 96) * k, c + (f * 92 + UP * 92) * k, c + (f * 104 + UP * 150) * k], 19 * k, 18 * k, 30 * k, GOLD, normal=s); w.plate(c + (f * 124 + UP * 160) * k, UP, f, (20 * k, 21 * k, 46 * k), GOLD)
        for e in (-1, 1):
            for x in (-42, 42):
                w.rod([c + (f * x + s * 12 * e + UP * 72) * k, c + (f * (x + 5) + s * 12 * e) * k], 12 * k, 12 * k, 36 * k, GOLD, normal=f)
            w.plate(c + (s * 38 * e + UP * 108) * k, s, f, (48 * k, 26 * k, 66 * k), (RUBY, JADE)[i % 2])


def people(w):
    r = np.random.default_rng(11); w.part = "mulberry tree"
    for x, z in ((-330.0, 600.0), (340.0, 600.0)):
        w.rod([np.array([x, FL, z]), np.array([x + 9, FL + 80, z]), np.array([x - 6, FL + 150, z])], 22, 22, 50, RUBY, normal=Z)
        for i in range(34):
            d = W.fibonacci(34)[i]; p = np.array([x, FL + 206, z]) + d * np.array([92, 66, 80]); w.part = "mulberry leaf"; w.plate(p, W.unit(d + 0.5 * r.normal(size=3)), W.unit(r.normal(size=3)), (36, 7, 46), JADE)
        worm(w, np.array([x - 40, FL + 258, z + 70]), X, UP, 0.95); w.part = "mulberry tree"
    w.part = "wooden reel"; c = np.array([-150.0, FL + 104, 690.0])
    for e in (-1, 1):
        w.ring(c + X * 48 * e, X, 62, 10, 12, 16, GOLD); w.plate(c + X * 66 * e - UP * 50, X, UP, (18, 10, 118), RUBY)
        w.plate(c + X * 48 * e, X, UP, (12, 8, 104), GOLD)
    w.ring(c, X, 40, 82, 14, 14, W.BLUE); w.part = "loose end"; A = c + UP * 40 + Z * 4; B = np.array([-110.0, -330.0, 420.0]); w.rod([A, (A + B) / 2 - UP * 14, B], 9, 9, 40, W.BLUE, normal=X)
    w.part = "emperor on a throne"; c = np.array([170.0, FL, 700.0]); f = W.unit(np.array([-0.30, 0, 1.0])); s = np.cross(UP, f); w.plate(c + UP * 34, UP, f, (92, 30, 92), GOLD); w.plate(c - f * 44 + UP * 104, f, UP, (96, 13, 170), JADE); w.plate(c + UP * 92, f, UP, (58, 42, 80), RUBY); w.plate(c + f * 34 + UP * 46, f, UP, (62, 24, 54), RUBY); w.plate(c + UP * 154, f, UP, (32, 31, 36), W.BLUE); w.ring(c + UP * 180, UP, 17, 17, 9, 8, GOLD)
    for e in (-1, 1):
        w.plate(c + f * 18 + s * 9 * e + UP * 157, f, UP, (6, 5, 9), JADE); w.rod([c + s * 34 * e + UP * 116, c + s * 48 * e + f * 34 + UP * 74], 16, 16, 30, RUBY, normal=f)
    for i in range(9):
        g = math.pi * (i + 0.5) / 9; v = UP * math.sin(g) + s * math.cos(g); w.plate(c + UP * 158 - f * 22 + v * 52, f, v, (9, 7, 40), GOLD)
    w.part = "old monk leaning on a stick"
    for x, z, g in ((20.0, 770.0, 0.7), (-60.0, 800.0, 0.8)):
        c = np.array([x, FL, z]); f = W.unit(np.array([g, 0, 0.35])); man(w, c, f, W.BLUE, 0.7, GOLD, ((0.6, 0.0), (0.2, -0.6)), RUBY); w.plate(c + UP * 158, UP, f, (30, 13, 38), RUBY); s = np.cross(UP, f)
        w.rod([c + f * 52 - s * 22, c + f * 56 - s * 22 + UP * 170], 11, 11, 34, GOLD, normal=s); w.plate(c + f * 30 + UP * 112, f, UP, (24, 9, 50), W.BLUE)
    w.part = "guard with one arm in a bag"; c = np.array([400.0, FL, 760.0]); f = W.unit(np.array([-0.7, 0, 0.5])); man(w, c, f, JADE, 0.74, GOLD, ((0.75, -0.7), (0.3, -0.4)), RUBY); w.plate(c + UP * 168, UP, f, (44, 24, 44), RUBY); w.plate(c + UP * 190, UP, f, (12, 22, 40), RUBY); w.part = "bag"; b = c + f * 86 - np.cross(UP, f) * 24; w.ring(b + UP * 22, UP, 31, 42, 11, 10, RUBY); w.ring(b + UP * 48, UP, 24, 11, 9, 9, GOLD); w.part = "loaf cut in half"; b = c + f * 140 + UP * 13
    for e in (-1, 1):
        w.plate(b + Z * 17 * e, W.unit(UP + Z * 0.4 * e), X, (25, 22, 46), GOLD)
    w.part = "one shoe"; b = np.array([250.0, FL + 9, 800.0]); w.plate(b, UP, X, (22, 11, 52), RUBY); w.plate(b + UP * 16 + X * 14, X, UP, (22, 20, 20), RUBY)


def build(w):
    cocoon(w)
    moth(w)
    people(w)
    sticks(w)
    camels(w)
    court(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "inside of the cocoon", "single thread", "small white moth", "feathery horn", "bamboo stick cut open", "joint in the bamboo", "tiny egg", "worm", "marble floor", "striped marble column", "round arch", "ribbon of silk", "camel with bundles", "mulberry tree", "mulberry leaf", "wooden reel", "loose end", "emperor on a throne", "old monk leaning on a stick", "guard with one arm in a bag", "bag", "loaf cut in half", "one shoe")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moths", "membrane": "Plumage", "cytoplasm": ("Scriptorium", "braid"), "sky": "Cloister"}
FLORA = [
    {"species": "Bamboo", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Peacock", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [
    {"species": "Silkmoth", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Camel", "element": "Charge", "count": 4},
    {"species": "StickInsect", "element": "Space", "count": 2},
]
HIVES = []
