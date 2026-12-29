"""The top of a tower in Padua, on a cold night in January 1610, with somebody pointing."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "wouldnotlook"
SEED = 5171
NAME = "They Said That They Would Rather Not Look"
DESCRIPTION = "He taught sums. He had heard about a toy that somebody was selling in Holland, a tube with some glass in it, and he had made a better one, and he put it out of the window. He looked at the moon, and it was not smooth. It had mountains on it, with the sun just catching the tops. He looked at the milk, all the way across the sky, and it was stars. Then he looked at Jupiter. There were three little stars next to it, in a row. The next night they were on the other side. He thought, that is funny. Then there were two. Then there were four. He drew it every night, on the back of a letter. They were going round it. They were not going round us at all, they had never even heard of us. So he ran and got everybody. There were some professors, and he said, look, just put your eye there. One of them said that he did not need to look, because it could not be so. One of them said that it would give him a headache. Later on that one died, and Galileo said that he hoped he had seen them on his way past. In the end they told him that he had to say he was wrong, and he was an old man, and he said it. They all went on going round. The core is Jupiter. It is quite big. It has got more than ninety of them now, and nobody has asked it anything."
ORIGIN = {
    "maker": "a teacher of sums, and a toy from Holland",
    "today": "if you do not want to know then keep your eyes shut",
    "needs": "the round top of a stone tower at night, with battlements and a brass globe of rings, a long tube on a stand covered in red leather with gold patterns, a teacher with a beard and his arm flung out, professors in long gowns and ruffs and square hats, all of them turning away, one with his hands over his eyes and one looking at his shoes, a table with a candle and lenses and drawings of dots in rows, books, an owl, the roofs of a town, and in the middle an enormous planet with stripes and a red spot, and four moons of different colours going round it on thin rings",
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



FL = -640.0


def jupiter(w):
    """Nobody has asked it anything."""
    w.part = "stripe"
    rows = 26; B = (W.BLUE, W.BLUE, JADE, W.BLUE, GOLD, GOLD, W.BLUE, JADE, GOLD, GOLD, RUBY, W.BLUE, W.BLUE, W.BLUE, GOLD, RUBY, GOLD, GOLD, W.BLUE, JADE, GOLD, W.BLUE, W.BLUE, JADE, W.BLUE, W.BLUE)
    p0 = spot(FACE, 0.36, -0.30, 1)[0]
    for i in range(rows):
        la = -1.48 + 2.96 * (i + 0.5) / rows; m = max(6, int(math.tau * 494 * math.cos(la) / 60))
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m; d = at(la + 0.020 * math.sin(9 * a + i), a); e = d - W.unit(p0)
            if (float(e @ np.cross(UP, W.unit(p0))) / 0.27) ** 2 + (e[1] / 0.155) ** 2 < 1:
                continue
            w.plate(d * (490 + 5 * math.sin(i * 2.1)), d, np.cross(UP, d) + UP * 0.12 * math.cos(9 * a + i), (54, 15, math.tau * 494 * math.cos(la) / m * 0.94), B[i])
    w.part = "red spot"
    n = W.unit(p0); s = W.unit(np.cross(UP, n)); u = np.cross(n, s)
    for q, (k_, t) in enumerate(((1.0, W.BLUE), (0.74, RUBY), (0.46, RUBY), (0.18, GOLD))):
        m = max(4, int(26 * k_))
        for k in range(m):
            f = lambda g: W.unit(n + s * 0.25 * k_ * math.cos(g) + u * 0.14 * k_ * math.sin(g)) * (504 + 5 * q); g = math.tau * k / m; a, b = f(g), f(g + math.tau / m); w.plate((a + b) / 2, W.unit(a + b), b - a, (32, 16, 0.93 * float(np.linalg.norm(b - a))), t)
    w.part = "way round"
    ax = W.unit(UP + Z * 0.42 + X * 0.10); s, v = W.tangent_pair(ax)
    for R, g, t, r_ in ((590, 0.35, GOLD, 34), (668, 2.45, JADE, 30), (752, 4.4 - 3.6, W.BLUE, 44), (846, 3.55, RUBY, 40)):
        m = int(math.tau * R / 62)
        for k in range(m):
            b = math.tau * k / m; w.plate((s * math.cos(b) + v * math.sin(b)) * R, ax, -s * math.sin(b) + v * math.cos(b), (8, 8, 50), JADE if k % 2 else GOLD)
        w.part = "moon"; f_ = W.unit(Z * 1.0 + X * (1.0 if g < 1 else -1.0) * 0.9); c = W.unit(f_ - ax * float(f_ @ ax)) if R > 700 else (s * math.cos(g) + v * math.sin(g)); c = W.unit(c - ax * float(c @ ax)) * R; ball(w, c, r_ * 1.35, UP, t, r_ * 0.72, 13); w.part = "way round"


def tower(w):
    n = 40
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        for j in range(5):
            y = FL - 40 + 82 * j; R = min(960, math.sqrt(1100 ** 2 - (abs(y) + 42) ** 2) - 14)
            if math.sin(a) > 0.74 or (j == 4 and k % 4 < 2):
                continue
            w.part = "battlement" if j == 4 else "stone"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.95, 34, 78), W.BLUE)
            if j == 4:
                w.plate(on_(a, y + 52, R), UP, on_(a + math.pi / 2, 0, 1), (56, 18, math.tau * R / n * 0.95), GOLD)
    w.part = "roof of the town"
    r = np.random.default_rng(3)
    for k in range(34):
        a = math.pi / 2 + 0.95 + (math.tau - 1.9) * k / 33; h = -190 + 90 * r.random() + (150 if k % 9 == 4 else 0); c = on_(a, h, 1010 - 20); o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        if float(np.linalg.norm(c)) > 1080:
            continue
        w.plate(c, o, UP, (104, 20, 130), W.BLUE)
        for e in (-1, 1):
            w.plate(c + UP * 88 + t * 28 * e, o, UP - t * e, (17, 18, 82), RUBY)
        w.plate(c - o * 14 + UP * 14, o, UP, (17, 9, 26), GOLD)
        if k % 9 == 4:
            w.rod([c + UP * 110, c + UP * 190], 13, 13, 40, GOLD, normal=o)
    w.part = "floor"
    for R in range(80, 900, 86):
        m = int(math.tau * R / 100)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 86) % 2)) / m; w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (94, 15, 81), W.BLUE)
    w.part = "star that nobody had seen"
    for q in range(190):
        t = r.random(); a = -0.5 - 2.2 * t + 0.0; la = 0.42 + 0.62 * math.sin(math.pi * t) + 0.16 * r.normal(); d = at(la, a)
        if d[1] > 0.12 and d @ Z < 0.7:
            k = 9 + 13 * r.random() ** 2; v1, v2 = W.tangent_pair(d); w.plate(d * 1110, d, v1, (k, 7, k * 3), (GOLD, W.BLUE, JADE)[q % 3])


def people(w):
    w.part = "telescope"
    a, b = np.array([-520.0, FL + 230, 560.0]), np.array([-290.0, FL + 430, 420.0]); d = W.unit(b - a); L = float(np.linalg.norm(b - a))
    for q in range(8):
        w.ring(a + d * L * (q + 0.5) / 8, d, 30 + 2 * q, L / 8 * 0.92, 13, 10, GOLD if q in (0, 3, 7) else RUBY)
    c = (a + b) / 2 - UP * 44
    for k in range(3):
        g = math.tau * k / 3; w.rod([c, np.array([c[0], FL + 6, c[2]]) + on_(g, 0, 90)], 17, 17, 52, GOLD, normal=on_(g + 1.5, 0, 1))
    w.part = "teacher of sums"
    p, f, u, s = man(w, np.array([-650.0, FL, 400.0]), W.unit(X * 0.9 + Z * 0.3), JADE, 1.3, GOLD, ((0.95, 0.9), (0.4, 0.9)), W.BLUE)
    for j in range(3):
        w.plate(p(44, 262 - 24 * j, 0), f, s, (23, 15, 50 - 12 * j), RUBY)
    w.part = "professor who would rather not"
    for x, z, fx, fz, t, k, hands in ((480, 540, 0.9, 0.6, RUBY, 1.35, ((0.75, 1.05), (0.75, 1.05))), (650, 260, 0.9, -0.2, GOLD, 1.25, ((0.4, -0.8), (0.4, -0.8))), (690, -80, 0.8, 0.6, RUBY, 1.2, ((0.75, 1.05), (0.75, 1.05)))):
        c = np.array([float(x), FL, float(z)]); f = W.unit(X * fx + Z * fz); s = np.cross(UP, f); w.part = "professor who would rather not"
        for j in range(5):
            w.ring(c + UP * (22 + 44 * j) * k, UP, (88, 80, 72, 62, 50)[j] * k, 41 * k, 18, (14, 13, 12, 11, 10)[j], t)
        w.ring(c + UP * 238 * k, UP, 52 * k, 17, 30, 12, W.BLUE); h = c + UP * 290 * k; ball(w, h, 40 * k, UP, GOLD if t != GOLD else JADE, 22, 12)
        w.ring(h + UP * 44 * k, UP, 30 * k, 22, 16, 9, W.BLUE); w.plate(h + UP * 62 * k, UP, f, (100 * k, 11, 100 * k), JADE)
        for e, (reach, lift) in zip((-1, 1), hands):
            w.rod([c + UP * 212 * k + s * 58 * k * e, c + UP * (180 + 60 * (lift > 0)) * k + s * 72 * k * e + f * 46 * k * reach, c + UP * (212 + 76 * lift) * k + s * (24 if lift > 0 else 60) * k * e + f * 64 * k * reach], 24 * k, 24 * k, 40 * k, t, normal=UP)
    w.part = "table with drawings of dots"
    c = np.array([190.0, FL + 120, 740.0]); w.plate(c, UP, X, (130, 15, 230), GOLD)
    for a_ in (-1, 1):
        for b_ in (-1, 1):
            w.rod([c + X * 96 * a_ + Z * 48 * b_ - UP * 12, c + X * 96 * a_ + Z * 48 * b_ - UP * 114], 17, 17, 48, GOLD, normal=X)
    for row in range(3):
        w.plate(c + UP * 12 + Z * (-38 + 38 * row) - X * 30, UP, X, (32, 7, 130), W.BLUE); w.ring(c + UP * 19 + Z * (-38 + 38 * row) - X * 30, UP, 9, 7, 7, 7, RUBY)
        for q in range(4):
            w.plate(c + UP * 19 + Z * (-38 + 38 * row) + X * (-30 + (-52, -26, 24, 50)[(q + row) % 4] * (1 if (q * row) % 3 else 0.8)), UP, X, (6, 7, 6), JADE)
    w.rod([c + X * 80 + UP * 10, c + X * 80 + UP * 74], 17, 17, 30, W.BLUE, normal=Z); w.plate(c + X * 80 + UP * 96, Z, UP, (12, 12, 26), RUBY)
    w.part = "globe of rings"
    c = np.array([-130.0, FL + 110, 760.0])
    for ax, t in ((UP, GOLD), (X, GOLD), (W.unit(UP + X), JADE), (W.unit(Z + UP * 0.4), RUBY)):
        w.ring(c, ax, 74 if t == GOLD else 60, 12, 9, 17, t)
    ball(w, c, 20, UP, RUBY, 14, 10); w.rod([c - UP * 84, c - UP * 108], 30, 30, 24, GOLD, normal=X)
    w.part = "owl"
    c = on_(2.72, FL + 340, 905); w.rod([c, c + UP * 62], 50, 46, 30, GOLD, normal=on_(2.72, 0, 1)); f = W.unit(-c * np.array([1, 0, 1]) + Z * 600)
    for e in (-1, 1):
        w.ring(c + UP * 62 + f * 30 + np.cross(UP, f) * 14 * e, f, 11, 9, 8, 7, JADE)


def build(w):
    jupiter(w)
    people(w)
    tower(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stripe", "red spot", "way round", "moon", "battlement", "stone", "roof of the town", "floor", "star that nobody had seen", "telescope", "teacher of sums", "professor who would rather not", "table with drawings of dots", "globe of rings", "owl")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stargazers", "membrane": "Houseofcards", "cytoplasm": ("Vespers", "rays"), "sky": "Giantrise"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Firefly", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
