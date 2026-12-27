"""A street with shops in it, that has had another street put on it like a lid."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "townontop"
SEED = 3329
NAME = "They Built the Town on Top"
DESCRIPTION = "The mud used to come up through the floor. So they said, we will have a new street, and we will have it one floor up. They did not knock anything down. They built walls along the edges of the road, and they filled it in, and there was the new street, up at the bedroom windows. For a year or two you came out of the shop and there was a ladder. You went up it to cross the road, and you came down another one. A horse fell off. Then they put a lid over the pavements as well, and everybody went in by the bedroom, and after a bit they forgot. It is all still here. There is the barber's, with his pole. There is a bank. There is a door with a bell on it. There are bits of thick glass let into the lid, to give a bit of light, and they have gone purple, and all day long there are feet going over them."
ORIGIN = {
    "maker": "a muddy town, and somebody with a very big idea",
    "today": "there is nearly always an older street underneath the one that you are on",
    "needs": "two rows of old shop fronts facing each other down a buried street, with doors, windows, awnings, signs and a barber's pole, and over it all a lid of beams with panes of thick glass, and the soles of people's feet on them",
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

rng = np.random.default_rng(21)
SIDE, LOW, LID = 640.0, -500.0, 520.0


def shop(w, z, e, i):
    """There is the barber's, with his pole. There is a bank."""
    x = e * SIDE
    n = -X * e
    p = lambda a, b, c=0.0: np.array([x, LOW, z]) + Z * a + UP * b + n * c   # noqa: E731
    main, trim = ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE))[i % 3]
    if np.linalg.norm(p(0, 420)) > 1120:
        return
    w.part = "shop"
    for a in (-104, 104):
        for b in range(5):
            w.plate(p(a, 48 + 84 * b, 6), n, UP, (30, 26, 80), main)
    for a in range(-2, 3):
        w.plate(p(52 * a, 448, 10), n, Z, (44, 28, 49), trim)
        w.plate(p(52 * a, 30, 0), n, Z, (54, 14, 49), main)
    w.part = "window"
    for a in (-52, 0) if i % 2 else (0, 52):
        for b in (92, 152, 212):
            w.plate(p(a, b, -8), n, UP, (45, 7, 54), W.BLUE)
    for b in range(4):
        w.plate(p(56 if i % 2 else -56, 40 + 58 * b, -2), n, UP, (50, 12, 54), trim if b != 2 else JADE)
    w.part = "awning"
    for a in range(-3, 4):
        for c in range(3):
            w.plate(p(32 * a, 296 - 15 * c, 22 + 34 * c), W.unit(UP + n * 0.45), Z, (36, 7, 30), (main, W.BLUE)[a % 2])
    w.part = "upstairs"
    for a in (-52, 52):
        for b in (352, 398):
            w.plate(p(a, b, -4), n, UP, (52, 9, 40), JADE if (i + b) % 3 else W.BLUE)
    if i % 3 == 0:
        w.part = "pole"
        for j in range(7):
            w.ring(p(-104, 144 + 20 * j, 62), UP, 19, 17, 8, 7, (RUBY, JADE)[j % 2])
    elif i % 3 == 1:
        w.part = "sign"
        w.plate(p(0, 338, 78), Z, n, (62, 11, 110), GOLD)
        ball(w, p(0, 338, 160), 21, UP, RUBY, 17, 8)


