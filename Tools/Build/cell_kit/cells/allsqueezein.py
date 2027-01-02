"""A photo booth with too many in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "allsqueezein"
SEED = 883
NAME = "Everybody Squeeze In"
DESCRIPTION = "The inside of a photo booth, with the curtain nearly shut. It says one person only, on a small sign that somebody is sitting on. The core is the birthday, in a paper hat, with its tongue out. The giraffe has had to come in twice. The crocodile was told not to smile and is not very good at it, and the penguin at the front cannot see over the stool. There is a strip of four on the wall from the people before. In the last one there is nobody there, only the curtain."
ORIGIN = {
    "maker": "built for one, and put outside a railway station to see",
    "today": "a cell holds whatever comes in; so does this, but not comfortably",
    "needs": "a core with a face, a pleated wall, and a lens looking at everybody",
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


LO, HI = -520.0, 620.0
LENS = 0.0                                                      # everybody is looking this way
STRIP = 1.02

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
    return 1010.0


def birthday(d):
    """Tongue out."""
    f = W.unit(round_(LENS)[0])
    s = W.unit(np.cross(AXIS, f))
    x, y, z = float(d @ s), float(d @ AXIS), float(d @ f)
    if z < 0.25:
        return None
    for e in (-1, 1):
        a_ = angle(d, W.unit(f + s * e * 0.38 + AXIS * 0.28))
        if a_ < 0.095:
            return RUBY
        if a_ < 0.21:
            return JADE
    if abs(x) < 0.46 and abs(y + 0.20 - 0.35 * x * x) < 0.055:
        return RUBY
    for e in (-1, 1):
        if angle(d, W.unit(f + s * e * 0.72 - AXIS * 0.06)) < 0.10:
            return GOLD
    return None


def hat(w):
    """Paper, with elastic."""
    f, t = round_(LENS)
    ax = W.unit(AXIS + t * 0.16)
    w.part = "hat"
    for k in range(9):
        r = 232 - 25 * k
        n = max(5, int(math.tau * r / 62))
        w.ring(ax * (432 + 48 * k), ax, r, 44, 13, n, GOLD if k % 3 == 0 else RUBY if k % 3 == 1 else JADE, fill=0.94)
    for k in range(10):
        g = math.tau * k / 10
        e = f * math.cos(g) + t * math.sin(g)
        w.rod([ax * 866, ax * 905 + e * 74], 16, 13, 42, GOLD, normal=t, fill=0.95)
    w.part = "tongue"
    for k in range(5):
        q = f * (470 + 30 * k - 2 * k * k) - AXIS * (122 + 5 * k + 9 * k * k)
        n = W.unit(AXIS + f * (0.12 + 0.26 * k))
        for e in (-1, 1):
            w.plate(q + t * e * (40 - 2 * k), n, t, (38, 22, 74 - 5 * k), RUBY)


def curtain(w):
    """Behind everybody. It stops short, and there are feet."""
    w.part = "curtain"
    n = 60
    for j in range(n):
        g = 1.72 + (math.tau - 3.44) * (j + 0.5) / n
        o, t = round_(g)
        fold = 38 * math.sin(j * math.pi / 2 + 0.785)
        if 40 <= j <= 43:
            continue                                            # not quite shut
        for k in range(9):
            z = 540 - 86 * k
            w.plate(o * (985 + fold) + AXIS * z, W.unit(o - t * math.cos(j * math.pi / 2 + 0.785) * 0.35), AXIS, (43, 12, 81), GOLD if j % 6 == 0 else W.BLUE)
    w.part = "pole"
    pts = [round_(g)[0] * 985 + AXIS * 610 for g in np.linspace(1.68, math.tau - 1.68, 40)]
    w.rod(pts, 22, 22, 88, JADE, normal=AXIS, fill=0.93)
    w.part = "feet"
    for g in (2.1, 2.45, 3.35, 3.7):                            # the queue
        o, t = round_(g)
        for e in (-1, 1):
            q = o * 1040 + t * e * 34 + AXIS * -440
            w.rod([q + AXIS * 190, q], 30, 28, 47, JADE if g < 3 else GOLD, normal=o, fill=0.95)
            w.rod([q - AXIS * 26 + o * 16, q - AXIS * 26 - o * 58], 40, 26, 37, RUBY, normal=AXIS, fill=0.95)


def machine(w):
    """The machine's own wall."""
    zs = np.linspace(-520, 610, 18)
    for k in range(17):
        z = (zs[k] + zs[k + 1]) / 2
        n = 34
        for j in range(n):
            g = LENS - 1.60 + 3.20 * (j + 0.5) / n
            o, t = round_(g)
            if math.hypot((g - LENS) * 1000, z - 40) < 212:
                continue
            w.part = "panel"
            w.plate(o * 1010 + AXIS * z, o, t, (63, 14, 3.2 * 1010 / n * 0.93), W.BLUE)
    o, t = round_(LENS)
    c = o * 985 + AXIS * 40
    w.part = "lens"
    w.ring(c - o * 24, o, 196, 60, 34, 24, JADE, fill=0.95)
    w.ring(c - o * 6, o, 146, 60, 28, 18, GOLD, fill=0.95)
    w.ring(c + o * 14, o, 98, 50, 26, 14, RUBY, fill=0.95)
    w.part = "lamp"
    for e in (-1, 1):
        o, t = round_(LENS + e * 0.36)
        for k in range(6):
            w.plate(o * 975 + AXIS * (-240 + 104 * k), o, AXIS, (92, 26, 98), GOLD)
    w.part = "slot"
    o, t = round_(LENS)
    for y, tone in ((-300, RUBY), (-350, JADE), (-400, GOLD)):
        w.ring(o * 985 + t * -120 + AXIS * y, o, 17, 20, 13, 9, tone, fill=0.95)
    w.rod([o * 982 + t * 40 + AXIS * -350, o * 982 + t * 180 + AXIS * -350], 40, 20, 46, JADE, normal=o, fill=0.95)


