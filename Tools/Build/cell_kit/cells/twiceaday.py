"""The inside of a circus cannon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "twiceaday"
SEED = 769
NAME = "Twice a Day and Three on Saturdays"
DESCRIPTION = "The inside of a circus cannon. The Great Zoltan has a helmet, a cape and a moustache, and has been fired out of this every night for thirty years, and he has never got used to it. He would like it to be known that the net is where it always is. The one with the match is the elephant. She is new. She has been told to wait for the drum roll, and she is nearly certain that was it."
ORIGIN = {
    "maker": "a drainpipe, a great many stars, and a spring that nobody is meant to mention",
    "today": "a cell has no way out in particular; this one has one, and it is straight up",
    "needs": "a barrel with a fuse that winds the whole way down it",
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


LO, HI = -560.0, 560.0


def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def glass(z):
    """Wider at the end you would rather be at."""
    if z < -520:
        return 860 * math.sqrt(max(0.02, 1 - ((z + 520) / 420.0) ** 2))
    return 860 + 40 * ((z + 520) / 1200.0) + 60 * math.exp(-((z - 700) / 70.0) ** 2)


STARS = [(0.5 + 1.256 * k + 0.6 * (r % 2), -330 + 330 * r) for r in range(3) for k in range(5)]


def star(x, y):
    r, f = math.hypot(x, y), math.atan2(x, y)
    return r < 118 * (0.72 + 0.34 * math.cos(5 * f))


def barrel(w):
    zs = np.linspace(-880, 700, 31)
    for k in range(30):
        z = (zs[k] + zs[k + 1]) / 2
        r = glass(z)
        slope = (glass(z + 6) - glass(z - 6)) / 12
        n = max(8, int(round(math.tau * r / 78)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            o, t = round_(f)
            near = [(((f - g + math.pi) % math.tau - math.pi) * r, z - h) for g, h in STARS]
            if any(star(x, y) for x, y in near) and z > -520:
                continue                                        # the stars are cut right through
            hoop = k in (7, 8, 17, 18, 28, 29)
            w.part = "hoop" if hoop else "barrel"
            w.plate(o * (r + 10 * hoop) + AXIS * z, W.unit(o - AXIS * slope), t, (52 * math.hypot(1, min(1.8, abs(slope))) * 0.93, 14, math.tau * r / n * 0.93), RUBY if hoop else W.BLUE)
    w.part = "star"
    for g, h in STARS:
        pts = []
        for i in range(10):
            a_ = math.tau * i / 10
            m = 146 if i % 2 == 0 else 66
            pts.append(round_(g + m * math.sin(a_) / 872)[0] * 850 + AXIS * (h + m * math.cos(a_)))
        w.rod(pts, 32, 34, 46, GOLD, normal=round_(g)[0], fill=0.94, closed=True)


def fuse(w):
    """The whole way down."""
    w.part = "fuse"
    pts = [round_(2.2 + g)[0] * (690 - 5 * math.sin(3 * g)) + AXIS * (480 - 930 * g / (math.tau * 2.6)) for g in np.linspace(0, math.tau * 2.6, 170)]
    w.rod(pts, 26, 26, 58, JADE, normal=AXIS, fill=0.95)
    w.part = "spark"
    c = pts[0]
    for d in W.fibonacci(22):
        w.rod([c + d * 26, c + d * (92 if d[0] > 0 else 64)], 12, 10, 38, GOLD, normal=W.tangent_pair(d)[0], taper=lambda x: 1 - 0.7 * x, fill=0.94)


def zoltan(w):
    """Great."""
    c = AXIS * 470
    p, f, u, s = loose(c, AXIS, round_(2.2)[0])
    w = Big(w, c, 1.5)
    w.part = "zoltan"
    turned(w, p(0, 66), u, [(0, 78), (60, 92), (130, 74), (152, 30)], lambda x, q: GOLD if int(math.degrees(q) / 36) % 2 else JADE, course=30, pane=30, thick=12)
    for e in (-1, 1):
        limb(w, [p(10, 66, e * 50), p(96, 60, e * 66), p(110, 0, e * 66)], 24, JADE, 30)
        w.plate(p(128, -2, e * 66), u, f, (42, 20, 78), RUBY)
        limb(w, [p(0, 186, e * 74), p(56, 136, e * 104), p(94, 104, e * 62)], 18, JADE, 28)
    w.part = "face"
    ball_of(w, p(6, 262), 58, u, JADE, 25, 12)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.42 + u * 0.16)
        w.ring(p(6, 262) + n * 72, n, 19, 13, 12, 10, GOLD, fill=0.95)
        w.ring(p(6, 262) + n * 74, n, 6, 13, 11, 5, RUBY, fill=0.95)
        w.rod([p(70, 244, e * 6), p(74, 234, e * 32), p(62, 246, e * 60), p(54, 270, e * 74)], 19, 14, 22, RUBY, normal=f, taper=lambda x: 1 - 0.6 * x, fill=0.95)
    w.part = "helmet"
    ball_of(w, p(0, 284), 72, u, RUBY, 28, 13, skip=lambda o: float(o @ u) < 0.22)
    w.rod([p(0, 366), p(0, 400)], 22, 22, 26, GOLD, normal=f, fill=0.95)
    w.part = "cape"
    for y in range(6):
        for x in range(-3, 4):
            w.plate(p(-86 - 13 * y - 7 * abs(x) * -1 * 0.6, 196 - 40 * y, x * (24 + 4 * y)), W.unit(f + u * 0.3), u, (22 + 4 * y, 12, 38), RUBY)


def elephant(w):
    """She is new."""
    o, t = round_(2.2)
    c = o * 790 + AXIS * 660
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "elephant"
    ball_of(w, c, 122, u, JADE, 37, 14)
    for e in (-1, 1):
        n = W.unit(s * e * 0.35 + f)
        for r, m in ((36, 7), (78, 14), (118, 20)):
            w.ring(p(-20, 20, e * 218), n, r, 38, 13, m, JADE if r != 78 else GOLD, face="axis", fill=0.94)
        n = W.unit(f + s * e * 0.55 + u * 0.35)
        w.ring(c + n * 142, n, 24, 15, 14, 11, GOLD, fill=0.95)
        w.ring(c + n * 144, n, 8, 15, 13, 5, RUBY, fill=0.95)
        w.rod([p(104, -58, e * 58), p(150, -96, e * 70), p(196, -92, e * 74)], 28, 26, 36, GOLD, normal=s, taper=lambda x: 1 - 0.6 * x, fill=0.95)
    w.part = "trunk"
    pts = [p(116, -20), p(170, -70), p(188, -150), p(164, -226), p(196, -290), p(252, -300)]
    for i, (a_, b_) in enumerate(zip(pts, pts[1:])):
        limb(w, [a_, b_], 40 - 5 * i, JADE, 30)
    w.part = "match"
    q = pts[-1]
    w.rod([q - t * 90, q + t * 90], 16, 16, 40, W.BLUE, normal=u, fill=0.95)
    ball_of(w, q + t * 108, 20, u, RUBY, 15, 10)
    for k in range(6):
        g = math.tau * k / 6
        d = f * math.cos(g) + s * math.sin(g)
        w.rod([q + t * 118 + d * 20, q + t * 126 + d * 30 + u * 44, q + t * 126 + u * 104], 24, 10, 36, GOLD, normal=d, taper=lambda x: 1 - 0.6 * x, fill=0.94)


def clown(w):
    """He has his fingers in his ears."""
    o, t = round_(5.3)
    c = o * 775 + AXIS * 640
    p, f, u, s = loose(c, AXIS, -o)
    w = Big(w, c, 1.15)
    w.part = "clown"
    ball_of(w, c, 82, u, JADE, 29, 12)
    ball_of(w, p(98, -8), 26, u, RUBY, 18, 10)
    for e in (-1, 1):
        w.rod([p(84, 34, e * 14), p(86, 44, e * 34), p(74, 32, e * 54)], 13, 13, 22, RUBY, normal=f, fill=0.95)       # shut tight
        ball_of(w, p(-14, 34, e * 104), 48, u, GOLD, 24, 11)
        limb(w, [p(-6, -150, e * 90), p(6, -80, e * 170), p(10, -8, e * 128)], 22, GOLD, 28)
        w.ring(p(18, 6, e * 100), s, 21, 22, 14, 9, JADE, fill=0.95)
    w.rod([p(76, -46, -40), p(90, -36, 0), p(76, -46, 40)], 15, 13, 24, RUBY, normal=f, fill=0.95)
    w.part = "hat"
    turned(w, p(-6, 78), u, [(0, 52), (60, 34), (128, 6)], lambda x, q: RUBY if int(x * 5) % 2 else GOLD, course=26, pane=26, thick=11)


def kegs(w):
    """A little extra."""
    for k, f in enumerate((0.9, 1.55, 4.4)):
        o, t = round_(f)
        c = o * 640 + AXIS * -540
        w.part = "keg"
        turned(w, c - AXIS * 20, AXIS, [(0, 70), (60, 92), (120, 98), (180, 92), (240, 70)], lambda x, q: RUBY if x < 0.16 or x > 0.84 else GOLD, course=40, pane=42, thick=24)


def spring(w):
    """Nobody is meant to mention it."""
    w.part = "spring"
    w.rod([round_(g)[0] * 560 + AXIS * (-480 - 300 * g / (math.tau * 3)) * 1.0 for g in np.linspace(0, math.tau * 2.4, 120)], 26, 22, 66, JADE, normal=AXIS, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    elephant(w)
    zoltan(w)
    clown(w)
    fuse(w)
    kegs(w)
    spring(w)
    barrel(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if float(d @ AXIS) < 0.75]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "face", "helmet", "zoltan", "elephant", "trunk", "match", "clown", "hat", "cape", "fuse", "star", "keg")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.0, 3.75) * 700 + AXIS * 640, at(0.0, 1.35) * 420 + AXIS * 560, AXIS, 104),
    "zoltan": eye(at(0.0, 1.5) * 520 + AXIS * 760, AXIS * 760, AXIS, 92),
    "elephant": eye(at(0.0, 3.0) * 420 + AXIS * 600, at(0.0, 2.2) * 740 + AXIS * 560, AXIS, 96),
    "clown": eye(at(0.0, 4.7) * 480 + AXIS * 640, at(0.0, 5.3) * 775 + AXIS * 620, AXIS, 88),
    "stars": eye(at(0.0, 0.1) * 640 + AXIS * -120, at(0.0, 1.3) * 860 + AXIS * -30, AXIS, 100),
    "bottom": eye(at(0.0, 5.7) * 740 + AXIS * -250, at(0.0, 1.1) * 600 + AXIS * -560, AXIS, 100),
    "above": eye(at(0.0, 5.0) * 330 + AXIS * 1110, at(0.0, 2.0) * 200 + AXIS * 300, AXIS, 100),
}
PARTS = {"membrane": "Masonry", "nucleus": "Windings", "cytoplasm": ("Splinter", "clumps"), "sky": "Coal"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hobby", "element": "Mass", "count": 4},
    {"species": "Hornet", "element": "Time", "count": 4},
    {"species": "Kingfisher", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
