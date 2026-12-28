"""A field in Belgium, on the twenty-fifth of December 1914, for one day."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "christmastruce"
SEED = 5261
NAME = "Somebody Had Brought a Ball"
DESCRIPTION = "They had been told that it would be over by Christmas, and it was Christmas. On the night before, some little trees came up along the top of the other trench, with candles on, and nobody knew what they were, and somebody nearly shot one. Then there was singing. It was a tune that they had as well, with different words. So in the morning a man climbed out with his hands up, and then a man climbed out on the other side, and they met in the middle, where you do not go. They swapped buttons. They swapped jam for sausage. There was a man who had been a barber, so he did some hair. And somebody had brought a ball. Nobody knows who, and nobody knows why you would pack that. They used their hats for the goals. There were about fifty on each side and no one was in charge. People still ask who won. The core is the ball. It was very muddy and it weighed about as much as a dog. It is the only thing that went over that field that day, and everybody ran towards it."
ORIGIN = {
    "maker": "whoever it was that had packed a ball",
    "today": "if somebody sings then find out if you know the tune",
    "needs": "two long trenches with walls of sandbags, one on each side, with a row of little fir trees along the top and candles on every tree, a muddy field between them with round holes in it full of ice, barbed wire on posts with a scarf hung on it to dry, hats on the ground for a goal, soldiers from both sides all running at the same thing, two who are shaking hands, one who is giving another one a haircut, one with a mouth organ sitting on a box, tins of jam, spades stuck in the ground, one star, and in the middle an old brown leather ball with laces",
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


def football(w):
    w.part = "leather ball"; seam = "stitches"
    M = np.array([W.unit(np.array([0.95, 0.20, 0.17])), W.unit(np.array([-0.2, 0.97, -0.12])), [0, 0, 0]]); M[1] = W.unit(M[1] - M[0] * float(M[0] @ M[1])); M[2] = np.cross(M[0], M[1])
    for d in W.fibonacci(1500):
        q = M @ d; k = int(np.argmax(np.abs(q))); a = q[(k + 1) % 3] / abs(q[k]); b = q[(k + 2) % 3] / abs(q[k]); g = math.atan(a) / (math.pi / 4) * 1.5; h = abs(math.atan(b) / (math.pi / 4)); near = min(abs(g - 0.5), abs(g + 0.5), abs(abs(g) - 1.5)); edge = near < 0.10 or h > 0.90; ax = M[(k + 2) % 3]; t = W.unit(ax - d * float(ax @ d)); bulge = 0 if edge else 16 * min(1, near * 3.2)
        w.part = seam if edge else "leather ball"; w.plate(d * (488 + bulge), d, t, (43, 17, 56), RUBY if edge else GOLD if g > -0.5 and g < 0.5 or h < 9 else W.BLUE)
    w.part = "laces"; f = M[2]; f = f if f[2] > 0 else -f; a = M[0]; b = M[1]
    for i in range(7):
        c = W.unit(f + b * (0.085 * (i - 3))); w.plate(c * 530, c, W.unit(a + b * (0.18 if i % 2 else -0.18)), (22, 20, 150), JADE)
        for e in (-1, 1):
            q = W.unit(f + b * (0.085 * (i - 3)) + a * 0.165 * e); w.plate(q * 516, q, b, (20, 22, 20), W.BLUE)
    for e in (-1, 1):
        c = W.unit(f + b * 0.33) * 540; w.rod([c, c + (a * 50 * e - b * -26) , c + (a * 96 * e - b * 34)], 13, 13, 28, JADE, normal=f)


def tree(w, c, k, i):
    w.part = "fir tree"
    for q in range(4):
        R = (50 - 11 * q) * k; y = (34 + 36 * q) * k
        for g in range(4):
            a = g * 1.5708 + 0.785 * (q % 2); o = on_(a, 0, 1); w.plate(c + UP * y + o * R * 0.62, W.unit(UP * 0.7 + o * 0.8), o, (R * 0.95, 9, R * 0.78), JADE)
    w.rod([c, c + UP * 30 * k], 12 * k, 12 * k, 32, W.BLUE, normal=Z); w.part = "candle"
    for q in range(5):
        a = 2.4 * q + i; R = (52 - 9 * q) * k; p = c + UP * (40 + 31 * q) * k + on_(a, 0, R); w.plate(p, on_(a, 0, 1), UP, (9, 9, 19 * k), GOLD); w.plate(p + UP * 17 * k, on_(a, 0, 1), UP, (12 * k, 10, 14 * k), RUBY)


def trench(w, e):
    n = 21; ang = lambda i: (0 if e > 0 else math.pi) + e * (-1.02 + 1.86 * i / (n - 1)) * -1; coat_ = JADE if e > 0 else RUBY
    for i in range(n):
        a = ang(i); o = -on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); L = 1.86 / (n - 1) * 900
        for j in range(8):
            w.part = "sandbag"; R = 880 + 13 * j + (6 if (i + j) % 2 else 0); c = on_(a, FL + 24 + 50 * j, R) + s * (L * 0.5 if j % 2 else 0)
            w.plate(c, W.unit(o + UP * (0.18 if (i + j) % 2 else -0.05)), s, (47, 40, L * 0.95), W.BLUE if (i * 5 + j * 3) % 7 else GOLD)
        top = on_(a, FL + 424, 905)
        if i % 3 == 0:
            tree(w, top, 1.9, i)
        elif i % 3 == 1:
            w.part = "soldier looking over the top"; man(w, top + UP * -50 - o * 24, o, coat_, 0.70, GOLD, ((0.5, 0.6), (0.4, 0.8)), W.BLUE)
        else:
            w.part = "spade"; w.rod([top - UP * 14, top + UP * 104], 11, 11, 44, GOLD, normal=o); w.plate(top + UP * 128, o, UP, (44, 9, 56), RUBY)
        if i % 3 == 0:
            w.part = "duckboard"
            for q in range(3):
                w.plate(on_(a, FL + 10, 838 - 26 * q) , UP, s, (17, 12, L * 1.3), GOLD)


def field(w):
    r = np.random.default_rng(1914); H = [(-330.0, 700.0, 88.0), (390.0, 640.0, 104.0), (-500.0, 300.0, 92.0), (520.0, 180.0, 90.0), (0.0, -640.0, 120.0), (-420.0, -380.0, 100.0), (450.0, -420.0, 95.0)]; w.part = "mud"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 103.0 * i, 103.0 * j + 50 * (i % 2)
            if x * x + z * z > 860 ** 2 or any(math.hypot(x - a, z - b) < c + 24 for a, b, c in H):
                continue
            w.plate(np.array([x, FL - 8 + r.uniform(-9, 5), z]), W.unit(np.array([r.uniform(-0.13, 0.13), 1, r.uniform(-0.13, 0.13)])), Z, (99, 20, 99), W.BLUE if r.random() < 0.82 else RUBY)
    w.part = "hole full of ice"
    for a, b, c in H:
        for q in range(13):
            g = math.tau * q / 13; w.plate(np.array([a, FL + 4, b]) + on_(g, 0, c), W.unit(UP + on_(g, 0, 0.6)), on_(g + 1.5708, 0, 1), (38, 17, math.tau * c / 13 * 0.94), GOLD if q % 4 == 0 else W.BLUE)
        for q in range(5):
            w.plate(np.array([a, FL - 26, b]) + on_(q * 1.2566, 0, c * 0.44), UP, on_(q * 1.2566, 0, 1), (c * 0.62, 9, c * 0.72), JADE)
    w.part = "barbed wire"
    for e in (-1, 1):
        P = [on_((0 if e > 0 else math.pi) - e * (-0.75 + 0.30 * i), FL + 4, 720) for i in range(6)]
        for i, p in enumerate(P):
            for k in (-1, 1):
                w.rod([p + X * 26 * k, p - X * 26 * k + UP * 78], 11, 11, 42, GOLD, normal=Z)
            if i < 5:
                q = P[i + 1]; m = 9
                for t in range(m):
                    f = (t + 0.5) / m; v = W.unit(q - p); c = p * (1 - f) + q * f + UP * (52 + 13 * math.sin(6.28 * f * 2)); w.plate(c, UP, W.unit(v + UP * 0.5 * math.cos(6.28 * f * 2)), (8, 8, np.linalg.norm(q - p) / m), RUBY)
                    if t % 2:
                        w.plate(c, v, W.unit(UP + np.cross(v, UP)), (7, 7, 26), RUBY)
        w.part = "scarf hung up to dry"; p = (P[4] + P[5]) / 2; v = W.unit(P[5] - P[4])
        for k in range(5):
            w.plate(p + UP * (46 - 18 * k * 0) + v * 0 - UP * (18 * k - 12), np.cross(UP, v), v, (17, 9, 34), JADE if k % 2 else GOLD)
        w.part = "barbed wire"


def match(w):
    w.part = "soldier running after the ball"
    for i, (x, z, a) in enumerate(((-190, 640, 5.3), (-60, 760, 4.6), (110, 690, 4.4), (230, 800, 4.1), (-250, 830, 5.0), (30, 880, 4.7), (-560, 560, 5.6), (560, 480, 3.9), (-620, 60, 0.0), (640, -60, 3.1))):
        T = JADE if i % 2 else RUBY; man(w, np.array([float(x), FL + 8, float(z)]), W.unit(on_(a, 0, 1)), T, 0.60, GOLD, ((0.4, 0.7), (0.7, 0.1)) if i % 3 else ((0.1, 1.0), (0.2, 0.9)), W.BLUE if i % 4 else GOLD)
    w.part = "two who are shaking hands"
    for e, T in ((-1, RUBY), (1, JADE)):
        man(w, np.array([-430.0 + 62 * e, FL + 8, 470.0]), -X * e, T, 0.66, GOLD, ((0.6, 0.0), (0.0, -0.8)), W.BLUE)
    w.plate(np.array([-430.0, FL + 88, 484.0]), Z, X, (17, 15, 30), GOLD)
    w.part = "haircut"; c = np.array([430.0, FL + 8, 800.0]); c = np.array([350.0, FL + 8, 470.0]); w.plate(c + UP * 26, UP, X, (52, 46, 52), GOLD); man(w, c + UP * 20 , Z, RUBY, 0.54, GOLD, ((0.2, -0.6), (0.2, -0.6)), W.BLUE); man(w, c - Z * 0 + X * 72, W.unit(-X + 0.2 * Z), JADE, 0.68, GOLD, ((0.8, 0.35), (0.7, 0.30)), W.BLUE)
    w.part = "hats for a goal"
    for x in (-130.0, 130.0):
        c = np.array([x, FL + 14, 560.0]); w.ring(c, UP, 27, 20, 13, 10, JADE if x > 0 else RUBY); w.plate(c + UP * 13, UP, X, (46, 10, 46), JADE if x > 0 else RUBY); w.plate(c + Z * 38, UP, X, (22, 8, 42), GOLD)
    w.part = "tins of jam"; r = np.random.default_rng(8)
    for i in range(9):
        w.ring(np.array([-290.0 + 34 * (i % 4), FL + 18 + 34 * (i // 4), 560.0]), UP, 13, 28, 8, 8, RUBY if i % 2 else GOLD)
    w.part = "star"; c = np.array([-420.0, 720.0, -330.0]); o = W.unit(-c)
    for q in range(8):
        g = q * math.pi / 4; u = W.unit(UP - o * o[1]); s = np.cross(u, o); a = u * math.cos(g) + s * math.sin(g); L = 130 if q % 2 == 0 else 62; w.plate(c + a * (22 + L / 2), o, a, (22 if q % 2 == 0 else 15, 13, L), GOLD)


def build(w):
    football(w)
    match(w)
    trench(w, 1)
    trench(w, -1)
    field(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "leather ball", "stitches", "laces", "fir tree", "candle", "sandbag", "soldier looking over the top", "spade", "duckboard", "mud", "hole full of ice", "barbed wire", "scarf hung up to dry", "soldier running after the ball", "two who are shaking hands", "haircut", "hats for a goal", "tins of jam", "star")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Heisnothim", "cytoplasm": ("Yuletide", "even"), "sky": "Allinone"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Mistletoe", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Siskin", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Rootvole", "element": "Space", "count": 4},
]
HIVES = []
