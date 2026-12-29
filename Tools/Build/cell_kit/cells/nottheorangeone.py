"""The inside of a bomb of the old-fashioned kind."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "nottheorangeone"
SEED = 743
NAME = "Not the Orange One"
DESCRIPTION = "The inside of a bomb, of the kind with an alarm clock. There are three wires and four seconds. The man with the pliers has done this a hundred times and it has gone well on nearly all of them. He has the instructions. Page six says that whatever you do, you must on no account cut the, and then there is page eight."
ORIGIN = {
    "maker": "put together on a kitchen table by somebody who lost interest, and went into flowers",
    "today": "a cell goes on for as long as you like; this one says how long",
    "needs": "three long wires that go all the way round the core and come together where somebody can reach",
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


HATCH = at(0.22, 1.2)                                           # he is outside this
CLOCK = at(0.10, 1.2 + math.pi)


def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def case(w):
    """Black iron in two halves, and a door."""
    rows = 25
    for k in range(rows):
        la = -1.45 + 2.9 * (k + 0.5) / rows
        n = max(6, int(round(math.tau * math.cos(la) * 1118 / 112)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            d = at(la, f)
            if angle(d, HATCH) < 0.60:
                continue
            if (k in (6, 7, 8, 16, 17, 18) and (j // 3) % 2) or k in (2, 22):            # it has to breathe
                continue
            w.part = "seam" if k == 12 else "case"
            w.plate(d * 1118, d, W.unit(np.cross(AXIS, d)), (2.9 / rows * 1118 * 0.93, 16, math.tau * math.cos(la) * 1118 / n * 0.93), RUBY if k == 12 else W.BLUE)
    u, v = W.tangent_pair(HATCH)
    w.part = "hatch"
    pts = [W.unit(HATCH + (u * math.cos(g) + v * math.sin(g)) * math.tan(0.60)) * 1104 for g in np.linspace(0, math.tau, 45)[:-1]]
    w.rod(pts, 62, 34, 76, RUBY, normal=HATCH, fill=0.95, closed=True)
    for g in np.linspace(0, math.tau, 13)[:-1]:
        ball_of(w, W.unit(HATCH + (u * math.cos(g) + v * math.sin(g)) * math.tan(0.60)) * 1062, 19, HATCH, GOLD, 15, 9)


WIRES = [(-0.16, JADE, 0.62), (0.0, GOLD, -0.18), (0.16, RUBY, -0.92)]


def wire(e, lean, t):
    """All the way round from the clock and in under the door."""
    f = 1.2 + math.pi + 0.75 + (math.tau + math.pi - 0.75) * t
    way = math.sin(math.pi * t) ** 0.6 if 0 < t < 1 else 0.0
    la = 0.10 + 0.10 * t + lean * math.sin((f - 1.2) * 1.0) * way + e * (1.6 * t if t > 0.8 else 1.28)
    return at(la, f) * (690 + 95 * e / 0.16 * way * 0.6 + 60 * math.sin(5 * f) * way * 0.5)


def wires(w):
    for e, tone, lean in WIRES:
        w.part = "wire"
        pts = [wire(e, lean, t) for t in np.linspace(0, 1, 90)]
        w.rod(pts, 54, 54, 62, tone, normal=AXIS, fill=0.95)
        w.part = "clip"
        q = pts[-1]
        w.ring(q, W.unit(pts[-1] - pts[-4]), 44, 60, 20, 12, tone, fill=0.95)


def clock(w):
    """Four seconds."""
    p, f, u, s = loose(CLOCK * 880, AXIS, -CLOCK)
    w.part = "clock"
    w.ring(p(0, 0), f, 236, 100, 26, 34, GOLD, fill=0.95)
    for r, m in ((196, 24), (146, 18), (98, 12)):
        w.ring(p(-40, 0), f, r, 44, 14, m, W.BLUE, face="axis", fill=0.95)
    w.part = "hand"
    for k in range(12):
        g = math.tau * k / 12
        w.plate(p(6, 180 * math.cos(g), 180 * math.sin(g)), f, u * math.cos(g) + s * math.sin(g), (20 if k % 3 else 30, 18, 42), JADE)
    w.rod([p(30, -30, -2), p(30, 130, 10)], 22, 14, 40, RUBY, normal=f, taper=lambda x: 1 - 0.4 * x, fill=0.95)
    w.rod([p(48, -40, 12), p(48, 172, -46)], 15, 14, 40, RUBY, normal=f, taper=lambda x: 1 - 0.4 * x, fill=0.95)
    ball_of(w, p(40, 0), 22, u, RUBY, 16, 10)
    w.part = "bell"
    for e in (-1, 1):
        g = W.unit(u + s * e * 0.72)
        turned(w, p(0, 0) + g * 292, g, [(0, 104), (40, 96), (76, 62), (92, 16)], lambda x, q: JADE, course=30, pane=32, thick=12)
        limb(w, [p(0, -190, e * 130), p(0, -300, e * 190)], 22, GOLD, 30)
    w.rod([p(0, 250), p(0, 338)], 18, 16, 30, RUBY, normal=f, fill=0.95)
    ball_of(w, p(0, 350), 32, u, RUBY, 21, 11)


def sticks(w):
    """The reason for the clock."""
    for i, (la, lo) in enumerate(((-0.62, 2.7), (0.72, 5.9), (-0.55, 5.55), (0.80, 2.75))):
        d = at(la, lo)
        go = W.unit(np.cross(d, AXIS) + AXIS * 0.35 * (-1) ** i)
        n = np.cross(go, d)
        c = d * 850
        w.part = "stick"
        for a_, b_ in ((0, 0),) + tuple((math.cos(math.tau * k / 6) * 106, math.sin(math.tau * k / 6) * 106) for k in range(6)):
            foot = c + d * a_ + n * b_ - go * 190
            turned(w, foot, go, [(0, 10), (1, 44), (380, 44), (381, 10)], lambda x, q: RUBY, course=64, pane=37, thick=11)
            w.rod([foot + go * 384, foot + go * 420 + d * 12, foot + go * 440 - n * 20], 10, 10, 26, GOLD, normal=n, fill=0.95)
        w.part = "strap"
        for x in (-92, 92):
            w.ring(c + go * x, go, 170, 46, 13, 26, GOLD, fill=0.94)


def man(w):
    """A hundred times."""
    line_ = lambda pts, wide, tone, closed=False: w.rod(pts, wide, 18, 42, tone, normal=HATCH, fill=0.95, closed=closed)
    p, f, u, s = loose(HATCH * 1095, AXIS, -HATCH)
    q = lambda x, y: W.unit(p(0, y, x)) * 1140
    w.part = "man"
    line_([q(330 * math.cos(g), 120 + 270 * math.sin(g)) for g in np.linspace(0.05, math.pi - 0.05, 19)], 58, JADE)      # a helmet
    line_([q(x, 118) for x in np.linspace(-380, 380, 15)], 46, JADE)
    for e in (-1, 1):
        line_([q(e * 122 + 82 * math.cos(g), -4 + 86 * math.sin(g)) for g in np.linspace(0, math.tau, 19)[:-1]], 30, GOLD, True)
        line_([q(e * 112 + 24 * math.cos(g), -34 + 24 * math.sin(g)) for g in np.linspace(0, math.tau, 8)[:-1]], 26, RUBY, True)
        line_([q(e * 318, 60), q(e * 290, -150), q(e * 180, -330)], 34, GOLD)
    line_([q(-90, -205), q(-52, -188), q(-18, -212), q(20, -190), q(56, -214), q(92, -196)], 28, RUBY)
    for x, y in ((262, 40), (-268, -40), (236, -90)):           # it is warm in there
        line_([q(x, y + 34), q(x, y)], 26, JADE)


def pliers(w):
    """He has them somewhere near the wires."""
    end = wire(0.0, -0.18, 0.985)
    a_ = end + HATCH * 90 + AXIS * 40
    g = W.unit(HATCH * 0.86 + AXIS * -0.55 + np.cross(AXIS, HATCH) * 0.30)
    n = W.unit(np.cross(g, AXIS))
    s = np.cross(n, g)
    w.part = "pliers"
    for e in (-1, 1):
        w.rod([a_ + s * e * 48, a_ + g * 64 + s * e * 44, a_ + g * 124 + s * e * 10], 34, 30, 34, JADE, normal=n, taper=lambda x: 0.6 + 0.4 * x, fill=0.95)
        w.rod([a_ + g * 150 - s * e * 12, a_ + g * 230 - s * e * 62, a_ + g * 350 - s * e * 74], 34, 32, 38, RUBY, normal=n, fill=0.95)
    w.ring(a_ + g * 138, n, 26, 44, 20, 9, GOLD, fill=0.95)


def book(w):
    """Page eight."""
    d = at(-0.42, 0.55)
    p, f, u, s = loose(d * 800, W.unit(-d + AXIS * 0.6), AXIS)
    w.part = "book"
    for e in (-1, 1):
        for x in range(4):
            for y in range(5):
                print_ = y in (1, 3) and x in (1, 2)
                w.plate(p(-104 + 52 * y, 26 * math.sin(math.pi * (x + 0.5) / 4.6), e * (30 + 48 * x)), W.unit(u - s * e * 0.45 * math.cos(math.pi * (x + 0.5) / 4.6)), f, (45, 12, 48), RUBY if print_ else JADE)
    w.rod([p(-140, -10), p(140, -10)], 26, 18, 46, GOLD, normal=u, fill=0.95)


def springs(w):
    """Nobody knows what these do."""
    for la, lo in ((-1.0, 0.0), (1.0, 4.4), (-0.95, 4.0), (0.45, 3.35), (-0.15, 5.1), (0.1, 2.4)):
        d = at(la, lo)
        u, v = W.tangent_pair(d)
        w.part = "spring"
        pts = [d * (460 + 640 * t) + (u * math.cos(38 * t) + v * math.sin(38 * t)) * (52 - 18 * math.sin(math.pi * t)) for t in np.linspace(0.02, 0.98, 130)]
        w.rod(pts, 15, 12, 40, GOLD, normal=d, fill=0.94)


def cut(d, more=0.0):
    return angle(d, HATCH) < 0.62 + more


def build(w):
    clock(w)
    wires(w)
    pliers(w)
    man(w)
    book(w)
    sticks(w)
    springs(w)
    case(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.1)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "hand", "wire", "clip", "pliers", "clock", "bell", "man", "book", "stick")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


S_ = W.unit(np.cross(AXIS, HATCH))
SHOTS = {
    "whole": eye(HATCH * 800 + AXIS * 420 + S_ * 200, CLOCK * 500 + AXIS * -80, AXIS, 104),
    "man": eye(HATCH * 640 + AXIS * 330, HATCH * 1140 + AXIS * 10, AXIS, 104),
    "clock": eye(CLOCK * 380 + S_ * 330 + AXIS * 260, CLOCK * 880, AXIS, 96),
    "wires": eye(at(0.25, 6.0) * 960, at(0.0, 5.3) * 640, AXIS, 100),
    "sticks": eye(at(0.3, 2.15) * 760, at(0.76, 2.75) * 840, at(0.6, 2.4), 98),
    "book": eye(at(0.12, 0.35) * 730, at(-0.42, 0.55) * 810, at(0.3, 0.55), 92),
    "vents": eye(at(-0.2, 3.6) * 700, at(-0.4, 4.3) * 1100, AXIS, 100),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Splinter", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "LeafInsect", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Midge", "element": "Charge", "count": 2},
    {"species": "Waxwing", "element": "Space", "count": 4},
    {"species": "Silverfish", "element": "Mass", "count": 3},
]
HIVES = []
