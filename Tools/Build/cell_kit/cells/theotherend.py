"""A bowl of spaghetti, and two mice."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "theotherend"
SEED = 751
NAME = "The Other End of It"
DESCRIPTION = "A bowl of spaghetti with meatballs, and nobody at the table. The telephone rang. There are two mice, one on each side of the bowl, who have not met. Each of them has found the end of a very good piece of spaghetti, and has started, and is doing well. It is the same piece. It is not a long one, for spaghetti, and it is getting shorter from both ends."
ORIGIN = {
    "maker": "boiled for nine minutes by somebody who said it would only be a moment",
    "today": "a cave is a hole in something solid; this one is all the places where a very long string is not",
    "needs": "long round strands that wind about the core and leave room to fly between them",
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


LO, HI = -640.0, 60.0


def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def glass(z):
    """A bowl."""
    return 1085 * math.sqrt(max(0.02, 1 - ((z - 130) / 1060.0) ** 2))


def bowl(w):
    zs = np.linspace(-880, 130, 19)
    for k in range(18):
        z = (zs[k] + zs[k + 1]) / 2
        r = glass(z)
        slope = (glass(z + 6) - glass(z - 6)) / 12
        n = max(8, int(round(math.tau * r / 98)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            o, t = round_(f)
            band = k in (14, 15) and (j // 2) % 2
            if k in (4, 5, 9, 10) and (j // 3) % 3 == 0:
                continue                                        # it has been in the family for years
            w.part = "pattern" if band or k == 17 else "bowl"
            w.plate(o * r + AXIS * z, W.unit(o - AXIS * slope), t, (56 * math.hypot(1, min(1.8, abs(slope))) * 0.93, 14, math.tau * r / n * 0.93), JADE if band or k == 17 else W.BLUE)


def strand(i):
    """One piece, going about its business."""
    d = W.fibonacci(40)[(i * 11) % 40]
    u, v = W.tangent_pair(W.unit(d + AXIS * 0.8 * np.sign(float(d @ AXIS) or 1)))
    r0 = 530 + 58 * (i % 6)
    pts = []
    for t in np.linspace(0, 1, 74):
        g = 0.7 * i + t * math.tau * (0.9 + 0.35 * (i % 3))
        q = W.unit(u * math.cos(g) + v * math.sin(g) + d * 0.34 * math.sin(3 * g + i))
        z = float(q @ AXIS)
        r = r0 + 46 * math.sin(2.3 * g + 1.7 * i)
        c = q * r
        h = float(c @ AXIS)
        if h > 20:                                              # it lies in the bowl, not over it
            c = c - AXIS * (h - 20) * 0.8
            flat = c - AXIS * float(c @ AXIS)
            c = c + flat * (max(1.0, (505 + 26 * (i % 9)) / np.linalg.norm(flat)) - 1)
        pts.append(c)
    return pts


def spaghetti(w):
    w.part = "spaghetti"
    for i in range(12):
        w.rod(strand(i), 32, 26, 60, GOLD, normal=AXIS, fill=0.95)


def meatballs(w):
    w.part = "sauce"                                            # and the largest is in the middle
    for la in np.arange(0.1, 1.5, 0.145):
        n = max(3, int(round(math.tau * math.cos(la) * 462 / 70)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (round(la / 0.145) % 2)) / n
            if la < 0.5 + 0.38 * math.sin(4 * f) + 0.22 * math.sin(7 * f + 2):
                continue
            d = at(la, f)
            w.plate(d * 464, d, W.unit(np.cross(AXIS, d)), (62, 28, math.tau * math.cos(la) * 462 / n * 0.93), RUBY)
    for la, f, r in ((-0.06, 1.6, 128), (0.0, 3.45, 140), (0.02, 5.35, 128), (-0.6, 4.3, 132), (-0.6, 0.6, 126)):
        w.part = "meatball"
        c = at(la, f) * 800
        ball_of(w, c, r, AXIS, RUBY, 38, 14)


def fork(w):
    """Left standing."""
    foot = at(0.62, 4.05) * 640
    up = W.unit(AXIS + round_(4.05)[0] * 0.18)
    s = W.unit(np.cross(up, round_(4.05)[0]))
    n = np.cross(s, up)
    w.part = "fork"
    for e in (-1.5, -0.5, 0.5, 1.5):
        w.rod([foot - up * 250 + s * e * 40, foot + up * 30 + s * e * 42], 22, 20, 46, JADE, normal=n, taper=lambda x: 0.5 + 0.5 * x, fill=0.95)
    for x in range(-2, 3):
        for y in range(2):
            w.plate(foot + up * (56 + 44 * y) + s * x * 38 * (1 - 0.25 * y), n, up, (36, 20, 42), JADE)
    w.rod([foot + up * 140, foot + up * 420], 50, 24, 50, JADE, normal=n, fill=0.95)
    w.part = "twirl"
    pts = [foot + up * (-230 + 34 * g / math.tau * 1.45) + (s * math.cos(g) + n * math.sin(g)) * (118 + 16 * math.sin(g * 0.7)) for g in np.arange(0, math.tau * 5, 0.24)]
    w.rod(pts, 38, 32, 44, GOLD, normal=up, fill=0.95)


MICE = [0.45, 2.75]


def mouse(w, f0, k):
    """Doing well."""
    o, t = round_(f0)
    away = -t if k else t
    c = o * 905 + AXIS * 285
    p, f, u, s = loose(c, AXIS, -o * 0.7 + away * 0.45)
    w = Big(w, c, 1.55)
    w.part = "mouse"
    tone = (JADE, RUBY)[k]
    ball_of(w, p(-20, -10), 74, u, tone, 29, 12, tall=1.2)
    ball_of(w, p(26, 96), 54, u, tone, 25, 12)
    ball_of(w, p(78, 84), 26, u, tone, 18, 10)
    ball_of(w, p(106, 88), 11, u, GOLD, 10, 8)
    for e in (-1, 1):
        w.ring(p(-6, 152, e * 52), W.unit(f + s * e * 0.3), 46, 26, 14, 14, tone, face="axis", fill=0.95)
        w.ring(p(-4, 152, e * 52), W.unit(f + s * e * 0.3), 20, 24, 14, 7, GOLD, face="axis", fill=0.95)
        n = W.unit(f + s * e * 0.55 + u * 0.42)
        ball_of(w, p(26, 96) + n * 64, 13, u, GOLD, 11, 8)
        limb(w, [p(30, 30, e * 54), p(80, 34, e * 44), p(104, 52, e * 20)], 14, tone, 24)
        w.plate(p(38, -92, e * 40), u, f, (34, 16, 74), GOLD)
        for y in (-8, 8):
            w.rod([p(90, 86 + y, e * 18), p(96, 90 + 3 * y, e * 92)], 6, 6, 34, GOLD, normal=u, fill=0.95)
    w.rod([p(-84, -50), p(-150, -62, 30), p(-190, -20, 70), p(-170, 40, 90), p(-120, 60, 70)], 15, 14, 30, GOLD, normal=u, taper=lambda x: 1 - 0.6 * x, fill=0.94)
    return w.at(p(118, 74))


def the_piece(w):
    """It is the same piece."""
    ends = [mouse(w, g, k) for k, g in enumerate(MICE)]
    a_, b_ = ends
    mid = W.unit((a_ + b_) / 2)
    w.part = "piece"
    pts = []
    for t in np.linspace(0, 1, 40):
        c = a_ * (1 - t) + b_ * t - AXIS * 150 * math.sin(math.pi * t) + 22 * AXIS * math.sin(5 * math.pi * t)
        r = np.linalg.norm(c)
        pts.append(c * max(1.0, 640 / r) if 0.1 < t < 0.9 else c)
    w.rod(pts, 34, 34, 44, GOLD, normal=AXIS, fill=0.95)


def cheese(w):
    """Quite a lot."""
    w.part = "cheese"
    for k in range(46):
        o, t = round_(2.39996 * k + 0.4)
        z = 470 + 520 * ((k * 0.61803) % 1)
        r = 60 + 560 * ((k * 0.377) % 1)
        c = o * r + AXIS * z
        c = c * max(1.0, 560 / np.linalg.norm(c)) * min(1.0, 1120 / np.linalg.norm(c))
        g = W.tangent_pair(W.fibonacci(46)[(k * 7) % 46])
        w.rod([c + g[0] * 30 * math.cos(x) + g[1] * 30 * math.sin(x) for x in np.linspace(0, 2.4, 4)], 17, 9, 24, JADE, normal=np.cross(g[0], g[1]), fill=0.94)
    w.part = "basil"
    for f, r in ((3.3, 640), (3.6, 760), (5.9, 700)):
        c = at(0.36, f) * r
        p, q, u, s = loose(c, W.unit(c), round_(f)[1])
        for k in range(7):
            wide = 108 * math.sin(math.pi * (k + 0.8) / 7.9)
            for e in (-1, 1):
                w.plate(p(-130 + 40 * k, 26 * math.sin(k * 0.5), e * wide * 0.5), W.unit(u + s * e * 0.4), q, (wide * 0.95, 11, 37), JADE)


def cut(d, more=0.0):
    return False


def build(w):
    the_piece(w)
    fork(w)
    meatballs(w)
    spaghetti(w)
    cheese(w)
    bowl(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "mouse", "piece", "fork", "twirl", "sauce", "meatball", "basil")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


MID = W.unit(round_(1.6)[0])
SHOTS = {
    "whole": eye(at(0.0, 1.6) * 1080 + AXIS * 330, at(0.0, 1.6) * 300 + AXIS * 230, AXIS, 112),
    "piece": eye(at(0.0, 4.75) * 330 + AXIS * 760, at(0.0, 1.6) * 760 + AXIS * 170, AXIS, 104),
    "mouse": eye(at(0.0, 1.1) * 720 + AXIS * 480, at(0.0, 0.45) * 905 + AXIS * 330, AXIS, 92),
    "other": eye(at(0.0, 2.1) * 720 + AXIS * 480, at(0.0, 2.75) * 905 + AXIS * 330, AXIS, 92),
    "inside": eye(at(-0.2, 3.4) * 760, at(-0.25, 4.3) * 720, AXIS, 102),
    "fork": eye(at(0.0, 4.9) * 640 + AXIS * 640, at(0.62, 4.05) * 660, AXIS, 92),
    "under": eye(at(-0.75, 0.3) * 760, at(-0.6, 1.4) * 760, AXIS, 102),
}
PARTS = {"nucleus": "Mousetrap", "cytoplasm": ("Spoon", "even"), "sky": "Beingreasonable"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Koala", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Horsefly", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
    {"species": "Silverfish", "element": "Mass", "count": 3},
]
HIVES = []
