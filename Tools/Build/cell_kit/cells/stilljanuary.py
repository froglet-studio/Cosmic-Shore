"""A house for ice, in the middle of a desert, with one hole in the roof and a very thick wall."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "stilljanuary"
SEED = 3163
NAME = "It Is Still January in There"
DESCRIPTION = "It is so hot outside that the dogs walk on three legs and take turns. They made the ice in the winter, out behind a long wall, a hand deep, at night. They cut it in the morning, before the sun came over, and slid it down into the hole and put straw on it, and then some more. Then they shut the door. The wall is made of mud and sand, and eggs, and goat hair, and ash, and it is as thick as a man lying down. The warm goes up to the point and out at the top. That was January. Now it is August, and a boy comes in with a tray, and he shuts the door behind him ever so quickly, and stands. He is only meant to be a minute. There is a melon down there. There is a man who lives across the road who has been in to see if he left his hat. That is the fourth time today."
ORIGIN = {
    "maker": "mud, straw, one cold night after another, and a good thick wall",
    "today": "you can keep a bit of the winter if you are quick with the door",
    "needs": "a great pointed house from the inside, course over course of mud brick stepping in to one bright hole, and a pit under it stacked with blocks of ice, with a stair, a boy, a tray and a lot of melons",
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

RIM = -230.0                                                     # where the wall stops and the pit starts


def house(w):
    """The warm goes up to the point and out at the top."""
    w.part = "brick"
    rows = 27
    for j in range(rows):
        t = j / (rows - 1)
        y = RIM + 1330 * t
        r = 1090 * (1 - t) ** 0.62 * math.sqrt(max(0.0, 1 - 0.16 * t)) + 90
        r = min(r, math.sqrt(max(1, 1140 ** 2 - y * y)))
        step = 0 if j % 3 else -34                              # every third one sticks out, to stand on when you mend it
        n = max(8, int(math.tau * r / 74))
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            p = o * (r + step) + UP * y
            if W.unit(p) @ Z > 0.80:
                continue
            if j < 6 and abs(math.remainder(f - 3.9, math.tau)) < 0.10:
                continue                                        # the door
            tilt = W.unit(-o - UP * 0.55 * t)
            w.plate(p, tilt, np.cross(UP, o), (50 if j % 3 else 32, 20 if j % 3 else 60, math.tau * r / n * 0.94), (GOLD if (k + j) % 7 else RUBY) if j % 3 == 0 else (RUBY if (j // 3) % 4 == 2 and k % 2 else W.BLUE))


def sun(w):
    """One hole in the roof."""
    w.part = "sun"
    for k in range(9):
        f = math.tau * k / 9
        o = X * math.cos(f) + Z * math.sin(f)
        for j in range(7):
            p = UP * (1060 - 82 * j) + o * (40 + 9 * j)
            w.plate(p, o, UP, (9, 6, 70), GOLD)


def ice(w):
    """A hand deep, at night, and then some more."""
    w.part = "ice"
    for j, y in enumerate(range(-1010, -390, 104)):
        for a in range(-9, 10):
            for b in range(-9, 10):
                p = np.array([112.0 * (a + 0.5 * (j % 2)), y, 112.0 * b + 30 * (j % 2)])
                r = np.linalg.norm(p)
                rho = math.hypot(p[0], p[2])
                if r > 1115 or r < 540 or W.unit(p) @ Z > 0.78:
                    continue
                if y > -720 and rho < 640 + 60 * ((a * 3 + b * 5) % 3):
                    continue
                k = (a * 7 + b * 3 + j * 5) % 9
                w.plate(p + UP * (k % 3) * 5, UP, X if k % 2 else Z, (92, 74, 96), JADE if k == 0 or (k == 4 and j % 5) else W.BLUE)
    w.part = "straw"
    for d in W.fibonacci(560):
        if -0.62 < d[1] < -0.28 and d @ Z < 0.72:
            p = d * (800 + 60 * math.sin(20 * d[0]))
            w.plate(p, UP + d * 0.3, line(d, 9 * d[0] + 7 * d[2]), (7, 6, 66), GOLD)


def melon(w, c, r, team=JADE):
    w.part = "melon"
    turned(w, c - UP * r, UP, [(0, r * 0.2), (r * 0.3, r * 0.75), (r, r * 1.05), (r * 1.7, r * 0.75), (r * 2, r * 0.2)], lambda t, f: team if int(f * 10) % 2 else W.BLUE, r * 0.42, r * 0.42, 7)


def boy(w):
    """He is only meant to be a minute."""
    w.part = "stair"
    for i in range(17):
        f = 3.05 + 0.075 * i
        o = X * math.cos(f) + Z * math.sin(f)
        w.plate(o * 905 + UP * (-650 + 27 * i), UP, o, (62, 17, 150), RUBY if i % 2 else GOLD)
    for f, y, coat, arms in ((3.35, -546, RUBY, ((1.2, 0.4), (1.2, 0.4))), (2.72, -664, JADE, ((0.3, -0.7), (0.8, 1.1)))):
        o = X * math.cos(f) + Z * math.sin(f)
        w.part = "boy"
        foot = o * 860 + UP * (y + 12)
        look = W.unit(Z * 0.8 - o * 0.5)
        person(w, foot, UP, look, coat, k=1.25, arms=arms)
        if coat == RUBY:
            c = foot + look * 56 + UP * 98
            w.part = "tray"
            w.plate(c, UP, np.cross(UP, look), (62, 7, 88), GOLD)
            for e in (-1, 0, 1):
                limb(w, [c + np.cross(UP, look) * 27 * e + UP * 6, c + np.cross(UP, look) * 27 * e + UP * 32], 9, JADE, 14)
    for f, y, r in ((0.45, -330, 62), (0.72, -340, 54), (0.18, -345, 50), (5.9, -330, 58), (2.5, -340, 56), (2.3, -345, 48)):
        o = X * math.cos(f) + Z * math.sin(f)
        melon(w, o * 800 + UP * (y + 20), r)


def build(w):
    boy(w)
    sun(w)
    ice(w)
    house(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if (int(7 * d[0] + 40) + int(7 * d[1] + 40) + int(7 * d[2] + 40)) % 3 == 0 else GOLD if d[1] > 0.86 else RUBY if abs(d[1] - 0.05) < 0.06 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        f = math.tau * (k + 0.5) / 24
        o = X * math.cos(f) + Z * math.sin(f)
        w.sow(o * 940 + UP * (RIM + 40), -o, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "boy", "tray", "stair", "melon", "sun", "ice")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Camels", "membrane": "Headinthesand", "cytoplasm": ("Snowmen", "layers"), "sky": "Cameltrain"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Camel", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
    {"species": "Hare", "element": "Mass", "count": 3},
]
HIVES = []
