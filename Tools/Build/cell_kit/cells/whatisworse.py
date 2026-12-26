"""The inside of an apple that somebody has just bitten."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "whatisworse"
SEED = 709
NAME = "What Is Worse"
DESCRIPTION = "The inside of an apple, a moment after the first bite. The worm had it very nicely done up in here, with a hall and a back door. She has a hat. Now there is a hole in the front of the house the size of a cathedral, with tooth marks, and somebody is looking in through it who has stopped chewing. They are both working out the same sum, which is how much of a worm there was before."
ORIGIN = {
    "maker": "grown by a tree that wanted its pips carried off, and did not mind how",
    "today": "every cell has a core; this is the only one that has a core because it is an apple",
    "needs": "a core with pips in rooms of their own around it, and a wall that remembers what bit it",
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


FRONT = 1.35                                                    # the bite is on this side
LO, HI = -520.0, 520.0


def around(d):
    """How far out the skin is in a direction: an apple, with a dip at each end."""
    la = math.asin(max(-1.0, min(1.0, float(d @ AXIS))))
    dip = 300 * math.exp(-((math.pi / 2 - abs(la)) / 0.36) ** 2)
    return 1085 - dip - (70 * max(0.0, -math.sin(la)) if la < 0 else 0)


def glass(z):
    c = max(0.12, math.cos(math.asin(max(-1.0, min(1.0, z / 1040)))))
    return around(W.unit(_x * c + AXIS * z / 1040)) * c


TEETH = [(-0.60, 0.27), (-0.21, 0.30), (0.21, 0.30), (0.60, 0.27)]


def bite(d):
    """How far inside the bite a direction is: more than nothing is gone."""
    la = math.asin(max(-1.0, min(1.0, float(d @ AXIS))))
    lo = math.atan2(float(d @ _y), float(d @ _x))
    x = (lo - FRONT + math.pi) % math.tau - math.pi
    x *= math.cos(la)
    best = 1 - math.hypot(x / 0.80, (la - 0.05) / 0.54)
    for t, wide in TEETH:                                       # the marks along the top, and along the bottom
        best = max(best, 1 - math.hypot((x - t) / 0.225, (la - 0.52 + 0.5 * t * t) / 0.23), 1 - math.hypot((x - t * 0.94) / 0.21, (la + 0.42 - 0.5 * t * t) / 0.20))
    return best


BORES = [(at(0.35, 4.4), 0.26), (at(-0.45, 5.4), 0.24), (at(-0.1, 3.2), 0.22), (at(0.55, 0.2), 0.2)]    # her doors


def flesh(w):
    rows = 27
    for k in range(rows):
        la = -1.42 + 2.84 * (k + 0.5) / rows
        n = max(6, int(round(math.tau * math.cos(la) * 1040 / 104)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            d = at(la, f)
            b = bite(d)
            if b > 0 or any(angle(d, c) < r for c, r in BORES):
                continue
            if (j * 11 + k * 7) % 19 == 0:
                continue
            r = around(d)
            e1 = at(la + 0.01, f)
            up = W.unit(e1 * around(e1) - d * r)
            across = np.cross(AXIS, d)
            w.part = "rim" if b > -0.13 else "flesh"
            w.plate(d * (r - 8), W.unit(np.cross(across, up)), up, (math.tau * math.cos(la) * r / n * 0.93, 15, 2.84 / rows * r * 0.93), JADE if b > -0.13 else W.BLUE)
    w.part = "skin"                                             # the outside of it shows round every door
    for c, r in BORES:
        u, v = W.tangent_pair(c)
        pts = []
        for x in np.linspace(0, math.tau, 25)[:-1]:
            q = W.unit(c + (u * math.cos(x) + v * math.sin(x)) * math.tan(r + 0.02))
            pts.append(q * (around(q) - 4))
        w.rod(pts, 44, 30, 60, RUBY, normal=c, fill=0.95, closed=True)
        for i in range(1, 3):                                   # a hall, running in
            q = c * (around(c) - 95 * i)
            w.ring(q, c, 210 - 14 * i, 40, 14, 24, JADE if i % 2 else W.BLUE, fill=0.93)


def stalk(w):
    w.part = "stalk"
    limb(w, [AXIS * 800, AXIS * 900 + _x * 20, AXIS * 1010 + _x * 70, AXIS * 1085 + _x * 130], 30, RUBY, 34)
    w.part = "leaf"
    c = AXIS * 960 + _x * 40
    for e in (-1, 1):
        for k in range(8):
            q = c - _x * (40 + 46 * k) + AXIS * (60 * math.sin(k * 0.42) - 6 * k)
            wide = 118 * math.sin(math.pi * (k + 0.7) / 8.6)
            w.plate(q + _y * e * wide * 0.5, W.unit(AXIS + _y * e * 0.45), _x, (wide * 0.96, 11, 43), JADE)


def pips(w):
    """There were five rooms, with somebody asleep in each. Two of them were in the bite."""
    for k in (1, 2, 3):
        f = FRONT + math.pi + math.tau * (k - 2) / 5
        o = _x * math.cos(f) + _y * math.sin(f)
        t = -_x * math.sin(f) + _y * math.cos(f)
        c = o * 610
        w.part = "chamber"
        for e in (-1, 1):                                       # two leaves of a pod, meeting at top and bottom
            for i in range(9):
                a_ = -1.25 + 2.5 * i / 8
                q = c + AXIS * 236 * math.sin(a_) + t * e * 128 * math.cos(a_)
                go = W.unit(AXIS * 236 * math.cos(a_) - t * e * 128 * math.sin(a_))
                w.plate(q, np.cross(go, o), go, (112, 13, 58), W.BLUE if i % 2 else JADE)
        w.part = "pip"
        turned(w, c - AXIS * 132, AXIS, [(0, 20), (40, 56), (100, 74), (170, 54), (240, 20), (264, 6)], lambda x, q: RUBY, course=29, pane=30, thick=13)
        ball_of(w, c + AXIS * 20 + o * -72, 9, AXIS, GOLD, 9, 7)


def worm(w):
    """This is her house."""
    pts = []
    for k in range(120):                                        # from her back door, round the house, to the hole
        t = k / 119
        f = FRONT + 5.35 - 5.1 * t
        r = 850 - 40 * math.cos(9 * t)
        z = 330 * math.sin(5.2 * t + 0.6) * (1 - 0.35 * t) - 120 * t
        pts.append((_x * math.cos(f) + _y * math.sin(f)) * r + AXIS * z)
    neck = pts[-1]
    out = W.unit(neck - AXIS * float(neck @ AXIS))
    pts += [neck + AXIS * 26 * i + out * (26 * math.sin(i * 0.5)) for i in range(1, 8)]
    P = np.array(pts)
    w.part = "worm"
    step = 46.0
    long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = int(long[-1] / step)
    for k in range(n):
        s = (k + 0.5) * step
        c = np.array([np.interp(s, long, P[:, i]) for i in range(3)])
        c2 = np.array([np.interp(s + 8, long, P[:, i]) for i in range(3)])
        x = s / long[-1]
        r = 56 * min(1.0, 0.35 + 3.2 * x) + 5 * math.sin(k * 1.57)
        w.ring(c, W.unit(c2 - c), r, step * 0.90, 13, max(8, int(r / 4.3)), GOLD if k % 5 else RUBY, fill=0.93)
    h = P[-1] + AXIS * 60
    f = W.unit(out + AXIS * 0.1)
    s = np.cross(AXIS, f)
    w.part = "face"
    ball_of(w, h, 82, AXIS, GOLD, 29, 13)
    for e in (-1, 1):
        n_ = W.unit(f + s * e * 0.40 + AXIS * 0.06)
        w.ring(h + n_ * 103, n_, 27, 16, 14, 12, JADE, fill=0.95)
        w.ring(h + n_ * 105, n_, 8, 16, 14, 5, RUBY, fill=0.95)
    w.ring(h + W.unit(f - AXIS * 0.48) * 101, W.unit(f - AXIS * 0.42), 15, 13, 12, 8, RUBY, fill=0.95)
    w.part = "hat"
    for r, m in ((118, 24), (78, 16)):
        w.ring(h + AXIS * 78, AXIS, r, 42, 13, m, JADE, face="axis", fill=0.95)
    turned(w, h + AXIS * 82, AXIS, [(0, 62), (58, 54)], lambda t, q: RUBY if t < 0.4 else JADE, course=29, pane=28, thick=12)
    for k in range(5):
        g = math.tau * k / 5
        ball_of(w, h + AXIS * 102 + (f * 0.6 + s * 0.8) * 66 + (AXIS * math.cos(g) + (s * 0.6 - f * 0.8) * math.sin(g)) * 20, 12, AXIS, GOLD, 11, 8)


def house(w):
    """She had it very nice."""
    f0 = FRONT + 2.9
    d = at(0.30, f0)
    p, f, u, s = loose(d * (FLOOR + 6), d, AXIS)
    w1 = Big(w, p(0, 0), 1.35)
    w.part = "table"
    w1.ring(p(0, 92), u, 74, 58, 14, 17, RUBY, face="axis", fill=0.95)
    w1.ring(p(0, 92), u, 24, 42, 14, 7, RUBY, face="axis", fill=0.95)
    w1.rod([p(0, 84), p(0, 8)], 20, 20, 38, RUBY, normal=f, fill=0.95)
    turned(w1, p(0, 104), u, [(0, 26), (20, 40), (50, 40), (64, 14)], lambda t, q: JADE, course=20, pane=20, thick=10)     # a teapot
    w1.rod([p(38, 124), p(68, 142), p(76, 160)], 12, 12, 20, JADE, normal=s, fill=0.95)
    w1.rod([p(-38, 146), p(-66, 134), p(-38, 116)], 9, 9, 20, JADE, normal=s, fill=0.95)
    w.part = "picture"
    q = at(0.30, FRONT + 2.15)
    c = q * (around(q) - 40)
    p, f, u, s = loose(c, AXIS, -q)
    for x in range(-3, 4):                                      # her mother
        for y in range(-3, 4):
            edge = abs(x) == 3 or abs(y) == 3
            worm_ = (x, y) in ((0, -2), (0, -1), (1, 0), (1, 1), (0, 2), (-1, 2))
            w.plate(p(0, y * 44, x * 44), f, u, (41, 24 if edge else 12, 41), GOLD if edge else RUBY if worm_ else JADE)


def biter(w):
    """They have stopped chewing."""
    F = lambda x, y: at(0.06 + y, FRONT + x / math.cos(min(1.0, abs(0.06 + y)))) * 1138
    line_ = lambda pts, wide, tone, closed=False: w.rod(pts, wide, 18, 42, tone, normal=lambda q: q, fill=0.95, closed=closed)
    w.part = "biter"
    for e in (-1, 1):
        line_([F(e * 0.22 + 0.135 * math.cos(g), 0.15 + 0.155 * math.sin(g)) for g in np.linspace(0, math.tau, 23)[:-1]], 32, GOLD, True)
        line_([F(e * 0.22 - e * 0.02 + 0.045 * math.cos(g), 0.12 + 0.05 * math.sin(g)) for g in np.linspace(0, math.tau, 11)[:-1]], 32, RUBY, True)
        line_([F(e * (0.09 + 0.28 * t), 0.36 + 0.035 * math.sin(math.pi * t) + 0.03 * (1 - t)) for t in np.linspace(0, 1, 7)], 36, RUBY)
    line_([F(x, y) for x, y in ((0.05, 0.06), (0.085, -0.05), (0.0, -0.075), (-0.055, -0.05))], 26, GOLD)
    line_([F(0.15 * math.cos(g), -0.21 + 0.075 * math.sin(g)) for g in np.linspace(0, math.tau, 19)[:-1]], 34, RUBY, True)
    for x in (-0.05, 0.05):
        w.plate(F(x, -0.165), -W.unit(F(x, -0.165)), AXIS, (84, 18, 50), JADE)


def crumbs(w):
    """The bit that was in the way."""
    w.part = "crumb"
    o = _x * math.cos(FRONT) + _y * math.sin(FRONT)
    for k in range(26):
        d = W.unit(o + 0.55 * W.fibonacci(26)[k])
        c = d * (700 + 240 * ((k * 0.61803) % 1))
        g = W.unit(W.fibonacci(26)[(k * 7) % 26] + d * 0.3)
        q = 24 + 20 * ((k * 5) % 4) / 4
        w.plate(c, g, W.tangent_pair(g)[0], (q * 1.5, q, q * 1.8), JADE if k % 3 else RUBY)


def cut(d, more=0.0):
    return bite(d) > -0.05


def build(w):
    worm(w)
    house(w)
    pips(w)
    stalk(w)
    biter(w)
    crumbs(w)
    flesh(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.34, [at(0.30, FRONT + 2.9)])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if bite(x) < -0.2 and abs(float(x @ AXIS)) < 0.8 and all(angle(x, c) > r + 0.1 for c, r in BORES)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "face", "hat", "worm", "table", "biter", "pip", "picture")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


OUTWARD = _x * math.cos(FRONT) + _y * math.sin(FRONT)
SIDE = np.cross(AXIS, OUTWARD)
SHOTS = {
    "whole": eye(OUTWARD * -330 + AXIS * 700 + SIDE * 330, OUTWARD * 760 + AXIS * 40, AXIS, 106),
    "biter": eye(OUTWARD * 430 + AXIS * 260 - SIDE * 260, OUTWARD * 1100 + AXIS * 90 - SIDE * 20, AXIS, 104),
    "worm": eye(at(0.03, FRONT + 0.10) * 1125, at(0.06, FRONT + 0.27) * 800, AXIS, 92),
    "pips": eye(at(0.38, FRONT + 3.45) * 860, at(0.0, FRONT + 3.14) * 640, AXIS, 92),
    "door": eye(BORES[0][0] * 620 + AXIS * 60, BORES[0][0] * 1080, AXIS, 96),
    "table": eye(at(0.55, FRONT + 2.25) * 850, at(0.30, FRONT + 2.9) * 590, at(0.4, FRONT + 2.9), 88),
    "along": eye(at(-0.1, FRONT + 2.35) * 700, at(0.1, FRONT + 1.5) * 860, AXIS, 98),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Spoon", "even"), "sky": "Stormfront"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Weevil", "element": "Mass", "count": 4},
    {"species": "Ant", "element": "Time", "count": 4},
    {"species": "VelvetWorm", "element": "Charge", "count": 4},
    {"species": "Hornet", "element": "Space", "count": 4},
    {"species": "Leopard", "element": "Mass", "count": 3},
]
HIVES = []
