"""The inside of one bamboo, in a wood that has got about a million of them."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "breathein"
SEED = 3947
NAME = "We All Said No"
DESCRIPTION = "First there was a beetle. It bit a slit in the side, and laid an egg, and went off, and it has never been thanked. The slit is as wide as a pencil. You have to be quite flat. They are bats, and they are as big as a bumblebee, and they have got a flat head, on purpose, and little sticky pads on their thumbs like a suction hook in a bathroom. There are forty-one of them in here. It is smooth all the way up. They hold on to the wall, and then they hold on to each other, and then somebody else comes in and says is there room, and they all say no, and then there is. It smells of hot green tea and of bat. The core is the one in the middle. It has got no wall of its own and it has never once been cold."
ORIGIN = {
    "maker": "one beetle, one bamboo and forty-one very flat bats",
    "today": "if everybody breathes in then there is room for one more",
    "needs": "the inside of a bamboo stem, smooth and round and as tall as a tower, with fibres running all the way up, a floor and a ceiling where the joints are, one tall narrow slit with daylight in it, tiny flat bats holding on to the wall and to each other in heaps, a beetle, a bat squeezing in sideways, and bamboo leaves outside",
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


TOP, BOTTOM = 760.0, -720.0
TUBE = 850.0


def on(lo, y, r=TUBE):
    return np.array([r * math.cos(lo), y, r * math.sin(lo)])


def bat(w, c, out, up, k, coat, wings=0.25, look=None):
    """As big as a bumblebee. Its back is to you, and it holds on to whatever is on the other side. wings = 0 shut, 1 spread."""
    p0, f, u, s = loose(c, up, W.unit(np.cross(np.cross(up, out), up)))
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "bat"
    ball(w, p(0, 0), 34 * k, u, coat, 20 * k, 11, tall=1.15)
    other = GOLD if coat != GOLD else RUBY
    w.part = "head"
    ball(w, p(8, 50), 25 * k, u, coat, 16 * k, 10, tall=0.8)
    for e in (-1, 1):
        w.rod([p(3, 64, 17 * e), p(4, 84, 26 * e), p(4, 98, 27 * e)], 23 * k, 10 * k, 17 * k, other, normal=f, taper=lambda t: 1.1 - 0.6 * t)
        w.plate(p(33, 54, 11 * e), f, u, (9 * k, 7 * k, 9 * k), W.BLUE)
    w.plate(p(35, 43), f, u, (9 * k, 8 * k, 15 * k), other)
    w.part = "wing"
    for e in (-1, 1):
        for q in range(4):
            a = p(-2, 34 - 25 * q, (41 + 3 * q) * e)
            v = W.unit(s * e * (0.8 + wings) - u * (0.35 + 0.28 * q))
            w.rod([a, a + v * (58 - 7 * q + 50 * wings) * k], 21 * k, 9 * k, 29 * k, other if q % 2 == 0 else coat, normal=f, taper=lambda t: 1.0 - 0.35 * t)
        w.part = "pad"
        w.ring(p(-26, 42, 36 * e), f, 9 * k, 9 * k, 8 * k, 7, JADE if coat != JADE else GOLD)
        w.part = "wing"


def heap(w):
    """They hold on to the wall, and then they hold on to each other."""
    r = np.random.default_rng(12)
    spots = []
    for lo0, y0, n in ((0.25, 130, 7), (2.80, -120, 7), (3.55, 330, 6), (5.75, -330, 6), (2.35, 420, 4), (0.75, -390, 4)):
        m = 0
        for q in range(n):
            row = 0
            while m + row + 1 <= q:
                row += 1
                m += row
            m = 0
            i = q
            row = 0
            while i > row:
                i -= row + 1
                row += 1
            spots.append((lo0 + (i - row / 2) * 0.25, y0 + 150 - 172 * row, q))
    for lo, y, q in spots:
        c = on(lo, y, TUBE - 62)
        if not 560 < np.linalg.norm(c) < 1050:
            continue
        o = -W.unit(np.array([c[0], 0.0, c[2]]))
        tilt = r.normal(0, 0.16)
        bat(w, c, o, W.unit(UP + np.cross(UP, o) * tilt), 1.08, (RUBY, GOLD, RUBY, JADE)[(q * 3 + int(lo * 4)) % 4], 0.05 + 0.2 * r.random())


def slit(w):
    """You have to be quite flat."""
    w.part = "slit"
    for e in (-1, 1):
        pts = [on(-math.pi / 2 + e * (0.052 + 0.055 * math.sin(math.pi * t)), 330 - 620 * t, TUBE - 14) for t in np.linspace(0, 1, 15)]
        w.rod(pts, 40, 40, 46, GOLD, normal=lambda q: -W.unit(q * np.array([1, 0.01, 1])))
    bat(w, on(-math.pi / 2, 40, TUBE - 105), Z, W.unit(UP * 0.6 + X), 1.45, JADE, 0.0)
    w.part = "beetle"                                                # it has never been thanked
    c = on(-math.pi / 2 + 0.36, 270, TUBE - 34)
    o = -W.unit(c * np.array([1, 0.01, 1]))
    s = np.cross(UP, o)
    for q in range(5):
        for e in (-1, 1):
            w.plate(c - UP * (q * 30 - 40) + s * 17 * e * (1 - 0.07 * abs(q - 1)) + o * 10, W.unit(o + s * 0.5 * e), UP, (32, 15, 28), RUBY if q else GOLD)
    for e in (-1, 1):
        for q in range(3):
            limb(w, [c - UP * (36 * q - 28) + s * 30 * e, c - UP * (36 * q - 44) + s * 66 * e, c - UP * (36 * q - 12) + s * 82 * e], 7, GOLD, 24)
        limb(w, [c + UP * 58 + s * 9 * e, c + UP * 112 + s * 42 * e, c + UP * 130 + s * 82 * e], 6, GOLD, 24)
    w.part = "leaf"
    for q in range(6):
        a = -math.pi / 2 + (q - 2.5) * 0.09
        b = on(a, 420 - 120 * q, 985)
        d = W.unit(np.array([0.7 * (1 if q % 2 else -1), -0.5, 0.0]))
        w.rod([b - d * 90, b, b + d * 100], 38, 11, 48, JADE, normal=Z, taper=lambda t: 0.35 + 0.9 * math.sin(math.pi * min(0.95, t + 0.08)))


def stem(w):
    """It is smooth all the way up."""
    w.part = "stem"
    n = 62
    for k in range(n):
        lo = math.tau * k / n
        if abs((lo - math.pi / 2 + math.pi) % math.tau - math.pi) < 0.46:
            continue
        gap = abs((lo + math.pi / 2 + math.pi) % math.tau - math.pi)
        o = np.array([math.cos(lo), 0, math.sin(lo)])
        t = GOLD if k % 9 == 4 else W.BLUE
        y = BOTTOM + 30 + (k % 3) * 34
        while y < TOP - 40:
            if not (gap < 0.12 and -340 < y < 380):
                c = o * TUBE + UP * y
                w.plate(c, -o, UP, (math.tau * TUBE / n * 0.94, 16, 106), t)
            y += 112
    w.part = "joint"
    for y, e in ((TOP, -1), (BOTTOM, 1)):
        for j, r in enumerate((TUBE - 26, TUBE - 88)):
            w.ring(UP * (y + 22 * j * -e * -1), UP, r, 46, 54, 54 - 4 * j, RUBY if j == 0 else GOLD, face="axis")
        w.part = "node"
        for r in range(1, 8):
            m = 6 * r
            for k in range(m):
                a = math.tau * (k + 0.5 * (r % 2)) / m
                q = np.array([r * 98 * math.cos(a), y - e * 70 * (1 - (r / 8) ** 2), r * 98 * math.sin(a)])
                w.plate(q, UP, W.unit(q * np.array([1, 0, 1])), (96, 18, 92), JADE if r % 3 == 1 else W.BLUE)
        w.part = "joint"


def core(w):
    """It has never once been cold."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.27 * e, 0.1, [(20, RUBY, 38), (0.13 * 480 - 4, GOLD, 30)])
    w.part = "face"
    arc(w, FACE, UP, [(-0.11, -0.10), (-0.05, -0.05), (0.05, -0.05), (0.11, -0.10)], 40, 24, RUBY, lift=492)
    arc(w, FACE, UP, [(-0.24, -0.25), (-0.10, -0.32), (0.10, -0.32), (0.24, -0.25)], 22, 18, RUBY, lift=488)
    w.part = "ear"
    for e in (-1, 1):
        d = W.unit(FACE * 0.30 + s * 0.66 * e + UP * 0.72)
        v = W.unit(d + s * 0.10 * e)
        g = np.cross(v, FACE)
        for h in (-1, 0, 1):
            w.rod([d * 482 + g * 58 * h, d * 482 + v * (190 - 46 * abs(h)) + g * 40 * h], 56, 18, 60, GOLD if h == 0 else RUBY, normal=FACE, taper=lambda t: 1.0 - 0.45 * t)
    w.part = "hold"                                                  # somebody else's thumbs
    for e in (-1, 1):
        for q in range(3):
            arc(w, FACE, UP, [((0.93 - 0.10 * t) * e, -0.10 - 0.17 * q - 0.05 * t) for t in np.linspace(0, 4, 5)], 34, 24, JADE, lift=488)


def build(w):
    core(w)
    slit(w)
    heap(w)
    stem(w)
    w.part = "outside"
    for d in W.fibonacci(1500):
        if abs(d[1]) > 0.80:
            w.plate(d * 1140, d, X, (82, 14, 84), W.BLUE)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "face", "ear", "hold", "bat", "head", "wing", "pad", "slit", "beetle", "leaf", "joint", "node")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Wheat", "cytoplasm": ("Knuckles", "pillars"), "sky": "Sunburst"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Gecko", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
]
HIVES = []
