"""A town under a flat field, and there is not one straight street in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, line

KEY = "kisshello"
SEED = 3767
NAME = "It Is Only a Kiss Hello"
DESCRIPTION = "You cannot see very well down here. So when you meet somebody, you both stop, and you put your faces up, and you have a kiss. Then you know. If it is your sister, or your husband, or old Bert from the next hole along, then you go on past. If it is nobody that you have ever kissed before, then there is going to be some shouting. There are four hundred of them in this town. It has got a nursery, and a larder, and a listening room just inside the front door, and a room with a door on it that I will not tell you about. It takes a very long time to get to the shops. The core is the one on the front step. He has got the eyes for it. If he sees a hawk he jumps right up in the air and shouts, and he falls over backwards, and everybody goes in."
ORIGIN = {
    "maker": "a flat field with no trees and a great many hawks",
    "today": "in the dark it is quicker to be friendly",
    "needs": "round tunnels winding over the walls from room to room with fat little striped creatures in them, nearly every pair of them nose to nose, beds of straw and heaps of seeds, some sitting up on round earth mounds with their paws together, and one great face shouting with its arms thrown up",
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


def dog(w, c, up, fwd, k, team, belly, arms=0, shout=False):
    """If it is nobody that you have ever kissed before, then there is going to be some shouting."""
    p0, f, u, s = loose(c, up, fwd)
    p = lambda x, y, z=0.0: p0(x * k, y * k, z * k)
    lean = 7
    for y, r in ((14, 25), (38, 27), (60, 22)):
        w.ring(p(lean * y / 60, y), W.unit(u + f * 0.1), r * k, 23 * k, 12, 9, team)
    w.plate(p(29, 34), W.unit(f + u * 0.05), u, (25 * k, 9, 44 * k), belly)
    ball(w, p(14, 88), 22 * k, u, team, 17 * k, 10)
    w.rod([p(30, 86), p(48, 84 + (14 if shout else 0))], 15 * k, 14 * k, 18 * k, belly, normal=u)
    for e in (-1, 1):
        w.plate(p(30, 96, 13 * e), W.unit(f + s * 0.8 * e), u, (7 * k, 6, 8 * k), W.BLUE)
        a, b = ((34, 58), (46, 54)) if not arms else ((20, 92), (22, 122))
        w.rod([p(14, 60, 20 * e), p(*a, 17 * e if not arms else 34 * e), p(*b, 6 * e if not arms else 40 * e)], 9 * k, 9 * k, 17 * k, team, normal=f)
        w.plate(p(24, 3, 14 * e), u, f, (13 * k, 8 * k, 30 * k), belly)
    w.rod([p(-24, 10), p(-52, 6), p(-74, 14)], 13 * k, 12 * k, 25 * k, belly, normal=u)


def lane(k):
    """There is not one straight street in it."""
    la0 = -0.95 + 0.38 * k
    return [at(la0 + 0.15 * math.sin(3 * lo + 1.7 * k), lo) for lo in np.linspace(0, math.tau, 121)]


def streets(w):
    n = 0
    for k in range(6):
        pts = lane(k)
        team = (GOLD, RUBY, JADE)[k % 3]
        for i in range(120):
            a, b = pts[i], pts[i + 1]
            d = W.unit(a + b)
            if d @ Z > 0.78:
                continue
            go = W.unit(b - a)
            side = np.cross(d, go)
            long = float(np.linalg.norm(b - a)) * 1100
            for e in (-1, 1):
                w.part = "street"
                c = W.unit(d * 1100 + side * 92 * e) * 1082
                w.plate(c, W.unit(side * e * 0.8 - d * 0.6), go, (44, 15, long * 0.92), team if i % 2 else W.BLUE)
        for i in range(4 + 5 * (k % 2), 118, 13):                # two of them, and a kiss
            d = pts[i]
            if d @ Z > 0.72:
                continue
            go = W.unit(pts[i + 1] - pts[i - 1])
            down = W.unit(-UP - d * (-UP @ d)) if abs(d[1]) < 0.96 else W.tangent_pair(d)[0]
            up = -down
            side = W.unit(np.cross(up, d))
            c = d * 1050 + down * 62
            coats = ((JADE, GOLD), (GOLD, RUBY), (RUBY, GOLD))
            w.part = "dog"
            t1, b1 = coats[n % 3]
            t2, b2 = coats[(n + 1) % 3]
            if n % 5 == 4:
                dog(w, c, up, W.unit(side - d * 0.5), 1.15, t1, b1, arms=1, shout=True)
            else:
                dog(w, c - side * 60, up, side, 1.15, t1, b1)
                dog(w, c + side * 60, up, -side, 1.15, t2, b2)
            n += 1


def steps(w):
    """The one on the front step."""
    for x, z, k, a in ((-560, 500, 2.0, 0), (580, 480, 2.0, 1), (-820, 100, 1.7, 0), (830, 60, 1.7, 0)):
        c = np.array([float(x), -720.0, float(z)])
        w.part = "mound"
        for j, (h, r) in enumerate(((0, 150), (30, 124), (58, 92))):
            w.ring(c + UP * h, UP, r, 34, 18, int(r / 7), GOLD if j == 2 else W.BLUE, face="axis" if j == 2 else "out")
        w.part = "dog"
        dog(w, c + UP * 64, UP, W.unit(-X * np.sign(x) * 0.5 + Z * 0.8), k, RUBY if x < 0 else JADE, GOLD, arms=a, shout=bool(a))


def larder(w):
    w.part = "straw"
    r = np.random.default_rng(4)
    for ix in range(-10, 11):
        for iz in range(-10, 11):
            c = np.array([ix * 88.0, -748.0 - 10 * abs(math.sin(ix * 2 + iz)), iz * 88.0])
            if np.linalg.norm(c) < 1108:
                w.part = "ground"
                w.plate(c, UP, X, (83, 15, 83), W.BLUE)
                if (ix * 5 + iz * 3) % 7 == 0:
                    w.part = "grass"
                    for q in range(5):
                        a = math.tau * q / 5 + ix
                        o = X * math.cos(a) + Z * math.sin(a)
                        w.rod([c + UP * 10 + o * 8, c + UP * 60 + o * 22, c + UP * 92 + o * 54], 11, 8, 44, JADE, normal=np.cross(UP, o), taper=lambda t: 1.1 - 0.7 * t)


def watch(w):
    """He jumps right up in the air and shouts."""
    s = np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.42 * e, 0.36, ((22, W.BLUE, 30), (60, GOLD, 30)), lift=490)
        p, o = spot(FACE, 0.24 * e, -0.02, 440)
        ball(w, p, 98, o, GOLD, 34, 13, skip=lambda q, o=o: q @ o < 0.10)
        c = W.unit(FACE * 0.1 + s * 0.62 * e + UP * 0.80) * 492
        for r0 in (24, 54):
            w.ring(c, W.unit(FACE + UP * 0.2), r0, 30, 17, int(r0 / 5), RUBY if r0 < 30 else GOLD, face="axis")
    c, n = spot(FACE, 0, 0.13, 512)
    w.plate(c + n * 18, n, UP, (76, 26, 46), RUBY)
    c, n = spot(FACE, 0, -0.42, 478)                              # and the shout
    for r0, team in ((34, RUBY), (68, RUBY), (100, GOLD)):
        w.ring(c + n * (r0 * 0.12), n, r0, 31, 20, int(r0 / 5), team, face="axis")
    for e in (-1, 1):
        q, m = spot(FACE, 0.055 * e, -0.27, 500)
        w.plate(q + m * 10, m, UP, (40, 17, 58), W.BLUE)
    w.part = "arm"
    for e in (-1, 1):
        a = W.unit(s * e * 0.95 - UP * 0.12 + FACE * 0.25) * 462
        b = a + s * e * 150 + UP * 90 + FACE * 40
        d = b + s * e * 60 + UP * 220
        limb(w, [a, b, d], 46, GOLD, 40, lambda t: 1.15 - 0.35 * t)
        for q in range(4):
            g = W.unit(UP + s * (q - 1.5) * 0.42)
            w.rod([d + g * 26, d + g * 92], 21, 18, 33, RUBY, normal=FACE, taper=lambda t: 1.1 - 0.55 * t)


def build(w):
    watch(w)
    steps(w)
    streets(w)
    larder(w)
    w.part = "earth"
    courses(w, lambda d, i, k: W.BLUE, base=1140, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "arm", "dog", "mound", "grass", "street")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "CityLights", "cytoplasm": ("Sweethearts", "even"), "sky": "Parting"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Grasshopper", "element": "Space", "count": 4},
]
HIVES = []
