"""The inside of a Christmas cracker, in the instant after it is pulled."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "youkeepthehat"
SEED = 659
NAME = "You Keep the Hat"
DESCRIPTION = "The inside of a Christmas cracker, in the instant after it is pulled. It has torn all the way round the middle, and an uncle has one end and a small girl has the other, and each of them is sure of having won. Out comes a paper crown, a set of tiny screwdrivers, a moustache, a frog that jumps, and a joke. It is the one about the snowman. You already know it, and you will ask to hear it again."
ORIGIN = {
    "maker": "rolled at a kitchen table by somebody who heard a log spit in the fire and wanted that, with a hat in",
    "today": "a cell comes to an end slowly, by withering; this one goes all at once, and everybody cheers",
    "needs": "a wall that tears along a line when both ends of a cell are pulled",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([1.0, 0.0, 0.0]))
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


LO, HI = -520.0, 520.0


def glass(z):
    """A barrel, pinched twice, with a frill beyond each pinch."""
    z = abs(z)
    if z < 520:
        return 905 - 40 * (z / 520) ** 2
    if z < 740:
        t = (z - 520) / 220
        return 865 - 545 * (t * t * (3 - 2 * t))
    t = min(1.0, (z - 740) / 290)
    return 320 + 130 * math.sin(t * math.pi / 2)


def tear(f):
    """Where the edge of the paper is, on the way round."""
    return 200 + 74 * abs(((f * 11 / math.tau) % 1) * 2 - 1) + 34 * math.sin(3 * f + 1)


def paper(w):
    zs = list(np.linspace(0, 520, 10)) + list(np.linspace(560, 740, 6)) + list(np.linspace(790, 1025, 6))
    for e in (-1, 1):
        for k, (z0, z1) in enumerate(zip(zs, zs[1:])):
            z = (z0 + z1) / 2
            r = glass(z)
            L = math.hypot(z1 - z0, glass(z1) - glass(z0))
            n = 60 if z < 520 else 36 if z < 740 else 30
            for j in range(n):
                f = math.tau * (j + (0.5 * (k % 2) if z > 520 else 0.0)) / n
                if z < tear(f if e > 0 else f + 0.29):
                    continue
                o = _x * math.cos(f) + _y * math.sin(f)
                t = -_x * math.sin(f) + _y * math.cos(f)
                m = W.unit(o * (z1 - z0) - AXIS * e * (glass(z1) - glass(z0)))
                torn = z - (z1 - z0) < tear(f if e > 0 else f + 0.29)
                pleat = 16 * (j % 2) if z > 520 else 0
                star = z < 520 and j % 10 == 0
                w.part = "edge" if torn else "stripe" if z > 740 or star else "paper"
                w.plate(o * (r + pleat) + AXIS * e * z, m, t, (L * 0.94, 13, math.tau * r / n * 0.93), GOLD if torn else (RUBY if j % 2 else JADE) if z > 740 else RUBY if star else W.BLUE)
        w.part = "ribbon"
        c = AXIS * e * 748
        w.ring(c, AXIS, 368, 46, 20, 40, GOLD, fill=0.95)
        for g in (-1, 1):                                       # a bow
            o = _x * math.cos(0.8) + _y * math.sin(0.8)
            t = -_x * math.sin(0.8) + _y * math.cos(0.8)
            q = c + o * 392
            w.rod([q + t * g * 230 * math.sin(x) * (0.6 + 0.4 * math.sin(x)) + o * 190 * math.sin(x * 2) * 0.7 + o * 60 * math.sin(x) for x in np.linspace(0, math.pi, 15)], 46, 13, 40, GOLD, normal=AXIS * e, fill=0.94)


def pull(w, e, tone, k):
    """Whoever has this end has won."""
    w.part = "hand"
    f0 = 2.4 if e > 0 else 5.2
    spot = lambda f, z, up=0.0: (_x * math.cos(f) + _y * math.sin(f)) * (glass(z) + up) + AXIS * e * z
    for i in range(4):
        z = 800 + 52 * i * k
        limb(w, [spot(f0 + (0.35 + 2.1 * t) * (1 if e > 0 else -1), z, 56) for t in np.linspace(0, 1, 8)], 28 * k, GOLD, 34)
    limb(w, [spot(f0 - (0.35 + 1.5 * t) * (1 if e > 0 else -1), 800 + 40 * t, 58) for t in np.linspace(0, 1, 6)], 32 * k, GOLD, 34)
    for i in range(-2, 3):
        for j in range(4):
            q = spot(f0 + i * 0.17, 800 + 56 * j, 84)
            o = W.unit(q - AXIS * float(q @ AXIS))
            w.plate(q, o, AXIS, (72, 15, 52), GOLD)
    w.part = "cuff"
    o = _x * math.cos(f0) + _y * math.sin(f0)
    for i in range(3):
        w.ring(o * (600 + 52 * i) + AXIS * e * (858 - 14 * i), W.unit(o - AXIS * e * 0.25), 96, 46, 15, 17, W.BLUE if i == 0 else tone, fill=0.94)


def bang(w):
    """You always jump."""
    w.part = "bang"
    for k in range(34):
        f = math.tau * k / 34 + 0.05 * math.sin(k * 5.0)
        z = 60 * math.sin(k * 2.3)
        o = _x * math.cos(f) + _y * math.sin(f)
        r0, r1 = 880 + 40 * (k % 3), 1060 + 40 * (k % 2)
        g = W.unit(o + AXIS * z / 300)
        w.rod([o * r0 + AXIS * z, o * r0 + AXIS * z + g * (r1 - r0)], 22, 14, 44, GOLD if k % 2 else RUBY, normal=AXIS, taper=lambda t: 1 - 0.75 * t, fill=0.94)
    w.part = "snap"                                             # the strip that does it, in its two halves
    for e in (-1, 1):
        w.rod([_y * -700 + _x * 120 + AXIS * e * z for z in np.linspace(60, 700, 13)], 44, 11, 50, JADE, normal=_y, fill=0.94)


def crown(w):
    """It fits nobody. You will be wearing it at midnight."""
    p, f, u, s = loose(_y * 640 + _x * 130 + AXIS * -40, _y + _x * 0.35 + AXIS * 0.2, AXIS)
    w.part = "crown"
    n = 40
    for j in range(n):
        g = math.tau * j / n
        o = f * math.cos(g) + s * math.sin(g)
        r = 176
        tall = 60 + 92 * (1 - abs(((j / 5) % 1) * 2 - 1))
        for y in range(int(tall // 30) + 1):
            w.plate(p(0, 0) + o * (r + 0.10 * y * 30) + u * y * 31, o, u, (math.tau * r / n * 0.93, 11, 29), RUBY)
        if j % 5 == 2:
            ball_of(w, p(0, 0) + o * (r + 18) + u * (tall + 26), 17, u, GOLD, 14, 9)


def tools(w):
    """For very small emergencies."""
    for i in range(5):
        c = _x * 700 + _y * (-260 + 118 * i) + AXIS * (90 * math.sin(i * 1.4))
        p, f, u, s = loose(c, AXIS * 0.7 + _x * 0.5 + _y * 0.25 * math.sin(i * 2.0), _x)
        w.part = "tool"
        turned(w, p(0, -150), u, [(0, 22), (20, 32), (104, 32), (124, 17)], lambda t, q: (RUBY, JADE)[i % 2], course=26, pane=22, thick=10)
        w.rod([p(0, -24), p(0, 120)], 14, 14, 36, GOLD, normal=f, fill=0.95)
        w.rod([p(0, 122), p(0, 158)], 27, 9, 34, GOLD, normal=f, taper=lambda t: 1 - 0.3 * t, fill=0.95)


def moustache(w):
    p, f, u, s = loose(_x * -690 + _y * 200 + AXIS * 130, _y + AXIS * 0.2, _x)
    w = Big(w, p(0, 0), 1.5)
    w.part = "moustache"
    for e in (-1, 1):
        for k in range(4):
            y = 26 - 19 * k
            w.rod([p(0, y * 0.5, e * 8), p(0, y + 24, e * 70), p(0, y - 4, e * 140), p(0, y * 0.6 + 6, e * 196), p(0, 56, e * (232 - 4 * k)), p(0, 90 - 8 * k, e * 214)][: 6 if k < 2 else 4], 21, 17, 30, RUBY, normal=f, taper=lambda t: 1 - 0.55 * t, fill=0.95)


def frog(w):
    """It jumps exactly once, and then it is under the piano."""
    p, f, u, s = loose(_x * -520 + _y * -420 + AXIS * -170, -_x * 0.4 - _y * 0.1 + AXIS * 0.7, AXIS + _x * 0.4)
    w = Big(w, p(0, 0), 1.35)
    w.part = "frog"
    ball_of(w, p(0, 0), 60, W.unit(f + u * 0.4), JADE, 25, 11, tall=1.3)
    for e in (-1, 1):
        ball_of(w, p(54, 58, e * 34), 23, u, GOLD, 15, 10)
        w.ring(p(72, 64, e * 40), W.unit(f + s * e * 0.4), 9, 10, 9, 7, RUBY, fill=0.95)
        limb(w, [p(-50, -10, e * 48), p(-20, -16, e * 104), p(-116, -54, e * 92), p(-190, -84, e * 120)], 15, JADE, 26)
        limb(w, [p(42, -34, e * 44), p(84, -66, e * 76), p(126, -58, e * 84)], 13, JADE, 24)
        for g in (-1, 0, 1):
            w.rod([p(-190, -84, e * 120), p(-232, -92 + 4 * g, e * 124 + 26 * g)], 13, 10, 36, JADE, normal=u, fill=0.95)
    w.rod([p(76, 10, z) for z in (-44, -16, 16, 44)], 10, 10, 26, RUBY, normal=f, fill=0.95)


def joke(w):
    """What do snowmen have for breakfast?"""
    p, f, u, s = loose(_y * -640 + _x * 30 + AXIS * 230, _y * 0.75 - _x * 0.65, AXIS)
    w = Big(w, p(0, 0), 1.15)
    w.part = "joke"
    for x in range(-6, 7):
        for y in range(-2, 3):
            curl = 46 * (x / 6) ** 3
            line_ = y != 0 and abs(y) < 2 and -5 < x < 5 and (x + y) % 4 != 0
            w.plate(p(x * 40, y * 40) + np.cross(f, u) * curl, W.unit(np.cross(f, u) - f * 0.5 * (x / 6) ** 2), u, (37, 11, 37), RUBY if line_ else JADE)


def trinkets(w):
    # a spinning top, a die, a whistle and a fish that tells your fortune
    p, f, u, s = loose(_x * 420 + _y * 500 + AXIS * 300, _y + AXIS * 0.4, AXIS)
    plain = w
    w = Big(plain, p(0, 0), 1.3)
    w.part = "top"
    turned(w, p(0, -96), u, [(0, 8), (50, 46), (84, 92), (104, 88), (120, 30), (190, 14), (204, 18)], lambda t, q: JADE if 0.35 < t < 0.55 else RUBY, course=25, pane=28, thick=11)
    p, f, u, s = loose(_x * 460 + _y * -470 + AXIS * -330, _y + _x * 0.5 + AXIS * 0.3, AXIS + _x * 0.3)
    w = Big(plain, p(0, 0), 1.25)
    w.part = "die"
    for m, a_, b_ in ((f, u, s), (-f, u, s), (u, f, s), (-u, f, s), (s, f, u), (-s, f, u)):
        for i in range(-1, 2):
            for j in range(-1, 2):
                w.plate(p(0, 0) + m * 78 + a_ * i * 49 + b_ * j * 49, m, a_, (46, 14, 46), RUBY if (i == j if abs(float(m @ f)) > 0.5 else i == 0 == j if abs(float(m @ u)) > 0.5 else abs(i) == 1 == abs(j)) else GOLD)
    p, f, u, s = loose(_x * -470 + _y * 470 + AXIS * -330, _x * -0.6 + _y, AXIS)
    w = Big(plain, p(0, 0), 1.25)
    w.part = "fish"
    for x in range(-5, 6):
        half = 66 * math.sqrt(max(0.0, 1 - (x / 5.4) ** 2)) if x > -4 else 26 + 26 * (-3 - x)
        for y in range(-2, 3):
            if abs(y) * 33 < half:
                w.plate(p(x * 36, y * 33, 40 * math.sin(x * 0.35)), W.unit(s - f * 0.45 * math.cos(x * 0.35)), f, (31, 10, 34), GOLD if (x, y) == (4, 0) else RUBY)


def confetti(w):
    w.part = "confetti"
    for k in range(120):
        d = W.fibonacci(120)[k]
        r = 520 + 330 * ((k * 0.61803) % 1)
        q = d * r
        if abs(float(q @ AXIS)) > 480:
            continue
        g = W.unit(np.cross(d, W.fibonacci(37)[k % 37]))
        w.plate(q, W.unit(d + g * 0.7), g, (24, 9, 24), W.TEAMS[k % 3])


def cut(d, more=0.0):
    return False


def build(w):
    crown(w)
    tools(w)
    moustache(w)
    frog(w)
    joke(w)
    trinkets(w)
    for e, tone, k in ((-1, RUBY, 1.0), (1, JADE, 0.72)):
        pull(w, e, tone, k)
    bang(w)
    paper(w)
    confetti(w)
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
    Q.first(w, "crown", "tool", "moustache", "frog", "joke", "die", "top", "fish")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(_y * -330 + _x * -640 + AXIS * 390, _y * 330 + _x * 260 + AXIS * -120, _y, 106),
    "crown": eye(_y * 720 + _x * -330 + AXIS * 230, _y * 680 + _x * 130 + AXIS * -40, _y, 90),
    "tools": eye(_x * 520 + _y * 130 + AXIS * -400, _x * 700 + _y * -40 + AXIS * 40, _y, 100),
    "frog": eye(_x * -640 + _y * -160 + AXIS * 240, _x * -540 + _y * -430 + AXIS * -170, _y, 92),
    "moustache": eye(_x * -470 + _y * 430 + AXIS * 330, _x * -690 + _y * 220 + AXIS * 130, _y, 96),
    "joke": eye(_y * -470 + _x * -330 + AXIS * 400, _y * -640 + _x * 30 + AXIS * 230, _y, 96),
    "tear": eye(_x * 560 + _y * 560 + AXIS * -420, _y * 800 + _x * -300 + AXIS * 60, AXIS, 100),
    "end": eye(AXIS * 560 + _y * 420, AXIS * 1000, _y, 100),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Snowflake", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Penguin", "element": "Mass", "count": 3},
]
HIVES = []
