"""An ice cave with a mammoth in it, and four people with a hair dryer."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "buttercup"
SEED = 1277
NAME = "Halfway Through a Buttercup"
DESCRIPTION = "An ice cave. The core is a mammoth. She was halfway through a buttercup when it got cold, and that was forty thousand years ago, and she has still got it in her mouth. Four people in good hats have found her. There has been a long talk about how to go about it, and they are going to start with a hair dryer. It is going rather well. One of the drips has gone in her ear. She has opened an eye. It does not seem to be any warmer, and there is a person on her tusk with a clipboard, but one thing at a time. She is almost sure that there was some more of that buttercup."
ORIGIN = {
    "maker": "one bad winter",
    "today": "some living things can stop, wait for as long as it takes, and carry on from the same mouthful",
    "needs": "long clear crystals to fly between, and one large warm face in the middle of them",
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


def mammoth(w):
    """One thing at a time."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.50 * e, 0.12, [(20, RUBY, 34), (54, JADE, 32), (84, RUBY, 24)], lift=490, lid=0.95 if e < 0 else 0.30, colour=RUBY)
    w.part = "trunk"
    pts = [FACE * 470 - UP * 10, FACE * 590 - UP * 100, FACE * 640 - UP * 290, FACE * 610 - UP * 470 + side * 60, FACE * 640 - UP * 590 + side * 210, FACE * 700 - UP * 540 + side * 370, FACE * 720 - UP * 390 + side * 420]
    ball(w, FACE * 545 - UP * 60, 118, UP, GOLD, 44, 16)
    limb(w, pts, 98, lambda k, n: RUBY if k > 3 and k % 3 == 0 else GOLD, 46, lambda t: 1.08 - 0.62 * t)
    w.part = "flower"                                           # still got it
    c = FACE * 726 - UP * 250 + side * 428
    n = W.unit(FACE * 0.8 + UP * 0.5)
    limb(w, [c - UP * 120, c], 13, JADE, 30)
    a, b = W.tangent_pair(n)
    for k in range(5):
        if k == 1:
            continue
        o = a * math.cos(math.tau * k / 5) + b * math.sin(math.tau * k / 5)
        for i, (r, wide) in enumerate(((44, 40), (78, 62), (108, 44))):
            w.plate(c + o * r + n * (10 + 12 * i), W.unit(n - o * 0.35), o, (wide, 14, 32), JADE)
    ball(w, c + n * 14, 22, n, RUBY, 15, 12)
    w.part = "tusk"
    for e in (-1, 1):
        pts = [FACE * 480 - UP * 190 + side * 190 * e, FACE * 610 - UP * 400 + side * 330 * e, FACE * 700 - UP * 540 + side * 520 * e, FACE * 800 - UP * 420 + side * 680 * e if e < 0 else FACE * 700 - UP * 460 + side * 730 * e,
               FACE * 780 - UP * 190 + side * 690 * e if e < 0 else FACE * 690 - UP * 230 + side * 800 * e]
        limb(w, pts, 58, W.BLUE, 44, lambda t: 1.1 - 0.85 * t * t)
    w.part = "ear"
    for e in (-1, 1):
        c = side * e * 520 + UP * 70 + FACE * 110
        for a in range(4):
            for k in range(3):
                q = c + side * e * (24 + 70 * k) + UP * (150 - 92 * a) - FACE * 16 * k
                if (a in (0, 3)) and k == 2:
                    continue
                w.plate(q, W.unit(FACE + side * e * 0.3), UP, (66, 20, 87), RUBY if k == 2 or a in (0, 3) else GOLD)
    w.part = "hair"
    for a in range(4):
        many = (9, 14, 17, 20)[a]
        for k in range(many):
            x = (k - (many - 1) / 2) * (2.5 / many)
            o = W.unit(UP * (1.0 - 0.10 * a) * math.cos(x * 0.72) + side * math.sin(x) * 0.9 + FACE * (0.70 - 0.42 * a))
            if a == 0 and abs(k - 4) > 3:
                continue
            down = W.unit(FACE * 0.7 * (1 - a * 0.5) - UP * 0.5 + side * x * 0.5)
            down = W.unit(down - o * float(down @ o) * 0.8)
            limb(w, [o * 486, o * 540 + down * 50, o * 540 + down * (150 + 34 * (k % 3))], 27, RUBY, 38, lambda t: 1.1 - 0.75 * t)


