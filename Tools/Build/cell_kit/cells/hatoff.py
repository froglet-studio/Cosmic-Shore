"""A picture house, from inside the beam."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "hatoff"
SEED = 811
NAME = "Could You Take Your Hat Off"
DESCRIPTION = "A picture house, eleven minutes into the good bit. The light goes over all their heads to the screen, where the monster has just picked up the tram, and hardly anybody has seen it, because of the lady in row C. She was told that it was a smart evening. There is fruit on it. The boy behind her has saved up for this, and he has brought his catapult."
ORIGIN = {
    "maker": "built as a chapel, then a skating rink, and now it has a screen",
    "today": "the core of a cell is always in the way; here somebody has complained",
    "needs": "a core with a brim and some cherries, and light that you can fly down",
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


BACK = math.pi                                                  # the screen is at nought
LO, HI = -460.0, 560.0

def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def glass(z):
    return 1000.0


def screen(f, z):
    return abs(around(f, 0.0)) < 0.70 and -190 < z < 500


# the monster, the tram, and what is left of the town
PICTURE = (
    "......................o.....",
    "...oooooo............ooo....",
    "..ooooooooo.........oo......",
    "..oo.oooooo.........oo......",
    "..ooooooooooo......ooo......",
    "..oooo.v.v.........oo.......",
    "..ooooooooo.......ooo.......",
    ".....ooooo.......oooo.......",
    "jjjjjoooooo.....ooooo.......",
    "jvjvjoooooooooooooooo.......",
    "jjjjjooooooooooooooo......j.",
    ".j.j.oooooooooooooo......jjj",
    ".....oooooooooooooo..jj..jvj",
    "......ooooo..ooooo...jvj.jjj",
    "..j...oooo....oooo...jjj.jvj",
    ".jjj..ooooo...ooooo..jvj.jjj",
)


def show(w):
    wide, high = 1.32 / 28, 660.0 / 16
    for i, row in enumerate(PICTURE):
        z = 475 - high * (i + 0.5)
        for j, c in enumerate(row):
            o, t = round_(-0.66 + wide * (j + 0.5))
            w.part = "monster" if c == "o" else "town" if c in "jv" else "screen"
            if c == ".":
                continue
            w.plate(o * 962 + AXIS * z, o, t, (high * 0.92, 24 if c == "o" else 14, wide * 962 * 0.92), {"o": GOLD, "j": JADE, "v": RUBY}[c])
    w.part = "surround"
    q = lambda f, z: round_(f)[0] * 975 + AXIS * z
    for z in (-205, 508):
        w.rod([q(g, z) for g in np.linspace(-0.72, 0.72, 25)], 40, 28, 56, RUBY, normal=_x, fill=0.95)
    for e in (-1, 1):                                           # the curtains
        for k in range(6):
            g = e * (0.77 + 0.055 * k)
            w.rod([round_(g)[0] * (945 if k % 2 else 905) + AXIS * z for z in np.linspace(560, -540, 13)], 46, 26, 92, RUBY, normal=round_(g)[0], fill=0.96)


def hall(w):
    zs = np.linspace(-560, 600, 18)
    for k in range(17):
        z = (zs[k] + zs[k + 1]) / 2
        n = 60
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            x = abs(around(f, 0.0))
            if x < 1.08 and z > -560:
                if x < 0.70 and k > 4:
                    w.part = "sheet"
                    o, t = round_(f)
                    w.plate(o * 1000 + AXIS * z, o, t, (63, 12, math.tau * 1000 / n * 0.95), W.BLUE)
                    continue
                if x > 0.72:
                    continue
            if 6 <= k <= 12 and x > 1.2 and (j // 4) % 3 == 0:
                continue                                        # tall alcoves, open at the back
            o, t = round_(f)
            w.part = "wall"
            w.plate(o * 1000 + AXIS * z, o, t, (63, 14, math.tau * 1000 / n * 0.93), W.BLUE)
    w.part = "boards"
    for i in range(8):
        r = 490 + 64 * i
        n = int(round(math.tau * r / 150))
        for j in range(n):
            o, t = round_(math.tau * (j + 0.5 * (i % 2)) / n)
            w.plate(o * r + AXIS * -576, AXIS, t, (59, 13, math.tau * r / n * 0.94), W.BLUE)


def hat(w):
    """She was told that it was a smart evening."""
    for i in range(3):
        r = 505 + 66 * i
        n = 26 + 4 * i
        w.part = "brim"
        for j in range(n):
            o, t = round_(math.tau * (j + 0.5 * (i % 2)) / n)
            w.plate(o * r + AXIS * (-150 - 16 * i), W.unit(AXIS + o * 0.24), t, (62, 16, math.tau * r / n * 0.93), JADE)
    w.part = "band"
    for k in range(2):
        for j in range(30):
            o, t = round_(math.tau * (j + 0.5 * k) / 30)
            w.plate(o * (468 - 10 * k) + AXIS * (-92 + 62 * k), o, t, (57, 18, 92), GOLD)
    w.part = "fruit"
    up = lambda la, lo, r: at(la, lo) * r
    for la, lo, r, tone in ((0.86, 0.5, 84, RUBY), (0.98, 1.5, 84, RUBY), (0.80, 5.4, 92, JADE), (1.20, 3.4, 96, GOLD)):
        c = up(la, lo, 452 + r * 0.8)
        ball_of(w, c, r, at(la, lo), tone, 34, 13)
        w.rod([c + at(la, lo) * r * 0.95, c + at(la, lo) * (r + 50) + AXIS * 20], 14, 14, 26, JADE if tone != JADE else GOLD, normal=_x, fill=0.95)
    c = up(0.75, 2.6, 520)                                      # and a banana, or four
    for e in range(4):
        g = 2.2 + 0.24 * e
        w.rod([up(0.62 + 0.10 * k, g, 478 + 120 * math.sin(k * 0.62)) + AXIS * 14 * k for k in range(6)], 40, 34, 42, GOLD, normal=at(0.75, g), taper=lambda x: 0.55 + 0.45 * math.sin(math.pi * min(1, max(0, x))), fill=0.95)
    w.part = "feather"                                          # it was a very smart evening
    path = [up(1.0, 4.4, 470) + (AXIS * 0.80 - _y * 0.36) * 74 * k + _x * 7 * k * k for k in range(7)]
    w.rod(path, 14, 14, 50, GOLD, normal=_x, fill=0.95)
    for k in range(1, 7):
        go = W.unit(path[k] - path[k - 1])
        s = W.unit(np.cross(go, _x * 0.5 + _y))
        for e in (-1, 1):
            for h in (0.2, 0.7):
                q = path[k - 1] + (path[k] - path[k - 1]) * h
                l = 128 * math.sin(math.pi * (k + h) / 8.2)
                w.plate(q + W.unit(s * e + go * 0.5) * (l * 0.5 + 12), np.cross(go, s), W.unit(s * e + go * 0.5), (36, 11, l), JADE)


def beam(w):
    """Everything that anybody came to see is in here."""
    a_ = round_(BACK)[0] * 940 + AXIS * 505
    w.part = "beam"
    for g in range(6):
        for k in range(4):
            if g in (0, 5) or k in (0, 3):
                b_ = round_(-0.60 + 0.24 * g)[0] * 930 + AXIS * (478 - 170 * k)
                go = b_ - a_
                pts = [a_ + go * x for x in np.linspace(0.06, 1.0, 26)]
                run = []
                for q in pts:                                   # it stops where the hat starts
                    if np.linalg.norm(q) < 560:
                        break
                    run.append(q)
                if len(run) > 2:
                    w.rod(run, 11, 11, 66, W.BLUE if (g + k) % 2 else GOLD, normal=AXIS, fill=0.8)
    w.part = "projector"
    o, t = round_(BACK)
    for z in (-1, 0, 1):
        for e in (-1, 0, 1):
            if z or e:
                w.plate(o * 962 + AXIS * (505 + 70 * z) + t * 76 * e, o, t, (66, 20, 72), RUBY)
    w.ring(o * 930 + AXIS * 505, o, 44, 26, 18, 12, GOLD, fill=0.95)


def head_(w, p, f, u, s, h, skin, hair, k, up=0.0):
    ball_of(w, h, 40, u, skin, 21, 11)
    ball_of(w, h - f * 9 + u * 10, 47, u, hair, 22, 11, skip=lambda x: float(x @ f) > 0.15 and float(x @ u) < 0.62)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.40 + u * (0.1 + up))
        w.ring(h + n * 50, n, 13, 11, 10, 8, JADE if skin != JADE else RUBY, fill=0.95)


def seats(w):
    """Leaning left, or leaning right."""
    for row, (r, z, first) in enumerate(((640, -500, 0.40), (800, -420, 0.20), (930, -330, 0.0))):
        n = 5 + 2 * row
        for j in range(n):
            g = BACK + (j - (n - 1) / 2) * (0.40 if row == 0 else 0.33 if row == 1 else 0.26)
            o, t = round_(g)
            c = o * r + AXIS * z
            p, f, u, s = loose(c, AXIS, -o)
            w.part = "seat"
            for e in (-1, 1):
                for h in range(3):
                    w.plate(p(-46, 18 + 46 * h, e * 38), f, u, (72, 15, 44), RUBY if h == 2 else W.BLUE)
                w.plate(p(0, 0, e * 38), u, f, (72, 14, 76), W.BLUE)
            if row == 1 and j == n // 2:
                continue                                        # somebody is standing on this one
            if (row * 3 + j * 5) % 4 == 3:
                continue
            w.part = "crowd"
            lean = s * (30 if (j < n / 2) else -30)             # to see round it
            coat, skin, hair = ((JADE, GOLD, RUBY), (GOLD, JADE, RUBY), (RUBY, GOLD, JADE))[(j + row) % 3]
            turned(w, p(-6, 4), W.unit(u * 100 + lean), [(0, 44), (60, 48), (102, 24)], lambda x, q: coat, course=26, pane=27, thick=11)
            head_(w, p, f, u, s, p(0, 146) + lean * 1.4, skin, hair, 1.0, 0.25)


def boy(w):
    """He has saved up for this."""
    o, t = round_(BACK)
    p, f, u, s = loose(o * 800 + AXIS * -404, AXIS, -o)
    w = Big(w, o * 800 + AXIS * -404, 1.45)
    w.part = "boy"
    for e in (-1, 1):
        limb(w, [p(0, 0, e * 24), p(0, 86, e * 18)], 16, RUBY, 26)
    turned(w, p(0, 84), u, [(0, 40), (60, 45), (100, 24)], lambda x, q: JADE if int(x * 5) % 2 else GOLD, course=20, pane=26, thick=11)
    h = p(0, 226)
    head_(w, p, f, u, s, h, GOLD, RUBY, 1.0)
    w.rod([h + f * 46 - u * 15 - s * 14, h + f * 48 - u * 21, h + f * 46 - u * 15 + s * 14], 8, 9, 14, RUBY, normal=f, fill=0.95)
    limb(w, [p(0, 172, 44), p(60, 196, 60), p(128, 214, 44)], 12, JADE, 24)
    limb(w, [p(0, 172, -44), p(-30, 190, -84), p(16, 214, -58)], 12, JADE, 24)
    w.part = "catapult"
    w.rod([p(132, 170, 44), p(132, 236, 44)], 15, 15, 22, GOLD, normal=f, fill=0.95)
    for e in (-1, 1):
        w.rod([p(132, 236, 44), p(134, 262, 44 + e * 34), p(134, 304, 44 + e * 38)], 14, 14, 22, GOLD, normal=f, fill=0.95)
        w.rod([p(134, 300, 44 + e * 38), p(24, 222, -44)], 7, 7, 34, RUBY, normal=u, fill=0.92)
    ball_of(w, p(16, 222, -46), 15, u, JADE, 11, 8)


def usher(w):
    """With ice cream, and views on catapults."""
    g = BACK + 1.02
    o, t = round_(g)
    c = o * 760 + AXIS * -560
    p, f, u, s = loose(c, AXIS, at(0.0, BACK) * 800 - o * 760)
    w = Big(w, c, 1.55)
    w.part = "usher"
    turned(w, p(0, 0), u, [(0, 72), (90, 54), (130, 36), (190, 46), (226, 22)], lambda x, q: RUBY, course=30, pane=30, thick=12)
    head_(w, p, f, u, s, p(0, 266), GOLD, JADE, 1.0)
    turned(w, p(0, 306), u, [(0, 32), (34, 30)], lambda x, q: GOLD, course=17, pane=22, thick=11)
    for x in range(3):
        for z in range(-2, 3):
            w.plate(p(58 + 34 * x, 150, z * 36), u, f, (33, 12, 31), JADE)
    for z in range(-1, 2):
        c2 = p(92, 168, z * 52)
        turned(w, c2, u, [(0, 7), (36, 18)], lambda x, q: GOLD, course=18, pane=16, thick=9)
        ball_of(w, c2 + u * 52, 21, u, (RUBY, W.BLUE, RUBY)[z + 1], 15, 9)
    for e in (-1, 1):
        limb(w, [p(0, 196, e * 48), p(34, 150, e * 84), p(84, 146, e * 92)], 12, RUBY, 24)


def cut(d, more=0.0):
    return False


def build(w):
    boy(w)
    usher(w)
    hat(w)
    seats(w)
    show(w)
    beam(w)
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
    Q.first(w, "boy", "catapult", "fruit", "feather", "usher", "crowd", "monster", "town", "brim", "band")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.0, 4.85) * 900 + AXIS * 430, at(0.0, 0.75) * 330 + AXIS * 110, AXIS, 106),
    "screen": eye(at(0.0, 0.85) * 640 + AXIS * 330, at(0.0, 0.0) * 960 + AXIS * 140, AXIS, 104),
    "row": eye(at(0.0, 2.35) * 900 + AXIS * 330, at(0.0, 5.6) * 420 + AXIS * 40, AXIS, 106),
    "boy": eye(at(0.0, BACK - 0.62) * 640 + AXIS * 130, at(0.0, BACK) * 800 + AXIS * -130, AXIS, 92),
    "crowd": eye(at(0.0, BACK + 0.95) * 640 + AXIS * 110, at(0.0, BACK + 0.1) * 840 + AXIS * -260, AXIS, 100),
    "usher": eye(at(0.0, BACK + 1.62) * 800 + AXIS * -110, at(0.0, BACK + 1.02) * 760 + AXIS * -230, AXIS, 92),
    "beam": eye(at(0.0, BACK + 0.12) * 720 + AXIS * 640, at(0.0, 0.0) * 900 + AXIS * 180, AXIS, 100),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Dust", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Crayfish", "element": "Time", "count": 4},
    {"species": "Siskin", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
    {"species": "Bee", "element": "Mass", "count": 3},
]
HIVES = []
