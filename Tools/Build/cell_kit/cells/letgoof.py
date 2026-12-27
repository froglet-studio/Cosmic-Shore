"""The cave in the roof of the sky where all the lost balloons end up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, Big, eye, floor, limb, turned

KEY = "letgoof"
SEED = 1867
NAME = "You Only Let Go for a Second"
DESCRIPTION = "You will remember it. It was red, or it may have been a rabbit. You had it by the string, and you only let go for a second, and it went up past the church, and everybody stood and watched it until it was a dot. Nobody could tell you where it went. It came here. They all come here. There is a big stone roof, a very long way up, and they bump along it until they find a dip, and then they stay. The old ones have gone small, and a bit soft, and sit nearer the floor. There is a dog, and a star, and a number four. There is a whole bunch that somebody was holding at a fair when they sneezed. The core is the first one. It was silk, and there was a duck in the basket, and the king was watching. It would like you to know that yours is fine."
ORIGIN = {
    "maker": "a small hand, a big sky, and about one second",
    "today": "light things that are let go of all find the same high place, and gather there",
    "needs": "balloons by the hundred bumping along a rough stone roof, long strings hanging, with the oldest ones low down",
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


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


def balloon(w, c, r, team, k, long, soft=False):
    """It went up past the church."""
    up = W.unit(UP + X * 0.10 * math.sin(k * 2.1) + Z * 0.10 * math.cos(k * 1.7))
    shape = [(-1.22, 0.10), (-1.0, 0.36), (-0.55, 0.80), (0.0, 1.0), (0.50, 0.87), (0.84, 0.50), (0.97, 0.14)]
    if soft:
        shape = [(-1.0, 0.12), (-0.8, 0.40), (-0.35, 0.86), (0.1, 1.0), (0.42, 0.80), (0.60, 0.42), (0.62, 0.12)]
    turned(w, c, up, [(h * r, q * r) for h, q in shape], lambda t, f: team, course=max(24, r * 0.36), pane=max(24, r * 0.42), thick=max(8, r * 0.09))
    u, v = W.tangent_pair(up)
    knot = c - up * r * 1.26
    w.plate(knot, u, up, (r * 0.26, r * 0.26, r * 0.14), team)
    P = [knot - UP * (6 + long * t) + (u * math.sin(9 * t + k) + v * math.cos(7 * t + k)) * 15 * t for t in np.linspace(0, 1, max(4, int(long / 34)))]
    for a, b in zip(P, P[1:]):
        go = b - a
        w.plate((a + b) / 2, u, W.unit(go), (6, 6, float(np.linalg.norm(go)) * 0.95), W.BLUE)


def crowded(w):
    """They bump along until they find a dip, and then they stay."""
    got = []
    w.part = "balloon"
    k = 0
    for r, want, tries in ((112, 22, 900), (80, 40, 1500), (56, 46, 2300)):
        n = 0
        for i, d in enumerate(W.fibonacci(tries)):
            h = d[1] + 0.16 * math.sin(3 * math.atan2(d[2], d[0]) + 1)
            if h < 0.34 or n >= want or math.sin(i * 12.9898) < -0.55:
                continue
            c = d * (1160 - r * 1.42)
            if any(np.linalg.norm(c - q) < (r + s) * 1.16 for q, s in got) or c @ Z > 830:
                continue
            got.append((c, r))
            n += 1
            balloon(w, c, r, (JADE, RUBY, GOLD)[int(2.999 * abs(math.sin(k * 5.3 + 1)))], k, r * (2.4 + 1.3 * abs(math.sin(k * 1.9))))
            k += 1


def shaped(w):
    """There is a dog, and a star, and a number four."""
    w.part = "shaped"
    c = at(0.16, 0.44) * 840                                    # the dog
    f = W.unit(Z * 0.7 - X * 0.7)
    p = lambda x, y, z=0.0: c + f * x + UP * y + np.cross(UP, f) * z            # noqa: E731
    limb(w, [p(-104, 0), p(0, 6), p(84, 0)], 40, JADE, 30, lambda t: 0.85 + 0.35 * math.sin(math.pi * t))
    limb(w, [p(96, 36), p(104, 82), p(108, 106)], 24, JADE, 24)
    limb(w, [p(104, 122), p(150, 118), p(196, 106)], 28, JADE, 25, lambda t: 1.1 - 0.35 * t)
    for e in (-1, 1):
        limb(w, [p(92, 150, 20 * e), p(74, 204, 30 * e), p(80, 224, 32 * e)], 16, JADE, 24)
        for x in (-96, 78):
            limb(w, [p(x, -34, 26 * e), p(x, -84, 30 * e), p(x, -124, 30 * e)], 19, JADE, 24)
    limb(w, [p(-124, 30), p(-152, 86), p(-150, 128)], 13, JADE, 24)
    for i in range(6):
        w.plate(p(-10, -60 - 46 * i, 8 * math.sin(i)), f, UP, (6, 6, 43), W.BLUE)
    c = at(0.14, 2.70) * 850                                    # the star
    n = W.unit(Z * 0.9 + X * 0.45)
    s = np.cross(UP, n)
    for i in range(5):
        g = math.pi / 2 + math.tau * i / 5
        for t, wide in ((40, 88), (92, 66), (136, 40), (172, 18)):
            o = s * math.cos(g) + UP * math.sin(g)
            for e in (-1, 1):
                w.plate(c + o * t + n * 15 * e, W.unit(n * e + o * 0.25), o, (wide, 14, 44), GOLD)
    for i in range(7):
        w.plate(c - UP * (176 + 46 * i) + s * 8 * math.sin(i), n, UP, (6, 6, 43), W.BLUE)
    c = at(-0.24, 5.25) * 880                                   # the four
    n = W.unit(-c + UP * c[1])
    s = np.cross(UP, n)
    for a, b in (((-62, 160), (-92, -10)), ((-92, -10), (96, -10)), ((44, 160), (44, -130))):
        limb(w, [c + s * a[0] + UP * a[1], c + s * b[0] + UP * b[1]], 34, RUBY, 36)


def tired(w):
    """Gone small, and a bit soft."""
    w.part = "tired"
    for k in range(17):
        lo = math.tau * (k + 0.4) / 17
        if abs(lo - 1.57) < 0.30:
            continue
        c = at(-0.36 - 0.20 * abs(math.sin(k * 2.7)), lo) * (820 + 90 * math.sin(k * 1.9))
        balloon(w, c, 44 + 20 * abs(math.sin(k * 3.1)), (GOLD, JADE, RUBY)[k % 3], k + 70, 210, True)


def bunch(w):
    """Somebody was holding these at a fair, when they sneezed."""
    w.part = "bunch"
    foot = at(-0.40, 3.75) * 900
    for i in range(11):
        d = W.unit(UP * 1.5 + at(0, i * 2.39996) * (0.25 + 0.08 * i))
        c = foot + d * 380
        r = 60
        turned(w, c, d, [(h * r, q * r) for h, q in ((-1.2, 0.12), (-0.6, 0.76), (0, 1.0), (0.5, 0.87), (0.95, 0.2))], lambda t, f, i=i: (JADE, GOLD, RUBY)[i % 3], course=25, pane=28, thick=9)
        P = [foot + (c - d * r * 1.24 - foot) * t for t in np.linspace(0, 1, 7)]
        for a, b in zip(P, P[1:]):
            w.plate((a + b) / 2, W.tangent_pair(d)[0], d, (6, 6, float(np.linalg.norm(b - a)) * 0.9), W.BLUE)


def first(w):
    """It was silk, and there was a duck in the basket."""
    w.part = "swag"
    for a in range(9):                                          # it was painted all over
        d0 = math.tau * a / 9
        for i in range(9):
            t = (i + 0.5) / 9
            g = d0 + math.tau / 9 * t
            la = 0.34 - 0.26 * math.sin(math.pi * t)
            d = at(la, g)
            w.plate(d * 474, d, W.unit(np.cross(UP, d) - UP * 0.9 * math.cos(math.pi * t)), (46, 20, 42), GOLD)
        w.plate(at(0.44, d0) * 476, at(0.44, d0), UP, (52, 22, 60), JADE)
        for t in (0.70, 0.98):
            w.plate(at(t, d0) * 474, at(t, d0), W.unit(UP - at(t, d0) * math.sin(t)), (38, 20, 104), GOLD)
    w.part = "basket"
    turned(w, -UP * 860, UP, [(0, 116), (20, 132), (112, 146)], lambda t, f: GOLD if int(f * 24) % 2 else JADE, course=30, pane=36, thick=18)
    for i in range(12):
        g = math.tau * i / 12
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [-UP * 742 + o * 148, -UP * 470 + o * 214], 7, W.BLUE, 44)
    ball(w, -UP * 716 + Z * 40, 48, UP, GOLD, 24, 11)           # the duck
    ball(w, -UP * 652 + Z * 62, 28, UP, GOLD, 17, 9)
    w.plate(-UP * 654 + Z * 100, UP, Z, (26, 8, 32), RUBY)
    for e in (-1, 1):
        w.plate(-UP * 642 + Z * 88 + X * 13 * e, Z, UP, (8, 8, 9), RUBY)


def build(w):
    first(w)
    shaped(w)
    crowded(w)
    tired(w)
    bunch(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d[1] < 0.36 and d[1] > -0.3 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.02, -0.66)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shaped", "swag", "basket", "balloon", "bunch", "tired", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 - UP * 60, UP * 80, UP, 118),
    "up": eye(Z * 760 - UP * 300, UP * 800, UP, 112),
    "back": eye(X * 640 - Z * 160 + UP * 20, -Z * 900 + UP * 160, UP, 112),
    "duck": eye(Z * 760 - UP * 760, -UP * 720, UP, 76),
}
PARTS = {"nucleus": "Balloons", "membrane": "Balloonrace", "cytoplasm": ("Fairground", "globes"), "sky": "Cloudtops"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Kingfisher", "element": "Time", "count": 4},
    {"species": "Siskin", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
    {"species": "Gecko", "element": "Mass", "count": 3},
]
HIVES = []
