"""The inside of a ghost, who is a child in a sheet."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "therealone"
SEED = 677
NAME = "The Real One"
DESCRIPTION = "The inside of a ghost, who is seven and is wearing a sheet with two holes cut in it. There is a torch, and a bucket of sweets, and a dog who was meant to be a second ghost and would not keep still. It is going very well. Four grown-ups have screamed. What nobody under the sheet has noticed yet is who is looking in through the holes, and how interested they are."
ORIGIN = {
    "maker": "cut out with the kitchen scissors, from the good sheet, at ten to six",
    "today": "a wall in a cell is stiff; this one hangs from one point and swings when anybody turns round",
    "needs": "a wall that hangs in folds, with holes in it to look out of, and to be looked in through",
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


FRONT = 1.2                                                     # the way the holes face
LO, HI = -700.0, 500.0
EYES = [(FRONT - 0.36, 330), (FRONT + 0.36, 330)]


def glass(z):
    """A sheet with a head under it: round at the top, and wider all the way down."""
    if z > 260:
        t = min(1.0, (z - 260) / 800)
        return 800 * math.sqrt(max(0.0, 1 - t * t))
    return 800 + 150 * min(1.0, (260 - z) / 900) ** 0.8


def fold(f, z):
    """The folds, which are deeper the further down you go."""
    deep = max(0.0, min(1.0, (420 - z) / 900))
    return 62 * deep * math.sin(13 * f + 0.8 * math.sin(2 * f)) + 24 * deep * math.sin(7 * f + z / 210)


def sheet(f, z):
    r = min(glass(z) + fold(f, z), math.sqrt(max(1.0, 1120.0 ** 2 - z * z)))
    return (_x * math.cos(f) + _y * math.sin(f)) * r + AXIS * z


def hole(f, z):
    """How far from the nearest hole, in holes."""
    return min(math.hypot(abs((f - g + math.pi) % math.tau - math.pi) * 800 / 190, (z - y) / 235) for g, y in EYES)


def cloth(w):
    zs = [1052, 1030, 990, 935, 870] + [800 - 62 * k for k in range(26)]
    for k, (z1, z0) in enumerate(zip(zs, zs[1:])):
        z = (z0 + z1) / 2
        n = max(8, int(round(math.tau * glass(z) / 84)))
        for j in range(n):
            f = math.tau * (j + 0.5) / n
            if z < -740 + 46 * math.sin(3 * f) + 30 * math.sin(8 * f):
                continue
            if z > -700 and hole(f, z) < 1.06:
                continue
            c = sheet(f, z)
            du = sheet(f + 0.02, z) - sheet(f - 0.02, z)
            dv = sheet(f, z + 8) - sheet(f, z - 8)
            m = W.unit(np.cross(du, dv))
            last = z - 62 < -740 + 46 * math.sin(3 * f) + 30 * math.sin(8 * f)
            if fold(f, z) < -0.45 * 62 * max(0.0, min(1.0, (420 - z) / 900)) and z < 260 and not last:
                continue                                        # the back of a fold, where the torch does not go
            w.part = "hem" if last else "sheet"
            w.plate(c, m, W.unit(dv), (np.linalg.norm(du) / 0.04 * math.tau / n * 0.93, 12, np.linalg.norm(dv) / 16 * (z1 - z0) * 0.93), JADE if last else W.BLUE)
    w.part = "edge"                                             # cut with the kitchen scissors
    for g, y in EYES:
        pts = []
        for i in range(26):
            a_ = math.tau * i / 26
            q = 1.0 + 0.05 * (i % 2)
            pts.append(sheet(g + 190 / 800 * math.cos(a_) * q, y + 235 * math.sin(a_) * q) * 0.985)
        w.rod(pts, 30, 16, 40, RUBY, normal=W.unit(pts[0] + pts[13]), fill=0.95, closed=True)


def child(w):
    """Boo."""
    fwd = _x * math.cos(FRONT) + _y * math.sin(FRONT)
    p, f, u, s = loose(AXIS * (FLOOR + 6), AXIS, fwd)
    w = Big(w, p(0, 0), 1.35)
    w.part = "child"
    for e in (-1, 1):
        turned(w, p(0, 6, e * 25), u, [(0, 24), (80, 24)], lambda t, q: JADE, course=26, pane=22, thick=11)
        w.rod([p(10, 13, e * 25), p(48, 13, e * 28)], 34, 24, 30, RUBY, normal=u, fill=0.95)
    turned(w, p(0, 88), u, [(0, 48), (60, 50), (80, 24)], lambda t, q: RUBY if int(t * 5) % 2 else GOLD, course=20, pane=27, thick=12)
    h = p(4, 216)
    ball_of(w, h, 47, u, GOLD, 23, 11)
    ball_of(w, h + u * 14 - f * 9, 50, u, JADE, 24, 10, skip=lambda o: float(o @ u) < 0.25 or float(o @ f) > 0.72)
    for e in (-1, 1):
        w.ring(h + W.unit(f + s * e * 0.38 + u * 0.05) * 50, W.unit(f + s * e * 0.38), 9, 10, 9, 7, RUBY, fill=0.95)
    w.rod([h + W.unit(f + s * z - u * 0.42) * 49 for z in (-0.35, -0.12, 0.12, 0.35)], 9, 9, 16, RUBY, normal=f, fill=0.95)
    limb(w, [p(0, 150, 46), p(38, 142, 78), p(78, 168, 74)], 14, GOLD, 25)
    limb(w, [p(0, 150, -46), p(8, 100, -84), p(24, 62, -92)], 14, GOLD, 25)
    w.part = "torch"
    d = W.unit(f + u * 0.55 + s * 0.1)
    turned(w, p(74, 160, 74), d, [(0, 17), (70, 17), (92, 31), (110, 31)], lambda t, q: JADE if t < 0.7 else RUBY, course=23, pane=17, thick=10)
    w.part = "beam"                                             # all the light there is
    a_, b_ = W.tangent_pair(d)
    for k in range(5):
        r = 46 + 24 * k
        n = 9 + 3 * k
        for j in range(n):
            g = math.tau * j / n
            o = a_ * math.cos(g) + b_ * math.sin(g)
            q = p(74, 160, 74) + d * (138 + 44 * k) + o * r
            w.plate(q, o, W.unit(d + o * 0.5), (12, 8, 38), GOLD)
    w.part = "bucket"
    c = p(26, 22, -94)
    turned(w, c - u * 16, u, [(0, 30), (58, 43)], lambda t, q: GOLD, course=28, pane=24, thick=11)
    w.rod([c + u * 42 + f * 42 * math.cos(g) + u * 40 * math.sin(g) for g in np.linspace(0, math.pi, 9)], 9, 9, 17, RUBY, normal=s, fill=0.95)
    for i in range(3):
        ball_of(w, c + u * 56 + f * 22 * math.cos(i * 2.1) + s * 22 * math.sin(i * 2.1), 13, u, W.TEAMS[i % 2], 12, 9)


def dog(w):
    """He has got his head out under the hem once already."""
    d = at(0.42, FRONT + 2.5)
    p, f, u, s = loose(d * (FLOOR + 6), d, np.cross(AXIS, d))
    w = Big(w, p(0, 0), 1.45)
    w.part = "dog"
    limb(w, [p(-88, 96), p(74, 104)], 46, GOLD, 29)
    ball_of(w, p(-92, 96), 45, f, GOLD, 23, 11)
    ball_of(w, p(80, 104), 45, f, GOLD, 23, 11)
    ball_of(w, p(132, 164), 42, u, GOLD, 22, 11)
    limb(w, [p(150, 150), p(196, 146)], 23, GOLD, 23)
    ball_of(w, p(204, 154), 14, f, RUBY, 12, 9)
    w.rod([p(188, 126), p(196, 98), p(186, 78)], 21, 9, 21, RUBY, normal=f, fill=0.95)
    for e in (-1, 1):
        w.rod([p(124, 196, e * 28), p(104, 180, e * 60), p(106, 134, e * 66)], 32, 11, 26, RUBY, normal=s, fill=0.95)
        w.ring(p(164, 180, e * 24), W.unit(f + s * e * 0.4), 8, 9, 9, 7, JADE, fill=0.95)
        limb(w, [p(76, 70, e * 28), p(80, 8, e * 30)], 15, GOLD, 26)
        limb(w, [p(-92, 70, e * 28), p(-106, 40, e * 30), p(-90, 8, e * 30)], 15, GOLD, 26)
    limb(w, [p(-132, 118), p(-172, 158), p(-164, 204)], 11, GOLD, 24)
    w.ring(p(100, 128), W.unit(f + u * 0.8), 45, 17, 13, 14, JADE, fill=0.95)


def sweets(w):
    """What has got away."""
    for i in range(9):
        f, z = FRONT + 0.9 + 0.55 * i, -430 + 95 * ((i * 4) % 9)
        c = (_x * math.cos(f) + _y * math.sin(f)) * 660 + AXIS * z
        if angle(W.unit(c), at(0.42, FRONT + 2.5)) < 0.75:      # not in front of the dog
            continue
        p, g, u, s = loose(c, W.unit(c), np.cross(AXIS, c) + AXIS * 300 * math.sin(i))
        tone = W.TEAMS[i % 3]
        w.part = "sweet"
        if i % 3 == 2:                                          # a lollipop
            w.ring(p(0, 0), s, 62, 28, 22, 16, tone, fill=0.95)
            w.ring(p(0, 0), s, 28, 26, 24, 8, RUBY, fill=0.95)
            w.rod([p(-70, 0), p(-210, 0)], 14, 14, 44, JADE, normal=s, fill=0.95)
        else:
            ball_of(w, p(0, 0), 50, g, lambda o, g=g, tone=tone: tone if int((float(o @ g) + 1) * 3) % 2 else RUBY if tone != RUBY else JADE, 24, 11)
            for e in (-1, 1):
                for k in range(3):
                    v = u * math.cos(k * 1.05) + s * math.sin(k * 1.05)
                    w.rod([p(e * 54, 0), p(e * 112, 0) + v * 40], 20, 9, 32, tone, normal=np.cross(g, v), taper=lambda t: 0.4 + t, fill=0.95)
                    w.rod([p(e * 54, 0), p(e * 112, 0) - v * 40], 20, 9, 32, tone, normal=np.cross(g, v), taper=lambda t: 0.4 + t, fill=0.95)


def visitor(w):
    """They have never seen one from the inside."""
    for i, (g, y) in enumerate(EYES):
        w.part = "visitor"
        o = _x * math.cos(g) + _y * math.sin(g)
        c = o * 1010 + AXIS * (y + 6)
        m = W.unit(c)
        a_ = W.unit(AXIS - m * float(AXIS @ m))
        b_ = np.cross(m, a_)
        for r, h, tone, n in ((1.0, 40, JADE, 26), (0.62, 36, RUBY, 17), (0.24, 40, GOLD, 8)):
            w.rod([c - m * (20 if r < 0.7 else 0) + (a_ * math.sin(x) * 176 + b_ * math.cos(x) * 128) * r - b_ * (1 - r) * 18 * (1 if i else -1) for x in np.linspace(0, math.tau, n + 1)[:-1]], h, 18, 40, tone, normal=m, fill=0.95, closed=True)
    F = lambda f, z: (_x * math.cos(f) + _y * math.sin(f)) * math.sqrt(1128.0 ** 2 - z * z) + AXIS * z
    w.part = "brow"
    for e in (-1, 1):                                           # very interested
        w.rod([F(FRONT + e * (0.18 + 0.36 * t), 640 + 60 * math.sin(math.pi * t) - 20 * t) for t in np.linspace(0, 1, 7)], 42, 20, 44, JADE, normal=lambda q: q, fill=0.95)


def pavement(w):
    """It is a good night for it."""
    w.part = "leaf"
    for i in range(16):                                         # the pavement, and what is on it
        f = 2.39996 * i
        c = (_x * math.cos(f) + _y * math.sin(f)) * (520 + 110 * (i % 4)) + AXIS * (-800 - 25 * (i % 3))
        if np.linalg.norm(c) > 1120:
            continue
        p, g, u, s = loose(c, AXIS + 0.3 * _x * math.sin(i), _x * math.cos(i * 2) + _y * math.sin(i * 2))
        for k in range(5):
            a_ = -1.2 + 0.6 * k
            w.rod([p(0, 0), p(0, 0) + (g * math.cos(a_) + s * math.sin(a_)) * (74 - 9 * abs(k - 2))], 27, 9, 36, GOLD if i % 2 else RUBY, normal=u, taper=lambda t: 1 - 0.6 * t, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    child(w)
    dog(w)
    sweets(w)
    visitor(w)
    pavement(w)
    cloth(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.42, [AXIS, at(0.42, FRONT + 2.5)])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "child", "torch", "beam", "bucket", "dog", "edge", "sweet")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


AHEAD = _x * math.cos(FRONT) + _y * math.sin(FRONT)
SIDE = np.cross(AXIS, AHEAD)
SHOTS = {
    "whole": eye(AHEAD * -560 + AXIS * 640, AHEAD * 700 + AXIS * 380, AXIS, 106),
    "eyes": eye(AHEAD * 200 + AXIS * 470 + SIDE * 60, AHEAD * 900 + AXIS * 350, AXIS, 100),
    "child": eye(AHEAD * 480 + AXIS * 640 + SIDE * 250, AXIS * 610, AXIS, 88),
    "dog": eye(at(0.62, FRONT + 1.7) * 800, at(0.42, FRONT + 2.5) * 610, at(0.42, FRONT + 2.5), 90),
    "folds": eye(at(-0.2, FRONT + 4.2) * 520 + AXIS * -100, at(-0.35, FRONT + 5.2) * 900, AXIS, 100),
    "hem": eye(at(-0.3, FRONT + 2.2) * 620, at(-0.95, FRONT + 3.2) * 900, AXIS, 100),
    "sweets": eye(at(0.2, FRONT + 3.3) * 640, at(-0.2, FRONT + 4.2) * 660, AXIS, 92),
}
PARTS = {"nucleus": "Allotment", "cytoplasm": ("Workbench", "clumps"), "sky": "Timeofitslife"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Skunk", "element": "Mass", "count": 4},
    {"species": "Squirrel", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
