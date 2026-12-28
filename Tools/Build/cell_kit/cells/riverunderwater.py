"""The bottom of a very deep round pool, where there is a second river, with trees along it, under the water."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, line

KEY = "riverunderwater"
SEED = 3391
NAME = "There Is a River down There"
DESCRIPTION = "You go down and down, and the light is a green plate a long way over your head. There is nothing here at all, it is only clear. And then you see it, and you stop, and you check the little dial. There is a river. It is going along between its banks, at the bottom of the water, with a bit of mist on it. There are trees. They have dropped some leaves. You think, I had better not fall in. So you go to the edge, very slowly, and you put your hand in the river, and your hand goes, and it comes back. It is only where the sweet water sits on top of the salt. They do not care to mix. The core is a diver who has forgotten what she came down for. She has got nine minutes. She would like to walk along the bank for a bit and find out who lives there."
ORIGIN = {
    "maker": "rain above, sea below, and a lot of leaves that fell in",
    "today": "two things can lie side by side for a very long time and not mix",
    "needs": "a wide winding band of bright flat mist low down in a dark round shaft, with bare trees and branches standing out of it, fallen leaves on the banks, a ring of light at the top and divers with lamps",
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

MIST = -500.0


def bank(x):
    return 250 * math.sin(x / 330) + 60 * math.sin(x / 140 + 1)


def river(w):
    """It is going along between its banks, at the bottom of the water."""
    for ix in range(-15, 16):
        for iz in range(-15, 13):
            x, z = ix * 68.0, iz * 68.0
            m = z - 300 - bank(x) * 0.8
            m2 = z + 520 - bank(x + 400) * 0.8
            off = min(abs(m), abs(m2))
            y = MIST + (8 * math.sin(x / 90 + z / 60) if off < 130 else 26 + min(60, (off - 130) * 0.35))
            p = np.array([x, y, z])
            if np.linalg.norm(p) > 1080 or W.unit(p) @ Z > 0.82:
                continue
            if off < 130:
                w.part = "river"
                slope = (0.8 * (250 / 330 * math.cos(x / 330)))
                go = W.unit(X + Z * slope)
                w.plate(p, UP, go, (60, 9, 62), JADE if off < 96 else W.BLUE)
            else:
                w.part = "bank"
                w.plate(p, UP, Z, (63, 16, 63), GOLD if 130 <= off < 172 else W.BLUE)


def tree(w, foot, tall, seed):
    """They have dropped some leaves."""
    r = np.random.default_rng(seed)
    lean = np.array([r.normal(0, 0.12), 1.0, r.normal(0, 0.12)])
    top = foot + W.unit(lean) * tall
    w.part = "tree"
    limb(w, [foot, (foot + top) / 2 + r.normal(0, 16, 3), top], 21, RUBY, 38, lambda t: 1.25 - 0.7 * t)
    for i in range(6):
        t = 0.38 + 0.11 * i
        a = foot + (top - foot) * t
        f = i * 2.4 + r.uniform(0, 1)
        o = X * math.cos(f) + Z * math.sin(f)
        b = a + (o * 0.9 + UP * 0.75) * tall * (0.52 - 0.32 * t)
        c = b + (o * 0.35 + UP) * tall * 0.16
        w.rod([a + o * 22, b, c], 15, 15, 48, RUBY, normal=np.cross(o, UP))
        d = b + (o * 1.0 + np.cross(o, UP) * 0.6 + UP * 0.2) * tall * 0.13
        w.rod([b, d], 10, 10, 40, RUBY, normal=UP)


def shaft(w):
    rows = 40
    for i in range(rows):
        la = -0.62 + 1.80 * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1120 / 84))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80:
                shelf = 40 * math.sin(la * 17 + math.sin(3 * math.tau * k / n))
                w.part = "shelf" if shelf > 30 else "wall"
                w.plate(d * (1118 - shelf), W.unit(d + UP * 0.3 * math.cos(la * 17)), np.cross(UP, d), (60, 16, 78), JADE if shelf > 36 and la > 0.62 else W.BLUE)
    w.part = "daylight"
    for r, team in ((120, GOLD), (210, GOLD), (300, JADE)):
        w.ring(UP * 1050, UP, r, 40, 13, int(r / 9), team, face="axis", fill=0.86)
    for k in range(9):
        f = math.tau * k / 9 + 0.2
        o = X * math.cos(f) + Z * math.sin(f)
        a, b = o * 200 + UP * 1010, o * 430 + UP * (520 + 60 * (k % 3))
        w.part = "beam"
        w.rod([a, b], 12, 12, 100, GOLD if k % 3 else JADE, normal=np.cross(o, UP), fill=0.72)


def diver(w, c, go, k, coat):
    p, f, u, s = loose(c, W.unit(UP - go * (go @ UP)), go)
    w.part = "diver"
    limb(w, [p(-50 * k, 0), p(30 * k, 0)], 20 * k, coat, 22 * k)
    ball(w, p(54 * k, 6 * k), 17 * k, u, GOLD if coat != GOLD else RUBY, 16 * k, 8)
    for e in (-1, 1):
        limb(w, [p(-52 * k, 0, 12 * e * k), p(-104 * k, (10 * e) * k, 16 * e * k)], 9 * k, coat, 22 * k)
        w.plate(p(-134 * k, 14 * e * k, 18 * e * k), W.unit(u + f * 0.3 * e), f, (26 * k, 9, 48 * k), JADE if coat != JADE else GOLD)
        limb(w, [p(18 * k, -8 * k, 20 * e * k), p(66 * k, -26 * k, 26 * e * k), p(100 * k, -34 * k, 14 * e * k)], 7 * k, coat, 20 * k)
        limb(w, [p(-34 * k, 28 * k, 11 * e * k), p(22 * k, 28 * k, 11 * e * k)], 10 * k, JADE if coat != JADE else GOLD, 20 * k)
    w.part = "bubble"
    for i in range(6):
        r = (9 + 3 * i) * k * 0.8
        w.ring(p(70 * k, 0) + UP * (50 + 52 * i) * k + X * 16 * math.sin(i * 2) * k, W.unit(Z + X * 0.3), r, 9, 9, max(6, int(r / 3)), W.BLUE, face="axis")


def build(w):
    diver(w, np.array([-430.0, -90, 480]), W.unit(X * 0.8 - UP * 0.5 - Z * 0.1), 1.35, GOLD)
    diver(w, np.array([540.0, 230, 100]), W.unit(-X * 0.7 - UP * 0.6 + Z * 0.2), 1.35, RUBY)
    for i, (x, z, tall) in enumerate(((400, 480, 330), (-560, 160, 420), (640, 40, 460), (-300, -610, 520), (330, -760, 480), (-760, -330, 430), (120, -900, 420))):
        tree(w, np.array([x, MIST - 10.0, z]), tall, 40 + i)
    w.part = "leaf"
    rng = np.random.default_rng(12)
    for i in range(150):
        f, r = rng.uniform(0, math.tau), rng.uniform(300, 960)
        c = np.array([r * math.cos(f), MIST + rng.uniform(96, 130), r * math.sin(f)])
        if W.unit(c) @ Z < 0.80 and np.linalg.norm(c) < 1080:
            g = rng.uniform(0, math.tau)
            w.plate(c, W.unit(UP + rng.normal(0, 0.25, 3)), X * math.cos(g) + Z * math.sin(g), (20, 9, 38), GOLD if i % 3 else RUBY)
    river(w)
    shaft(w)
    w.part = "mask"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.27 * e, 0.14, ((22, RUBY, 42), (60, JADE, 34), (88, GOLD, 24)))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d[1] > 0.66 else JADE if abs(d @ X) < 0.90 and abs(d[1] - 0.16) < 0.055 and d @ Z < 0.72 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "diver", "mask", "tree", "leaf", "bubble", "river")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Beaverlodge", "membrane": "Highdive", "cytoplasm": ("Smile", "streams"), "sky": "Anglers"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Koi", "element": "Mass", "count": 2},
    {"species": "Crayfish", "element": "Time", "count": 4},
    {"species": "Eel", "element": "Charge", "count": 3},
    {"species": "Salamander", "element": "Space", "count": 4},
    {"species": "Heron", "element": "Mass", "count": 3},
]
HIVES = []
