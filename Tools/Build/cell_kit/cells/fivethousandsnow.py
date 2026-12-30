"""A woodshed in Vermont in 1885, with the door open, because it has to be colder in than out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "fivethousandsnow"
SEED = 5260
NAME = "He Took Five Thousand of Them and They Were All of Snow"
DESCRIPTION = "There was a farmer who liked snow. All the other farmers had snow as well and none of them liked it. He had a microscope from his mother and a very big camera from his father, who thought that it was a waste of a camera, and when it snowed he stood outside with a black board and waited. Then he had to be quick. He looked at what was on the board, and moved the best one with a feather, and he held his breath, because if you breathe on it then it is a drop of water, and it had been the only one. He did it for forty-six years. He took five thousand of them and there were never two the same. He was the first person who had checked. He showed them to the people next door. They said that they could see snow for nothing. The core is one that he has just caught. It has got about four minutes. He has gone in to find the feather, and he is trying not to run."
ORIGIN = {
    "maker": "a farmer who held his breath for forty-six years",
    "today": "if there are never two the same then look at every one",
    "needs": "a cold round shed with shelves all the way up the walls, and on every shelf glass plates in frames, and on every plate a snowflake with six arms, and not one the same as another one, some with ferns on and some that are only a plate, a camera as long as a cow with a bellows in the middle, a farmer in a hat with a feather and his cheeks blown out, a black board with a handle, a cow looking in, more snow coming in where the roof ought to be and every piece of it is a real one, a stove that is not lit, and in the middle a ball like a lens with the biggest one lying on it",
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



def flake(w, c, n, u, R, team, r, edge=None, part=None, thick=8):
    """one snow crystal that no other cell has: six arms, with branches and plates that a throw of the dice puts there"""
    n = W.unit(n); u = W.unit(u - n * float(u @ n)); s = np.cross(u, n); kind = int(r.integers(5)); b = [(r.uniform(0.3, 0.5), r.uniform(0.24, 0.42)), (r.uniform(0.62, 0.8), r.uniform(0.14, 0.30))]; hub = r.uniform(0.16, 0.40); e = team if edge is None else edge; wd = max(7, 0.075 * R)
    for q in range(6):
        g = math.pi / 3 * q; a = u * math.cos(g) + s * math.sin(g); h = u * math.cos(g + math.pi / 6) + s * math.sin(g + math.pi / 6); t = np.cross(n, h)
        w.plate(c + h * R * hub * 0.82, n, t, (max(7, 0.30 * R * hub), thick, R * hub * 0.92), e)
        if kind != 3:
            w.plate(c + a * R * (hub + 1) / 2, n, a, (wd, thick, R * (1 - hub) * 0.98), team)
        if kind in (0, 1, 4):
            for (x, L) in b[:1 if kind == 4 else 2]:
                for k in (-1, 1):
                    z = a * math.cos(1.0472) + np.cross(n, a) * k * math.sin(1.0472); w.plate(c + a * R * max(x, hub + 0.08) + z * R * L * 0.56, n, z, (wd * 0.85, thick, R * L * 0.9), team)
        if kind in (2, 4):
            w.plate(c + a * R * 0.93, n, np.cross(n, a), (R * 0.17, thick, R * 0.34), e)
        if kind == 3:
            w.plate(c + h * R * 0.80, n, t, (R * 0.13, thick, R * 0.90), team); w.plate(c + a * R * (hub + 0.86) / 2, n, a, (wd * 0.8, thick, R * (0.80 - hub)), e)

FL = -560.0


def best(w):
    """the core is a lens, with one crystal on the side of it that you see first"""
    w.part = "lens"
    def skin(x, y, d):
        return W.BLUE
    coat(w, skin, 900, 488, size=(56, 14, 68)); w.part = "the one that he has just caught"
    def on(p, q, R=512):
        r0 = math.hypot(p, q); f = r0 / 500.0; k = math.sin(f) / max(1e-6, r0); return W.unit(np.array([p * k, q * k, math.cos(f)]))
    def bar(a, b, wide, team, R=512):
        L = math.dist(a, b); m = max(1, int(L / 44))
        for i in range(m):
            t = (i + 0.5) / m; p = [a[j] + (b[j] - a[j]) * t for j in (0, 1)]; d = on(*p); e = on(p[0] + (b[0] - a[0]) * 0.02, p[1] + (b[1] - a[1]) * 0.02); w.plate(d * R, d, W.unit(e - d), (wide, 20, L / m * 0.96), team)
    for q in range(6):
        g = math.pi / 3 * q + math.pi / 2; c, s = math.cos(g), math.sin(g); P = lambda x, y: (x * c - y * s, x * s + y * c)
        bar(P(90, 0), P(610, 0), 34, JADE); h = g + math.pi / 6
        bar(P(150, 0), P(75, 130), 40, GOLD); bar(P(250, 0), P(125, 217), 24, JADE)
        for x, L in ((330, 190), (430, 150), (520, 96)):
            for k in (-1, 1):
                bar(P(x + 12, 20 * k), P(x + L * 0.5, L * 0.866 * k), 26, JADE if x != 430 else GOLD)
        bar(P(610, 0), P(660, 0), 62, GOLD)
    w.part = "rim of the lens"
    for i in range(54):
        g = math.tau * i / 54; d = np.array([math.cos(g), math.sin(g), -0.30]); d = W.unit(d); w.plate(d * 530, d, W.unit(np.array([-math.sin(g), math.cos(g), 0])), (74, 34, 58), GOLD if i % 9 else RUBY)


def shelves(w):
    r = np.random.default_rng(5000); n = 26
    for j in range(6):
        y = -430 + 178 * j; R = min(960, math.sqrt(1140 ** 2 - (abs(y) + 95) ** 2))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            if math.sin(a) > 0.74:
                continue
            o = -on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); c = on_(a, y, R); wide = math.tau * R / n
            w.part = "glass plate"; w.plate(c, o, s, (150, 12, wide * 0.80), W.BLUE); T = (JADE, RUBY, GOLD)[int(r.integers(3))]; w.part = "snowflake in a frame"; flake(w, c + o * 15, o, UP, 66, T, r, edge=(RUBY, GOLD, JADE)[(JADE, RUBY, GOLD).index(T)] if r.random() < 0.4 else None)
            w.part = "shelf"; w.plate(c - UP * 88 + o * 6, UP, s, (50, 13, wide * 0.97), RUBY)


def shed(w):
    w.part = "floor of the shed"
    for i in range(-8, 9):
        for j in range(-4, 5):
            x, z = 100.0 * i, 200.0 * j + 100 * (i % 2)
            if x * x + z * z < 850 ** 2:
                w.plate(np.array([x, FL - 10, z]), UP, Z, (94, 18, 192), W.BLUE)
    r = np.random.default_rng(46); w.part = "snow coming in, every one different"
    for i in range(46):
        d = W.unit(np.array([r.uniform(-1, 1), r.uniform(0.15, 1.0), r.uniform(-0.6, 1)])); R = r.uniform(640, 1010)
        if abs(d[0] * R) < 330 and d[2] > 0:
            continue
        flake(w, d * R, W.unit(-d + 0.7 * r.normal(size=3)), W.unit(r.normal(size=3)), r.uniform(44, 92), (W.BLUE, JADE, W.BLUE, GOLD, RUBY)[i % 5], r)
    w.part = "camera as long as a cow"; c = np.array([330.0, FL + 150, 610.0]); f = W.unit(np.array([-1.0, 0.0, 0.25])); s = np.cross(UP, f)
    for k in range(9):
        b = 96 - 7 * k + (9 if k % 2 else 0)
        for e in (-1, 1):
            w.plate(c + f * (-100 + 22 * k) + s * b * 0.5 * e, s, f, (b, 9, 20), RUBY if k % 2 else GOLD); w.plate(c + f * (-100 + 22 * k) + UP * b * 0.5 * e, UP, f, (b, 9, 20), RUBY if k % 2 else GOLD)
    w.plate(c - f * 122, f, s, (124, 16, 124), JADE); w.plate(c + f * 100, f, s, (84, 14, 84), JADE); w.ring(c + f * 126, f, 24, 40, 12, 11, GOLD)
    for e in (-1, 1):
        for q in (-1, 1):
            w.rod([c + f * 84 * e + s * 24 * q - UP * 52, c + f * 104 * e + s * 42 * q - UP * 146], 14, 14, 36, W.BLUE, normal=f)
    w.plate(c - UP * 58, UP, f, (60, 12, 250), JADE)
    w.part = "farmer who is holding his breath"; c = np.array([-250.0, FL, 650.0]); f = W.unit(np.array([0.75, 0, 0.55])); (p, q, u, s) = man(w, c, f, JADE, 0.86, GOLD, ((0.75, 0.25), (0.8, 0.0)), RUBY); H = 150 * 0.86
    w.part = "black board"; b = c + f * 104 + UP * 116; w.plate(b, W.unit(UP + f * 0.15), f, (92, 11, 92), RUBY); w.rod([b - f * 46, b - f * 90], 13, 11, 40, GOLD, normal=UP); w.part = "feather"; h = np.cross(UP, f)
    for i in range(6):
        for e in (-1, 1):
            w.plate(b + UP * (44 + 16 * i) + f * 6 * i + h * 9 * e, f, W.unit(UP + h * e * 0.7), (11, 7, 22), W.BLUE)
    w.part = "stove that is not lit"; c = np.array([-560.0, FL + 6, 440.0]); w.ring(c + UP * 60, UP, 48, 108, 13, 11, RUBY); w.plate(c + UP * 122, UP, X, (112, 14, 112), GOLD); w.ring(c + UP * 172, UP, 16, 92, 9, 7, W.BLUE); w.plate(c + W.unit(np.array([0.7, 0, 0.7])) * 56 + UP * 52, W.unit(np.array([0.7, 0, 0.7])), UP, (44, 12, 40), GOLD)
    w.part = "cow looking in"; c = np.array([590.0, FL + 6, 380.0]); f = W.unit(np.array([-0.55, 0, 0.75])); s = np.cross(UP, f); r = np.random.default_rng(3)
    for i in range(5):
        for e in (-1, 1):
            w.plate(c + f * (-150 + 44 * i) + s * 38 * e + UP * 116, s, f, (84, 14, 42), RUBY if r.random() < 0.45 else W.BLUE)
        w.plate(c + f * (-150 + 44 * i) + UP * 162, UP, f, (78, 14, 42), W.BLUE if i % 2 else RUBY)
    for e in (-1, 1):
        for x in (-140, 14):
            w.rod([c + f * x + s * 28 * e + UP * 72, c + f * x + s * 28 * e], 18, 18, 36, W.BLUE, normal=f)
        w.plate(c + f * 78 + s * 52 * e + UP * 194, W.unit(f + UP * 0.4), s, (17, 9, 40), RUBY); w.rod([c + f * 72 + s * 20 * e + UP * 214, c + f * 76 + s * 40 * e + UP * 240], 10, 10, 26, GOLD, normal=f); w.plate(c + f * 107 + s * 17 * e + UP * 190, f, UP, (12, 9, 13), GOLD)
    w.rod([c + f * 40 + UP * 150, c + f * 74 + UP * 186], 46, 44, 40, RUBY, normal=s); w.plate(c + f * 80 + UP * 182, f, UP, (52, 44, 66), W.BLUE); w.plate(c + f * 108 + UP * 158, f, s, (28, 18, 46), GOLD)


def build(w):
    best(w)
    shed(w)
    shelves(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lens", "the one that he has just caught", "rim of the lens", "glass plate", "snowflake in a frame", "shelf", "floor of the shed", "snow coming in, every one different", "camera as long as a cow", "farmer who is holding his breath", "black board", "feather", "stove that is not lit", "cow looking in")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Constellation", "cytoplasm": ("Snowflake", "layers"), "sky": "Moosemorning"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Fox", "element": "Mass", "count": 4},
    {"species": "Hare", "element": "Time", "count": 4},
    {"species": "Silkmoth", "element": "Charge", "count": 4},
    {"species": "Waxwing", "element": "Space", "count": 4},
]
HIVES = []
