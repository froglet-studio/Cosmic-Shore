"""A schoolroom, when nobody is supposed to be moving."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "eyesfront"
SEED = 797
NAME = "Eyes in the Back of Her Head"
DESCRIPTION = "A schoolroom, on a warm afternoon, with the globe in the middle of it. Miss has turned round to write on the board. Within a second there are six paper darts in the air, and somebody has let the frog out, and one boy is asleep, and he is the only one who will not be in trouble. They have been told about Miss. They thought that it was a thing people say."
ORIGIN = {
    "maker": "built for two hundred, with high windows, so that nobody could see the river",
    "today": "the core of a cell is a small world; this one is a picture of a large one",
    "needs": "land and sea on the core, and somebody to keep order",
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


FRONT = 1.3
LO, HI = -460.0, 560.0


def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def glass(z):
    return 1000.0


def land(d):
    """As far as anybody in this room could tell you."""
    x, y, z = float(d @ _x), float(d @ _y), float(d @ AXIS)
    return math.sin(3.1 * x + 1.3 * z) + math.sin(2.7 * y - 2.1 * x + 0.8) + 0.7 * math.sin(4.3 * z + 1.9 * y) > 0.12


def room_(w):
    zs = np.linspace(-560, 600, 18)
    for k in range(17):
        z = (zs[k] + zs[k + 1]) / 2
        n = 60
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            x = abs(around(f, FRONT))
            if 8 <= k <= 15 and x > 0.8 and (j // 5) % 2:
                continue                                        # high windows
            o, t = round_(f)
            w.part = "dado" if k == 5 else "wall"
            w.plate(o * 1000 + AXIS * z, o, t, (63, 14, math.tau * 1000 / n * 0.93), RUBY if k == 5 else W.BLUE)
    w.part = "boards"
    for i in range(8):
        r = 490 + 64 * i
        n = int(round(math.tau * r / 150))
        for j in range(n):
            o, t = round_(math.tau * (j + 0.5 * (i % 2)) / n)
            w.plate(o * r + AXIS * -576, AXIS, t, (59, 13, math.tau * r / n * 0.94), W.BLUE)


def globe(w):
    """It goes round if you push it. Do not push it."""
    w.part = "stand"
    ax = W.unit(AXIS * 0.92 + _x * 0.40)
    v = W.unit(np.cross(ax, _y))
    w.rod([ax * 520 * math.cos(g) + v * 520 * math.sin(g) for g in np.linspace(-0.12, math.pi + 0.12, 30)], 46, 20, 58, GOLD, normal=_y, fill=0.95)
    for e in (-1, 1):
        w.rod([ax * e * 462, ax * e * 560], 26, 26, 40, GOLD, normal=_y, fill=0.95)
    w.rod([v * 530 - AXIS * 90, v * 545 - AXIS * 330, v * 420 - AXIS * 545], 44, 34, 56, GOLD, normal=_y, fill=0.95)


def board(w):
    c0, t0 = round_(FRONT)
    q = lambda x, y, r=968: round_(FRONT + x / 985)[0] * r + AXIS * (155 + y)
    w.part = "frame"
    for a_, b_ in (((-490, -250), (490, -250)), ((490, -250), (490, 250)), ((490, 250), (-490, 250)), ((-490, 250), (-490, -250))):
        n = 16 if a_[1] == b_[1] else 8
        w.rod([q(a_[0] + (b_[0] - a_[0]) * k / n, a_[1] + (b_[1] - a_[1]) * k / n) for k in range(n + 1)], 34, 26, 58, GOLD, normal=c0, fill=0.95)
    w.part = "chalk"                                            # it is nearly right
    draw = lambda ps, closed=False: w.rod([q(250 - 1.06 * x, 1.5 * y - 30, 962) for x, y in ps], 34, 16, 46, JADE, normal=c0, fill=0.95, closed=closed)
    two = lambda x: draw([(x + 52, 70), (x + 30, 108), (x - 20, 108), (x - 50, 74), (x - 30, 30), (x + 44, -52), (x + 50, -62), (x - 56, -62)])
    two(390); two(150)
    draw([(300, 20), (232, 20)]); draw([(266, 66), (266, 38)]); draw([(266, 2), (266, -26)])
    draw([(62, 38), (0, 38)]); draw([(62, 2), (0, 2)])
    draw([(-130, 106), (-52, 106), (-48, 34), (-104, 36), (-136, 0), (-120, -48), (-76, -64), (-40, -46)])


def miss(w):
    """They thought it was a thing people say."""
    o, t = round_(FRONT - 0.40)
    c = o * 850 + AXIS * -190
    p, f, u, s = loose(c, AXIS, o + t * 0.35)                   # she has her back to you
    w = Big(w, c, 1.5)
    w.part = "miss"
    turned(w, p(0, -236), u, [(0, 110), (90, 84), (190, 56), (260, 66), (312, 30)], lambda x, q: RUBY, course=32, pane=32, thick=12)
    limb(w, [p(0, 40, 62), p(60, 90, 70), p(84, 178, 58)], 17, RUBY, 26)
    limb(w, [p(0, 40, -62), p(-10, -30, -110), p(-6, -70, -60)], 17, RUBY, 26)
    ball_of(w, p(90, 196, 54), 20, u, JADE, 14, 9)
    w.rod([p(100, 200, 50), p(116, 224, 48)], 12, 12, 20, JADE, normal=u, fill=0.95)
    h = p(0, 128)
    ball_of(w, h, 56, u, GOLD, 25, 12)
    ball_of(w, h + u * 74, 32, u, RUBY, 20, 11)                 # a bun
    w.part = "eyes"
    for e in (-1, 1):
        n = W.unit(-f + s * e * 0.42 + u * 0.05)
        w.ring(h + n * 72, n, 21, 14, 13, 11, JADE, fill=0.95)
        w.ring(h + n * 74, n, 7, 14, 12, 5, RUBY, fill=0.95)
        w.rod([h + W.unit(-f + s * e * 0.18 + u * 0.42) * 74, h + W.unit(-f + s * e * 0.75 + u * 0.60) * 74], 15, 12, 24, RUBY, normal=f, fill=0.95)


def pupil(w, f0, r, mood, k):
    o, t = round_(f0)
    c = o * r + AXIS * -560
    p, f, u, s = loose(c, AXIS, round_(FRONT)[0] * 900 - o * r)
    w = Big(w, c, 1.3)
    coat, hair = (JADE, GOLD, RUBY)[k % 3], (RUBY, JADE, GOLD)[k % 3]
    w.part = "desk"
    for z in range(-2, 3):
        w.plate(p(66, 108, z * 40), W.unit(u - f * 0.12), f, (37, 13, 84), W.BLUE)
    for e in (-1, 1):
        w.rod([p(70, 98, e * 82), p(70, 0, e * 82)], 14, 14, 40, W.BLUE, normal=f, fill=0.95)
    w.part = "pupil"
    turned(w, p(-34, 56), u, [(0, 44), (60, 50), (104, 26)], lambda x, q: coat, course=26, pane=26, thick=11)
    asleep = mood == "asleep"
    h = p(36, 150) if asleep else p(-28, 206)
    ball_of(w, h, 40, u, GOLD if coat != GOLD else JADE, 21, 11)
    ball_of(w, h - f * 9 + u * 10, 47, u, hair, 22, 11, skip=lambda x: float(x @ f) > 0.15 and float(x @ u) < 0.62)
    for e in (-1, 1):
        if asleep:
            w.rod([h + f * 48 + s * e * 8, h + f * 48 + s * e * 26], 7, 10, 16, RUBY, normal=f, fill=0.95)
            limb(w, [p(-20, 140, e * 50), p(30, 126, e * 74), p(70, 126, e * 20)], 12, coat, 22)
        else:
            w.ring(h + W.unit(f + s * e * 0.38 + u * 0.1) * 50, W.unit(f + s * e * 0.38), 12, 11, 10, 7, RUBY if coat != RUBY else JADE, fill=0.95)
    if mood == "up":                                            # please Miss
        limb(w, [p(-30, 146, 48), p(-20, 210, 74), p(-10, 296, 70)], 12, coat, 22)
        limb(w, [p(-30, 146, -48), p(20, 128, -60), p(60, 128, -20)], 12, coat, 22)
    elif mood == "throw":
        limb(w, [p(-30, 146, 48), p(-50, 200, 82), p(6, 244, 84)], 12, coat, 22)
        limb(w, [p(-30, 146, -48), p(20, 128, -60), p(60, 128, -20)], 12, coat, 22)


def class_(w):
    for k, (x, r, mood) in enumerate(((1.45, 700, "throw"), (1.95, 850, "up"), (2.45, 690, "throw"), (3.0, 850, "asleep"), (-2.6, 690, "up"), (-2.05, 850, "throw"), (-1.55, 690, "throw"))):
        pupil(w, FRONT + x, r, mood, k)


def darts(w):
    """Within a second."""
    w.part = "dart"
    for k in range(9):
        g = FRONT + 0.9 + 0.56 * k
        o, t = round_(g)
        c = o * (590 + 80 * (k % 4)) + AXIS * (150 + 230 * ((k * 0.618) % 1))
        go = W.unit(round_(FRONT - 0.4)[0] * 850 - c + AXIS * (60 * (-1) ** k) + t * 200)
        up = W.unit(AXIS + t * 0.4 * (-1) ** k)
        s = W.unit(np.cross(up, go))
        n = np.cross(go, s)
        tone = (JADE, GOLD)[k % 2]
        for e in (-1, 1):
            for i in range(5):
                w.plate(c + go * (90 - 44 * i) + s * e * (8 + 10 * i), W.unit(n + s * e * 0.18), go, (12 + 20 * i, 9, 41), tone)
        for i in range(4):
            w.plate(c + go * (60 - 44 * i) - n * (12 + 4 * i), s, go, (18 + 8 * i, 8, 41), tone)


def desk(w):
    """And an apple, and the frog."""
    o, t = round_(FRONT + 0.52)
    c = o * 760 + AXIS * -400
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "bigdesk"
    for z in range(-3, 4):
        for x in range(-1, 2):
            w.plate(p(52 * x, 0, z * 50), u, f, (47, 15, 49), GOLD)
        for y in range(3):
            w.plate(p(82, -34 - 48 * y, z * 50), f, u, (47, 14, 45), GOLD if (z + y) % 2 else RUBY)
    w.part = "apple"
    ball_of(w, p(10, 56, 110), 42, u, RUBY, 24, 11, tall=0.9)
    w.rod([p(10, 92, 110), p(16, 122, 114)], 10, 10, 20, GOLD, normal=f, fill=0.95)
    w = Big(w, p(6, 14, -60), 1.5)
    w.part = "frog"
    ball_of(w, p(0, 60, -60), 48, u, JADE, 24, 12, tall=0.8)
    for e in (-1, 1):
        ball_of(w, p(24, 104, -60 + e * 26), 19, u, JADE, 14, 9)
        w.ring(p(46, 108, -60 + e * 26), f, 9, 12, 10, 6, RUBY, fill=0.95)
        limb(w, [p(-10, 40, -60 + e * 46), p(-30, 66, -60 + e * 88), p(6, 18, -60 + e * 80), p(40, 14, -60 + e * 92)], 12, JADE, 22)
        limb(w, [p(30, 40, -60 + e * 30), p(56, 14, -60 + e * 34)], 9, JADE, 18)
    w.rod([p(50, 60, -60 - 26), p(56, 54, -60), p(50, 60, -60 + 26)], 9, 11, 18, GOLD, normal=f, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    miss(w)
    desk(w)
    class_(w)
    darts(w)
    globe(w)
    board(w)
    room_(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR + (4 if land(d) else -8)), d, W.unit(np.cross(AXIS, d)), (60, 20 if land(d) else 8, math.tau * math.cos(la) * FLOOR / n * 0.93), JADE if land(d) else W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "eyes", "miss", "frog", "apple", "pupil", "dart", "chalk", "stand", "frame")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


M_ = round_(FRONT - 0.40)[0]
SHOTS = {
    "whole": eye(at(0.0, FRONT + 2.85) * 880 + AXIS * 430, at(0.0, FRONT) * 560 + AXIS * -60, AXIS, 104),
    "miss": eye(at(0.0, FRONT - 0.75) * 480 + AXIS * 220, M_ * 850 + AXIS * -40, AXIS, 94),
    "board": eye(at(0.0, FRONT + 0.1) * 470 + AXIS * 330, at(0.0, FRONT) * 985 + AXIS * 130, AXIS, 100),
    "class": eye(at(0.0, FRONT + 1.2) * 780 + AXIS * -110, at(0.0, FRONT + 2.4) * 700 + AXIS * -330, AXIS, 98),
    "asleep": eye(at(0.0, FRONT + 2.62) * 640 + AXIS * -230, at(0.0, FRONT + 3.0) * 850 + AXIS * -370, AXIS, 90),
    "frog": eye(at(0.0, FRONT + 0.75) * 560 + AXIS * -190, at(0.0, FRONT + 0.52) * 760 + AXIS * -340, AXIS, 90),
    "darts": eye(at(0.0, FRONT - 1.2) * 800 + AXIS * 430, at(0.0, FRONT - 2.4) * 680 + AXIS * 130, AXIS, 100),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Dust", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Koala", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Siskin", "element": "Space", "count": 4},
    {"species": "Horsefly", "element": "Mass", "count": 3},
]
HIVES = []
