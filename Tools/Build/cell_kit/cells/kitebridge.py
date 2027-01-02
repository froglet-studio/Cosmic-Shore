"""The gorge below the falls at Niagara, in January 1848."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "kitebridge"
SEED = 5354
NAME = "The Bridge Began with a Boy of Fifteen"
DESCRIPTION = "They wanted to build a bridge here. The river is too fast for a boat and the cliffs are too high to throw anything across, and somebody had thought of a rocket. Then the engineer said that he would give some money to the first person who got a kite over to the other side. A boy called Homan had a very good kite, which he had made himself, and he had called it Union. He went over by the ferry a long way down and flew it from there, because of the wind. The string broke on the ice the first time, and the river was so full of ice that he could not get home, and he had to stay with some friends for eight days until he could go and mend it. The second time it came down on the other bank and they tied it to a tree. They pulled a thicker string over with that string, and then a cord with that, and a rope with that, and then a cable. A few years later there were trains on it. The core is the kite, and it knows that it went first."
ORIGIN = {
    "maker": "a boy with a good kite, for ten dollars or perhaps five",
    "today": "get something very thin across, and pull",
    "needs": "a deep gorge with a fast river full of ice, a great kite with a tail of bows, a boy leaning back on the string, a tree on the other side with the string tied round it, a string and a cord and a rope and a cable each under the last one, men hauling on the rope, an engineer with his money out, a basket with a man in it going over on the cable, a bridge with a road below and a train on top, the falls at the back, pine trees, cliffs in layers, a ferry stuck in the ice, a crowd on both sides, a rocket that nobody needed, and a bear",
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
WATER = -760.0
LAND = -190.0


def edge(z, s):
    """How far out the cliff on side s stands at this depth."""
    return 560 + 26 * math.sin(z / 90 + s) + 14 * math.sin(z / 37 + 2 * s)


def gorge(w):
    w.part = "cliff"
    for s in (-1, 1):
        for i in range(-10, 11):
            z = 74.0 * i; x = edge(z, s)
            for k in range(13):
                y = WATER + 22 + 44 * k; out = 13 * ((k * 5 + i * i) % 4) + 30 * (12 - k) / 12; p = np.array([s * (x - out), y, z])
                if np.linalg.norm(p) < 1120 and np.linalg.norm(p) > 540:
                    w.plate(p, W.unit(np.array([-s, 0.15 * ((i + k) % 3 - 1), 0.12 * math.sin(i)])), Z, (41, 26, 71), RUBY if k % 6 == 1 else GOLD if k % 6 == 4 else W.BLUE)
            for j in range(5):
                q = np.array([s * (x + 36 + 72 * j), LAND + 6 * math.sin(i + j), z])
                if np.linalg.norm(q) < 1090:
                    w.part = "snow on the bank"; w.plate(q, UP, Z, (69, 15, 70), W.BLUE); w.part = "cliff"
    r = np.random.default_rng(48); w.part = "river"
    for i in range(-7, 8):
        for j in range(-11, 12):
            p = np.array([68.0 * i, WATER + 16 * math.sin(0.8 * j + 0.5 * i), 72.0 * j])
            if np.linalg.norm(p) < 1100 and abs(p[0]) < 520:
                w.plate(p, W.unit(np.array([0.1 * math.sin(i), 1, -0.25 * math.cos(0.8 * j + 0.5 * i)])), Z, (56, 9, 66), JADE if (i + 2 * j) % 4 else W.BLUE)
    w.part = "ice in the river"
    for q in range(46):
        p = np.array([r.uniform(-430, 430), WATER + 34, r.uniform(-650, 760)])
        w.plate(p, W.unit(np.array([r.normal(0, 0.3), 1, r.normal(0, 0.3)])), W.unit(np.array([r.normal(), 0, r.normal()])), (r.uniform(34, 62), 20, r.uniform(40, 80)), W.BLUE)
    w.part = "falls"
    for i in range(-9, 10):
        a = -math.pi / 2 + 0.082 * i
        for k in range(12):
            y = WATER + 30 + 50 * k
            if (i * 5 + k * 3) % 7:
                w.plate(on_(a, y, 770 + 22 * math.cos(k * 0.5) - 3 * k), on_(a, 0.1, 1), UP, (54, 12, 47), JADE if (i + k) % 3 == 0 else W.BLUE)


def kite(w):
    f = W.unit(Z + UP * 0.10); u = W.unit(UP - f * f[1]); T, S, B = 420.0, 330.0, -400.0

    def on(x, y, h=12):
        rr = min(0.93, math.hypot(x, y) / 500); return X * x + u * y + f * (500 * math.sqrt(1 - rr * rr) + h)
    w.part = "kite"
    for i in range(-7, 8):
        for j in range(-9, 10):
            x, y = 47.0 * i, 46.0 * j; reach = S * ((T - y) / (T - 90) if y > 90 else (y - B) / (90 - B))
            if y < T and y > B and abs(x) < reach:
                q = on(x, y); w.plate(q, W.unit(q), u, (43, 7, 42), (RUBY if (x > 0) == (y > 90) else W.BLUE))
    w.part = "stick of the kite"
    for k in range(17):
        y = B + (T - B) * (k + 0.5) / 17; q = on(0, y, 24); w.plate(q, W.unit(q), u, (13, 11, 47), GOLD)
        x = -S + 2 * S * (k + 0.5) / 17; q = on(x, 90, 24); w.plate(q, W.unit(q), X, (13, 11, 37), GOLD)
    w.part = "edge of the kite"
    C = [(0, T), (S, 90), (0, B), (-S, 90)]
    for a, b in zip(C, C[1:] + C[:1]):
        for k in range(12):
            t = (k + 0.5) / 12; q = on(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 18); w.plate(q, W.unit(q), X * (b[0] - a[0]) + u * (b[1] - a[1]), (12, 10, 40), GOLD)
    w.part = "face of the kite"
    for e in (-1, 1):
        q = on(112 * e, 158, 26); w.ring(q, W.unit(q), 30, 20, 9, 11, JADE); q = on(112 * e + 6, 162, 28); w.plate(q, W.unit(q), u, (22, 9, 26), W.BLUE)
    for k in range(7):
        a = -0.9 + 0.3 * k; q = on(96 * math.sin(a), 32 - 62 * math.cos(a) + 40, 26); w.plate(q, W.unit(q), X * math.cos(a) + u * math.sin(a), (10, 8, 28), JADE)
    w.part = "tail of the kite"; P = [on(0, B, 24) + X * 100 * math.sin(0.75 * k) * min(1, k / 3) - UP * 26 * k + Z * (22 * k) * (1 if k < 9 else 0.9) for k in range(1, 13)]
    P = [p if np.linalg.norm(p) > 540 else W.unit(p) * 540 for p in P]; w.rod(P, 6, 6, 30, GOLD, normal=Z); w.part = "bow on the tail"
    for k in range(1, 12, 2):
        for e in (-1, 1):
            w.plate(P[k] + X * 20 * e + UP * 5 * e, Z, W.unit(X + UP * 0.35 * e), (24, 7, 28), (RUBY, JADE)[k // 2 % 2])


def lines(w):
    """The string, the cord, the rope and the cable, each lower and thicker, and at last the bridge."""
    y = LAND + 12; boy = np.array([690.0, y, 470.0]); g = W.unit(np.array([-0.8, 0, 0.35])); w.part = "boy with the string"; folk(w, boy, g, RUBY, 1.0, GOLD, ((0.8, 0.75), (0.8, 0.6)), W.BLUE); a = boy + g * 44 + UP * 112
    w.part = "string"; k = np.array([255.0, 95, 515]); w.rod([a, (a + k) / 2 + Z * 40 - UP * 22, k], 4, 4, 46, GOLD, normal=Z); tree = np.array([-690.0, y, 470.0]); w.rod([k, np.array([0.0, 50, 640]), np.array([-330.0, 40, 610]), tree + UP * 118], 4, 4, 46, GOLD, normal=Z)
    w.part = "tree on the other side"; w.rod([tree, tree + UP * 110, tree + UP * 215], 34, 34, 44, RUBY, normal=Z); w.ring(tree + UP * 118, UP, 24, 11, 8, 9, GOLD)
    for q in range(7):
        t = on_(0.9 * q, 0.55, 1); w.rod([tree + UP * (150 + 9 * q), tree + UP * (150 + 9 * q) + t * 46, tree + UP * (160 + 9 * q) + t * 88], 11, 9, 32, RUBY, normal=UP + 0.01 * X)
    for name, z, h, sag, th, T in (("cord", 400.0, 78.0, 90.0, 8, JADE), ("rope", 330.0, 62.0, 120.0, 14, GOLD), ("cable", 250.0, 52.0, 130.0, 24, W.BLUE)):
        w.part = name; P = []
        for q in range(21):
            t = -1 + q / 10; p = np.array([640 * t, y + h - (sag + 190) * (1 - t * t), z + 60 * (1 - t * t)])
            P.append(p if np.linalg.norm(p) > 545 else W.unit(p) * 545)
        w.rod(P, th, th, 48, T, normal=Z)
    w.part = "man in a basket"; c = np.array([330.0, y - 252, 312.0]); w.ring(c + UP * 88, Z, 18, 14, 9, 10, RUBY); w.rod([c + UP * 74, c + UP * 50, c + UP * 24], 7, 7, 24, GOLD, normal=Z)
    for q in range(10):
        t = math.tau * q / 10; w.plate(c + on_(t, 0, 31), on_(t, 0.2, 1), UP, (19, 7, 46), GOLD if q % 2 else RUBY)
    folk(w, c - UP * 16, Z, JADE, 0.62, GOLD, ((0.2, 1.0), (0.2, 0.9)), W.BLUE); w.part = "man hauling on the rope"
    for q in range(5):
        folk(w, np.array([-650.0 - 48 * q, y, 330.0 - 6 * q]), W.unit(np.array([1.0, 0, 0.1])), (JADE, W.BLUE, RUBY)[q % 3], 0.85, GOLD, ((0.9, -0.1), (0.9, -0.2)), W.BLUE)


def bridge(w):
    z = -575.0; w.part = "bridge"
    for s in (-1, 1):
        for d in (-62, 62):
            w.rod([np.array([590.0 * s, LAND, z + d]), np.array([590.0 * s, LAND + 180, z + d]), np.array([590.0 * s, LAND + 370, z + d])], 48, 44, 56, W.BLUE, normal=X)
        w.plate(np.array([590.0 * s, LAND + 386, z]), UP, Z, (66, 24, 200), W.BLUE)
    for i in range(-11, 12):
        x = 53.0 * i; w.plate(np.array([x, LAND + 6, z]), UP, X, (138, 10, 50), GOLD if i % 3 == 0 else W.BLUE); w.plate(np.array([x, LAND + 106, z]), UP, X, (138, 10, 50), RUBY)
        for d in (-68, 68):
            w.plate(np.array([x, LAND + 56, z + d]), Z, W.unit(X * (1 if i % 2 else -1) * 0.5 + UP), (8, 8, 100), JADE); c = LAND + 380 - 262 * (1 - (x / 590) ** 2); w.plate(np.array([x, c, z + d]), Z, W.unit(X + UP * 2 * 262 * x / 590 ** 2), (15, 15, 56), GOLD)
            if c - LAND > 150:
                w.plate(np.array([x, (c + LAND + 112) / 2, z + d]), Z, UP, (5, 5, c - LAND - 118), W.BLUE)
    w.part = "train on top"
    for q in range(6):
        c = np.array([470.0 - 108 * q, LAND + 150, z]); T = RUBY if q == 0 else (JADE, GOLD)[q % 2]
        if q:
            w.plate(c + UP * 4, UP, X, (62, 52, 96), T); w.plate(c + UP * 38, UP, X, (72, 9, 102), W.BLUE)
            for k in range(3):
                w.plate(c + UP * 10 + X * 28 * (k - 1) + Z * 33, Z, UP, (16, 6, 22), W.BLUE)
        else:
            for k in range(3):
                w.ring(c + X * (30 * k - 20), X, 27, 28, 9, 11, T)
            w.ring(c + UP * 48 + X * 32, UP, 12, 36, 7, 8, GOLD); w.plate(c - X * 50 + UP * 10, UP, Z, (34, 72, 62), JADE); w.part = "smoke"
            for k in range(5):
                w.ring(c + UP * (92 + 28 * k) - X * (0 + 34 * k), W.unit(UP - X * 0.6), 17 + 7 * k, 20, 14, 9, W.BLUE)
            w.part = "train on top"


def bank(w):
    y = LAND + 12; w.part = "pine tree"
    for q, (x, z) in enumerate(((700, 180), (800, 60), (690, -90), (830, -190), (720, -480), (-720, 170), (-820, 40), (-700, -110), (-840, -210), (-740, -470), (850, 300), (-880, 250))):
        b = np.array([x, y, z], float); w.plate(b + UP * 14, X, UP, (18, 18, 32), RUBY)
        for k in range(6):
            w.ring(b + UP * (40 + 27 * k), UP, (52 - 8 * k), 25, 9, 12 - k, JADE)
    w.part = "engineer with his money out"; c = np.array([-580.0, y, 540.0]); folk(w, c, W.unit(np.array([0.9, 0, 0.4])), W.BLUE, 1.0, GOLD, ((0.9, 0.3), (0.2, 0.9)), RUBY); w.plate(c + np.array([64.0, 100, 14]), UP, X, (17, 4, 38), JADE); w.plate(c + UP * 152, UP, X, (30, 34, 30), RUBY); w.part = "somebody watching"
    for q in range(8):
        s = 1 if q % 2 else -1; folk(w, np.array([s * (610.0 + 40 * (q % 3)), y, 180.0 - 52 * q]), W.unit(np.array([-s, 0, 0.2])), (GOLD, RUBY, JADE)[q % 3], 0.75, GOLD, ((0.3, 0.9 if q % 3 == 0 else -0.1), (0.2, -0.2)), W.BLUE)
    w.part = "rocket that nobody needed"; c = np.array([600.0, y, 610.0]); w.ring(c + UP * 62, UP, 15, 62, 7, 8, RUBY); w.ring(c + UP * 104, UP, 9, 24, 6, 7, GOLD); w.rod([c + X * 22, c + X * 22 + UP * 60, c + X * 22 + UP * 130], 6, 6, 40, W.BLUE, normal=Z); w.part = "bear"; c = np.array([-560.0, y, 640.0]); g = W.unit(np.array([0.7, 0, 0.6])); s = np.cross(UP, g); w.plate(c + UP * 46, UP, g, (52, 50, 84), RUBY); w.plate(c + UP * 74 + g * 56, UP, g, (38, 36, 38), RUBY); w.plate(c + UP * 66 + g * 84, UP, g, (18, 16, 24), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 98 + g * 50 + s * 15 * e, g, UP, (13, 8, 14), RUBY)
        for k in (-1, 1):
            w.plate(c + s * 17 * e + g * 28 * k + UP * 11, g, UP, (18, 18, 26), RUBY)
    w.part = "ferry stuck in the ice"; b = np.array([170.0, WATER + 62, 690.0])
    for i in range(-4, 5):
        for j in range(5):
            f = math.pi * (j + 0.5) / 5; k = math.sqrt(1 - (i / 5) ** 2); w.plate(b + np.array([36 * i, -36 * k * math.sin(f), 48 * k * math.cos(f)]), W.unit(np.array([0.06 * i, -math.sin(f), math.cos(f)])), X, (31 * k, 9, 34), W.BLUE if j % 2 else RUBY)
    w.plate(b + UP * 28 - X * 40, UP, X, (44, 42, 64), GOLD); w.ring(b + UP * 40 + X * 30, UP, 13, 58, 8, 8, RUBY); folk(w, b + np.array([88.0, -6, 0]), Z, JADE, 0.6, GOLD, ((0.3, 0.8), (0.3, 0.8)), W.BLUE)


def build(w):
    kite(w)
    lines(w)
    gorge(w)
    bridge(w)
    bank(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cliff", "snow on the bank", "river", "ice in the river", "falls", "kite", "stick of the kite", "edge of the kite", "face of the kite", "tail of the kite", "bow on the tail", "boy with the string", "string", "tree on the other side", "cord", "rope", "cable", "man in a basket", "man hauling on the rope", "bridge", "train on top", "smoke", "pine tree", "engineer with his money out", "somebody watching", "rocket that nobody needed", "bear", "ferry stuck in the ice")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Notanotherstep", "membrane": "Lethimoutabit", "cytoplasm": ("Repairs", "streams"), "sky": "Icebergs"}
FLORA = [
    {"species": "Birch", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Horsetail", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "FallFern", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.75},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Megaptera", "element": "Mass", "count": 2},
    {"species": "Anhinga", "element": "Time", "count": 2},
    {"species": "Swift", "element": "Charge", "count": 4},
    {"species": "Quetzalcoatlus", "element": "Space", "count": 2},
]
HIVES = []
