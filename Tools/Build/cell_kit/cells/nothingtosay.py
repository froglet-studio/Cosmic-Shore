"""A court of law, with a cat in the dock."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "nothingtosay"
SEED = 863
NAME = "The Cat Has Nothing to Say"
DESCRIPTION = "A court of law, on the last afternoon of a long case. The core is the judge, who has a wig, and is still listening. The canary was last seen on Tuesday. The jury is twelve mice, and there has been some feeling about that. The prosecution has held up a feather. The cat has been asked, for the third time, if there is anything it would like to add, and there is a small yellow foot sticking out of the corner of its mouth."
ORIGIN = {
    "maker": "panelled in oak, so that nobody should enjoy it",
    "today": "a core never takes sides; this one is about to",
    "needs": "a core with a wig on, a box of mice, and somebody guilty",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.0]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)

def ball_of(w, c, r, up, colour, pane=30, thick=11, skip=None, tall=1.0):
    """A ball in level courses. `tall` stretches it along `up`."""
    u, v = W.tangent_pair(up)
    rows = max(4, int(round(math.pi * r * (0.5 + tall / 2) / pane)))
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * r / pane)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            across = v * math.cos(f) - u * math.sin(f)
            side = u * math.cos(f) + v * math.sin(f)
            o = up * math.sin(la) + side * math.cos(la)
            if skip and skip(o):
                continue
            go = side * -math.sin(la) + up * math.cos(la) * tall
            w.plate(c + side * r * math.cos(la) + up * r * tall * math.sin(la), W.unit(np.cross(across, go)), across,
                    (math.pi * r / rows * np.linalg.norm(go) * 0.93, thick, math.tau * math.cos(la) * r / n * 0.93), colour(o) if callable(colour) else colour)


def limb(w, pts, r, colour, step=34):
    """A round arm or leg along a bent line."""
    p = np.array(pts, float)
    for a, b in zip(p, p[1:]):
        g, L = W.unit(b - a), np.linalg.norm(b - a)
        n = max(1, int(round(L / step)))
        for k in range(n):
            w.ring(a + g * L * (k + 0.5) / n, g, r, L / n * 0.92, 11, max(6, int(r / 4.4)), colour, fill=0.93)


class Big:
    """The same drawing, `k` times the size, about the place where it stands."""

    def __init__(self, w, o, k):
        self.__dict__.update(w=w, o=np.asarray(o, float), k=k)

    def __setattr__(self, name, v):
        setattr(self.w, name, v)

    def __getattr__(self, name):
        return getattr(self.w, name)

    def at(self, q):
        return self.o + (np.asarray(q, float) - self.o) * self.k

    def plate(self, c, n, a, size, team, *more, **kw):
        self.w.plate(self.at(c), n, a, tuple(x * self.k for x in size), team, *more, **kw)

    def rod(self, pts, wide, high, step, team, *more, **kw):
        self.w.rod([self.at(q) for q in pts], wide * self.k, high * self.k, step * self.k, team, *more, **kw)

    def ring(self, c, axis, radius, long, thick, count, team, *more, **kw):
        self.w.ring(self.at(c), axis, radius * self.k, long * self.k, thick * self.k, count, team, *more, **kw)


def loose(c, up, fwd):
    """Somewhere in the air: forward, up and across."""
    u = W.unit(up)
    f = W.unit(fwd - u * float(np.asarray(fwd) @ u))
    s = np.cross(u, f)
    return (lambda x, y, z=0.0: np.asarray(c, float) + f * x + u * y + s * z), f, u, s


LO, HI = -460.0, 500.0
FACE = 0.0                                                      # the judge looks this way
DOCK, JURY, LAW = 0.35, 1.75, -1.25

def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def glass(z):
    return 1000.0


def judge(d):
    """Still listening."""
    f = W.unit(round_(FACE)[0] - AXIS * 0.02)
    s = W.unit(np.cross(AXIS, f))
    u = np.cross(f, s)
    for e in (-1, 1):
        a_ = angle(d, W.unit(f + s * e * 0.36 + u * 0.10))
        if a_ < 0.085:
            return RUBY
        if a_ < 0.20:
            return JADE
    x, y, z = float(d @ s), float(d @ u), float(d @ f)
    if z > 0.3 and abs(x) < 0.26 and abs(y + 0.42) < 0.05:
        return RUBY                                             # not amused
    if z > 0.3 and abs(x) < 0.075 and -0.20 < y < 0.06:
        return GOLD
    return None


def wig(w):
    """Horsehair. It was somebody's father's."""
    f = round_(FACE)[0]
    s = W.unit(np.cross(AXIS, f))
    w.part = "wig"
    rows = 9
    for k in range(rows):
        la = 1.38 - 0.235 * k
        m = max(5, int(round(math.tau * math.cos(la) * 500 / 128)))
        for j in range(m):
            lo = math.tau * (j + 0.5 * (k % 2)) / m
            d = at(la, lo)
            if float(d @ f) > (0.45 if la < 0.60 else 0.90) or la < -0.50:
                continue
            w.ring(d * 494, W.unit(np.cross(AXIS, d)), 40, 92, 15, 9, GOLD if (k + j) % 5 == 0 else W.BLUE, fill=0.92)
    for e in (-1, 1):                                           # and the long bits at the sides
        for k in range(6):
            c = f * (250 - 4 * k) + s * e * (438 + 10 * k) + AXIS * (60 - 88 * k)
            if np.linalg.norm(c) > 470:
                w.ring(c, W.unit(f + s * e * 0.4), 46, 100, 16, 10, GOLD if k % 3 == 2 else W.BLUE, fill=0.92)


def bench(w):
    """In front of him, with a gavel on it."""
    w.part = "bench"
    for i in range(17):
        g = FACE - 0.92 + 1.84 * i / 16
        o, t = round_(g)
        for k in range(4):
            w.plate(o * 610 + AXIS * (-560 + 78 * k), o, t, (73, 16, 68), RUBY if (i // 2 + k) % 2 else W.BLUE)
        for k in range(2):
            w.plate(o * (575 - 62 * k) + AXIS * -262, AXIS, t, (58, 17, 66 - 6 * k), GOLD)
    w.part = "gavel"
    o, t = round_(FACE + 0.62)
    c = o * 590 + AXIS * -190
    d = W.unit(t + AXIS * 0.35)
    turned(w, c - d * 58, d, [(0, 40), (26, 46), (90, 46), (116, 40)], lambda x, q: JADE if 0.3 < x < 0.7 else RUBY, course=29, pane=29, thick=12)
    w.rod([c - o * 10 - t * 14, c + o * 60 - t * 170 + AXIS * 30], 19, 19, 36, JADE, normal=AXIS, fill=0.95)


def head_(w, h, f, u, s, r, skin, eye_, brow=0.0):
    ball_of(w, h, r, u, skin, r * 0.46, 11)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.42 + u * 0.12)
        w.ring(h + n * r * 1.24, n, r * 0.27, 12, 11, 9, eye_, fill=0.95)
        w.ring(h + n * r * 1.27, n, r * 0.09, 12, 10, 4, RUBY if eye_ != RUBY else JADE, fill=0.95)
        if brow:
            w.rod([h + W.unit(f + s * e * 0.12 + u * (0.50 - brow)) * r * 1.27, h + W.unit(f + s * e * 0.72 + u * (0.50 + brow)) * r * 1.27], 11, 11, r * 0.40, RUBY, normal=f, fill=0.95)


def cat(w):
    """Nothing it would like to add."""
    o, t = round_(DOCK)
    c = o * 880 + AXIS * -420
    p, f, u, s = loose(c, AXIS, -o)
    w = Big(w, c, 2.0)
    w.part = "cat"
    turned(w, p(-10, 0), u, [(0, 62), (50, 70), (110, 46), (140, 24)], lambda x, q: GOLD if int(x * 9) % 2 else RUBY, course=17, pane=29, thick=12)
    h = p(4, 186)
    head_(w, h, f, u, s, 54, GOLD, JADE)
    for e in (-1, 1):
        w.rod([h + u * 34 + s * e * 34, h + u * 92 + s * e * 48], 42, 18, 30, RUBY, normal=f, taper=lambda x: 1 - 0.75 * x, fill=0.95)
        for k in range(3):
            w.rod([h + f * 52 + s * e * 22 - u * (8 + 7 * k), h + f * 66 + s * e * 96 + u * (14 - 22 * k)], 7, 8, 26, JADE, normal=f, fill=0.93)
        limb(w, [p(30, 96, e * 40), p(72, 70, e * 46), p(88, 92, e * 40)], 15, GOLD, 24)
    w.ring(h + f * 58 - u * 6, f, 7, 12, 9, 5, RUBY, fill=0.95)
    w.rod([h + f * 54 - u * 24 - s * 30, h + f * 60 - u * 30, h + f * 54 - u * 20 + s * 32], 9, 11, 21, RUBY, normal=f, fill=0.95)
    w.part = "foot"                                             # a small yellow one
    a_ = h + f * 60 - u * 25 + s * 24
    w.rod([a_, a_ + f * 22 - u * 24], 8, 8, 15, JADE, normal=s, fill=0.95)
    for k in (-1, 0, 1):
        w.rod([a_ + f * 22 - u * 24, a_ + f * 42 - u * 32 + s * 13 * k], 7, 8, 19, JADE, normal=u, fill=0.95)
    w.part = "tail"
    w.rod([p(-60, 14, 20), p(-90, 60, 70), p(-60, 130, 100), p(-84, 190, 116), p(-60, 236, 100)], 22, 22, 27, GOLD, normal=f, fill=0.94)


def dock(w):
    w.part = "dock"
    o, t = round_(DOCK)
    c = o * 880 + AXIS * -556
    for i in range(18):
        g = math.tau * i / 18
        e = o * math.cos(g) + t * math.sin(g)
        w.rod([c + e * 215, c + e * 215 + AXIS * 235], 20, 20, 58, JADE if i % 2 else W.BLUE, normal=e, fill=0.94)
    w.ring(c + AXIS * 250, AXIS, 215, 24, 38, 20, JADE, fill=0.95)


def jury(w):
    """Twelve, and there has been some feeling about it."""
    w.part = "box"
    for k in range(2):
        r, z = 780 + 130 * k, -430 + 120 * k
        for i in range(11):
            o, t = round_(JURY - 0.52 + 1.04 * i / 10)
            for y in range(2):
                w.plate(o * (r - 62) + AXIS * (z - 34 - 66 * y), o, t, (62, 15, 72 + 12 * k), GOLD if y == 0 else W.BLUE)
    for i in range(12):
        k = i // 6
        r, z = 780 + 130 * k, -430 + 120 * k
        o, t = round_(JURY + (i % 6 - 2.5) * 0.185)
        c = o * r + AXIS * z
        look = round_(DOCK)[0] * 880 - o * r
        p, f, u, s = loose(c, AXIS, look)
        mouse = Big(w, c, 1.25)
        w.part = "mouse"
        coat = (JADE, RUBY, W.BLUE)[(i + k) % 3]
        turned(mouse, p(0, -20), u, [(0, 40), (46, 36), (70, 18)], lambda x, q: coat, course=24, pane=26, thick=11)
        h = p(8, 84)
        ball_of(mouse, h, 32, u, W.BLUE if coat != W.BLUE else JADE, 19, 10)
        w.part = "ear"
        for e in (-1, 1):
            mouse.ring(h + u * 38 + s * e * 34, W.unit(f + s * e * 0.2), 19, 11, 14, 9, GOLD, fill=0.95)
            mouse.ring(h + W.unit(f + s * e * 0.42 + u * 0.2) * 42, W.unit(f + s * e * 0.4), 7, 10, 8, 5, RUBY, fill=0.95)
        mouse.rod([h + f * 30 - u * 6, h + f * 52 - u * 10], 13, 13, 20, GOLD, normal=u, fill=0.95)


def counsel(w):
    """Exhibit A."""
    o, t = round_(LAW)
    c = o * 800 + AXIS * -545
    p, f, u, s = loose(c, AXIS, round_(DOCK)[0] * 880 - o * 800)
    w = Big(w, c, 1.85)
    w.part = "counsel"
    turned(w, p(0, 0), u, [(0, 78), (90, 52), (150, 58), (186, 26)], lambda x, q: RUBY, course=30, pane=31, thick=12)
    h = p(4, 226)
    head_(w, h, f, u, s, 44, GOLD, JADE, 0.10)
    for k in range(3):
        for e in (-1, 1):
            w.ring(h - f * 6 + s * e * 50 + u * (20 - 26 * k), s, 11, 24, 10, 7, W.BLUE, fill=0.94)
    w.rod([h - f * 24 + u * 48, h + f * 22 + u * 48], 62, 14, 23, W.BLUE, normal=u, fill=0.95)
    w.ring(h + f * 53 - u * 20, f, 9, 12, 10, 6, RUBY, fill=0.95)
    limb(w, [p(0, 160, 52), p(50, 180, 84), p(92, 246, 70)], 15, RUBY, 25)
    limb(w, [p(0, 160, -52), p(40, 110, -86), p(16, 84, -60)], 15, RUBY, 25)
    w.part = "feather"
    path = [p(96, 256, 70), p(108, 310, 78), p(104, 370, 96), p(84, 424, 124)]
    w.rod(path, 8, 8, 30, GOLD, normal=f, fill=0.95)
    for k in range(3):
        for h_ in (0.1, 0.55):
            q = path[k] + (path[k + 1] - path[k]) * h_
            go = W.unit(path[k + 1] - path[k])
            v = W.unit(np.cross(go, f))
            l = 46 * math.sin(math.pi * (k + h_ + 0.5) / 3.8)
            for e in (-1, 1):
                w.plate(q + W.unit(v * e + go * 0.5) * (l / 2 + 7), np.cross(go, v), W.unit(v * e + go * 0.5), (22, 9, l), JADE)


def hall(w):
    zs = np.linspace(-560, 600, 18)
    for k in range(17):
        z = (zs[k] + zs[k + 1]) / 2
        n = 60
        for j in range(n):
            g = math.tau * (j + 0.5 * (k % 2)) / n
            if k > 7 and (j // 3) % 4 == 1:
                continue                                        # tall windows
            o, t = round_(g)
            w.part = "rail" if k in (6,) else "wall"
            w.plate(o * 1000 + AXIS * z, o, t, (63, 22 if k == 6 else 14, math.tau * 1000 / n * 0.93), JADE if k == 6 else W.BLUE)
    w.part = "boards"
    for i in range(8):
        r = 490 + 64 * i
        n = int(round(math.tau * r / 150))
        for j in range(n):
            o, t = round_(math.tau * (j + 0.5 * (i % 2)) / n)
            w.plate(o * r + AXIS * -576, AXIS, t, (59, 13, math.tau * r / n * 0.94), W.BLUE)


def scales(w):
    """Over everybody, on a chain."""
    o, t = round_(FACE)
    c = o * -40 + AXIS * 760 + o * 330
    w.part = "scales"
    w.rod([c - t * 330 + AXIS * 34, c, c + t * 330 - AXIS * 34], 26, 26, 52, GOLD, normal=o, fill=0.95)
    w.rod([c - AXIS * 20, c + AXIS * 200], 22, 22, 44, GOLD, normal=o, fill=0.95)
    for e in (-1, 1):
        a_ = c + t * 330 * e - AXIS * 34 * e
        b_ = a_ - AXIS * 210
        for k in range(3):
            g = math.tau * k / 3
            w.rod([a_, b_ + (o * math.cos(g) + t * math.sin(g)) * 92], 8, 8, 40, JADE, normal=o, fill=0.9)
        w.ring(b_, AXIS, 92, 13, 24, 14, GOLD, fill=0.95)
        w.ring(b_ - AXIS * 16, AXIS, 44, 13, 60, 8, GOLD, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    cat(w)
    counsel(w)
    jury(w)
    scales(w)
    bench(w)
    dock(w)
    wig(w)
    hall(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR + (6 if judge(d) else -8)), d, W.unit(np.cross(AXIS, d)), (60, 20 if judge(d) else 8, math.tau * math.cos(la) * FLOOR / n * 0.93), judge(d) or W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "foot", "cat", "tail", "feather", "counsel", "ear", "mouse", "gavel", "scales", "bench", "wig", "dock")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.0, FACE + 0.02) * 900 + AXIS * 200, AXIS * 60, AXIS, 106),
    "cat": eye(at(0.0, DOCK + 0.22) * 560 + AXIS * -20, at(0.0, DOCK) * 860 + AXIS * -100, AXIS, 84),
    "jury": eye(at(0.0, JURY - 0.62) * 700 + AXIS * -170, at(0.0, JURY + 0.10) * 830 + AXIS * -330, AXIS, 98),
    "counsel": eye(at(0.0, LAW + 0.52) * 720 + AXIS * -60, at(0.0, LAW) * 800 + AXIS * -120, AXIS, 98),
    "dock": eye(at(0.0, FACE + math.pi - 0.9) * 800 + AXIS * 480, at(0.0, DOCK) * 500 + AXIS * -160, AXIS, 104),
    "bench": eye(at(0.0, FACE - 0.62) * 800 + AXIS * -40, at(0.0, FACE + 0.35) * 500 + AXIS * -150, AXIS, 98),
}
PARTS = {"nucleus": "Bakes", "cytoplasm": ("Swarm", "clumps"), "sky": "Threeriddles"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Owl", "element": "Space", "count": 4},
    {"species": "Silverfish", "element": "Mass", "count": 3},
]
HIVES = []
