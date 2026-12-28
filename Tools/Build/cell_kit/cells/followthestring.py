"""A cave that is full of water to the roof, and five people with torches who hope that they turned left."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, turned, angle, choose, line

KEY = "followthestring"
SEED = 2969
NAME = "Follow the String"
DESCRIPTION = "Rule one is follow the string. There are a great many rules, but that is rule one. You tie it on outside, where it is sunny, and you go in, and you let it out behind you. It is quite clear at first. You can see for ever, and it is like flying, and there is a very small white fish with no eyes that does not get out of the way. You put a little arrow on the string, at every bend, and the arrow points home. Rule two is do not kick the bottom, because the bottom is mud, and it has been waiting for ten thousand years for somebody to kick it. The core is the mud. It has just been kicked. There are five of them in here and they have all got hold of the string. They cannot see their hands. Someone is feeling for the arrow. It is all right. It is quite all right. It is pointing both ways."
ORIGIN = {
    "maker": "rain, a very long time, and one careless foot",
    "today": "the way out is only as good as the last person who marked it",
    "needs": "a drowned cave scooped out like the roof of a mouth, one long gold string going round and round through the pillars with arrows on it, five divers with cones of light, blind fish, and a great cloud of mud rolling up",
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

rng = np.random.default_rng(37)


def string(t):
    """Rule one."""
    a = math.pi / 2 + 0.16 + t * math.tau * 2.35
    la = 0.62 * math.sin(2.2 * math.pi * t + 0.4) * min(1, 6 * t) - 0.52 * max(0, 1 - 9 * t)
    r = 760 + 120 * math.sin(7 * t * math.pi)
    d = at(la, a)
    return d * (r if t > 0.05 else 1090 - (1090 - r) * t / 0.05)


PATH = [string(t) for t in np.linspace(0, 1, 400)]
DIVERS = (34, 128, 196, 304, 372)


def line_and_arrows(w):
    w.part = "string"
    w.rod(PATH, 10, 10, 34, GOLD, normal=lambda p: W.unit(p), fill=0.94)
    w.part = "arrow"
    for i in range(14, 396, 21):
        p = PATH[i]
        o = W.unit(p)
        go = W.unit(PATH[i - 1] - PATH[i + 1])
        if i == 203:                                            # it is pointing both ways
            go = -go
        s = np.cross(go, o)
        for e in (-1, 1):
            w.plate(p + s * e * 17 + go * 8 - o * 18, o, W.unit(go - s * e * 0.85), (13, 9, 46), RUBY)
        w.part = "arrow"


def diver(w, i, kick):
    """They have all got hold of the string."""
    w = Big(w, PATH[i], 1.6)
    p = PATH[i]
    fwd = W.unit(PATH[i - 5] - PATH[i])
    up = W.unit(p * -1 - fwd * float(-p @ fwd))
    side = np.cross(fwd, up)
    c = p + up * 46 - fwd * 30
    w.part = "diver"
    q = lambda f, u, s: c + fwd * f + up * u + side * s          # noqa: E731
    limb(w, [q(-46, 0, 0), q(0, 4, 0), q(48, 2, 0)], 27, JADE, 24, lambda t: 0.8 + 0.3 * t)
    ball(w, q(84, 6, 0), 25, up, JADE, 20, 9)
    w.plate(q(107, 4, 0), fwd, side, (17, 9, 34), RUBY)
    for e in (-1, 1):
        limb(w, [q(-52, 0, 13 * e), q(-104, 8 * e * kick, 18 * e), q(-150, 26 * e * kick, 18 * e)], 11, JADE, 24)
        w.plate(q(-184, 34 * e * kick, 18 * e), W.unit(up + fwd * 0.4 * e * kick), fwd, (34, 7, 60), RUBY)
        limb(w, [q(-30, 32, 14 * e), q(38, 32, 14 * e)], 12, GOLD, 24)                                  # two of everything
    limb(w, [q(36, -8, 22), q(66, -30, 14), q(78, -42, 0)], 9, JADE, 22)
    w.part = "torch"
    for k in range(7):
        f = math.tau * k / 7
        o = W.unit(fwd + (up * math.cos(f) + side * math.sin(f)) * 0.24)
        for j in range(3):
            x = q(150 + 70 * j, 0, 0) + (up * math.cos(f) + side * math.sin(f)) * (150 + 70 * j) * 0.24
            if 470 < np.linalg.norm(x) < 1080:
                w.plate(x, W.unit(np.cross(o, np.cross(fwd, o))), o, (6, 5, 52), GOLD)
    w.part = "bubble"
    for k in range(5):
        x = q(96, 40 + 40 * k, 10 * math.sin(2 * k))
        if np.linalg.norm(x) > 470:
            w.ring(x, W.unit(x), 8 + 2.6 * k, 7, 6, 7, W.BLUE, fill=0.8)


def rock(w):
    """Scooped out like the roof of a mouth."""
    w.part = "rock"
    cups = [W.unit(np.array(d) + rng.normal(0, 0.05, 3)) for d in W.fibonacci(230)]
    C = np.array(cups)
    for d in W.fibonacci(3300):
        if d @ Z > 0.84:
            continue
        near = C[int(np.argmax(C @ d))]
        a = angle(d, near)
        p = d * (1146 - 62 * min(1, (a / 0.135) ** 2))
        n = W.unit(d + (d - near * float(d @ near)) * 2.2)
        w.plate(p, n, W.unit(np.cross(n, UP) + 1e-6 * X), (58, 15, 68), RUBY if a > 0.118 else W.BLUE)
    w.part = "pillar"
    for k, d in enumerate(choose(11, 0.62, lambda d: abs(d[1]) < 0.55 and d @ Z < 0.4, 700)):
        foot = np.array([d[0] * 960, 0, d[2] * 960])
        end = math.sqrt(1120 ** 2 - foot @ foot)
        turned(w, foot - UP * end, UP, [(0, 120), (end * 0.5, 62), (end, 46), (end * 1.5, 66), (end * 2, 130)], lambda t, f: JADE if int(t * 14) % 5 == 2 else W.BLUE, 46, 46, 15, skip=lambda p: np.linalg.norm(p) > 1140)
    w.part = "fish"                                             # they do not get out of the way
    for k in range(34):
        d = W.unit(rng.normal(0, 1, 3))
        if d @ Z > 0.7:
            continue
        c = d * rng.uniform(620, 1000)
        f = W.unit(line(d, rng.uniform(0, 6)))
        limb(w, [c - f * 24, c, c + f * 26], 9, W.BLUE, 17, lambda t: 0.6 + 0.6 * math.sin(math.pi * t))
        w.plate(c - f * 38, np.cross(f, d), W.unit(f + d * 0.4), (20, 6, 24), W.BLUE)


def mud(w):
    """It has been waiting for ten thousand years."""
    w.part = "mud"
    for n, d in enumerate(W.fibonacci(52)):
        r = 78 + 34 * math.sin(5 * n)
        if d @ Z > 0.88:
            continue
        c = d * (438 + 16 * math.sin(3 * n))
        ball(w, c, r, d, (RUBY, GOLD, W.BLUE)[n % 3] if n % 2 else RUBY, 36, 12, skip=lambda o, c=c, r=r: (c + o * r) @ W.unit(c) < 454 or np.linalg.norm(c + o * r) < 452)


def build(w):
    line_and_arrows(w)
    for k, i in enumerate(DIVERS):
        diver(w, i, 1 if k % 2 else -1)
    mud(w)
    rock(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if math.sin(9 * d[0] + 5 * d[1]) + math.sin(8 * d[2] - 4 * d[1]) > 0.2 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        d = at((0.45, -0.45)[k % 2], math.tau * (k + 0.25) / 24)
        w.sow(d * 1060, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "arrow", "string", "diver", "torch", "bubble", "mud", "pillar", "fish")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Wrongwayround", "cytoplasm": ("Drop", "clumps"), "sky": "Attheplugend"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Frogspawn", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "TubeWorm", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Olm", "element": "Time", "count": 3},
    {"species": "Crayfish", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
    {"species": "Copepod", "element": "Mass", "count": 3},
]
HIVES = []
