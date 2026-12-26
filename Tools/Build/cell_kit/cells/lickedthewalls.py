"""The inside of a small round ball, ten miles up, in May 1931, with two men in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, turned, line

KEY = "lickedthewalls"
SEED = 5160
NAME = "They Had to Lick the Walls"
DESCRIPTION = "Nobody had ever been that high. So a very tall professor had a ball made, by some people who made barrels for beer, and he painted one half of it black and one half of it white, and hung it under a balloon. If you are cold then you turn the black side to the sun. He and his friend had baskets on their heads, turned upside down, with a cushion in, because they could not get any proper helmets. They went up at four in the morning while they were still asking whether they could. In twenty-eight minutes they were nine miles high. Then it whistled. There was a hole. They filled it up with cotton wool and some grease. Then the motor broke, so the ball stuck with the black side to the sun, and it was a hundred degrees. They had one bottle of water. Then they pulled the rope to come down, and the rope was in a knot. So they sat there. All day. Everybody underneath thought that they were dead, and the newspapers said so. There was some frost on the walls, on the white side, and they licked it. When the sun went down the balloon got cold, and it came down by itself, very gently, on a glacier, in the dark, and they got into the balloon and went to sleep. The core is what was in the window. The sky was black, at lunch time. They were the first two people who had ever seen that it is round. He said that it looked like a dish with the edge turned up."
ORIGIN = {
    "maker": "some people who made barrels for beer",
    "today": "if you are thirsty then try the wall",
    "needs": "the inside of a metal ball riveted together out of curved plates, one half of it dark and one half of it white with frost, eight round windows with a black sky and stars in them, two men sitting on boxes with laundry baskets on their heads, barometers, glass flasks and copper pipes, a bottle of liquid air smoking, a hole stuffed with cotton wool, ropes, one of them in a very bad knot, sandbags, a puddle of quicksilver rolling round the floor, and in the middle the world, with clouds and mountains and sea on it, inside a big brass window with bolts",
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

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



FL = -600.0


def world_(w):
    """They were the first two people who had ever seen that it is round."""
    def h(d):
        return math.sin(2.6 * d[0] + 1.2 * math.sin(3.4 * d[1])) + math.sin(3.1 * d[1] - 2.2 * d[2] + 1.0) + 0.7 * math.sin(5.3 * d[2] + 4.1 * d[0]) + 0.4 * math.sin(9.0 * d[0] - 7 * d[1])
    w.part = "world"
    for d in W.fibonacci(1500):
        q = h(d); t = np.cross(UP, d); t = W.unit(t) if np.linalg.norm(t) > 0.05 else X
        if d[1] > 0.93 or d[1] < -0.93:
            w.plate(d * 492, d, t, (44, 18, 48), W.BLUE); continue
        w.plate(d * (500 if q > 0.25 else 484), d, t, (42, 26 if q > 0.25 else 12, 47), GOLD if q > 0.25 else JADE)
    w.part = "mountain with snow on"
    for d in W.fibonacci(900):
        q = h(d)
        if q > 1.45 and abs(d[1]) < 0.9:
            w.rod([d * 512, d * 536, d * 560], 32, 32, 22, RUBY, normal=X if abs(d[0]) < 0.9 else UP, taper=lambda t: 1.2 - 0.9 * t)
    w.part = "cloud"
    r = np.random.default_rng(7)
    for q in range(17):
        d = W.unit(r.normal(0, 1, 3) * np.array([1, 0.7, 1])); s = W.unit(np.cross(UP, d)); v = np.cross(d, s)
        for i in range(-3, 4):
            for e in (0, 1):
                if e and abs(i) > 1:
                    continue
                p = W.unit(d + s * 0.098 * i + v * (0.075 * e + 0.05 * math.sin(i + q))); w.plate(p * 578, p, np.cross(UP, p), (30, 15, 48), W.BLUE)
    w.part = "brass window round it"
    n = FACE; s = np.cross(UP, FACE); u = np.cross(n, s)
    for R, t, b in ((640, GOLD, 50), (692, RUBY, 44)):
        m = int(math.tau * R / 74)
        for k in range(m):
            g = math.tau * k / m; o = s * math.cos(g) + u * math.sin(g); w.plate(o * R + n * 30, n, np.cross(n, o), (b, 44, math.tau * R / m * 0.92), t)
    w.part = "bolt"
    for k in range(18):
        g = math.tau * (k + 0.5) / 18; o = s * math.cos(g) + u * math.sin(g); w.ring(o * 668 + n * 62, n, 19, 22, 17, 7, GOLD); w.plate(o * 668 + n * 74, n, o, (20, 18, 20), JADE)


def ball_(w):
    r = np.random.default_rng(5); wins = [W.unit(np.array(p)) for p in ((-0.92, 0.28, 0.28), (0.92, 0.28, 0.28), (-0.85, 0.1, -0.52), (0.85, 0.1, -0.52), (-0.35, 0.55, -0.76), (0.35, 0.55, -0.76), (0.0, -0.05, -1.0), (0.0, 0.97, -0.2))]
    rows = 25
    for i in range(rows):
        la = -1.45 + 2.9 * (i + 0.5) / rows; m = max(4, int(math.tau * 1090 * math.cos(la) / 128))
        for k in range(m):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / m)
            if d @ Z > 0.74 or max(float(d @ p) for p in wins) > 0.981:
                continue
            w.part = "plate of the ball"; w.plate(d * 1090, d, np.cross(UP, d), (112, 16, math.tau * 1090 * math.cos(la) / m * 0.96), W.BLUE)
            if d[0] > 0.12:
                w.part = "frost"
                for q in range(2 if d[0] > 0.45 else 1):
                    p = d * 1070 + W.unit(np.cross(d, r.normal(0, 1, 3))) * 32
                    for a_ in range(3):
                        g = math.pi * a_ / 3 + r.random(); s, v = W.tangent_pair(d); w.plate(p - d * 12 * a_, d, s * math.cos(g) + v * math.sin(g), (7, 7, 46), JADE)
            elif (i + k) % 2 == 0:
                w.part = "rivet"; s, v = W.tangent_pair(d); w.plate(d * 1068 + np.cross(UP, d) * 44, d, UP, (15, 15, 15), GOLD)
    for p in wins:
        w.part = "window"
        if p[1] > 0.9:
            w.part = "lid"
        for R, t, b in ((176, GOLD, 40), (138, RUBY, 24)):
            w.ring(p * 1052, p, R, 38, b, int(R / 4.6), t)
        s, v = W.tangent_pair(p); w.part = "star in a black sky"
        for q in range(9):
            g = r.random() * math.tau; R = 108 * math.sqrt(r.random()); w.plate(p * 1080 + (s * math.cos(g) + v * math.sin(g)) * R, p, s, (8, 8, 26), W.BLUE); 


def inside(w):
    w.part = "floor"
    for R in range(180, 860, 84):
        m = int(math.tau * R / 96)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 12, R), UP, on_(a, 0, 1), (90, 14, 78), W.BLUE)
    for x, z, fx, t, k, hands in ((-480, 460, 0.8, RUBY, 1.3, ((0.9, 0.5), (0.3, 0.9))), (490, 440, -0.8, GOLD, 1.12, ((0.6, 0.9), (0.6, -0.2)))):
        w.part = "man with a basket on his head"
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(X * fx + Z * 0.55), t, k, W.BLUE, hands, W.BLUE)
        w.part = "basket"
        for j in range(4):
            w.ring(p(0, 318 + 21 * j, 0), u, (58, 56, 50, 40)[j] * k, 20, 13, 12, (GOLD, JADE)[j % 2] if t != GOLD else (JADE, RUBY)[j % 2])
        w.plate(p(0, 398, 0), u, f, (66 * k, 11, 66 * k), GOLD if t != GOLD else JADE)
    w.part = "barometer"
    for a, y in ((-0.24, -190), (math.pi + 0.24, -190), (-0.70, -260), (math.pi + 0.70, -260)):
        o = on_(a, 0, 1); c = on_(a, y, 960); s = np.cross(UP, o); w.ring(c, o, 74, 28, 18, 20, GOLD); w.ring(c + o * 8, o, 30, 13, 58, 9, W.BLUE); w.plate(c - o * 18 + s * 16 + UP * 14, o, s + UP * 0.8, (9, 11, 74), RUBY)
        w.rod([c - UP * 86, c - UP * 170 + s * 30, c - UP * 250], 15, 15, 40, GOLD, normal=o)
    w.part = "liquid air"
    c = np.array([270.0, FL, 700.0])
    for j in range(5):
        w.ring(c + UP * (18 + 32 * j), UP, (52, 64, 64, 48, 24)[j], 30, 13, (13, 15, 15, 12, 8)[j], JADE)
    for e in (-1, 0, 1):
        w.rod([c + UP * (180 + 130 * t) + X * (24 * e + 34 * math.sin(5 * t + e)) for t in np.linspace(0, 1, 7)], 24, 11, 23, W.BLUE, normal=Z)
    w.part = "rope in a very bad knot"
    c = np.array([-120.0, FL + 90, 740.0]); P = []
    for t in np.linspace(0, math.tau, 58):
        P.append(c + np.array([(2 + math.cos(3 * t)) * math.cos(2 * t), 0.85 * math.sin(3 * t) + 0.1, (2 + math.cos(3 * t)) * math.sin(2 * t) * 0.62]) * 46)
    w.rod(P, 24, 24, 21, RUBY, normal=UP); w.rod([c + X * -138, c + np.array([-220, -40, 0]), c + np.array([-300, -76, -40])], 24, 24, 32, RUBY, normal=UP)
    w.part = "rope that was no use"
    w.rod([np.array([-60.0 + 30 * math.sin(3 * t), 760 - 90 * t, 330.0 + 30 * t]) for t in np.linspace(0, 1, 5)], 20, 20, 32, RUBY, normal=Z)
    w.part = "cotton wool in the hole"
    c = W.unit(np.array([-0.80, -0.22, 0.52])) * 1020
    for q, d in enumerate(W.fibonacci(16)):
        w.plate(c + d * 40, d, X if abs(d[0]) < 0.9 else UP, (30, 15, 30), W.BLUE)
    w.ring(c, W.unit(c), 74, 13, 13, 18, RUBY)
    w.part = "sandbag"
    for x, z in ((-640, 220), (-700, 90), (660, 200), (690, 70), (-660, -120), (650, -140)):
        c = np.array([float(x), FL + 48, float(z)]); ball(w, c, 52, UP, GOLD, 32, 13, tall=0.85); w.ring(c + UP * 56, UP, 17, 22, 11, 7, RUBY)
    w.part = "quicksilver"
    r = np.random.default_rng(2)
    for q in range(16):
        g = 0.9 + 1.35 * r.random(); R = 560 + 260 * r.random(); c = on_(g, FL + 12, R); w.plate(c, UP, on_(6 * r.random(), 0, 1), (18 + 22 * r.random(), 13, 24 + 22 * r.random()), JADE)


def build(w):
    world_(w)
    inside(w)
    ball_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "world", "mountain with snow on", "cloud", "brass window round it", "bolt", "plate of the ball", "frost", "rivet", "window", "lid", "star in a black sky", "floor", "man with a basket on his head", "basket", "barometer", "liquid air", "rope in a very bad knot", "rope that was no use", "cotton wool in the hole", "sandbag", "quicksilver")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Constellation", "cytoplasm": ("Snowflake", "even"), "sky": "Abyss"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Tardigrade", "element": "Mass", "count": 4},
    {"species": "YetiCrab", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
