"""Under a black pool in the middle of a town, with everybody who ever thought that they would just have a drink."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "itlookslikewater"
SEED = 4799
NAME = "It Looks Just Like Water"
DESCRIPTION = "There is a road, and a bank, and a place that does pancakes, and in between there is a pool of tar. It has been there for fifty thousand years. When it rains there is a bit of water on the top, with leaves on it, and it looks lovely. A mammoth thought so. She got one foot in. She made a great deal of noise about it, and a cat with very long teeth heard her, and thought, well, that one is not going anywhere. So the cat came in. Then some wolves heard the cat. That is how it went, over and over, for a very long time, and nobody ever got out to tell the others. There are four hundred wolves. Now there are people at the top with small brushes and big buckets. They have washed every wolf. They have also found a camel, two million beetles, a dragonfly and a traffic cone. The core is a bubble. It started from the bottom before there was a town, and it is still on its way up. It is going to go bloop. Everybody up there is going to look round."
ORIGIN = {
    "maker": "some old plankton and a crack in the ground",
    "today": "if somebody is stuck then come and look",
    "needs": "deep black tar in slow folds with bones held in it, the whole skeleton of a mammoth with great curling tusks reaching up towards the light, a sabre-toothed cat's skeleton leaping, a wall of wolves' skulls in rows each in its own square, a camel, ribs and shoulder blades, a dragonfly, beetles, a traffic cone, a round hole of daylight at the top with ripples and leaves, people leaning over it with buckets and brushes, strings of small bubbles, and in the middle one huge slow bubble with oily colours sliding round it",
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


def bubble(w):
    """It is going to go bloop."""
    w.part = "film"
    def oil(x, y, d):
        g = 0.9 * math.sin(1.7 * d[1] + 1.2 * d[2]) + 0.55 * math.sin(2.6 * d[2] - 1.4 * d[0])
        k = (0.55 * g + 0.95 * d[1] + 0.25 * d[0]) % 1.0
        return GOLD if k < 0.16 else RUBY if k < 0.32 else JADE if k < 0.48 else W.BLUE
    for i in range(44):                                              # in level courses, all round
        la = math.pi * ((i + 0.5) / 44 - 0.5)
        n = max(4, int(math.tau * math.cos(la) * 494 / 46))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            w.plate(d * 494, d, np.cross(UP, d), (32, 13, 43), oil(0, 0, d))
    w.part = "shine"
    for x0, y0, L, b in ((-0.62, 0.50, 0.42, 58), (-0.80, 0.14, 0.16, 46)):
        P = [spot(FACE, x0 + 0.20 * t, y0 + L * t - 0.12 * t * t, 520)[0] for t in np.linspace(0, 1, 6)]
        w.rod(P, b, 20, 46, W.BLUE, normal=W.unit(P[2]), taper=lambda t: 0.4 + 0.9 * math.sin(math.pi * t))
    w.part = "bubbles"
    r = np.random.default_rng(2)
    for j in range(7):
        a = 0.55 + math.tau * j / 7
        for q in range(6):
            c = on_(a + 0.12 * math.sin(2 * q + j), -620 + 200 * q + 40 * j % 90, 690 + 30 * math.sin(3 * q))
            R = 13 + 7 * q
            if np.linalg.norm(c) < 1080:
                for ax in (X, UP):
                    w.ring(c, ax, R, 9, 7, max(7, int(math.tau * R / 13)), (GOLD, JADE, RUBY)[(q + j) % 3])


def bones(w, P, r, t, step=46, taper=None):
    w.rod(P, r, r, step, t, normal=UP + 0.2 * X, taper=taper)


def mammoth(w):
    """She got one foot in."""
    w.part = "mammoth"
    p, f, u, s = loose(np.array([600.0, -330.0, 470.0]), W.unit(np.array([-0.25, 0.95, 0.15])), W.unit(np.array([-0.35, 0.40, 0.75])))
    t = GOLD
    bones(w, [p(-250, 110), p(-150, 150), p(-40, 168), p(70, 150), p(130, 170)], 34, t)
    for i in range(7):
        x = -170 + 40 * i
        for e in (-1, 1):
            bones(w, [p(x, 140, 14 * e), p(x + 4, 108, 84 * e), p(x + 10, 30, 104 * e), p(x + 18, -40, 66 * e)], 15, t, 46)
    for x, y in ((-226, 100), (76, 130)):
        for e in (-1, 1):
            bones(w, [p(x, y, 56 * e), p(x + 20, y - 120, 66 * e), p(x - 6, y - 230, 62 * e)], 30, t, 60, lambda q: 1.25 - 0.5 * math.sin(math.pi * q))
            w.plate(p(x + 10, y - 250, 62 * e), u, f, (52, 24, 60), t)
    ball(w, p(178, 214), 74, u, t, 34, 14, tall=1.15)
    for e in (-1, 1):
        for R in (24,):
            w.ring(p(234, 214, 34 * e), W.unit(f + s * 0.5 * e), R, 14, 13, 9, RUBY)
        T = [p(232, 160, 34 * e), p(300, 110, 66 * e), p(376, 116, 98 * e), p(420, 186, 98 * e), p(404, 262, 70 * e), p(350, 292, 40 * e)]
        T = [q if np.linalg.norm(q) > 640 else q * 640 / np.linalg.norm(q) for q in T]
        w.rod(T, 38, 38, 44, RUBY, normal=s, taper=lambda q: 1.15 - 0.75 * q)


def cat(w):
    w.part = "cat"
    p, f, u, s = loose(np.array([-640.0, 40.0, 430.0]), UP, W.unit(np.array([0.55, 0.25, 0.65])))
    t = JADE
    bones(w, [p(-170, -40), p(-90, 10), p(0, 22), p(90, 40), p(130, 70)], 27, t, 34)
    bones(w, [p(-170, -40), p(-216, -20), p(-236, 14)], 16, t, 30, lambda q: 1.1 - 0.6 * q)
    for i in range(6):
        for e in (-1, 1):
            x = -50 + 26 * i
            bones(w, [p(x, 12, 9 * e), p(x + 4, -16, 48 * e), p(x + 10, -64, 38 * e)], 11, t, 36)
    for x, y, dx in ((-160, -44, -90), (96, 26, 120)):
        for e in (-1, 1):
            bones(w, [p(x, y, 32 * e), p(x + dx * 0.35, y - 66, 42 * e), p(x + dx, y - 90 + 24 * e, 40 * e)], 21, t, 44)
            for q in range(3):
                w.rod([p(x + dx + 8, y - 90 + 24 * e, (40 + 10 * (q - 1)) * e), p(x + dx + 40, y - 108 + 24 * e, (40 + 14 * (q - 1)) * e)], 9, 9, 34, GOLD, normal=u)
    ball(w, p(172, 96), 48, u, t, 25, 11)
    limb(w, [p(196, 82), p(238, 74)], 29, t, 24)
    bones(w, [p(168, 36, 0), p(214, 4, 0), p(238, 0, 0)], 26, t, 28)
    for e in (-1, 1):
        w.rod([p(236, 62, 18 * e), p(250, 6, 20 * e), p(234, -60, 18 * e)], 19, 15, 34, GOLD, normal=f, taper=lambda q: 1.2 - 0.8 * q)
        w.ring(p(210, 112, 26 * e), W.unit(f + s * 0.6 * e), 14, 10, 9, 8, GOLD)


def wolves(w):
    """They have washed every wolf."""
    w.part = "wolf"
    for j in range(6):
        for k in range(19):
            la = 0.40 - 0.165 * j
            a = -math.pi / 2 + (k - 9) * 0.150
            d = at(la, a)
            up = W.unit(UP - d * (UP @ d))
            s = np.cross(up, d)
            c = d * 1070
            w.part = "square"
            if (j + k) % 2:
                w.plate(d * 1118, d, up, (152, 14, 172), (RUBY, W.BLUE)[(j + k) // 2 % 2] if (j + k) % 4 else W.BLUE)
            w.part = "wolf"
            t = GOLD if (j + k) % 2 else JADE
            w.plate(c + up * 24, d, up, (62, 24, 50), t)
            w.rod([c - d * 12 + up * -6, c - d * 20 - up * 56], 34, 22, 26, t, normal=d, taper=lambda q: 1.1 - 0.35 * q)
            for e in (-1, 1):
                w.plate(c - d * 21 + up * 18 + s * 16 * e, d, up, (15, 9, 13), RUBY)
                w.plate(c - up * 72 - d * 20 + s * 9 * e, d, up, (6, 9, 20), W.BLUE)


def others(w):
    w.part = "cone"                                                  # a traffic cone
    c = np.array([-330.0, -720.0, 600.0])
    g = W.unit(np.array([0.35, 0.90, 0.2]))
    a, b = W.tangent_pair(g)
    for i in (-1, 0, 1):
        w.plate(c - g * 12 + a * 58 * i, g, b, (55, 14, 172), RUBY)
    for q in range(6):
        w.ring(c + g * (14 + 32 * q), g, 62 - 9.6 * q, 30, 11, 12 - q, RUBY if q % 2 == 0 else W.BLUE)
    w.part = "dragonfly"
    p, f, u, s = loose(np.array([250.0, -700.0, 660.0]), W.unit(np.array([0, 0.75, 0.66])), W.unit(np.array([1, 0.2, 0])))
    w.rod([p(-130, 0), p(30, 0)], 14, 14, 26, JADE, normal=u)
    ball(w, p(48, 0), 21, u, GOLD, 14, 7)
    for e in (-1, 1):
        for x, dx in ((24, 24), (0, -30)):
            w.rod([p(x, 4, 12 * e), p(x + dx * 0.6, 8, 70 * e), p(x + dx, 6, 140 * e)], 30, 7, 42, W.BLUE, normal=u, taper=lambda q: 0.7 + 0.5 * math.sin(math.pi * q))
    w.part = "beetle"
    for i in range(24):
        a = 1.25 - 0.235 * i
        c = on_(a, -760 + 36 * math.sin(2.3 * i), 700)
        g = on_(a + 2.1 * i, 0, 1)
        ball(w, c, 19, UP, (JADE, RUBY, GOLD)[i % 3], 14, 7)
        for q in (-1, 0, 1):
            w.rod([c + g * 12 * q - np.cross(UP, g) * 32, c + g * 12 * q + np.cross(UP, g) * 32], 4, 4, 64, W.BLUE, normal=UP)


def top(w):
    w.part = "rim"
    for R, y, t, n in ((330, 985, JADE, 30), (396, 960, W.BLUE, 34)):
        w.ring(UP * y, UP, R, 34, 62, n, t)
    w.part = "ripple"
    for R in (90, 170, 250):
        w.ring(UP * 1010, UP, R, 8, 16, int(math.tau * R / 48), W.BLUE if R != 170 else JADE)
    w.part = "leaf"
    for i in range(9):
        w.plate(UP * 992 + on_(2.4 * i, 0, 60 + 22 * i), UP, on_(1.7 * i, 0, 1), (26, 7, 48), GOLD if i % 2 else RUBY)
    w.part = "people"
    for i in range(5):                                               # hanging their heads over the edge
        a = 0.65 + math.tau * i / 5
        o = on_(a, 0, 1)
        c = UP * 1000 + o * 330
        t = (RUBY, JADE, GOLD)[i % 3]
        limb(w, [c + o * 60, c + o * 10 - UP * 16, c - o * 26 - UP * 60], 28, t, 32)
        ball(w, c - o * 34 - UP * 104, 27, UP, GOLD if t != GOLD else RUBY, 18, 8)
        for e in (-1, 1):
            g = on_(a + math.pi / 2, 0, e)
            w.rod([c - o * 18 - UP * 46 + g * 30, c - o * 30 - UP * 130 + g * 52, c - o * 30 - UP * 200 + g * 36], 14, 14, 36, t, normal=o)
        if i % 2 == 0:
            for q in range(3):
                w.ring(c - o * 30 - UP * (310 - 26 * q), UP, 34 + 5 * q, 23, 9, 11, W.BLUE if q % 2 else GOLD)
            w.rod([c - o * 30 - UP * 200, c - o * 30 - UP * 262], 6, 6, 56, GOLD, normal=o)


def tar(w):
    w.part = "tar"
    def fold(d):
        a = math.atan2(d[2], d[0])
        return 22 + 26 * math.sin(9 * d[1] + 2.0 * math.sin(2 * a + 1) + 1.1 * math.sin(5 * a))
    courses(w, lambda d, i, k: W.BLUE, lo=-1.40, hi=1.02, base=1148, tall=80, wide=92, bump=fold, hole=lambda d: abs(math.remainder(math.atan2(d[2], d[0]) + math.pi / 2, math.tau)) < 1.44 and -0.50 < math.asin(d[1]) < 0.48)
    w.part = "lost"                                                  # odd ones
    r = np.random.default_rng(31)
    for i in range(16):
        a = 0.95 - 0.40 * i
        d = at(-0.74 + 0.12 * math.sin(2 * i), a)
        g = line(d, r.uniform(0, 6))
        P = [d * 1010 - g * 70, d * 1022, d * 1010 + g * 70]
        w.rod(P, 22, 20, 50, GOLD if i % 2 else JADE, normal=d)
        for e in (-1, 1):
            for z in (-1, 1):
                ball(w, d * 1008 + g * 82 * e + np.cross(d, g) * 13 * z, 15, d, GOLD if i % 2 else JADE, 14, 7)


def build(w):
    bubble(w)
    mammoth(w)
    cat(w)
    others(w)
    wolves(w)
    top(w)
    tar(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "film", "shine", "bubbles", "mammoth", "cat", "wolf", "square", "cone", "dragonfly", "beetle", "rim", "ripple", "leaf", "people", "tar", "lost")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Bats", "cytoplasm": ("Drop", "braid"), "sky": "Undercroft"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
