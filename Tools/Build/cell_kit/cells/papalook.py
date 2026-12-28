"""A cave under a field in the north of Spain, in the summer of 1879."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, turned, line

KEY = "papalook"
SEED = 5216
NAME = "Papa, Look, Oxen"
DESCRIPTION = "The dog found it. It had gone down a hole after a fox, and they had to move some stones to get it out. That was years before. Now the man who has the field is on his hands and knees in there with a small brush, because he has seen some very old bones in a glass case in Paris and he would like some of his own. He is looking at the floor. He has been looking at the floor for three summers. He has brought his daughter, who is eight, and she held the lamp for a while, and then she was bored, so she took the lamp for a walk. It is a low roof, and he has to bend, but she does not. And she looked up. There are bison all over it. They are as big as real ones and as red as anything, and they are painted on the lumps, so that when the lamp moves, they breathe. He wrote it all down, and drew them, and sent it to the clever people, and the clever people said that they were much too good. They said that he must have had a friend who could paint. It took them twenty-three years to say that they were sorry, and he had died by then. So they said it to her. The core is one of the lumps. Somebody looked at it, a very long time ago, and saw who was in there, asleep."
ORIGIN = {
    "maker": "somebody who was bored",
    "today": "if you have been looking at the floor for three summers then look up",
    "needs": "a low wide cave with a lumpy roof, and red bison all over the roof and halfway down the walls, some standing, some running, one with its head turned round, each with small bright horns, a big round lump of golden rock in the middle with a bison curled up on it, a very small girl with a lamp held right up over her head, her father on his knees with his back to her, a square trench with strings across it, a tray of bones, a dog, and at the far end two clever men in tall hats, shaking their heads",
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


def bison(u, v, run=0.0):
    """the shape of one, lying on a square that goes from -1 to 1, looking to the left"""
    el = lambda a, b, ra, rb: ((u - a) / ra) ** 2 + ((v - b) / rb) ** 2 < 1
    if el(-0.75, 0.00, 0.055, 0.055):
        return JADE
    if abs(math.hypot(u + 0.98, v - 0.26) - 0.20) < 0.048 and u > -0.96 and v < 0.34:
        return JADE
    if el(0.14, 0.02, 0.56, 0.33) or el(-0.28, 0.20, 0.38, 0.40) or el(-0.70, -0.06, 0.23, 0.22) or el(-0.66, -0.32, 0.10, 0.18):
        return RUBY
    for i, x in enumerate((-0.36, -0.18, 0.40, 0.58)):
        sl = run * (1 if i % 2 else -1) * (-0.2 - v) * 0.9
        if abs(u - x - sl) < 0.062 and -0.82 < v < -0.15:
            return RUBY if v > -0.72 else W.BLUE
    if abs(u - 0.72 - 0.22 * (v - 0.1)) < 0.045 and 0.08 < v < 0.56:
        return RUBY
    return None


def curled(x, y, d):
    """the same one, folded up to go to sleep: a big round back, the head tucked in, the feet together"""
    u, v = -math.sin(x) * math.cos(y) / 0.86, math.sin(y) / 0.86; el = lambda a, b, ra, rb: ((u - a) / ra) ** 2 + ((v - b) / rb) ** 2 < 1
    if d[2] < 0.05:
        return GOLD
    if el(-0.50, -0.26, 0.25, 0.22) or el(-0.52, -0.52, 0.11, 0.18):
        return RUBY
    if el(-0.50, -0.28, 0.36, 0.34) and v > -0.44:
        return GOLD
    for a, b, h in ((-0.10, 0.52, -0.46), (0.02, 0.66, -0.64)):
        if a < u < b and abs(v - h - 0.12 * (u - 0.3)) < 0.055:
            return RUBY if u > a + 0.10 else W.BLUE
    if el(0.16, 0.08, 0.60, 0.40) or el(-0.16, 0.28, 0.36, 0.38):
        return GOLD if abs(math.hypot((u - 0.46) / 0.26, (v + 0.10) / 0.28) - 1.0) < 0.14 and u < 0.50 else RUBY
    if abs(math.hypot((u - 0.62) / 0.24, (v - 0.10) / 0.42) - 1.0) < 0.13 and u > 0.62:
        return RUBY
    return GOLD


def lump(w):
    w.part = "somebody asleep in the rock"
    coat(w, curled, 2450, 492)
    w.part = "edge that was scratched with a stone"
    for i in range(46):
        a = -0.45 + (math.pi + 0.75) * i / 45; a2 = a + 0.08; pts = []
        for g in (a, a2):
            u, v = (0.10 + 0.72 * math.cos(g)) * 0.86, (0.14 + 0.60 * math.sin(g)) * 0.86; pts.append(np.array([-u, v, math.sqrt(max(0.01, 1 - u * u - v * v))]))
        n = pts[0]; w.plate(n * 520, n, W.unit(pts[1] - pts[0]), (22, 24, 36), W.BLUE)
    w.part = "horn and an eye that is shut"
    for i in range(12):
        pts = []
        for g in (2.0 + 0.27 * i, 2.27 + 0.27 * i):
            u, v = (-0.70 + 0.24 * math.cos(g)) * 0.86, (0.16 + 0.24 * math.sin(g)) * 0.86; pts.append(W.unit(np.array([-u, v, math.sqrt(max(0.01, 1 - u * u - v * v))])))
        w.plate(pts[0] * 530, pts[0], W.unit(pts[1] - pts[0]), (44 - 2.4 * i, 34, 34), JADE)
    for i in range(6):
        t = (i - 2.5) / 2.5; u, v = (-0.52 + 0.09 * t) * 0.86, (-0.20 - 0.03 * (1 - t * t)) * 0.86; n = np.array([-u, v, math.sqrt(1 - u * u - v * v)]); w.plate(n * 524, n, W.unit(np.cross(n, UP)), (18, 26, 17), JADE)


def cave(w):
    r = np.random.default_rng(4); w.part = "lumpy rock"
    n = 50
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.76:
            continue
        for j in range(16):
            th = -0.64 + 0.128 * j + 0.03 * math.sin(3 * a); R = 1088 * math.cos(th); b = 26 * max(0, math.sin(7 * a + 1.3 * j) * math.sin(5 * th + a)) + 8 * r.random()
            w.plate(on_(a, (1088 - b) * math.sin(th), (1088 - b) * math.cos(th)), W.unit(o * math.cos(th) + UP * math.sin(th) + r.normal(size=3) * 0.05), W.unit(UP * math.cos(th) - o * math.sin(th)), (math.tau * max(R, 240) / n * 0.93, 15, 128), W.BLUE)
    herd = [(0.42, 0.52, 270, 0), (-0.28, 0.40, 250, 1), (-0.86, 0.50, 260, 0), (-1.42, 0.42, 280, 1), (-2.02, 0.52, 260, 0), (-2.60, 0.38, 250, 1), (-3.16, 0.46, 260, 0), (2.72, 0.52, 270, 1), (0.10, 0.92, 240, 1), (-0.80, 1.00, 240, 0), (-1.75, 0.96, 250, 1), (-2.70, 0.98, 240, 0), (-3.45, 0.94, 240, 1), (0.05, -0.02, 190, 0), (3.10, -0.04, 190, 1)]
    for q, (a, th, size, run) in enumerate(herd):
        d = on_(a, 0, math.cos(th)) + UP * math.sin(th); s = W.unit(np.cross(UP, d)) * (1 if q % 3 else -1); up = W.unit(np.cross(d, np.cross(UP, d))); g = 24.0; m = int(size / g) + 1; w.part = "red bison"
        for i in range(-m, m + 1):
            for j in range(-m, m + 1):
                t = bison(i * g / size, j * g / size, 0.8 * run)
                if t is not None:
                    c = d * 1088 + s * i * g + up * j * g; o = W.unit(c); w.plate(o * (1034 + 5 * ((i + j) % 2)), o, W.unit(up - o * (up @ o)), (g * 0.96, 13, g * 0.96), t)
    w.part = "floor of the cave"
    for R in range(60, 860, 88):
        m = max(6, int(math.tau * R / 100))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 88) % 2)) / m; p = on_(a, 0, R)
            if 380 < p[0] < 690 and 330 < p[2] < 600:
                continue
            w.plate(on_(a, FL - 16 + 12 * r.random(), R), W.unit(UP + r.normal(size=3) * 0.06), on_(a, 0, 1), (math.tau * R / m * 0.92, 20, 82), W.BLUE)


def people(w):
    w.part = "trench with strings"
    for i in range(5):
        x = 390 + 74 * i
        w.rod([np.array([x, FL + 12.0, 322.0]), np.array([x, FL + 12.0, 606.0])], 7, 7, 72, JADE, normal=UP); w.rod([np.array([384.0, FL + 12.0, 328 + 68.0 * i]), np.array([692.0, FL + 12.0, 328 + 68.0 * i])], 7, 7, 72, JADE, normal=UP)
    for i in range(4):
        for j in range(4):
            w.plate(np.array([427.0 + 74 * i, FL - 52 - 12 * ((i + j) % 2), 362.0 + 68 * j]), UP, X, (68, 6, 62), GOLD)
    w.part = "father looking at the floor"
    c = np.array([330.0, FL, 700.0]); f = W.unit(np.array([0.9, 0, -0.4])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([c + s * 28 * e + UP * 26, c + s * 28 * e + UP * 26 - f * 110], 40, 40, 50, RUBY, normal=UP); w.rod([c + s * 28 * e + UP * 30, c + s * 28 * e + UP * 112 + f * 4], 42, 42, 42, RUBY, normal=f)
        w.rod([c + f * 104 + UP * 150 + s * 54 * e, c + f * 140 + UP * 60 + s * 46 * e, c + f * 176 + UP * 16 + s * 26 * e], 24, 24, 34, JADE, normal=s)
    for j in range(4):
        w.plate(c + f * (8 + 32 * j) + UP * (128 + 9 * j), W.unit(UP - f * 0.3), f, (100, 58, 33), JADE)
    ball(w, c + f * 166 + UP * 164, 36, UP, GOLD, 20, 12); w.plate(c + f * 170 + UP * 204, UP, f, (92, 9, 92), RUBY); w.plate(c + f * 170 + UP * 222, UP, f, (52, 26, 52), RUBY)
    w.part = "somebody who is eight"
    c = np.array([-330.0, FL, 650.0]); f = W.unit(np.array([0.4, 0, -0.7])); s = np.cross(UP, f)
    for i in range(9):
        g = math.tau * i / 9; o = on_(g, 0, 1)
        for j in range(4):
            w.plate(c + UP * (34 + 36 * j) + o * (54 - 11 * j), W.unit(o + UP * 0.3), W.unit(UP - o * 0.3), (38 - 7 * j, 11, 35), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 10 + s * 18 * e, UP, f, (20, 16, 40), W.BLUE)
    ball(w, c + UP * 192 - f * 6, 33, W.unit(UP - f * 0.5), GOLD, 18, 11)
    for i in range(7):
        g = 0.5 + (math.tau - 1.0) * i / 6; w.plate(c + UP * 184 + (f * math.cos(g) + s * math.sin(g)) * 40 - f * 10, f * math.cos(g) + s * math.sin(g), UP, (26, 9, 62), JADE)
    w.rod([c + UP * 148 + s * 26, c + UP * 206 + s * 56, c + UP * 268 + s * 50], 15, 15, 32, RUBY, normal=f); w.rod([c + UP * 148 - s * 26, c + UP * 120 - s * 60 + f * 20], 15, 15, 32, RUBY, normal=f)
    w.part = "lamp held right up"
    q = c + UP * 312 + s * 50
    for i in range(6):
        g = math.tau * i / 6; w.plate(q + on_(g, 0, 21), on_(g, 0, 1), UP, (21, 7, 46), GOLD)
    w.plate(q - UP * 28, UP, X, (48, 10, 48), JADE); w.plate(q + UP * 30, UP, X, (40, 10, 40), JADE)
    for i in range(10):
        g = math.tau * i / 10; w.plate(q + (s * math.cos(g) + UP * math.sin(g)) * 62, f, s * math.cos(g) + UP * math.sin(g), (6, 6, 34), GOLD)
    w.part = "tray of bones"
    b = np.array([560.0, FL + 8, 690.0]); w.plate(b, UP, X, (190, 12, 96), JADE)
    for i in range(5):
        p = b + X * (-70 + 35 * i) + UP * 16; w.plate(p, UP, Z, (12, 12, 70), W.BLUE)
    w.part = "dog"
    c = np.array([-600.0, FL, 480.0]); f = W.unit(np.array([0.7, 0, 0.6])); s = np.cross(UP, f)
    for i in range(4):
        w.plate(c + UP * 74 + f * (-54 + 34 * i), UP, f, (48, 50, 33), GOLD)
    for e in (-1, 1):
        for g in (-50, 44):
            w.plate(c + f * g + s * 18 * e + UP * 24, f, UP, (15, 15, 50), GOLD)
        w.plate(c + f * 88 + UP * 112 + s * 30 * e, s, UP, (22, 8, 44), RUBY)
    ball(w, c + f * 90 + UP * 116, 27, UP, GOLD, 17, 10); w.plate(c + f * 124 + UP * 108, f, UP, (20, 26, 18), GOLD); w.plate(c + f * 140 + UP * 112, f, UP, (11, 9, 10), RUBY); w.rod([c - f * 70 + UP * 90, c - f * 104 + UP * 140], 11, 11, 28, GOLD, normal=s)
    w.part = "clever man in a tall hat"
    for q, x in enumerate((-660.0, 690.0)):
        p, f, u, s = man(w, np.array([x, FL, -160.0 + 60 * q]), W.unit(np.array([-x, 0, 500.0])), JADE, 0.86, GOLD, ((0.5, 0.5), (0.9, -0.3)), W.BLUE); w.plate(p(0, 338, 0), u, f, (92, 9, 92), RUBY)
        for i in range(7):
            g = math.tau * i / 7; o = f * math.cos(g) + s * math.sin(g); w.plate(p(0, 386, 0) + o * 30, o, u, (26, 9, 74), RUBY)


def build(w):
    lump(w)
    cave(w)
    people(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "somebody asleep in the rock", "edge that was scratched with a stone", "horn and an eye that is shut", "lumpy rock", "red bison", "floor of the cave", "trench with strings", "father looking at the floor", "somebody who is eight", "lamp held right up", "tray of bones", "dog", "clever man in a tall hat")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scarecrow", "membrane": "Cavehunt", "cytoplasm": ("Ploughing", "layers"), "sky": "Borrowedcow"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Bison", "element": "Mass", "count": 4},
    {"species": "Stag", "element": "Time", "count": 4},
    {"species": "Ram", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