FACES = (("..........", "..JJJJJJ..", ".JJJJJJJJ.", ".JJRJJRJJ.", ".JJJJJJJJ.", ".JRJJJJRJ.", ".JJRRRRJJ.", "..JJJJJJ.."),
         ("....GG....", "...GGGG...", "..JJJJJJ..", ".JJRJJRJJ.", ".JJJJJJJJ.", ".JJRRRRJJ.", ".JJJRRJJJ.", "...JRRJ..."),
         ("G........G", "GG......GG", "GGGJJJJGGG", "GRGJRRJGRG", "GGGJJJJGGG", ".GRJJJJRG.", "..GGRRGG..", "..JJJJJJ.."),
         ("G.G.G.G.G.", "G.G.G.G.G.", "G.G.G.G.G.", "G.G.G.G.G.", "G.G.G.G.G.", "G.G.G.G.G.", "..........", ".........."))


def strip(w):
    """From the people before."""
    o, t = round_(STRIP)
    c = o * 945 + AXIS * 30
    tone = {"J": JADE, "R": RUBY, "G": GOLD}
    size = 29.0
    w.part = "strip"
    for k, pic in enumerate(FACES):
        top = 505 - 268 * k
        for y, row in enumerate(pic):
            for x, ch in enumerate(row):
                w.plate(c + t * (x - 4.5) * size + AXIS * (top - 30 - y * size), o, AXIS, (size * 0.92, 15, size * 0.92), tone.get(ch, W.BLUE))


