"""A dance hall under a mirror ball, very late."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "holdingthecoats"
SEED = 739
NAME = "Holding the Coats"
DESCRIPTION = "A dance hall at ten to two in the morning, under the mirror ball. The octopus has eight partners and is keeping up with all of them. The records are being played by an owl, for whom this is the middle of the day. By the wall is somebody who said they were quite happy holding the coats. The last song has just come on, and it is a slow one, and somebody is walking all the way across the floor."
ORIGIN = {
    "maker": "hired out by the hour, and swept in the morning by somebody who knows all the songs",
    "today": "the core of a cell gives light; this one only throws back what it is given, in all directions, in pieces",
    "needs": "a core in little mirrors, and spots of colour that land on the walls",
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


LO, HI = -420.0, 480.0


def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def glass(z):
    return min(1030.0, math.sqrt(1125.0 ** 2 - z * z))


SPOTS = [(at(0.95 * math.sin(2.1 * k + 0.4), 2.39996 * k), 0.15 + 0.05 * (k % 3), W.TEAMS[k % 3]) for k in range(21)]


def hall(w):
    """What the ball throws on the wall."""
    zs = np.linspace(-520, 940, 20)
    for k in range(19):
        z = (zs[k] + zs[k + 1]) / 2
        r = glass(z)
        slope = (glass(z + 6) - glass(z - 6)) / 12
        n = max(9, int(round(math.tau * r / 92)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            o, t = round_(f)
            d = W.unit(o * r + AXIS * z)
            tone = next((c for q, wide, c in SPOTS if angle(d, q) < wide), None)
            if tone is None and (z > 420 or (math.sin(3 * f) > 0.35 and z > -330)):
                continue                                        # tall windows, and no roof to speak of
            w.part = "spot" if tone else "wall"
            w.plate(o * r + AXIS * z, W.unit(o - AXIS * slope), t, (77 * math.hypot(1, min(1.6, abs(slope))) * 0.92, 12, math.tau * r / n * 0.92), tone or W.BLUE)


def ball(w):
    """In pieces."""
    w.part = "mirror"
    for i, la in enumerate(np.arange(-1.44, 1.45, 0.18)):
        n = max(4, int(round(math.tau * math.cos(la) * 470 / 84)))
        for b in range(n):
            if (b * 5 + i * 3) % 7 > 2:
                continue
            d = at(la, math.tau * (b + 0.5 * (i % 2)) / n)
            w.plate(d * 466, d, W.unit(np.cross(AXIS, d)), (62, 18, 62), W.TEAMS[(b + i) % 3])
    w.part = "beam"
    for q, wide, tone in SPOTS[::2]:                            # and the light, going there
        u, v = W.tangent_pair(q)
        for g in (0.5, 2.6, 4.7):
            e = W.unit(q + (u * math.cos(g) + v * math.sin(g)) * math.tan(wide * 0.8))
            for x in np.linspace(540, 1010, 6):
                c = q * 460 * (1 - (x - 460) / 600) + e * x * ((x - 460) / 600)
                if np.linalg.norm(c) > 500:
                    w.plate(c, u, W.unit(e * 1060 - q * 460), (7, 7, 52), tone)
    w.part = "chain"
    for k in range(9):
        w.ring(AXIS * (505 + 66 * k), _x if k % 2 else _y, 32, 14, 13, 9, GOLD, fill=0.95)


def floor_(w):
    """It lights up."""
    w.part = "dance"
    for i in range(7):
        r = 470 + 78 * i
        n = 12 + 3 * i if i < 0 else int(round(math.tau * r / 92))
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            o, t = round_(f)
            tone = (JADE, W.BLUE, RUBY, W.BLUE, GOLD, W.BLUE)[(j + 2 * i) % 6]
            w.plate(o * r + AXIS * -548, AXIS, o, (math.tau * r / n * 0.9, 13, 70), tone)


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


def octopus(w):
    """Keeping up with all of them."""
    o, t = round_(4.15)
    c = o * 730 + AXIS * -210
    p, f, u, s = loose(c, AXIS, t * 0.6 - o)
    w.part = "octopus"
    ball_of(w, p(-6, 60), 118, u, RUBY, 36, 14, tall=1.2)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.45 + u * 0.1)
        w.ring(p(-6, 46) + n * 134, n, 31, 16, 15, 13, GOLD, fill=0.95)
        w.ring(p(-6, 46) + n * 137, n, 9, 16, 14, 5, JADE, fill=0.95)
    for k in range(8):
        g = math.tau * (k + 0.5) / 8
        q, v = f * math.cos(g) + s * math.sin(g), s * math.cos(g) - f * math.sin(g)
        rise = 190 if k % 2 else -40
        c0 = p(-6, -40)
        pts = [c0 + q * 60, c0 + q * 140 + u * (-60 + rise * 0.1), c0 + q * 215 + u * (-70 + rise * 0.45) + v * 30, c0 + q * 250 + u * (-30 + rise) + v * 74]
        w.rod(pts, 44, 40, 38, RUBY, normal=v, taper=lambda x: 1 - 0.55 * x, fill=0.93)
        if k % 2 == 0:
            w.part = "shoe"
            w.plate(pts[-1] - u * 24 + q * 14, u, q, (36, 26, 74), GOLD)
            w.part = "octopus"


def booth(w):
    """For whom it is the middle of the day."""
    o, t = round_(0.55)
    c = o * 850 + AXIS * -200
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "booth"
    for x in range(-4, 5):
        for y in range(4):
            tone = JADE if (x + y) % 2 else W.BLUE
            w.plate(p(150 - 7 * x * x, -90 - 66 * y, x * 62), W.unit(f + s * x * 0.2), u, (58, 15, 61), tone)
    w.part = "record"
    for e in (-1, 1):
        q = p(66, -36, e * 145)
        for r, m, tone in ((98, 22, RUBY), (62, 14, RUBY), (26, 7, GOLD)):
            w.ring(q, u, r, 32, 13, m, tone, face="axis", fill=0.95)
        w.rod([q + s * e * 112 + f * -50 + u * 22, q + s * e * 100 + f * 30 + u * 24, q + s * e * 60 + f * 44 + u * 20], 12, 13, 28, GOLD, normal=u, fill=0.95)
    w = Big(w, p(-70, 40), 1.35)
    w.part = "owl"
    turned(w, p(-70, -60), u, [(0, 58), (60, 80), (130, 82), (190, 60), (212, 20)], lambda x, q: GOLD, course=28, pane=28, thick=12)
    for e in (-1, 1):
        q = p(8, 100, e * 34)
        w.ring(q, f, 37, 17, 16, 15, JADE, fill=0.95)
        w.ring(q + f * 3, f, 11, 17, 14, 6, RUBY, fill=0.95)
        w.rod([p(-46, 148, e * 42), p(-40, 192, e * 62)], 28, 16, 24, GOLD, normal=f, taper=lambda x: 1 - 0.7 * x, fill=0.95)
        w.ring(p(-70, 84, e * 96), s, 34, 26, 20, 11, RUBY, fill=0.95)          # headphones
        w.rod([p(-60, 60, e * 88), p(0, 10, e * 128), p(80, -30, e * 118)], 46, 14, 36, GOLD, normal=u, taper=lambda x: 1 - 0.4 * x, fill=0.95)
    w.rod([p(-70, 84 + 122 * math.sin(g), 100 * math.cos(g)) for g in np.linspace(0.3, math.pi - 0.3, 9)], 20, 16, 34, RUBY, normal=f, fill=0.95)
    w.plate(p(14, 72), f, u, (15, 22, 28), GOLD)


def speakers(w):
    for g in (-0.12, 1.24):
        o, t = round_(g)
        for k in range(3):
            c = o * 860 + AXIS * (-420 + 232 * k)
            w.part = "speaker"
            for e in (-1, 1):
                for x in range(4):
                    w.plate(c + t * e * 118 - AXIS * (84 - 56 * x), t, AXIS, (120, 15, 53), W.BLUE)
            for x in range(4):
                w.plate(c + t * (-84 + 56 * x) + AXIS * 110, AXIS, t, (120, 15, 53), W.BLUE)
            w.part = "cone"
            for r, x, m in ((92, -62, 20), (62, -40, 14), (30, -20, 8)):
                w.ring(c + o * x, o, r, 26, 15, m, (GOLD, RUBY, GOLD)[k], face="axis", fill=0.94)


def people(w):
    base = AXIS * -532
    for g, r, coat, skin, hair, k in ((1.95, 700, GOLD, JADE, RUBY, 1.0), (2.45, 850, JADE, GOLD, RUBY, 0.95), (5.2, 830, GOLD, JADE, RUBY, 1.0), (5.62, 640, JADE, GOLD, RUBY, 0.9)):
        o, t = round_(g)
        person(w, o * r + base, AXIS, -o + t * math.sin(5 * g), k, coat, skin, hair, "point")
    o, t = round_(3.3)
    person(w, o * 900 + base, AXIS, -o * 0.55 - t, 1.15, W.BLUE, GOLD, RUBY, "wall")
    o2, t2 = round_(2.88)
    person(w, o2 * 790 + base, AXIS, o * 900 - o2 * 790, 1.15, GOLD, JADE, RUBY, "walk")


def cut(d, more=0.0):
    return False


def build(w):
    people(w)
    booth(w)
    octopus(w)
    speakers(w)
    ball(w)
    floor_(w)
    hall(w)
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
    Q.first(w, "head", "hair", "coats", "arm", "owl", "octopus", "shirt", "flares", "mirror", "record")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.0, 4.75) * 900 + AXIS * 160, at(0.0, 1.9) * 420 + AXIS * -170, AXIS, 106),
    "coats": eye(at(0.0, 3.62) * 560 + AXIS * -330, at(0.0, 3.09) * 870 + AXIS * -270, AXIS, 92),
    "owl": eye(at(0.0, 0.95) * 480 + AXIS * -60, at(0.0, 0.55) * 850 + AXIS * -150, AXIS, 94),
    "octopus": eye(at(0.0, 4.8) * 760 + AXIS * -60, at(0.0, 4.15) * 730 + AXIS * -190, AXIS, 94),
    "dancers": eye(at(0.0, 1.5) * 620 + AXIS * -260, at(0.0, 2.2) * 780 + AXIS * -300, AXIS, 96),
    "floor": eye(at(0.0, 0.1) * 640 + AXIS * -400, at(0.0, 5.4) * 760 + AXIS * -300, AXIS, 100),
    "above": eye(at(0.0, 2.4) * 420 + AXIS * 900, at(0.0, 5.0) * 260 + AXIS * -100, AXIS, 100),
}
PARTS = {"nucleus": "Zoetrope", "cytoplasm": ("Ballgown", "clumps"), "sky": "Timeofitslife"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "DesertLocust", "element": "Mass", "count": 4},
    {"species": "PeacockSpider", "element": "Time", "count": 4},
    {"species": "Butterfly", "element": "Charge", "count": 4},
    {"species": "Armadillo", "element": "Space", "count": 3},
    {"species": "Peafowl", "element": "Mass", "count": 2},
]
HIVES = []
