"""The windmill on a crazy golf course, with the ball in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "itwasgoingin"
SEED = 757
NAME = "It Was Going In"
DESCRIPTION = "The windmill on the seventh hole. The ball went in at the front on Thursday, exactly between two sails, and it was the best shot anybody in the family had ever hit. It has not come out at the back. They have put a hand in. They have put a club in. Dad has said that it counts. The gnome by the pond saw what happened, and he has been painted with that expression, so there is no telling."
ORIGIN = {
    "maker": "nailed together by the park, and painted every spring, over the paint",
    "today": "most cells are all inside or all outside; this one has a door at each end, and a garden",
    "needs": "a core with dimples, and a building round it that you can fly out of and look back at",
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
LO, HI = -360.0, 420.0


def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def glass(z):
    """A tower that leans in as it goes up."""
    return 800 - 0.17 * (z + 520)


def tower(w):
    """Boards."""
    zs = np.linspace(-520, 500, 19)
    for k in range(18):
        z = (zs[k] + zs[k + 1]) / 2
        r = glass(z)
        n = 48
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            o, t = round_(f)
            x = min(abs(around(f, FRONT)), abs(around(f, FRONT + math.pi)))
            if z < 40 and math.hypot(x / 0.42, max(0.0, z + 190) / 230.0) < 1:
                continue                                        # in here, and out there
            y = min(abs(around(f, FRONT + e * 1.57)) for e in (-1, 1))
            if math.hypot(y / 0.33, (z - 60) / 210.0) < 1:
                continue                                        # windows
            if (j * 7 + k * 5) % 23 == 0:
                continue                                        # a board short
            w.part = "stripe" if k in (3, 14) else "board"
            w.plate(o * r + AXIS * z, W.unit(o + AXIS * 0.17), t, (53, 14, math.tau * r / n * 0.93), RUBY if k in (3, 14) else W.BLUE)
    w.part = "arch"
    for g in (FRONT, FRONT + math.pi):
        pts = [round_(g + 0.45 * math.cos(x))[0] * (glass(-190 + 250 * math.sin(x)) + 12) + AXIS * (-190 + 250 * math.sin(x)) for x in np.linspace(0, math.pi, 17)]
        pts = [round_(g + 0.45)[0] * (glass(-480) + 12) + AXIS * -480, round_(g + 0.45)[0] * (glass(-330) + 12) + AXIS * -330] + pts + [round_(g - 0.45)[0] * (glass(-330) + 12) + AXIS * -330, round_(g - 0.45)[0] * (glass(-480) + 12) + AXIS * -480]
        w.rod(pts, 60, 32, 62, GOLD, normal=round_(g)[0], fill=0.95)
    for e in (-1, 1):
        pts = [round_(FRONT + e * 1.57 + 0.35 * math.cos(x))[0] * (glass(60 + 222 * math.sin(x)) + 8) + AXIS * (60 + 222 * math.sin(x)) for x in np.linspace(0, math.tau, 29)[:-1]]
        w.rod(pts, 36, 28, 58, GOLD, normal=round_(FRONT + e * 1.57)[0], fill=0.95, closed=True)


def cap(w):
    w.part = "cap"
    for k in range(8):
        la = 0.10 + 1.35 * (k + 0.5) / 8
        n = max(6, int(round(math.tau * 660 * math.cos(la) / 96)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            if k > 1 and int(f / math.tau * 12) % 3 == 0:
                continue                                        # the roof wants doing
            o, t = round_(f)
            c = o * 660 * math.cos(la) + AXIS * (520 + 400 * math.sin(la))
            go = W.unit(-o * 660 * math.sin(la) + AXIS * 400 * math.cos(la))
            w.plate(c, W.unit(np.cross(t, go)), t, (80, 14, math.tau * 660 * math.cos(la) / n * 0.93), RUBY)


def ball(w):
    """It is a perfectly good ball."""
    w.part = "dimple"
    for i, d in enumerate(W.fibonacci(74)):
        w.ring(d * 456, d, 36, 17, 14, 8, JADE if i % 9 else GOLD, face="axis", fill=0.95)


def wheel(w, c, axis, r, teeth, tone, spokes=6):
    w.ring(c, axis, r, 46, 34, int(math.tau * r / 60), tone, fill=0.95)
    u, v = W.tangent_pair(axis)
    for k in range(teeth):
        g = math.tau * k / teeth
        o = u * math.cos(g) + v * math.sin(g)
        w.plate(c + o * (r + 38), W.unit(np.cross(axis, o)), o, (44, 24, 38), tone)
    for k in range(spokes):
        g = math.tau * (k + 0.5) / spokes
        o = u * math.cos(g) + v * math.sin(g)
        w.rod([c + o * 52, c + o * (r - 24)], 28, 26, 48, tone, normal=axis, fill=0.95)
    w.ring(c, axis, 38, 74, 20, 11, tone, fill=0.95)


def works(w):
    """It goes round. That is all it was ever asked to do."""
    o, t = round_(FRONT)
    w.part = "wheel"
    wheel(w, o * 130 + AXIS * 590, o, 176, 18, GOLD, 8)
    wheel(w, o * -150 + AXIS * 500 + t * 60, AXIS, 142, 15, JADE)
    w.part = "shaft"
    w.rod([o * 170 + AXIS * 590, o * 760 + AXIS * 470], 48, 48, 56, GOLD, normal=AXIS, fill=0.95)
    for e, g in ((-1, FRONT + 2.3), (1, FRONT - 2.3)):
        q = round_(g)[0]
        w.part = "wheel"
        wheel(w, q * 600 + AXIS * (60 * e - 60), q, 128, 14, (JADE, GOLD)[e > 0])
        w.part = "shaft"
        w.rod([q * 600 + AXIS * (60 * e + 90), q * 480 + AXIS * 420], 26, 26, 50, W.BLUE, normal=q, fill=0.95)


def sails(w):
    """Exactly between two of them."""
    o, t = round_(FRONT)
    hub = o * 850 + AXIS * 440
    n = W.unit(o + AXIS * 0.12)
    up = W.unit(AXIS - n * float(AXIS @ n))
    s = np.cross(up, n)
    w.part = "hub"
    w.ring(hub, n, 54, 70, 24, 14, GOLD, fill=0.95)
    for k in range(4):
        g = 0.62 + math.pi / 2 * k
        d, e = up * math.cos(g) + s * math.sin(g), s * math.cos(g) - up * math.sin(g)
        w.part = "sail"
        w.rod([hub + d * 60, hub + d * 520], 26, 24, 56, JADE, normal=n, fill=0.95)
        for y in range(7):
            for x in range(3):
                q = hub + d * (130 + 58 * y) + e * (40 + 50 * x) + n * 7 * x
                w.plate(q, W.unit(n + e * 0.2), d, (46, 11, 53), GOLD if (x + y) % 2 else RUBY)


def garden(w):
    """Par two."""
    w.part = "green"
    for i in range(10):
        r = 470 + 68 * i
        n = int(round(math.tau * r / 94))
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            o, t = round_(f)
            z = -548 + 12 * math.sin(3 * f) * (i > 5)
            if math.sqrt(r * r + z * z) > 1160:
                continue
            x = min(abs(around(f, FRONT)), abs(around(f, FRONT + math.pi))) * r
            if x > 190 and i > 5 and math.sin(2.5 * f + i) > 0.55:
                continue
            w.plate(o * r + AXIS * z, AXIS, o, (math.tau * r / n * 0.92, 13, 62), JADE if x < 190 else W.BLUE)
    w.part = "kerb"
    for g in (FRONT, FRONT + math.pi):
        o, t = round_(g)
        for e in (-1, 1):
            w.rod([o * 830 + t * e * 215 + AXIS * -520, o * 1000 + t * e * 215 + AXIS * -520], 34, 40, 54, GOLD, normal=AXIS, fill=0.95)
    o, t = round_(FRONT + math.pi + 0.05)                       # the hole, at the back, waiting
    c = o * 960 + AXIS * -520
    w.part = "flag"
    w.ring(c, AXIS, 46, 26, 14, 12, RUBY, fill=0.95)
    w.rod([c, c + AXIS * 330], 13, 13, 44, GOLD, normal=o, fill=0.95)
    for y in range(3):
        for x in range(4 - y):
            w.plate(c + AXIS * (306 - 30 * y) + t * (26 + 40 * x), o, t, (28, 12, 37), RUBY)


def gnome(w):
    """No telling."""
    o, t = round_(FRONT - 1.05)
    c = o * 930 + AXIS * -330
    p, f, u, s = loose(c, AXIS, W.unit(-o + t * 0.9))
    w = Big(w, c, 1.25)
    w.part = "gnome"
    turned(w, p(0, -160), u, [(0, 62), (50, 84), (110, 70), (150, 40)], lambda x, q: JADE if x < 0.72 else GOLD, course=30, pane=30, thick=12)
    ball_of(w, p(0, 20), 52, u, GOLD, 25, 12)
    ball_of(w, p(60, 12), 17, u, RUBY, 14, 9)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.45 + u * 0.32)
        w.ring(p(0, 20) + n * 64, n, 13, 12, 11, 8, JADE, fill=0.95)
        w.ring(p(-4, -152, 0) + s * e * 40 + f * 40, u, 26, 26, 24, 9, RUBY, fill=0.95)
        limb(w, [p(0, -30, e * 70), p(60, -58, e * 74), p(100, -40, e * 30)], 17, JADE, 26)
    w.part = "beard"
    for z in range(-2, 3):
        w.rod([p(74 - 5 * z * z, -14, z * 21), p(96 - 5 * z * z, -60, z * 19), p(104, -122 + 16 * abs(z), z * 14)], 17, 12, 30, W.BLUE, normal=f, fill=0.94)
    w.part = "hat"
    turned(w, p(-4, 46), u, [(0, 66), (60, 44), (120, 22), (172, 6)], lambda x, q: RUBY, course=28, pane=28, thick=12)
    w.part = "rod"
    w.rod([p(90, -60, 20), p(170, 90, 30), p(240, 130, 36)], 10, 10, 34, GOLD, normal=s, fill=0.95)
    w.rod([p(240, 130, 36), p(240, -150, 36)], 5, 5, 46, W.BLUE, normal=s, fill=0.95)


def person(w, c, up, fwd, k, coat, skin, hair, pose):
    """Flares, a collar and a great deal of hair."""
    p, f, u, s = loose(c, up, fwd)
    w = Big(w, c, k)
    w.part = "flares"
    for e in (-1, 1):
        x = 40 * e if pose != "walk" else 26 * e
        fx = 0 if pose != "walk" else 52 * e
        turned(w, p(fx, 6, x + 16 * e), W.unit(u + s * -e * 0.12 - f * fx / 170), [(0, 48), (60, 30), (150, 27)], lambda t, q: coat, course=30, pane=26, thick=11)
        w.plate(p(fx + 26, 0, x + 18 * e), u, f, (36, 16, 78), skin)
    w.part = "shirt"
    turned(w, p(0, 160), u, [(0, 44), (60, 52), (116, 60), (140, 26)], lambda t, q: coat if pose != "wall" else skin, course=30, pane=28, thick=11)
    w.part = "head"
    ball_of(w, p(6, 340), 40, u, skin, 22, 11)
    for e in (-1, 1):
        w.ring(p(48, 346, e * 16), f, 11, 11, 10, 7, hair, fill=0.95)
    w.rod([p(48, 322, -14), p(51, 316, 0), p(48, 322, 14)], 8, 10, 14, hair, normal=f, fill=0.95)
    w.part = "hair"
    ball_of(w, p(-14, 368), 66, u, hair, 29, 13, skip=lambda o: float(o @ f) > 0.42 and float(o @ u) < 0.55)
    w.part = "arm"
    if pose == "point":                                         # there is only one way to do this
        limb(w, [p(0, 286, 62), p(20, 356, 112), p(30, 440, 160)], 17, coat, 28)
        ball_of(w, p(32, 462, 172), 22, u, skin, 17, 10)
        w.rod([p(34, 480, 182), p(38, 522, 204)], 13, 13, 24, skin, normal=f, fill=0.95)
        limb(w, [p(0, 286, -62), p(14, 226, -112), p(36, 178, -62)], 17, coat, 28)
    elif pose == "walk":                                        # with one hand out
        limb(w, [p(0, 286, 62), p(60, 256, 74), p(150, 270, 60)], 17, coat, 28)
        ball_of(w, p(172, 272, 58), 23, u, skin, 17, 10)
        limb(w, [p(0, 286, -62), p(-24, 214, -84), p(-10, 152, -84)], 17, coat, 28)
    else:                                                       # holding the coats
        for e in (-1, 1):
            limb(w, [p(0, 280, e * 62), p(40, 220, e * 84), p(84, 226, e * 40)], 16, skin, 26)
        w.part = "coats"
        for q, tone in ((-30, RUBY), (34, JADE)):
            for y in range(5):
                for x in (-1, 0, 1):
                    w.plate(p(96 + 6 * abs(x), 212 - 38 * y, q + x * 25), f, u, (23, 18, 36), tone)


def family(w):
    base = AXIS * -532
    o, t = round_(FRONT)
    for x, r, coat, skin, hair, k, pose in ((0.36, 985, GOLD, JADE, RUBY, 0.98, "point"), (-0.36, 985, RUBY, GOLD, JADE, 0.9, "walk")):
        q = round_(FRONT + x)[0]
        person(w, q * r + base, AXIS, -q, k, coat, skin, hair, pose)
    # the smallest is lying down to look
    c = o * 905 + AXIS * -470
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "head"
    ball_of(w, p(0, 40), 50, u, JADE, 24, 12)
    for e in (-1, 1):
        w.ring(p(60, 48, e * 20), f, 15, 12, 11, 9, GOLD, fill=0.95)
        limb(w, [p(-40, 0, e * 52), p(30, -14, e * 76), p(70, -20, e * 60)], 14, JADE, 24)
        limb(w, [p(-160, -6, e * 26), p(-215, 6, e * 40), p(-212, 70, e * 42)], 17, RUBY, 26)
    w.part = "hair"
    ball_of(w, p(-14, 60), 62, u, RUBY, 27, 12, skip=lambda x: float(x @ f) > 0.35 and float(x @ u) < 0.6)
    w.part = "shirt"
    limb(w, [p(-46, 6), p(-160, -4)], 44, GOLD, 32)


def cut(d, more=0.0):
    return False


def build(w):
    family(w)
    gnome(w)
    sails(w)
    works(w)
    ball(w)
    garden(w)
    cap(w)
    tower(w)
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
    Q.first(w, "head", "hair", "gnome", "beard", "hat", "arm", "shirt", "flares", "sail", "hub", "wheel", "shaft", "dimple", "arch")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


OUT, SIDE = round_(FRONT)
SHOTS = {
    "whole": eye(at(0.0, FRONT + 1.12) * 1150 + AXIS * 130, at(0.0, FRONT + 0.75) * 330 + AXIS * 90, AXIS, 106),
    "family": eye(at(0.0, FRONT) * 560 + AXIS * -250, at(0.0, FRONT) * 1000 + AXIS * -360, AXIS, 100),
    "gnome": eye(at(0.0, FRONT - 0.62) * 1000 + AXIS * -230, at(0.0, FRONT - 1.05) * 930 + AXIS * -330, AXIS, 88),
    "works": eye(at(0.0, FRONT + 1.4) * 480 + AXIS * 300, AXIS * 560 - OUT * 40, AXIS, 100),
    "ball": eye(at(0.0, FRONT + 2.6) * 740 + AXIS * -330, at(0.0, FRONT + 1.0) * 200 + AXIS * -20, AXIS, 100),
    "flag": eye(at(0.0, FRONT + 2.55) * 1010 + AXIS * -330, at(0.0, FRONT + 3.14) * 860 + AXIS * -330, AXIS, 98),
    "window": eye(at(0.0, FRONT + 1.57) * 1080 + AXIS * 180, at(0.0, FRONT + 1.57) * 200 + AXIS * 80, AXIS, 92),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Pappus", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Rootvole", "element": "Mass", "count": 4},
    {"species": "Hare", "element": "Time", "count": 4},
    {"species": "Toucan", "element": "Charge", "count": 4},
    {"species": "Gull", "element": "Space", "count": 4},
    {"species": "Ladybird", "element": "Mass", "count": 2},
]
HIVES = []
