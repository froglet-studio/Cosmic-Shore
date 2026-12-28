"""A hill on Easter Island, cut away so that you can see what is under the grass."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "theyhadbodies"
SEED = 5268
NAME = "Nobody Had Thought of Looking Further Down"
DESCRIPTION = "Everybody knows what they look like. They are heads. There are hundreds of them standing about on a hill with their chins on the grass, and people have been taking photographs of them for three hundred years, and drawing them, and putting them on mugs, and writing about why anybody would make so many heads. Then somebody dug a hole next to one to see how far the neck went. The neck went down to some shoulders. Then there were arms. There was a stomach, with two hands on it, very long thin fingers, with the tips just touching, and there was a belt. There were pictures of boats cut into the back. It was as tall as a house and it had been standing there up to its chin the whole time, with its hands folded, waiting for somebody to ask. The hill had come down on them a bit at a time. The people who live there had told everybody. They had told everybody for years. The core is a head. You have come in at the bottom, so you will have to look up. It is not cross. That is just how the face goes."
ORIGIN = {
    "maker": "a hill that came down a spoonful at a time",
    "today": "if you think that is all of it then dig",
    "needs": "a row of great stone heads up on the grass with long noses and long ears, and under each one, down in the brown earth, the whole of the rest of it, shoulders and arms and long fingers folded over a stomach, layers of earth in stripes, a ladder and a bucket on a rope, somebody very small with a brush, one that never got finished and is lying down with its back still stuck to the rock, two with red stone hats on, tourists up on the grass taking a photograph of the top bit, and a chicken",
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



GR = 210.0


def face(w):
    """the core is a head: a heavy brow, a long nose with a curl at the end, thin lips pushed out, a chin like a step"""
    w.part = "great stone head"
    coat(w, lambda x, y, d: W.BLUE, 1050, 486, size=(50, 18, 68), along=lambda d: W.unit(np.cross(UP, d) + 1e-3 * X)); w.part = "brow"
    F = lambda x, y, r: W.unit(np.array([x, y, math.sqrt(max(0.02, 1 - x * x - y * y))])) * r
    for i in range(17):
        x = -0.74 + 1.48 * i / 16
        for j in range(3):
            p = F(x, 0.40 + 0.075 * j - 0.10 * x * x, 556 - 15 * j); w.plate(p, W.unit(p - UP * 160), np.cross(UP, p), (42, 56, 44), GOLD if j == 0 else W.BLUE)
    w.part = "long nose"
    for j in range(11):
        t = j / 10; y = 0.36 - 0.62 * t; b = 52 + 62 * t ** 1.6; z = 548 + 78 * t
        for e in (-1, 1):
            p = np.array([b * 0.52 * e, y * 500, z]); w.plate(p, W.unit(np.array([0.75 * e, 0, 1])), UP, (b * 1.02, 24, 31), GOLD)
    for e in (-1, 1):
        for q in range(7):
            g = -0.5 + 4.2 * q / 6; w.plate(np.array([(92 + 27 * math.cos(g)) * e, -118 + 27 * math.sin(g), 566 - 5 * q]), Z, np.array([-math.sin(g) * e, math.cos(g), 0]), (15, 30, 24), RUBY)
    w.part = "deep eye"
    for e in (-1, 1):
        for i in range(7):
            for j in range(3):
                p = F((0.24 + 0.078 * i) * e, 0.26 - 0.075 * j + 0.02 * math.sin(i), 502); w.plate(p, W.unit(p), np.cross(UP, p), (36, 16, 38), RUBY)
    w.part = "lips"
    for k, (y, out) in enumerate(((-0.40, 566), (-0.49, 560))):
        for i in range(11):
            x = -0.36 + 0.72 * i / 10; p = F(x, y + (0.05 * x * x if k else -0.05 * x * x), out - 60 * x * x); w.plate(p, W.unit(p + UP * (60 if k == 0 else -60)), np.cross(UP, p), (34, 38, 36), GOLD if k == 0 else JADE)
    w.part = "chin"
    for i in range(11):
        for j in range(2):
            x = -0.40 + 0.80 * i / 10; p = F(x, -0.68 - 0.085 * j, 580 - 40 * j - 90 * x * x); w.plate(p, W.unit(p), np.cross(UP, p), (46, 36, 42), W.BLUE)
    w.part = "long ear"
    for e in (-1, 1):
        for j in range(9):
            y = 0.42 - 0.105 * j; r = math.sqrt(1 - y * y); w.plate(np.array([(r * 505 + 14) * e, y * 500, 40 + 26 * math.sin(j)]), W.unit(np.array([1.0 * e, 0, 0.35])), UP, (62 + 16 * math.sin(j * 0.6), 30, 50), JADE if j % 2 else W.BLUE)


def moai(w, a, R, k, i, hat):
    """one of the others, all of it: only the head is above the grass"""
    o = -on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); c = on_(a, GR, R); B = lambda x, y, z: c + s * x * k + UP * y * k + o * z * k; w.part = "statue, the part that everybody knows"
    for j in range(6):
        b = 46 + 5 * math.sin(j * 0.9)
        for e in (-1, 1):
            w.plate(B(b * 0.5 * e, 18 + 30 * j, 22), W.unit(o + s * 0.4 * e), UP, (b * k, 24 * k, 29 * k), W.BLUE); w.plate(B(b * e + 3 * e, 18 + 30 * j, -6), s, UP, (50 * k, 13 * k, 29 * k), JADE if j in (1, 2, 3) else W.BLUE)
    w.plate(B(0, 142, 42), W.unit(o - UP * 0.4), s, (22 * k, 28 * k, 88 * k), GOLD); w.plate(B(0, 100, 50), W.unit(o - UP * 0.15), UP, (24 * k, 34 * k, 78 * k), GOLD); w.plate(B(0, 46, 42), o, s, (13 * k, 16 * k, 48 * k), GOLD); w.plate(B(0, 14, 40), o, s, (24 * k, 22 * k, 62 * k), W.BLUE)
    for e in (-1, 1):
        w.plate(B(28 * e, 118, 37), o, s, (19 * k, 9 * k, 25 * k), RUBY)
    if hat:
        w.part = "red stone hat"
        for j in range(2):
            w.ring(B(0, 200 + 32 * j, 4), UP, (56 - 8 * j) * k, 31 * k, 30 * k, 11, RUBY)
    w.part = "statue, the rest of it"
    for j in range(9):
        y = -24 - 44 * j; b = (74, 92, 96, 96, 94, 92, 90, 86, 80)[j]; m = 4
        for q in range(m):
            x = (q - 1.5) * b / 2; w.plate(B(x, y, 34 + (10 if 3 <= j <= 6 else 0) - 0.0020 * x * x), W.unit(o + s * 0.004 * x), UP, (b / 2 * k * 0.97, 24 * k, 42 * k), GOLD if j == 8 else W.BLUE)
        for e in (-1, 1):
            w.plate(B(b * e, y, 6), s, UP, (62 * k, 20 * k, 42 * k), W.BLUE)
    w.part = "arm"
    for e in (-1, 1):
        w.rod([B(98 * e, -40, 42), B(108 * e, -150, 52), B(98 * e, -262, 64)], 30 * k, 26 * k, 44 * k, JADE, normal=o); w.part = "long thin fingers"
        for q in range(4):
            w.rod([B(92 * e, -268 - 13 * q, 70), B((14 + 3 * q) * e, -282 - 14 * q, 74)], 10 * k, 13 * k, 44 * k, GOLD, normal=o)
        w.part = "arm"


def dig(w):
    for i, (a, k, h) in enumerate(((0.44, 1.18, False), (0.04, 1.0, True), (-0.36, 1.08, False), (math.pi - 0.44, 1.18, False), (math.pi - 0.04, 1.0, False), (math.pi + 0.36, 1.08, True), (-0.85, 1.0, False), (-1.32, 1.12, True), (-1.80, 1.05, False), (-2.28, 1.0, False))):
        moai(w, a, 800, k, i, h)
    r = np.random.default_rng(1914); n = 32; w.part = "earth in stripes"
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.76:
            continue
        for j in range(8):
            y = GR - 66 - 92 * j; R = min(965 + 10 * (j % 2), math.sqrt(1150 ** 2 - (abs(y) + 48) ** 2)); w.plate(on_(a, y + 9 * math.sin(a * 5 + j), R), on_(a + r.uniform(-0.1, 0.1), 0, 1), on_(a + 1.5708, 0, 1), (88, 20, math.tau * R / n * 0.96), (W.BLUE, RUBY, W.BLUE, W.BLUE, JADE, W.BLUE, RUBY, W.BLUE)[j])
        w.part = "grass"; w.plate(on_(a, GR - 6, 960), UP, on_(a + 1.5708, 0, 1), (130, 14, math.tau * 960 / n * 0.96), JADE)
        for q in range(5):
            b = a + r.uniform(-0.09, 0.09); w.plate(on_(b, GR + 20, r.uniform(910, 1015)), on_(b, 0, 1), W.unit(UP + 0.4 * r.normal(size=3)), (9, 7, 42), JADE)
        w.part = "earth in stripes"
    w.part = "bottom of the hole"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 106.0 * i + 53 * (j % 2), 106.0 * j
            if x * x + z * z < 860 ** 2:
                w.plate(np.array([x, -600 + 8 * math.sin(i * 1.3 + j), z]), W.unit(np.array([0.07 * math.cos(i * 1.3), 1, 0.07 * math.sin(j)])), Z, (101, 18, 101), W.BLUE)


def island(w):
    FL = -590.0; w.part = "one that never got finished"; c = np.array([-330.0, FL + 24, 690.0]); f = W.unit(np.array([0.95, 0.10, 0.25])); s = np.cross(UP, f)
    for j in range(9):
        b = (40, 46, 44, 58, 62, 62, 60, 56, 50)[j]; x = -170 + 42 * j
        for e in (-1, 1):
            w.plate(c + f * x + s * b * 0.5 * e + UP * 34, W.unit(UP + s * 0.3 * e), f, (b, 32, 40), W.BLUE if j != 3 else RUBY)
    w.plate(c - f * 130 + UP * 62, W.unit(UP - f * 0.2), f, (22, 34, 76), GOLD); w.plate(c - f * 172 + UP * 56, UP, s, (20, 24, 82), GOLD); w.plate(c - f * 76 + UP * 56, UP, s, (14, 15, 46), GOLD)
    w.part = "ladder"
    for (x, z, T) in ((330.0, 700.0, GOLD), (-470.0, 470.0, RUBY)):
        b = np.array([x, FL + 6, z]); t = np.array([x * 1.45, FL + 420, z * 0.80]); s2 = W.unit(np.cross(UP, t - b)); n = W.unit(np.cross(s2, t - b))
        for e in (-1, 1):
            w.rod([b + s2 * 26 * e, t + s2 * 26 * e], 12, 12, 56, T, normal=n)
        for q in range(12):
            p = b + (t - b) * (q + 0.5) / 12; w.plate(p, n, s2, (11, 11, 48), T)
    w.part = "somebody very small with a brush"
    for i, (x, z, a) in enumerate(((-60, 780, 4.4), (120, 700, 4.9), (430, 560, 0.6), (-560, 300, 2.9))):
        p = np.array([float(x), FL + 8, float(z)]); f = on_(a, 0, 1); man(w, p, f, (RUBY, JADE, GOLD, RUBY)[i], 0.50, GOLD if i != 2 else JADE, ((0.6, 0.4), (0.5, -0.3)), W.BLUE); w.plate(p + UP * 122, UP, f, (52, 9, 52), GOLD if i != 2 else RUBY)
    w.part = "bucket on a rope"; c = np.array([205.0, -330.0, 760.0]); w.rod([c + UP * 26, c + UP * 480], 8, 8, 50, W.BLUE, normal=Z)
    for q in range(2):
        w.ring(c - UP * 22 * q, UP, 28 - 4 * q, 21, 9, 10, RUBY)
    w.part = "somebody taking a photograph of the top bit"
    for i, a in enumerate((0.70, 0.25, -0.16, -0.60, math.pi - 0.70, math.pi - 0.25, math.pi + 0.16, math.pi + 0.60)):
        p = on_(a, GR + 6, 905); f = on_(a + (1.5 if i % 2 else -1.5), 0, 1); man(w, p, f, (RUBY, GOLD, JADE)[i % 3], 0.50, GOLD if i % 3 != 1 else JADE, ((0.7, 0.35), (0.7, 0.35)), W.BLUE); w.plate(p + f * 40 + UP * 97, f, np.cross(UP, f), (15, 14, 24), RUBY if i % 3 else JADE)
    w.part = "chicken"; c = np.array([60.0, FL + 10, 860.0]); f = W.unit(np.array([-1.0, 0, 0.4])); s = np.cross(UP, f); ball(w, c + UP * 26, 21, UP, GOLD, 16, 11); w.plate(c + f * 24 + UP * 54, f, UP, (18, 16, 28), GOLD); w.plate(c + f * 25 + UP * 73, s, f, (13, 8, 18), RUBY); w.plate(c + f * 39 + UP * 53, UP, f, (8, 8, 13), RUBY)
    for q in range(3):
        w.plate(c - f * (24 + 5 * q) + UP * (42 + 9 * q), s, W.unit(UP - f * (0.4 + 0.4 * q)), (9, 8, 34), JADE)


def build(w):
    face(w)
    dig(w)
    island(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "great stone head", "brow", "long nose", "deep eye", "lips", "chin", "long ear", "statue, the part that everybody knows", "red stone hat", "statue, the rest of it", "arm", "long thin fingers", "earth in stripes", "grass", "bottom of the hole", "one that never got finished", "ladder", "somebody very small with a brush", "bucket on a rope", "somebody taking a photograph of the top bit", "chicken")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Masks", "membrane": "Riceterraces", "cytoplasm": ("Notgoneyet", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Hopper", "element": "Mass", "count": 4},
    {"species": "Shark", "element": "Time", "count": 4},
    {"species": "Gull", "element": "Charge", "count": 4},
    {"species": "Tern", "element": "Space", "count": 4},
]
HIVES = []