def upper(w):
    """Up at the bedroom windows."""
    w.part = "upper floor"
    for e in (-1, 1):
        for z in range(-960, 740, 66):
            for j in range(6):
                p = np.array([e * (SIDE + 6), LOW + 520 + 78 * j, z + 0.0])
                if np.linalg.norm(p) < 1140 and W.unit(p) @ Z < 0.80:
                    bay = (z // 66) % 4
                    lit = bay in (1, 2) and j in (1, 2, 4, 5)
                    w.plate(p + X * e * (14 if lit else 0), X, UP, (60, 9 if lit else 16, 72), (JADE if (z // 264 + j // 3) % 3 else GOLD) if lit else RUBY if j in (0, 3) else W.BLUE)


def street(w):
    w.part = "cobble"
    for x in range(-600, 601, 62):
        for z in range(-990, 780, 66):
            p = np.array([x, LOW - 14 - 0.00006 * x * x, z + 33 * ((x // 62) % 2)])
            if np.linalg.norm(p) < 1140 and W.unit(p) @ Z < 0.82:
                w.plate(p, UP, Z, (56, 18, 58), GOLD if abs(x) > 480 else (RUBY if (x // 62 * 3 + z // 66) % 11 == 0 else W.BLUE))
    w.part = "ladder"                                           # you went up it to cross the road
    for x0, z0 in ((420, 430), (-420, 60)):
        s = -1 if x0 > 0 else 1
        a, b = np.array([x0, LOW, z0]), np.array([x0 + s * 60, LID - 20, z0 + 0.0])
        for e in (-1, 1):
            w.rod([a + (b - a) * t + Z * 40 * e for t in np.linspace(0, 1, 20)], 13, 13, 60, GOLD, normal=Z)
        for j in range(17):
            w.plate(a + (b - a) * (j + 0.5) / 17, UP, Z, (12, 10, 56), GOLD)
    w.part = "far wall"
    for x in range(-560, 561, 86):
        for y in range(int(LOW) + 40, int(LID) + 60, 62):
            p = np.array([x + 43 * ((y // 62) % 2), y, -1000.0])
            if np.linalg.norm(p) < 1160:
                w.plate(p, Z, X, (57, 14, 80), RUBY if rng.random() < 0.10 else W.BLUE)


def lid(w):
    """All day long there are feet going over them."""
    w.part = "beam"
    for z in range(-930, 720, 150):
        pts = [np.array([x, LID + 44, z]) for x in np.linspace(-720, 720, 24)]
        pts = [p for p in pts if np.linalg.norm(p) < 1130 and W.unit(p) @ Z < 0.80]
        if len(pts) > 3:
            w.rod(pts, 30, 54, 90, GOLD, normal=Z, fill=0.96)
    w.part = "lid"
    for x in range(-740, 741, 74):
        for z in range(-960, 740, 74):
            p = np.array([x, LID + 98, z])
            if np.linalg.norm(p) > 1150 or W.unit(p) @ Z > 0.80:
                continue
            pane = abs(abs(x) - 370) < 80 and (z // 74) % 4 != 0
            if pane:
                w.part = "pane"
                for a in (-18, 18):
                    for b in (-18, 18):
                        w.plate(p + X * a + Z * b, UP, X, (29, 9, 29), RUBY)
                w.part = "lid"
            else:
                w.plate(p, UP, X, (70, 13, 70), W.BLUE)
    w.part = "feet"
    for i in range(22):
        x, z = (370, -370)[i % 2] + rng.uniform(-60, 60), -760 + 64 * i
        if np.linalg.norm([x, LID + 130, z]) < 1120 and z < 560:
            for e in (-1, 1):
                w.plate(np.array([x + 16 * e, LID + 122, z + 30 * e]), UP, Z, (18, 10, 40), JADE)


def build(w):
    i = 0
    for z in range(-880, 700, 262):
        for e in (-1, 1):
            shop(w, float(z), e, i)
            i += 1
    upper(w)
    street(w)
    lid(w)
    w.part = "person"
    person(w, np.array([-330.0, LOW, 520]), UP, W.unit(Z + X * 0.3), JADE, RUBY, 2.0, arms=((0.9, 1.5), (0.5, -0.6)))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if int(5 * math.atan2(d[2], d[0]) + 30) % 5 == 0 and d[1] < 0.6 else GOLD if abs(d[1] - 0.70) < 0.06 or abs(d[1] + 0.6) < 0.05 else JADE if d[1] > 0.88 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        w.sow(np.array([(-1) ** k * 540.0, LOW + 4, -680 + 90 * (k // 2)]), UP, (W.WATER, W.LEDGE)[(k // 2) % 2])
    Q.first(w, "person", "pole", "sign", "awning", "shop", "ladder", "pane", "feet")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Rooftops", "cytoplasm": ("Threeatonce", "even"), "sky": "Sunburst"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Raccoon", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
    {"species": "Centipede", "element": "Mass", "count": 2},
]
HIVES = []
