"""A court of law in the town of Autun, in about 1510, and the accused are late."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "butforthecat"
SEED = 5194
NAME = "They Would Have Come, but for the Cat"
DESCRIPTION = "The rats had eaten the barley. Nobody said that they had not. So a man went out to the barns with a paper, and read it to them, in a loud voice, and told them to be in court on the Tuesday. On the Tuesday there were no rats. The judge was going to find them guilty. But they had been given a lawyer, a young one, it was his first big case, and he stood up. He said that his clients lived in a great many different villages, and that one man shouting in one barn was not enough. So it was read out in all of the churches. They still did not come. He said that some of them were very old, and some were very small, and that it was a long way, and they were getting ready. The judge gave them more time. They did not come. Then he said this. He said that if you order somebody to come to court then you have to see that they can get there safely, or they need not. And had anybody seen what was sitting in the road. He said, will the people of this town promise, and pay for it if they are wrong, that not one of their cats will touch my clients on the way here, or on the way back. The people of the town talked about it for a bit. They could not promise. He was famous after that. The core is the cat. It has not done anything. It is only sitting here."
ORIGIN = {
    "maker": "a lawyer who took it seriously",
    "today": "if you cannot get there safely then you do not have to go",
    "needs": "a round stone court with a high bench and three judges in tall square hats, one asleep, rows of benches with all of the people of the town on them and most of them holding a cat, one long low bench at the front with a rail and small cushions on it, all empty, a young man in a black gown with his arm up and a great many papers, a clerk with a feather, a sack of barley with a hole in it as evidence, a pair of scales, small faces looking out of holes all along the bottom of the wall, a door open a very little way, and in the middle an enormous calm cat with its paws together",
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
FACE = Z


def cat(w):
    """It has not done anything. It is only sitting here."""
    def skin_(x, y, d):
        if d @ FACE > 0.2 and (x / 0.40) ** 2 + ((y + 0.34) / 0.26) ** 2 < 1:
            return W.BLUE
        if d @ FACE > 0.2 and abs(x) < 0.10 - 0.10 * (y - 0.05) and y > 0:
            return W.BLUE
        if y > 0.42 and d @ FACE > 0:
            return RUBY if min(abs(x), abs(abs(x) - 0.26)) < 0.062 else GOLD
        if abs(x) > 0.62 - 0.1 * y or d @ FACE <= 0:
            return RUBY if math.fmod(y * 3.1 + 0.5 * abs(x) + 20, 1.0) < 0.36 else GOLD
        return GOLD
    w.part = "calm face"
    coat(w, skin_, 2450, 490)
    w.part = "ear"
    for e in (-1, 1):
        for j in range(6):
            h = 78 * (1 - j / 6.4); m = max(1, round(2 * h / 40))
            for i in range(m):
                x = (i - (m - 1) / 2) * 2 * h / m; c = np.array([(285 + 8 * j) * e + x, 440.0 + 42 * j, 90.0 - 4 * j]); w.plate(c, Z, UP, (2 * h / m * 0.92, 34, 39), RUBY if m > 2 and 0 < i < m - 1 else GOLD)
    w.part = "eye nearly shut"
    for e in (-1, 1):
        for k in range(10):
            g = -1 + 2 * (k + 0.5) / 10
            p, n = spot(FACE, e * 0.34 + 0.18 * g, 0.12 + 0.080 * (1 - g * g) + 0.03 * g * e, 518); w.plate(p, n, X + UP * (-0.9 * g + 0.15 * e), (30, 28, 24), RUBY)
            if abs(g) < 0.8:
                p, n = spot(FACE, e * 0.34 + 0.18 * g, 0.075 + 0.032 * (1 - g * g) + 0.03 * g * e, 514); w.plate(p, n, X, (28 * (1 - g * g) + 8, 20, 21), JADE)
        p, n = spot(FACE, e * 0.34, 0.098, 526); w.plate(p, n, UP, (13, 18, 34), W.BLUE)
    w.part = "nose"
    for i, m in enumerate((3, 2, 1)):
        for k in range(m):
            p, n = spot(FACE, 0.058 * (k - (m - 1) / 2), -0.135 - 0.045 * i, 530); w.plate(p, n, X, (20, 30, 26), RUBY)
    w.part = "very small smile"
    for e in (-1, 1):
        for k in range(8):
            g = (k + 0.5) / 8; p, n = spot(FACE, e * 0.24 * g, -0.29 - 0.075 * math.sin(math.pi * g * 0.9) + 0.03 * g ** 3, 522); w.plate(p, n, X + UP * e * (-0.9 + 2.0 * g), (20, 26, 20), RUBY)
    w.part = "whisker"
    for e in (-1, 1):
        for k in range(4):
            p, n = spot(FACE, 0.34 * e, -0.22 - 0.055 * k, 520); v = W.unit(X * e + UP * (0.20 - 0.16 * k) + Z * 0.28); w.rod([p + v * z - UP * 0.0003 * z * z for z in np.linspace(10, 310, 7)], 8, 8, 48, JADE, normal=UP, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "paw"
    for e in (-1, 1):
        for j in range(4):
            w.ring(np.array([112.0 * e, -470.0 - 48 * j, 330.0 + 16 * j]), UP, 84 - 2 * j, 45, 22, 14, GOLD if j % 2 else RUBY)
        c = np.array([112.0 * e, FL + 40, 430.0])
        for k in range(4):
            v = np.array([(-54 + 36 * k), 0.0, 62.0 - 6 * abs(k - 1.5)]); w.plate(c + v, W.unit(Z + UP * 0.6), UP, (32, 40, 60), W.BLUE)
    w.part = "tail round its feet"
    w.rod([on_(a, FL + 44, 400 + 130 * math.sin(max(0, a - 0.2) * 0.9)) for a in np.linspace(3.1, 1.25, 18)], 74, 66, 52, lambda k, n: RUBY if k % 3 == 0 else (W.BLUE if k > n - 3 else GOLD), normal=UP)


def person(w, c, f, t, k=0.62):
    s = np.cross(UP, f)
    for j in range(3):
        w.ring(c + UP * (22 + 40 * j) * k * 1.3, UP, (56, 52, 42)[j] * k, 48 * k, 14 * k, 9, t)
    ball(w, c + UP * 200 * k, 38 * k, UP, W.BLUE, 24 * k, 12 * k); w.ring(c + UP * 232 * k, UP, 36 * k, 28 * k, 14 * k, 8, t if t != W.BLUE else RUBY)


def court(w):
    n = 36
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(12):
            y = -636 + 108 * j; R = min(1050, math.sqrt(1125 ** 2 - (abs(y) + 56) ** 2) - 12)
            if k % 6 == 2 and 6 <= j <= 9:
                continue
            w.part = "wall of the court"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.95, 14, 103), W.BLUE)
        if k % 6 == 2:
            w.part = "tall narrow window"; b = on_(a, 0, 1010); t = np.cross(UP, o)
            w.rod([b + t * 84 * e + UP * y for e, y in ((-1, 0), (-1, 130), (-1, 260), (-0.62, 380), (0, 440), (0.62, 380), (1, 260), (1, 130), (1, 0))], 24, 26, 60, GOLD, normal=o); w.rod([b + UP * y for y in np.linspace(0, 420, 7)], 13, 13, 62, GOLD, normal=o)
        if k % 2 == 0:
            w.part = "hole with a face in it"; c = on_(a, -655, 700)
            c = on_(a, FL + 30, 742); f = -o; t = np.cross(UP, f)
            for g in np.linspace(0.1, math.pi - 0.1, 7):
                w.plate(c + (t * math.cos(g) + UP * math.sin(g)) * 40, f, -t * math.sin(g) + UP * math.cos(g), (13, 26, 17), JADE)
            for e in (-1, 1):
                w.plate(c + UP * 14 + t * 10 * e + f * 4, f, UP, (8, 8, 8), GOLD)
            w.plate(c + f * 14 - UP * 2, f, UP, (9, 17, 9), RUBY)
    w.part = "step with benches"
    for j in range(3):
        for k in range(46):
            a = math.tau * k / 46
            if math.sin(a) < 0.70:
                R = 800 + 72 * j; w.plate(on_(a, -590 + 92 * j, R), UP, on_(a, 0, 1), (math.tau * R / 46 * 0.94, 14, 68), W.BLUE); w.plate(on_(a, -636 + 92 * j, R - 36), on_(a, 0, 1), UP, (math.tau * (R - 36) / 46 * 0.94, 12, 78), W.BLUE)
    w.part = "somebody with a cat"
    for j in range(3):
        for k in range(23):
            a = 0.62 - k * (math.pi + 1.24) / 22 + 0.04 * (j % 2); c = on_(a, -582 + 92 * j, 802 + 72 * j)
            if abs(a + math.pi / 2) < 0.42:
                continue
            f = -on_(a, 0, 1); person(w, c, f, (JADE, RUBY, W.BLUE)[(k + j) % 3])
            if (k + 2 * j) % 3:
                q = c + f * 46 + UP * 52; w.plate(q, f, UP, (28, 22, 40), GOLD); w.plate(q + UP * 32, f, UP, (25, 22, 21), GOLD)
                for e in (-1, 1):
                    w.plate(q + UP * 49 + np.cross(UP, f) * 8 * e, f, UP, (7, 8, 11), GOLD)
    w.part = "stone floor"
    for R in range(80, 770, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (92, 15, 79), W.BLUE)


def law(w):
    w.part = "high bench"
    for q in range(-3, 4):
        a = -math.pi / 2 + 0.115 * q; o = on_(a, 0, 1)
        for j in range(5):
            w.plate(on_(a, -610 + 96 * j, 800), o, UP, (88, 16, 91), RUBY)
        w.plate(on_(a, -160, 815), UP, o, (94, 18, 130), GOLD)
    w.part = "judge"
    for q in (-1, 0, 1):
        a = -math.pi / 2 + 0.26 * q; c = on_(a, -150, 880); f = -on_(a, 0, 1); s = np.cross(UP, f); lean = 0.5 if q == 1 else 0.0; u = W.unit(UP + s * lean)
        for j in range(4):
            w.ring(c + u * (24 + 44 * j), u, (76, 74, 66, 52)[j], 41, 19, (13, 13, 12, 10)[j], JADE)
        ball(w, c + u * 212, 42, u, GOLD, 22, 12)
        for d in (f, -f, s, -s):
            w.plate(c + u * 274 + d * 36, d, u, (68, 11, 54), JADE)
        w.plate(c + u * 306, u, f, (104, 11, 104), JADE)
        for j in range(3):
            w.plate(c + u * (178 - 30 * j) + f * (40 + 8 * j), f, u, (40 - 9 * j, 13, 28), W.BLUE)
    w.part = "bench for the rats"
    for e in (-1, 1):
        for q in range(5):
            x = (300 + 74 * q) * e; z = 700.0 - 24 * q; w.plate(np.array([x, FL + 46, z]), UP, X, (62, 13, 70), GOLD); w.plate(np.array([x, FL + 60, z]), UP, X, (36, 12, 38), RUBY); w.rod([np.array([x, FL + 3, z]), np.array([x, FL + 38, z])], 12, 12, 33, GOLD, normal=X); w.plate(np.array([x, FL + 96, z - 40]), Z, X, (12, 11, 70), GOLD); w.rod([np.array([x, FL + 52, z - 40]), np.array([x, FL + 90, z - 40])], 8, 8, 36, GOLD, normal=X)
    w.part = "young lawyer"
    p, f, u, s = man(w, np.array([-560.0, FL, 520.0]), W.unit(X * 0.6 + Z * 0.7), JADE, 1.15, GOLD, ((0.35, 1.5), (0.9, 0.2)), W.BLUE)
    w.ring(p(0, 384, 0), u, 42, 24, 15, 10, RUBY); w.plate(p(0, 402, 0), u, f, (100, 10, 100), RUBY)
    for q in range(4):
        w.plate(p(152, 262 + 9 * q, 54), W.unit(u + s * 0.1 * q), W.unit(f + s * 0.3 * (q - 1)), (52, 6, 74), W.BLUE)
    w.part = "sack of barley with a hole in it"
    c = np.array([540.0, FL, 500.0])
    for j in range(5):
        w.ring(c + UP * (24 + 40 * j), UP, (70, 82, 76, 54, 34)[j], 38, 15, (14, 15, 14, 11, 8)[j], W.BLUE)
    r = np.random.default_rng(1)
    for q in range(34):
        g = 1.9 + 1.5 * r.random(); w.plate(c + on_(g, 8 + 26 * r.random() ** 3, 90 + 90 * r.random()), W.unit(r.normal(size=3) + UP), W.unit(r.normal(size=3)), (9, 7, 19), GOLD)


def build(w):
    cat(w)
    law(w)
    court(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "calm face", "ear", "eye nearly shut", "nose", "very small smile", "whisker", "paw", "tail round its feet", "wall of the court", "tall narrow window", "hole with a face in it", "step with benches", "somebody with a cat", "stone floor", "high bench", "judge", "bench for the rats", "young lawyer", "sack of barley with a hole in it")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Hourglasses", "cytoplasm": ("Workbench", "streams"), "sky": "Upstairsatthefront"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Rootvole", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
