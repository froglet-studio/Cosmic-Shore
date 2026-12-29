"""Between the mattresses, with the pea."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "shefeltit"
SEED = 691
NAME = "She Felt It"
DESCRIPTION = "Between the mattresses, a long way down, with the pea. There were going to be twenty, but the ceiling is only so high. They put it here to find out whether she was a real princess, and she is lying at the top with her eyes wide open, counting. It is ten past three. She is not going to say anything about it at breakfast. She is going to say it was lovely, and look at them."
ORIGIN = {
    "maker": "stuffed by nine sisters with everything that was soft in the kingdom, and stacked by somebody with a point to prove",
    "today": "the core of a cell is the largest thing in it, and nobody has ever had to sleep on one",
    "needs": "floors that bend over the core of a cell, and springs between them that push back",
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


LO, HI = -300.0, 300.0
BEDS = [(140, 345), (400, 250), (640, 165), (-140, -345), (-400, -250)]   # where each one lies at its edge, and how far the pea lifts it


def lie(k, r):
    """How high mattress k is, so far from the middle."""
    z, up = BEDS[k]
    return z + up * math.exp(-(r / 430.0) ** 2) - (1 if z > 0 else -0.4) * 26 * (r / 900) ** 2


def reach(k):
    """Where its edge is."""
    return min(930.0, math.sqrt(1110.0 ** 2 - (abs(BEDS[k][0]) + 40) ** 2))


def beds(w):
    """Sewn down in squares, and squashed."""
    for k in range(len(BEDS)):
        far = reach(k)
        near = 0 if abs(BEDS[k][0]) > 200 else 30
        rows = int((far - near) / 84)
        for i in range(rows):
            r = near + (far - near) * (i + 0.5) / rows
            n = max(6, int(round(math.tau * r / 92)))
            for j in range(n):
                f = math.tau * (j + 0.5 * (i % 2)) / n
                o = _x * math.cos(f) + _y * math.sin(f)
                t = -_x * math.sin(f) + _y * math.cos(f)
                slope = (lie(k, r + 5) - lie(k, r - 5)) / 10
                if i % 3 == 2 and j % 2 == 0 or (i * 5 + j * 3 + k) % 13 == 0:    # threadbare
                    continue
                w.part = "mattress"
                w.plate(o * r + AXIS * lie(k, r), W.unit(AXIS - o * slope), t, ((far - near) / rows * 0.93 * math.hypot(1, slope), 15, math.tau * r / n * 0.93), W.BLUE)
        n = 60
        a_, b_ = (RUBY, JADE) if k % 2 else (JADE, GOLD)
        for j in range(n):                                      # the striped edge, which is all that shows by day
            f = math.tau * (j + 0.5) / n
            o = _x * math.cos(f) + _y * math.sin(f)
            for row in (-1, 1):
                w.part = "ticking"
                w.plate(o * (far + 14) + AXIS * (lie(k, far) + row * 27), o, AXIS, (math.tau * far / n * 0.92, 15, 50), a_ if (j // 2) % 2 else b_)
        for row in (-1, 1):
            w.part = "piping"
            w.rod([(_x * math.cos(f) + _y * math.sin(f)) * (far + 20) + AXIS * (lie(k, far) + row * 60) for f in np.linspace(0, math.tau, 49)[:-1]], 15, 15, 110, RUBY if a_ != RUBY else GOLD, normal=AXIS, fill=0.95, closed=True)


def spring(w, foot, top, r, tone, turns=5):
    """It pushes back."""
    foot, top = np.asarray(foot, float), np.asarray(top, float)
    ax = W.unit(top - foot)
    a_, b_ = W.tangent_pair(ax)
    n = turns * 9
    pts = []
    for k in range(n + 1):
        g = math.tau * turns * k / n
        waist = 0.72 + 0.28 * math.cos(math.tau * k / n)
        pts.append(foot + (top - foot) * k / n + (a_ * math.cos(g) + b_ * math.sin(g)) * r * waist)
    for p, q in zip(pts, pts[1:]):
        go = W.unit(q - p)
        c = (p + q) / 2
        out = c - foot - ax * float((c - foot) @ ax)
        w.plate(c, W.unit(out - go * float(out @ go)), go, (15, 13, np.linalg.norm(q - p) * 0.95), tone)


def springs(w):
    w.part = "spring"
    gaps = [(0, 1), (1, 2), (3, 4), (0, 3)]
    for g, (lo, hi) in enumerate(gaps):
        for ring_, count in ((610, 9), (800, 12)) if g != 3 else ((590, 9), (790, 11)):
            if ring_ > min(reach(lo), reach(hi)) - 60:
                continue
            for j in range(count):
                f = math.tau * (j + 0.5 * (g % 2) + 0.3 * (ring_ > 700)) / count
                if (j * 7 + g * 3) % 5 == 0:
                    continue
                o = _x * math.cos(f) + _y * math.sin(f)
                a_, b_ = lie(lo, ring_), lie(hi, ring_)
                s = 1 if b_ > a_ else -1
                bent = (-_x * math.sin(f) + _y * math.cos(f)) * 40 * math.sin(j * 2.1 + g)
                spring(w, o * ring_ + AXIS * (a_ + 24 * s), o * ring_ + bent + AXIS * (b_ - 24 * s), 46, JADE if (j + g) % 3 else GOLD, 4 if g != 3 else 5)


def princess(w):
    """One hundred and sixty thousand and four."""
    base = lie(2, 120)
    p, f, u, s = loose(AXIS * (base + 30) + _x * -40, AXIS, _x)
    w1 = Big(w, p(0, 0), 1.5)
    w.part = "pillow"
    for x in range(-1, 2):
        for z in range(-2, 3):
            w1.plate(p(-210 + 52 * x, 20 + -12 * x, 58 * z), W.unit(u + f * 0.3), s, (49, 34, 55), JADE)
    w.part = "princess"
    h = p(-196, 92)
    ball_of(w1, h, 62, u, GOLD, 26, 12)
    for e in (-1, 1):                                           # wide open
        n = W.unit(u + s * e * 0.42 + f * 0.30)
        w1.ring(h + n * 65, n, 21, 14, 13, 12, RUBY, fill=0.95)
        w1.ring(h + n * 67, n, 6, 13, 12, 5, JADE, fill=0.95)
        limb(w1, [p(-120, 36, e * 74), p(-50, 74, e * 96), p(6, 78, e * 70)], 17, GOLD, 28)
        w1.rod([h + s * e * 50 - f * 20, h + s * e * 104 - f * 10 - u * 40, h + s * e * 116 + f * 60 - u * 56, h + s * e * 108 + f * 130 - u * 50], 30, 24, 32, RUBY, normal=u, fill=0.94)
    w1.rod([h + W.unit(u * 0.72 + f * 0.75 + s * z) * 64 for z in (-0.3, 0.0, 0.3)], 11, 10, 20, RUBY, normal=u, fill=0.95)
    w.part = "crown"                                            # she brought it with her
    c = h - f * 50 + u * 14
    ax = W.unit(-f * 0.8 + u * 0.5)
    a_, b_ = W.tangent_pair(ax)
    for j in range(15):
        g = math.tau * j / 15
        o = a_ * math.cos(g) + b_ * math.sin(g)
        w1.rod([c + o * 44, c + o * 50 + ax * (60 if j % 3 == 0 else 34)], 17, 10, 32, GOLD, normal=o, taper=lambda t: 1 - 0.5 * t, fill=0.95)
    w.part = "blanket"
    for x in range(9):
        for z in range(-4, 5):
            y = 58 * math.exp(-(z / 2.1) ** 2) + 10 * math.sin(x * 1.1 + z)
            q = p(-60 + 50 * x, 0, 52 * z)
            r = np.linalg.norm(q - AXIS * float(q @ AXIS))
            q = q + AXIS * (lie(2, r) + 40 + y - float(q @ AXIS))
            m = W.unit(u + s * 58 * z / 2.2 * math.exp(-(z / 2.1) ** 2) / 52)
            w1.plate(q, m, f, (49, 13, 47), RUBY if (x + z) % 2 else JADE)
    w.part = "candle"
    q = _y * 470 + _x * -330
    q = q + AXIS * (lie(2, 574) + 24)
    turned(w, q, u, [(0, 62), (12, 62), (16, 24), (120, 22)], lambda t, g: GOLD if t < 0.45 else JADE, course=24, pane=21, thick=11)
    turned(w, q + u * 126, u, [(0, 6), (24, 24), (50, 17), (92, 4)], lambda t, g: GOLD, course=22, pane=14, thick=10)


def cat(w):
    """She knows exactly what is under there."""
    d = _x * 220 + _y * -590
    p, f, u, s = loose(d + AXIS * (lie(2, 630) + 20), AXIS, _y * 0.6 - _x * 0.8)
    w = Big(w, p(0, 0), 1.25)
    w.part = "cat"
    turned(w, p(0, 0), u, [(0, 62), (60, 58), (124, 34), (140, 22)], lambda t, q: RUBY, course=27, pane=27, thick=11)
    h = p(14, 172)
    ball_of(w, h, 42, u, RUBY, 21, 11)
    for e in (-1, 1):
        w.rod([h + u * 28 + s * e * 24, h + u * 78 + s * e * 36], 32, 12, 26, RUBY, normal=f, taper=lambda t: 1 - 0.75 * t, fill=0.95)
        n = W.unit(f + s * e * 0.42)
        w.ring(h + n * 44, n, 10, 10, 10, 8, GOLD, fill=0.95)
        limb(w, [p(46, 70, e * 22), p(60, 10, e * 22)], 12, RUBY, 24)
    limb(w, [p(-50, 16), p(-90, 12, 40), p(-60, 14, 96), p(10, 16, 104)], 12, RUBY, 24)


def frame(w):
    """The bed. It was made for one mattress."""
    w.part = "bed"
    for k in range(4):
        f = math.pi / 4 + math.pi / 2 * k
        o = _x * math.cos(f) + _y * math.sin(f)
        for i in range(13):
            z = -800 + 60 * i
            if z >= -470:
                break
            w.ring(o * 770 + AXIS * z, AXIS, 34 + 13 * math.sin(i * 1.3) ** 2, 56, 15, 10, GOLD if i % 6 == 0 else RUBY, fill=0.95)
        ball_of(w, o * 770 + AXIS * -838, 46, AXIS, GOLD, 24, 12, skip=lambda q: float(q @ AXIS) > 0.6)
    for k in range(4):
        f0, f1 = math.pi / 4 + math.pi / 2 * k, math.pi / 4 + math.pi / 2 * (k + 1)
        a_, b_ = (_x * math.cos(f0) + _y * math.sin(f0)) * 770, (_x * math.cos(f1) + _y * math.sin(f1)) * 770
        w.rod([a_ + (b_ - a_) * t + AXIS * -505 for t in np.linspace(0.05, 0.95, 13)], 60, 32, 80, RUBY, normal=a_ + b_, fill=0.93)
    for k in range(-5, 6):
        w.rod([_x * x + _y * k * 92 + AXIS * -470 for x in np.linspace(-520, 520, 13)], 40, 15, 84, JADE, normal=AXIS, fill=0.92)


def under(w):
    """What is under the bed: slippers, and somebody's list."""
    for e in (-1, 1):
        p, f, u, s = loose(_x * 120 + _y * (e * 90 - 60) + AXIS * -790, AXIS, _x + _y * 0.2 * e)
        w.part = "slipper"
        for k in range(6):
            w.ring(p(-30 + 32 * k, 26), f, 52 - 5 * k * (k > 3), 29, 13, 12, RUBY, fill=0.95)
        ball_of(w, p(160, 60), 26, u, JADE, 17, 11)
    p, f, u, s = loose(_x * -330 + _y * 160 + AXIS * -780, AXIS + _x * 0.3, _x)
    w.part = "list"
    for x in range(-2, 3):
        for z in range(-3, 4):
            w.plate(p(x * 44, 12 * math.sin(x + z), z * 44), u, f, (41, 11, 41), GOLD if abs(x) < 2 and abs(z) < 3 and z % 2 == 0 else JADE)


