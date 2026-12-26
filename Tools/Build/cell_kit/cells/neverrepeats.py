"""It is one shape, and it will cover a floor for ever and never once say the same thing.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "neverrepeats"
SEED = 2706
NAME = "One Shape, and It Never Says the Same Thing Twice"
DESCRIPTION = "People had looked for it for sixty years, one single tile that will cover a floor right out to the edge of everything and never fall into a pattern. Some thought there was no such thing. Then a retired man in Yorkshire, who cut shapes out of card because he liked to, wrote to somebody and said that this one was behaving oddly. It looks like a hat, or a shirt that has not been tucked in. A few of them have to be put down back to front, and those are the gold ones, and no gold one ever touches another. He has been asked since to do a bathroom."
ORIGIN = {
    "maker": "somebody cutting shapes out of card",
    "today": "still being laid",
    "needs": "a very large floor",
}
PLAIN, SKY, GOLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
U = 59.0
SHELL = 1062.0
AXIS = W.unit([0.0, -0.80, 0.60])
SIDE = np.array([1.0, 0.0, 0.0])
FAR = np.cross(AXIS, SIDE)
# The outline of the one tile, on a grid of triangles, and the eight kites that it is made of (their middles and their ways).
OUTLINE = ((0, 0), (-1, -1), (0, -2), (2, -2), (2, -1), (4, -2), (5, -1), (4, 0), (3, 0), (2, 2), (0, 3), (0, 2), (-1, 2))
MIDDLE = np.array([3.0, math.sqrt(3)])
# Each hat of one true piece of the floor: turned over or not, which of six ways it is turned, and where it lies. They were found by
# trying hats in every gap and going back when one was left that nothing would fill.
FLOOR = """
12+0+0 02-1+1 03+1-1 04+1-2 02+0+1 03-2+1 04-1-1 04+0+1 04-2+0 00+1-2 05+0-2 10+2+0 00+3+0 03-2+2 04+2-3 02+2-1 12+3-2 03+0+2
02-3+0 05-2+2 01-1+4 01-2-1 02+1+2 04-3+1 00-3+1 11-1+3 05+3-4 05+2-4 03-1-3 04-1-4 04+4-2 01+3+1 05+5-3 04+4-4 05+1+3 00+2+3
02-2+5 04-3+3 03-3+4 13+0-3 02-4+0 00-2-2 10-3-2 03-5+0 05-4+1 02-5+4 12-4+3 02+2+2 00+4-4 01+2-4 03+4-1 00-4+5 01-4+6 03-6+4
04-5+2 05+1-5 11+6-2 03+5-3 03-3+5 04+3+2 00+2-5 02+3+2 03+4+0 00+4-5 03+5-4 04+5-5 02+4-5 04+0+4 12+1+5 04+2+3 02-3-3 05+0-5
03-4-3 02-5-1 01-6+2 02-7+3 04-5-1 04-1+5 04+3-7 02+5+0 03-3+6 05-3+6 04-6+3 14+3-6 02+1-6 03+0-6 05+4-8 10+5+1 00+6+1 01+6-1
05-5+5 04+6-6 05+7-7 01+5-6 00+5-7 13-6+7 05-4+6 01-2-4 01-1-5 03+3+3 05+3+4 02+0+6 04+7-4 02+6-4 12+7-5 03-1+6 00-6+1 03-4-4
11-2-5 05-6+5 02-6-1 01-5-2 00-6+0 04-4-5 00-7+4 14-8+2 00-7+3 01-2+8 02+4+3 11-2+7 04-7+4 04+7-1 05+8-2 03+7-3 01+6+2 00+9-2
05+4+4 04+2+5 00+5+4 04-4+7 00-5+8 03-7+7 03+0-7 01+2-7 11+2-8 04+0-8 00-1-6 01-3-5 02+7-4 05+0+7 00+1+7 02-3+9 03-4+8 04-7+6
03+6-8 04+6-9 00+8-7 04+8-7 03+8-6 00+5-8 10+9-5 02+8-3 00-6-1 02+5+3 12-8+6 02-9+7 11-5-3 01-8+1 05-8+4 01-9+4 04-5+8 10-8+1
01+3-8 13+3+6
"""


def grid(x, y):
    return np.array([x + 0.5 * y, 0.5 * math.sqrt(3) * y])


def inside(q, shape):
    odd = False
    for a, b in zip(shape, np.roll(shape, -1, axis=0)):
        if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < a[0] + (q[1] - a[1]) / (b[1] - a[1]) * (b[0] - a[0]):
            odd = not odd
    return odd


SHAPE = np.array([grid(*p) for p in OUTLINE])
KITES = []
for _m in range(-3, 4):
    for _n in range(-3, 4):
        for _k in range(6):
            _a = _k * math.pi / 3
            _o = np.array([math.cos(_a), math.sin(_a)])
            _c = MIDDLE + grid(2 * _m - 2 * _n, 2 * _m + 4 * _n)
            if inside(_c + 1.1 * _o, SHAPE):
                KITES.append((_c - MIDDLE, _o))
SHAPE = SHAPE - MIDDLE


def edges():
    """Every side of the hat, pulled in a little, with its ends."""
    n = len(SHAPE)
    turn = np.sign(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(SHAPE, np.roll(SHAPE, -1, axis=0))))
    for i in range(n):
        a, b = SHAPE[i], SHAPE[(i + 1) % n]
        d = (b - a) / np.linalg.norm(b - a)
        inn = np.array([-d[1], d[0]]) * turn
        yield (a + b) / 2 + inn * 0.17, d, np.linalg.norm(b - a)


def hat(w, place, dom, part, over=0, step=0, at=(0, 0), u=U, rim=W.BLUE):
    """One hat. place(x, y) says where in the cell a point of the floor is, and which way is up there."""
    f = step * math.pi / 3
    rot = np.array([[math.cos(f), -math.sin(f)], [math.sin(f), math.cos(f)]]) @ np.diag([1, -1 if over else 1])

    def lay(q, d, size, lift, col, name):
        p, o = rot @ q + at, rot @ d
        c, up = place(*(p * u))
        e = place(*(p * u + o * 4))[0] - c
        if fits(c, 464, 1140):
            w.part = name
            w.plate(c + up * lift, up, W.unit(e), size, col)
    for c, o in KITES:
        lay(c + 1.33 * o, o, (1.13 * u, 11, 0.62 * u), 0, dom, part)
        lay(c + 0.74 * o, o, (0.60 * u, 11, 0.36 * u), 0, dom, part)
    for c, d, n in edges():
        lay(c, d, (0.17 * u, 15, (n - 0.42) * u), 17, rim, part + " edge")


def bowl(x, y):
    r = math.hypot(x, y)
    o = (SIDE * x + FAR * y) / max(r, 1e-6)
    d = AXIS * math.cos(r / SHELL) + o * math.sin(r / SHELL)
    return d * SHELL, -d


def table(middle, up, along):
    up = W.unit(up)
    p = W.unit(np.asarray(along, float) - up * (np.asarray(along, float) @ up))
    q = np.cross(up, p)
    return lambda x, y: (np.asarray(middle, float) + p * x + q * y, up)


def floor(w):
    for one in FLOOR.split():
        over, step = int(one[0]), int(one[1])
        m, n = (int(v) for v in one[2:].replace("+", " +").replace("-", " -").split())
        at = grid(2 * m - 2 * n, 2 * m + 4 * n)
        dom = GOLD if over else PLAIN if step % 2 else SKY
        hat(w, bowl, dom, "turned over" if over else "hat", over, step, at)


def card(w):
    """The ones that he cut out of card, coming down."""
    for c, up, along, u, dom, over in (
            ([-640, 560, 60], [0.55, 0.35, -0.75], [1, 0.4, 0], 78, GOLD, 1),
            ([620, 640, -40], [-0.50, 0.30, -0.80], [0.3, 1, 0], 72, PLAIN, 0),
            ([40, 850, 260], [0.10, -0.55, -0.80], [1, 0, 0.2], 80, SKY, 0),
            ([-250, 700, -560], [0.35, -0.70, 0.45], [0, 0.4, 1], 56, GOLD, 1),
            ([820, 130, -480], [-0.85, 0.10, 0.45], [0, 1, 0.4], 58, PLAIN, 0)):
        hat(w, table(c, up, along), dom, "card", over, 0, (0, 0), u)


def scissors(w):
    """And what he cut them with."""
    m = np.array([-760.0, 40.0, -540.0])
    n = W.unit(-m)
    a = W.unit(np.cross(UP, n))
    b = np.cross(n, a)
    for s in (-1, 1):
        d = W.unit(b + s * 0.28 * a)
        e = np.cross(n, d)
        for i in range(8):
            w.part = "blade"
            w.plate(m + d * (26 + 34 * i) + n * 9 * s - e * s * (i * 1.4), n, d, (34 - 3.4 * i, 11, 30), W.BLUE if i else GOLD)
        h = m - d * 170 + n * 9 * s
        for i in range(14):
            f = math.tau * i / 14
            o = d * math.cos(f) * 78 + e * math.sin(f) * 50
            t = -d * math.sin(f) * 78 + e * math.cos(f) * 50
            w.part = "handle"
            w.plate(h + o, n, t, (20, 24, 27), GOLD)
        for i in range(2):
            w.part = "handle"
            w.plate(m - d * (30 + 36 * i) + n * 9 * s, n, d, (24, 14, 32), GOLD)


def build(w):
    scissors(w)
    card(w)
    floor(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "handle", "blade", "card edge", "card", "turned over edge", "hat edge", "turned over", "hat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-120, 500, -900], [40, -330, 260], 100),
    "floor": eye([330, -120, -470], [-200, -720, 620], 100),
    "card": eye([-60, -300, -520], [20, 700, 60], 106),
    "above": eye([160, 1010, -300], [0, -300, 260], 108),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Stitches", "cytoplasm": ("Confetti", "layers"), "sky": "Lanterns"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Hare", "Time", 3), ("Tardigrade", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
