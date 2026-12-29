"""A dustbin, at ten to six in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "binday"
SEED = 877
NAME = "Thursdays"
DESCRIPTION = "The inside of a dustbin, at ten to six on collection day. The lid has been moved, by an expert. There is a fox looking in at one side and a badger at the other, and they are both being very civil about it. There is most of a fish, a boot, a tin with the lid still on by its hinge, a lamp that only needed a plug, and a ball of rubber bands that took somebody eleven years. You can hear the lorry."
ORIGIN = {
    "maker": "pressed out of one sheet, and hit by a car, and pressed out again",
    "today": "nothing in a cell is ever thrown away; here is where it would have gone",
    "needs": "a core wound out of bands, ribs in the wall, and two faces at the rim",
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


LO, HI = -640.0, 330.0
FOX, BADGER = 0.45, 0.45 + 2.35

def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def side(z):
    return 800.0 + 0.10 * (z + 640)


def glass(z):
    return side(z) - 20


def bin_(w):
    for k in range(14):
        z = -640 + 70 * (k + 0.5)
        n = 60
        for j in range(n):
            g = math.tau * (j + 0.5) / n
            o, t = round_(g)
            rib = (j // 2) % 3 == 0
            band = k in (4, 9)
            dent = 70 * math.exp(-((around(g, 4.4) / 0.35) ** 2 + ((z + 180) / 190) ** 2)) if True else 0
            r = side(z) + (26 if rib else 0) - dent
            if (j // 2) % 6 == 1 and k in (6, 7):
                continue                                        # rust
            w.part = "band" if band else "tin"
            w.plate(o * r + AXIS * z, o, AXIS, (math.tau * r / n * 0.92, 22 if band else 14, 65), JADE if k == 9 else W.BLUE)
    w.part = "rim"
    for j in range(48):
        o, t = round_(math.tau * j / 48)
        w.plate(o * 912 + AXIS * 352, W.unit(o + AXIS), t, (46, 36, math.tau * 912 / 48 * 0.94), JADE)
    w.part = "bottom"
    for i in range(6):
        r = 120 + 118 * i
        n = max(5, int(round(math.tau * r / 128)))
        for j in range(n):
            o, t = round_(math.tau * (j + 0.5 * (i % 2)) / n)
            w.plate(o * r + AXIS * -660, AXIS, t, (110, 13, math.tau * r / n * 0.93), W.BLUE)


def lid(w):
    """Moved, by an expert."""
    o, t = round_(FOX + 2.35 / 2 + math.pi)
    n = W.unit(AXIS * 0.50 - o * 0.86)
    e1 = W.unit(np.cross(n, t))
    c = o * 760 + AXIS * 560
    w.part = "lid"
    for i in range(5):
        r = 80 + 92 * i
        m = max(6, int(round(math.tau * r / 104)))
        for j in range(m):
            g = math.tau * (j + 0.5 * (i % 2)) / m
            e = t * math.cos(g) + e1 * math.sin(g)
            q = c + e * r + n * (34 - 9 * i)
            if np.linalg.norm(q) > 1150:
                continue
            w.plate(q, n, np.cross(n, e), (86, 14, math.tau * r / m * 0.93), W.BLUE if i != 4 else JADE)
    w.part = "handle"
    w.rod([c + t * -80 + n * 44, c + t * -70 + n * 96, c + t * 70 + n * 96, c + t * 80 + n * 44], 26, 22, 46, GOLD, normal=e1, fill=0.94)


BANDS = [(W.fibonacci(19)[i], (RUBY, JADE, GOLD, None, None)[i % 5], 0.050 + 0.020 * (i % 3)) for i in range(15)]


def wound(d):
    """It took somebody eleven years."""
    for n, tone, wide in BANDS:
        if tone and abs(float(d @ n)) < wide:
            return tone
    return None


def face(cell, g, coat, mask, k, snout):
    o, t = round_(g)
    c = o * 830 + AXIS * 290
    p, f, u, s = loose(c, AXIS, -o)
    w = Big(cell, c, k)
    w.part = "beast"
    h = p(-6, 74)
    ball_of(w, h, 58, u, coat, 25, 12)
    turned(w, h + f * 30 - u * 14, W.unit(f - u * 0.18), [(0, 38), (snout * 0.6, 26), (snout, 13)], lambda x, q: mask, course=20, pane=22, thick=12)
    go = W.unit(f - u * 0.18)
    w.part = "nose"
    for k_, wide in ((0, 21), (1, 14)):                         # a solid one
        w.plate(h + go * (snout + 40 + 13 * k_) - u * 12, go, u, (wide, 11, wide * 0.8), RUBY if coat != RUBY else GOLD)
    for e in (-1, 1):
        n = W.unit(f * 0.86 + s * e * 0.52 + u * 0.34)
        w.part = "eye"
        w.ring(h + n * 76, n, 14, 13, 11, 9, GOLD if coat != GOLD else JADE, fill=0.95)
        w.ring(h + n * 80, n, 5, 13, 10, 4, RUBY if coat != RUBY else JADE, fill=0.95)
        w.part = "paw"
        q = p(12, 34, e * 92)
        ball_of(w, q, 21, u, mask, 14, 10)
        for m in range(3):
            w.rod([q + f * 14 + s * 13 * (m - 1), q + f * 34 + s * 14 * (m - 1) - u * 16], 11, 12, 21, mask, normal=u, fill=0.95)
        w.part = "beast"
    return w, p, f, u, s, h


def fox(cell):
    w, p, f, u, s, h = face(cell, FOX, GOLD, JADE, 2.3, 74)
    w.part = "ear"
    for e in (-1, 1):
        for k_ in range(4):                                     # four slabs, narrowing
            w.plate(h + u * (74 + 21 * k_) + s * e * (44 + 5 * k_), f, u, (46 - 11 * k_, 17, 19), GOLD if k_ < 3 else RUBY)
    w.part = "cheek"
    for e in (-1, 1):
        for k in range(3):
            w.rod([h + s * e * 58 - u * (2 + 17 * k) + f * 24, h + s * e * (106 - 13 * k) - u * (24 + 24 * k) + f * 14], 21, 13, 24, JADE, normal=f, taper=lambda x: 1 - 0.7 * x, fill=0.95)
    w.part = "brush"
    pts = [p(-10, 34, 96), p(-14, 66, 150), p(-6, 112, 172), p(-4, 158, 160)]
    for q in range(5):
        a_ = math.tau * q / 5
        off = [(s * math.cos(a_) + f * math.sin(a_)) * r for r in (12, 26, 24, 5)]
        w.rod([a + b for a, b in zip(pts, off)], 25, 14, 34, GOLD, normal=off[1] / 34, fill=0.94)


def badger(cell):
    w, p, f, u, s, h = face(cell, BADGER, RUBY, JADE, 2.4, 58)
    w.part = "stripe"
    for e in (-1, 0, 1):
        w.rod([h + W.unit(f * math.cos(a_) + u * math.sin(a_) + s * e * 0.55) * 74 for a_ in (0.35, 0.8, 1.25, 1.7)], 25, 12, 28, JADE if e else W.BLUE, normal=u, fill=0.95)
    w.part = "ear"
    for e in (-1, 1):
        w.ring(h + u * 58 + s * e * 56, W.unit(f + s * e * 0.4), 19, 13, 17, 8, GOLD, fill=0.95)


def fish(w):
    """Most of one."""
    o, t = round_(1.55)
    c = o * 640 + AXIS * -390
    go = W.unit(t * 0.92 + AXIS * 0.30)
    up = W.unit(AXIS - go * float(AXIS @ go))
    w.part = "fish"
    w.rod([c + go * x for x in np.linspace(-190, 230, 13)], 21, 21, 34, JADE, normal=up, fill=0.94)
    for k in range(8):
        l = 118 * math.sin(math.pi * (k + 1.6) / 10.2)
        a_ = c + go * (-150 + 46 * k)
        for e in (-1, 1):
            w.rod([a_ + up * e * 15, a_ + up * e * l - go * 34], 14, 13, 40, JADE, normal=o, fill=0.94)
    for e in (-1, 1):
        w.rod([c - go * 190, c - go * 290 + up * e * 96], 40, 14, 36, RUBY, normal=o, fill=0.95)
    h = c + go * 296
    ball_of(w, h, 72, up, RUBY, 27, 12, tall=0.95)
    for e in (-1, 1):
        n = W.unit(o * e + go * 0.3 + up * 0.25)
        for a_ in (0.0, 0.785):                                 # crossed
            q, r_ = W.tangent_pair(n)
            v = q * math.cos(a_) + r_ * math.sin(a_)
            v2 = np.cross(n, v)
            if a_ == 0.0:
                w.rod([h + n * 88 - v * 26, h + n * 88 + v * 26], 11, 11, 25, GOLD, normal=n, fill=0.95)
            else:
                w.rod([h + n * 101 - v2 * 26, h + n * 101 + v2 * 26], 11, 11, 25, GOLD, normal=n, fill=0.95)


def boot(w):
    """One."""
    o, t = round_(5.2)
    c = o * 610 + AXIS * -520
    p, f, u, s = loose(c, W.unit(AXIS + t * 0.35), W.unit(t * -1.0 - o * 0.2))
    w = Big(w, c, 1.5)
    w.part = "boot"
    turned(w, p(-30, 10), u, [(0, 52), (80, 46), (170, 54)], lambda x, q: GOLD, course=30, pane=30, thick=13)
    for a_ in range(9):
        g = math.pi * a_ / 8
        off = s * math.cos(g) * 50 + u * math.sin(g) * 58
        w.rod([p(10, 6) + off, p(74, 0) + off * 0.86, p(124, -4) + off * 0.45], 26, 13, 36, GOLD, normal=W.unit(off + u * 3), fill=0.94)
    w.part = "sole"
    for k in range(6):
        w.plate(p(-66 + 40 * k, -18), u, s, (36, 19, 106 - 5 * abs(k - 2)), RUBY)
    w.part = "lace"
    for k in range(4):
        w.rod([p(28, 70 + 25 * k, -24), p(34, 80 + 25 * k, 24)], 10, 10, 22, JADE, normal=f, fill=0.95)


def tin(w):
    """With the lid still on, by its hinge."""
    o, t = round_(3.95)
    c = o * 600 + AXIS * -590
    d = W.unit(AXIS * 0.75 + t * 0.5 - o * 0.35)
    w.part = "can"
    turned(w, c, d, [(0, 92), (210, 92)], lambda x, q: RUBY if 0.25 < x < 0.75 else JADE, course=35, pane=36, thick=13)
    q, r_ = W.tangent_pair(d)
    e = W.unit(q)
    n = W.unit(e + d * 0.35)
    m = np.cross(n, np.cross(d, e))
    k0 = c + d * 214 + e * 96
    for x in range(-2, 3):
        for y in range(5):
            if math.hypot(x, y - 2) < 2.5:
                w.plate(k0 + W.unit(d + e * 0.4) * (22 + 36 * y) + np.cross(d, e) * x * 36, W.unit(e - d * 0.4), d, (34, 11, 34), GOLD)


def lamp(w):
    """It only needed a plug."""
    o, t = round_(0.35)
    c = o * 620 + AXIS * -600
    d = W.unit(AXIS * 0.72 - t * 0.62)
    w.part = "lamp"
    turned(w, c, d, [(0, 76), (18, 60), (50, 22), (160, 18)], lambda x, q: RUBY, course=26, pane=24, thick=12)
    turned(w, c + d * 170, d, [(0, 132), (120, 66)], lambda x, q: GOLD if int(math.degrees(q + 7) / 30) % 2 else JADE, course=40, pane=42, thick=11)
    pts = [c + t * 70, c + t * 150 + o * 40 + AXIS * 10, c + t * 240 - o * 30 + AXIS * 30, c + t * 310 + o * 20 + AXIS * 20]
    w.rod(pts, 11, 11, 28, RUBY, normal=AXIS, fill=0.92)


def peel(w):
    """The usual."""
    o, t = round_(2.65)
    c = o * 640 + AXIS * -470
    w.part = "peel"
    for k in range(4):
        g = math.tau * k / 4 + 0.4
        e = o * math.cos(g) + t * math.sin(g)
        w.rod([c + AXIS * 80, c + AXIS * 60 + e * 50, c + e * 124 - AXIS * 10, c + e * 176 - AXIS * 100], 40, 14, 42, GOLD, normal=AXIS, taper=lambda x: 1.1 - 0.75 * x, fill=0.95)
    w.rod([c + AXIS * 80, c + AXIS * 150 + o * 20], 26, 26, 34, JADE, normal=o, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    fox(w)
    badger(w)
    fish(w)
    boot(w)
    tin(w)
    lamp(w)
    peel(w)
    lid(w)
    bin_(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR + (6 if wound(d) else -8)), d, W.unit(np.cross(AXIS, d)), (60, 20 if wound(d) else 8, math.tau * math.cos(la) * FLOOR / n * 0.93), wound(d) or W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "nose", "eye", "ear", "stripe", "cheek", "beast", "paw", "brush", "fish", "boot", "lace", "sole", "can", "lamp", "peel", "handle", "rim")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


MID = FOX + 2.35 / 2
SHOTS = {
    "whole": eye(at(0.0, MID + math.pi) * 430 + AXIS * 610, at(0.0, MID) * 420 + AXIS * 230, AXIS, 112),
    "fox": eye(at(0.0, FOX + 0.25) * 470 + AXIS * 480, at(0.0, FOX) * 830 + AXIS * 500, AXIS, 88),
    "badger": eye(at(0.0, BADGER - 0.25) * 470 + AXIS * 480, at(0.0, BADGER) * 830 + AXIS * 500, AXIS, 88),
    "fish": eye(at(0.0, 1.05) * 560 + AXIS * -260, at(0.0, 1.62) * 660 + AXIS * -375, AXIS, 98),
    "boot": eye(at(0.0, 4.55) * 640 + AXIS * -300, at(0.0, 5.2) * 620 + AXIS * -450, AXIS, 98),
    "down": eye(at(0.0, MID + math.pi) * 330 + AXIS * 900, AXIS * -200, W.unit(at(0.0, MID)), 104),
    "bottom": eye(at(0.0, 3.2) * 620 + AXIS * -540, at(0.0, 0.4) * 400 + AXIS * -420, AXIS, 104),
}
PARTS = {"nucleus": "Toolbox", "cytoplasm": ("Laundry", "even"), "sky": "Onetoplease"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Raccoon", "element": "Mass", "count": 4},
    {"species": "Fox", "element": "Time", "count": 4},
    {"species": "Gull", "element": "Charge", "count": 4},
    {"species": "Lemur", "element": "Space", "count": 3},
    {"species": "Horsefly", "element": "Mass", "count": 3},
]
HIVES = []