def giraffe(w):
    """In twice."""
    o, t = round_(LENS + 2.25)
    w.part = "neck"
    pts = [round_(LENS + 3.6)[0] * 900 + AXIS * -470, round_(LENS + 3.35)[0] * 860 + AXIS * -120, round_(LENS + 2.95)[0] * 830 + AXIS * 170, round_(LENS + 2.45)[0] * 800 + AXIS * 380, round_(LENS + 1.95)[0] * 770 + AXIS * 400, round_(LENS + 1.62)[0] * 740 + AXIS * 270]
    path = [np.array([np.interp(q, range(6), [p[i] for p in pts]) for i in range(3)]) for q in np.linspace(0, 5, 27)]
    for _ in range(3):
        path = [path[0]] + [(path[i - 1] + path[i] * 2 + path[i + 1]) / 4 for i in range(1, len(path) - 1)] + [path[-1]]
    for i in range(len(path) - 1):
        q = (path[i] + path[i + 1]) / 2
        d = W.unit(path[i + 1] - path[i])
        w.ring(q, d, 82 - 0.9 * i, np.linalg.norm(path[i + 1] - path[i]) * 0.9, 13, 10, RUBY if i % 4 == 1 else GOLD, fill=0.92)
    h = path[-1]
    f = W.unit(round_(LENS)[0] * 1000 + AXIS * 40 - h)
    u = W.unit(AXIS - f * float(AXIS @ f))
    s = np.cross(u, f)
    k = 1.75
    w = Big(w, h, k)
    head_(w, h, f, u, s, 54, GOLD, JADE)
    w.part = "snout"
    turned(w, h + f * 40 - u * 12, W.unit(f - u * 0.25), [(0, 40), (50, 36), (74, 24)], lambda x, q: JADE, course=20, pane=24, thick=11)
    w.part = "horn"
    for e in (-1, 1):
        w.rod([h + u * 50 + s * e * 24, h + u * 108 + s * e * 30], 13, 13, 29, RUBY, normal=f, fill=0.95)
        w.ring(h + u * 122 + s * e * 32, u, 9, 20, 10, 6, JADE, fill=0.95)
        w.rod([h + u * 28 + s * e * 56, h + u * 44 + s * e * 118], 32, 13, 32, GOLD, normal=f, taper=lambda x: 1 - 0.6 * x, fill=0.95)


def croc(w):
    """Not smiling."""
    o, t = round_(LENS - 1.62)
    h = o * 760 + AXIS * -190
    f = W.unit(round_(LENS)[0] * 1000 - h + AXIS * 60)
    u = W.unit(AXIS - f * float(AXIS @ f))
    s = np.cross(u, f)
    w = Big(w, h, 1.9)
    w.part = "croc"
    turned(w, h - u * 165 - f * 26, u, [(0, 74), (80, 62), (140, 48)], lambda x, q: JADE, course=28, pane=30, thick=12)
    ball_of(w, h, 50, u, JADE, 24, 11)
    for k in range(6):                                          # jaws, two rows
        a_ = 52 + 30 * k
        wide = 78 - 7 * k
        w.plate(h + f * a_ + u * (13 + 1.0 * k), u, s, (27, 17, wide), JADE)
        w.plate(h + f * a_ - u * (31 + 0.6 * k), u, s, (27, 15, wide - 6), JADE)
    w.part = "teeth"
    for k in range(6):
        for e in (-1, 1):
            a_ = 50 + 30 * k
            q = h + f * a_ + s * e * (34 - 3.5 * k) - u * 9
            w.rod([q + u * 10, q - u * 10], 13, 11, 19, GOLD, normal=s, taper=lambda x: 1 - 0.4 * x, fill=0.95)
    w.part = "eye"
    for e in (-1, 1):
        q = h + u * 54 + s * e * 27 + f * 14
        w.ring(q, W.unit(f + u * 0.2), 15, 24, 12, 9, GOLD, fill=0.95)
        w.plate(q + f * 14, f, u, (13, 12, 13), RUBY)
    w.part = "bow"
    for e in (-1, 1):
        w.plate(h - u * 62 + f * 48 + s * e * 28, f, u, (36, 14, 34), RUBY)


