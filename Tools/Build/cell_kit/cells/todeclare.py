"""A suitcase, open on the table at the airport."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "todeclare"
SEED = 821
NAME = "Anything to Declare"
DESCRIPTION = "A suitcase on its way home, open on the table at the airport. There are seven shirts in it, a pair of flip-flops, a bottle that has leaked, somebody else's towel, and a coconut with a face. The officer has asked if you packed it yourself, and the answer is that you did, up to a point. You did not pack the monkey."
ORIGIN = {
    "maker": "packed in eleven minutes, by sitting on it",
    "today": "no two cells hold the same things, and nobody ever has to say what is in one",
    "needs": "a core with a face on it, and somebody looking in",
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


LO, HI = -460.0, 300.0

def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def side(f):
    """A box with the corners worn round."""
    return 822.0 / (abs(math.cos(f)) ** 5 + abs(math.sin(f)) ** 5) ** 0.2


def rim(f):
    return round_(f)[0] * side(f)


def glass(z):
    return 822.0


def case(w):
    n, rows = 64, 12
    fs = np.linspace(0, math.tau, 721)
    pts = np.array([rim(f) for f in fs])
    s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    even = lambda x: float(np.interp((x % 1) * s_[-1], s_, fs))
    pane = s_[-1] / n
    for k in range(rows):
        z = -545 + 70 * (k + 0.5)
        for j in range(n):
            f = even((j + 0.5 * (k % 2)) / n)
            t = W.unit(rim(f + 0.01) - rim(f - 0.01))
            nrm = W.unit(np.cross(AXIS, t))
            check = k in (3, 8)
            w.part = "check" if check else "lining"
            w.plate(rim(f) + AXIS * z, nrm, t, (65, 14, pane * 0.93), JADE if check else W.BLUE)
    w.part = "zip"
    for j in range(96):
        f = even(j / 96)
        t = W.unit(rim(f + 0.01) - rim(f - 0.01))
        w.plate(rim(f) + AXIS * (322 if j % 2 else 306), np.cross(AXIS, t), t, (46, 34, s_[-1] / 96 * 0.62), GOLD)
    w.part = "bottom"
    for i in range(-9, 10):
        for j in range(-6, 7):
            c = _x * (i + 0.5 * (j % 2)) * 100 + _y * j * 141
            if np.linalg.norm(c) < 455:
                continue
            f = math.atan2(float(c @ _y), float(c @ _x))
            if np.linalg.norm(c) < side(f) - 40:
                w.plate(c + AXIS * -562, AXIS, _y, (93, 13, 131), W.BLUE)


def lid(w):
    """It has labels on it from better holidays."""
    up = AXIS                       # hinged at the back, which is minus x
    base = -_x * 834 + AXIS * 335
    n = W.unit(np.cross(_y, up))
    w.part = "lid"
    for i in range(6):
        for j in range(-6, 7):
            c = base + up * (45 + 78 * i) + _y * (j + 0.5 * (i % 2)) * 106
            if np.linalg.norm(c) > 1140:
                continue
            w.plate(c, n, _y, (73, 14, 99), JADE if i == 2 else W.BLUE)
    w.part = "strap"
    for e in (-1, 1):
        w.rod([base + n * 26 + _y * e * 280 + up * x for x in np.linspace(20, 370, 8)], 58, 14, 50, GOLD, normal=n, fill=0.94)


def coconut(d):
    """It looked like a good idea on the beach."""
    f = W.unit(at(0.0, 4.15) + AXIS * 0.16)
    s = W.unit(np.cross(AXIS, f))
    u = np.cross(f, s)
    for e in (-1, 1):
        if angle(d, W.unit(f + s * e * 0.40 + u * 0.24)) < 0.185:
            return RUBY
    x, y, z = float(d @ s), float(d @ u), float(d @ f)
    if z > 0.2 and abs(x) < 0.50 and abs(y + 0.36 - 0.5 * x * x) < 0.085:
        return RUBY                                             # it is delighted
    return None


def hairs(w):
    w.part = "hair"
    for i, d in enumerate(W.fibonacci(170)):
        if float(d @ AXIS) > 0.80:
            q = W.unit(d + W.fibonacci(37)[i % 37] * 0.35)
            w.rod([d * 446, d * 500 + q * 20, d * 520 + q * 90], 22, 14, 42, GOLD, normal=_x, taper=lambda x: 1 - 0.6 * x, fill=0.95)


def officer(w):
    """Did you pack this yourself?"""
    c = _x * 765 + AXIS * 318
    p, f, u, s = loose(c, AXIS, -_x)
    w = Big(w, c, 2.0)
    w.part = "officer"
    h = p(-26, 104)
    ball_of(w, h, 62, u, GOLD, 26, 12)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.40 + u * 0.06)
        w.ring(h + n * 74, n, 17, 13, 12, 10, JADE, fill=0.95)
        w.ring(h + n * 76, n, 5, 13, 10, 4, RUBY, fill=0.95)
        w.rod([h + f * 77 - u * 24, h + f * 68 - u * 28 + s * e * 34, h + f * 60 - u * 18 + s * e * 48], 17, 15, 19, RUBY, normal=f, fill=0.95)
    ball_of(w, h + f * 74 - u * 7, 15, u, GOLD, 11, 9)
    turned(w, h + u * 34, u, [(0, 60), (30, 62), (52, 78), (66, 66)], lambda x, q: JADE, course=23, pane=27, thick=12)
    ball_of(w, h + u * 74 + f * 76, 13, u, GOLD, 10, 9)
    w.rod([h + u * 36 + f * 66 - s * 46, h + u * 30 + f * 92, h + u * 36 + f * 66 + s * 46], 30, 11, 24, JADE, normal=u, fill=0.95)
    for e in (-1, 1):                                           # rubber gloves
        q = p(12, 6, e * 165)
        ball_of(w, q, 27, u, RUBY, 17, 11)
        for k in range(4):
            w.rod([q + f * 18 + s * (k - 1.5) * 15, q + f * 40 + s * (k - 1.5) * 18 - u * 6, q + f * 42 + s * (k - 1.5) * 18 - u * 44], 14, 14, 19, RUBY, normal=s, fill=0.95)
        limb(w, [q - f * 26, p(-60, 12, e * 150)], 20, JADE, 24)


def monkey(w):
    """Up to a point."""
    c = at(0.0, 2.15) * 690 + AXIS * -556
    p, f, u, s = loose(c, AXIS, at(0.0, 4.2) * 840 - at(0.0, 2.15) * 690)
    w = Big(w, c, 1.75)
    w.part = "monkey"
    turned(w, p(0, 20), u, [(0, 50), (60, 56), (124, 44), (160, 22)], lambda x, q: GOLD if abs(around(q, 0)) > 0.0 else JADE, course=26, pane=27, thick=12)
    h = p(14, 206)
    ball_of(w, h, 52, u, GOLD, 23, 12)
    ball_of(w, h + f * 34 - u * 18, 31, u, JADE, 17, 11, tall=0.8)
    w.rod([h + f * 66 - u * 18 - s * 20, h + f * 70 - u * 30, h + f * 66 - u * 18 + s * 20], 8, 9, 14, RUBY, normal=f, fill=0.95)
    for e in (-1, 1):
        w.ring(h + s * e * 62, W.unit(s * e * 0.5 + f), 16, 12, 14, 9, JADE, fill=0.95)
        for x in range(2):                                      # somebody's sunglasses
            for y in range(2):
                w.plate(h + f * 58 + u * (14 + 15 * y) + s * e * (13 + 16 * x), f, u, (14, 10, 14), RUBY)
        limb(w, [p(10, 40, e * 44), p(80, 62, e * 74), p(104, 8, e * 66)], 14, GOLD, 24)
    limb(w, [p(0, 140, 48), p(40, 110, 92), p(78, 158, 84)], 12, GOLD, 23)
    limb(w, [p(0, 140, -48), p(46, 190, -84), h + f * 70 - u * 2 - s * 4], 12, GOLD, 23)   # sh
    limb(w, [p(-46, 30), p(-90, 60, 30), p(-96, 140, 60), p(-70, 190, 90), p(-96, 226, 110)], 9, GOLD, 24)


def clothes(cell):
    for k, (g, r, tone) in enumerate(((0.45, 700, JADE), (1.25, 680, RUBY), (3.75, 710, JADE), (4.55, 680, RUBY))):
        o, t = round_(g)
        c = o * r + AXIS * -548
        p, f, u, s = loose(c, AXIS, -o)
        w = Big(cell, c, 1.7)
        for m in range(2):                                      # folded, once
            w.part = "shirt"
            for x in range(-2, 3):
                for z in range(-2, 3):
                    w.plate(p(x * 31, 14 + 30 * m, z * 33), u, s, (29, 22, 31), tone if (x + z) % 2 or m == 0 else GOLD)
        w.part = "collar"
        for e in (-1, 1):
            w.plate(p(62, 66, e * 22), W.unit(u + f * 0.3), W.unit(s + f * 0.35 * e), (20, 12, 40), GOLD)
        for i in range(3):
            w.ring(p(38 - 34 * i, 62), u, 5, 9, 8, 5, GOLD if tone != GOLD else JADE, fill=0.95)


def flops(w):
    w.part = "flops"
    for e in (-1, 1):
        o, t = round_(3.05 + 0.20 * e)
        c = o * 748 + AXIS * -215
        p, f, u, s = loose(c, W.unit(AXIS * 0.9 + t * 0.2 * e), -o)
        up, n = u, f                                            # stood up against the side
        for y in range(-4, 5):
            wide = 88 if y > 0 else 66 + 3 * abs(y + 1)
            w.plate(c + up * y * 40, n, s, (38, 24, wide * (0.72 if abs(y) == 4 else 1)), JADE)
        for q in (-1, 1):
            w.rod([c + up * 86 + n * 14, c + up * 60 + n * 58 + s * q * 26, c + up * -6 + n * 20 + s * q * 42], 18, 13, 30, RUBY, normal=n, fill=0.95)


def bottle(w):
    """It has leaked."""
    o, t = round_(5.25)
    c = o * 730 + AXIS * -500
    d = W.unit(t * 0.9 + AXIS * 0.25)
    w.part = "bottle"
    turned(w, c - d * 120, d, [(0, 60), (30, 74), (170, 74), (214, 40), (232, 28)], lambda x, q: RUBY if 0.35 < x < 0.62 else JADE, course=33, pane=33, thick=12)
    turned(w, c + d * 122, d, [(0, 36), (50, 34)], lambda x, q: GOLD, course=25, pane=24, thick=12)
    for k in range(5):
        ball_of(w, c + d * (200 + 34 * k) - AXIS * (30 + 18 * k), 24 - 3 * k, AXIS, W.BLUE, 15, 9)


def towel(w):
    """Property of the Hotel Splendid."""
    w.part = "towel"
    o, t = round_(5.95)
    for i in range(13):
        s = i * 62.0
        if s < 420:
            c, n = rim(5.95) * 0.94 + AXIS * (280 - s), -o
        else:
            c, n = rim(5.95) * 0.94 - o * (s - 420) + AXIS * (-520 + 10 * math.sin(i)), AXIS
        go = -AXIS if s < 420 else -o
        for j in range(-2, 3):
            w.plate(c + t * j * 62, n, go, (58, 13, 57), GOLD if i % 3 else RUBY)


def cut(d, more=0.0):
    return False


def build(w):
    officer(w)
    monkey(w)
    clothes(w)
    flops(w)
    bottle(w)
    towel(w)
    hairs(w)
    lid(w)
    case(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR + (6 if coconut(d) else -8)), d, W.unit(np.cross(AXIS, d)), (60, 20 if coconut(d) else 8, math.tau * math.cos(la) * FLOOR / n * 0.93), coconut(d) or W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "monkey", "officer", "flops", "bottle", "collar", "shirt", "towel", "hair", "strap", "zip")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.0, 4.22) * 800 + AXIS * 350, at(0.0, 1.05) * 300 + AXIS * 20, AXIS, 108),
    "officer": eye(at(0.0, 1.15) * 760 + AXIS * 400, _x * 760 + AXIS * 480, AXIS, 92),
    "coconut": eye(at(0.0, 4.15) * 810 + AXIS * 130, AXIS * 0, AXIS, 92),
    "monkey": eye(at(0.0, 2.95) * 640 + AXIS * -170, at(0.0, 2.15) * 700 + AXIS * -260, AXIS, 92),
    "shirts": eye(at(0.0, 0.0) * 740 + AXIS * -60, at(0.0, 0.85) * 700 + AXIS * -480, AXIS, 96),
    "flops": eye(at(0.0, 2.55) * 660 + AXIS * -60, at(0.0, 3.05) * 790 + AXIS * -200, AXIS, 94),
    "bottle": eye(at(0.0, 4.65) * 700 + AXIS * -170, at(0.0, 5.3) * 740 + AXIS * -470, AXIS, 94),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Dust", "clumps"), "sky": "Harbour"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Toucan", "element": "Mass", "count": 4},
    {"species": "Sloth", "element": "Time", "count": 4},
    {"species": "Porcupine", "element": "Charge", "count": 2},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Macaw", "element": "Mass", "count": 3},
]
HIVES = []
