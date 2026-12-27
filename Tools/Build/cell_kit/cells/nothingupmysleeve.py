"""The inside of a magician's hat, during the act."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "nothingupmysleeve"
SEED = 701
NAME = "Nothing Up My Sleeve"
DESCRIPTION = "The inside of a magician's hat, during the act. It is much bigger in here, which is the trick, and always was. There is an armchair and a standard lamp, and a rabbit who has read the evening paper and is not coming out. The glove is feeling about for some ears. It has already been given a dove, a watch that belongs to a man in the third row, and nine of clubs after nine of clubs after nine of clubs."
ORIGIN = {
    "maker": "blocked and brushed by a hatter who had been told that it only had to look empty",
    "today": "a cell is as big inside as it is outside, and everybody has got used to that",
    "needs": "a wall that is a way in, and somebody living in a cell who has seen the show before",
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


LO, HI = -640.0, 560.0


def glass(z):
    """A top hat, standing on its crown: in a little at the waist, and wide at the brim."""
    t = (z - LO) / (HI - LO)
    return 850 + 60 * (2 * t - 1) ** 2


def hat(w):
    """Silk, with the light running down it."""
    rows = 20
    for k in range(rows):
        z = LO + (HI - LO) * (k + 0.5) / rows
        r = glass(z)
        n = 60
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            shine = math.sin(3 * f) + 0.6 * math.sin(7 * f + 1)
            band = k in (rows - 5, rows - 4, rows - 3)
            if not band and shine < -0.35:
                continue
            o = _x * math.cos(f) + _y * math.sin(f)
            w.part = "band" if band else "silk"
            w.plate(o * r + AXIS * z, o, AXIS, (math.tau * r / n * 0.93, 14, (HI - LO) / rows * 0.92), RUBY if band else W.BLUE)
    w.part = "brim"
    for i in range(2):
        r = 905 + 78 * i
        n = 64
        for j in range(n):
            f = math.tau * (j + 0.5 * i) / n
            o = _x * math.cos(f) + _y * math.sin(f)
            up = HI + 18 + 26 * i * math.cos(2 * f)
            if math.hypot(r + 20, up) > 1140:
                continue
            w.plate(o * r + AXIS * up, AXIS, o, (math.tau * r / n * 0.93, 15, 72), W.BLUE if i == 0 else JADE)
    w.part = "crown"
    for r in range(6):
        q = 90 + 140 * r
        n = max(6, int(round(math.tau * q / 118)))
        for j in range(n):
            if (j + r) % 3 == 0:
                continue
            f = math.tau * (j + 0.5 * (r % 2)) / n
            o = _x * math.cos(f) + _y * math.sin(f)
            w.plate(o * q + AXIS * (LO - 26), AXIS, o, (math.tau * q / n * 0.93, 14, 130), W.BLUE)


def rabbit(w):
    """No."""
    d = at(0.62, 0.7)
    p, f, u, s = loose(d * (FLOOR + 6), d, np.cross(AXIS, d) + AXIS * 0.2)
    w = Big(w, p(0, 0), 1.35)
    w.part = "chair"                                            # it is a very good armchair
    for x in range(-1, 2):
        for z in range(-1, 2):
            w.plate(p(4 + 44 * x, 62, 44 * z), u, f, (41, 32, 41), RUBY)
        for y in range(5):
            w.plate(p(-74 - 4 * y, 66 + 42 * y, 46 * x), W.unit(f + u * 0.1), u, (43, 24, 39), RUBY)
    for e in (-1, 1):
        for x in range(3):
            w.plate(p(-44 + 44 * x, 40, e * 84), s, u, (41, 26, 76), RUBY)
            w.ring(p(-44 + 44 * x, 96, e * 84), f, 24, 41, 12, 9, GOLD, fill=0.95)
        for x in (-60, 60):
            w.rod([p(x, 22, e * 66), p(x, 2, e * 72)], 17, 17, 20, GOLD, normal=f, fill=0.95)
    w.part = "rabbit"
    turned(w, p(-22, 80), u, [(0, 48), (50, 44), (96, 24)], lambda t, q: JADE, course=25, pane=24, thick=11)
    h = p(-8, 214)
    ball_of(w, h, 42, u, JADE, 21, 11)
    ball_of(w, h + f * 40 - u * 12, 17, f, GOLD, 13, 9)
    for e in (-1, 1):
        w.rod([h + u * 32 + s * e * 17, h + u * 96 + s * e * 26 - f * 6, h + u * 160 + s * e * 36 - f * 22], 32, 14, 32, JADE, normal=f, taper=lambda t: 0.8 + 0.8 * t * (1.1 - t), fill=0.95)
        w.rod([h + u * 50 + s * e * 20 + f * 10, h + u * 130 + s * e * 32], 14, 8, 38, RUBY, normal=f, fill=0.95)
        w.ring(h + W.unit(f + s * e * 0.5 + u * 0.15) * 44, W.unit(f + s * e * 0.5), 8, 10, 9, 7, RUBY, fill=0.95)
        w.rod([h + f * 52 - u * 14, h + f * 46 - u * (8 + 12 * e) + s * 66], 6, 6, 36, GOLD, normal=u, fill=0.95)
        w.rod([h + f * 52 - u * 14, h + f * 46 - u * (8 + 12 * e) - s * 66], 6, 6, 36, GOLD, normal=u, fill=0.95)
        limb(w, [p(-6, 156, e * 40), p(30, 132, e * 58), p(62, 154, e * 46)], 12, JADE, 23)
        limb(w, [p(10, 96, e * 24), p(84, 100, e * 26), p(92, 40, e * 26)], 17, JADE, 27)
        w.rod([p(84, 26, e * 26), p(142, 26, e * 30)], 32, 21, 28, JADE, normal=u, fill=0.95)
    w.part = "paper"
    for z in range(-2, 3):
        for y in range(-1, 3):
            if z == 0:
                continue
            w.plate(p(86 - 10 * abs(z), 150 + 37 * y, 34 * z), W.unit(f + s * 0.3 * np.sign(z)), u, (31, 8, 34), W.BLUE if y % 2 else GOLD)


def lamp(w):
    d = at(0.55, 1.75)
    p, f, u, s = loose(d * (FLOOR + 6), d, AXIS)
    w.part = "lamp"
    turned(w, p(0, 0), u, [(0, 74), (14, 70), (30, 15), (360, 13)], lambda t, q: GOLD, course=40, pane=18, thick=11)
    turned(w, p(0, 330), u, [(0, 142), (130, 78)], lambda t, q: JADE if int(math.degrees(q) / 30) % 2 else GOLD, course=44, pane=42, thick=12)
    for k in range(18):
        g = math.tau * k / 18
        o = f * math.cos(g) + s * math.sin(g)
        w.rod([p(0, 326) + o * 142, p(0, 292) + o * 142], 13, 9, 30, RUBY, normal=o, fill=0.95)


def glove(w):
    """Come along."""
    w = Big(w, _x * -330 + _y * -120 + AXIS * 1000, 1.15)
    c = _x * -330 + _y * -120 + AXIS * 1000
    ax = W.unit(-AXIS + _x * 0.42 + _y * 0.12)
    v = W.unit(np.cross(ax, _x))
    m = np.cross(ax, v)
    w.part = "sleeve"
    for k in range(2):
        w.ring(c + ax * (4 + 46 * k), ax, 92, 43, 15, 17, RUBY if k == 0 else GOLD, fill=0.94)
    w.part = "glove"
    for k in range(5):
        for x in range(-2, 3):
            for e in (-1, 1):
                w.plate(c + ax * (96 + 36 * k) + v * x * 38 + m * e * 30, m * e, ax, (36, 14, 34), W.BLUE if (k == 1 and e == 1 and x in (-1, 0, 1)) else JADE)
    for k, (y, long, bend_) in enumerate(((-80, 0.9, 0.30), (-28, 1.12, 0.12), (26, 1.08, 0.2), (78, 0.86, 0.36))):
        b = c + ax * 278 + v * y
        g1 = W.unit(ax + v * y / 260 + m * 0.2)
        g2 = W.unit(ax + v * y / 260 - m * (0.3 + bend_))
        limb(w, [b, b + g1 * 74 * long, b + g1 * 74 * long + g2 * 64 * long, b + g1 * 74 * long + g2 * 120 * long], 22, JADE, 27)
    limb(w, [c + ax * 150 - v * 96, c + ax * 210 - v * 152, c + ax * 270 - v * 160], 24, JADE, 27)
    w.part = "sleeve"
    for y in (-28, 0, 28):
        w.rod([c + ax * 130 + v * y + m * 40, c + ax * 240 + v * y + m * 40], 8, 9, 36, RUBY, normal=m, fill=0.95)


def scarves(w):
    """There is always one more."""
    pts = []
    for k in range(92):
        t = k / 91
        g = 3.9 - 7.6 * t
        r = 790 + 40 * math.sin(4.1 * g)
        pts.append((_x * math.cos(g) + _y * math.sin(g)) * r + AXIS * (720 - 1080 * t + 60 * math.sin(2.3 * g)))
    tones = (RUBY, GOLD, JADE)
    w.part = "scarf"
    for k in range(len(pts) - 1):
        a_, b_ = pts[k], pts[k + 1]
        go = W.unit(b_ - a_)
        c = (a_ + b_) / 2
        m = W.unit(np.cross(go, W.unit(np.cross(AXIS, go))) + 0.5 * math.sin(k * 0.4) * np.cross(AXIS, go))
        m = W.unit(m - go * float(m @ go))
        along = k % 7
        wide = 24 + 78 * math.sin(math.pi * (along + 0.5) / 7)      # tied corner to corner
        w.plate(c, m, go, (wide, 11, np.linalg.norm(b_ - a_) * 0.92), tones[(k // 7) % 3])


def cards(w):
    """Is this your card?"""
    for i in range(13):                                         # a fan of them, and some that got away
        w.part = "card"
        f = 4.5 + 0.13 * i
        z = -330 + 24 * i
        c = (_x * math.cos(f) + _y * math.sin(f)) * (690 + 20 * math.sin(i * 1.7)) + AXIS * z
        o = W.unit(c - AXIS * z)
        u = W.unit(AXIS * math.cos(0.12 * (i - 6)) + np.cross(AXIS, o) * math.sin(0.12 * (i - 6)))
        n = W.unit(o + np.cross(AXIS, o) * 0.8)
        u = W.unit(u - n * float(u @ n))
        s = np.cross(u, n)
        for x in range(-1, 2):
            for y in range(-2, 3):
                pip = (x, y) in ((0, 0), (-1, 1), (1, 1), (-1, -1), (1, -1))
                w.plate(c + s * x * 44 + u * y * 44, n, u, (41, 11, 41), RUBY if pip else W.BLUE if (abs(x) + abs(y)) % 2 else GOLD)


def dove(w, c, i):
    c = np.asarray(c, float)
    p, f, u, s = loose(c, AXIS, np.cross(AXIS, c) + AXIS * 200)
    w.part = "dove"
    ball_of(w, p(0, 0), 38, f, JADE, 21, 11, tall=1.7)
    ball_of(w, p(76, 30), 24, u, JADE, 16, 10)
    w.rod([p(96, 28), p(122, 22)], 12, 11, 25, GOLD, normal=u, taper=lambda t: 1 - 0.6 * t, fill=0.95)
    for e in (-1, 1):
        for k in range(5):
            b = p(40 - 20 * k, 20, e * 30)
            w.rod([b, b + s * e * (86 - 6 * k) + u * (46 + 10 * i) - f * 10 * k, b + s * e * (170 - 18 * k) + u * (52 + 16 * i) - f * (30 + 14 * k)], 24, 9, 38, JADE, normal=u, taper=lambda t: 1 - 0.5 * t, fill=0.94)
    for k in range(-1, 2):
        w.rod([p(-54, 2), p(-128, 4, k * 34)], 26, 9, 36, JADE, normal=u, fill=0.95)


def watch(w):
    """Third row, on the aisle."""
    c = _x * 520 + _y * -500 + AXIS * 230
    p, f, u, s = loose(c, AXIS, -c + AXIS * float(c @ AXIS))
    w = Big(w, c, 1.3)
    w.part = "watch"
    w.ring(c, f, 84, 28, 15, 24, GOLD, fill=0.95)
    for k in range(12):
        g = math.tau * k / 12
        o = u * math.cos(g) + s * math.sin(g)
        w.plate(c + o * 62, f, o, (11, 12, 22), RUBY)
    w.rod([c, c + u * 44 + s * 18], 11, 10, 40, JADE, normal=f, fill=0.95)
    w.rod([c, c - u * 6 - s * 34], 13, 10, 32, JADE, normal=f, fill=0.95)
    w.ring(c + u * 112, f, 22, 13, 11, 10, GOLD, fill=0.95)
    for k in range(17):
        q = c + u * 140 + u * 15 * k + s * 42 * math.sin(k * 0.55)
        w.ring(q, f if k % 2 else s, 13, 9, 8, 7, GOLD, fill=0.95)


def wand(w):
    p, f, u, s = loose(_x * -560 + _y * 430 + AXIS * -250, AXIS * 0.7 + _x * 0.35 - _y * 0.45, _x)
    w.part = "wand"
    turned(w, p(0, -260), u, [(0, 23), (520, 23)], lambda t, q: GOLD if t < 0.14 or t > 0.86 else RUBY, course=44, pane=20, thick=11)
    for k in range(9):                                          # it is going off
        g = math.tau * k / 9
        o = f * math.cos(g) + s * math.sin(g)
        q = p(0, 300) + (o + u * (0.9 if k % 2 else 0.35)) * 60
        w.rod([q, q + W.unit(o + u * (0.9 if k % 2 else 0.35)) * 86], 19, 11, 42, GOLD if k % 2 else JADE, normal=np.cross(o, u), taper=lambda t: 1 - 0.7 * t, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    rabbit(w)
    lamp(w)
    glove(w)
    for i, c in enumerate((_x * -430 + _y * 480 + AXIS * 480, _x * -690 + _y * 60 + AXIS * 250, _x * 200 + _y * -560 + AXIS * 760)):
        dove(w, c, i)
    watch(w)
    wand(w)
    cards(w)
    scarves(w)
    hat(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.40, [at(0.62, 0.7), at(0.55, 1.75)])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "rabbit", "paper", "watch", "wand", "dove", "chair", "glove", "lamp")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


HOME = at(0.62, 0.7)
SHOTS = {
    "whole": eye(at(0.55, 3.7) * 900, HOME * 560 + AXIS * 200, AXIS, 104),
    "rabbit": eye(at(0.72, 1.45) * 930, HOME * 660, HOME, 86),
    "lamp": eye(at(0.62, 2.45) * 720, at(0.58, 1.6) * 690, at(0.6, 1.6), 96),
    "glove": eye(_x * 130 + _y * -520 + AXIS * 540, _x * -230 + _y * -100 + AXIS * 760, AXIS, 92),
    "cards": eye(at(0.0, 4.35) * 520 + AXIS * -120, at(0.0, 5.2) * 700 + AXIS * -200, AXIS, 96),
    "watch": eye(_x * 330 + _y * -330 + AXIS * 330, _x * 520 + _y * -500 + AXIS * 300, AXIS, 96),
    "wand": eye(_x * -330 + _y * 640 + AXIS * 130, _x * -540 + _y * 400 + AXIS * -190, AXIS, 96),
}
PARTS = {"nucleus": "Hats", "cytoplasm": ("Broomcupboard", "clumps"), "sky": "Nursery"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Toucan", "element": "Time", "count": 4},
    {"species": "Siskin", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
