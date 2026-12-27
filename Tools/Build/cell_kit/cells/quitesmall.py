"""An ice cave, with a snowball coming down it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "quitesmall"
SEED = 809
NAME = "It Started Quite Small"
DESCRIPTION = "An ice cave with a snowball in it, on the way down. It was about the size of a bun when it was thrown. Since then it has met two people on skis, a fir tree, a sledge, a signpost that said slow, and a moose. They are all still in it and most of them are the right way out. At the bottom there is a small house, and a man has opened the door to see what the noise is."
ORIGIN = {
    "maker": "thrown by somebody very young, at somebody else, and missed",
    "today": "things fly round the core of a cell; these have been picked up by it",
    "needs": "a core that has collected things, and a cave of ice that leads down",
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


DOWN = W.unit(_x * 0.92 - AXIS * 0.38)                          # the way it is going
LO, HI = -520.0, 520.0


def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def glass(z):
    return math.sqrt(1080.0 ** 2 - z * z)


def bulge(d):
    x, y, z = float(d @ _x), float(d @ _y), float(d @ AXIS)
    return 1065 + 42 * math.sin(4 * y + 3 * z) + 34 * math.sin(6 * z - 2 * x + 1)


def open_(d):
    """Where the ice is thin enough to see out."""
    x, y, z = float(d @ _x), float(d @ _y), float(d @ AXIS)
    if angle(d, -DOWN) < 0.62:
        return True                                             # it came in here
    return math.sin(5.2 * y + 2.2 * x) * math.sin(4.4 * z - 1.5 * x + 0.6) > 0.42


def ice(w):
    rows = 27
    for k in range(rows):
        la = -1.47 + 2.94 * (k + 0.5) / rows
        n = max(6, int(round(math.tau * math.cos(la) * 1065 / 104)))
        for j in range(n):
            d = at(la, math.tau * (j + 0.5 * (k % 2)) / n)
            if open_(d):
                continue
            r = bulge(d)
            u, v = W.unit(np.cross(AXIS, d)), W.unit(np.cross(d, np.cross(AXIS, d)))
            a_, b_ = W.unit(d + u * 0.02), W.unit(d + v * 0.02)
            g1, g2 = a_ * bulge(a_) - d * r, b_ * bulge(b_) - d * r
            rim = any(open_(W.unit(d + h)) for h in (u * 0.10, -u * 0.10, v * 0.11, -v * 0.11))
            w.part = "edge" if rim else "ice"
            w.plate(d * r, W.unit(np.cross(g2, g1)), W.unit(g1), (2.94 / rows * r * 0.93, 11 if rim else 15, math.tau * math.cos(la) * r / n * 0.92), JADE if rim else W.BLUE)
    w.part = "icicle"
    for i, d in enumerate(W.fibonacci(150)):
        if float(d @ AXIS) < 0.32 or open_(d):
            continue
        tall = 110 + 190 * ((i * 0.618) % 1)
        c = d * (bulge(d) - 22)
        for g in range(3):
            q = W.tangent_pair(AXIS)
            o = q[0] * math.cos(g * 2.094) + q[1] * math.sin(g * 2.094)
            w.rod([c + o * 15, c - AXIS * tall], 26, 9, 52, W.BLUE if i % 6 else JADE, normal=o, taper=lambda x: 1 - 0.85 * x, fill=0.95)


def snowball(w):
    """Getting on for the size of a church."""
    w.part = "lump"
    for i, d in enumerate(W.fibonacci(60)):
        if i % 2:
            u, v = W.tangent_pair(d)
            r = 60 + 34 * ((i * 0.618) % 1)
            for a_ in range(2):
                m = 5 + 3 * a_
                for k in range(m):
                    g = math.tau * k / m
                    q = W.unit(d + (u * math.cos(g) + v * math.sin(g)) * (r * (0.35 + 0.55 * a_)) / 450)
                    w.plate(q * (478 - 16 * a_), W.unit(q + (u * math.cos(g) + v * math.sin(g)) * 0.4 * a_), W.unit(np.cross(q, u * math.cos(g) + v * math.sin(g))), (r * 0.5, 15, math.tau * r * (0.35 + 0.55 * a_) / m * 0.86), W.BLUE)


def stuck(w, la, lo, k):
    d = at(la, lo)
    p, f, u, s = loose(d * 452, d, at(0.25, 0.35) * 1000 - d * 452)
    return p, f, u, s, Big(w, d * 452, k)


def skier_down(w):
    """The wrong way out."""
    p, f, u, s, w = stuck(w, 1.15, 0.9, 1.75)
    w.part = "skier"
    for e in (-1, 1):
        limb(w, [p(0, -6, e * 30), p(20, 60, e * 44), p(-6, 126, e * 60 + 10)], 22, RUBY, 27)
        g = W.unit(f + u * 0.25 * e + s * 0.2 * e)
        q = p(-6, 146, e * 60 + 10)
        w.rod([q - g * 130, q + g * 90, q + g * 130 + u * 26], 32, 11, 44, GOLD, normal=np.cross(g, s), fill=0.95)


def skier_up(w):
    """He is waving, or he would like you to think so."""
    p, f, u, s, w = stuck(w, 0.42, 5.35, 1.8)
    w.part = "skier"
    turned(w, p(0, -10), u, [(0, 56), (50, 54), (92, 24)], lambda x, q: GOLD, course=26, pane=27, thick=15)
    ball_of(w, p(6, 128), 42, u, JADE, 22, 12)
    for e in (-1, 1):
        w.ring(p(6, 128) + W.unit(f + s * e * 0.42 + u * 0.1) * 55, W.unit(f + s * e * 0.42), 17, 13, 12, 10, RUBY, fill=0.95)
        limb(w, [p(0, 74, e * 50), p(10, 110, e * 100), p(16, 190, e * 116)], 15, GOLD, 24)
        ball_of(w, p(17, 208, e * 118), 19, u, RUBY, 14, 9)
    w.ring(p(48, 106), f, 10, 13, 11, 6, RUBY, fill=0.95)
    turned(w, p(4, 158), u, [(0, 38), (26, 34), (64, 12)], lambda x, q: RUBY if int(x * 4) % 2 else GOLD, course=20, pane=22, thick=11)
    ball_of(w, p(4, 234), 14, u, JADE, 11, 8)


def moose(w):
    """It was only standing there."""
    p, f, u, s, w = stuck(w, 0.36, 1.75, 1.9)
    w.part = "moose"
    limb(w, [p(-30, -10), p(-6, 50), p(20, 90)], 42, GOLD, 30)
    ball_of(w, p(34, 122), 44, u, GOLD, 24, 12)
    limb(w, [p(60, 112), p(130, 86)], 33, GOLD, 28)
    ball_of(w, p(148, 80), 37, u, JADE, 21, 11)
    for e in (-1, 1):
        n = W.unit(f * 0.8 + s * e * 0.6 + u * 0.5)
        w.ring(p(34, 122) + n * 58, n, 15, 13, 12, 9, JADE, fill=0.95)
        w.ring(p(34, 122) + n * 60, n, 5, 13, 11, 4, RUBY, fill=0.95)
        w.part = "antler"
        a_ = p(16, 156, e * 26)
        w.rod([a_, p(6, 176, e * 80), p(4, 204, e * 140)], 24, 20, 30, RUBY, normal=f, fill=0.95)
        for k in range(5):
            b_ = p(5, 190 + 5 * k, e * (92 + 26 * k))
            w.rod([b_, b_ + u * (74 - 6 * k) + s * e * (6 + 14 * k)], 24, 14, 30, RUBY, normal=f, taper=lambda x: 1 - 0.55 * x, fill=0.95)
        w.part = "moose"
        w.rod([p(10, 128, e * 40), p(0, 134, e * 84)], 26, 11, 24, GOLD, normal=f, taper=lambda x: 1 - 0.6 * x, fill=0.95)


def tree(w):
    p, f, u, s, w = stuck(w, 0.62, 3.6, 1.7)
    w.part = "fir"
    w.rod([p(0, -8), p(0, 60)], 30, 30, 32, GOLD, normal=f, fill=0.95)
    for k in range(4):
        turned(w, p(0, 40 + 58 * k), u, [(0, 104 - 22 * k), (76, 24 - 4 * k)], lambda x, q: JADE, course=40, pane=34, thick=12)


def sledge(w):
    p, f, u, s, w = stuck(w, -0.55, 1.3, 1.7)
    w.part = "sledge"
    for e in (-1, 1):
        w.rod([p(e * 46, -10), p(e * 46, 170), p(e * 46, 210, 30), p(e * 46, 190, 66)], 16, 20, 40, GOLD, normal=f, fill=0.95)
    for k in range(5):
        w.rod([p(-62, 30 + 34 * k, -14), p(62, 30 + 34 * k, -14)], 25, 11, 42, RUBY, normal=s, fill=0.95)


def signpost(w):
    p, f, u, s, w = stuck(w, -0.42, 5.1, 1.7)
    w.part = "sign"
    w.rod([p(0, -8), p(0, 190)], 20, 20, 40, GOLD, normal=f, fill=0.95)
    for x in range(-2, 3):
        for y in range(2):
            w.plate(p(16, 176 + 38 * y, x * 40), f, u, (37, 12, 35), RUBY)
    for x in (-1, 0, 1):                                        # it said slow
        w.rod([p(26, 160, x * 46 - 14), p(26, 232, x * 46 + 10)], 12, 10, 34, JADE, normal=f, fill=0.95)


def home(w):
    """To see what the noise is."""
    d = W.unit(DOWN + AXIS * -0.12)
    c = d * 905
    p, f, u, s = loose(c, AXIS, -DOWN)
    w.part = "house"
    for z in range(-3, 4):
        for y in range(5):
            if abs(z) <= 1 and y < 4 and z != 1 or (z in (2, 3) and y in (2, 3)):
                continue                                        # the door, and a window
            w.plate(p(0, -110 + 46 * y, z * 48), f, u, (45, 22, 43), GOLD if (y + z) % 2 else JADE)
    for e in (-1, 1):
        for k in range(5):
            for x in range(3):
                w.plate(p(30 - 54 * x, 236 - 30 * k + 4, e * (22 + 42 * k)), W.unit(u + s * e * 0.72), f, (50, 22, 51), RUBY)
    for k in range(4):
        w.plate(p(16 + 40 * math.sin(1.0) * k * 0.9, -20, -72 - 10 * k), W.unit(s + f * 0.3), u, (34, 13, 170), JADE)
    w = Big(w, p(46, -112, -10), 1.3)
    w.part = "man"
    p, f, u, s = loose(p(46, -112, -10), AXIS, -DOWN)
    turned(w, p(0, 0), u, [(0, 44), (70, 46), (120, 24)], lambda x, q: JADE if int(math.degrees(q) / 30) % 2 else W.BLUE, course=28, pane=24, thick=11)   # a nightshirt
    ball_of(w, p(0, 152), 36, u, GOLD, 20, 11)
    for e in (-1, 1):
        w.ring(p(0, 152) + W.unit(f + s * e * 0.42 + u * 0.2) * 48, W.unit(f + s * e * 0.4), 14, 12, 11, 9, JADE, fill=0.95)
        w.ring(p(0, 152) + W.unit(f + s * e * 0.42 + u * 0.2) * 50, W.unit(f + s * e * 0.4), 5, 12, 10, 4, RUBY, fill=0.95)
    w.ring(p(44, 132), f, 9, 11, 10, 6, RUBY, fill=0.95)
    w.rod([p(-4, 186), p(-10, 220, 10), p(-6, 226, 46), p(-2, 196, 62)], 36, 30, 22, RUBY, normal=f, taper=lambda x: 1 - 0.6 * x, fill=0.94)
    ball_of(w, p(-2, 182, 64), 12, u, GOLD, 10, 8)


def spray(w):
    """What has not stuck yet."""
    w.part = "flake"
    for k in range(64):
        d = W.unit(-DOWN + 0.75 * W.fibonacci(64)[k])
        c = d * (560 + 420 * ((k * 0.618) % 1))
        g = W.fibonacci(64)[(k * 17) % 64]
        q = 22 + 26 * ((k * 0.377) % 1)
        w.plate(c, g, W.tangent_pair(g)[0], (q, q * 0.7, q * 1.2), JADE if k % 3 == 0 else W.BLUE)


def cut(d, more=0.0):
    return open_(d)


def build(w):
    home(w)
    skier_down(w)
    skier_up(w)
    moose(w)
    tree(w)
    sledge(w)
    signpost(w)
    snowball(w)
    spray(w)
    ice(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not open_(x) and float(x @ AXIS) > 0][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "man", "moose", "antler", "skier", "fir", "sledge", "sign", "house", "lump")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.25, 0.35) * 1000, at(0.30, 0.35) * 330, AXIS, 108),
    "moose": eye(at(0.42, 0.95) * 960, at(0.36, 1.75) * 690, AXIS, 88),
    "skier": eye(at(0.36, 6.1) * 960, at(0.42, 5.35) * 680, AXIS, 88),
    "home": eye(W.unit(DOWN + _y * 0.75 + AXIS * 0.35) * 640, DOWN * 890 - AXIS * 60, AXIS, 96),
    "behind": eye(W.unit(-DOWN + _y * 0.4) * 900, at(0.3, 2.9) * 420, AXIS, 100),
    "legs": eye(at(0.62, 5.9) * 960, at(1.1, 0.9) * 610, AXIS, 90),
    "sledge": eye(at(-0.25, 0.75) * 930, at(-0.5, 1.3) * 590, AXIS, 94),
}
PARTS = {"nucleus": "Allotment", "cytoplasm": ("Downhill", "even"), "sky": "Warmerbynow"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Seal", "element": "Mass", "count": 4},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Hare", "element": "Charge", "count": 4},
    {"species": "Ant", "element": "Space", "count": 4},
    {"species": "Chameleon", "element": "Mass", "count": 3},
]
HIVES = []
