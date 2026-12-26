"""The pocket of a pool table, with the black on its way into it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "calledit"
SEED = 859
NAME = "Called It"
DESCRIPTION = "The corner pocket of a pool table, on the last ball of the last frame. The black is the core, and it is over the hole. It is not in yet. Up on the cloth there is a player with one eye shut, who has not breathed since the cushion, and an opponent who has begun to say bad luck. In the net there are five that went in earlier, and one of them was not meant to."
ORIGIN = {
    "maker": "strung by hand, one knot for each time that somebody missed",
    "today": "everything in a cell falls toward the core; here it is the core that is falling",
    "needs": "a net you can see out of, a green floor for a roof, and a number",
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


LO, HI = -460.0, 60.0
TABLE = 170.0
CUE = 0.7                                                       # where it was played from

def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def glass(z):
    return net_r(z)


def net_r(z):
    """It has some weight in it."""
    x = min(1.0, max(0.0, (120.0 - z) / 1010.0))
    return 565.0 + 210.0 * math.sin(math.pi * min(1.0, x * 1.55)) if x < 0.32 else 775.0 * math.sqrt(max(0.0, 1 - ((x - 0.32) / 0.70) ** 2))


def black(d):
    """A white spot, and an eight."""
    f = W.unit(at(0.0, CUE + 0.75) + AXIS * 0.52)
    s = W.unit(np.cross(AXIS, f))
    u = np.cross(f, s)
    if float(d @ f) < 0.5:
        return None
    x, y = float(d @ s), float(d @ u)
    if math.hypot(x, y) > 0.55:
        return None
    for c, r in ((0.17, 0.135), (-0.15, 0.17)):
        if abs(math.hypot(x, y - c) - r) < 0.062:
            return RUBY
    return GOLD


def cloth(w):
    w.part = "cloth"
    for i in range(8):
        r = 592 + 66 * i
        n = int(round(math.tau * r / 128))
        for j in range(n):
            o, t = round_(math.tau * (j + 0.5 * (i % 2)) / n)
            w.plate(o * r + AXIS * TABLE, AXIS, t, (61, 13, math.tau * r / n * 0.94), JADE)
    w.part = "brass"
    for j in range(40):
        o, t = round_(math.tau * j / 40)
        w.plate(o * 552 + AXIS * (TABLE + 2), W.unit(AXIS + o * -0.8), t, (44, 24, math.tau * 552 / 40 * 0.95), GOLD)
    w.part = "cushion"                                          # the two rails that meet here
    for e in (-1, 1):
        o, t = round_(CUE + math.pi + e * 0.62)
        for i in range(6):
            for k in range(2):
                q = o * (640 + 82 * i) + AXIS * (TABLE + 62 + 48 * k) + t * e * 22 * k
                if np.linalg.norm(q) < 1150:
                    w.plate(q, W.unit(-t * e + AXIS * (0.3 if k else -0.3)), o, (50, 34, 78), JADE if k == 0 else RUBY)


def net(w):
    w.part = "net"
    n, rows = 26, 13
    zs = [118 - 990 * (1 - math.cos(math.pi / 2 * k / rows)) * 0.35 - 990 * 0.65 * k / rows for k in range(rows + 1)]
    knot = lambda k, j: round_(math.tau * (j + 0.5 * (k % 2)) / n)[0] * net_r(zs[k]) + AXIS * zs[k]
    for k in range(rows):
        if net_r(zs[k + 1]) < 120:
            break
        for j in range(n):
            a_ = knot(k, j)
            for b_ in (knot(k + 1, j), knot(k + 1, j - 1 if k % 2 == 0 else j + 1)):
                long = float(np.linalg.norm(b_ - a_))
                go = (b_ - a_) / long
                if long > 60:
                    w.plate((a_ + b_) / 2, W.unit((a_ + b_) / 2 - go * float((a_ + b_) / 2 @ go)), go, (15, 13, long - 46), W.BLUE)
    w.part = "knot"
    for k in range(1, rows):
        if net_r(zs[k + 1]) < 120:
            break
        for j in range(n):
            q = knot(k, j)
            w.plate(q * 1.012, W.unit(q), AXIS, (25, 25, 25), GOLD if (j + k) % 3 == 0 else W.BLUE)


def balls(w):
    """One of them was not meant to."""
    for m, (g, r, z, tone, stripe) in enumerate(((0.3, 330, -640, RUBY, 0), (1.7, 340, -650, GOLD, 1), (3.0, 330, -640, JADE, 0), (4.3, 345, -655, RUBY, 1), (5.5, 335, -640, GOLD, 0))):
        c = round_(g)[0] * r + AXIS * z
        q = W.unit(W.fibonacci(11)[m * 2] + AXIS * 0.2)
        w.part = "ball"
        for la in np.linspace(-1.36, 1.36, 11):
            k = max(5, int(round(math.tau * 142 * math.cos(la) / 46)))
            p1, p2 = W.tangent_pair(q)
            for j in range(k):
                a_ = math.tau * j / k + la
                o = q * math.sin(la) + (p1 * math.cos(a_) + p2 * math.sin(a_)) * math.cos(la)
                paint = tone if (abs(la) < 0.60) == bool(stripe) or not stripe else W.BLUE
                w.plate(c + o * 142, o, W.unit(np.cross(q, o)), (37, 14, 43), W.BLUE if la > 1.05 and not stripe else paint)


def player(w):
    """Has not breathed since the cushion."""
    o, t = round_(CUE)
    c = o * 935 + AXIS * (TABLE + 30)
    p, f, u, s = loose(c, AXIS, -o)
    w = Big(w, c, 2.0)
    w.part = "player"
    h = p(-6, 74, 26)
    ball_of(w, h, 52, u, GOLD, 23, 12)
    ball_of(w, h - f * 12 + u * 12, 61, u, RUBY, 25, 12, skip=lambda x: float(x @ f) > 0.15 and float(x @ u) < 0.6)
    n = W.unit(f + s * 0.42 + u * 0.08)                         # this one is open
    w.ring(h + n * 65, n, 17, 13, 12, 10, JADE, fill=0.95)
    w.ring(h + n * 67, n, 5, 13, 11, 4, RUBY, fill=0.95)
    n = W.unit(f - s * 0.42 + u * 0.08)                         # and this one is not
    w.rod([h + n * 64 - s * 17 + u * 4, h + n * 67 - u * 4, h + n * 64 + s * 15 + u * 4], 11, 12, 18, RUBY, normal=f, fill=0.95)
    w.rod([h + f * 60 - u * 25 - s * 9, h + f * 62 - u * 24 + s * 12], 9, 11, 20, RUBY, normal=f, fill=0.95)
    limb(w, [p(-50, 20, -20), p(-10, 26, -60), p(60, 14, -40), p(120, 4, 6)], 19, JADE, 27)
    w.part = "bridge"
    for k in range(4):
        w.rod([p(120, 6, 6), p(150, 26, -18 + 16 * k), p(172, 2, -26 + 20 * k)], 12, 13, 24, GOLD, normal=u, fill=0.94)
    w.part = "cue"
    a_, b_ = p(-50, 60, 78), p(212, 38, 4)
    w.rod([a_ + (b_ - a_) * x for x in np.linspace(0, 1, 9)], 17, 17, 36, GOLD, normal=u, taper=lambda x: 1.25 - 0.55 * x, fill=0.96)
    w.rod([b_, b_ + W.unit(b_ - a_) * 13], 16, 16, 13, JADE, normal=u, fill=0.95)


def opponent(w):
    """Bad luck."""
    o, t = round_(CUE + 1.75)
    c = o * 940 + AXIS * (TABLE + 20)
    p, f, u, s = loose(c, AXIS, -o - t * 0.2)
    w = Big(w, c, 1.8)
    w.part = "player"
    turned(w, p(-10, -8), u, [(0, 60), (50, 66), (92, 26)], lambda x, q: GOLD if int(math.degrees(q + 20) / 40) % 2 else RUBY, course=25, pane=29, thick=12)
    h = p(-4, 134)
    ball_of(w, h, 50, u, GOLD, 23, 12)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.42 + u * 0.12)
        w.ring(h + n * 63, n, 17, 13, 12, 10, JADE, fill=0.95)
        w.ring(h + n * 65, n, 6, 13, 11, 4, RUBY, fill=0.95)
        w.rod([h + W.unit(f + s * e * 0.16 + u * 0.60) * 65, h + W.unit(f + s * e * 0.74 + u * 0.42) * 65], 13, 12, 22, RUBY, normal=f, fill=0.95)
        limb(w, [p(0, 74, e * 60), p(46, 60, e * 76), p(56, 104, e * 60)], 15, RUBY if e > 0 else GOLD, 24)       # hands to the face
        ball_of(w, h + f * 40 + s * e * 48 - u * 26, 18, u, GOLD, 13, 9)
    w.ring(h + f * 60 - u * 22, f, 11, 12, 11, 7, RUBY, fill=0.95)
    turned(w, h + u * 28, u, [(0, 56), (12, 54), (34, 44)], lambda x, q: JADE, course=18, pane=26, thick=11)


def chalk(w):
    o, t = round_(CUE - 1.35)
    c = o * 820 + AXIS * (TABLE + 74)
    w.part = "chalk"
    a_, b_ = W.unit(o + t * 0.5), W.unit(t - o * 0.5)
    for ax, u_, v_ in ((a_, b_, AXIS), (b_, a_, AXIS), (AXIS, a_, b_)):
        for e in (-1, 1):
            for x in (-1, 0, 1):
                for y in (-1, 0, 1):
                    if ax is AXIS and x == 0 and y == 0 and e > 0:
                        continue                                # worn
                    w.plate(c + ax * e * 58 + u_ * x * 39 + v_ * y * 39, ax, v_, (36, 12, 36), GOLD if ax is AXIS else RUBY)


def cut(d, more=0.0):
    return False


def build(w):
    player(w)
    opponent(w)
    chalk(w)
    balls(w)
    cloth(w)
    net(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR + (6 if black(d) else -8)), d, W.unit(np.cross(AXIS, d)), (60, 20 if black(d) else 8, math.tau * math.cos(la) * FLOOR / n * 0.93), black(d) or W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "player", "bridge", "cue", "chalk", "ball", "brass", "cushion", "knot")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.0, CUE + 0.95) * 960 + AXIS * 470, at(0.0, CUE - 0.4) * 200 + AXIS * 120, AXIS, 106),
    "player": eye(at(0.0, CUE + 0.62) * 640 + AXIS * 400, at(0.0, CUE) * 860 + AXIS * 300, AXIS, 94),
    "opponent": eye(at(0.0, CUE + 1.25) * 620 + AXIS * 400, at(0.0, CUE + 1.75) * 900 + AXIS * 330, AXIS, 94),
    "under": eye(at(0.0, CUE + 3.4) * 700 + AXIS * -330, AXIS * -330, AXIS, 106),
    "net": eye(at(0.0, CUE + 1.0) * 250 + AXIS * -900, AXIS * -200 + _x * 60, W.unit(_x + AXIS * 0.2), 108),
    "outside": eye(at(-0.42, CUE + 5.0) * 1130, AXIS * -120, AXIS, 100),
    "above": eye(at(1.05, CUE + 1.2) * 1090, AXIS * 60, AXIS, 100),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Dust", "clumps"), "sky": "Lattice"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "StickInsect", "element": "Charge", "count": 2},
    {"species": "Weevil", "element": "Space", "count": 4},
    {"species": "Crayfish", "element": "Mass", "count": 3},
]
HIVES = []
