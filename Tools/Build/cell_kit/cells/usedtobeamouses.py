"""A round hole in a bank with moss in it, that has had two owners."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "usedtobeamouses"
SEED = 4567
NAME = "It Used to Be a Mouse's"
DESCRIPTION = "There was a mouse, and she made it very nice, and then she went to live with her sister. It still smells of her a bit. That is what the queen liked. She had been under the snow by herself since October, and she flew along that bank for nine days with her nose down, looking in at every hole. Most of them were just holes. This one had moss in, and some sheep, and half a letter. So she shut the door and made a pot out of wax, and filled it up with honey, and sat down on her first eggs like a hen. She shivers, to keep them warm. She can reach the pot from where she is sitting. It is the size of a thimble and it is all there is, and it is raining. The core is the ball of eggs that she is sitting on. It is just getting to the interesting part. Somebody inside it has said, are we there yet, in a very small buzz."
ORIGIN = {
    "maker": "moss, wool, wax and half a letter",
    "today": "if somebody has moved out then the house is still warm",
    "needs": "a round room lined with curls of moss and tufts of wool, a lumpy ball of wax cells in the middle with lids on, an enormous furry queen bumblebee sitting on top of it with stripes and folded wings, round pots of honey with open mouths, a hole for a door with grass across it and rain outside, half a letter with writing on, a mouse's old button and a hazelnut with a hole in it, roots coming through, and three new bees who are still wet and rather pale",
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


def brood(w):
    """Are we there yet."""
    w.part = "wax"
    F = [d for d in W.fibonacci(62)]
    for i, d in enumerate(F):
        if d @ W.unit(np.array([0, 0.9, 0.5])) > 0.90:
            continue
        a, b = W.tangent_pair(d)
        k = 1.0 + 0.16 * math.sin(2.7 * i)
        t = (GOLD, GOLD, RUBY, GOLD, W.BLUE)[i % 5]
        for q, (R, h) in enumerate(((112, 0), (96, 38), (66, 66), (30, 80))):
            m = max(6, int(math.tau * R * k / 42))
            for z in range(m):
                g = math.tau * (z + 0.5 * (q % 2)) / m
                o = a * math.cos(g) + b * math.sin(g)
                w.plate(d * (452 + h * k) + o * R * k, W.unit(o * (1.1 - 0.32 * q) + d * (0.15 + 0.3 * q)), np.cross(d, o), (40, 14, math.tau * R * k / m * 0.93), t if q != 1 else (GOLD if t is not GOLD else W.BLUE))
        if i % 7 == 3 or d @ FACE > 0.92:                            # somebody looking out
            w.part = "grub"
            w.ring(d * (458 + 88 * k), d, 27, 18, 13, 8, JADE)
            for e in (-1, 1):
                w.plate(d * (470 + 88 * k) + a * 12 * e, d, b, (10, 13, 15), RUBY)
            w.part = "wax"


def bee(w, c, up, f, k, fresh=False):
    """Like a hen."""
    p, f, u, s = loose(c, up, f)
    w.part = "queen"
    def fur(q, R, a_, b_, bands):
        n = int(5.2 * R * R / 520 / k / k) + 20
        for i in range(n):
            y = 1 - 2 * (i + 0.5) / n
            g = 2.39996 * i
            d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
            v = f * d[0] * a_ + u * d[1] * b_ + s * d[2] * b_
            nn = W.unit(f * d[0] / a_ + u * d[1] / b_ + s * d[2] / b_)
            w.plate(q + v * R, W.unit(nn - f * 0.35), W.unit(-f - nn * (-f @ nn) + 1e-3 * u), (24 * k, 12 * k, 36 * k), bands(d[0]))
    fur(p(-116 * k, 26 * k), 96 * k, 1.35, 1.0, (lambda x: W.BLUE) if fresh else (lambda x: W.BLUE if x < -0.62 else RUBY if x < -0.05 else GOLD if x < 0.45 else RUBY))
    fur(p(52 * k, 40 * k), 78 * k, 1.0, 1.0, (lambda x: W.BLUE if x < 0 else JADE) if fresh else (lambda x: RUBY if x < 0.25 else GOLD))
    w.part = "bhead"
    h = p(148 * k, 16 * k)
    for i in range(30):
        y = 1 - 2 * (i + 0.5) / 30
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        w.plate(h + d * 42 * k, d, W.tangent_pair(d)[0], (24 * k, 11 * k, 27 * k), RUBY if not fresh else W.BLUE)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(h + (f * 0.45 + s * 0.85 * e + u * 0.2) * 60 * k, W.unit(f * 0.4 + s * e), u, (26 * k, 12 * k, 44 * k), JADE)
        w.part = "feeler"
        w.rod([h + f * 34 * k + s * 14 * e * k + u * 24 * k, h + f * 62 * k + s * 40 * e * k + u * 66 * k, h + f * 122 * k + s * 56 * e * k + u * 52 * k], 9 * k, 9 * k, 34 * k, GOLD, normal=u)
        w.part = "wing"
        a = p(34 * k, 112 * k, 36 * e * k)
        for q, (L, x) in enumerate(((300, 0.20), (210, 0.52))):
            o = W.unit(-f + s * e * x + u * 0.14)
            v = np.cross(u, o)
            for z in range(-1, 2):
                for j in range(4):
                    y = (j + 0.5) / 4
                    wd = L * 0.17 * math.sin(math.pi * min(1, 0.18 + 0.75 * y)) * k
                    w.plate(a + o * L * y * k + v * z * wd * 1.03 - u * 16 * q * k, W.unit(u + v * 0.08 * z), o, (wd * 0.95, 7, L / 4 * 0.92 * k), JADE if (z + j) % 2 else W.BLUE)
        w.part = "bleg"
        for q, x in enumerate((92, 40, -20)):
            g = p(x * k, -16 * k, 48 * e * k)
            w.rod([g, g + s * 62 * e * k + u * 14 * k + f * (26 - 26 * q) * k, g + s * 96 * e * k - u * 74 * k + f * (40 - 44 * q) * k], 15 * k, 13 * k, 38 * k, RUBY if not fresh else W.BLUE, normal=f)


def pot(w, c, n, k, full):
    a, b = W.tangent_pair(n)
    w.part = "pot"
    for q, (R, h) in enumerate(((38, 0), (62, 28), (70, 62), (60, 96), (42, 122))):
        m = max(7, int(math.tau * R * k / 38))
        for z in range(m):
            g = math.tau * (z + 0.5 * (q % 2)) / m
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(c + n * h * k + o * R * k, W.unit(o + n * (0.35 * (q - 2))), np.cross(n, o), (33 * k, 13, math.tau * R * k / m * 0.92), GOLD if q % 2 else RUBY)
    if full:
        w.part = "honey"
        for z in range(6):
            o = a * math.cos(1.05 * z) + b * math.sin(1.05 * z)
            w.plate(c + n * 104 * k + o * 20 * k, n, o, (22 * k, 11, 30 * k), JADE)


def room_(w):
    r = np.random.default_rng(21)
    w.part = "moss"                                                  # curls of moss
    for i in range(230):
        y = 1 - 2 * (i + 0.5) / 230
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        if d @ Z > 0.86:
            continue
        a, b = W.tangent_pair(d)
        h = r.uniform(0, math.tau)
        o, v = a * math.cos(h) + b * math.sin(h), -a * math.sin(h) + b * math.cos(h)
        L = r.uniform(60, 105)
        c = d * 1090
        w.rod([c, c + o * L * 0.7 - d * L * 0.5, c + o * L * 1.2 - d * L * 1.0 + v * L * 0.3, c + o * L * 0.9 - d * L * 1.45 + v * L * 0.7], 19, 15, L * 0.55, (JADE, JADE, W.BLUE, JADE, GOLD)[i % 5], normal=v, taper=lambda t: 1.25 - 0.8 * t)
    w.part = "wool"
    for i in range(15):
        d = at(-0.5 + 1.2 * ((i * 0.618) % 1), 2.39996 * i + 1.1)
        if d @ Z > 0.80:
            continue
        a, b = W.tangent_pair(d)
        c = d * 1010
        for k in range(20):
            g = 0.62 * k
            R = 10 + 3.4 * k
            q = c + (a * math.cos(g) + b * math.sin(g)) * R - d * 20 * math.sin(0.9 * k)
            w.plate(q, -d, W.unit(-a * math.sin(g) + b * math.cos(g)), (14, 13, 0.62 * R + 13), W.BLUE if i % 2 else RUBY)
    w.part = "root"
    for i in range(16):
        a, R = 2.39996 * i, 330 + 480 * ((i * 0.618) % 1)
        if R * math.sin(a) > 430:
            continue
        t = on_(a, math.sqrt(1096 ** 2 - R * R), R)
        w.rod([t, t - UP * 120 + X * 30 * math.sin(i), t - UP * 230 + Z * 40 * math.cos(2 * i), t - UP * 330 + X * 50 * math.cos(i)], 26, 22, 54, RUBY if i % 2 else GOLD, normal=Z, taper=lambda q: 1.25 - 1.0 * q)
    p, f, u, s = loose(np.array([-440.0, -560.0, 600.0]), W.unit(np.array([0.36, 0.72, 0.58])), np.array([0.9, -0.1, 0.1]))
    w.part = "letter"                                                # half a letter
    for x in range(-2, 3):
        for y in range(-2, 3):
            if x + y * 0.5 > 2:
                continue
            w.plate(p(46 * x, 5 * math.sin(1.4 * x + y), 42 * y), W.unit(u + f * 0.1 * math.cos(1.4 * x)), f, (39, 8, 43), W.BLUE)
    w.part = "ink"
    for y in range(-2, 3):
        for x in range(-4, 4 - max(0, y)):
            if (x * 3 + y) % 5:
                w.plate(p(22 * x, 13, 42 * y + 5 * math.sin(2 * x)), u, W.unit(f + s * 0.5 * (-1) ** x), (6, 7, 18), RUBY)
    c, n = np.array([380.0, -600.0, 620.0]), W.unit(np.array([-0.25, 0.75, 0.6]))
    w.part = "button"
    w.ring(c, n, 66, 16, 26, 16, RUBY)
    w.ring(c, n, 34, 12, 34, 9, GOLD)
    a, b = W.tangent_pair(n)
    for q in range(4):
        g = math.tau * q / 4
        w.ring(c + n * 10 + (a * math.cos(g) + b * math.sin(g)) * 20, n, 6, 8, 6, 6, JADE)


def build(w):
    brood(w)
    bee(w, np.array([20.0, 560.0, 330.0]), W.unit(np.array([0, 0.9, 0.42])), W.unit(X * 0.95 + Z * 0.2 - UP * 0.12), 1.35)
    for i, (c, f) in enumerate(((np.array([-480.0, 60.0, 560.0]), X), (np.array([530.0, -170.0, 540.0]), -X), (np.array([560.0, 300.0, 330.0]), -X + Z))):
        bee(w, c, UP, W.unit(f + Z * 0.5), 0.62, True)
    for c, k, full in ((np.array([-230.0, -640.0, 640.0]), 1.25, True), (np.array([140.0, -650.0, 640.0]), 1.0, True), (np.array([-660.0, -420.0, 330.0]), 1.2, False), (np.array([680.0, -430.0, 200.0]), 1.3, True)):
        pot(w, c, W.unit(UP - c * np.array([1, 0, 1]) / 1500), k, full)
    room_(w)
    w.part = "earth"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wax", "grub", "queen", "bhead", "eye", "feeler", "wing", "bleg", "pot", "honey", "moss", "wool", "root", "letter", "ink", "button")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nest", "membrane": "Wheat", "cytoplasm": ("Crumbs", "braid"), "sky": "Burrow"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
