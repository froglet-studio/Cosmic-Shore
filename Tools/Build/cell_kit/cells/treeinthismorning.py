"""A lot of tall round stone pipes with nothing in them, and every one was a tree when the lava came."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, angle, choose, line

KEY = "treeinthismorning"
SEED = 3407
NAME = "There Was a Tree Here This Morning"
DESCRIPTION = "It came through the wood at about the speed of an old lady with shopping. Nobody had to run. The trees could not have run in any case. It was as hot as anything, and it went round each one and put its arms about it, and the outside bit of the lava went hard. It was the sap that did that. So there was a tree with a stone coat on. The tree said oh, and it was gone. It went up as steam and a small blue flame. Then the lava found the way down to the sea, and it all ran out underneath, and there were the coats, standing in the empty wood, with nobody in them. Put your head in at the top. You can see the bark. You can see where a branch was. The core is the last bit that has not cooled down. It keeps looking round at them all. It says that it only wanted to hold on to something."
ORIGIN = {
    "maker": "a wood, a slow river of fire, and wet bark",
    "today": "something that has gone can leave its shape behind it",
    "needs": "tall hollow pipes of rock standing up all round with bright insides and bark printed in them, ropes of folded lava in curves across the ground, and a few small flames",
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

SPOTS = choose(34, 0.32, lambda d: d @ Z < 0.80 and d[1] < 0.93, seed=31)


def coat(w, i, d):
    """You can see where a branch was."""
    r = np.random.default_rng(i)
    up = W.unit(-d + r.normal(0, 0.10, 3))
    tall = r.uniform(250, 470)
    wide = r.uniform(54, 86)
    foot = d * 1100
    u, v = W.tangent_pair(up)
    n = max(8, int(math.tau * wide / 36))
    rows = int(tall / 46)
    limbat = (r.integers(2, max(3, rows - 1)), r.uniform(0, math.tau))
    inner = (GOLD, RUBY, JADE)[i % 3]
    for a in range(rows):
        h = 46 * (a + 0.5)
        flare = wide * (1.0 + 0.55 * max(0, 1 - h / 90))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            o = u * math.cos(f) + v * math.sin(f)
            if a == rows - 1 and r.uniform() < 0.35:
                continue
            w.part = "coat"
            w.plate(foot + up * h + o * (flare + 13), o, up, (math.tau * (flare + 13) / n * 0.92, 12, 43), (RUBY, JADE, GOLD)[i % 3] if a % 4 else W.BLUE)
            if b % 2 == a % 2:
                w.part = "bark"
                w.plate(foot + up * h + o * (flare - 6), o, up, (math.tau * flare / n * 0.80, 9, 40), inner)
    w.part = "lip"
    w.ring(foot + up * (tall + 2), up, wide + 6, 30, 13, n, inner, face="axis", fill=0.9)
    f = limbat[1]
    o = u * math.cos(f) + v * math.sin(f)
    c = foot + up * (tall * 0.62) + o * (wide + 22)
    w.part = "branch"
    limb(w, [c, c + (o + up * 0.6) * 62], 19, (RUBY, JADE, GOLD)[i % 3], 30)
    w.ring(c + (o + up * 0.6) * 74, W.unit(o + up * 0.6), 16, 14, 11, 8, inner, face="axis")


def ropes(w):
    """It was as hot as anything, and it went round each one."""
    w.part = "rope"
    for i in range(46):
        la = -math.pi / 2 + math.pi * (i + 0.5) / 46
        n = max(4, int(math.tau * math.cos(la) * 1120 / 82))
        for k in range(n):
            lo = math.tau * (k + 0.5 * (i % 2)) / n
            sag = 0.10 * math.cos(5 * lo) + 0.05 * math.cos(11 * lo)
            d = at(la + sag * math.cos(la), lo)
            if d @ Z > 0.80 or min(angle(d, q) for q in SPOTS) < 0.085:
                continue
            tilt = 0.10 * -5 * math.sin(5 * lo) - 0.55 * math.sin(11 * lo)
            e = W.unit(np.cross(UP, d))
            go = W.unit(e + np.cross(d, e) * tilt)
            w.plate(d * (1130 - 22 * (i % 2)), d, go, (52, 20 + 14 * (i % 2), 80), W.BLUE)


def flames(w):
    w.part = "flame"
    for i in (2, 9, 17, 25, 33, 40):
        if i >= len(SPOTS):
            continue
        d = SPOTS[i]
        s = W.tangent_pair(d)[0]
        for j, (h, r) in enumerate(((640, 34), (592, 26), (552, 17), (522, 9))):
            w.ring(d * (h + 60) + s * 12 * math.sin(j * 1.9), d, r, 34, 11, max(6, int(r / 4)), JADE if j < 2 else GOLD, fill=0.9)


def build(w):
    w.part = "eyes"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.18, ((24, RUBY, 46), (64, W.BLUE, 34), (92, JADE, 24)))
    flames(w)
    for i, d in enumerate(SPOTS):
        coat(w, i, d)
    ropes(w)
    w.part = "mouth"
    w.ring(spot(FACE, 0, -0.32, 478)[0], FACE, 40, 24, 14, 11, JADE, face="axis")
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: GOLD if math.sin(6 * d[0] + 4 * math.sin(5 * d[1])) * math.sin(6 * d[1] + 2 * d[2]) > -0.28 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eyes", "mouth", "flame", "lip", "bark")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Nothingtowear", "cytoplasm": ("Ash", "streams"), "sky": "Nearlycalm"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Gecko", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Cinder", "element": "Charge", "count": 3},
    {"species": "Moth", "element": "Space", "count": 4},
    {"species": "Swift", "element": "Mass", "count": 3},
]
HIVES = []
