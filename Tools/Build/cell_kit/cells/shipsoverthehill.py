"""Constantinople, on a Sunday morning in April 1453, and the harbour is on the other side of a chain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "shipsoverthehill"
SEED = 5286
NAME = "The Ships Came Down the Hill"
DESCRIPTION = "It was the best harbour in the world, and they had a chain across the front of it. Every link was as long as a man. Nothing could get in. The sultan was twenty-one, and he had been looking at the chain for two weeks. Then he looked at the hill. In the night they cut down a wood and laid the logs side by side, for more than a mile, and poured fat on them, sheep fat and ox fat, everything that there was. Then they pulled the ships out of the sea. There were about seventy of them. They put all of the sails up, and there was a bit of a wind, and that helped. Everybody was sitting in their places, and they rowed. They were rowing in the air. There were drums. Men went up and down between the benches with a stick to keep them in time, on the top of a hill, among some trees, with an owl. And in the morning a man on the wall looked at the harbour and thought, those are not ours. The core is the hill. If you cannot go through and you cannot go under then there is generally one more way, and it is always the silly one."
ORIGIN = {
    "maker": "a young man who had looked at a chain for two weeks",
    "today": "if the door is locked then have a look at the hill",
    "needs": "a big round hill with trees on it and a road of logs that goes over it from one side to the other, five ships on the road one after another, tipped the way the hill goes, with their sails full and their oars out rowing in the air, men on ropes pulling in front of each and oxen in pairs, a drummer, the sea at the bottom on one side and the harbour at the bottom on the other, with a chain of huge links on floating logs across the mouth of it, a long city wall with towers going round behind with stripes of brick in it, one man on the wall with his hand up to his eyes, a pot of fat on a fire, an owl in a tree, and a crescent moon",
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



FL = -560.0


# the road goes slantwise over the side of the hill that faces the way in
MID = W.unit(np.array([-0.05, 0.12, 0.99])); DOWN = np.array([0.80, -0.60, 0.11]); DOWN = W.unit(DOWN - MID * float(DOWN @ MID)); SIDE = np.cross(DOWN, MID)


def P(g, h=0.0):
    return (MID * math.cos(g) + DOWN * math.sin(g)) * (512 + h)


def hill(w):
    r = np.random.default_rng(1453); w.part = "round hill"; coat(w, lambda x, y, d: JADE if math.sin(6 * x + 2.5 * math.sin(5 * y)) + 0.7 * math.sin(8 * y + 3 * d[2]) > 0.75 else W.BLUE, 1050, 486, size=(48, 15, 66)); w.part = "tree on the hill"
    for d in W.fibonacci(90):
        if abs(float(d @ SIDE)) < 0.34 and (d @ MID) > -0.7 or r.random() < 0.28:
            continue
        s = W.unit(np.cross(d, X + 0.1 * Z)); w.plate(d * 522, s, d, (12, 12, 40), RUBY)
        for q in range(3):
            w.ring(d * (548 + 21 * q), d, 23 - 7 * q, 19, 10, 7, JADE if q % 2 == 0 else W.BLUE)
    w.part = "owl"; d = W.unit(np.array([0.45, 0.60, 0.65])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); w.plate(d * 512, d, s, (15, 16, 110), RUBY); w.plate(d * 536 + u * 34, d, u, (42, 26, 54), GOLD); w.plate(d * 536 + u * 72, d, u, (44, 26, 25), GOLD)
    for e in (-1, 1):
        w.ring(d * 560 + u * 72 + s * 12 * e, d, 8, 6, 6, 8, W.BLUE); w.plate(d * 536 + u * 98 + s * 16 * e, d, u, (9, 9, 17), GOLD)




def road(w):
    w.part = "road of logs"; n = 118
    for i in range(n):
        g = -2.25 + 4.5 * (i + 0.5) / n; w.plate(P(g), W.unit(P(g)), SIDE, (22, 22, 262 + 16 * (i % 3)), W.BLUE if i % 4 else GOLD)


def ship(w, g, k, T, S):
    """one ship on the road; up is away from the hill, and it goes towards larger g"""
    c = P(g, 14); u = W.unit(c); f = W.unit(DOWN * math.cos(g) - MID * math.sin(g)); s = SIDE; H = c + u * 40 * k
    w.part = "ship on the hill"
    for q in range(8):
        x = -105 + 30 * q; b = (0.45, 0.8, 1, 1, 1, 0.9, 0.62, 0.25)[q]; lift = (26, 8, 0, 0, 0, 3, 14, 34)[q]
        for e in (-1, 1):
            for v in range(2):
                w.plate(H + (f * x + s * e * (36 * b + 5 + 7 * v) + u * (lift - 15 + 30 * v)) * k, W.unit(s * e - u * 0.35 * (1 - v)), f, (29 * k, 9, 29 * k), T if v == 0 else W.BLUE)
        w.plate(H + (f * x + u * (lift - 30)) * k, u, f, (56 * b * k + 8, 10, 29 * k), T)
    w.rod([H + (f * 118 + u * 40) * k, H + (f * 142 + u * 84) * k, H + (f * 132 + u * 108) * k], 13, 13, 30, GOLD, normal=s)
    w.part = "mast"; w.plate(H + (f * 4 + u * 92) * k, s, u, (12, 12, 176 * k), GOLD); w.part = "sail"
    for v in range(4):
        for z in (-1, 0, 1):
            w.plate(H + (f * (22 + 15 * math.sin(math.pi * (v + 0.5) / 4) - 8 * abs(z)) + s * 47 * z * (1.15 - 0.10 * v) + u * (62 + 34 * v)) * k, W.unit(f + s * 0.32 * z), u, (48 * k * (1.15 - 0.10 * v), 8, 33 * k), S)
    w.part = "oar rowing in the air"
    for q in range(6):
        for e in (-1, 1):
            a = H + (f * (-72 + 27 * q) + s * e * 52 + u * 24) * k; b = a + (s * e * 82 + u * (6 + 9 * math.sin(q)) - f * 15) * k; w.rod([a, b], 7, 7, 50, GOLD, normal=u); w.plate(b + W.unit(b - a) * 11, u, W.unit(b - a), (15, 6, 24), RUBY)
    w.part = "man at an oar"
    for q in range(4):
        for e in (-1, 1):
            m = H + (f * (-58 + 34 * q) + s * e * 17 + u * 22) * k; w.plate(m, f, u, (17 * k, 13 * k, 25 * k), (RUBY, JADE)[q % 2]); w.plate(m + u * 21 * k, f, u, (13 * k, 13 * k, 14 * k), GOLD)


def pullers(w, g):
    u = W.unit(P(g)); f = W.unit(DOWN * math.cos(g) - MID * math.sin(g))
    for e in (-1, 1):
        w.part = "rope"; w.rod([P(g - 0.10, 62) + SIDE * 30 * e, P(g + 0.02, 50) + SIDE * 42 * e, P(g + 0.16, 48) + SIDE * 46 * e], 7, 7, 40, W.BLUE, normal=u); w.part = "man pulling"
        for q in range(2):
            c = P(g + 0.03 + 0.075 * q, 12) + SIDE * (64 + 5 * q) * e; b = W.unit(u + f * 0.55); w.plate(c + u * 14 - f * 7, f, u, (17, 13, 27), JADE); w.plate(c + b * 40, W.unit(np.cross(SIDE, b)), b, (26, 16, 31), (W.BLUE, RUBY)[q]); w.plate(c + b * 66, W.unit(np.cross(SIDE, b)), b, (17, 16, 18), GOLD); w.plate(c + b * 78, b, SIDE, (22, 9, 22), W.BLUE)
        w.part = "ox"; c = P(g + 0.215, 12) + SIDE * 32 * e
        for q in range(2):
            w.plate(c + u * 42 + f * (-14 + 29 * q), f, u, (34, 28, 34), RUBY)
        w.plate(c + u * 47 + f * 40, f, u, (24, 21, 26), RUBY); w.plate(c + u * 64 + f * 38, u, SIDE, (8, 8, 44), W.BLUE)
        for x in (-18, 20):
            w.plate(c + u * 13 + f * x, f, u, (22, 9, 24), RUBY)


def water(w):
    r = np.random.default_rng(70)
    for i in range(-10, 11):
        for j in range(-9, 10):
            x, z = 88.0 * i, 92.0 * j + 46 * (i % 2)
            if 0 < x * x + z * z < 900 ** 2:
                w.part = "sea" if x < 0 else "harbour"; w.plate(np.array([x, FL - 14 + 9 * math.sin(0.02 * x + 0.03 * z), z]), W.unit(np.array([0.13 * math.cos(0.02 * x + 0.03 * z), 1, 0.16 * math.sin(0.03 * z)])), Z, (84, 17, 88), W.BLUE if r.random() < 0.88 else JADE)
    w.part = "chain across the harbour"; m = 15
    for i in range(m):
        t = (i + 0.5) / m; c = np.array([70.0 + 40 * math.sin(3 * t), FL + 52 - 30 * math.sin(math.pi * t), 800 - 380 * t]); d = W.unit(np.array([0.1, 0, -1.0])); s = np.cross(UP, d); n = UP if i % 2 else s; v = np.cross(d, n)
        for e in (-1, 1):
            w.plate(c + v * 20 * e, n, d, (12, 13, 40), RUBY)
            w.plate(c + d * 24 * e, n, v, (12, 13, 34), RUBY)
        if i % 3 == 1:
            w.part = "floating log"; w.ring(c - UP * 48, s, 25, 118, 11, 8, GOLD); w.part = "chain across the harbour"


def city(w):
    r = np.random.default_rng(1000); n = 46; R = 905.0
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.70:
            continue
        o = -on_(a, 0, 1); s = np.cross(UP, o); tower = i % 5 == 2; T = 8 if tower else 5; w.part = "tower" if tower else "city wall"
        for q in range(T):
            w.plate(on_(a, FL + 32 + 66 * q, R - (34 if tower else 0)), o, s, (63, 30, math.tau * R / n * (1.0 if tower else 0.97)), RUBY if q % 3 == 2 else W.BLUE)
            if tower:
                for e in (-1, 1):
                    w.plate(on_(a, FL + 32 + 66 * q, R + 10) + s * e * 58, s, o, (63, 14, 62), RUBY if q % 3 == 2 else W.BLUE)
        for e in (-1, 1):
            w.plate(on_(a, FL + 14 + 66 * T, R - (34 if tower else 0)) + s * 33 * e, o, UP, (34, 28, 30), GOLD)
        if tower and i % 10 == 2:
            w.part = "flag"; p = on_(a, FL + 66 * T, R - 20); w.plate(p + UP * 60, o, UP, (9, 9, 116), GOLD); w.plate(p + UP * 96 + s * 34, o, s, (38, 7, 60), JADE)
    w.part = "man on the wall with a hand to his eyes"; a = 0.42; c = on_(a, FL + 336, 880); man(w, c, -on_(a, 0, 1), JADE, 0.92, GOLD, ((0.55, 1.0), (0.2, -0.6)), RUBY); w.ring(c + UP * 206, UP, 17, 16, 10, 8, W.BLUE)


def shore(w):
    c = np.array([-330.0, FL, 690.0]); w.part = "beach"
    for i in range(4):
        for j in range(3):
            w.plate(c + np.array([-110.0 + 76 * i, 6, -90 + 80 * j]), UP, Z, (73, 18, 77), GOLD)
    w.part = "pot of fat"; p = c + np.array([-40.0, 16, 30]); w.ring(p + UP * 58, UP, 36, 46, 11, 11, RUBY); w.ring(p + UP * 84, UP, 42, 9, 11, 11, RUBY); w.plate(p + UP * 66, UP, X, (48, 9, 48), W.BLUE)
    for q in range(8):
        g = math.tau * q / 8; w.plate(p + on_(g, 16, 23), on_(g, 0, 1), W.unit(UP - on_(g, 0, 0.3)), (15, 8, 34), GOLD)
    man(w, p + np.array([88.0, 0, -8]), -X, W.BLUE, 0.7, GOLD, ((0.7, 0.2), (0.7, 0.1)), RUBY); w.rod([p + UP * 78, p + np.array([50.0, 118, 0])], 8, 8, 30, GOLD, normal=Z)
    w.part = "drummer"; p = c + np.array([-120.0, 16, 60]); man(w, p, W.unit(np.array([0.4, 0, 1.0])), JADE, 0.74, GOLD, ((0.6, 0.6), (0.6, -0.1)), W.BLUE); d = p + np.array([26.0, 72, 64]); w.ring(d, UP, 33, 44, 10, 11, RUBY); w.plate(d + UP * 20, UP, X, (46, 7, 46), W.BLUE)
    w.part = "crescent moon"; m = np.array([-560.0, 560.0, 250.0])
    for i in range(15):
        g = 0.75 + (math.tau - 1.5) * i / 14; b = 34 * math.sin(math.pi * (i + 0.6) / 15.2); v = X * math.cos(g) + UP * math.sin(g); w.plate(m + v * (82 - b * 0.4), Z, v, (32, 13, 11 + b), GOLD)


def build(w):
    road(w)
    for i, g in enumerate((-1.72, -0.86, 0.0, 0.86, 1.72)):
        ship(w, g, 1.42, RUBY, (GOLD, JADE, GOLD, JADE, GOLD)[i])
        if i < 4:
            pullers(w, g + 0.40)
    hill(w)
    shore(w)
    city(w)
    water(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "round hill", "tree on the hill", "owl", "road of logs", "ship on the hill", "mast", "sail", "oar rowing in the air", "man at an oar", "rope", "man pulling", "ox", "sea", "harbour", "chain across the harbour", "floating log", "city wall", "tower", "flag", "man on the wall with a hand to his eyes", "beach", "pot of fat", "drummer", "crescent moon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Galleon", "cytoplasm": ("Regattaday", "streams"), "sky": "Lighthouses"}
FLORA = [
    {"species": "Conifer", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.3},
    {"species": "Edelweiss", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Mistletoe", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swan", "element": "Mass", "count": 4},
    {"species": "Stag", "element": "Time", "count": 4},
    {"species": "Kingfisher", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
