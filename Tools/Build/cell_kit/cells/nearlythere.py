"""A prison tunnel, dug with a spoon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "nearlythere"
SEED = 881
NAME = "Eleven Years with a Spoon"
DESCRIPTION = "A tunnel out of a prison, dug with a spoon. It starts behind a bed and goes once and a half round, because it was dark, and the plan was on the back of a stamp. The core is the ball at the end of the chain. Three moles came along in the fourth year and have been very good about it. There is a mop in the bed, in a nightcap, that has fooled everyone since the spring. The tunnel comes up tonight. It comes up under the governor's desk."
ORIGIN = {
    "maker": "dug from the inside, one dessertspoon at a time",
    "today": "every tunnel in a cell goes somewhere; this one was told it did",
    "needs": "a long tube with props in it, a room at each end, and three moles",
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


LO, HI = -700.0, 700.0
TURN = math.tau * 1.5
G0 = 0.5

def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi

def head_(w, h, f, u, s, r, skin, eye_, mult=1.0, size=0.27, wide=0.42):
    w.part = "head"
    ball_of(w, h, r, u, skin, r * 0.46, 11 / mult)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(f + s * e * wide + u * 0.16)
        w.ring(h + n * r * 1.27, n, r * size, 12 / mult, 11 / mult, 9, eye_, fill=0.95)
        w.ring(h + n * r * 1.31, n, r * 0.09, 12 / mult, 10 / mult, 4, RUBY if eye_ != RUBY else JADE, fill=0.95)


def glass(z):
    return 1040.0


def way(x):
    """x from the bed (0) to the desk (1)."""
    la = 0.62 - 1.02 * x + 0.13 * math.sin(x * 21.0)
    g = G0 + TURN * x
    r = 815 + 55 * math.sin(x * 15.0 + 1.0)
    return at(la, g) * r


def along(x):
    c = way(x)
    d = W.unit(way(x + 0.004) - way(x - 0.004))
    up = W.unit(AXIS - d * float(AXIS @ d))
    return c, d, up, np.cross(up, d)


def tunnel(w):
    n = 104
    for i in range(n):
        x = (i + 0.5) / n
        c, d, up, s = along(x)
        step = np.linalg.norm(way((i + 1) / n) - way(i / n))
        for j in range(11):
            g = math.tau * (j + 0.5 * (i % 2)) / 11
            e = up * math.cos(g) + s * math.sin(g)
            big = 128 + 13 * math.sin(i * 2.3 + j * 1.7) + 8 * math.sin(i * 5.1 + j * 4.2)
            inner = float(e @ W.unit(c)) < -0.45
            if inner and (i // 6) % 3 == 1:
                continue                                        # it fell in here; look out at the core
            w.part = "earth"
            w.plate(c + e * big, W.unit(e + d * 0.12 * math.sin(i * 3 + j)), d, (math.tau * big / 11 * 0.88, 14, step * 0.92), W.BLUE)


def props(w):
    """Bed slats, mostly."""
    for i in range(20):
        c, d, up, s = along(0.035 + 0.93 * i / 19)
        tone = GOLD
        w.part = "prop"
        w.rod([c - up * 96 + s * 86, c + up * 84 + s * 78], 16, 16, 60, tone, normal=d, fill=0.95)
        w.rod([c - up * 96 - s * 86, c + up * 84 - s * 78], 16, 16, 60, tone, normal=d, fill=0.95)
        w.rod([c + up * 103 - s * 92, c + up * 103 + s * 92], 17, 17, 61, tone, normal=d, fill=0.95)
        if i % 3 == 1:                                          # a candle in a tin
            w.part = "candle"
            q = c + up * 58 + s * 52
            w.ring(q, up, 13, 20, 8, 6, JADE, fill=0.95)
            w.rod([q + up * 14, q + up * 38], 11, 11, 24, RUBY, normal=d, taper=lambda x: 1 - 0.7 * x, fill=0.95)


def rails(w):
    """And a cart, on two lengths of gutter."""
    w.part = "rail"
    for e in (-1, 1):
        pts = []
        for x in np.linspace(0.30, 0.66, 40):
            c, d, up, s = along(x)
            pts.append(c - up * 98 + s * e * 34)
        w.rod(pts, 18, 15, 46, JADE, normal=AXIS, fill=0.93)
    c, d, up, s = along(0.48)
    o = c - up * 48
    w.part = "cart"
    for y in range(2):
        for e in (-1, 1):
            w.plate(o + s * e * 50 + up * (24 * y - 8), s, d, (22, 13, 118), RUBY)
            w.plate(o + d * e * 66 + up * (24 * y - 8), d, s, (22, 13, 84), RUBY)
    for e in (-1, 1):
        for q in (-1, 1):
            w.ring(o + s * e * 40 + d * q * 40 - up * 34, s, 12, 12, 9, 7, JADE, fill=0.95)
    for k in range(9):
        w.plate(o + d * (-42 + 21 * (k % 5)) + s * (-18 + 36 * (k // 5)) + up * 26, W.unit(up + s * 0.3 * (k % 3 - 1)), d, (24, 20, 18), W.BLUE)


def mole(cell, c, up, f, k, tool):
    w = Big(cell, c, k)
    s = np.cross(up, f)
    m = 1.0
    w.part = "mole"
    turned(w, c, up, [(0, 42), (40, 44), (74, 30)], lambda x, q: RUBY, course=25, pane=27, thick=12)
    h = c + up * 98 + f * 8
    ball_of(w, h, 32, up, RUBY, 18, 11)
    w.part = "face"
    w.rod([h + f * 40 - up * 4, h + f * 66 - up * 8], 22, 20, 26, GOLD, normal=up, taper=lambda x: 1 - 0.35 * x, fill=0.95)
    for e in (-1, 1):                                           # spectacles
        n = W.unit(f + s * e * 0.62 + up * 0.30)
        w.ring(h + n * 47, n, 12, 11, 8, 8, JADE, fill=0.95)
    w.part = "hat"
    w.ring(h + up * 32, up, 27, 11, 26, 11, GOLD, fill=0.95)
    w.ring(h + up * 46, up, 17, 13, 17, 8, GOLD, fill=0.95)
    w.plate(h + up * 42 + f * 34, f, up, (15, 11, 15), JADE)
    w.part = "paw"
    for e in (-1, 1):
        q = c + up * 50 + s * e * 52 + f * 32
        w.rod([c + up * 56 + s * e * 42, q], 15, 15, 28, RUBY, normal=up, fill=0.95)
        for v in range(4):
            a_ = -0.75 + 0.5 * v
            d_ = W.unit(f * math.cos(a_) + (s * e * 0.6 + up * 0.8) * math.sin(a_))
            w.rod([q + d_ * 6, q + d_ * 34], 9, 9, 27, JADE, normal=s, taper=lambda x: 1 - 0.5 * x, fill=0.95)
    if tool:                                                    # the spoon
        w.part = "spoon"
        q = c + up * 54 + s * 80 + f * 52
        w.rod([q - up * 64, q + up * 40], 10, 9, 34, GOLD, normal=f, fill=0.95)
        w.ring(q + up * 66, f, 17, 9, 13, 9, GOLD, fill=0.95)
        w.plate(q + up * 66 - f * 3, f, up, (20, 8, 20), GOLD)


def moles(w):
    for x, k, tool in ((0.955, 1.0, True), (0.745, 0.95, False), (0.215, 0.95, False)):
        c, d, up, s = along(x)
        mole(w, c - up * 96 + s * 16, up, W.unit(-d + 0.25 * s) if x < 0.9 else W.unit(-W.unit(c) * 0.55 - d), k, tool)


def bed(w):
    """Fast asleep. Has been since the spring."""
    c = way(0.0)
    d = -along(0.004)[1]
    up = W.unit(AXIS * 0.9 + W.unit(c) * 0.1)
    d = W.unit(d - up * float(d @ up))
    s = np.cross(up, d)
    o = c + d * 250 - up * 96
    w.part = "cell"                                             # three walls of it, and the bars
    for x in range(8):
        for y in range(5):
            w.plate(o + d * (-150 + 62 * x) + up * -30 + s * (-128 + 64 * y), up, d, (59, 15, 57), W.BLUE)
            if y < 4:
                w.plate(o + d * (-150 + 62 * x) - s * 170 + up * (8 + 64 * y), s, d, (59, 15, 57), W.BLUE)
    w.part = "bar"
    for x in range(8):
        q = o + d * (-140 + 62 * x) + s * 172
        w.rod([q - up * 26, q + up * 226], 14, 14, 62, JADE, normal=s, fill=0.95)
    w.rod([o + d * -160 + s * 172 + up * 236, o + d * 310 + s * 172 + up * 236], 18, 16, 58, JADE, normal=s, fill=0.95)
    w.part = "bed"
    b = o + d * 90 + up * 40
    for x in range(6):
        for y in range(3):
            up_ = 26 if 0 < x < 5 and y == 1 else 0
            w.plate(b + d * (-120 + 48 * x) + s * (-88 + 44 * y) + up * up_, up, d, (41, 24, 45), RUBY if (x + y) % 2 else GOLD)
    for e in (-1, 1):
        for q in (-1, 1):
            w.rod([b + d * 142 * e + s * (-44 + 66 * q) - up * 56, b + d * 142 * e + s * (-44 + 66 * q) + up * (70 if e > 0 else 24)], 13, 13, 40, JADE, normal=d, fill=0.95)
    w.part = "mop"
    h = b + d * 168 - s * 44 + up * 56
    h = b + d * 116 - s * 44 + up * 52
    for k in range(9):
        a_ = math.tau * k / 9
        e = s * math.cos(a_) + d * math.sin(a_)
        w.rod([h + up * 20, h + up * 16 + e * 30, h - up * 14 + e * 50], 10, 10, 26, JADE, normal=up, fill=0.95)
    w.part = "nightcap"
    for k in range(4):
        w.ring(h + up * (36 + 17 * k) + d * 9 * k * k * 0.6, up, 24 - 5 * k, 15, 13, max(4, 9 - k), RUBY if k % 2 else GOLD, fill=0.95)


def desk(w):
    """Oh."""
    c, d, up, s = along(1.0)
    n = W.unit(c)
    up = W.unit(AXIS)
    f = W.unit(d - up * float(d @ up))
    s = np.cross(up, f)
    o = c + f * 215 + up * 70
    w.part = "carpet"
    for x in range(7):
        for y in range(7):
            if abs(x - 1) < 2 and abs(y - 3) < 2 and x < 3:
                continue                                        # the hole
            edge = x in (0, 6) or y in (0, 6)
            w.plate(o + f * (-210 + 66 * x) + s * (-198 + 66 * y), up, f, (62, 14, 62), GOLD if edge else RUBY if (x + y) % 2 else W.BLUE)
    w.part = "desk"
    q = o + f * 10 + up * 176
    for x in range(4):
        for y in range(5):
            w.plate(q + f * (-90 + 58 * x) + s * (-124 + 62 * y), up, f, (58, 17, 55), GOLD)
    for e in (-1, 1):
        for k in range(3):
            for x in range(3):
                w.plate(q + s * e * 124 + f * (-62 + 58 * x) - up * (40 + 46 * k), s, f, (42, 34, 54), GOLD if x != 1 else JADE)
    w.part = "boots"                                            # the governor's, and there are feet in them
    for e in (-1, 1):
        b = o + f * 168 + s * e * 34 + up * 12
        w.rod([b, b + up * 124], 32, 30, 30, RUBY, normal=f, fill=0.95)
        w.rod([b + up * 8 - f * 24, b + up * 8 - f * 64], 32, 28, 40, RUBY, normal=up, taper=lambda x: 1 - 0.25 * x, fill=0.95)


def ball(w):
    """Eleven years, and nobody asked for the key."""
    w.part = "shackle"
    side = at(0.62, G0 - 0.5)
    e1, e2 = W.tangent_pair(side)
    w.ring(side * 505, e1, 84, 40, 40, 16, GOLD, fill=0.95)
    w.part = "chain"
    p0 = side * 560
    c = way(0.0)
    d = -along(0.004)[1]
    p1 = c + d * 260
    mid = (p0 + p1) / 2 - AXIS * 60 + W.unit(p0 + p1) * 30
    prev = None
    n = 9
    for k in range(n):
        x = (k + 0.5) / n
        q = p0 * (1 - x) ** 2 + mid * 2 * x * (1 - x) + p1 * x * x
        q2 = p0 * (1 - x - 0.05) ** 2 + mid * 2 * (x + 0.05) * (1 - x - 0.05) + p1 * (x + 0.05) ** 2
        go = W.unit(q2 - q)
        a_, b_ = W.tangent_pair(go)
        v = a_ if k % 2 else b_
        n_ = np.cross(go, v)
        pts = [q + go * 40 * math.cos(t) + v * 21 * math.sin(t) for t in np.linspace(0, math.tau, 11)[:-1]]
        w.rod(pts, 13, 13, 23, GOLD if k % 2 else JADE, normal=n_, fill=0.93, closed=True)


def riveted(d):
    z = float(d @ at(0.62, G0 - 0.5))
    if abs(z) < 0.085:
        return JADE
    if z > 0.93:
        return GOLD
    return None


def cut(d, more=0.0):
    return False


def build(w):
    bed(w)
    desk(w)
    moles(w)
    ball(w)
    props(w)
    rails(w)
    tunnel(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), riveted(d) or W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "nightcap", "mop", "bed", "boots", "face", "hat", "paw", "spoon", "mole", "candle", "prop", "cart", "rail", "desk", "chain", "shackle")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


def see(x, back, turn=0.0, lift=0.0, fov=100):
    c, d, up, s = along(x)
    c2, d2, up2, s2 = along(min(1.0, max(0.0, x + back)))
    return eye(c2 + up2 * lift + s2 * turn, c + up * lift * 0.3, AXIS, fov)


_b = way(0.0) - along(0.004)[1] * 330
SHOTS = {
    "whole": eye(at(-0.62, G0 + 1.1) * 1090, at(0.0, G0 + 1.1) * 120, AXIS, 106),
    "inside": see(0.52, -0.075, 0, 26, 104),
    "cart": see(0.48, 0.055, 0, 30, 100),
    "mole": see(0.745, -0.045, -20, 20, 92),
    "bed": eye(_b + along(0.004)[3] * -430 + AXIS * 190, _b - AXIS * 30, AXIS, 92),
    "desk": eye(way(1.0) * 0.62 + along(0.99)[1] * -60 + AXIS * 330, way(1.0) + along(0.99)[1] * 220 + AXIS * 120, AXIS, 98),
    "chain": eye(at(0.62, G0 - 1.15) * 760 + AXIS * 60, at(0.62, G0 - 0.4) * 640, AXIS, 98),
    "under": eye(at(-0.75, G0 + 2.6) * 930, at(-0.1, G0 + 2.2) * 420, AXIS, 104),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Itisallhers", "cytoplasm": ("Dig", "clumps"), "sky": "Upforamoment"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "StarMole", "element": "Mass", "count": 3},
    {"species": "Rootvole", "element": "Time", "count": 4},
    {"species": "MoleCricket", "element": "Charge", "count": 4},
    {"species": "DesertLocust", "element": "Space", "count": 4},
    {"species": "Weevil", "element": "Mass", "count": 3},
]
HIVES = []
