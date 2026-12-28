"""Thirty metres under the front room of an ordinary house, in the hills in the north of Italy."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "dugitatnight"
SEED = 5215
NAME = "What Did You Think That All the Buckets Were For"
DESCRIPTION = "One night in August they saw a falling star, and they took it as a yes. So they started to dig. There were ten or twelve of them, and one of them sold insurance. They had a hammer and a pick and some buckets, and they dug in the side of the hill, in fours, all night, and played loud music so that the people next door would not hear. Not one of them had ever built anything. They did it for sixteen years. They told nobody. They did not ask if they could, because the answer would have been no. Then somebody fell out with somebody, and one morning there were three policemen at the door and a man from the court, and they said, show us this temple or we will blow up the hill. So a man opened a very small door, and they went along a passage, and they went in. There is a hall of water and a hall of mirrors and a hall of the earth. There are eight pillars covered in gold. There is a ceiling of coloured glass that is one of the biggest in the world, and every bit of it was carried down past the sofa. The policemen did not say anything for a while. One of them was crying. The man from the court went upstairs to use the telephone, and asked how you go about keeping it. The core is the ceiling, and all of the bits that were left over."
ORIGIN = {
    "maker": "twelve people, in the evenings",
    "today": "if the neighbours ask then you are putting in a cellar",
    "needs": "a round hall deep down in the rock, eight fat pillars with gold tops and pictures winding up them, a great ball of coloured glass in the middle, petals and stars and suns with dark lead between, a floor like a wheel made of small stones, painted walls with trees and birds on, a small door that looks like a bit of the wall and three policemen in it with their mouths open, somebody still digging in a hole in the corner, a row of buckets going up a rope one after another, and right at the top, through a hole in the roof, the bottom of an ordinary front room, with a sofa, a lamp, and somebody's feet in slippers",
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


def glass(w):
    """a dome of coloured glass, all the way round: a flower that opens towards you, and another behind"""
    side = np.cross(UP, FACE)
    w.part = "coloured glass"
    for d in W.fibonacci(2400):
        z = float(d @ FACE); a = math.atan2(float(d @ UP), float(d @ side)); th = math.acos(max(-1.0, min(1.0, abs(z)))); p = 8 * a / math.tau
        if abs(th - 0.22) < 0.022 or abs(th - 1.50) < 0.03:
            continue
        petal = abs((p % 1) - 0.5) * 2; edge = 1 - ((th - 0.74) / 0.52) ** 2
        if th < 0.22:
            t = GOLD
        elif th < 1.26 and edge > 0 and petal < math.sqrt(edge) * 0.80:
            t = RUBY if int(p // 1) % 2 else GOLD
        else:
            t = JADE
        g = W.unit(np.cross(d, FACE) + 1e-3 * X); w.plate(d * 484, d, g, (43, 12, 43), t)
    w.part = "lead between the glass"
    for e in (-1, 1):
        for k in range(8):
            for sgn in (-1, 1):
                pts = []
                for i in range(15):
                    th = 0.22 + 1.04 * i / 14; edge = max(0.0, 1 - ((th - 0.74) / 0.52) ** 2); a = math.tau * (k + 0.5 + sgn * 0.42 * math.sqrt(edge)) / 8; o = side * math.cos(a) + UP * math.sin(a); pts.append(W.unit(FACE * e * math.cos(th) + o * math.sin(th)) * 508)
                for i in range(14):
                    c = (pts[i] + pts[i + 1]) / 2; v = pts[i + 1] - pts[i]; L = float(np.linalg.norm(v)); w.plate(c, W.unit(c), v / L, (17, 24, L * 0.96), W.BLUE)
    w.part = "golden ring"
    for th, wd in ((0.22, 30), (1.50, 34), (math.pi - 0.22, 30)):
        w.ring(FACE * 512 * math.cos(th), FACE, 512 * math.sin(th), wd, 24, max(12, int(math.tau * 512 * math.sin(th) / 44)), GOLD)
    w.part = "star in the middle"
    for k in range(16):
        a = math.tau * k / 16; o = side * math.cos(a) + UP * math.sin(a); L = 76 if k % 2 else 48; w.plate(FACE * 520 + o * (22 + L / 2), FACE, o, (17, 22, L), RUBY if k % 2 else JADE)


def hall(w):
    n = 46
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.76:
            continue
        for j in range(11):
            th = -0.60 + 0.135 * j; R = 1078 * math.cos(th); y = 1078 * math.sin(th); w.part = "painted wall"
            door = abs(k - 27) < 2 and j < 4
            if door:
                continue
            tree = (k % 6) in (2, 3) and 1 < j < 5; top = (k % 6) in (1, 2, 3, 4) and 4 < j < 8 and ((k % 6 in (2, 3)) or j < 7)
            w.plate(on_(a, y, R), W.unit(o * math.cos(th) + UP * math.sin(th)), W.unit(UP * math.cos(th) - o * math.sin(th)), (math.tau * R / n * 0.95, 14, 138), JADE if top else W.BLUE)
            if tree and k % 6 == 2:
                w.part = "painted tree"; w.plate(on_(a + 0.068, y, R - 26), o, UP, (40, 12, 134), RUBY)
            if top and (k * 5 + j) % 4 == 0:
                w.part = "painted bird"; c = on_(a, y, R - 30); s = np.cross(UP, o)
                for e in (-1, 1):
                    w.plate(c + s * 24 * e, o, W.unit(s * e + UP * 0.6), (18, 9, 48), GOLD)
    w.part = "stone floor like a wheel"
    for q, R in enumerate(range(70, 860, 78)):
        m = 12 * max(1, int(math.tau * R / 12 / 84))
        for k in range(m):
            a = math.tau * (k + 0.5) / m; spoke = (12 * a / math.tau) % 1; t = GOLD if abs(spoke - 0.5) < 0.18 and q % 3 != 1 else (RUBY if q % 3 == 1 else W.BLUE); w.plate(on_(a, FL - 14, R), UP, on_(a, 0, 1), (math.tau * R / m * 0.93, 14, 72), t)


def pillars(w):
    for q in range(8):
        a = math.pi / 2 + 0.74 + (math.tau - 1.48) * q / 7
        R = 770; w.part = "fat pillar"
        for j in range(14):
            y = FL + 62 + 88 * j
            if math.hypot(y + 40, R + 62) > 1120:
                break
            for i in range(9):
                g = math.tau * i / 9; o = on_(g, 0, 1); wind = (i - 2 * j) % 9; w.plate(on_(a, y, R) + o * 58, o, UP, (39, 14, 84), RUBY if wind == 0 else (JADE if wind == 4 else W.BLUE))
        top = FL + 62 + 88 * j - 20; w.part = "gold top"
        for h, rr in ((0, 74), (26, 92), (52, 110)):
            w.ring(on_(a, top - 40 + h, R), UP, rr, 22, 26, 11, GOLD)
        w.ring(on_(a, FL + 12, R), UP, 84, 26, 26, 11, GOLD)


def secrets(w):
    w.part = "small door that looks like the wall"
    a = math.tau * 27.5 / 46; o = on_(a, 0, 1); s = np.cross(UP, o); b = on_(a, 0, 925)
    for j in range(5):
        w.plate(np.array([b[0], -575 + 62 * j, b[2]]) + s * 200 - o * 60, W.unit(s + o * 0.5), UP, (120, 14, 58), W.BLUE)
        for e in (-1, 1):
            w.plate(np.array([b[0], -575 + 62 * j, b[2]]) + s * 128 * e, o, UP, (24, 30, 58), GOLD)
    w.part = "policeman with an open mouth"
    for q, (x, z, g) in enumerate(((-640, 480, 2.3), (-500, 600, 2.0), (-790, 330, 2.6))):
        f = W.unit(np.array([0.7, 0, 0.55 - 0.3 * q])); p, f, u, s = man(w, np.array([float(x), FL, float(z)]), f, JADE, 0.80 + 0.05 * (q % 2), GOLD, ((0.3, -1.1), (0.4, -1.0)) if q != 1 else ((0.35, 0.55), (0.4, -1.0)), JADE); w.ring(p(0, 324, 0), u, 38, 14, 18, 10, RUBY); w.plate(p(4, 340, 0), u, f, (70, 14, 70), RUBY); w.plate(p(50, 274, 0), f, u, (22, 14, 26), RUBY)
    w.part = "somebody still digging"
    p, f, u, s = man(w, np.array([600.0, FL, 480.0]), W.unit(np.array([0.8, 0, -0.4])), RUBY, 0.84, GOLD, ((0.8, 0.8), (0.8, 0.6)), W.BLUE); w.rod([p(70, 300, 0), p(150, 220, 0)], 15, 15, 40, JADE, normal=s)
    for i in range(5):
        t = (i - 2) / 2; w.plate(p(150, 222, 0) + (f * 0.6 + u * 0.8) * 42 * t, s, W.unit(f * 0.6 + u * 0.8), (20 - 8 * abs(t), 16, 40), GOLD)
    r = np.random.default_rng(3)
    for i in range(34):
        g = r.uniform(0, math.tau); h = r.uniform(0, 1); w.plate(np.array([740.0, FL + 8 + 80 * h, 330.0]) + on_(g, 0, 90 * (1 - h)), W.unit(r.normal(size=3)), W.unit(np.cross(UP, r.normal(size=3))), (34, 28, 36), W.BLUE)
    w.part = "bucket going up"
    for q in range(8):
        y = -590 + 165 * q; x = 540 - 0.10 * (y + 590); c = np.array([x, float(y), -120.0 + 0.0 * q])
        if float(np.linalg.norm(c)) > 1080 or float(np.linalg.norm(c)) < 560:
            continue
        for i in range(8):
            g = math.tau * i / 8; w.plate(c + on_(g, 0, 32), on_(g, 0, 1), W.unit(UP + on_(g, 0, 0.18)), (25, 9, 56), GOLD if q % 2 else RUBY)
        w.plate(c + UP * 84, X, UP, (8, 8, 106), JADE)
    w.part = "front room that is still up there"
    Y = 900.0
    for i in range(-5, 6):
        for j in range(-5, 5):
            c = np.array([76.0 * i, Y, 76.0 * j])
            if float(np.linalg.norm(c)) < 1040 and not (i in (3, 4) and j in (-2, -1)):
                w.plate(c, UP, X, (71, 14, 71), RUBY if (i + j) % 2 else GOLD)
    for i in range(-2, 3):
        w.plate(np.array([-120.0 + 58 * i, Y + 44, 40.0]), UP, X, (56, 46, 88), JADE); w.plate(np.array([-120.0 + 58 * i, Y + 92, -14.0]), Z, X, (76, 24, 56), JADE)
    for e in (-1, 1):
        w.plate(np.array([-120.0 + 164 * e, Y + 62, 30.0]), X, Z, (74, 30, 100), JADE)
        w.plate(np.array([-150.0 + 30 * e, Y + 18, 118.0]), UP, Z, (24, 18, 56), GOLD)
    w.rod([np.array([170.0, Y + 8, 0.0]), np.array([170.0, Y + 130, 0.0])], 12, 12, 40, GOLD, normal=X); w.ring(np.array([170.0, Y + 146, 0.0]), UP, 40, 46, 10, 9, RUBY)


def build(w):
    glass(w)
    hall(w)
    pillars(w)
    secrets(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "coloured glass", "lead between the glass", "golden ring", "star in the middle", "painted wall", "painted tree", "painted bird", "stone floor like a wheel", "fat pillar", "gold top", "small door that looks like the wall", "policeman with an open mouth", "somebody still digging", "bucket going up", "front room that is still up there")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Masonry", "cytoplasm": ("Petal", "rings"), "sky": "Whichwayisit"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Harvestman", "element": "Time", "count": 4},
    {"species": "Firefly", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
