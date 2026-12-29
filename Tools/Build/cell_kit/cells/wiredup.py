"""An organ made out of a cave, with thirty-seven stones and five miles of wire."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, turned, choose, line

KEY = "wiredup"
SEED = 3023
NAME = "He Has Wired Up the Cave"
DESCRIPTION = "His little boy bumped his head. It went bong. The little boy cried, and his father stood there with his mouth open, and then he went away and did some sums. It took him three years. He went all over the cave with a small hammer, and he hit everything, and he wrote down what it said. He wanted thirty-seven that were in tune. He found two. So he took a file to the other ones. Then he put a rubber hammer beside each, and he ran a wire from the hammer all the way back to here, and he sat down. When he plays it, it does not come from anywhere. It comes out of the dark, very soft, from right over there, and then from behind you. The core is the note. They play it at weddings. People do not know where to look."
ORIGIN = {
    "maker": "one small boy, and a father who was listening",
    "today": "it was an instrument the whole time, and it wanted somebody to run some wire",
    "needs": "long stones hanging from the roof in every size, thirty-seven of them in colour with a hammer beside each, wires looping back from every hammer to one small organ, and rings of sound going out",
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

rng = np.random.default_rng(59)
DESK = np.array([0.0, -560.0, 420.0])


def stones(w):
    """He hit everything, and he wrote down what it said."""
    ways = choose(150, 0.115, lambda d: d[1] > 0.10 and d @ Z < 0.86, 2600)
    order = sorted(range(len(ways)), key=lambda i: (abs(ways[i][0]) < 0.22 and ways[i][2] > 0, ((i * 37) % 101)))
    tuned = set(order[:37])
    for i, d in enumerate(ways):
        top = d * 1125
        long = rng.uniform(130, 330) * (0.5 + 0.8 * d[1])
        if i in tuned:
            long = 170 + 11 * (order.index(i) % 19)
        while np.linalg.norm(top - UP * long) < FLOOR + 90:
            long -= 20
        if long < 60:
            continue
        team = (GOLD, JADE, RUBY)[i % 3] if i in tuned else W.BLUE
        w.part = "tuned stone" if i in tuned else "stone"
        big = 30 if i in tuned else 26
        limb(w, [top, top - UP * long * 0.5, top - UP * long], big, team, 36, lambda t: 1.2 - 0.85 * t)
        if i in tuned:
            tip = top - UP * long * 0.72
            o = W.unit(np.array([-d[0], 0, -d[2]]) + 1e-3 * X)
            w.part = "hammer"                                   # a rubber hammer beside each
            h = tip + o * 44
            w.plate(h, o, UP, (26, 24, 26), RUBY if team != RUBY else JADE)
            w.rod([h + o * 16, h + o * 62 + UP * 20], 9, 9, 24, W.BLUE, normal=UP)
            a, b = h + o * 66 + UP * 20, DESK + UP * 130 + X * 2.4 * ((i * 11) % 60 - 30)
            pts = []
            for t in np.linspace(0, 1, 34):
                p = a + (b - a) * t - UP * 130 * math.sin(math.pi * t)
                n = np.linalg.norm(p)
                pts.append(p if n > FLOOR + 50 else p * (FLOOR + 50) / n)
            w.part = "wire"
            w.rod(pts, 6, 6, 44, team, normal=lambda p: W.unit(p), fill=0.9)


def organ(w):
    """And he sat down."""
    big = Big(w, DESK, 1.25)
    c = DESK
    w.part = "organ"
    for e in (-1, 1):
        for y in range(4):
            for z in range(3):
                big.plate(c + X * 122 * e + UP * (20 + 40 * y) - Z * (20 + 32 * z), X * e, UP, (30, 10, 38), GOLD)
    for y in range(4):
        for x in range(-2, 3):
            big.plate(c + X * 46 * x + UP * (20 + 40 * y) - Z * 104, Z, UP, (44, 10, 38), GOLD)
            if y > 1:
                big.plate(c + X * 46 * x + UP * (20 + 40 * y) - Z * 12, Z, UP, (44, 10, 38), GOLD)
    for row in range(3):
        for k in range(23):
            big.plate(c + X * (10 * (k - 11)) + UP * (72 + 13 * row) + Z * (22 - 15 * row), UP, Z, (8.6, 6, 24), W.BLUE if k % 7 not in (1, 3, 5) else RUBY)
    w.part = "player"
    person(big, c + Z * 74 - UP * 6, UP, -Z, JADE, arms=((1.0, 0.0), (1.0, 0.0)))
    for x in (-24, 0, 24):
        big.plate(c + X * x + Z * 74 + UP * 26, UP, X, (30, 9, 22), GOLD)
    w.part = "guest"                                            # people do not know where to look
    for k in range(14):
        a = -2.3 + 0.36 * k
        p = np.array([600 * math.sin(a), -610.0, -560 * math.cos(a) * 0.9])
        if abs(p[0]) > 60:
            person(w, p, UP, -p * np.array([1, 0, 1]) * (1 if k % 3 else -1), (RUBY, GOLD, W.BLUE)[k % 3], k=1.25)


def ground(w):
    w.part = "ground"
    for x in range(-900, 901, 88):
        for z in range(-900, 760, 92):
            p = np.array([x, -628.0 - 8 * ((x // 88 + z // 92) % 3), z + 46 * ((x // 88) % 2)])
            if np.linalg.norm(p) < 1130:
                w.plate(p, UP, Z, (82, 14, 86), W.BLUE)
    w.part = "stump"
    for x, z, tall, r in ((-760, -260, 300, 52), (740, -380, 380, 60), (-420, -780, 260, 46), (330, -860, 330, 50), (800, 260, 220, 44), (-790, 300, 260, 48)):
        turned(w, np.array([x, -620.0, z]), UP, [(0, r * 1.5), (tall * 0.3, r), (tall * 0.75, r * 0.7), (tall, 10)], lambda t, f: W.BLUE if int(9 * t) % 3 else RUBY, 38, 38, 13)


def sound(w):
    """It comes out of the dark, very soft."""
    w.part = "sound"
    for h, r in ((0.52, 560), (0.52, 640), (0.52, 720)):
        n = int(math.tau * r / 60)
        for k in range(n):
            f = math.tau * k / n
            o = X * math.cos(f) + UP * math.sin(f)
            p = o * r - Z * 60
            if p[1] > -500 and k % 4:
                w.plate(p, o, W.unit(X * -math.sin(f) + UP * math.cos(f)), (9, 9, 46), JADE)


def build(w):
    organ(w)
    stones(w)
    sound(w)
    ground(w)
    skin(w, lambda d: (GOLD, RUBY, JADE)[int(3 * d[1] + 9) % 3] if math.sin(11 * d[1] + 1.5 * math.sin(4 * d[0] + d[2])) > 0.84 else W.BLUE, lambda d: 30 * math.sin(7 * d[0] + 2) * math.sin(6 * d[2]), 1900, (86, 15, 94), hole=lambda d: d @ Z > 0.80 or d[1] < -0.55)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: (JADE, None, GOLD, None, RUBY, None)[int(math.acos(np.clip(d @ FACE, -1, 1)) * 5.2) % 6])
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        f = math.tau * (k + 0.5) / 24
        o = Z * math.cos(f) + X * math.sin(f)
        w.sow(o * 840 - UP * 612, UP, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "player", "organ", "hammer", "tuned stone", "wire", "guest", "stump")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Fangs", "cytoplasm": ("Filament", "streams"), "sky": "Lookout"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Cicada", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Olm", "element": "Space", "count": 3},
    {"species": "Swift", "element": "Mass", "count": 3},
]
HIVES = []
