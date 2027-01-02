"""Two very long pipes and a light, listening for something bumping into something else, a billion years ago."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "lastonewasaraven"
SEED = 4643
NAME = "The Last One Was a Raven"
DESCRIPTION = "There were two black holes and they went round each other, and round, and faster, and then they were one. That was a billion years ago and nobody was in. But it was such a bump that it made everything there is wobble, like a carpet when you shake one end, and the wobble is still coming. So they built two pipes, each as long as a walk to the shops and back, and shone a light down both, and hung up a mirror on the end of each, on threads as thin as hair. If the wobble comes then one pipe gets a very little bit longer. It is much less than an atom. You must not slam a door. You must not drive a lorry. One day there was a tap, and a tap, and a tap, and they all jumped up, and it was a raven outside pecking the ice off a pipe. It was thirsty. The core is the bump. It goes whoop. It lasts for less time than it takes to say it, and it is the best noise that anybody in there has ever heard."
ORIGIN = {
    "maker": "two black holes, and some very patient people",
    "today": "if you hear a whoop then write it down",
    "needs": "two huge ribbed pipes going off to the left and right with a bright straight beam down the middle of each and a round mirror hanging on threads at the end, a wall made of a net of lines that swells and shrinks in a spiral like a shaken carpet, two dark whirlpools going into one in the middle with two bright arms, people in headphones at desks with their hands up for quiet, a lorry that has been stopped, a line on a screen that wiggles faster and faster and then stops, and a raven on the pipe with an icicle in its beak",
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


def bump(w):
    """It goes whoop."""
    w.part = "bump"
    s = np.cross(UP, FACE)
    v = np.cross(FACE, s)
    def arms(x, y, d):
        a = math.atan2(d @ v, d @ s)
        r = math.acos(max(-1, min(1, d @ FACE)))
        if r < 0.17:
            return None
        g = (a + 3.1 * math.log(r + 0.12)) % math.tau
        if g < 0.86:
            return GOLD
        if abs(g - math.pi) < 0.43:
            return JADE
        return RUBY if 0.86 < g < 1.25 or 0.43 < g - math.pi < 0.82 else (W.BLUE if int(r * 9) % 3 else None)
    coat(w, arms, 1350, 494, (31, 16, 48), along=lambda d: np.cross(FACE, d) + 0.32 * (d - FACE * (d @ FACE)) + 1e-3 * X)
    w.part = "hole"
    for e in (-1, 1):
        p, n = spot(FACE, 0.088 * e, 0.05 * e, 505)
        for R, b in ((36, 16), (20, 12)):
            w.ring(p, n, R, 24, b, 9, RUBY if R > 30 else W.BLUE)


ARMS = [W.unit(np.array([0.90 * e, 0.02, -0.22])) for e in (-1, 1)]


def pipes(w):
    """Each as long as a walk to the shops and back."""
    for j, d in enumerate(ARMS):
        a, b = W.tangent_pair(d)
        w.part = "pipe"
        for i in range(8):
            r_ = 640 + 62 * i
            w.ring(d * r_, d, 196, 30, 26, 18, JADE if i % 2 else W.BLUE)
            if i < 7:
                for q in range(6):
                    g = math.tau * q / 6 + 0.26
                    w.plate(d * (r_ + 31) + (a * math.cos(g) + b * math.sin(g)) * 214, a * math.cos(g) + b * math.sin(g), d, (24, 14, 60), W.BLUE)
        w.part = "light"
        w.rod([d * 560, d * 1010], 15, 15, 74, GOLD, normal=a)
        w.part = "mirror"
        for R, t in ((92, RUBY), (64, W.BLUE), (36, W.BLUE)):
            w.ring(d * 1046, d, R, 34, 25, max(8, int(math.tau * R / 40)), t)
        for z in (-1, 1):
            w.rod([d * 1046 + UP * 90 + np.cross(d, UP) * 40 * z, d * 1046 + UP * 176 + np.cross(d, UP) * 24 * z], 5, 5, 40, GOLD, normal=d)


def carpet(w):
    """Like a carpet when you shake one end."""
    w.part = "net"
    def out(d):
        s = np.cross(UP, FACE)
        v = np.cross(FACE, s)
        r = math.acos(max(-1, min(1, d @ FACE)))
        a = math.atan2(d @ v, d @ s)
        return math.sin(2 * a + 8.5 * r), r
    rows = 25
    for i in range(rows):
        r = 0.72 + (math.pi - 0.90) * i / (rows - 1)
        m = int(math.tau * math.sin(r) * 1090 / 92)
        s = np.cross(UP, FACE)
        v = np.cross(FACE, s)
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m
            o = s * math.cos(a) + v * math.sin(a)
            d = FACE * math.cos(r) + o * math.sin(r)
            h, _ = out(d)
            if any(d @ q > 0.955 for q in ARMS):
                continue
            along = np.cross(FACE, o)
            w.plate(d * (1106 - 62 * h), W.unit(d - 0.30 * math.cos(2 * a + 8.5 * r) * along), along, (28 + 22 * (h > 0), 15, 84), GOLD if h > 0.80 else JADE if h > 0.30 else W.BLUE if h > -0.55 else RUBY)


def hush(w):
    w.part = "desk"
    for j, (c, f) in enumerate(((np.array([-470.0, -560.0, 560.0]), np.array([0.9, 0, -0.5])), (np.array([470.0, -560.0, 560.0]), np.array([-0.9, 0, -0.5])), (np.array([-250.0, -690.0, 500.0]), np.array([0.3, 0, -0.9])))):
        p, f, u, s = loose(c, UP, W.unit(f))
        t = (RUBY, JADE, GOLD)[j]
        w.part = "folk"
        person(w, p(0, 0), UP, f, t, k=1.9, arms=((0.6, 1.6), (0.9, 0.0)))
        for e in (-1, 1):
            w.ring(p(4, 160, 27 * e), s, 12, 14, 14, 7, GOLD if t != GOLD else RUBY)
        for q in range(5):
            g = math.pi * (q + 0.5) / 5
            w.plate(p(4, 164 + 32 * math.sin(g), 32 * math.cos(g)), W.unit(u * math.sin(g) + s * math.cos(g)), f, (12, 8, 14), GOLD if t != GOLD else RUBY)
        w.part = "desk"
        for z in (-50, 0, 50):
            w.plate(p(94, 62, z), u, f, (46, 13, 90), W.BLUE)
        w.plate(p(110, 118, 0), f, s, (62, 12, 104), JADE if t != JADE else GOLD)
    w.part = "wiggle"                                                # faster and faster and then stops
    prev = None
    for i in range(62):
        t = i / 61
        x = 560 * (t - 0.5) * 2
        y = 640 + (26 + 96 * t ** 3) * math.sin(9 + 26 * t ** 2.4 * 1.5) * (1 if t < 0.93 else 0.08)
        c = np.array([-x, y, 420.0 - 0.0007 * x * x])
        if prev is not None:
            w.plate((c + prev) / 2, Z, c - prev, (17, 13, np.linalg.norm(c - prev) * 0.97), GOLD)
        prev = c
    w.part = "raven"                                                 # it was thirsty
    c = ARMS[1] * 790 + UP * 262 + Z * 40
    p, f, u, s = loose(c, UP, W.unit(np.array([-0.95, 0, 0.35])))
    ball(w, p(0, 40), 50, f, RUBY, 26, 12, tall=1.5)
    ball(w, p(84, 92), 33, u, RUBY, 21, 10)
    for q in range(3):
        w.plate(p(122 + 22 * q, 92 - 5 * q), u, f, (26 - 7 * q, 22 - 6 * q, 24), GOLD)
    w.rod([p(172, 96), p(172, 20)], 12, 12, 30, W.BLUE, normal=s, taper=lambda t: 1.2 - 0.9 * t)
    w.ring(p(98, 104, 32), s, 8, 7, 8, 6, GOLD)
    for q in (-1, 0, 1):
        w.plate(p(-112, 30, 17 * q), u, W.unit(-f - u * 0.2 + s * 0.16 * q), (17, 9, 92), RUBY)
    for e in (-1, 1):
        w.plate(p(-10, 50, 54 * e), s, W.unit(-f - u * 0.2), (44, 9, 116), W.BLUE)
    w.part = "lorry"
    p, f, u, s = loose(np.array([330.0, -760.0, -300.0]), UP, W.unit(np.array([-1.0, 0, 0.1])))
    for i in range(4):
        for z in (-1, 1):
            w.plate(p(-120 + 62 * i, 84, 56 * z), s, f, (104, 14, 58), GOLD)
        w.plate(p(-120 + 62 * i, 142), u, f, (104, 14, 58), GOLD)
    for z in (-1, 1):
        w.plate(p(138, 62, 50 * z), s, f, (72, 14, 66), RUBY)
        for x in (-100, 20, 130):
            w.ring(p(x, 12, 58 * z), s, 24, 20, 15, 9, JADE)
    w.plate(p(176, 62), f, s, (70, 14, 92), RUBY)
    w.plate(p(138, 104), u, f, (100, 13, 66), RUBY)


def build(w):
    bump(w)
    hush(w)
    pipes(w)
    carpet(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bump", "hole", "pipe", "light", "mirror", "net", "folk", "desk", "wiggle", "raven", "lorry")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Churchorgan", "cytoplasm": ("Drop", "rings"), "sky": "Phonographs"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Firefly", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
