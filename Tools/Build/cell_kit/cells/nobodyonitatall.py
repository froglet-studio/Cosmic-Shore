"""The hold of a ship in the middle of the Atlantic, in December 1872, and it is sailing along quite well."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "nobodyonitatall"
SEED = 5292
NAME = "There Was Nobody on It at All"
DESCRIPTION = "Another ship saw it first. It was going along with not very much sail up, and it was wandering about a bit, like somebody who is reading. They watched it for two hours. Nobody answered. So three of them rowed over, and climbed up, and there was nobody on it. There was not anything wrong with it. There was some water in the bottom, but there is always some water in the bottom. There was food for six months. There was a sewing machine, and a small girl's toys, and the shape of somebody still in the captain's bed. The pipes were there. A sailor does not leave his pipe. The boat had gone, and there was a long rope hanging off the back with nothing on the end of it. They had been carrying seventeen hundred barrels of alcohol, and when they counted them nine were empty. That may be it. It may have started to smell, and somebody may have said, we shall just get into the boat for a minute, and hold on to the rope, until we are sure. The three men sailed it to Gibraltar. The core is one of the nine. It made a noise, probably. That is all that it did."
ORIGIN = {
    "maker": "ten people who were only going to be a minute",
    "today": "if you get into the boat then tie the rope on twice",
    "needs": "the inside of a wooden ship, with great ribs curving up on both sides, and round barrels lying in rows behind them, hundreds, all with their ends to you, and here and there one that has leaked, one enormous barrel in the middle with iron hoops, a gap between two of its staves and vapour coming out of the gap, a hatch in the deck above with its lid off and a ladder up to it, a lamp swinging on a hook, water on the floor with a plank floating in it, a sewing machine with a small dress in it, a doll and a toy boat, a row of pipes in a rack, a bed with the shape of somebody in it, a table laid with an egg that has not been opened, and a long rope that goes out through a hole and is not tied to anything",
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



FL = -580.0


def big_barrel(w):
    """a barrel as large as the core, lying from left to right: long staves, hoops, one gap"""
    w.part = "stave of the great barrel"; n = 34; G = 30
    for i in range(n):
        if i == G:
            continue
        a = math.tau * i / n + math.pi / 2; m = 9
        for q in range(m):
            f = lambda t: np.array([500 * math.sin(1.18 * t), math.sin(a) * 508 * math.cos(t), math.cos(a) * 508 * math.cos(t)]); A, B = f(-1 + 2 * q / m), f(-1 + 2 * (q + 1) / m); c = (A + B) / 2; o = W.unit(np.array([c[0] * 0.55, c[1], c[2]])); r_ = math.hypot(c[1], c[2]); w.plate(c, o, W.unit(B - A), (math.tau * r_ / n * 0.95, 21, float(np.linalg.norm(B - A)) * 0.98), W.BLUE if i % 5 else GOLD)
    w.part = "iron hoop"
    for t in (-0.80, -0.62, -0.20, 0.20, 0.62, 0.80):
        R = 508 * math.cos(t) + 25; w.ring(np.array([500 * math.sin(1.18 * t), 0, 0]), X, R, 46, 15, int(R / 9.5), RUBY)
    w.part = "end of the great barrel"
    for e in (-1, 1):
        for k in range(-3, 4):
            L = 2 * math.sqrt(max(0, 262 ** 2 - (74 * k) ** 2)); w.plate(np.array([e * 455.0, 0, 74.0 * k]), X, UP, (71, 18, L), JADE if k % 2 else W.BLUE)
    w.part = "vapour"; r = np.random.default_rng(9); a = math.tau * G / n + math.pi / 2
    for i in range(30):
        t = r.uniform(-0.6, 0.6); h = r.uniform(0, 1); d = np.array([0, math.sin(a), math.cos(a)]); p = X * 500 * t + d * (520 + 190 * h) + UP * 70 * h * h + X * 40 * math.sin(6 * h + t * 5); w.plate(p, W.unit(r.normal(size=3)), W.unit(X + 0.6 * r.normal(size=3)), (13 + 16 * h, 7, 34 + 40 * h), JADE)


def barrel(w, c, n, k, T, H, leak):
    """one barrel, end on"""
    w.part = "barrel that has leaked" if leak else "barrel"; s = W.unit(np.cross(n, UP + 0.01 * X)); u = np.cross(n, s)
    w.ring(c, n, 47 * k, 96 * k, 13, 11, T); w.ring(c + n * 34 * k, n, 53 * k, 13, 9, 11, H)
    for q in (-1, 0, 1):
        w.plate(c + n * 40 * k + s * 25 * k * q, n, u, (23 * k, 7, (62 if q else 80) * k), W.BLUE if T != W.BLUE else GOLD)
    if leak:
        w.part = "drip"
        for q in range(3):
            w.plate(c + n * (52 + 4 * q) * k - u * (34 + 32 * q) * k, n, u, (8, 7, 18), JADE)


def hold(w):
    r = np.random.default_rng(1701); k = 0; HULL = lambda y: 900 - 250 * max(0.0, -(y + 60) / 520) ** 2 - 60 * max(0, y / 500) ** 2
    for q in range(8):
        y = FL + 82 + 122 * q; R = min(HULL(y), math.sqrt(1095 ** 2 - (abs(y) + 60) ** 2) - 20); n = int(math.tau * R / 124)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n
            if math.sin(a) > 0.72:
                continue
            o = -on_(a, 0, 1); leak = k * 7 % 19 == 0; barrel(w, on_(a, y, R), o, 1.0, RUBY if leak else (W.BLUE, W.BLUE, GOLD, W.BLUE)[(i + 2 * q) % 4], JADE if leak else RUBY if (i + q) % 2 else GOLD, leak); k += 1
    w.part = "rib of the ship"; n = 16
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.72:
            continue
        P = [on_(a, y, min(HULL(y), math.sqrt(1060 ** 2 - y * y)) - 104) for y in np.linspace(FL + 10, 560, 14)]; w.rod(P, 38, 30, 88, JADE, normal=on_(a + 1.5708, 0, 1))
    w.part = "deck above"
    for i in range(-6, 7):
        for j in range(-5, 4):
            x, z = 104.0 * i, 128.0 * j - 64
            if x * x + z * z > 640 ** 2 or (abs(x) < 170 and abs(z + 60) < 170):
                continue
            w.plate(np.array([x, 620, z]), UP, Z, (99, 20, 124), W.BLUE)
    w.part = "edge of the hatch"
    for e in (-1, 1):
        w.plate(np.array([0, 636.0, -60 + 188 * e]), Z, X, (56, 22, 390), GOLD); w.plate(np.array([188.0 * e, 636, -60]), X, Z, (56, 22, 350), GOLD)
    w.part = "lid of the hatch"
    for q in range(3):
        w.plate(np.array([330.0, 700 + 20 * q, -140 + 90 * q]), W.unit(UP + 0.35 * X), Z, (180, 16, 84), RUBY)


def floor_(w):
    r = np.random.default_rng(3); w.part = "water in the bottom"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 94.0 * i, 96.0 * j + 48 * (i % 2)
            if x * x + z * z < 740 ** 2 or (z > 0 and x * x + z * z < 860 ** 2):
                w.plate(np.array([x, FL - 10 + 8 * math.sin(0.02 * x + 0.03 * z), z]), W.unit(np.array([0.10 * math.cos(0.02 * x), 1, 0.12 * math.sin(0.03 * z)])), Z, (90, 17, 92), W.BLUE if r.random() < 0.9 else JADE)
    w.part = "ladder"; A, B = np.array([-120.0, FL + 10, -560.0]), np.array([-120.0, 640.0, -250.0]); d = W.unit(B - A); L = float(np.linalg.norm(B - A))
    for e in (-1, 1):
        w.rod([A + X * 34 * e, B + X * 34 * e], 13, 13, 60, GOLD, normal=X)
    for q in range(int(L / 56)):
        w.plate(A + d * (30 + 56 * q), d, X, (12, 11, 56), GOLD)
    w.part = "lamp swinging on a hook"; h = np.array([-330.0, 560.0, 470.0]); c = h + np.array([76.0, -190, 0]); w.rod([h, c + UP * 50], 8, 8, 40, W.BLUE, normal=Z); w.ring(c, W.unit(UP - X * 0.38), 32, 62, 10, 10, GOLD); w.ring(c + UP * 42, W.unit(UP - X * 0.38), 22, 12, 12, 8, RUBY); w.plate(c, Z, UP, (18, 18, 34), RUBY); w.ring(c - UP * 40, W.unit(UP - X * 0.38), 30, 12, 14, 9, RUBY)
    w.part = "plank floating"; w.plate(np.array([60.0, FL + 16, 660.0]), W.unit(UP + X * 0.12), W.unit(X + 0.4 * Z), (40, 13, 170), GOLD)


def left(w):
    w.part = "sewing machine"; c = np.array([-330.0, FL + 6, 640.0]); w.plate(c + UP * 84, UP, X, (84, 12, 170), GOLD)
    for x in (-70, 70):
        w.plate(c + X * x + UP * 40, X, UP, (70, 10, 80), RUBY)
    w.ring(c + UP * 40, Z, 28, 9, 8, 11, RUBY); b = c + UP * 92; w.plate(b + X * 46 + UP * 32, X, UP, (26, 24, 62), JADE); w.plate(b + UP * 68, UP, X, (24, 26, 116), JADE); w.plate(b - X * 50 + UP * 44, X, UP, (22, 20, 40), JADE); w.plate(b - X * 50 + UP * 16, X, UP, (6, 6, 22), W.BLUE); w.ring(b + X * 70 + UP * 58, X, 23, 9, 8, 11, GOLD); w.part = "small dress"; w.plate(b - X * 50 + UP * 4 + Z * 26, UP, Z, (52, 7, 74), RUBY); w.plate(b - X * 50 - UP * 26 + Z * 68, Z, UP, (74, 7, 58), RUBY); w.plate(b - X * 50 - UP * 58 + Z * 71, Z, UP, (92, 8, 12), W.BLUE)
    w.part = "doll"; c = np.array([-160.0, FL + 8, 760.0]); w.plate(c + UP * 30, Z, UP, (34, 22, 44), RUBY); w.plate(c + UP * 64, Z, UP, (26, 22, 25), W.BLUE); w.plate(c + UP * 80, UP, X, (34, 11, 28), GOLD)
    for e in (-1, 1):
        w.plate(c + X * 11 * e + UP * 8 + Z * 26, UP, Z, (12, 12, 40), W.BLUE); w.plate(c + X * 25 * e + UP * 34, X, W.unit(UP - X * 0.5 * e), (10, 10, 34), W.BLUE); w.plate(c + X * 6 * e + UP * 66 + Z * 13, Z, UP, (5, 5, 7), JADE)
    w.part = "toy boat"; c = np.array([-60.0, FL + 16, 780.0])
    for q in range(3):
        w.plate(c + X * 24 * (q - 1) + UP * (4 if q == 1 else 8), UP, X, ((22, 34, 22)[q], 14, 23), RUBY)
    w.plate(c + UP * 40, Z, UP, (6, 6, 56), GOLD); w.plate(c + UP * 44 + X * 15, Z, UP, (26, 5, 38), JADE)
    w.part = "table laid"; c = np.array([330.0, FL + 6, 690.0]); w.plate(c + UP * 76, UP, X, (108, 11, 190), GOLD)
    for x in (-80, 80):
        for z in (-40, 40):
            w.plate(c + X * x + Z * z + UP * 35, X, UP, (12, 12, 70), GOLD)
    w.plate(c + UP * 84 - X * 40, UP, X, (46, 6, 46), W.BLUE); w.plate(c + UP * 85 + X * 40, UP, Z, (9, 5, 48), W.BLUE); w.ring(c + UP * 94 + X * 72, UP, 13, 24, 6, 8, JADE); w.part = "egg that has not been opened"; w.ring(c + UP * 92 - X * 40, UP, 9, 13, 6, 8, RUBY); ball(w, c + UP * 112 - X * 40, 15, UP, W.BLUE, 12, 8)
    w.part = "bed with the shape of somebody in it"; c = np.array([500.0, FL + 6, 470.0]); f = W.unit(np.array([-0.3, 0, 1.0])); s = np.cross(UP, f)
    for q in range(4):
        w.plate(c + f * (-84 + 56 * q) + UP * 44, UP, s, (53, 30, 122), W.BLUE if q % 2 else JADE)
        for e in (-1, 1):
            w.plate(c + f * (-84 + 56 * q) + s * 46 * e + UP * 66, W.unit(UP - s * 0.5 * e), f, (32, 13, 53), W.BLUE if q % 2 else JADE)
    w.plate(c - f * 92 + UP * 74, W.unit(UP + f * 0.4), s, (44, 20, 78), RUBY)
    for e in (-1, 1):
        w.plate(c + f * 118 * e + UP * 56, f, s, (110, 12, 134), GOLD)
    w.part = "pipe in a rack"; c = np.array([-560.0, -250.0, 420.0]); f = W.unit(np.array([0.7, 0, 0.7])); s = np.cross(UP, f); w.plate(c, UP, s, (24, 9, 220), GOLD); w.plate(c - f * 16 - UP * 22, f, s, (70, 9, 220), GOLD)
    for q in range(5):
        p = c + s * 42 * (q - 2) + f * 8; w.ring(p + UP * 18 + f * 10, UP, 11, 26, 7, 8, RUBY if q % 2 else JADE); w.rod([p + UP * 10 - f * 2, p - UP * 24 + f * 16, p - UP * 62 + f * 20], 7, 7, 26, RUBY if q % 2 else JADE, normal=s)
    w.part = "long rope that is not tied to anything"; P = []
    for q in range(40):
        t = q / 39; P.append(np.array([560 - 460 * t + 70 * math.sin(7 * t), FL + 260 * (1 - t) ** 3 + 12, 560 + 230 * t + 60 * math.sin(10 * t)]) if t > 0.25 else np.array([700 - 560 * t, FL + 380 - 900 * t, 380 + 950 * t]))
    P = [p for p in P if p[1] > FL + 6]; w.rod(P, 12, 12, 30, W.BLUE, normal=UP)


def build(w):
    big_barrel(w)
    left(w)
    floor_(w)
    hold(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stave of the great barrel", "iron hoop", "end of the great barrel", "vapour", "barrel", "barrel that has leaked", "drip", "rib of the ship", "deck above", "edge of the hatch", "lid of the hatch", "water in the bottom", "ladder", "lamp swinging on a hook", "plank floating", "sewing machine", "small dress", "doll", "toy boat", "table laid", "egg that has not been opened", "bed with the shape of somebody in it", "pipe in a rack", "long rope that is not tied to anything")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Ribcage", "membrane": "Lighthouse", "cytoplasm": ("Moorings", "streams"), "sky": "Hush"}
FLORA = [
    {"species": "GiantKelp", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.4},
    {"species": "SeaLily", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Skua", "element": "Time", "count": 4},
    {"species": "Mola", "element": "Charge", "count": 4},
    {"species": "Whale", "element": "Space", "count": 4},
]
HIVES = []