def person(w, c, look, coat, hat, act, size=1.6):
    """In a good hat."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "person"
    limb(b, [p(0, -14), p(2, 22), p(2, 48)], 27, coat, 15, lambda t: 1.2 - 0.3 * t)
    ball(b, p(4, 76), 23, u, GOLD, 12, 9)
    turned(b, p(2, 86), u, [(0, 27), (8, 27), (22, 20), (28, 6)], lambda t, q: hat, course=9, pane=12, thick=8)
    ball(b, p(2, 122), 10, u, hat, 8, 6)
    for e in (-1, 1):
        b.plate(p(27, 80, 8 * e), f, u, (7, 7, 9), RUBY)
        limb(b, [p(0, -30, 13 * e), p(2, -62, 15 * e)], 12, coat, 15)
        b.plate(p(9, -74, 15 * e), u, f, (17, 12, 34), hat)
        limb(b, [p(2, 40, 26 * e), p(26, 28, 34 * e), p(52, 42, 16 * e)], 9, coat, 14)
    if act == "dryer":                                          # it is going rather well
        q = p(62, 50)
        turned(b, q - f * 10, f, [(0, 10), (6, 24), (30, 24), (58, 15), (74, 18)], lambda t, g: RUBY if t > 0.7 else JADE, course=11, pane=13, thick=8)
        limb(b, [q + f * 4 - u * 22, q - u * 54], 8, RUBY, 13)
        for k in range(3):
            for j in range(4):
                z = 90 + 46 * k
                b.plate(q + f * z + (u * math.cos(j * 1.571 + k) + s * math.sin(j * 1.571 + k)) * (12 + 9 * k), W.unit(u * math.cos(j * 1.571 + k) + s * math.sin(j * 1.571 + k)), f, (6, 5, 30), GOLD)
    elif act == "board":
        b.plate(p(56, 52), W.unit(-f + u * 0.7), u, (40, 6, 52), W.BLUE)
        for j in range(3):
            b.plate(p(52, 62 - 10 * j), W.unit(-f + u * 0.7), s, (4, 6, 26 - 6 * j), RUBY)
    elif act == "pick":
        b.rod([p(52, 20), p(60, 120)], 7, 7, 20, W.BLUE, normal=s, fill=0.95)
        b.rod([p(18, 104), p(60, 122), p(100, 104)], 11, 8, 18, RUBY, normal=s, fill=0.95)
    else:
        turned(b, p(58, 40), u, [(0, 13), (20, 15), (22, 13)], lambda t, g: RUBY, course=9, pane=10, thick=6)
    return p


def crystal(w, root, go, long, r, team, spin):
    """Six sides and a point, hollow, and you can see through it."""
    u, v = W.tangent_pair(go)
    n = max(1, int(round(long / 120)))
    for k in range(6):
        g = math.tau * k / 6 + spin
        o = u * math.cos(g) + v * math.sin(g)
        for a in range(n):
            w.plate(root + go * long * (a + 0.5) / n + o * r * 0.87, o, go, (r * 0.90, 12, long / n * 0.94), team if (a + k) % 4 else W.BLUE)
        w.plate(root + go * (long + r * 0.55) + o * r * 0.45, W.unit(o + go * 0.75), W.unit(go - o * 0.75), (r * 0.48, 12, r * 1.25), team)


def cave(w):
    w.part = "ice"
    for k in range(44):
        d = W.unit(at(1.30 - 2.55 * ((k * 0.7549 + 0.1) % 1), math.tau * k * 0.5698))
        if d @ FACE > 0.72 or any(d @ at(-0.16, lo) > 0.93 for lo, *_ in CREW):
            continue
        go = W.unit(-d + W.tangent_pair(d)[0] * 0.55 * math.sin(k * 2.4) + W.tangent_pair(d)[1] * 0.55 * math.cos(k * 1.7))
        long = 170 + 220 * ((k * 0.377) % 1)
        crystal(w, d * 1110, go, long, 44 + 26 * ((k * 0.61) % 1), JADE if k % 4 == 0 else W.BLUE, k)
    w.part = "wall"
    seen = lambda d: math.sin(5.1 * d[0] + 2 * d[1]) + math.sin(4.3 * d[1] - 3 * d[2]) + math.sin(4.7 * d[2] + 1.3)
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 150)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if seen(d) > 0.9:                                   # thin enough there for the stars
                continue
            j = math.sin(a * 2.7 + b * 1.9)
            t = W.unit(np.cross(UP, d))
            w.plate(d * (WALL + 8 + 14 * j), W.unit(d + t * 0.16 * j), W.unit(t + UP * 0.12 * j), (math.pi * WALL / rows * 0.88, 18, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)
    w.part = "drop"
    for k in range(16):
        d = at(0.55 + 0.35 * ((k * 0.7549) % 1), math.tau * k * 0.5698)
        q = d * (820 + 90 * (k % 3))
        turned(w, q, UP, [(-26, 6), (-18, 22), (0, 26), (22, 14), (46, 3)], lambda t, f: JADE, course=18, pane=22, thick=10)


CREW = ((0.62, JADE, RUBY, "dryer"), (-0.75, RUBY, JADE, "pick"), (3.95, JADE, RUBY, "tea"))


def build(w):
    mammoth(w)
    for k, (lo, coat, hat, act) in enumerate(CREW):
        o = at(0, lo)
        t = np.cross(UP, o)
        c = o * 860 - UP * 20
        person(w, c, -o + t * (0.5 if k else -0.1), coat, hat, act, 1.9)
        w.part = "ledge"
        for i in range(-2, 3):
            for j in range(-1, 3):
                w.plate(o * (840 + 78 * j) + t * 86 * i - UP * 186, UP, o, (80, 24, 72), JADE if (i + j) % 4 == 0 else W.BLUE)
    side = np.cross(UP, FACE)
    person(w, FACE * 742 - UP * 330 - side * 640 + UP * 178, FACE * 0.7 + side * 0.5, JADE, RUBY, "board", 1.35)
    cave(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.1 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.12, -0.42)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1090, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "flower", "trunk", "person", "tusk", "ear", "hair", "drop", "ledge", "ice", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1000 + UP * 80, -UP * 60, UP, 118),
    "mammoth": eye(FACE * 1080 + UP * 60, -UP * 80, UP, 94),
    "dryer": eye(X * 330 + Z * 960 + UP * 60, at(-0.02, 0.62) * 850, UP, 84),
    "board": eye(X * 60 + Z * 1080 + UP * 40, -X * 620 + Z * 720 - UP * 40, UP, 50),
    "ice": eye(-X * 160 - Z * 700 + UP * 240, X * 760 - Z * 560, UP, 110),
    "back": eye(-Z * 860 + X * 120 + UP * 160, UP * 0, UP, 116),
}
PARTS = {"nucleus": "Pollen", "membrane": "Icicles", "cytoplasm": ("Trunkcall", "clumps"), "sky": "Rookery"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Firefly", "Charge"), ("Harvestman", "Time"), ("Olm", "Space"))]
HIVES = []
