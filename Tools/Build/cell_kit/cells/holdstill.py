"""Inside an old folding camera, in the quarter of a second that the shutter is open."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, line, turned

KEY = "holdstill"
SEED = 487
NAME = "Hold Still"
DESCRIPTION = "Inside an old folding camera, in the quarter of a second that the shutter is open. The whole family is on the back wall, upside down, in front of the house. Everyone held still except the dog. It is the only picture that was ever taken of all of them together, and it is the dog that people ask about."
ORIGIN = {
    "maker": "bought for one wedding and kept in a drawer between summers",
    "today": "light in a cell comes from the sky; here it is let in once, through one hole, and lands on something",
    "needs": "a wall that keeps a picture of whatever passed in front of it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.10, 0.99, 0.0]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
LENS = at(0.0, 0.6)                                              # where the light comes in
UP = AXIS
SIDE = np.cross(UP, LENS)


def spot(a, f, r):
    """`a` radians away from the lens, turned by f from the top."""
    return (LENS * math.cos(a) + (UP * math.cos(f) + SIDE * math.sin(f)) * math.sin(a)) * r


def iris(w):
    """Eight blades that slide over each other. They are most of the way open."""
    w.part = "blade"
    for k in range(8):
        f = math.tau * k / 8
        a0, a1 = 0.29, 0.62
        for j in range(6):
            a = a0 + (a1 - a0) * (j + 0.5) / 6
            for i in range(3):
                g = f + (i - 1) * 0.225 + 0.55 * (j / 6)
                c = spot(a, g, 960)
                n = W.unit(c) + 0.14 * W.unit(spot(a, g + 0.1, 1) - spot(a, g, 1))
                w.plate(c, W.unit(n), W.unit(spot(a, g + 0.05, 1) - spot(a, g - 0.05, 1)), (49, 11, 960 * math.sin(a) * 0.225 * 0.90), GOLD if k % 2 else RUBY)
    w.part = "pin"
    for k in range(8):
        c = spot(0.66, math.tau * k / 8 + 0.55, 940)
        w.ring(c, W.unit(c), 22, 26, 17, 8, JADE, fill=0.95)


def barrel(w):
    """The glass, in its brass: rings that get wider toward the world."""
    w.part = "barrel"
    for k, (a, r) in enumerate(((0.56, 1040), (0.50, 1100))):
        pts = [spot(a, x, r) for x in np.linspace(0, math.tau, 65)[:-1]]
        w.rod(pts, 52, 46, 54, GOLD if k else JADE, normal=lambda q: q, closed=True, fill=0.95)
    w.part = "glint"                                           # the light on the front of the glass
    for a in (0.33, 0.40):
        w.rod([spot(a, x, 1112) for x in np.linspace(-1.2, 0.1, 12)], 20, 12, 40, W.BLUE, normal=lambda q: q, fill=0.9)


#  # house, o skin, x clothes, t tree, d dog. It is drawn the right way up here; the camera turns it over.
PICTURE = [
    "............#................",
    "...........###........tt.....",
    "..........#####......tttt....",
    ".........#######....tttttt...",
    "........#########...tttttt...",
    ".........#.###.#.....tttt....",
    "...o.....#######..o...tt.....",
    "..xxx.o..#######.xxx..tt.....",
    "..xxx.x.o.o##o...xxx..tt.....",
    "..xxx.xx..xxx....xxx..tt..d.d",
    "...x.xxx.xxxxx...x.x.....ddd.",
    "..x.x.x...x.x....x.x....d.d..",
]


def picture(w):
    """On the film at the back, upside down, as pictures are."""
    m, up, s = -LENS, UP, -SIDE
    step = 0.052
    w.part = "picture"
    for j, row in enumerate(PICTURE):
        for i, ch in enumerate(row):
            if ch != ".":
                x, y = -(i - 14) * step, (j - 5.5) * step
                w.plate(W.unit(m + s * x + up * y) * 1062, m, up, (52, 12, 52), {"#": RUBY, "o": GOLD, "x": JADE, "t": JADE, "d": GOLD}[ch])


def film(w):
    """One long strip from spool to spool, right across the back."""
    w.part = "film"
    for k in range(48):
        f = -1.30 + 2.60 * (k + 0.5) / 48
        d = -LENS * math.cos(f) + SIDE * math.sin(f)
        go = LENS * math.sin(f) + SIDE * math.cos(f)
        for e in (-1, 1):
            q = W.unit(d + UP * e * 0.44) * 1078
            w.plate(q, d, go, (30, 12, 55), GOLD)
            if k % 2:
                w.plate(W.unit(d + UP * e * 0.50) * 1078, d, go, (32, 12, 40), GOLD)
            w.plate(W.unit(d + UP * e * 0.56) * 1078, d, go, (26, 12, 55), GOLD)
    for e in (-1, 1):                                          # frame lines either side of the picture
        d = -LENS * math.cos(0.94) + SIDE * e * math.sin(0.94)
        w.rod([W.unit(d + UP * y) * 1072 for y in np.linspace(-0.38, 0.38, 13)], 26, 14, 60, GOLD, normal=d, fill=0.93)


def spool(w, e):
    """A reel, with the film going on to it."""
    c = SIDE * e * 800 - LENS * 60
    w.part = "spool"
    for y in (-1, 1):
        for r in (196, 150, 104, 58):
            w.ring(c + UP * y * 232, UP, r, 43, 16, max(8, int(r / 6)), RUBY if r in (196, 104) else JADE, face="axis", fill=0.95)
    w.part = "wound"
    turns = 2.6 if e < 0 else 1.3
    for y in np.linspace(-190, 190, 8):
        pts = [c + UP * y + (LENS * math.cos(x) + SIDE * e * math.sin(x)) * (70 + 15 * x) for x in np.linspace(0, turns * math.tau * 0.5, int(30 * turns))]
        w.rod(pts, 48, 11, 47, GOLD, normal=lambda q: W.unit(q - c - UP * float((q - c) @ UP)), fill=0.93)


def wheels(w, d, i):
    """The works: a wheel with teeth, and a spring that pulls the shutter back."""
    c = d * (FLOOR + 134)
    R = 104 + 16 * (i % 2)
    tone = (GOLD, JADE, RUBY)[i % 3]
    n = line(d, 0.8 * i)
    w.part = "wheel"
    w.ring(c, n, R, 28, 34, int(R / 5), tone, fill=0.95)
    for k in range(14):
        o = d * math.cos(math.tau * k / 14) + np.cross(n, d) * math.sin(math.tau * k / 14)
        w.add(c + o * (R + 32), W.frame(o, n), (26, 26, 26), tone)
        if k % 2 == 0:
            w.rod([c + o * 34, c + o * (R - 22)], 17, 15, 30, tone, normal=n, fill=0.92)
    w.ring(c, n, 24, 40, 15, 8, (JADE, RUBY, GOLD)[i % 3], fill=0.95)


def spring(w, d, i):
    w.part = "spring"
    a = line(d, i)
    pts = [d * (FLOOR + 20 + 34 * t) + (a * math.cos(math.tau * t) + np.cross(d, a) * math.sin(math.tau * t)) * 74 for t in np.linspace(0, 7, 110)]
    w.rod(pts, 18, 18, 30, JADE if i % 2 else RUBY, normal=d, fill=0.92)
    w.ring(d * (FLOOR + 276), d, 74, 34, 14, 14, GOLD, face="axis", fill=0.95)


WHEELS = choose(8, 0.56, lambda d: angle(d, LENS) > 0.80 and angle(d, -LENS) > 1.0, 1300)
SPRINGS = choose(6, 0.42, lambda d: rest(d, 0.42, WHEELS) and angle(d, LENS) > 0.8 and angle(d, -LENS) > 0.95, 1700)


def cut(d, more=0.0):
    return angle(d, LENS) < 0.50 + more


def build(w):
    iris(w)
    barrel(w)
    picture(w)
    film(w)
    for e in (-1, 1):
        spool(w, e)
    for i, d in enumerate(WHEELS):
        wheels(w, d, i)
    for i, d in enumerate(SPRINGS):
        spring(w, d, i)
    w.part = "beam"                                            # what the light came in as: every ray crosses at the lens
    for k in range(10):
        f = math.tau * k / 10
        a, b = spot(0.22, f, 1000), spot(math.pi - 0.62, f + math.pi, 950)
        for t in (0.03, 0.10, 0.17):
            w.rod([a + (b - a) * t, a + (b - a) * (t + 0.045)], 13, 13, 44, W.BLUE, normal=UP, fill=0.92)
    w.part = "bellows"                                         # the wall folds in and out all the way from the lens to the film
    rows = 34
    span = (math.pi - 0.60) / rows
    fold = lambda j: 1128 if j % 2 else 1068
    for j in range(rows):
        a0, a1 = 0.56 + span * j, 0.56 + span * (j + 1)
        am = (a0 + a1) / 2
        if am > 2.46:                                          # the back is flat, behind the picture
            r0 = r1 = 1126
        else:
            r0, r1 = fold(j), fold(j + 1)
        n = max(3, int(round(math.tau * math.sin(am) * WALL / 150)))
        for b in range(n):
            f = math.tau * (b + 0.5 * ((j // 2) % 2)) / n
            p, q = spot(a0, f, r0), spot(a1, f, r1)
            go = W.unit(q - p)
            round_ = W.unit(np.cross(LENS, p + q))
            w.plate((p + q) / 2, W.unit(np.cross(round_, go)), round_, (np.linalg.norm(q - p) * 0.90, 12, math.tau * math.sin(am) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.33, WHEELS) and rest(d, 0.26, SPRINGS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if 1.0 < angle(x, LENS) < 1.9][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "pin", "glint", "picture")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(LENS * 640 + UP * 700 - SIDE * 240, -LENS * 800 + UP * 80, UP, 100),
    "picture": eye(-LENS * 520 + UP * 210, -LENS * 1062 - UP * 20, UP, 106),
    "lens": eye(LENS * 380 + UP * 560 + SIDE * 160, LENS * 990 - UP * 40, UP, 100),
    "spool": eye(-LENS * 640 - SIDE * 330 + UP * 330, -SIDE * 800, UP, 88),
    "wheels": front(WHEELS[2], 0.8 * 2, 660, 420, 580, 0),
    "bellows": eye(LENS * 420 + SIDE * 860, -LENS * 100 + SIDE * 640 + UP * 760, UP, 96),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Dust", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Lacewing", "element": "Mass", "count": 4},
    {"species": "Grasshopper", "element": "Time", "count": 4},
    {"species": "Mantid", "element": "Charge", "count": 2},
    {"species": "Weaver", "element": "Space", "count": 4},
    {"species": "Chameleon", "element": "Mass", "count": 3},
]
HIVES = []
