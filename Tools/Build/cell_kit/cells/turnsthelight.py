"""A zinc mine in some hills, where the guide has got two torches and only one of them is any good."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, angle, choose, line

KEY = "turnsthelight"
SEED = 3257
NAME = "Wait Until He Turns the Light On"
DESCRIPTION = "It is grey. He takes you in, and there it is, and it is a wall, and it is grey. There is a boy who says so. The man says that they dug here for a hundred and fifty years, and there is a pump that he would like to show you. He shows you the pump. The boy sits down on the floor. Then he says, now stand still, please, everybody, and he puts his torch out. It is as black as a boot. He has got another one in his other pocket. It is a poor sort of a torch, it is a dull thing, you can hardly see that it is on. He turns it on the wall. And the wall is green. It is green and red and orange, in big splashes, all over, it is up the sides and across the roof, and it is as bright as a shop. It had been doing nothing. He has done this four times a day for thirty years. He was not looking at the wall. He never does. He looks at the boy."
ORIGIN = {
    "maker": "some grey rock, and a man with a second torch",
    "today": "a great many things are only waiting for the right light",
    "needs": "plain rough rock, and on it splashes of three bright colours in cracked patches with veins running from one to the next, set out in a great round spot of light, and people in hats with their mouths open",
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

rng = np.random.default_rng(90)
SPLASH = [(d, (JADE, RUBY, GOLD, JADE, GOLD)[i % 5], 0.15 + 0.13 * rng.random(), rng.uniform(0, 6.28)) for i, d in enumerate(choose(38, 0.40, lambda d: d @ Z < 0.72, 900))]


def rock(w):
    """It had been doing nothing."""
    a = rng.normal(0, 1, (3600, 3))
    for i, d in enumerate(W.fibonacci(3600)):
        if d @ Z > 0.80:
            continue
        team, deep = W.BLUE, 0
        for m, t, r, ph in SPLASH:
            g = angle(d, m)
            if g < r * 1.5:
                u, v = W.tangent_pair(m)
                b = math.atan2(d @ v, d @ u)
                edge = r * (1 + 0.32 * math.sin(3 * b + ph) + 0.18 * math.sin(7 * b + 2 * ph))
                if g < edge:
                    team, deep = t, 1
                    if g < edge * 0.45:
                        team = {JADE: RUBY, RUBY: GOLD, GOLD: JADE}[t]
                    break
        n = W.unit(d + a[i] * (0.03 if deep else 0.12))
        w.part = "splash" if deep else "rock"
        w.plate(d * (1115 - 40 * deep - 26 * abs(math.sin(5 * d[0]) * math.sin(4 * d[1] + 1))), n, line(n, 0.0), (62, 17, 60) if deep else (66, 17, 72), team)


def veins(w):
    """Up the sides and across the roof."""
    w.part = "vein"
    for i, (m, t, r, ph) in enumerate(SPLASH):
        near = sorted(range(len(SPLASH)), key=lambda j: angle(m, SPLASH[j][0]))[1:3]
        for j in near:
            q = SPLASH[j][0]
            pts = []
            for s in np.linspace(0.12, 0.88, 14):
                d = W.unit(m * (1 - s) + q * s)
                e = np.cross(m, q)
                pts.append(W.unit(d + W.unit(e) * 0.05 * math.sin(9 * s + ph)) * 1058)
            if all(W.unit(p) @ Z < 0.78 for p in pts):
                w.rod(pts, 19, 12, 44, t, normal=lambda p: W.unit(p), fill=0.9)


def party(w):
    """He looks at the boy."""
    w.part = "ledge"
    c = np.array([-560.0, -440.0, 430.0])
    for a in range(-4, 5):
        for b in range(-3, 4):
            p = c + X * 74 * a + Z * 70 * b
            if 520 < np.linalg.norm(p) < 1040:
                w.plate(p - UP * 14, UP, Z, (70, 20, 66), W.BLUE)
    w.part = "party"
    look = W.unit(-X * 0.6 - Z * 0.3 + UP * 0.0)
    for i, (x, z, k, coat) in enumerate(((-130, 60, 1.6, RUBY), (-40, -40, 1.5, W.BLUE), (50, 70, 1.6, GOLD), (140, -30, 0.95, GOLD))):
        foot = c + np.array([x, 0, z])
        if 470 < np.linalg.norm(foot + UP * 60) :
            person(w, foot, UP, W.unit(Z * 0.9 + X * (0.2 - 0.15 * i)), coat, k=k, arms=((0.7, 0.2), (0.6, -0.5)))
            turned(w, foot + UP * 92 * k, UP, [(0, 21 * k), (6 * k, 20 * k), (8 * k, 13 * k), (20 * k, 7 * k)], lambda t, f: JADE, 12, 14, 6)
    man = c + np.array([230, 0, 60])
    w.part = "guide"
    person(w, man, UP, W.unit(Z * 0.5 - X), JADE, k=1.75, arms=((1.2, 1.1), (0.4, -0.7)))
    w.part = "beam"
    tip = man + UP * 170 + W.unit(Z * 0.5 - X) * 70
    to = np.array([300.0, 640.0, 560.0])
    for j in range(9):
        t = (j + 0.5) / 9
        p = tip + (to - tip) * t
        if 500 < np.linalg.norm(p) < 1050:
            w.ring(p, W.unit(to - tip), 22 + 100 * t, 44, 8, 7 + 2 * j, RUBY if j % 2 else JADE, fill=0.35)


def build(w):
    party(w)
    veins(w)
    rock(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: JADE if math.sin(4 * d[0] + 1) + math.sin(5 * d[1]) + math.sin(4 * d[2] + 2) > 1.0 else GOLD if math.sin(5 * d[0] + 3) + math.sin(4 * d[1] + 2) + math.sin(5 * d[2]) > 1.2 else RUBY if math.sin(5 * d[0]) + math.sin(5 * d[1] + 4) + math.sin(4 * d[2] + 5) > 1.25 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.55, 0.15)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 1010, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "guide", "party", "beam", "ledge", "vein")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Hands", "cytoplasm": ("Procession", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "WhipSpider", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
    {"species": "Mouse", "element": "Mass", "count": 3},
]
HIVES = []
