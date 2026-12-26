"""A barber's shop, half way through."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "littleoffthetop"
SEED = 733
NAME = "A Little off the Top"
DESCRIPTION = "A barber's shop, half way through. He asked for a little off the top. The barber was telling him about his sister, and it is a very good story, and it has a part that needs both hands. One side is finished. They have both just looked in the mirror. There is a lion waiting. He came in for a trim, and he had been looking forward to it, and he has remembered that he left something on the stove."
ORIGIN = {
    "maker": "opened by a barber whose father was a barber, and who has never been asked back twice",
    "today": "no cell has a core that is somebody's head",
    "needs": "a core with a face on one side of it, and hair on half of what is left",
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


FRONT = 1.2                                                     # where he is looking
LO, HI = -480.0, 480.0


def glass(z):
    return 1010.0


def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


POLES = [FRONT + x for x in (0.95, -0.95, 2.62, -2.62)]


def shop(w):
    """Tiles to the waist, windows over them."""
    zs = np.linspace(-560, 560, 15)
    for k in range(14):
        z = (zs[k] + zs[k + 1]) / 2
        n = 66
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2) * (k < 7)) / n
            x = around(f, FRONT)
            if abs(x) < 0.47 and -330 < z < 480:
                continue                                        # the mirror goes here
            pane = (j // 1) % 11
            if 7 <= k <= 11 and pane not in (0, 1):
                continue                                        # and a window here, and here
            o, t = round_(f)
            w.part = "band" if k in (6, 12) else "wall"
            w.plate(o * 1010 + AXIS * z, o, t, (75, 14, math.tau * 1010 / n * 0.93), RUBY if k in (6, 12) else W.BLUE)


def mirror(w):
    """They have both just looked."""
    c0, t = round_(FRONT)
    q = lambda x, y: round_(FRONT + x / 985)[0] * 985 + AXIS * (75 + y)
    w.part = "frame"
    pts = [q(430 * abs(math.cos(g)) ** 0.6 * np.sign(math.cos(g)), 370 * abs(math.sin(g)) ** 0.6 * np.sign(math.sin(g))) for g in np.linspace(0, math.tau, 45)[:-1]]
    w.rod(pts, 44, 26, 58, GOLD, normal=c0, fill=0.95, closed=True)
    for i in range(0, 44, 4):                                   # the bulbs
        ball_of(w, pts[i] - W.unit(pts[i] - AXIS * float(pts[i] @ AXIS)) * 52, 25, AXIS, GOLD, 19, 9)
    w.part = "reflection"
    draw = lambda ps, wide, tone, closed=False: w.rod([q(x, y) for x, y in ps], wide, 14, 36, tone, normal=c0, fill=0.95, closed=closed)
    draw([(185 * math.cos(g), 205 * math.sin(g) - 40) for g in np.linspace(0, math.tau, 33)[:-1]], 24, JADE, True)
    for e in (-1, 1):
        draw([(e * 76 + 42 * math.cos(g), 2 + 46 * math.sin(g)) for g in np.linspace(0, math.tau, 13)[:-1]], 17, JADE, True)
        draw([(e * 76 + 11 * math.cos(g), 2 + 11 * math.sin(g)) for g in np.linspace(0, math.tau, 6)[:-1]], 15, RUBY, True)
        draw([(e * 40, 78), (e * 80, 96), (e * 122, 82)], 20, RUBY)
    draw([(48 * math.cos(g), -132 + 24 * math.sin(g)) for g in np.linspace(0, math.tau, 13)[:-1]], 17, RUBY, True)
    for k in range(8):                                          # one side of it
        g = math.pi / 2 + 0.05 + 0.23 * k
        a_, b_ = (190 * math.cos(g), 210 * math.sin(g) - 40), (290 * math.cos(g + 0.1), 316 * math.sin(g + 0.1) - 40)
        draw([a_, ((a_[0] + b_[0]) / 2 - 12, (a_[1] + b_[1]) / 2 + 16), b_], 25, GOLD)


def customer(w):
    """A little, he said."""
    F = lambda x, y, r=452: at(y, FRONT + x / max(0.4, math.cos(y))) * r
    w.part = "features"
    for e in (-1, 1):
        w.rod([F(e * 0.34 + 0.20 * math.cos(g), 0.16 + 0.23 * math.sin(g)) for g in np.linspace(0, math.tau, 19)[:-1]], 26, 20, 38, JADE, normal=F(e * 0.34, 0.16), fill=0.95, closed=True)
        w.rod([F(e * 0.33 + 0.055 * math.cos(g), 0.16 + 0.06 * math.sin(g)) for g in np.linspace(0, math.tau, 8)[:-1]], 24, 20, 30, RUBY, normal=F(e * 0.34, 0.16), fill=0.95, closed=True)
        w.rod([F(e * (0.14 + 0.42 * t), 0.53 + 0.06 * math.sin(math.pi * t), 458) for t in np.linspace(0, 1, 6)], 36, 26, 36, RUBY, normal=F(e * 0.34, 0.5), fill=0.95)
    w.rod([F(0.17 * math.cos(g), -0.46 + 0.11 * math.sin(g)) for g in np.linspace(0, math.tau, 15)[:-1]], 26, 20, 34, RUBY, normal=F(0, -0.46), fill=0.95, closed=True)
    ball_of(w, F(0, -0.12, 474), 46, AXIS, JADE, 25, 12)
    for e in (-1, 1):                                           # ears
        d = at(0.0, FRONT + e * 1.45)
        w.ring(d * 492, W.unit(at(0, FRONT) * 0.8 + d * 0.3), 60, 26, 24, 13, JADE, fill=0.95)
    w.part = "hair"
    for i, d in enumerate(W.fibonacci(170)):
        la = math.asin(float(d @ AXIS))
        x = around(math.atan2(float(d @ _y), float(d @ _x)), FRONT)
        if la < 0.0 or (abs(x) < 1.15 and la < 0.72) or (abs(abs(x) - 1.45) < 0.3 and la < 0.3):
            continue
        s = np.cross(AXIS, at(0, FRONT))
        if float(d @ s) > 0.06:                                 # finished
            if i % 2:
                w.plate(d * 458, d, W.tangent_pair(d)[0], (20, 30, 20), GOLD)
            continue
        curl = W.unit(np.cross(d, AXIS) + 0.3 * at(0, FRONT))
        tall = 150 + 60 * ((i * 0.618) % 1)
        w.rod([d * 450, d * (450 + tall * 0.5) + curl * 12, d * (450 + tall) + curl * 56, d * (450 + tall * 0.92) + curl * 104], 40, 24, 42, GOLD, normal=curl, taper=lambda t: 1 - 0.5 * t, fill=0.94)


def cape(w):
    w.part = "cape"
    for k in range(9):
        t = (k + 0.5) / 9
        r = 300 + 560 * t
        z = -470 - 215 * t ** 1.3
        n = 40
        for j in range(n):
            f = math.tau * j / n
            o, a_ = round_(f)
            fold = 26 * t * math.sin(10 * f)
            tone = (RUBY, W.BLUE, JADE, W.BLUE)[j % 4]
            w.plate(o * (r + 8) + AXIS * (z + fold), W.unit(AXIS + o * 0.42), o, (math.tau * r / n * 0.92, 14, 62), tone)


def poles(w):
    """Down one and up the next."""
    for i, f in enumerate(POLES):
        o, _t = round_(f)
        c = o * 800
        w.part = "pole"
        for tone, turn in ((RUBY, 0.0), (JADE, math.pi)):
            for k in range(46):
                g = turn + 0.29 * k
                q = round_(g)[0]
                tang = W.unit(round_(g)[1] * 92 * 0.29 + AXIS * 17.4)
                w.plate(c + q * 92 + AXIS * (-400 + 17.4 * k), q, tang, (62, 12, 29), tone)
        w.part = "cap"
        for z in (-440, 432):
            w.ring(c + AXIS * z, AXIS, 112, 34, 18, 20, GOLD, fill=0.95)
        ball_of(w, c + AXIS * 510, 58, AXIS, GOLD, 30, 12)


def barber(w):
    """It is a very good story."""
    o, t = round_(FRONT + 1.86)
    c = o * 790 + AXIS * 130
    p, f, u, s = loose(c, AXIS, -o + t * -0.2)
    w = Big(w, c, 1.25)
    w.part = "barber"
    ball_of(w, c, 96, u, JADE, 31, 13)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.42 + u * 0.22)
        w.ring(c + n * 116, n, 24, 15, 14, 11, GOLD, fill=0.95)
        w.ring(c + n * 118, n, 7, 15, 13, 5, RUBY, fill=0.95)
        w.rod([p(112, -30, e * 8), p(118, -44, e * 52), p(104, -26, e * 104), p(92, 10, e * 128), p(96, 26, e * 106)], 34, 24, 30, RUBY, normal=f, taper=lambda x: 1 - 0.55 * x, fill=0.95)
        ball_of(w, p(-4, -4, e * 104), 24, u, JADE, 18, 10)
    ball_of(w, p(112, -4), 22, u, RUBY, 17, 10)
    w.part = "coat"
    turned(w, p(-8, -330), u, [(0, 170), (90, 140), (180, 112), (214, 58)], lambda x, q: W.BLUE if int(math.degrees(q) / 30) % 2 else GOLD, course=44, pane=46, thick=13)
    w.part = "sleeve"
    limb(w, [p(10, -150, 118), p(90, -96, 190), p(190, 20, 176)], 34, GOLD, 34)
    limb(w, [p(10, -150, -118), p(60, -60, -214), p(110, 60, -224)], 34, GOLD, 34)
    w.part = "hand"
    ball_of(w, p(206, 40, 172), 38, u, JADE, 23, 12)
    ball_of(w, p(118, 88, -226), 38, u, JADE, 23, 12)
    for k in range(4):
        w.rod([p(124, 116, -200 - 18 * k), p(130, 160, -186 - 26 * k)], 13, 13, 24, JADE, normal=f, fill=0.95)


def scissors(w):
    """Snip."""
    o, t = round_(FRONT + 1.75)
    c = o * 400 + AXIS * 640
    f = W.unit(at(0, FRONT) * 0.9 + t * 0.3 - AXIS * 0.05)
    n = W.unit(AXIS - f * float(AXIS @ f))
    s = np.cross(n, f)
    w.part = "scissors"
    for e in (-1, 1):
        g = W.unit(f + s * e * 0.34)
        h = W.unit(-f + s * e * 0.42)
        w.rod([c + g * 20, c + g * 330], 58, 18, 48, JADE, normal=n, taper=lambda x: 1 - 0.75 * x, fill=0.95)
        w.rod([c + h * 20, c + h * 130], 34, 20, 40, JADE, normal=n, fill=0.95)
        w.ring(c + h * 200, n, 68, 32, 24, 14, RUBY, fill=0.95)
    w.ring(c + n * 22, n, 17, 18, 18, 7, GOLD, fill=0.95)


def comb(w):
    o, t = round_(FRONT + 0.9)
    c = at(0.95, FRONT - 1.0) * 760
    out = W.unit(c)
    g = W.unit(np.cross(out, AXIS))
    d = np.cross(g, out)
    w.part = "comb"
    w.rod([c - g * 230, c + g * 230], 46, 20, 46, RUBY, normal=d, fill=0.95)
    for k in range(18):
        w.rod([c + g * (-217 + 25.5 * k) - out * 26, c + g * (-217 + 25.5 * k) - out * 138], 13, 15, 40, RUBY, normal=d, fill=0.95)


def snippings(w):
    """Most of it."""
    w.part = "snip"
    s = np.cross(AXIS, at(0, FRONT))
    for k in range(34):
        d = W.unit(s * 1.0 + 0.95 * W.fibonacci(34)[k])
        c = d * (560 + 300 * ((k * 0.618) % 1))
        if float(c @ AXIS) < -380:
            continue
        g = W.tangent_pair(d)
        w.rod([c + g[0] * 46 * math.cos(x) + g[1] * 46 * math.sin(x) + d * 16 * x for x in np.linspace(0, 4.2, 7)], 24, 14, 30, GOLD, normal=d, taper=lambda t: 1 - 0.5 * t, fill=0.94)


def lion(w):
    """He has left something on the stove."""
    o, t = round_(FRONT - 1.62)
    c = o * 850 + AXIS * 20
    p, f, u, s = loose(c, AXIS, -o)
    w = Big(w, c, 1.2)
    w.part = "mane"
    for r, m, x in ((112, 15, 0), (158, 20, -26), (196, 25, -56)):
        w.ring(p(x, 0), f, r, 44, 22, m, RUBY, face="axis", fill=0.9)
    w.part = "lion"
    ball_of(w, p(6, 0), 84, u, GOLD, 29, 12)
    ball_of(w, p(84, -26), 38, u, JADE, 21, 11)
    w.ring(p(122, -14), f, 13, 14, 13, 7, RUBY, fill=0.95)
    w.ring(p(116, -54), f, 11, 12, 11, 6, RUBY, fill=0.95)
    for e in (-1, 1):
        w.ring(p(88, 28, e * 38), W.unit(f + s * e * 0.3), 20, 14, 13, 10, JADE, fill=0.95)
        w.ring(p(90, 28, e * 38), W.unit(f + s * e * 0.3), 6, 14, 12, 5, RUBY, fill=0.95)
        ball_of(w, p(-6, 92, e * 74), 24, u, GOLD, 18, 10)
        limb(w, [p(0, -170, e * 66), p(80, -210, e * 74), p(110, -300, e * 70)], 30, GOLD, 30)
        limb(w, [p(20, -110, e * 84), p(70, -160, e * 60), p(100, -150, e * 20)], 21, GOLD, 28)
    turned(w, p(-10, -230), u, [(0, 76), (70, 92), (130, 66)], lambda x, q: GOLD, course=34, pane=34, thick=12)
    w.part = "chair"
    for y in range(3):
        for z in range(-2, 3):
            w.plate(p(-104, -60 - 58 * y, 56 * z), f, u, (52, 16, 54), RUBY)
    for y in range(3):
        for z in range(-2, 3):
            w.plate(p(-70 + 52 * y, -252, 56 * z), u, f, (52, 16, 48), RUBY)


def shelf(w):
    """Things that smell of other things."""
    w.part = "shelf"
    fs = [FRONT + math.pi + 0.55 + 0.112 * k for k in range(8)]
    w.rod([round_(g)[0] * 945 + AXIS * -92 for g in np.linspace(fs[0] - 0.08, fs[-1] + 0.08, 14)], 88, 15, 60, W.BLUE, normal=AXIS, fill=0.95)
    w.part = "bottle"
    for k, g in enumerate(fs):
        q = round_(g)[0] * 945 + AXIS * -78
        tone = (JADE, GOLD, RUBY)[k % 3]
        shape = ([(0, 34), (90, 38), (120, 14), (168, 13)], [(0, 40), (50, 46), (100, 22), (140, 12), (190, 20)], [(0, 30), (130, 30), (150, 12), (180, 16)])[k % 3]
        turned(w, q, AXIS, shape, lambda x, y, tone=tone: tone, course=29, pane=28, thick=11)


def cut(d, more=0.0):
    return False


def build(w):
    customer(w)
    barber(w)
    lion(w)
    scissors(w)
    comb(w)
    mirror(w)
    snippings(w)
    poles(w)
    shelf(w)
    cape(w)
    shop(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if float(d @ AXIS) < -0.15 and angle(d, at(-0.3, FRONT)) > 0.8]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "features", "barber", "lion", "mane", "hair", "scissors", "hand", "sleeve", "comb", "reflection", "pole", "bottle")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


C_, L_ = round_(FRONT)
SHOTS = {
    "whole": eye(at(0.0, FRONT + 0.02) * 955 + AXIS * 190, AXIS * 60, AXIS, 106),
    "face": eye(at(0.0, FRONT + 0.12) * 900 + AXIS * 90, at(0.0, FRONT) * 300 + AXIS * 60, AXIS, 92),
    "mirror": eye(at(0.0, FRONT + 0.35) * 560 + AXIS * 330, at(0.0, FRONT) * 985 + AXIS * 75, AXIS, 92),
    "barber": eye(at(0.0, FRONT + 1.5) * 400 + AXIS * 430, at(0.0, FRONT + 1.86) * 790 + AXIS * 90, AXIS, 94),
    "lion": eye(at(0.0, FRONT - 1.22) * 520 + AXIS * 120, at(0.0, FRONT - 1.62) * 850 + AXIS * -30, AXIS, 94),
    "poles": eye(at(0.0, FRONT + 1.5) * 760 + AXIS * -120, at(0.0, FRONT + 2.35) * 800 + AXIS * 60, AXIS, 98),
    "above": eye(at(0.0, FRONT + 0.9) * 560 + AXIS * 900, at(0.0, FRONT + 3.4) * 200 + AXIS * 330, AXIS, 98),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Vespers", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "LeafInsect", "element": "Mass", "count": 4},
    {"species": "StickInsect", "element": "Time", "count": 2},
    {"species": "Porcupine", "element": "Charge", "count": 2},
    {"species": "Bee", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
