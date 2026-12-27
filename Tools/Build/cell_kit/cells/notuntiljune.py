"""A cave in a mountain with doors like a hill, where some very fast aeroplanes are kept."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "notuntiljune"
SEED = 4663
NAME = "Nobody Is Flying Until June"
DESCRIPTION = "From the outside it is a hill with some trees on. If you look for long enough then you can see that the trees are painted. Behind the trees there is a door as thick as a bus, and behind the door there is a cave, and it is full of aeroplanes with their noses in a row. They are very fast. They can be up in the air in four minutes. They have all got their helmets ready on a hook. Only there is a blackbird. She came in under the door in March with some moss, and she had a look round, and she chose the middle one, right in the front of the engine, where it is out of the wind. There are four eggs. The general came down to see. He had a good deal to say about it, and she looked at him with the one eye until he stopped. So there is a notice now. The core is the front of the engine. It has got twenty-two blades and it could suck up a cow. It is keeping perfectly still."
ORIGIN = {
    "maker": "an air force, a hill and a blackbird",
    "today": "if there are eggs in it then it can wait",
    "needs": "a round tunnel in the rock with ribs and lamps going back and back, pointed jets parked nose in all round the sides with their wings folded, big doors at one end half open with trees painted on, pilots sitting on boxes with their helmets on their knees, a general with his hands behind him, a ladder on wheels, a notice on a stick, hoses and a toolbox, and in the middle the huge round front of an engine with twisted fan blades, a spinner with a white swirl on it, and a nest on its bottom lip with a cross blackbird",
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


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)


def engine(w):
    """It could suck up a cow."""
    s = np.cross(UP, FACE)
    v = np.cross(FACE, s)
    w.part = "cowl"
    for z, R, b, t in ((330, 474, 62, W.BLUE), (268, 506, 62, W.BLUE), (190, 520, 84, GOLD), (90, 524, 100, W.BLUE), (-20, 524, 100, W.BLUE), (-130, 512, 100, JADE), (-240, 474, 100, W.BLUE), (-340, 410, 90, W.BLUE)):
        m = int(math.tau * R / 86)
        for k in range(m):
            g = math.tau * (k + 0.5 * (z % 20 > 5)) / m
            o = s * math.cos(g) + v * math.sin(g)
            w.plate(FACE * z + o * R, W.unit(o + FACE * (0.5 if z > 300 else 0)), np.cross(FACE, o), (b * 0.92, 24, math.tau * R / m * 0.94), t)
    w.part = "blade"                                                 # twenty-two of them
    for k in range(22):
        for q in range(5):
            r_ = 178 + 58 * q
            g = math.tau * k / 22 + 0.085 * q
            o = s * math.cos(g) + v * math.sin(g)
            c = np.cross(FACE, o)
            z = math.sqrt(max(0.0, 512 ** 2 - r_ ** 2))
            z = min(z, 455)
            tw = 0.35 + 0.17 * q
            w.plate(FACE * z + o * r_, W.unit(FACE * math.cos(tw) + c * math.sin(tw)), W.unit(o + c * 0.085 * r_ / 58), (math.tau * r_ / 22 * 0.80, 13, 56), RUBY if k % 2 else JADE)
    w.part = "spinner"
    for i in range(210):
        r = math.sqrt((i + 0.5) / 210) * 142
        g = 2.39996 * i
        o = s * math.cos(g) + v * math.sin(g)
        z = 470 + 96 * (1 - (r / 142) ** 2)
        sw = (g - r * 0.040) % math.tau
        w.plate(FACE * z + o * r, W.unit(FACE + o * r / 105), np.cross(FACE, o), (17, 13, 20), GOLD if sw < 1.7 else W.BLUE)
    w.part = "nest"
    c = FACE * 420 - UP * 455
    for q, (R, y) in enumerate(((96, 0), (112, 24), (104, 48))):
        w.ring(c + UP * y, UP, R, 25, 26, 17, GOLD if q % 2 else JADE)
    w.part = "bird"                                                  # with the one eye
    b = c + UP * 82
    p, f, u, z_ = loose(b, UP, W.unit(X * 0.75 + Z * 0.55))
    ball(w, p(0, 0), 56, f, RUBY, 26, 12, tall=1.35)
    ball(w, p(74, 50), 34, u, RUBY, 21, 10)
    for q in range(2):
        w.plate(p(112 + 22 * q, 52), u, f, (24 - 9 * q, 18 - 5 * q, 24), GOLD)
    w.rod([p(-66, 10), p(-120, 46), p(-164, 84)], 34, 10, 50, RUBY, normal=u)
    for e in (-1, 1):
        w.ring(p(86, 62, 32 * e), z_, 10, 9, 9, 7, GOLD)


def jet(w, c, f, t, k=1.0):
    p, fo, u, s = loose(c, UP, f)
    P = [p(x * k, 60 * k) for x in (-150, -80, 0, 80, 150)]
    limb(w, P, 32 * k, t, 40 * k, taper=lambda q: 1.05 - 0.45 * q)
    for q in range(3):
        w.plate(p((186 + 34 * q) * k, 60 * k), u, fo, ((26 - 9 * q) * k, (22 - 6 * q) * k, 36 * k), GOLD if t != GOLD else RUBY)
    w.plate(p(66 * k, 98 * k), u, fo, (24 * k, 18 * k, 70 * k), JADE if t != JADE else GOLD)
    for e in (-1, 1):
        for q in range(3):
            w.plate(p((-20 - 42 * q) * k, 56 * k, e * (56 + 40 * q) * k), u, fo, (38 * k, 9 * k, (150 - 34 * q) * k), t)
        w.plate(p(-128 * k, 112 * k, 24 * e * k), W.unit(s + u * 0.2 * e), W.unit(u - fo * 0.5), (54 * k, 9 * k, 84 * k), GOLD if t != GOLD else RUBY)
        w.ring(p(-40 * k, 8 * k, 44 * e * k), s, 15 * k, 14 * k, 10 * k, 8, W.BLUE)
    w.ring(p(112 * k, 8 * k), s, 13 * k, 14 * k, 9 * k, 8, W.BLUE)


def cave(w):
    w.part = "jet"
    for i, (a, y) in enumerate(((0.62, -560), (2.52, -560), (3.30, -500), (5.98, -500), (4.02, -560), (5.40, -560))):
        c = on_(a, y, 830 if y > -540 else 800)
        jet(w, c, W.unit(-on_(a, 0, 1)), (W.BLUE, JADE, GOLD)[i % 3], 1.05)
    w.part = "rib"
    for z in (620, 300, -20, -340, -660):
        R = math.sqrt(1090 ** 2 - z * z)
        m = int(math.tau * R / 118)
        for k in range(m):
            g = math.tau * k / m
            o = X * math.cos(g) + UP * math.sin(g)
            if math.sin(g) < -0.72:
                continue
            w.plate(Z * z + o * (R - 24), o, np.cross(Z, o), (56, 44, 110), GOLD if z in (300, -340) else RUBY)
        for g in (0.9, math.pi - 0.9, math.pi / 2):                  # lamps
            o = X * math.cos(g) + UP * math.sin(g)
            w.ring(Z * z + o * (R - 108), o, 34, 24, 34, 9, GOLD)
    w.part = "stone"
    skin(w, lambda d: W.BLUE, bump=lambda d: 14 * math.sin(6 * d[0]) * math.sin(5 * d[2]), count=1000, size=(104, 14, 118), rough=0.08, seed=9, base=1144)


def doors(w):
    w.part = "door"                                                  # the trees are painted
    for e in (-1, 1):
        for i in range(4):
            for j in range(-3, 4):
                c = np.array([e * (250 + 92 * i), 118 * j + 40, -790.0 + 26 * i])
                if np.linalg.norm(c) > 1070:
                    continue
                w.plate(c, Z, UP, (86, 34, 110), W.BLUE)
        w.part = "paint"
        for q in range(4):
            c = np.array([e * 390, -120 + 92 * q, -676.0])
            w.plate(c, Z, X, (62, 13, 236 - 52 * q), JADE)
        w.plate(np.array([e * 390, -218, -676.0]), Z, UP, (36, 13, 74), GOLD)
        w.part = "door"


def people(w):
    w.part = "pilot"
    for i in range(3):
        c = np.array([-300.0 - 104 * i, -640.0 + 26 * i, 640.0 - 62 * i])
        w.plate(c + UP * 22, UP, X, (58, 44, 62), (GOLD, JADE, GOLD)[i])
        p, f, u, s = loose(c + UP * 46, UP, W.unit(np.array([0.45, 0, 0.8])))
        limb(w, [p(0, 0), p(0, 62)], 25, W.BLUE, 28)
        ball(w, p(6, 98), 21, u, GOLD, 17, 8)
        ball(w, p(46, 24), 24, u, RUBY, 19, 9)
        for e in (-1, 1):
            w.rod([p(0, 52, 26 * e), p(24, 22, 30 * e), p(42, 20, 26 * e)], 11, 11, 26, W.BLUE, normal=u)
            w.rod([p(10, -2, 13 * e), p(52, -4, 13 * e), p(54, -46, 13 * e)], 14, 14, 32, W.BLUE, normal=s)
    w.part = "general"
    c = np.array([350.0, -640.0, 640.0])
    f = W.unit(np.array([-0.8, 0, -0.35]))
    person(w, c, UP, f, RUBY, k=2.3, arms=((-0.8, -0.8), (-0.8, -0.8)))
    w.ring(c + UP * 222, UP, 32, 14, 25, 10, JADE)
    w.ring(c + UP * 240, UP, 25, 25, 14, 9, JADE)
    w.part = "notice"
    p, f, u, s = loose(np.array([80.0, -760.0, 640.0]), UP, Z)
    w.rod([p(0, 0), p(0, 120)], 13, 13, 42, GOLD, normal=f)
    for y in (142, 188):
        w.plate(p(0, y), f, s, (42, 15, 168), W.BLUE)
        w.plate(p(16, y), f, s, (13, 9, 118), RUBY)


def build(w):
    engine(w)
    people(w)
    doors(w)
    cave(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cowl", "blade", "spinner", "nest", "bird", "jet", "rib", "stone", "door", "paint", "pilot", "general", "notice")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shields", "membrane": "Rigging", "cytoplasm": ("Repairs", "rings"), "sky": "Cloudtops"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
