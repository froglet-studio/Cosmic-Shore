"""A cave so big that it has its own clouds, with a jungle where the roof fell in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, turned, angle, choose, line

KEY = "weatherdownhere"
SEED = 2957
NAME = "There Is Weather Down Here"
DESCRIPTION = "A man went in out of the rain. He was looking for a certain sort of wood. He heard a river, and there was a wind coming out, and there was a cloud, and he thought that he would go home. It was eighteen years before he could find it again. You could put a street in here. You could put the flats in as well, and hang the aeroplane that they were going to be hit by. The roof has come down in two places, a long time ago, and the light gets in there and stands on the floor, and wherever it stands there is a jungle. It is a proper one. There are monkeys that came in by the hole. The trees are thirty metres tall and they have never been outside. The core is the cloud. It has never been outside either. It has heard that there is a big one."
ORIGIN = {
    "maker": "a river, some limestone, and a roof that could not hold on",
    "today": "everybody's sky is only the roof of wherever they are",
    "needs": "a huge dark hall with two ragged holes in the roof, a slanting shaft of light under each, a hill with a jungle standing in the light, great blunt towers of stone, a river, and a fat cloud in the middle",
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

HOLES = [W.unit(X * 0.72 + UP * 0.66 - Z * 0.10), W.unit(-X * 0.66 + UP * 0.70 - Z * 0.26)]
HILLS = [np.array([770.0, -500.0, 90.0]), np.array([-800.0, -470.0, -170.0])]
rng = np.random.default_rng(23)


def ragged(d):
    """The roof has come down in two places."""
    for m, big in zip(HOLES, (0.30, 0.25)):
        u, v = W.tangent_pair(m)
        f = math.atan2(d @ v, d @ u)
        if angle(d, m) < big * (1 + 0.16 * math.sin(3 * f) + 0.10 * math.sin(7 * f + 1)):
            return True
    return False


def roof(w):
    w.part = "roof"
    for d in W.fibonacci(2500):
        if d[1] < -0.62 or d @ Z > 0.82 or ragged(d):
            continue
        edge = any(ragged(W.unit(d + line(d, k) * 0.06)) for k in range(6))
        deep = 1140 - 40 * max(0, math.sin(6 * d[0] + 4 * d[2]) * math.sin(5 * d[2] - 3 * d[1]))
        n = W.unit(d + rng.normal(0, 0.10, 3))
        w.plate(d * (deep - 20 * edge), n, line(n, 5 * d[0] + 3 * d[1]), (72, 34 if edge else 15, 82), GOLD if edge else RUBY if math.sin(7 * d[1] + 2 * math.sin(3 * d[0] + d[2])) > 0.93 else W.BLUE)
    w.part = "tooth"
    for d in choose(46, 0.20, lambda d: d[1] > 0.30 and d @ Z < 0.6 and not ragged(d) and min(angle(d, m) for m in HOLES) > 0.36, 900):
        long = rng.uniform(90, 260)
        limb(w, [d * 1120, d * 1120 - UP * long], 26, (W.BLUE, RUBY, RUBY, GOLD)[int(rng.integers(0, 4))], 32, lambda t: 1.15 - 0.95 * t)


def light(w):
    """It stands on the floor."""
    w.part = "light"
    for m, foot in zip(HOLES, HILLS):
        top = m * 1090
        go = W.unit(foot - top)
        u, v = W.tangent_pair(go)
        long = np.linalg.norm(foot - top) - 60
        for k in range(13):
            f = math.tau * k / 13
            o = u * math.cos(f) + v * math.sin(f)
            for j in range(int(long / 104)):
                if (j * 3 + k * 5) % 7 == 0:
                    continue
                p = top + go * (60 + 104 * j) + o * (225 + 30 * math.sin(3 * f))
                w.plate(p, o, go, (26, 7, 92), GOLD)


def tree(w, foot, tall, team):
    """They have never been outside."""
    lean = foot * -0.10 / 1000
    head = foot + UP * tall + W.unit(lean + X * 0.01) * tall * 0.18
    limb(w, [foot, (foot + head) / 2 + X * 6, head], 11, GOLD, 44, lambda t: 1.2 - 0.5 * t)
    for lift, r, n in ((0, 50, 8), (22, 32, 6), (38, 12, 3)):
        for k in range(n):
            f = math.tau * (k + 0.5 * (lift == 22)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            w.plate(head + o * r * tall / 150 + UP * lift, W.unit(UP + o * 0.55), o, (36 * tall / 150, 11, 46 * tall / 150), team)


def jungle(w):
    for h, foot in enumerate(HILLS):
        w.part = "hill"
        turned(w, foot - UP * 120, UP, [(0, 350), (60, 300), (120, 215), (165, 110), (185, 10)], lambda t, f: GOLD if t < 0.25 else JADE, 58, 62, 16, skip=lambda p: np.linalg.norm(p) > 1150)
        w.part = "tree"
        for k in range(26):
            a = 2.4 * k
            r = 52 * math.sqrt(k)
            y = float(np.interp(r, [0, 110, 215, 300, 350], [185, 165, 120, 60, 0])) - 112
            p = foot + (X * math.cos(a) + Z * math.sin(a)) * r + UP * y
            tall = 270 - 0.42 * r + 44 * math.sin(3 * k)
            if np.linalg.norm(p) < 1110:
                tree(w, p, tall, (JADE, JADE, RUBY)[k % 3])
                if k % 4 == 1:
                    w.sow(p + X * 22, UP, W.BED)
                w.part = "tree"


def below(w):
    w.part = "river"
    for lane in range(-2, 3):
        pts = [np.array([110 * math.sin(z / 210) + 44 * lane, 0, z]) for z in np.linspace(-1010, 760, 90)]
        pts = [p + UP * -min(880, 0.965 * math.sqrt(max(0, 1135 ** 2 - p[0] ** 2 - p[2] ** 2))) for p in pts]
        w.rod(pts, 38, 10, 84, JADE if lane % 2 else W.BLUE, normal=UP, fill=0.86)
    w.part = "ground"
    for d in W.fibonacci(2500):
        if d[1] < -0.62:
            p = d * 1140
            if abs(p[0] - 110 * math.sin(p[2] / 210)) > 150:
                w.plate(p, W.unit(d + rng.normal(0, 0.12, 3)), line(d, 4 * d[0]), (74, 20, 82), W.BLUE)
    for k, (x, z, tall, big) in enumerate(((330, -760, 520, 78), (-300, -800, 640, 92), (880, 140, 420, 80), (-900, 40, 560, 88), (420, 420, 250, 62), (-430, 380, 310, 70), (30, -900, 330, 70))):
        foot = np.array([x, -math.sqrt(1120 ** 2 - x * x - z * z), z]) if x * x + z * z < 1100 ** 2 else None
        if foot is None:
            continue
        w.part = "tower"                                        # great blunt ones, with shelves on
        turned(w, foot, UP, [(0, big * 1.25), (tall * 0.3, big), (tall * 0.33, big * 1.2), (tall * 0.62, big * 0.8), (tall * 0.65, big * 0.98), (tall * 0.93, big * 0.55), (tall, 12)],
               lambda t, f: RUBY if int(t * 9) % 3 == 1 else W.BLUE, 42, 44, 15, skip=lambda p: np.linalg.norm(p) > 1150)
        w.sow(foot + UP * (tall + 8), UP, W.LEDGE)


def cloud(w):
    """It has heard that there is a big one."""
    w.part = "cloud"
    for d in W.fibonacci(26):
        if abs(d[1]) < 0.62 and d @ Z < 0.86:
            c = np.array([d[0] * 470, d[1] * 300, d[2] * 470])
            c = W.unit(c) * max(np.linalg.norm(c), 440)
            ball(w, c, 92 + 24 * math.sin(9 * d[0] + 2), UP, W.BLUE, 40, 12, skip=lambda o, c=c: (c + o * 92) @ W.unit(c) < 452)


def build(w):
    light(w)
    jungle(w)
    below(w)
    roof(w)
    cloud(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if any(d @ m > 0.80 for m in HOLES) else RUBY if d[1] < -0.55 else JADE if d[1] < -0.2 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d[1] < 0.1 and d @ FACE < 0.5:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        d = at((0.35, -0.35, 0.05)[k % 3], math.tau * (k + 0.25) / 24)
        w.sow(d * 1090, -d, (W.WATER, W.LEDGE, W.CLIMB)[k % 3])
    Q.first(w, "tree", "hill", "tower", "river", "light", "cloud")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Geniescloud", "cytoplasm": ("Tropics", "clumps"), "sky": "Umbrellas"}
FLORA = [
    {"species": "TreeFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Monstera", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "FallFern", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.75},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Lemur", "element": "Mass", "count": 3},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Draco", "element": "Charge", "count": 2},
    {"species": "Flittermouse", "element": "Space", "count": 4},
    {"species": "TreeFrog", "element": "Mass", "count": 3},
    {"species": "Macaw", "element": "Time", "count": 3},
]
HIVES = []