def feathers(w):
    w.part = "feather"
    for i in range(16):
        f = 2.39996 * i
        z = -330 + 660 * ((i * 0.61803) % 1)
        o = _x * math.cos(f) + _y * math.sin(f)
        c = o * (680 + 30 * (i % 5)) + AXIS * z
        g = W.unit(-_x * math.sin(f + i) + _y * math.cos(f + i) + AXIS * 0.6 * math.sin(i))
        n = W.unit(np.cross(g, o))
        v = np.cross(n, g)
        w.rod([c - g * 70, c, c + g * 80], 9, 9, 36, GOLD, normal=n, fill=0.95)
        for k in range(5):
            for e in (-1, 1):
                q = c + g * (-34 + 26 * k)
                w.rod([q + v * e * 8, q + v * e * (46 - 5 * k) + g * 26], 20, 8, 30, W.BLUE if i % 2 else JADE, normal=n, taper=lambda t: 1 - 0.5 * t, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    princess(w)
    cat(w)
    under(w)
    feathers(w)
    springs(w)
    beds(w)
    frame(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # they hang from the undersides
        f = 2.39996 * i
        k = i % 3
        r = 620 + 22 * (i % 9)
        w.sow((_x * math.cos(f) + _y * math.sin(f)) * r + AXIS * (lie(k, r) - 14), -AXIS, W.WATER)
    Q.first(w, "princess", "crown", "cat", "candle", "spring", "slipper", "feather")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(_x * 870 + _y * -330 + AXIS * 300, _x * -200 + AXIS * 200, AXIS, 104),
    "princess": eye(_x * 170 + _y * -210 + AXIS * 1110, _x * -250 + AXIS * 880, AXIS, 92),
    "pea": eye(at(0.0, 3.9) * 880, AXIS * 0.0, AXIS, 96),
    "springs": eye(at(0.0, 2.4) * 690, at(0.0, 3.4) * 700, AXIS, 96),
    "between": eye(at(0.0, 0.4) * 700 + AXIS * 290, at(0.0, 1.6) * 700 + AXIS * 330, AXIS, 100),
    "under": eye(at(0.0, 4.4) * 640 + AXIS * -700, AXIS * -760 + _y * 100, AXIS, 96),
    "cat": eye(_x * -330 + _y * -560 + AXIS * 900, _x * 220 + _y * -590 + AXIS * 800, AXIS, 88),
}
PARTS = {"nucleus": "Pomegranate", "cytoplasm": ("Feather", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Monitor", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Ladybird", "element": "Mass", "count": 2},
]
HIVES = []
