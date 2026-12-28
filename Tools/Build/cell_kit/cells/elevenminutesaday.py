"""A very deep hole with one tree in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "elevenminutesaday"
SEED = 4271
NAME = "It Gets Eleven Minutes a Day"
DESCRIPTION = "A bird dropped a seed down a hole. It was a long way down, and it was wet at the bottom, and quite dark, and there was no wind, and nobody. Any other seed would have thought about it. But at noon the sun goes over the top, and one long beam comes down and walks across the floor, and it is there for eleven minutes. The tree has never missed one. It has no branches at all until half way up, because there was nothing to put them out for. It is a hundred and forty feet high, and as thin as a lamp post, and it has two hundred leaves, and each of them knows exactly where to look. It has got ferns round its feet now, and some parrots. The core is up in the top of it, in the leaves. It is still eleven feet short. It has started to hear some sort of noise from up there, and it thinks that it may be a field."
ORIGIN = {
    "maker": "a hole, a seed and eleven minutes",
    "today": "if there is one bit of sun then you should lean towards it",
    "needs": "the inside of a deep round shaft in banded rock with ledges, a ragged hole at the top with one wide beam of gold light slanting down, one very tall thin tree growing up the middle from a mound of rocks with its roots spread over them, all its leaves in one crown round the core and all tilted at the light, ferns in rings round the foot, parrots flying and looking out of holes, a thread of water falling, long vines, and a tiny person coming down on a rope",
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


SUN = at(1.12, 0.75)                                                 # where the hole is
SHAFT = W.unit(at(1.12, 0.75) * 1090 - np.array([-250.0, -900.0, 260.0]))     # and which way the light comes


def leafy(w, c, n, f, k, t):
    """Each of them knows exactly where to look."""
    s = np.cross(n, f)
    for q, wide in enumerate((22, 36, 34, 18)):
        w.plate(c + f * (25 * q) * k + n * (7 * math.sin(math.pi * q / 3)) * k, W.unit(n + f * 0.18 * (1.5 - q)), f, (wide * k, 6, 24 * k), t)


def tree(w):
    foot = np.array([0.0, -960.0, 0.0])
    w.part = "trunk"                                                 # as thin as a lamp post
    limb(w, [foot + UP * 40, UP * -800 + X * 10, UP * -640, UP * -470], 74, RUBY, 46, taper=lambda t: 1.15 - 0.4 * t)
    w.part = "tag"
    for q in range(5):
        w.ring(UP * (-850 + 82 * q) + X * 4, UP, 96 - 6 * q, 15, 13, 17, GOLD)
    w.part = "bough"                                                 # they come round the core and up
    ends = []
    for k in range(9):
        a = math.tau * k / 9 + 0.17
        pts = [at(la, a + 0.22 * math.sin(2 * la + k)) * r for la, r in ((-1.30, 505), (-0.85, 518), (-0.35, 530), (0.15, 548), (0.55, 580), (0.86, 660))]
        if at(-0.35, a) @ Z > 0.78:
            pts = pts[:3]
        w.rod(pts, 46, 34, 62, RUBY, normal=lambda q: W.unit(q), taper=lambda t: 1.15 - 0.7 * t)
        ends += [(pts[i], a) for i in range(2, len(pts))]
        for i in range(2, len(pts)):
            for e in (-1, 1):
                o = W.unit(pts[i] * 0.6 + np.cross(UP, pts[i]) * 0.7 * e + UP * 120)
                q = pts[i] + o * 118
                w.rod([pts[i], pts[i] + o * 60, q], 18, 16, 52, RUBY, normal=UP, taper=lambda t: 1.1 - 0.5 * t)
                ends.append((q, a + e))
    w.part = "leaf"
    r = np.random.default_rng(4)
    for i, (p, a) in enumerate(ends):
        for q in range(6):
            c = p + r.normal(0, 46, 3)
            c = c * max(1.0, 590 / np.linalg.norm(c))
            if W.unit(c) @ Z > 0.72:
                continue
            n = W.unit(SHAFT + r.normal(0, 0.16, 3))
            f = W.unit(np.cross(n, r.normal(0, 1, 3)))
            leafy(w, c, n, f, 1.15, JADE if (i + q) % 5 else GOLD)
    w.part = "rootfoot"
    for k in range(11):
        o = on_(math.tau * k / 11 + 0.2, 0, 1)
        t = np.cross(UP, o) * (1 if k % 2 else -1)
        w.rod([foot + UP * 130 + o * 74, foot + UP * 74 + o * 150, foot + UP * 60 + o * 240 + t * 30, foot + UP * 96 + o * 340 + t * 70], 38, 34, 62, RUBY, normal=UP, taper=lambda t: 1.2 - 0.8 * t)


def light(w):
    """One long beam comes down and walks across the floor."""
    w.part = "sun"
    t1, t2 = W.tangent_pair(SUN)
    for big, t in ((268, JADE), (214, GOLD), (160, GOLD), (104, W.BLUE), (50, W.BLUE)):
        w.ring(SUN * (1066 + 0.10 * (268 - big)), SUN, big, 12, 48, int(math.tau * big / 60) + 3, t)
    w.part = "beam"
    b1, b2 = W.tangent_pair(SHAFT)
    for k in range(17):
        g = math.tau * k / 17
        o = b1 * math.cos(g) + b2 * math.sin(g)
        for q in range(26):
            p = SUN * 1040 + o * 205 - SHAFT * (20 + 76 * q + 24 * (k % 3))
            if (q + 2 * k) % 5 < 3 and 600 < np.linalg.norm(p) < 1080 and W.unit(p) @ Z < 0.86:
                w.plate(p, o, SHAFT, (11, 7, 70), GOLD)


def rock(w):
    w.part = "ledge"                                                 # banded rock
    for j, y in enumerate((-560.0, -400.0, -170.0, 70.0, 260.0, 470.0, 640.0)):
        R = math.sqrt(1096 ** 2 - y * y)
        n = int(math.tau * R / 98)
        for k in range(n):
            a = math.tau * k / n
            out = 40 + 44 * math.sin(3 * a + 1.7 * j) + 26 * math.sin(7 * a - j)
            p = on_(a, y + 8 * math.sin(4 * a), R - out / 2)
            if out > 22 and W.unit(p) @ Z < 0.88 and W.unit(p) @ SUN < 0.95:
                w.plate(p, UP, on_(a, 0, 1), (92, 34, out + 30), (GOLD, W.BLUE, RUBY, W.BLUE, GOLD, JADE, W.BLUE)[j])
    w.part = "stone"
    for i in range(80):                                              # a mound of rocks
        a, m = 2.39996 * i, 26 + 56 * math.sqrt(i)
        y = -930 + 0.10 * m + 20 * math.sin(3.0 * i)
        if m < 520 and math.hypot(m, y) < 1080:
            w.ring(on_(a, y, m), W.unit(on_(a, 1.0, 0.5 * math.sin(2.0 * i))), 26 + 8 * math.sin(5.0 * i), 38, 26, 6, W.BLUE)
    w.part = "fern"
    for i in range(38):
        a = 2.39996 * i + 0.5
        m = 330 + 62 * math.sqrt(i)
        y = -math.sqrt(1085 ** 2 - m * m) + 20 if m < 1000 else -400
        c = on_(a, y, m)
        if W.unit(c) @ Z > 0.80:
            continue
        u = W.unit(UP * 1.6 - c / 1000)
        t1, t2 = W.tangent_pair(u)
        for k in range(6):
            g = math.tau * k / 6 + i
            o = t1 * math.cos(g) + t2 * math.sin(g)
            w.rod([c, c + u * 74 + o * 34, c + u * 104 + o * 92, c + u * 84 + o * 150], 34, 7, 46, JADE if i % 4 else GOLD, normal=u, taper=lambda t: 0.5 + 0.9 * math.sin(math.pi * min(0.95, t * 0.9 + 0.1)))
    w.part = "vine"
    for i in range(24):
        a = math.tau * i / 24 + 0.1
        d = at(0.86 + 0.12 * math.sin(3.0 * i), a)
        if d @ Z > 0.62 or d @ SUN > 0.93:
            continue
        p = d * 1050
        L = 330 + 170 * math.sin(2.3 * i)
        o = W.unit(np.array([d[0], 0, d[2]]))
        pts = [p, p - UP * L * 0.5 + o * 90, p - UP * L + o * 170]
        w.rod(pts, 13, 13, 60, JADE, normal=o)
        for q in range(5):
            c = pts[0] + (pts[2] - pts[0]) * (0.15 + 0.18 * q)
            e = 1 if q % 2 else -1
            w.plate(c + np.cross(UP, o) * 26 * e, o, W.unit(np.cross(UP, o) * e - UP * 0.6), (24, 6, 42), JADE if i % 3 else RUBY)
    w.part = "fallwater"
    d = at(0.62, 2.75)
    for q in range(17):
        p = np.array([d[0] * 940, 560 - 72.0 * q, d[2] * 940])
        if np.linalg.norm(p) < 1085:
            for x in (-1, 0, 1):
                w.plate(p + np.cross(UP, W.unit(np.array([d[0], 0, d[2]]))) * 17 * x + UP * 22 * (x % 2), W.unit(np.array([d[0], 0, d[2]])), UP, (13, 7, 50), W.BLUE if x else JADE)


def parrot(w, c, f, k, t, fly):
    f = W.unit(f)
    u = W.unit(UP - f * (UP @ f))
    s = np.cross(u, f)
    w.part = "parrot"
    limb(w, [c - f * 40 * k, c, c + f * 36 * k], 22 * k, t, 25 * k)
    ball(w, c + f * 58 * k + u * 10 * k, 19 * k, u, t, 15 * k, 7)
    w.rod([c + f * 76 * k + u * 12 * k, c + f * 88 * k, c + f * 82 * k - u * 16 * k], 12 * k, 12 * k, 17 * k, GOLD if t != GOLD else JADE, normal=u)
    for q in range(3):
        w.rod([c - f * 44 * k, c - f * (130 + 24 * (q == 1)) * k + s * 16 * (q - 1) * k], 13 * k, 6, 44 * k, (JADE, GOLD, JADE)[q] if t == RUBY else RUBY, normal=u)
    for e in (-1, 1):
        for q in range(4):
            root = c + f * (18 - 15 * q) * k + s * 20 * k * e
            tip = root + (s * e * (136 - 16 * q) + u * fly * 60 - f * 24 * q) * k
            w.rod([root, (root + tip) / 2 + u * 9 * k, tip], 21 * k, 6, 42 * k, t if q < 2 else JADE if t != JADE else GOLD, normal=u)


def others(w):
    for i, (la, lo, r) in enumerate(((0.30, 2.28, 800), (0.10, 2.70, 830), (0.46, 3.3, 800), (-0.14, 0.62, 820), (0.05, 4.2, 830), (0.28, 5.4, 820), (-0.34, 2.36, 840))):
        c = at(la, lo) * r
        parrot(w, c, np.cross(UP, c) * (1 if i % 2 else -1) + UP * 100, 1.1, (RUBY, GOLD, RUBY)[i % 3], (0.8, -0.4, 0.3)[i % 3])
    p = SUN * 1040 + X * -90                                         # on a rope
    q = np.array([p[0] * 0.98, 330.0, p[2] * 0.98])
    w.part = "rope"
    w.rod([p, q + UP * 80], 8, 8, 60, W.BLUE, normal=Z)
    person(w, q - UP * 60, UP, W.unit(-q * np.array([1, 0, 1])), GOLD, k=1.7, arms=((1.2, 1.2), (0.6, 0.4)))


def build(w):
    tree(w)
    others(w)
    light(w)
    rock(w)
    w.part = "wall"
    courses(w, lambda d, i, k: W.BLUE, base=1154, tall=86, wide=134, hole=lambda d: d @ SUN > 0.972)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "trunk", "tag", "bough", "leaf", "rootfoot", "sun", "beam", "ledge", "stone", "fern", "vine", "fallwater", "parrot", "rope")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pumice", "membrane": "Hourglasses", "cytoplasm": ("Leaf", "clumps"), "sky": "Clockface"}
FLORA = [
    {"species": "NestFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Maidenhair", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Macaw", "element": "Mass", "count": 4},
    {"species": "Butterfly", "element": "Time", "count": 4},
    {"species": "TreeFrog", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
