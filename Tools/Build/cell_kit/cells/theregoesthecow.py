"""The inside of a tornado, about halfway up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "theregoesthecow"
SEED = 653
NAME = "There Goes the Cow"
DESCRIPTION = "The inside of a tornado, about halfway up. It has been across three farms and taken something from each. There is a house, with the lights on. There is a bicycle, a bath, a tractor and most of a fence. There is a grandmother in a rocking chair who was knitting when it came and has seen no reason to stop. And there goes the cow. She has been round four times now and has begun to look out for you."
ORIGIN = {
    "maker": "nobody made it; two winds met over a field and neither would give way",
    "today": "the wall of a cell stays where it was put; this one has never been in the same place twice",
    "needs": "a wall that turns, and things in a cell that are carried round by it and never put down",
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


LO, HI = -760.0, 640.0


def glass(z):
    """How far out the wind is, at a height: narrow below, wide above."""
    t = (z + 1020) / 1800
    r = 380 + 700 * max(0.0, min(1.0, t)) ** 0.85
    return min(r, math.sqrt(max(1.0, 1122.0 ** 2 - z * z)))


def bend(z):
    """It leans, and it leans a different way higher up."""
    return (_x * math.sin(z / 330) + _y * math.cos(z / 410)) * 34


def ride(z, f, r=None):
    """A place in the wind: where it is, which way it is going, and which way is out."""
    o = _x * math.cos(f) + _y * math.sin(f)
    g = -_x * math.sin(f) + _y * math.cos(f)
    return o * (r or 760) + AXIS * z, g, o


def wind(w):
    """Bands of it, wound uphill, with the night between them."""
    w.part = "wind"
    bands = 8
    for b in range(bands):
        turns = 0.72
        n = 62
        for k in range(n):
            t = (k + 0.5) / n
            z = -960 + 1700 * t
            f = math.tau * (b / bands + turns * t)
            r = glass(z)
            if math.hypot(r, z) > 1128:
                continue
            o = _x * math.cos(f) + _y * math.sin(f)
            g = -_x * math.sin(f) + _y * math.cos(f)
            slope = (glass(z + 10) - glass(z - 10)) / 20
            go = W.unit(g * (math.tau * turns * r) + (AXIS + o * slope) * 1700)
            m = W.unit(np.cross(go, W.unit(AXIS + o * slope)))
            across = np.cross(m, go)
            long = math.hypot(math.tau * turns * r, 1700) / n
            for x in range(-1, 2):
                if (k * 7 + b * 3 + x) % 11 < 2:
                    continue
                wide = 50 * (0.6 + 0.6 * r / 1000)
                w.plate(o * r + AXIS * z + bend(z) * 0.5 + across * x * wide * 1.08 + m * 9 * abs(x), m, go, (wide * (1.0 if x == 0 else 0.72), 12, long * 0.94), W.BLUE)


def dust(w):
    """Where it touches the ground, it is made of the ground."""
    w.part = "dust"
    for k in range(150):
        t = k / 150
        f = math.tau * 5.3 * t
        r = 430 + 150 * ((k * 7) % 10) / 10
        z = -800 - 190 * ((k * 3) % 13) / 13
        if math.hypot(r, z) > 1110:
            continue
        o = _x * math.cos(f) + _y * math.sin(f)
        g = -_x * math.sin(f) + _y * math.cos(f)
        w.plate(o * r + AXIS * z, W.unit(o + AXIS * 0.4), W.unit(g + AXIS * 0.2), (26, 13, 62), GOLD)


def cow(w):
    c, g, o = ride(330, 0.55, 760)
    p, f, u, s = loose(c, AXIS + o * -0.35, g - AXIS * 0.1)
    w = Big(w, c, 1.6)
    w.part = "cow"
    hide = lambda q: RUBY if math.sin(q[0] / 31 + 1) + math.sin(q[1] / 27 + q[2] / 40) > 0.15 else JADE
    for i in range(9):                                          # her barrel, in hoops
        x = -112 + 28 * i
        r = 60 * math.sqrt(max(0.2, 1 - ((x + 2) / 150) ** 2)) + 6
        n = 14
        for j in range(n):
            a_ = math.tau * j / n
            m = u * math.cos(a_) + s * math.sin(a_)
            w.plate(p(x, 0) + m * r, m, f, (math.tau * r / n * 0.93, 12, 26), hide((x, r * math.cos(a_) * 1.4, r * math.sin(a_) * 1.7)))
    limb(w, [p(108, 14), p(138, 30)], 34, JADE, 24)
    ball_of(w, p(172, 40), 38, f, JADE, 21, 11, tall=1.25)
    ball_of(w, p(218, 26), 26, f, GOLD, 17, 10)
    for e in (-1, 1):
        w.ring(p(240, 30, e * 10), f, 4, 8, 7, 5, RUBY, fill=0.95)
        w.ring(p(186, 60, e * 30), W.unit(s * e + f * 0.5 + u * 0.4), 11, 11, 10, 8, RUBY, fill=0.95)
        w.rod([p(146, 66, e * 24), p(136, 94, e * 44), p(148, 118, e * 46)], 14, 14, 24, GOLD, normal=f, taper=lambda t: 1 - 0.5 * t, fill=0.95)
        w.rod([p(142, 52, e * 34), p(130, 44, e * 80)], 30, 11, 34, RUBY, normal=u, fill=0.95)
    for i, (x, z, kick) in enumerate(((84, 34, 0.8), (84, -34, 0.3), (-92, 34, -0.7), (-92, -34, -0.25))):
        limb(w, [p(x, -40, z), p(x + 50 * kick, -96, z), p(x + 90 * kick, -140, z * 1.2)], 15, JADE, 28)
        limb(w, [p(x + 92 * kick, -144, z * 1.2), p(x + 104 * kick, -160, z * 1.25)], 17, RUBY, 20)
    ball_of(w, p(-66, -66), 25, u, GOLD, 17, 10)
    limb(w, [p(-118, 30), p(-162, 54), p(-206, 34), p(-240, 62)], 8, JADE, 24)
    ball_of(w, p(-250, 68), 17, f, RUBY, 14, 9)
    ball_of(w, p(126, -14), 18, u, GOLD, 14, 10)                # and her bell, which has not stopped
    w.ring(p(122, 22), W.unit(f + u * 0.6), 41, 12, 11, 14, RUBY, fill=0.95)


def house(w):
    """The lights are on. The kettle is on, as well."""
    c, g, o = ride(190, 2.65, 670)
    p, f, u, s = loose(c, AXIS + g * 0.38 - o * 0.2, -o)
    w = Big(w, c, 1.2)
    w.part = "house"
    for e in (-1, 1):
        for x in range(-2, 3):
            for y in range(4):
                win = abs(x) == 1 and y in (1, 2)
                w.plate(p(e * 112, -92 + 48 * y, x * 48), f * e, s, (44, 14, 44), GOLD if win else JADE)
                w.plate(p(x * 45, -92 + 48 * y, e * 126), s * e, f, (44, 14, 42), GOLD if x == 0 and y == 2 else JADE)
        for x in range(-3, 4):                                  # a roof, for now
            for y in range(4):
                if e > 0 and x > 1 and y > 1:
                    continue
                w.plate(p(e * (126 - 36 * y), 92 + 27 * y, x * 46), W.unit(f * e * 0.62 + u * 0.82), s, (42, 15, 43), RUBY)
    for y in range(-1, 2):
        w.plate(p(124, -92 + 30 * y - 8, 0), f, u, (40, 12, 28), RUBY)
    for k in range(4):
        w.ring(p(-40, 176 + 26 * k, -84), u, 24, 23, 12, 8, RUBY, fill=0.95)
    for x in range(-2, 3):
        for z in range(-2, 3):
            if (x + z) % 2 == 0:
                w.plate(p(x * 44, -124, z * 48), -u, s, (42, 13, 45), GOLD)


def granny(w):
    """Knit one, purl one."""
    c, g, o = ride(560, 3.85, 640)
    p, f, u, s = loose(c, AXIS + g * 0.22, -o)
    w = Big(w, c, 1.35)
    w.part = "granny"
    turned(w, p(10, -30), u, [(0, 60), (50, 50), (112, 38), (128, 20)], lambda t, q: RUBY, course=27, pane=26, thick=11)
    ball_of(w, p(14, 134), 32, u, GOLD, 19, 10)
    ball_of(w, p(-2, 168), 21, u, JADE, 15, 10)
    for e in (-1, 1):
        w.ring(p(46, 138, e * 13), f, 10, 8, 7, 8, JADE, fill=0.95)
        limb(w, [p(12, 72, e * 40), p(50, 34, e * 48), p(84, 48, e * 18)], 11, RUBY, 22)
        limb(w, [p(40, -22, e * 24), p(88, -28, e * 24), p(92, -88, e * 24)], 13, GOLD, 24)
        w.rod([p(76, 46, e * 26), p(112, 62, e * -22)], 7, 7, 26, GOLD, normal=u, fill=0.95)
        w.part = "chair"
        w.rod([p(-120, -84, e * 56), p(-60, -108, e * 56), p(10, -116, e * 56), p(80, -106, e * 56), p(132, -78, e * 56)], 15, 15, 34, JADE, normal=s, fill=0.94)
        w.rod([p(-48, -108, e * 56), p(-78, 176, e * 56)], 15, 15, 36, JADE, normal=s, fill=0.95)
        w.rod([p(56, -108, e * 56), p(56, 22, e * 56), p(-58, 28, e * 56)], 15, 15, 34, JADE, normal=s, fill=0.95)
        w.part = "granny"
    w.part = "chair"
    for k in range(-2, 3):
        w.rod([p(-60, -10, k * 21), p(-76, 170, k * 21)], 10, 10, 40, JADE, normal=f, fill=0.94)
    w.part = "knitting"                                         # it was going to be a scarf. It has got away from her
    pts = [p(104, 44, 0)]
    for k in range(1, 26):
        q, gg, oo = ride(560 + 26 - 9 * k, 3.85 + 0.12 + 0.075 * k, 540 + 11 * k)
        pts.append(q + AXIS * 26 * math.sin(k * 0.8))
    for i in range(len(pts) - 1):
        a_, b_ = pts[i], pts[i + 1]
        go = W.unit(b_ - a_)
        m = W.unit(np.cross(go, W.unit(np.cross(AXIS, go))))
        w.w.plate((a_ + b_) / 2, m, go, (66, 12, np.linalg.norm(b_ - a_) * 0.92), RUBY if i % 4 < 2 else JADE)


def bicycle(w):
    """The bell rings on every turn."""
    c, g, o = ride(80, 4.75, 680)
    p, f, u, s = loose(c, AXIS * 0.8 + o * 0.4, g + AXIS * 0.5)
    w = Big(w, c, 1.3)
    w.part = "bicycle"
    for x in (-98, 98):
        w.ring(p(x, 0), s, 66, 13, 12, 24, RUBY, fill=0.95)
        for k in range(6):
            q = f * math.cos(math.tau * k / 6) + u * math.sin(math.tau * k / 6)
            w.rod([p(x, 0) + q * 12, p(x, 0) + q * 58], 5, 5, 46, GOLD, normal=s, fill=0.95)
    for a_, b_ in (((-98, 0), (-34, 84)), ((-34, 84), (64, 84)), ((64, 84), (-10, -6)), ((-10, -6), (-98, 0)), ((-10, -6), (-42, 108)), ((98, 0), (58, 122))):
        w.rod([p(*a_), p(*b_)], 13, 13, 34, JADE, normal=s, fill=0.95)
    w.rod([p(-66, 114), p(-22, 114)], 26, 14, 44, GOLD, normal=u, fill=0.95)
    w.rod([p(40, 126, -48), p(62, 126, 0), p(40, 126, 48)], 12, 12, 32, GOLD, normal=u, fill=0.95)
    for z in range(-1, 2):                                      # a basket, and there is a hen in it
        w.plate(p(126, 100, z * 27), f, u, (25, 9, 44), GOLD)
        w.plate(p(74, 100, z * 27), f, u, (25, 9, 44), GOLD)


def hen(w, c, i):
    """They had always wondered."""
    _, g, o = ride(0, math.atan2(float(c @ _y), float(c @ _x)))
    p, f, u, s = loose(c, AXIS + o * 0.5 * math.sin(i * 2.0), g)
    w.part = "hen"
    ball_of(w, p(0, 0), 40, u, GOLD, 22, 11)
    ball_of(w, p(40, 42), 21, u, GOLD, 15, 10)
    w.rod([p(58, 40), p(80, 34)], 12, 11, 20, RUBY, normal=u, taper=lambda t: 1 - 0.6 * t, fill=0.95)
    w.rod([p(26, 66), p(46, 74)], 22, 9, 20, RUBY, normal=s, fill=0.95)
    for k in range(3):
        w.rod([p(-32, 10 + 10 * k), p(-88 + 12 * k, 34 + 26 * k)], 20, 9, 32, RUBY, normal=s, fill=0.94)
    for e in (-1, 1):
        for k in range(3):
            w.rod([p(14 - 22 * k, 14, e * 36), p(4 - 34 * k, 44 + 6 * k, e * (108 - 12 * k))], 21, 9, 38, GOLD, normal=u, fill=0.94)
        w.rod([p(0, -38, e * 14), p(-12, -74, e * 18)], 8, 8, 20, RUBY, normal=f, fill=0.95)


def tractor(w):
    c, g, o = ride(-330, 5.75, 545)
    p, f, u, s = loose(c, AXIS * 0.7 - g * 0.5, g + AXIS * 0.6)
    w = Big(w, c, 1.1)
    w.part = "tractor"
    for x in range(4):
        for e in (-1, 1):
            w.plate(p(4 + 38 * x, 24, e * 40), s * e, f, (58, 14, 35), RUBY)
        w.plate(p(4 + 38 * x, 56, 0), u, f, (78, 14, 35), RUBY)
    w.plate(p(140, 24), f, u, (78, 14, 58), GOLD)
    for e in (-1, 1):
        w.ring(p(-54, 4, e * 78), s, 76, 42, 22, 20, JADE, fill=0.95)
        w.ring(p(-54, 4, e * 78), s, 26, 46, 14, 9, GOLD, fill=0.95)
        w.ring(p(106, -26, e * 62), s, 42, 30, 18, 13, JADE, fill=0.95)
        w.rod([p(-90, 70, e * 38), p(-90, 156, e * 38), p(-6, 156, e * 38), p(4, 60, e * 38)], 12, 12, 36, GOLD, normal=s, fill=0.95)
    for x in range(3):
        w.plate(p(-86 + 38 * x, 164, 0), u, f, (92, 13, 35), RUBY)
    w.rod([p(66, 60), p(66, 134)], 14, 14, 30, JADE, normal=f, fill=0.95)


def fence(w):
    """Most of it."""
    w.part = "fence"
    pts = []
    for k in range(19):
        q, g, o = ride(-260 + 26 * k, 0.2 + 0.105 * k, 640)
        pts.append((q + AXIS * 18 * math.sin(k * 1.3), g, o))
    for k, (q, g, o) in enumerate(pts):
        if k in (6, 13):
            continue
        u = W.unit(AXIS + g * 0.35 * math.sin(k * 1.7))
        w.rod([q - u * 62, q + u * 62], 24, 15, 60, JADE, normal=o, fill=0.95)
        w.rod([q + u * 66, q + u * 86], 17, 13, 20, JADE, normal=o, taper=lambda t: 1 - 0.7 * t, fill=0.95)
    for y in (-26, 28):
        w.rod([q + AXIS * y - o * 14 for q, g, o in pts], 12, 11, 52, JADE, normal=pts[9][2], fill=0.92)


def washing(w):
    """It is nearly dry."""
    w.part = "washing"
    n = 34
    pts = [ride(220 + 60 * math.sin(k * 0.22) - 7 * k, 1.75 + 0.052 * k, 770)[0] for k in range(n)]
    w.rod(pts, 8, 8, 40, GOLD, normal=AXIS, fill=0.93)
    for k in range(3, n - 3, 5):
        q = pts[k]
        g = W.unit(pts[k + 1] - pts[k - 1])
        i = (k // 5) % 3
        lift = W.unit(-AXIS + g * 0.55)
        tone = (RUBY, JADE, GOLD)[i]
        rows = (4, 3, 5)[i]
        for y in range(rows):
            for x in (-1, 0, 1):
                if i == 2 and y > 1 and x == 0:
                    continue                                    # trousers
                w.plate(q + g * x * 34 + lift * (22 + 34 * y) + np.cross(g, lift) * 9 * math.sin(y + x), np.cross(g, lift), lift, (32, 9, 32), tone)
        if i == 1:
            for e in (-1, 1):
                w.plate(q + g * e * 66 + lift * 34, np.cross(g, lift), lift, (32, 9, 40), tone)


def bolt(w):
    """One a minute."""
    w.part = "bolt"
    for f0, z0 in ((5.35, 760), (1.45, 700)):
        pts = []
        for k in range(8):
            z = z0 - 140 * k
            q, g, o = ride(z, f0 + 0.10 * (1 if k % 2 else -1) + 0.02 * k, min(glass(z), 960) - 46)
            pts.append(q)
        w.rod(pts, 30, 14, 46, GOLD, normal=pts[4] / np.linalg.norm(pts[4]), taper=lambda t: 1 - 0.55 * t, fill=0.94)


HENS = [ride(150, 5.6, 600)[0], ride(430, 5.2, 780)[0], ride(-60, 1.1, 560)[0], ride(620, 1.6, 620)[0], ride(-330, 3.7, 580)[0]]


def cut(d, more=0.0):
    return False


def build(w):
    cow(w)
    house(w)
    granny(w)
    bicycle(w)
    tractor(w)
    for i, c in enumerate(HENS):
        hen(w, c, i)
    fence(w)
    washing(w)
    bolt(w)
    dust(w)
    wind(w)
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
    Q.first(w, "cow", "granny", "chair", "knitting", "bicycle", "hen")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


COW, HOME, GRAN, BIKE = ride(330, 0.55, 760)[0], ride(190, 2.65, 670)[0], ride(560, 3.85, 640)[0], ride(80, 4.75, 680)[0]
SHOTS = {
    "whole": eye(ride(600, 3.3, 760)[0], ride(60, 0.55, 420)[0], AXIS, 106),
    "cow": eye(ride(380, 1.05, 480)[0], COW, AXIS, 88),
    "house": eye(ride(330, 2.0, 640)[0], HOME, AXIS, 92),
    "granny": eye(ride(600, 3.0, 300)[0], GRAN, AXIS, 92),
    "bicycle": eye(ride(150, 4.25, 720)[0], BIKE, AXIS, 92),
    "tractor": eye(ride(-200, 0.25, 500)[0], ride(-330, 5.75, 545)[0], AXIS, 90),
    "down": eye(ride(690, 5.0, 700)[0], ride(-300, 6.0, 560)[0], AXIS, 96),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Vespers", "funnel"), "sky": "Murk"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Bison", "element": "Mass", "count": 4},
    {"species": "Starling", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Raccoon", "element": "Space", "count": 4},
    {"species": "Otter", "element": "Mass", "count": 3},
]
HIVES = []
