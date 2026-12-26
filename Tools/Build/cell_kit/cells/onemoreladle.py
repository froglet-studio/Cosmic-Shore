"""A sauna in a barrel, where nobody will be the first to leave."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "onemoreladle"
SEED = 839
NAME = "One More Ladle"
DESCRIPTION = "A sauna, made out of a barrel, by a lake, in the snow. There are four of them in it, and it was only going to be ten minutes. The one on the left thinks that it is quite cool in here really. The one on the right has agreed, and put on another ladle. None of them can see the others, or their own feet. The door is open, to let the moose in, and the moose has changed its mind."
ORIGIN = {
    "maker": "sixty staves and three hoops, and it used to hold herring",
    "today": "the core of a cell is a bright place to warm your wings; this one has been overdone",
    "needs": "a core made of hot stones, steam to fly in, and somebody at the door",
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


LO, HI = -640.0, 640.0
LONG = _x                                                       # the barrel lies on its side
STONES = W.fibonacci(34)

def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def bulge(x):
    return 860.0 - 0.00020 * x * x


def glass(z):
    return 850.0


def hoop(q, x, r=None):
    """Round the barrel: nought is the floor, and it goes up both sides."""
    o = -AXIS * math.cos(q) + _y * math.sin(q)
    return o * (r or bulge(x)) + LONG * x


def barrel(w):
    n = 46
    for j in range(n):
        q = math.tau * (j + 0.5) / n
        o = -AXIS * math.cos(q) + _y * math.sin(q)
        t = AXIS * math.sin(q) + _y * math.cos(q)
        for i in range(9):
            x = -640 + 160 * i + (80 if j % 2 else 0)
            if x > 660:
                continue
            up = abs(q - math.pi) < 0.26
            if up and abs(x) > 230 and abs(x) < 520:
                continue                                        # two vents, for the steam
            w.part = "stave"
            r = bulge(x)
            w.plate(o * r + LONG * x, W.unit(o + LONG * 0.0004 * x), LONG, (math.tau * r / n * 0.91, 15, 150), W.BLUE)
    w.part = "hoop"
    for x in (-600, -200, 200, 600):
        m = 44
        for j in range(m):
            q = math.tau * j / m
            r = bulge(x) - 22
            w.plate(hoop(q, x, r), -AXIS * math.cos(q) + _y * math.sin(q), LONG, (math.tau * r / m * 0.94, 17, 52), JADE)


def ends(w):
    for e in (-1, 1):
        w.part = "end"
        x = e * 716
        for i in range(-9, 10):
            y = i * 88
            h = math.sqrt(max(0, 835.0 ** 2 - y * y))
            m = int(2 * h / 150)
            for k in range(m):
                z = -h + 2 * h * (k + 0.5) / m
                if e > 0 and abs(y) < 215 and z < 260 and z > -640:
                    continue                                    # the door
                if e < 0 and math.hypot(y, z - 210) < 210:
                    continue                                    # a round window
                if math.sqrt(x * x + y * y + z * z) > 1160:
                    continue
                w.plate(LONG * x + _y * y + AXIS * z, LONG, AXIS, (82, 15, 2 * h / m * 0.94), W.BLUE)
    w.part = "frame"
    w.ring(LONG * -704 + AXIS * 210, LONG, 222, 34, 34, 22, GOLD, fill=0.94)
    for y in (-232, 232):
        w.rod([LONG * 704 + _y * y + AXIS * z for z in np.linspace(-640, 280, 13)], 36, 34, 66, GOLD, normal=LONG, fill=0.94)
    w.rod([LONG * 704 + _y * y + AXIS * 288 for y in np.linspace(-240, 240, 8)], 36, 34, 62, GOLD, normal=LONG, fill=0.94)


def moose(w):
    """It has changed its mind."""
    c = LONG * 800 + AXIS * -240
    p, f, u, s = loose(c, AXIS, -LONG)
    w = Big(w, c, 1.75)
    w.part = "moose"
    limb(w, [p(-110, -30), p(-50, 20), p(0, 70)], 52, GOLD, 32)
    ball_of(w, p(16, 104), 48, u, GOLD, 25, 12)
    limb(w, [p(40, 92), p(104, 62)], 35, GOLD, 28)
    ball_of(w, p(120, 56), 39, u, JADE, 21, 11)
    for e in (-1, 1):
        n = W.unit(f * 0.75 + s * e * 0.62 + u * 0.5)
        w.ring(p(16, 104) + n * 62, n, 16, 13, 12, 9, JADE, fill=0.95)
        w.ring(p(16, 104) + n * 64, n, 5, 13, 11, 4, RUBY, fill=0.95)
        w.part = "antler"
        w.rod([p(0, 140, e * 26), p(-8, 158, e * 70), p(-10, 184, e * 116)], 24, 20, 30, RUBY, normal=f, fill=0.95)
        for k in range(4):
            b_ = p(-9, 172 + 5 * k, e * (78 + 24 * k))
            w.rod([b_, b_ + u * (68 - 5 * k) + s * e * (6 + 13 * k)], 23, 14, 30, RUBY, normal=f, taper=lambda x: 1 - 0.55 * x, fill=0.95)
        w.part = "moose"
        w.rod([p(-6, 112, e * 44), p(-16, 118, e * 86)], 26, 11, 22, GOLD, normal=f, taper=lambda x: 1 - 0.6 * x, fill=0.95)


def benches(w):
    w.part = "bench"
    for e in (-1, 1):
        for k in range(4):
            for i in range(7):
                w.plate(LONG * (-510 + 170 * i) + _y * e * (560 + 46 * k) + AXIS * -330, AXIS, LONG, (41, 17, 160), JADE if k % 2 else W.BLUE)


def sitter(w, x, e, k):
    """Quite cool in here, really."""
    c = LONG * x + _y * e * 640 + AXIS * -318
    p, f, u, s = loose(c, AXIS, -_y * e)
    w = Big(w, c, 1.75)
    w.part = "sitter"
    skin = GOLD
    turned(w, p(-8, 0), u, [(0, 62), (50, 70), (100, 52), (126, 26)], lambda x_, q: (JADE, RUBY)[k % 2] if x_ < 0.40 else skin, course=25, pane=29, thick=12)
    h = p(-4, 176)
    ball_of(w, h, 50, u, skin, 23, 12)
    for g in (-1, 1):
        w.rod([h + f * 60 + s * g * 10 + u * 8, h + f * 57 + s * g * 32 + u * (6 if k % 2 else 12)], 9, 11, 19, RUBY, normal=f, fill=0.95)       # shut
        limb(w, [p(20, 14, g * 30), p(84, 18, g * 34), p(92, -76, g * 34)], 17, skin, 26)
        w.plate(p(108, -90, g * 34), u, f, (32, 20, 62), skin)
        if not (k == 2 and g > 0):
            limb(w, [p(0, 104, g * 62), p(34, 56, g * 82), p(76, 34, g * 40)], 14, skin, 25)
    if k % 2:                                                   # a beard
        for g in range(-2, 3):
            w.rod([h + f * 46 - u * 24 + s * g * 14, h + f * 52 - u * (84 - 9 * abs(g)) + s * g * 9], 16, 13, 27, JADE, normal=f, fill=0.95)
    else:
        w.rod([h + f * 58 - u * 21 - s * 16, h + f * 60 - u * 21 + s * 16], 9, 11, 17, RUBY, normal=f, fill=0.95)
    turned(w, h + u * 30, u, [(0, 53), (20, 54), (62, 20)], lambda x_, q: (RUBY, JADE, RUBY, GOLD)[k], course=21, pane=25, thick=11)   # a felt hat
    if k == 2:                                                  # and another ladle
        limb(w, [p(0, 104, 62), p(34, 150, 92), p(40, 210, 74)], 14, skin, 25)
        w.part = "ladle"
        w.rod([p(14, 206, 72), p(48, 300, 62)], 14, 14, 32, JADE, normal=u, fill=0.95)
        turned(w, p(58, 292, 60), u, [(0, 20), (34, 33)], lambda x_, q: JADE, course=17, pane=20, thick=10)
        for m in range(5):
            ball_of(w, p(78 + 5 * m, 276 - 13 * m, 60), 9, u, W.BLUE, 9, 7)


def pail(w):
    c = LONG * 430 + _y * -430 + AXIS * -690
    w.part = "pail"
    turned(w, c, AXIS, [(0, 90), (150, 106)], lambda x, q: GOLD if 0.35 < x < 0.62 else JADE, course=38, pane=36, thick=14)


def steam(w):
    """None of them can see the others."""
    w.part = "steam"
    for k in range(18):
        g0 = k * 2.39996
        d = at(0.75 + 0.5 * ((k * 0.618) % 1), g0)
        pts = []
        for i in range(13):
            q = d * 462 + AXIS * 31 * i
            q = q + (W.tangent_pair(AXIS)[0] * math.cos(g0 + i * 0.75) + W.tangent_pair(AXIS)[1] * math.sin(g0 + i * 0.75)) * (8 + 7 * i)
            if abs(float(q @ _y)) ** 2 + float(q @ AXIS) ** 2 > 800 ** 2:
                break
            pts.append(q)
        w.rod(pts, 24, 13, 38, W.BLUE if k % 3 else JADE, normal=d, taper=lambda x: 0.5 + math.sin(math.pi * min(1, max(0, x))) * 0.6, fill=0.86)


def stones(w):
    """It is the warmest thing for eleven miles."""
    w.part = "stone"
    for i, d in enumerate(STONES):
        r = 118 + 16 * ((i * 0.618) % 1)
        g = (i * 0.381966) % 1
        tone = RUBY if g < 0.5 else GOLD if g < 0.85 else W.BLUE
        q = W.tangent_pair(d)[0]
        k = r / 126
        v = np.cross(d, q)
        for m, (h, side) in enumerate(((20, 196), (58, 178), (94, 118))):       # solid all through
            a_ = i + m * math.pi / 4
            e1 = q * math.cos(a_) + v * math.sin(a_)
            e2 = np.cross(d, e1)
            for x in (-1, 1):
                for y in (-1, 1):
                    w.plate(d * (446 + h * k) + (e1 * x + e2 * y) * side * k / 4, d, e2, (side * k / 2 - 5, 33 * k, side * k / 2 - 5), tone)


def cut(d, more=0.0):
    return False


def build(w):
    moose(w)
    for k, (x, e) in enumerate(((-300, -1), (230, -1), (-250, 1), (290, 1))):
        sitter(w, x, e, k)
    stones(w)
    pail(w)
    benches(w)
    steam(w)
    ends(w)
    barrel(w)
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
    Q.first(w, "ladle", "moose", "antler", "sitter", "stone", "pail", "steam", "frame", "hoop")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(LONG * -650 + AXIS * 250 + _y * 250, LONG * 400 + AXIS * -30 - _y * 60, AXIS, 108),
    "moose": eye(LONG * 440 + _y * -250 + AXIS * 420, LONG * 770 + AXIS * -60, AXIS, 96),
    "right": eye(_y * -60 + LONG * -620 + AXIS * -160, _y * 640 + LONG * -120 + AXIS * -150, AXIS, 96),
    "left": eye(LONG * 610 + _y * -130 + AXIS * -160, _y * -640 + LONG * 60 + AXIS * -150, AXIS, 96),
    "ladle": eye(LONG * -560 + _y * 330 + AXIS * 120, LONG * -210 + _y * 560 + AXIS * -60, AXIS, 92),
    "steam": eye(LONG * -520 + _y * -420 + AXIS * 330, AXIS * 520, AXIS, 100),
    "door": eye(LONG * 560 + AXIS * -500 + _y * 120, LONG * -300 + AXIS * 130, AXIS, 104),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Snowflake", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Bear", "element": "Mass", "count": 4},
    {"species": "Armadillo", "element": "Time", "count": 3},
    {"species": "BarnOwl", "element": "Charge", "count": 4},
    {"species": "Salamander", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
