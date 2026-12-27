"""A round cave with nothing in it but doors, and every one of them a little bit open."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, turned

KEY = "broomcupboard"
SEED = 1877
NAME = "One of Them Is the Broom Cupboard"
DESCRIPTION = "Whoever dug this could not make up their mind. There are doors on the walls, and in the floor, and there are doors on the ceiling with the handles on the wrong way up. There are big ones, with studs in. There are very small ones, for something that wears a hat. Some have been here so long that the stone has grown round the hinges. One has a bell. They are all just a little bit open, and there is light coming out, and it is not the same kind of light. Behind one of them there is a summer, and it goes all the way to the sea. Behind one of them somebody is laughing. Behind one of them there are some brooms. The core is a door knob. It has no door. It says that you only get the one go, but it says it to everybody, and people do keep coming back for their coats."
ORIGIN = {
    "maker": "somebody who could not make up their mind",
    "today": "one small room can lie next door to every other place there is",
    "needs": "doors at every size and every angle right round the wall, each ajar with a different light behind it",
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


def door(w, c, n, up, wide, tall, team, ajar, kind, k):
    """With a different kind of light."""
    up = W.unit(up - n * float(up @ n))
    s = np.cross(up, n)
    p = lambda x, y, z=0.0: c + s * x + up * y + n * z          # noqa: E731
    frame = W.BLUE if kind % 2 else team
    t = max(16, wide * 0.09)
    w.part = "frame"
    many = max(3, int(tall / 56))
    for e in (-1, 1):
        for i in range(many):
            w.plate(p((wide / 2 + t) * e, tall * ((i + 0.5) / many - 0.5)), n, up, (t * 1.7, t * 1.8, tall / many * 0.94), frame)
    arch = kind % 3 == 0
    if arch:
        m = max(5, int(wide * 1.75 / 52))
        for i in range(m):
            g = math.pi * (i + 0.5) / m
            o = s * math.cos(g) + up * math.sin(g)
            w.plate(p(0, tall / 2) + o * (wide / 2 + t), n, np.cross(n, o), (t * 1.7, t * 1.8, math.pi * (wide / 2 + t) / m * 0.93), frame)
    else:
        m = max(2, int((wide + 3 * t) / 56))
        for i in range(m):
            w.plate(p((wide + 3.4 * t) * ((i + 0.5) / m - 0.5), tall / 2 + t * 1.1), n, s, (t * 1.8, t * 1.9, (wide + 3.4 * t) / m * 0.94), frame)
    w.part = "leaf"                                             # hung on the left, or the right
    e = 1 if k % 2 else -1
    h = p(wide / 2 * e, 0, 8)
    go = W.unit(-s * e * math.cos(ajar) + n * math.sin(ajar))
    m = np.cross(go, up)
    m = m if float(m @ n) > 0 else -m
    cols = max(2, int(wide / 48))
    for i in range(cols):
        x = wide * (i + 0.5) / cols
        rise = math.sqrt(max(0.0, (wide / 2) ** 2 - (x - wide / 2) ** 2)) if arch else 0
        high = tall + rise
        rows = max(2, int(high / 62))
        for j in range(rows):
            w.plate(h + go * x + up * (-tall / 2 + high * (j + 0.5) / rows), m, up, (wide / cols * 0.93, max(12, wide * 0.06), high / rows * 0.94), team)
    trim = GOLD if team != GOLD else JADE
    w.part = "handle"
    for z in (-1, 1):
        ball(w, h + go * wide * 0.84 + m * max(14, wide * 0.08) * z - up * tall * 0.04, max(9, wide * 0.055), up, trim, max(9, wide * 0.05), 8)
    if kind == 3 and wide > 120:                                # with studs in
        for i in range(3):
            for j in range(4):
                w.plate(h + go * wide * (0.2 + 0.3 * i) + m * wide * 0.06 + up * tall * (-0.36 + 0.24 * j), m, up, (16, 16, 16), trim)
    if kind == 4:                                               # one has a bell
        ball(w, p(-(wide / 2 + 3 * t) * e, tall * 0.2, 10), 13, up, trim, 12, 8)
    w.part = "light"                                            # what comes out
    gap = wide * (1 - math.cos(ajar)) + wide * 0.10
    lit = (GOLD, JADE, RUBY)[k % 3]
    if lit == team:
        lit = (JADE, RUBY, GOLD)[k % 3]
    rows = max(2, int(tall / 70))
    for i in range(max(1, int(wide / 60))):
        for j in range(rows):
            w.plate(p(-wide / 2 * e + (30 + 60 * i) * e, -tall / 2 + tall * (j + 0.5) / rows, -26), n, up, (min(50, wide * 0.8), 9, tall / rows * 0.86), lit)


def doors(w):
    got = []
    k = 0
    for wide, tries, gap in ((250, 420, 0.38), (175, 900, 0.28), (118, 1500, 0.20), (74, 2400, 0.135), (44, 3800, 0.09)):
        for i, d in enumerate(W.fibonacci(tries)):
            d = W.unit(d + 0.03 * np.array([math.sin(i * 3.1), math.sin(i * 5.7), math.cos(i * 2.3)]))
            tall = wide * 1.75
            r = tall / 2 * 1.32 / 1050
            if d @ W.unit(Z + UP * 0.02) > math.cos(0.38 + r) or any(math.acos(float(np.clip(d @ q, -1, 1))) < (r + s) * 0.98 for q, s in got):
                continue
            got.append((d, r))
            u, v = W.tangent_pair(d)
            tilt = 0.32 * math.sin(k * 2.3)
            up = UP if abs(d[1]) < 0.80 else -Z if d[1] > 0 else -Z
            up = W.unit(up - d * float(up @ d))
            up = up * math.cos(tilt) + np.cross(d, up) * math.sin(tilt)
            if k % 9 == 7:
                up = -up                                        # with the handles on the wrong way up
            n = -d
            door(w, d * (1085 - wide * 0.10), n, up, wide, tall, (JADE, GOLD, RUBY)[int(2.999 * abs(math.sin(k * 7.1 + 2)))], 0.62 + 0.42 * abs(math.sin(k * 1.9)), k % 5, k)
            k += 1
            if k > 118:
                return


def knob(w):
    """It has no door."""
    w.part = "knob"
    for a, team in ((0.20, GOLD), (0.44, W.BLUE), (0.62, GOLD)):
        n = max(8, int(math.tau * 480 * math.sin(a) / 48))
        for i in range(n):
            g = math.tau * i / n
            u, v = W.tangent_pair(FACE)
            d = FACE * math.cos(a) + (u * math.cos(g) + v * math.sin(g)) * math.sin(a)
            w.plate(d * 476, d, np.cross(d, W.unit(u * math.cos(g) + v * math.sin(g))), (40, 24, math.tau * 480 * math.sin(a) / n * 0.92), team)
    limb(w, [-Z * 470, -Z * 610], 150, GOLD, 46)                # and it is still on its stem
    turned(w, -Z * 610, -Z, [(0, 150), (6, 250), (34, 262), (40, 190)], lambda t, f: RUBY, course=44, pane=60, thick=20)
    limb(w, [-Z * 660, -Z * 840], 38, W.BLUE, 44)


def brooms(w):
    """Behind one of them."""
    w.part = "broom"
    c = at(-0.72, 0.95) * 800
    for k in range(3):
        a = c + X * (54 * k - 54) - Z * 20 * k
        go = W.unit(UP + X * (0.16 * k - 0.16) + Z * 0.10)
        limb(w, [a, a + go * 290], 8, GOLD, 40)
        limb(w, [a, a - go * 34], 26, RUBY, 20)
        for i in range(9):
            g = math.tau * i / 9
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(a - go * 72 + o * 24, o, W.unit(-go + o * 0.25), (15, 12, 72), JADE)


def build(w):
    knob(w)
    doors(w)
    brooms(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.42, -0.42)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "knob", "leaf", "frame", "handle", "broom", "light", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(at(0.10, 1.15) * 700, at(0.05, 0.45) * 960, UP, 98),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "up": eye(Z * 700 - UP * 260, UP * 900 + X * 80, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Weathercocks", "cytoplasm": ("Fairground", "streams"), "sky": "Galleries"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "WeaverBird", "element": "Mass", "count": 4},
    {"species": "Weaver", "element": "Time", "count": 4},
    {"species": "Hobby", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
