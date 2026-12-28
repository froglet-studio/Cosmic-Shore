"""A theatre in Salisbury, at about three in the afternoon on a Tuesday in September 1915."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "onlywentforchairs"
SEED = 5242
NAME = "He Had Only Gone In for Some Chairs"
DESCRIPTION = "His wife had sent him. They needed some dining chairs, and there was a sale on. He was called Cecil and he was a careful sort of man, and he did not usually put his hand up for anything. He sat at the back. Lot fourteen was some land, and then the man with the hammer said, lot fifteen, Stonehenge, with about thirty acres round it. He asked for five thousand pounds. It went quiet. Somebody coughed. It is a funny thing to have go quiet. Cecil thought that it would be a pity if it went to somebody who was not from round there, and he looked down, and there was his hand, up in the air. Six thousand six hundred. Any more. Then the hammer came down. He said afterwards that he had not meant to, when he went in. Then he had to go home and say. She is supposed to have asked where the chairs were. She did not think a great deal of it as a present. It had holes in it, and there were sheep. He kept it for three years, and then he gave it to everybody, and he said that they could go in for a shilling and that the people from the village could go in for nothing. Nobody knows what happened about the chairs. The core is the Sun, which comes up in the middle of it once a year, and was not in the catalogue."
ORIGIN = {
    "maker": "somebody who did not know where to look",
    "today": "if it goes quiet then sit on your hands",
    "needs": "the inside of a theatre with rows of tip up seats and two boxes and a red curtain, and all of the stage and most of the stalls taken up with Stonehenge, great plain uprights in a ring with stones laid across the tops, some of them fallen over, a ticket tied on to every one, a round gold sun coming up in the middle, a man at a tall desk with a hammer just coming down, a man with his hand up who is looking at it, six dining chairs in a row with a ticket on as well, a lady in a hat, who has come to see what is keeping him, a man with a catalogue, sheep, and a crow",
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


def sun(w):
    w.part = "sun"
    coat(w, lambda x, y, d: GOLD, 1900, 486)
    w.part = "ray of the sun"
    for q, d in enumerate(W.fibonacci(120)):
        if d[1] < -0.35 or d[2] < -0.75 or d[2] > 0.55:
            continue
        for i in range(2 + q % 2):
            w.plate(d * (548 + 46 * i), W.unit(np.cross(d, UP + X * 0.01)), d, (22 - 5 * i, 12, 42), GOLD if q % 3 else RUBY)


def stone(w, foot, top, wide, deep, o, t, lean=0.0, ticket=True):
    s = np.cross(UP, o); u = W.unit(UP + s * lean); n = max(2, int(top / 92))
    w.part = "upright stone"
    for i in range(n):
        f = i / max(1, n - 1); k = 1.06 - 0.16 * f + 0.05 * math.sin(3.1 * i + foot[0]); c = foot + u * top * (i + 0.5) / n + s * 7 * math.sin(2.3 * i + foot[2])
        w.plate(c, W.unit(o + s * 0.05 * math.sin(i + foot[0])), u, (wide * k, deep * k, top / n * 0.97), t)
    if ticket:
        w.part = "ticket"; c = foot + u * top * 0.50 + o * (deep * 0.5 + 16); w.plate(c, o, W.unit(UP + s * 0.2), (44, 7, 66), GOLD); w.plate(c + o * 8 + UP * 6, o, s, (8, 6, 28), RUBY); w.plate(c + UP * 56 - o * 6, o, W.unit(UP - s * 0.3), (6, 6, 48), GOLD)
    return foot + u * top


def henge(w):
    n = 22; tops = {}
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.86 or k in (2, 14):
            continue
        o = -on_(a, 0, 1)
        tops[k] = stone(w, on_(a, FL, 770), 770 + 26 * math.sin(2 * k), 150, 84, o, W.BLUE, 0.04 * math.sin(5 * k), k % 2 == 0)
    w.part = "stone laid across the top"
    for k in tops:
        if k + 1 in tops and k not in (4, 17):
            a, b = tops[k], tops[k + 1]; d = W.unit(b - a); L = float(np.linalg.norm(b - a)); c = (a + b) / 2 + UP * 40; o = W.unit(np.cross(d, UP))
            for e in (-1, 1):
                w.plate(c + d * L * 0.24 * e, UP, d, (98, 88, L * 0.46), W.BLUE)
    for a, h in ((-math.pi / 2, 1240), (-math.pi / 2 - 0.62, 1120), (-math.pi / 2 + 0.62, 1120)):
        o = -on_(a, 0, 1); s = np.cross(UP, o); T = [stone(w, on_(a, FL, 855) + s * 110 * e, h, 128, 80, o, W.BLUE, 0, e > 0) for e in (-1, 1)]; w.part = "stone laid across the top"
        for e in (-1, 1):
            w.plate((T[0] + T[1]) / 2 + UP * 46 + s * 86 * e, UP, s, (98, 78, 168), W.BLUE)
    w.part = "stone that has fallen over"
    for x, z, g in ((-430.0, 640.0, 0.5), (330.0, 560.0, 2.5), (690.0, 400.0, 1.9)):
        d = on_(g, 0, 1)
        for i in range(4):
            w.plate(np.array([x, FL + 40 + 4 * math.sin(2 * i), z]) + d * (-126 + 84 * i), W.unit(UP + d * 0.05), d, (108 - 5 * i, 70, 81), W.BLUE)


def theatre(w):
    w.part = "curtain"
    n = 44
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > -0.15:
            continue
        for j in range(8):
            y = FL + 80 + 158 * j; R = min(960, math.sqrt(1130 ** 2 - (abs(y) + 80) ** 2)) - 16 * math.cos(math.pi * k); w.plate(on_(a, y, R), W.unit(on_(a, 0, 1) + on_(a + 1.57, 0, 0.35) * (-1) ** k), UP, (math.tau * R / n * 0.95, 9, 152), RUBY)
    w.part = "wall of the theatre"
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) <= -0.15 or math.sin(a) > 0.76:
            continue
        for j in range(8):
            y = FL + 80 + 158 * j; R = min(960, math.sqrt(1130 ** 2 - (abs(y) + 80) ** 2)); w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / n * 0.95, 8, 152), RUBY if j != 4 else JADE)
    w.part = "box at the side"
    for a in (0.10, math.pi - 0.10):
        for y in (330.0,):
            o = -on_(a, 0, 1); s = np.cross(UP, o); c = on_(a, y, 850)
            for i in range(-3, 4):
                q = c + s * 46 * i + o * (62 - 7 * i * i); w.plate(q, W.unit(o + s * 0.28 * i), UP, (47, 16, 96), GOLD); w.plate(q + UP * 58, UP, s, (24, 16, 48), RUBY)
            w.plate(c - UP * 58 + o * 10, UP, s, (120, 16, 300), GOLD)
            for e in (-1, 1):
                for i in range(3):
                    w.plate(c + s * (150 - 18 * i * i) * e + UP * (90 + 70 * i), o, W.unit(UP - s * 0.12 * e * i), (52, 14, 76), RUBY)
    w.part = "tip up seat"
    for r in range(3):
        R = 830 - 92 * r
        for k in range(26):
            a = 0.36 + (math.pi - 0.72) * (k + 0.5) / 26
            x, z = R * math.cos(a), R * math.sin(a)
            if abs(x) < 190 or z < 330 or math.hypot(x + 430, z - 640) < 200 or math.hypot(x - 330, z - 560) < 190 or math.hypot(x - 690, z - 400) < 170 or math.hypot(x - 420, z - 760) < 120:
                continue
            o = -on_(a, 0, 1); y = FL + 34 * (2 - r); w.plate(on_(a, y + 84, R + 24), W.unit(o - UP * 0.15), UP, (58, 14, 88), JADE); w.plate(on_(a, y + 48, R - 4), W.unit(UP + o * 1.2), on_(a + 1.57, 0, 1), (46, 13, 56), JADE)
    w.part = "floor"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 92.0 * i, 92.0 * j
            if math.hypot(x, z) < 860:
                w.plate(np.array([x, FL - 14, z]), UP, Z, (87, 16, 87), JADE if abs(i) < 2 or (i * 7 + j * 3) % 5 == 0 else W.BLUE)


def sale(w):
    w.part = "tall desk"
    c = np.array([230.0, FL, 700.0]); f = W.unit(np.array([-0.35, 0, 0.9])); s = np.cross(UP, f)
    w.plate(c + UP * 118 + f * 0, f, UP, (120, 74, 230), GOLD); w.plate(c + UP * 244, W.unit(UP + f * 0.3), s, (100, 16, 160), GOLD); w.plate(c + UP * 130 + f * 44, f, s, (120, 9, 74), RUBY)
    w.part = "man with a hammer"
    p, fw, u, s2 = man(w, c - f * 96 + UP * 60, f, JADE, 0.80, GOLD, ((0.9, 1.5), (0.7, 0.2)), JADE); q = p(78, 372, 40); w.plate(q, fw, u, (17, 17, 84), GOLD); w.plate(q + u * 46, u, fw, (44, 46, 88), GOLD)
    w.part = "man with his hand up who is looking at it"
    p, fw, u, s2 = man(w, np.array([-130.0, FL, 800.0]), W.unit(np.array([0.45, 0, -0.9])), RUBY, 0.80, GOLD, ((0.1, 2.7), (0.4, 0.1)), JADE); w.ring(p(0, 306, 0), u, 42, 14, 36, 11, JADE); w.plate(p(0, 326, 0), u, fw, (62, 34, 62), JADE)
    w.part = "dining chair"
    for i in range(6):
        c = np.array([420.0 + 74 * (i % 3), FL, 830 - 92.0 * (i // 3) - 54 * (i % 3)]); f = W.unit(np.array([-0.3, 0, 1])); s = np.cross(UP, f); w.plate(c + UP * 66, UP, f, (52, 11, 50), RUBY)
        for a in (-1, 1):
            w.plate(c + s * 22 * a - f * 22 + UP * 78, s, UP, (10, 10, 156), GOLD); w.plate(c + s * 22 * a + f * 21 + UP * 31, s, UP, (10, 10, 60), GOLD)
        for y in (104, 146):
            w.plate(c - f * 22 + UP * y, f, s, (22, 9, 42), GOLD)
    w.plate(np.array([410.0, FL + 100, 890.0]), W.unit(np.array([-0.3, 0, 1])), UP, (32, 6, 48), GOLD)
    w.part = "lady in a hat"
    p, fw, u, s2 = man(w, np.array([-660.0, FL, 470.0]), W.unit(np.array([0.85, 0, 0.35])), GOLD, 0.86, GOLD, ((0.8, 0.9), (0.8, 0.9)), RUBY); w.ring(p(0, 60, 0), u, 66, 104, 13, 12, RUBY); w.ring(p(0, 314, 0), u, 62, 13, 46, 12, RUBY); w.plate(p(0, 336, 0), u, fw, (60, 30, 60), RUBY); w.plate(p(-20, 380, 34), s2, W.unit(u - fw * 0.5), (24, 7, 78), JADE)
    w.part = "man with a catalogue"
    p, fw, u, s2 = man(w, np.array([-330.0, FL, 770.0]), W.unit(np.array([0.6, 0, -0.5])), JADE, 0.74, GOLD, ((0.9, 0.6), (0.9, 0.6)), RUBY); w.plate(p(108, 226, 0), W.unit(fw - u * 0.6), s2, (66, 9, 92), W.BLUE)
    w.part = "sheep"
    for x, z, g in ((60.0, 660.0, 0.4), (-560.0, 330.0, 2.0), (560.0, 250.0, 3.4), (-250.0, 590.0, -0.6)):
        c = np.array([x, FL + 66, z]); f = on_(g, 0, 1); s = np.cross(UP, f)
        for d in W.fibonacci(26):
            w.plate(c + (f * d[0] * 1.45 + UP * d[1] + s * d[2]) * 36, W.unit(f * d[0] / 1.45 + UP * d[1] + s * d[2]), W.unit(np.cross(d, X + UP * 0.3)), (26, 11, 26), W.BLUE)
        w.plate(c + f * 68 + UP * 14, UP, f, (26, 30, 40), RUBY)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + f * 28 * a + s * 15 * b - UP * 46, s, UP, (9, 9, 38), RUBY)
    w.part = "crow"
    c = np.array([-400.0, FL + 104, 662.0]); w.plate(c, W.unit(UP - X * 0.4), X, (24, 26, 58), RUBY); w.plate(c + np.array([32.0, 26, 0]), UP, X, (20, 22, 24), RUBY); w.plate(c + np.array([54.0, 24, 0]), UP, X, (9, 9, 26), GOLD); w.plate(c + np.array([-46.0, 0, 0]), UP, X, (18, 7, 40), RUBY)


def build(w):
    sun(w)
    sale(w)
    henge(w)
    theatre(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sun", "ray of the sun", "upright stone", "ticket", "stone laid across the top", "stone that has fallen over", "curtain", "wall of the theatre", "box at the side", "tip up seat", "floor", "tall desk", "man with a hammer", "man with his hand up who is looking at it", "dining chair", "lady in a hat", "man with a catalogue", "sheep", "crow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Fans", "cytoplasm": ("Petal", "layers"), "sky": "Sittinginfront"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Raccoon", "element": "Mass", "count": 4},
    {"species": "Squirrel", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
