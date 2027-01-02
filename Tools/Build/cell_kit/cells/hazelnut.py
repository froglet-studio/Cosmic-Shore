"""A box of chocolates, late in the evening."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "hazelnut"
SEED = 853
NAME = "Somebody Has Had the Hazelnut"
DESCRIPTION = "A box of chocolates, late in the evening, from the inside. The lid is up, and has a map on it, and nobody has looked at the map. The good ones have gone. One has been tried and put back. There is a hand coming down out of the dark, and it is only going to have the one, and it has been only going to have the one since nine o'clock. The big one in the middle is coffee, and everybody knows it."
ORIGIN = {
    "maker": "somebody in a paper hat, with a very small fork",
    "today": "a cell is full of things to pick, and the best is always taken first",
    "needs": "a core in a paper case, shapes with a stripe on, and one hand",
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


LO, HI = -460.0, 60.0

def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def glass(z):
    return 900.0


SPOTS = [(math.tau * k / 9 + 0.2, 735.0) for k in range(9)]


def coffee(d):
    """Everybody knows it."""
    a_, b_ = float(d @ AXIS), math.atan2(float(d @ _y), float(d @ _x))
    if a_ > 0.25:
        k = (b_ / math.tau * 5 + angle(d, AXIS) * 1.05) % 1     # piped on, going round
        if k < 0.30:
            return GOLD
    return None


def case_(w, c, r, up, tall, n, tone):
    """A paper case, pleated."""
    for k in range(n):
        o = _x * math.cos(math.tau * k / n) + _y * math.sin(math.tau * k / n)
        t = np.cross(AXIS, o)
        s = 0.45 if k % 2 else -0.45
        w.plate(c + o * (r + tall * 0.16) + AXIS * tall * 0.5, W.unit(o - AXIS * 0.30 + t * s), W.unit(AXIS + o * 0.32), (math.tau * r / n * 0.98, 10, tall), tone)


def paper(w):
    """The one in the middle has the best case."""
    w.part = "bigcase"
    n = 44
    for ring in range(2):
        for k in range(n):
            g = math.tau * (k + 0.5 * ring) / n
            o, t = round_(g)
            s = 0.5 if k % 2 else -0.5
            r = 420 + 100 * ring
            z = -330 + 150 * ring
            w.plate(o * r + AXIS * z, W.unit(o - AXIS * 0.62 + t * s), W.unit(AXIS + o * 0.68), (math.tau * r / n * 0.94, 13, 158), RUBY if ring else GOLD)


def chocolates(cell):
    for k, (g, r) in enumerate(SPOTS):
        o, t = round_(g)
        c = o * r + AXIS * -520
        cell.part = "case"
        big = Big(cell, c, 1.42)
        case_(big, c, 118, AXIS, 92, 22, (JADE, GOLD, RUBY)[k % 3])
        kind = k % 9
        w = big
        w.part = "chocolate"
        if kind in (2, 6):                                      # gone
            continue
        base = c + AXIS * 26
        if kind in (0, 7):                                      # a dome, with a nut on it
            turned(w, base, AXIS, [(0, 100), (70, 96), (120, 66), (146, 26)], lambda x, q: W.BLUE if kind else RUBY, course=37, pane=40, thick=13)
            ball_of(w, base + AXIS * 168, 34, AXIS, GOLD, 20, 11)
        elif kind in (1, 5):                                    # square, with a line across it
            for x in range(-2, 3):
                for y in range(-2, 3):
                    w.plate(base + (o * x + t * y) * 37 + AXIS * 116, AXIS, o, (35, 13, 35), JADE if x == y else (GOLD if kind == 1 else RUBY))
            for q in range(4):
                a_, b_ = (o, t) if q % 2 else (t, o)
                e = 1 if q < 2 else -1
                for y in range(-2, 3):
                    for z in range(3):
                        w.plate(base + a_ * e * 96 + b_ * y * 37 + AXIS * (18 + 37 * z), a_, AXIS, (35, 13, 35), GOLD if kind == 1 else RUBY)
        elif kind == 3:                                         # a shell
            for j in range(9):
                q = -1.2 + 2.4 * j / 8
                go = W.unit(o * math.cos(q) + t * math.sin(q))
                w.rod([base - o * 70 + go * 14 + AXIS * 20, base - o * 70 + go * 92 + AXIS * 104, base - o * 70 + go * 176 + AXIS * 30], 32, 20, 36, JADE if j % 2 else GOLD, normal=AXIS, fill=0.94)
        elif kind == 4:                                         # tried, and put back
            bite = base + o * -100 + AXIS * 110
            for z in range(4):
                n = 16
                for j in range(n):
                    q = math.tau * (j + 0.5 * (z % 2)) / n
                    e = o * math.cos(q) + t * math.sin(q)
                    p = base + e * 100 + AXIS * (18 + 37 * z)
                    if np.linalg.norm(p - bite) < 98:
                        continue
                    w.plate(p, e, AXIS, (37, 13, 35), W.BLUE if z % 2 else JADE)
            for x in range(-3, 4):
                for y in range(-3, 4):
                    p = base + (o * x + t * y) * 30 + AXIS * 156
                    if math.hypot(x, y) < 3.4 and np.linalg.norm(p - bite) > 98:
                        w.plate(p, AXIS, o, (28, 13, 28), JADE)
            w.part = "cream"
            for j in range(13):
                e = W.unit(W.fibonacci(13)[j] - W.unit(bite - base) * 0.9)
                p = bite + e * 96
                if float((p - base) @ AXIS) > 16 and np.linalg.norm((p - base) - AXIS * float((p - base) @ AXIS)) < 92:
                    w.plate(p, -e, W.tangent_pair(e)[0], (42, 12, 42), RUBY)
        else:                                                   # a heart, in foil
            for z in range(3):
                for j in range(24):
                    q = math.tau * j / 24
                    hx = 16 * math.sin(q) ** 3
                    hy = 13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)
                    q2 = q + 0.02
                    vx = 16 * math.sin(q2) ** 3 - hx
                    vy = 13 * math.cos(q2) - 5 * math.cos(2 * q2) - 2 * math.cos(3 * q2) - math.cos(4 * q2) - hy
                    go = W.unit(t * vx + o * vy)
                    k_ = 6.4 * (1 - 0.13 * z)
                    w.plate(base + t * hx * k_ + o * hy * k_ + AXIS * (20 + 38 * z), np.cross(AXIS, go), go, (36, 13, 27), RUBY)
            for x in range(-3, 4):
                for y in range(-3, 4):
                    if (x * 26 / 86) ** 2 + ((y * 26 + 0) / 80) ** 2 < 0.82:
                        w.plate(base + t * x * 26 + o * (y * 26 + 8) + AXIS * 124, AXIS, o, (24, 12, 24), GOLD if abs(x) + abs(y) < 2 else RUBY)


def box_(w):
    for k in range(7):
        z = -540 + 72 * (k + 0.5)
        n = 56
        for j in range(n):
            g = math.tau * (j + 0.5 * (k % 2)) / n
            o, t = round_(g)
            w.part = "lace" if k == 6 else "side"
            if k == 6:                                          # paper lace, all the way round
                w.ring(o * 925 + AXIS * (z + 6), o, 46, 13, 15, 10, GOLD if j % 2 else JADE, fill=0.94)
            else:
                w.plate(o * 930 + AXIS * z, o, t, (67, 14, math.tau * 930 / n * 0.93), W.BLUE)
    w.part = "tray"
    for i in range(8):
        r = 455 + 62 * i
        n = int(round(math.tau * r / 118))
        for j in range(n):
            o, t = round_(math.tau * (j + 0.5 * (i % 2)) / n)
            q = o * r + AXIS * -556
            if any(np.linalg.norm(q - (round_(g)[0] * rr + AXIS * -556)) < 158 for g, rr in SPOTS):
                continue
            w.plate(q, AXIS, t, (57, 13, math.tau * r / n * 0.93), W.BLUE)


def lid(w):
    """There is a map. Nobody has looked at it."""
    f0 = math.pi
    o, t = round_(f0)
    up = AXIS
    base = o * 905 + AXIS * 20
    w.part = "map"
    for i in range(9):
        for j in range(-7, 8):
            c = base + up * (32 + 62 * i) + t * j * 84
            if math.hypot(j * 84, 62 * i - 110) > 560 or np.linalg.norm(c) > 1150:
                continue
            w.plate(c, o, t, (58, 13, 78), W.BLUE)
    w.part = "drawing"
    for k in range(9):
        g = math.tau * k / 9
        c = base - o * 24 + up * (225 + 150 * math.sin(g)) + t * 270 * math.cos(g)
        tone = (JADE, GOLD, RUBY)[k % 3]
        if k % 3 == 0:
            w.ring(c, o, 40, 13, 15, 10, tone, fill=0.95)
        elif k % 3 == 1:
            for e in (-1, 1):
                w.rod([c - t * 38 + up * 38 * e, c + t * 38 + up * 38 * e], 15, 13, 38, tone, normal=o, fill=0.95)
                w.rod([c - up * 26 + t * 38 * e, c + up * 26 + t * 38 * e], 15, 13, 26, tone, normal=o, fill=0.95)
        else:
            w.rod([c - up * 40, c + t * 40, c + up * 34 + t * 18, c + up * 16, c + up * 34 - t * 18, c - t * 40], 15, 13, 26, tone, normal=o, fill=0.95, closed=True)
    w.ring(base - o * 24 + up * 225, o, 66, 13, 17, 14, RUBY, fill=0.95)


def hand(w):
    """Only the one."""
    g, r = SPOTS[8]
    o, t = round_(g)
    tip = o * (r - 30) + AXIS * -190
    w = Big(w, tip, 1.3)
    w.part = "hand"
    up = W.unit(AXIS + o * 0.22)
    f = W.unit(t - up * float(t @ up))
    s = np.cross(up, f)
    p = lambda a_, b_, c_=0.0: tip + s * a_ + up * b_ + f * c_
    limb(w, [p(0, 430), p(6, 300)], 92, GOLD, 40)                 # the palm
    for k in range(4):
        x = -78 + 52 * k
        if k < 1:
            pts = [p(x, 290), p(x - 22, 180, 20), p(x - 6, 80, 26), p(0, 0, 18)]
        else:
            pts = [p(x, 285), p(x + 10, 170, 26), p(x + 6, 92 + 14 * k, 60)]
        limb(w, pts, 26, GOLD, 30)
    limb(w, [p(66, 350, -50), p(96, 240, -76), p(60, 110, -52), p(24, 10, -20)], 28, GOLD, 30)
    w.part = "nail"
    w.plate(p(-28, 34, 6), W.unit(-s + f * 0.2), up, (30, 11, 42), RUBY)
    w.plate(p(56, 44, -40), W.unit(s - f * 0.4), up, (32, 11, 44), RUBY)
    w.part = "cuff"
    for k in range(2):
        w.ring(p(0, 470 + 62 * k), up, 128 + 14 * k, 56, 17, 17, JADE if k else RUBY, fill=0.94)
    w.part = "ring"
    w.ring(p(34, 226, 13), W.unit(up - f * 0.2), 40, 16, 13, 10, JADE, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    hand(w)
    chocolates(w)
    paper(w)
    lid(w)
    box_(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR + (8 if coffee(d) else -8)), d, W.unit(np.cross(AXIS, d)), (60, 22 if coffee(d) else 8, math.tau * math.cos(la) * FLOOR / n * 0.93), coffee(d) or W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "nail", "ring", "hand", "cuff", "cream", "chocolate", "drawing", "case", "bigcase", "lace")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


H_ = SPOTS[8][0]
SHOTS = {
    "whole": eye(at(0.0, H_ + 1.15) * 850 + AXIS * 270, at(0.0, H_ - 1.7) * 330 + AXIS * -130, AXIS, 106),
    "hand": eye(at(0.0, H_ + 0.85) * 700 + AXIS * -60, at(0.0, H_) * 720 + AXIS * -140, AXIS, 98),
    "tried": eye(at(0.0, SPOTS[4][0] - 0.55) * 690 + AXIS * -170, at(0.0, SPOTS[4][0]) * 735 + AXIS * -430, AXIS, 92),
    "map": eye(at(0.0, math.pi + 1.0) * 640 + AXIS * 330, at(0.0, math.pi) * 900 + AXIS * 230, AXIS, 98),
    "row": eye(at(0.0, SPOTS[1][0] - 0.85) * 800 + AXIS * -40, at(0.0, SPOTS[1][0] + 0.5) * 740 + AXIS * -420, AXIS, 98),
    "above": eye(at(1.12, H_ + 2.6) * 1000, AXIS * -200, AXIS, 100),
}
PARTS = {"nucleus": "Segments", "membrane": "Itwasbyatree", "cytoplasm": ("Acorn", "even"), "sky": "Itisforthewinter"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Ant", "element": "Mass", "count": 4},
    {"species": "Monitor", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
    {"species": "Squirrel", "element": "Mass", "count": 3},
]
HIVES = []
