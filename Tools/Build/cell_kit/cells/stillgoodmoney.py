"""The bottom of the sea, a little way out from an island called Yap."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "stillgoodmoney"
SEED = 5219
NAME = "It Is Still Good, You Just Can Not See It"
DESCRIPTION = "The money there is made out of stone. It is round, with a hole in the middle for a pole, and a small one will buy you a pig. There is not any of that stone on the island. They used to go and get it from another island, two hundred and fifty miles off, in canoes, and bring it back on a raft, and the harder it had been to get home the more it was worth. When you spend a big one you do not move it. You could not. It stays where it is, outside somebody's house, and everybody just knows that it is yours now. A long time ago one family went and got the biggest one that anybody had ever seen, and on the way home there was a storm, and they had to cut the rope. They all came back and told people about it. It was enormous, they said, and it was not their fault. And everybody thought about it, and they said, well then, it is still yours, is it not. It is only that it is over there. So the family was very rich. Their children were rich, and so were theirs. They have bought all sorts of things with it. Nobody has ever seen it. The core is in the hole in the middle. A fish lives there, and it has no idea."
ORIGIN = {
    "maker": "everybody agreeing",
    "today": "if everybody says that it is worth a lot then it is",
    "needs": "the bottom of a warm sea, with the light coming down in long bars, and a stone wheel as high as a church standing on its edge in the sand, with rings cut round it and a round hole in the middle, coral growing on the top of it, weed at the bottom, a cut rope still tied through, small stone wheels lying about that fell off as well, an octopus sitting on one like somebody guarding a shop, a ring of fish going round and round it, a turtle, and right up at the top the underneath of a long thin canoe, with a float out at one side, and four people leaning over the edge to have a look, who can not see a thing",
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



FL = -650.0
AX = W.unit(np.array([0.10, 0.06, 1.0]))
SX = W.unit(np.cross(UP, AX))
SY = np.cross(AX, SX)


def wheel(w):
    """a grindstone as high as a church: r is how far from the hole, e is which side"""
    at = lambda g, r, z: (SX * math.cos(g) + SY * math.sin(g)) * r + AX * z
    zr = lambda r: 505 - 0.24 * (r - 130)
    w.part = "face of the stone"
    for e in (-1, 1):
        for q in range(10):
            r = 178 + 48.5 * q; m = max(12, int(math.tau * r / 66))
            for k in range(m):
                g = math.tau * (k + 0.5 * (q % 2)) / m; o = SX * math.cos(g) + SY * math.sin(g); n = W.unit(AX * e + o * 0.24); cut = q in (3, 7)
                mossy = math.sin(g) > 0.35 + 0.35 * math.sin(3 * g + q) and q > 6
                w.plate(at(g, r, e * (zr(r) - (14 if cut else 0))), n, W.unit(np.cross(AX, o)), (45.5, 14, math.tau * r / m * 0.94), RUBY if cut else (JADE if mossy else (GOLD if e > 0 else W.BLUE)))
    w.part = "rim of the stone"
    m = 60
    for k in range(m):
        g = math.tau * k / m; o = SX * math.cos(g) + SY * math.sin(g)
        for j in range(-4, 5):
            w.plate(at(g, 652, 82.0 * j), o, AX, (math.tau * 652 / m * 0.93, 18, 78), JADE if math.sin(g) > 0.75 and (k + j) % 3 else (GOLD if j > 2 else W.BLUE))
    w.part = "edge of the hole"
    for e in (-1, 1):
        w.ring(AX * e * 510, AX, 150, 34, 26, 18, RUBY)
    w.part = "fish who lives in it"
    c = AX * 520; w.plate(c, AX, SX, (54, 26, 62), JADE); w.plate(c + SX * 44, AX, SX, (34, 22, 26), JADE); w.plate(c - SX * 54, AX, W.unit(SX + SY * 0.6), (30, 12, 36), RUBY); w.plate(c + SX * 36 + SY * 9 + AX * 17, AX, SX, (12, 8, 12), W.BLUE)
    w.part = "coral on the top"
    r = np.random.default_rng(2)
    for q in range(17):
        g = 0.95 + 1.25 * q / 16; b = at(g, 664, r.uniform(-300, 300)); o = W.unit(b - AX * (b @ AX)); t = (JADE, RUBY)[q % 2]
        for j in range(5):
            d = W.unit(o + r.normal(size=3) * 0.55); L = 34 + 26 * r.random(); p = b
            for i in range(3):
                w.plate(p + d * L / 2, W.unit(np.cross(d, Z + X * 0.2)), d, (17 - 4 * i, 15 - 4 * i, L * 0.95), t); p = p + d * L; d = W.unit(d + o * 0.4 + r.normal(size=3) * 0.2)


def sea(w):
    r = np.random.default_rng(7); w.part = "sand"
    for R in range(60, 850, 64):
        m = max(6, int(math.tau * R / 78))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 64) % 2)) / m; p = on_(a, 0, R)
            w.plate(on_(a, FL - 20 + 20 * math.sin(0.018 * p[0] + 0.030 * p[2]), R), W.unit(UP + X * -0.3 * math.cos(0.018 * p[0] + 0.03 * p[2])), on_(a, 0, 1), (math.tau * R / m * 0.94, 16, 60), W.BLUE)
    w.part = "bar of light"
    for q in range(11):
        a = 0.56 - q * (math.pi + 1.12) / 10; top = on_(a, 640, 800); d = W.unit(np.array([0.10, -1.0, 0.05])); R0 = 0
        for i in range(12):
            c = top + d * 96 * i
            if 600 < float(np.linalg.norm(c)) < 1110:
                w.plate(c, on_(a, 0, 1), d, (70 + 5 * i + 26 * (q % 2), 9, 91), W.BLUE)
    w.part = "weed"
    for q in range(26):
        a = 2.39996 * q; R = 800 + 40 * (q % 2)
        if math.sin(a) > 0.80 and abs(math.cos(a)) < 0.5:
            continue
        b = on_(a, FL, R - 60); t = JADE if q % 3 else RUBY
        for i in range(5 + q % 4):
            s = on_(a + math.pi / 2, 0, 1); c = b + UP * (30 + 54 * i) + s * 24 * math.sin(0.9 * i + q); w.plate(c, on_(a, 0, 1), W.unit(UP + s * 0.4 * math.cos(0.9 * i + q)), (30 - 3 * i, 9, 52), t)
    w.part = "small stone wheel"
    for x, z, R, tilt in ((600, 470, 112, 0.35), (-640, 430, 130, -0.3), (-470, 640, 74, 0.2), (690, -300, 120, 0.4), (-700, -260, 110, 0.5)):
        n = W.unit(UP + X * tilt + Z * 0.55); c = np.array([float(x), FL + 40 + R * 0.35, float(z)])
        for rr in (0.42, 0.80):
            m = int(math.tau * R * rr / 40)
            for k in range(m):
                e1 = W.unit(np.cross(n, X)); e2 = np.cross(n, e1); g = math.tau * k / m; o = e1 * math.cos(g) + e2 * math.sin(g); w.plate(c + o * R * rr, n, o, (math.tau * R * rr / m * 0.93, 34, R * 0.35), GOLD)
    w.part = "octopus minding the shop"
    c = np.array([-640.0, FL + 176, 430.0]); ball(w, c + UP * 62, 62, W.unit(UP - Z * 0.3), RUBY, 26, 14, tall=1.2)
    for e in (-1, 1):
        q = c + np.array([26.0 * e + 14, 60, 62.0]); w.ring(q, Z, 17, 14, 8, 7, W.BLUE); w.plate(q + Z * 6, Z, X, (9, 9, 22), JADE)
    for k in range(8):
        g = math.tau * k / 8 + 0.2; pts = [c + on_(g, 6, 44), c + on_(g + 0.2, -34, 96), c + on_(g + 0.5, -70, 142), c + on_(g + 0.8, -46, 168)]; w.rod(pts, 24, 20, 33, RUBY, normal=UP, taper=lambda t: 1.0 - 0.6 * t)
    w.part = "ring of fish"
    for q in range(34):
        g = math.tau * q / 34; o = X * math.cos(g) + UP * math.sin(g); R = 925 + 30 * math.sin(3 * g); c = o * R + Z * (230 + 60 * math.sin(2 * g + 0.6))
        if c[1] < -520:
            continue
        d = W.unit(X * -math.sin(g) + UP * math.cos(g)); n = Z; t = JADE if q % 3 else RUBY; w.plate(c, n, d, (40, 20, 66), t); w.plate(c + d * 44, n, d, (24, 16, 20), t); w.plate(c - d * 52, n, W.unit(d + o * 0.7), (12, 8, 38), t); w.plate(c - d * 52, n, W.unit(d - o * 0.7), (12, 8, 38), t); w.plate(c + d * 34 + n * 13 + o * 7, n, d, (9, 6, 9), GOLD)
    w.part = "turtle"
    c = np.array([560.0, 330.0, 520.0]); f = W.unit(np.array([-0.7, 0.25, 0.4])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(-2, 3):
        for j in range(-1, 2):
            w.plate(c + f * 40 * i + s * 44 * j * (1 - 0.13 * abs(i)) + u * (26 - 8 * abs(j) - 5 * abs(i)), W.unit(u + s * 0.35 * j + f * 0.18 * i), f, (35, 9, 34), JADE if (i + j) % 2 else W.BLUE)
    w.plate(c + f * 128, u, f, (40, 32, 50), GOLD)
    for e in (-1, 1):
        w.plate(c + f * 66 + s * 112 * e, W.unit(u + s * 0.4 * e), W.unit(s * e - f * 0.5), (44, 10, 112), GOLD); w.plate(c - f * 88 + s * 66 * e, u, W.unit(s * e - f), (32, 10, 54), GOLD)


def top(w):
    Y = 900.0; w.part = "underneath of a canoe"
    for i in range(-9, 10):
        x = 50.0 * i; h = 62 * math.sqrt(max(0.05, 1 - (i / 9.8) ** 2))
        w.plate(np.array([x, Y - h * 0.5, 240.0]), UP, X, (h * 0.9, 14, 47), GOLD)
        for e in (-1, 1):
            w.plate(np.array([x, Y + 14, 240 + e * h * 0.86]), W.unit(Z * e - UP * 0.55), X, (h * 1.0, 14, 47), RUBY)
        if abs(i) < 7:
            w.plate(np.array([x, Y + 24, -30.0]), UP, X, (36, 34, 47), GOLD)
    for x in (-210.0, 210.0):
        w.rod([np.array([x, Y + 66, 240.0]), np.array([x, Y + 50, -30.0])], 16, 16, 60, JADE, normal=UP)
    w.part = "somebody having a look"
    for q in range(4):
        c = np.array([-330.0 + 220 * q, Y - 2, 352.0]); ball(w, c, 36, UP, GOLD, 20, 11)
        for e in (-1, 1):
            w.plate(c + np.array([13.0 * e, -30, 12.0]), W.unit(-UP + Z * 0.4), X, (10, 9, 13), RUBY)
        w.plate(c + UP * 34, UP, X, (52, 18, 52), RUBY); w.plate(c + UP * 34 - Z * 62, UP, Z, (66, 34, 60), JADE)
    w.part = "rope that they had to cut"
    for i in range(16):
        c = np.array([190 + 70 * math.sin(0.7 * i), -190.0 - 34 * i, 548 + 6.0 * i])
        if float(np.linalg.norm(c)) < 1080:
            w.plate(c, Z, W.unit(np.array([49 * math.cos(0.7 * i), -34.0, 6])), (18, 16, 48), JADE)


def build(w):
    wheel(w)
    sea(w)
    top(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face of the stone", "rim of the stone", "edge of the hole", "fish who lives in it", "coral on the top", "sand", "bar of light", "weed", "small stone wheel", "ring of fish", "octopus minding the shop", "turtle", "underneath of a canoe", "somebody having a look", "rope that they had to cut")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Palms", "membrane": "Hundredstrokes", "cytoplasm": ("Downscope", "braid"), "sky": "Mostofhim"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Turtle", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Kingfisher", "element": "Space", "count": 4},
]
HIVES = []
