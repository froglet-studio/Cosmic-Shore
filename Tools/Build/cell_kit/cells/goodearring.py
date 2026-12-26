"""The bag of a vacuum cleaner, on a Saturday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "goodearring"
SEED = 827
NAME = "The Good Earring"
DESCRIPTION = "The bag of a vacuum cleaner, on a Saturday morning, still going round. Everything in here was under something an hour ago. There is a sock, some of a jigsaw, four building bricks, a very small knight, and the spider from behind the sofa, who had been there for two years and has put it in writing. The one in the middle is made of dust, and has ears. One of the good earrings is in here too, and in a minute the noise is going to stop."
ORIGIN = {
    "maker": "the makings of it were under the sofa the whole time",
    "today": "dust drifts in a cell and comes to nothing; this dust has come to something",
    "needs": "a core with ears on it, and a wind to put things in",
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


LO, HI = -520.0, 520.0
LOOK = at(0.10, 0.6)                                            # which way it is facing
IN = at(0.42, 3.05)                                             # where it all comes in

def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def bag(d):
    """Paper, with the wind in it."""
    x, y, z = float(d @ _x), float(d @ _y), float(d @ AXIS)
    r = 1050.0 / (abs(x) ** 3 + abs(y) ** 3 + abs(z) ** 3) ** (1 / 3) * 0.90
    return min(1120.0, r) + 16 * math.sin(9 * math.atan2(y, x))


def glass(z):
    return math.sqrt(max(1.0, 1040.0 ** 2 - z * z))


def paper(w):
    rows = 27
    for k in range(rows):
        la = -1.47 + 2.94 * (k + 0.5) / rows
        n = max(6, int(round(math.tau * math.cos(la) * 1040 / 108)))
        for j in range(n):
            d = at(la, math.tau * (j + 0.5 * (k % 2)) / n)
            if angle(d, IN) < 0.27 or (k % 3 == 1 and j % 3 == 0):
                continue                                        # it has to breathe
            r = bag(d)
            u, v = W.unit(np.cross(AXIS, d)), W.unit(np.cross(d, np.cross(AXIS, d)))
            a_, b_ = W.unit(d + u * 0.02), W.unit(d + v * 0.02)
            g1, g2 = a_ * bag(a_) - d * r, b_ * bag(b_) - d * r
            seam = abs(la) < 0.06
            w.part = "seam" if seam else "paper"
            w.plate(d * r, W.unit(np.cross(g2, g1)), W.unit(g1), (2.94 / rows * r * 0.93, 13, math.tau * math.cos(la) * r / n * 0.92), GOLD if seam else W.BLUE)
    w.part = "collar"
    c = IN * 980
    q = W.tangent_pair(IN)
    for k in range(3):
        w.ring(c + IN * (20 - 60 * k), IN, 262 - 14 * k, 52, 26, 24, RUBY if k == 1 else JADE, fill=0.94)


def bunny(d):
    f, r_, s, u = LOOK, 0, W.unit(np.cross(AXIS, LOOK)), None
    u = np.cross(f, s)
    for e in (-1, 1):
        a_ = angle(d, W.unit(f + s * e * 0.42 + u * 0.22))
        if a_ < 0.13:
            return RUBY
        if a_ < 0.27:
            return JADE
    if angle(d, W.unit(f - u * 0.10)) < 0.10:
        return RUBY
    x, y, z = float(d @ s), float(d @ u), float(d @ f)
    if z > 0.3 and abs(x) < 0.30 and abs(y + 0.40 - 0.10 * abs(math.sin(10.5 * x))) < 0.045:
        return RUBY
    return None


def ears(w):
    """And has ears."""
    f, s = LOOK, W.unit(np.cross(AXIS, LOOK))
    u = np.cross(f, s)
    for e in (-1, 1):
        w.part = "ear"
        root = W.unit(u + s * e * 0.44) * 440
        pts = [root + W.unit(u + s * e * (0.28 + (0.0 if e < 0 else 0.10 * k))) * 74 * k for k in range(9)]
        if e > 0:                                               # this one flops
            pts = pts[:5] + [pts[4] + s * 66 * k - u * 13 * k * k + f * 18 * k for k in range(1, 5)]
        for i in range(len(pts) - 1):
            go = W.unit(pts[i + 1] - pts[i])
            c = (pts[i] + pts[i + 1]) / 2
            acr = W.unit(np.cross(go, f))
            wide = 112 * math.sin(math.pi * (i + 1.2) / (len(pts) + 1.4)) + 22
            nn = np.cross(acr, go)
            w.plate(c, nn, go, (wide * 0.9, 17, 68), RUBY)
            for q in (-1, 1):
                w.plate(c + acr * q * (wide * 0.45 + 21), W.unit(nn - acr * q * 0.5), go, (37, 17, 68), JADE)
        w.part = "whisker"
        for k in range(3):
            a_ = W.unit(f + s * e * 0.24 - u * (0.12 + 0.07 * k)) * 446
            w.rod([a_, a_ + W.unit(s * e + f * 0.65 + u * (0.28 - 0.28 * k)) * 300], 12, 12, 46, GOLD, normal=u, fill=0.93)
    w.part = "fluff"
    for i, d in enumerate(W.fibonacci(260)):
        if bunny(d) is None and angle(d, LOOK) > 0.66 and i % 2:
            q = W.unit(d + W.fibonacci(41)[i % 41] * 0.8)
            w.rod([d * 446, d * 480 + q * 26, d * 494 + q * 76], 17, 10, 40, W.BLUE if i % 5 else JADE, normal=W.tangent_pair(d)[0], taper=lambda x: 1 - 0.5 * x, fill=0.95)


def swirl(k, r=None):
    """The way round that everything is going."""
    g = 0.6 + 0.9 + 0.52 * k
    z = 330 * math.sin(1.7 * k + 0.4)
    rr = r or 770
    d = W.unit(round_(g)[0] * rr + AXIS * z)
    return d * rr, W.unit(round_(g)[1] + AXIS * 0.25 * math.cos(1.7 * k)), d


def sock(w):
    c, go, d = swirl(0.3, 800)
    p, f, u, s = loose(c, W.unit(AXIS + go * 0.3), go)
    w.part = "sock"
    pts = [p(-20, 210), p(-14, 110), p(-10, 10), p(20, -70), p(100, -104), p(190, -100)]
    for a_ in range(10):
        g = math.tau * a_ / 10
        off = [s * math.cos(g) + (f if i < 3 else W.unit(f + u) if i == 3 else u) * math.sin(g) for i in range(6)]
        w.rod([pts[i] + off[i] * (54 if i < 5 else 34) for i in range(6)], 33, 13, 45, JADE if a_ % 2 else GOLD, normal=off[2], fill=0.94)
    w.ring(p(-22, 232), u, 60, 46, 15, 13, RUBY, fill=0.95)


def earring(w):
    """There it is."""
    c, go, d = swirl(2.2, 780)
    p, f, u, s = loose(c, AXIS, -d)
    w.part = "earring"
    w.ring(p(0, 150), s, 46, 14, 13, 15, GOLD, fill=0.95)
    w.rod([p(0, 104), p(0, 66)], 13, 13, 19, GOLD, normal=f, fill=0.95)
    turned(w, p(0, -120), u, [(0, 12), (70, 74), (120, 78), (186, 14)], lambda x, q: RUBY, course=33, pane=36, thick=14)
    for k in range(9):
        o = f * math.cos(math.tau * k / 9) + s * math.sin(math.tau * k / 9)
        w.rod([p(0, 70) + o * 24, p(0, -20) + o * 98, p(0, -136) + o * 14], 14, 13, 40, GOLD, normal=o, fill=0.95)


def jigsaw(w):
    w.part = "jigsaw"
    for m, k in enumerate((3.6, 6.1, 8.2)):
        c, go, d = swirl(k, 830)
        p, f, u, s = loose(c, W.unit(AXIS * 0.6 + d + go * 0.3 * m), go)
        tone = (JADE, RUBY, GOLD)[m]
        for x in range(-2, 3):
            for y in range(-2, 3):
                if (x, y) == (-2, 0):
                    continue                                    # where the next one goes
                w.plate(p(x * 45, 0, y * 45), u, f, (42, 22, 42), tone if (x + y) % 2 else W.BLUE)
        for a_, b_ in ((3, 0), (0, 3), (3.7, 0.5), (3.7, -0.5), (0.5, 3.7), (-0.5, 3.7)):
            w.plate(p(a_ * 45, 0, b_ * 45), u, f, (42, 22, 42), tone)


def bricks(w):
    w.part = "brick"
    for m, k in enumerate((1.2, 4.6, 7.2, 9.2)):
        c, go, d = swirl(k, 700 + 60 * (m % 3))
        p, f, u, s = loose(c, W.fibonacci(9)[m + 2], go)
        tone = (RUBY, GOLD, JADE, RUBY)[m]
        for x in range(4):
            for z in range(2):
                q = p((x - 1.5) * 56, 0, (z - 0.5) * 56)
                w.plate(q + u * 36, u, f, (53, 13, 53), tone)
                w.ring(q + u * 56, u, 15, 25, 12, 7, tone, fill=0.95)
                w.plate(q + s * (z - 0.5) * 60, s, f, (62, 13, 53), tone)
            if x in (0, 3):
                for z in range(2):
                    w.plate(p((1 if x else -1) * 116, 0, (z - 0.5) * 56), f, u, (53, 13, 62), tone)


def knight(w):
    """He would like to be put down."""
    c, go, d = swirl(5.3, 760)
    p, f, u, s = loose(c, W.unit(AXIS * 0.9 + go * 0.5), -d)
    w = Big(w, c, 1.5)
    w.part = "knight"
    w.ring(p(0, -128), u, 48, 15, 30, 15, JADE, fill=0.95)
    for e in (-1, 1):
        limb(w, [p(0, -120, e * 26), p(0, -36, e * 20)], 18, GOLD, 26)
    turned(w, p(0, -36), u, [(0, 40), (66, 52), (100, 26)], lambda x, q: GOLD, course=26, pane=27, thick=12)
    ball_of(w, p(0, 102), 38, u, GOLD, 21, 12)
    w.rod([p(41, 106, -28), p(50, 106), p(41, 106, 28)], 15, 12, 20, RUBY, normal=f, fill=0.95)
    w.rod([p(0, 140), p(-14, 186), p(-58, 196), p(-86, 150)], 30, 24, 24, RUBY, normal=s, fill=0.95)
    limb(w, [p(0, 50, 50), p(30, 60, 86), p(40, 120, 100)], 13, GOLD, 23)
    w.rod([p(40, 104, 100), p(46, 270, 112)], 21, 9, 34, JADE, normal=f, taper=lambda x: 1 - 0.5 * x, fill=0.95)
    limb(w, [p(0, 50, -50), p(40, 10, -80)], 13, GOLD, 23)
    for x in range(-1, 2):
        for y in range(-2, 2):
            if abs(x) < 1 or y > -2:
                w.plate(p(58, 6 + 30 * y, -84 + 28 * x), f, u, (26, 12, 28), JADE if (x + y) % 2 else RUBY)


def spider(w):
    """Two years."""
    d = at(-0.42, 0.95 + 1.0)
    c = d * 900
    p, f, u, s = loose(c, W.unit(-d * 0.4 + AXIS), LOOK * 700 - c)
    w = Big(w, c, 1.5)
    w.part = "spider"
    ball_of(w, p(-70, 14), 70, u, RUBY, 30, 13)
    ball_of(w, p(22, 6), 46, u, JADE, 24, 12)
    for e in (-1, 1):
        w.ring(p(22, 6) + W.unit(f + s * e * 0.40 + u * 0.35) * 58, W.unit(f + s * e * 0.40 + u * 0.3), 15, 13, 12, 9, GOLD, fill=0.95)
        w.rod([p(22, 6) + W.unit(f + s * e * 0.14 + u * 0.72) * 62, p(22, 6) + W.unit(f + s * e * 0.75 + u * 0.98) * 62], 14, 12, 21, RUBY, normal=f, fill=0.95)   # cross
        for k in range(4):
            g = 0.55 - 0.42 * k
            o = W.unit(s * e + f * g * 1.5)
            a_ = p(12 - 10 * k, 4, e * 34)
            w.rod([a_, a_ + o * 84 + u * 78, a_ + o * 172 + u * 20, a_ + o * 206 - u * 78], 17, 15, 34, RUBY if k % 2 else JADE, normal=f, fill=0.94)


def wind(w):
    w.part = "wind"
    for k in range(26):
        g0 = k * 2.39996
        z = -430 + 860 * ((k * 0.618) % 1)
        r = 650 + 260 * ((k * 0.377) % 1)
        pts = [round_(g0 + 0.05 * i)[0] * r + AXIS * (z + 9 * i) for i in range(12)]
        w.rod(pts, 9, 9, 40, W.BLUE if k % 3 else JADE, normal=AXIS, fill=0.7)


def cut(d, more=0.0):
    return False


def build(w):
    ears(w)
    earring(w)
    spider(w)
    knight(w)
    sock(w)
    bricks(w)
    jigsaw(w)
    paper(w)
    wind(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR + (8 if bunny(d) else -8)), d, W.unit(np.cross(AXIS, d)), (60, 20 if bunny(d) else 8, math.tau * math.cos(la) * FLOOR / n * 0.93), bunny(d) or W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if angle(x, IN) > 0.45][::6]:
        w.sow(d * (bag(d) - 16), -d, W.WATER)
    Q.first(w, "earring", "knight", "spider", "ear", "sock", "brick", "jigsaw", "whisker", "collar", "fluff")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


spot = lambda k, r: swirl(k, r)[0]
SHOTS = {
    "whole": eye(LOOK * 960 + AXIS * 60, AXIS * 130, AXIS, 108),
    "earring": eye(spot(1.75, 620), spot(2.2, 780) + AXIS * 20, AXIS, 96),
    "knight": eye(at(0.12, 0.6 + 0.9 + 0.52 * 5.3 - 0.42) * 540, spot(5.3, 770) + AXIS * 20, AXIS, 100),
    "spider": eye(at(-0.10, 1.35) * 740, at(-0.40, 1.95) * 900, AXIS, 92),
    "sock": eye(spot(-0.35, 760), spot(0.3, 800), AXIS, 98),
    "in": eye(at(0.10, 2.35) * 760, IN * 980, AXIS, 98),
    "behind": eye(at(0.30, 4.9) * 940, AXIS * 150, AXIS, 106),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Dust", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Kingfisher", "element": "Time", "count": 4},
    {"species": "Siskin", "element": "Charge", "count": 4},
    {"species": "Elephant", "element": "Space", "count": 4},
    {"species": "Starling", "element": "Mass", "count": 3},
]
HIVES = []
