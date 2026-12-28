"""A museum at night, with somebody on a rope."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "aboutthecat"
SEED = 787
NAME = "Nobody Mentioned the Cat"
DESCRIPTION = "A museum at a quarter past three in the morning. He has thought of everything. He knows where all the beams are, and he knows when the guard falls asleep, and he has come down eleven metres on a rope without making a sound. He is a hand's breadth from the largest diamond in the world. The cat belongs to the museum. She has never seen anything on the end of a string this big."
ORIGIN = {
    "maker": "dug out of the ground by a great many people, and paid for by one",
    "today": "you may touch the core of any cell; this one has a rope round it, and a notice",
    "needs": "straight thin lines across the whole room that a pilot has to thread",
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


LO, HI = -460.0, 460.0


def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def glass(z):
    return 1020.0


def hall(w):
    """Marble, and a skylight with a piece out of it."""
    zs = np.linspace(-560, 420, 17)
    for k in range(16):
        z = (zs[k] + zs[k + 1]) / 2
        n = 64
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            bay = (j % 8)
            if 5 <= k <= 13 and bay in (3, 4, 5) and (j // 8) % 2:
                continue                                        # tall windows, every other bay
            o, t = round_(f)
            w.part = "wall"
            w.plate(o * 1020 + AXIS * z, o, t, (57, 14, math.tau * 1020 / n * 0.93), W.BLUE)
    w.part = "column"
    for k in range(16):
        o, t = round_(math.tau * (k + 0.02) / 16)
        for g in range(4):
            q = o * 965 + (o * math.cos(g * 1.571) + t * math.sin(g * 1.571)) * 34
            w.rod([q - AXIS * 540, q + AXIS * 420], 44, 12, 80, W.BLUE, normal=W.unit(q - o * 965), fill=0.95)
        w.plate(o * 965 + AXIS * 444, AXIS, t, (96, 24, 96), GOLD)
    w.part = "rib"
    for k in range(16):
        o, t = round_(math.tau * (k + 0.02) / 16)
        w.rod([o * 1010 * math.cos(x) + AXIS * (470 + 560 * math.sin(x)) for x in np.linspace(0.05, 1.22, 9)], 24, 16, 60, JADE, normal=t, fill=0.95)
    for x in (0.42, 0.85, 1.22):
        w.ring(AXIS * (470 + 560 * math.sin(x)), AXIS, 1010 * math.cos(x), 16, 22, int(math.tau * 1010 * math.cos(x) / 62), JADE, fill=0.95)


def diamond(w):
    """It has a name, and a curse."""
    w.part = "facet"
    tops = [at(1.02, math.tau * k / 8) for k in range(8)]
    mids = [at(0.42, math.tau * (k + 0.5) / 8) for k in range(8)]
    lows = [at(-0.30, math.tau * k / 8) for k in range(8)]
    foot = at(-1.45, 0.0)
    edge = lambda a_, b_: w.rod([W.unit(a_ * (1 - t) + b_ * t) * 460 for t in np.linspace(0.04, 0.96, 8)], 20, 22, 50, JADE, normal=W.unit(a_ + b_), fill=0.95)
    for k in range(8):
        edge(tops[k], tops[(k + 1) % 8])
        for q in (mids[k], mids[k - 1]):
            edge(tops[k], q)
            edge(lows[k], q)
        edge(lows[k], foot)
    w.part = "glint"
    for d in (tops[1], mids[4], mids[7]):
        u, v = W.tangent_pair(d)
        for g in (u, v):
            for e in (-1, 1):
                w.rod([d * 500 + g * e * 14, d * 500 + g * e * 104], 20, 12, 30, GOLD, normal=d, taper=lambda x: 1 - 0.8 * x, fill=0.95)


BEAMS = [(0.2, -260, 1.9, 120), (1.1, 200, 3.0, -120), (2.2, -60, 4.1, 260), (3.1, 90, 5.2, -300), (3.9, -340, 5.6, 40),
         (4.8, 330, 0.3, -30), (5.7, -200, 1.4, 330), (0.7, 60, 2.6, 380), (2.7, -420, 4.5, -160), (5.1, 160, 0.9, 260), (1.6, -400, 3.4, 330), (4.3, 60, 6.1, -400)]


def beams(w):
    """He knows where all of them are."""
    for f, z, g, y in BEAMS:
        a_, b_ = round_(f)[0] * 990 + AXIS * z, round_(g)[0] * 990 + AXIS * y
        mid = (a_ + b_) / 2
        near = np.linalg.norm(mid)
        if near < 540:                                          # they miss the diamond, by arrangement
            push = W.unit(mid) * (560 - near) * 1.25
            a_, b_ = a_ + push, b_ + push
            a_, b_ = [q * min(1.0, 1100 / np.linalg.norm(q)) for q in (a_, b_)]
        w.part = "beam"
        w.rod([a_, b_], 8, 8, 62, RUBY, normal=AXIS, fill=0.97)
        w.part = "eye"
        for q in (a_, b_):
            g_ = W.unit(b_ - a_)
            w.ring(q, g_, 24, 38, 14, 8, GOLD, fill=0.95)


def thief(w):
    """Without making a sound."""
    c = AXIS * 660 + _x * 30
    p, f, u, s = loose(c, AXIS, round_(1.0)[0])
    w.part = "rope"
    w.rod([p(-30, 40), AXIS * 1130], 15, 15, 46, GOLD, normal=f, fill=0.96)
    w = Big(w, c, 1.35)
    w.part = "thief"
    for k in range(6):
        w.ring(p(-84 + 26 * k, 4), f, 50 - 2 * abs(k - 3), 24, 12, 14, RUBY if k % 2 else JADE, fill=0.94)      # stripes. He insists
    ball_of(w, p(112, 26), 42, u, GOLD, 22, 12)
    w.part = "mask"
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.40 + u * 0.05)
        w.ring(p(112, 26) + n * 56, n, 17, 13, 13, 9, RUBY, fill=0.95)
        w.ring(p(112, 26) + n * 57, n, 5, 13, 11, 4, JADE, fill=0.95)
    ball_of(w, p(106, 42), 49, u, RUBY, 23, 12, skip=lambda x: float(x @ u) < 0.32)
    w.part = "limb"
    for e in (-1, 1):
        limb(w, [p(50, -6, e * 50), p(96, -60, e * 74), p(112, -104, e * 40)], 14, JADE, 24)
        for z in (-1, 0, 1):
            w.rod([p(114, -116, e * 40 + 10 * z), p(120, -140, e * 34 + 15 * z)], 8, 8, 16, GOLD, normal=f, fill=0.95)
        limb(w, [p(-90, 4, e * 24), p(-160, 30, e * 44), p(-226, -6, e * 40)], 18, RUBY, 26)
        w.plate(p(-246, 6, e * 40), f, u, (30, 16, 64), GOLD)


def cat(w):
    """The biggest there has ever been."""
    o, t = round_(1.75)
    c = o * 700 + AXIS * 60
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "plinth"                                           # she is not supposed to be up there either
    turned(w, p(0, -600), u, [(0, 150), (40, 116), (420, 104), (470, 140), (492, 140)], lambda x, q: W.BLUE, course=58, pane=56, thick=14)
    w = Big(w, p(0, -106), 1.45)
    w.part = "cat"
    turned(w, p(-16, -100), u, [(0, 74), (50, 80), (120, 56), (160, 36)], lambda x, q: GOLD, course=28, pane=28, thick=12)
    up = W.unit(f * 0.35 + u)                                   # looking up
    h = p(6, 96)
    ball_of(w, h, 56, up, GOLD, 25, 12)
    q = W.unit(f * 0.75 + u * 0.66)
    v = np.cross(s, q)
    for e in (-1, 1):
        n = W.unit(q + s * e * 0.42 + v * 0.12)
        w.ring(h + n * 69, n, 19, 13, 12, 10, JADE, fill=0.95)
        w.ring(h + n * 71, n, 7, 13, 12, 5, RUBY, fill=0.95)
        b_ = h + W.unit(up + s * e * 0.6 - q * 0.1) * 66
        w.rod([b_, b_ + W.unit(up + s * e * 0.25) * 58], 46, 14, 19, GOLD, normal=q, taper=lambda x: 1 - 0.8 * x, fill=0.95)
        for z in (-0.1, 0.1):
            w.rod([h + W.unit(q - v * 0.30 + s * e * 0.25) * 70, h + W.unit(q + v * (z - 0.25) + s * e * 1.1) * 112], 5, 5, 30, JADE, normal=q, fill=0.95)
    w.ring(h + W.unit(q - v * 0.22) * 69, q, 8, 12, 10, 5, RUBY, fill=0.95)
    limb(w, [p(40, -96, -30), p(50, -20, -34)], 17, GOLD, 26)
    limb(w, [p(40, -20, 34), p(96, 44, 44), p(120, 112, 40)], 17, GOLD, 26)                                 # one paw
    w.rod([p(-60, -88), p(-40, -92, 90), p(30, -92, 116), p(70, -80, 80)], 28, 26, 28, GOLD, normal=u, taper=lambda x: 1 - 0.4 * x, fill=0.94)


def guard(w):
    """At ten past, usually."""
    o, t = round_(4.55)
    c = o * 850 + AXIS * -400
    p, f, u, s = loose(c, AXIS, -o)
    w = Big(w, c, 1.3)
    w.part = "guard"
    turned(w, p(-10, -40), u, [(0, 62), (60, 72), (120, 56), (142, 26)], lambda x, q: RUBY, course=29, pane=28, thick=12)
    h = p(26, 134, 16)
    ball_of(w, h, 44, u, JADE, 23, 12)
    for e in (-1, 1):
        w.rod([h + f * 50 + s * e * 10 + u * 8, h + f * 50 + s * e * 20 + u * 2, h + f * 46 + s * e * 32 + u * 8], 8, 11, 13, GOLD, normal=f, fill=0.95)
        limb(w, [p(10, -36, e * 34), p(110, -36, e * 44), p(118, -112, e * 44)], 21, RUBY, 28)
        limb(w, [p(0, 86, e * 66), p(50, 30, e * 80), p(80, 20, e * 20)], 16, RUBY, 25)
    w.part = "cap"
    w.ring(h + u * 34, u, 48, 34, 14, 13, GOLD, fill=0.95)
    w.plate(h + u * 24 + f * 58, W.unit(u + f * 0.2), s, (34, 11, 62), GOLD)
    w.part = "zed"
    for k, r in enumerate((26, 38, 52)):
        q = p(40 + 24 * k, 220 + 76 * k, 20 + 44 * k)
        w.rod([q - s * r + u * r, q + s * r + u * r, q - s * r - u * r, q + s * r - u * r], 13 + 3 * k, 12, 30, JADE, normal=f, fill=0.95)


def exhibits(w):
    """Do not touch."""
    for k, f0 in enumerate((0.35, 2.75, 3.55, 5.5)):
        o, t = round_(f0)
        c = o * 850 + AXIS * -540
        w.part = "plinth"
        turned(w, c, AXIS, [(0, 96), (24, 72), (190, 66), (214, 92)], lambda x, q: W.BLUE, course=46, pane=44, thick=13)
        w.part = "vase"
        shape = ([(0, 34), (60, 82), (130, 90), (190, 40), (236, 32), (262, 54)], [(0, 40), (90, 54), (180, 80), (250, 88), (290, 60)])[k % 2]
        turned(w, c + AXIS * 226, AXIS, shape, lambda x, q, k=k: (JADE, RUBY, GOLD, JADE)[k] if int(x * 7) % 2 else (GOLD, JADE, RUBY, RUBY)[k], course=36, pane=36, thick=12)
    o, t = round_(3.34)                                         # her eyes follow you round the room
    c = o * 895 + AXIS * 130
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "portrait"
    for y in range(-4, 5):
        for x in range(-3, 4):
            if abs(x) == 3 or abs(y) == 4:
                w.plate(p(0, 52 * y, 52 * x), f, u, (48, 26, 48), GOLD)
    w.rod([p(6, 40 + 92 * math.sin(g), 72 * math.cos(g)) for g in np.linspace(0, math.tau, 21)[:-1]], 19, 14, 30, JADE, normal=f, fill=0.95, closed=True)
    for e in (-1, 1):
        w.ring(p(8, 58, e * 28), f, 15, 13, 12, 8, JADE, fill=0.95)
        w.ring(p(10, 58, e * 28 - 5), f, 5, 13, 11, 4, RUBY, fill=0.95)
        w.rod([p(6, -62, e * 24), p(6, -110, e * 90), p(6, -168, e * 112)], 22, 13, 32, RUBY, normal=f, fill=0.95)
    w.rod([p(8, 6, -22), p(8, 0, 0), p(8, 6, 22)], 10, 13, 18, RUBY, normal=f, fill=0.95)


def ropes(w):
    """And a notice."""
    w.part = "rail"
    for k in range(8):
        o, t = round_(math.tau * k / 8 + 0.2)
        c = o * 560 + AXIS * -540
        w.rod([c, c + AXIS * 170], 22, 22, 44, GOLD, normal=o, fill=0.95)
        ball_of(w, c + AXIS * 192, 24, AXIS, GOLD, 17, 10)
        o2 = round_(math.tau * (k + 1) / 8 + 0.2)[0]
        b_ = o2 * 560 + AXIS * -540
        w.rod([c * (1 - x) + b_ * x + W.unit(o + o2) * 38 * math.sin(math.pi * x) + AXIS * (165 - 60 * math.sin(math.pi * x)) for x in np.linspace(0.07, 0.93, 9)], 22, 22, 40, RUBY, normal=AXIS, fill=0.95)
    w.part = "tile"
    for i in range(8):
        r = 480 + 68 * i
        n = int(round(math.tau * r / 86))
        for j in range(n):
            o, t = round_(math.tau * j / n)
            w.plate(o * r + AXIS * -566, AXIS, o, (math.tau * r / n * 0.92, 13, 62), JADE if (i + j) % 2 and i in (1, 6) else W.BLUE)


def cut(d, more=0.0):
    return False


def build(w):
    thief(w)
    cat(w)
    guard(w)
    beams(w)
    diamond(w)
    exhibits(w)
    ropes(w)
    hall(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if float(d @ AXIS) < 0.85]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "mask", "thief", "limb", "rope", "cat", "guard", "cap", "zed", "beam", "eye", "facet", "glint", "portrait", "vase")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.0, 0.62) * 900 + AXIS * 470, at(0.0, 2.6) * 200 + AXIS * 330, AXIS, 106),
    "thief": eye(at(0.0, 0.55) * 560 + AXIS * 560, AXIS * 640 + _x * 30, AXIS, 92),
    "cat": eye(at(0.0, 1.35) * 420 + AXIS * 420, at(0.0, 1.75) * 700 + AXIS * 80, AXIS, 92),
    "guard": eye(at(0.0, 4.35) * 520 + AXIS * -160, at(0.0, 4.55) * 850 + AXIS * -270, AXIS, 92),
    "beams": eye(at(0.0, 5.0) * 900 + AXIS * 330, at(0.0, 2.6) * 300 + AXIS * -60, AXIS, 104),
    "portrait": eye(at(0.0, 3.62) * 560 + AXIS * 200, at(0.0, 3.34) * 895 + AXIS * 110, AXIS, 92),
    "above": eye(at(0.0, 3.6) * 330 + AXIS * 960, at(0.0, 1.2) * 200 + AXIS * 330, AXIS, 98),
}
PARTS = {"nucleus": "PuzzleBall", "cytoplasm": ("Midnight", "clumps"), "sky": "Hehashadthecake"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "StagBeetle", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
    {"species": "Gecko", "element": "Mass", "count": 3},
]
HIVES = []