def penguin(w):
    """Cannot see over the stool."""
    o, t = round_(LENS + 0.62)
    c = o * 700 + AXIS * -545
    f = W.unit(round_(LENS)[0] * 1000 - o * 700)
    p, f, u, s = loose(c, AXIS, f)
    w = Big(w, c, 1.8)
    w.part = "penguin"
    turned(w, p(0, 0), u, [(0, 48), (50, 56), (108, 34)], lambda x, q: RUBY, course=26, pane=28, thick=12)
    head_(w, p(4, 142), f, u, s, 36, RUBY, JADE)
    w.part = "beak"
    w.rod([p(48, 138), p(82, 134)], 22, 17, 33, GOLD, normal=u, taper=lambda x: 1 - 0.55 * x, fill=0.95)
    for y in range(3):
        for e in (-1, 1):
            w.plate(p(64 - abs(y - 1) * 4, 26 + 29 * y, e * 14), f, u, (27, 12, 27), JADE)
    for e in (-1, 1):
        w.rod([p(4, 96, e * 52), p(10, 120, e * 96), p(12, 156, e * 118)], 26, 11, 28, RUBY, normal=f, fill=0.95)
        w.rod([p(20, -8, e * 22), p(64, -8, e * 28)], 30, 12, 42, GOLD, normal=u, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    croc(w)
    penguin(w)
    giraffe(w)
    hat(w)
    strip(w)
    curtain(w)
    machine(w)
    w.part = "boards"
    for i in range(9):
        r = 470 + 64 * i
        n = int(round(math.tau * r / 150))
        for j in range(n):
            o, t = round_(math.tau * (j + 0.5 * (i % 2)) / n)
            w.plate(o * r + AXIS * (-580 if r < 1000 else -520), AXIS, t, (59, 13, math.tau * r / n * 0.94), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR + (6 if birthday(d) else -8)), d, W.unit(np.cross(AXIS, d)), (60, 20 if birthday(d) else 8, math.tau * math.cos(la) * FLOOR / n * 0.93), birthday(d) or W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "teeth", "eye", "bow", "beak", "horn", "snout", "head", "croc", "penguin", "tongue", "neck", "hat", "lens", "slot", "lamp", "strip", "feet", "pole")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.0, LENS + 0.05) * 930 + AXIS * 110, AXIS * 70, AXIS, 108),
    "giraffe": eye(at(0.0, LENS + 0.95) * 690 + AXIS * 260, at(0.0, LENS + 1.75) * 760 + AXIS * 290, AXIS, 98),
    "croc": eye(at(0.0, LENS - 0.72) * 740 + AXIS * -60, at(0.0, LENS - 1.55) * 740 + AXIS * -190, AXIS, 98),
    "penguin": eye(at(0.0, LENS + 0.12) * 700 + AXIS * -230, at(0.0, LENS + 0.66) * 700 + AXIS * -360, AXIS, 98),
    "lens": eye(at(0.0, LENS - 0.70) * 690 + AXIS * 180, at(0.0, LENS + 0.10) * 980 + AXIS * 20, AXIS, 100),
    "strip": eye(at(0.0, STRIP) * 480 + AXIS * 60, at(0.0, STRIP) * 945 + AXIS * -10, AXIS, 100),
    "curtain": eye(at(0.0, LENS + 2.2) * 620 + AXIS * -120, at(0.0, LENS + 3.0) * 900 + AXIS * -130, AXIS, 104),
}
PARTS = {"nucleus": "Iris", "cytoplasm": ("Petal", "clumps"), "sky": "Halfwayisfar"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "StickInsect", "element": "Time", "count": 2},
    {"species": "Penguin", "element": "Charge", "count": 3},
    {"species": "Waxwing", "element": "Space", "count": 4},
    {"species": "Ladybird", "element": "Mass", "count": 2},
]
HIVES = []
