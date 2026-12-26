"""A barn, five minutes after somebody left the gate."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, hull, line, turned

KEY = "whoshutthegate"
SEED = 577
NAME = "Who Shut the Gate"
DESCRIPTION = "A barn, five minutes after somebody was told to shut the gate and said that they had. The cow is up the hay, and there is no way that a cow gets up there. The hens have the rafters. The pig is in the trough, all of it. The sheep are standing in a row and looking at the tractor, whose engine is running, and nobody on the farm has ever told them how to do that."
ORIGIN = {
    "maker": "raised in one day by all the neighbours, who have mentioned it ever since",
    "today": "creatures in a cell keep to their own kind; these have been left alone together for five minutes",
    "needs": "a herd that follows whoever flies past slowly, and stops when they look round",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.03]))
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



def beast(w, p, L, r, tone, up):
    """Four legs, a barrel, and a head on the end. `p(x, y, z)` is along, up and across, from the ground under it."""
    f, u, s = p(1, 0, 0) - p(0, 0, 0), p(0, 1, 0) - p(0, 0, 0), p(0, 0, 1) - p(0, 0, 0)
    turned(w, p(-L, up + r, 0), f, [(0, r * 0.62), (L * 0.35, r), (L * 1.6, r * 0.97), (L * 2, r * 0.66)], tone, course=34, pane=38, thick=12)
    for x, y, a, b in ((-L - 4, up + r, -1, 0.40), (L + 4, up + r, 1, 0.40)):
        w.ring(p(x, y, 0), f * a, r * b, r * 0.46, 12, max(6, int(r / 7)), tone(0.0, 0.0), face="axis", fill=0.95)
    for x in (-0.66, 0.66):
        for z in (-1, 1):
            limb(w, [p(L * x, up + r * 0.35, z * r * 0.55), p(L * x + 4, up * 0.5, z * r * 0.62), p(L * x, 6, z * r * 0.62)], r * 0.21, tone(0.5, 0.0), 30)


def stand(d, a, lift=0.0, big=1.0):
    s = np.cross(d, a)
    return lambda x, y, z: d * (FLOOR + 14 + lift + y * big) + a * x * big + s * z * big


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


def lantern(w, top, long, i):
    """On a chain. Lit, which is another thing that somebody said that they had seen to."""
    w.part = "lantern"
    c = top - AXIS * long
    w.rod([top, c + AXIS * 66], 13, 13, 34, GOLD, normal=_x, fill=0.92)
    turned(w, c - AXIS * 60, AXIS, [(0, 50), (18, 46), (22, 38), (92, 38), (96, 50), (126, 16)], lambda t, g: GOLD if 0.17 < t < 0.74 else JADE, course=26, pane=27, thick=11)


def cow(w, d, a, lift):
    """No way at all."""
    w = Big(w, d * (FLOOR + 14 + lift), 1.31)
    p = stand(d, a, lift, 1.0)
    w.part = "cow"
    blot = lambda t, g: GOLD if math.sin(3.1 * g + 7 * t) + math.sin(5.3 * t * 3 - 2 * g) > 0.75 else JADE
    beast(w, p, 130, 74, blot, 92)
    w.part = "cow head"
    h = p(196, 236, 26)
    f, u, s = W.unit(p(1, 0, 0) - p(0, 0, 0)), W.unit(p(0, 1, 0) - p(0, 0, 0)), W.unit(p(0, 0, 1) - p(0, 0, 0))
    g = W.unit(f * 0.75 - u * 0.35 + s * 0.6)
    e = W.unit(np.cross(u, g))
    limb(w, [p(118, 190, 0), p(166, 222, 14)], 42, JADE, 30)
    turned(w, h - g * 40, g, [(0, 40), (40, 50), (90, 38), (128, 40)], lambda t, q: JADE if t < 0.7 else RUBY, course=28, pane=28, thick=11)
    w.ring(h + g * 90, g, 20, 34, 12, 8, RUBY, face="axis", fill=0.95)
    n = np.cross(g, e)
    n = n if float(n @ u) > 0 else -n
    for z in (-1, 1):
        w.ring(h + n * 44 + e * z * 30 + g * 24, W.unit(n + e * z * 0.8), 10, 13, 10, 7, RUBY, fill=0.95)
        w.rod([h - g * 20 + e * z * 40 + n * 20, h - g * 24 + e * z * 104 + n * 10], 34, 12, 40, JADE, normal=n, taper=lambda t: 1 - 0.3 * t, fill=0.95)
        w.rod([h - g * 24 + e * z * 26 + n * 40, h - g * 20 + e * z * 60 + n * 66, h - g * 6 + e * z * 62 + n * 96], 16, 14, 26, GOLD, normal=g, taper=lambda t: 1 - 0.5 * t, fill=0.95)
    w.rod([p(-134, 210, 0), p(-168, 190, 0), p(-172, 110, 4), p(-160, 60, 10)], 14, 14, 34, GOLD, normal=s, fill=0.93)
    w.part = "bell"
    turned(w, p(150, 134, 10), u, [(0, 26), (16, 22), (34, 12)], lambda t, q: GOLD, course=20, pane=19, thick=9)


def sheep(w, d, a, i):
    w = Big(w, d * (FLOOR + 14), 1.28)
    p = stand(d, a, 0, 1.0)
    u, f = W.unit(p(0, 1, 0) - p(0, 0, 0)), a
    w.part = "sheep"
    for x, y, z, r in ((-46, 112, 0, 50), (10, 122, 0, 56), (58, 112, 0, 46), (-14, 142, 0, 44)):
        ball_of(w, p(x, y, z), r, u, JADE, 25, 14)
    for x in (-44, 44):
        for z in (-1, 1):
            w.rod([p(x, 68, z * 30), p(x, 6, z * 30)], 16, 16, 32, GOLD, normal=f, fill=0.95)
    h = p(116, 146 + 6 * (i % 2), 0)
    ball_of(w, h, 29, W.unit(f - u * 0.3), GOLD, 20, 10, tall=1.35)
    s = np.cross(u, f)
    for z in (-1, 1):
        w.rod([h + s * z * 22 + u * 10 - f * 6, h + s * z * 58 + u * 2 - f * 10], 20, 10, 34, GOLD, normal=u, fill=0.95)


def pig(w, d, a):
    """All of it."""
    s = np.cross(d, a)
    w = Big(w, d * (FLOOR + 14), 1.45)
    p = stand(d, a, 0, 1.0)
    w.part = "trough"
    for z in (-1, 1):
        for x in range(-4, 5):
            for y in (0, 1):
                w.plate(p(x * 50, 28 + 44 * y, z * (76 + 16 * y)), W.unit(s * z - d * 0.35), a, (42, 13, 47), JADE)
    for x in (-1, 1):
        for z in range(-1, 2):
            for y in (0, 1):
                w.plate(p(x * 232, 28 + 44 * y, z * 50), a, d, (46, 13, 42), JADE)
    w.part = "pig"
    turned(w, p(-120, 98, 0), a, [(0, 46), (40, 70), (170, 70), (220, 48)], lambda t, g: RUBY, course=32, pane=34, thick=12)
    w.ring(p(-124, 98, 0), a, 26, 40, 12, 9, RUBY, face="axis", fill=0.95)
    h = p(134, 128, 0)
    ball_of(w, h, 50, a, RUBY, 25, 12)
    turned(w, h + a * 44, a, [(0, 27), (34, 25)], lambda t, g: RUBY, course=30, pane=22, thick=10)
    w.ring(h + a * 80, a, 15, 23, 11, 7, GOLD, face="axis", fill=0.95)
    for z in (-1, 1):
        w.ring(h + W.unit(a * 0.8 + d * 0.5 + s * z * 0.6) * 53, W.unit(a * 0.8 + d * 0.5 + s * z * 0.6), 8, 11, 9, 6, GOLD, fill=0.95)
        w.rod([h + d * 40 + s * z * 28 - a * 6, h + d * 82 + s * z * 38 + a * 16], 34, 12, 40, RUBY, normal=a, taper=lambda t: 1 - 0.5 * t, fill=0.95)
        limb(w, [p(70, 140, z * 56), p(92, 168, z * 100), p(104, 142, z * 128)], 15, RUBY, 24)
    w.rod([p(-134, 112, 0) + d * 17 * math.cos(x) + s * 17 * math.sin(x) - a * 6 * x for x in np.linspace(0, 9, 14)], 9, 9, 16, RUBY, normal=a, fill=0.93)


def tractor(w, d, a):
    """Running."""
    w = Big(w, d * (FLOOR + 14), 1.62)
    p = stand(d, a, 0, 1.0)
    s = np.cross(d, a)
    w.part = "tractor"
    for x in range(-1, 4):
        for z in (-1, 1):
            for y in (0, 1):
                w.plate(p(x * 50 + 20, 112 + 48 * y, z * 48), s, a, (45, 14, 47 * 1.1), RUBY)
        for z in (-0.5, 0.5):
            w.plate(p(x * 50 + 20, 186, z * 46), d, a, (45, 14, 47 * 1.1), RUBY)
    for y in range(3):
        for z in (-1, 0, 1):
            w.plate(p(200, 98 + 34 * y, z * 34), a, s, (31, 12, 31), GOLD)
    w.part = "wheel"
    for z in (-1, 1):
        for x, r, y in ((-96, 112, 112), (150, 60, 60)):
            c = p(x, y, z * (102 if x < 0 else 84))
            w.ring(c, s, r * 1.12, 48 if x < 0 else 36, 26, int(r / 5.5), JADE, fill=0.93)
            for q in (0.62, 0.28):
                w.ring(c, s, r * 1.12 * q, 22, 16, max(6, int(r * q / 5)), GOLD, face="axis", fill=0.95)
    w.part = "cab"
    w.rod([p(-60, 130, 0), p(-120, 134, 0)], 78, 20, 40, GOLD, normal=d, fill=0.95)
    w.rod([p(-134, 140, 0), p(-146, 216, 0)], 78, 18, 40, GOLD, normal=a, fill=0.95)
    w.rod([p(-14, 190, 0), p(-46, 236, 0)], 14, 14, 30, GOLD, normal=s, fill=0.95)
    w.ring(p(-50, 240, 0), W.unit(d * 0.75 - a * 0.65), 38, 13, 13, 11, JADE, fill=0.95)
    w.part = "smoke"
    w.rod([p(110, 200, 26), p(110, 300, 26)], 22, 22, 40, GOLD, normal=a, fill=0.95)
    for k, (x, y, r) in enumerate(((96, 326, 20), (50, 352, 28), (-22, 362, 38))):
        ball_of(w, p(x, y, 26), r, d, W.BLUE, 23, 9)


def hen(w, p, u, f, i):
    w = Big(w, p, 1.9)
    s = np.cross(u, f)
    w.part = "hen"
    tone = (JADE, RUBY, JADE)[i % 3]
    ball_of(w, p + u * 42, 38, W.unit(f + u * 0.25), tone, 24, 11, tall=1.3)
    h = p + u * 98 + f * 40
    ball_of(w, h, 20, u, tone, 16, 9)
    w.rod([p + u * 62 + f * 28, h - u * 8], 28, 26, 26, tone, normal=s, fill=0.95)
    w.rod([h + f * 18, h + f * 42 - u * 6], 13, 12, 25, GOLD, normal=s, taper=lambda t: 1 - 0.5 * t, fill=0.95)
    for k in (-1, 0, 1):
        w.rod([h + u * 16 + f * k * 11, h + u * 36 + f * k * 15], 11, 9, 20, GOLD if tone == RUBY else RUBY, normal=s, fill=0.95)
        w.rod([p + u * 52 - f * 36, p + u * (92 + 12 * k) - f * (72 - 8 * k)], 20, 10, 46, tone, normal=s, fill=0.95)
    for z in (-1, 1):
        w.rod([p + u * 8 + s * z * 12, p - u * 6 + s * z * 12], 8, 8, 14, GOLD, normal=f, fill=0.95)


def bale(w, c, d, a, i):
    """Two strings round each."""
    w.part = "bale"
    s = np.cross(d, a)
    box(w, c, a, s, d, (176, 108, 96), GOLD)
    for x in (-1, 1):
        for q in (d * 58, -d * 58):
            w.rod([c + a * x * 46 + q - s * 50, c + a * x * 46 + q + s * 50], 12, 9, 48, RUBY, normal=d, fill=0.95)


def fork(w, d, a):
    w = Big(w, d * (FLOOR + 14), 1.4)
    w.part = "fork"
    lean = W.unit(d + a * 0.28)
    s = np.cross(d, a)
    b = d * (FLOOR + 60)
    w.rod([b, b + lean * 330], 18, 18, 47, GOLD, normal=s, fill=0.95)
    w.rod([b - s * 48, b + s * 48], 17, 17, 32, JADE, normal=lean, fill=0.95)
    for z in (-1.0, -0.33, 0.33, 1.0):
        w.rod([b + s * z * 46, b + s * z * 46 - lean * 52], 11, 11, 26, JADE, normal=s, fill=0.95)


GATE = at(0.04, 0.2)
STACK = at(0.30, 1.75)
TRACTOR = at(-0.12, 3.35)
TROUGH = at(-0.55, 5.05)
FLOCK = [at(-0.95, 1.75), at(-0.50, 2.10), at(-0.88, 2.75)]
FORK = at(0.45, 5.6)
SPARE = [at(0.80, 3.6), at(-0.60, 0.95), at(0.38, 4.6), at(-1.05, 3.9)]


def cut(d, more=0.0):
    up = W.unit(AXIS - GATE * float(AXIS @ GATE))
    z = float(d @ GATE)
    if z < 0.5:
        return False
    x, y = abs(float(d @ np.cross(up, GATE))) / z, float(d @ up) / z
    return -0.42 - more < y < 0.50 + more and x < 0.36 + more and y + 0.55 * x < 0.60 + more


def build(w):
    a = W.unit(np.cross(AXIS, STACK))
    s = np.cross(STACK, a)
    n = 0
    for y, row in enumerate(((-1, 0, 1), (-0.5, 0.5))):
        for x in row:
            for z in (-0.5, 0.5):
                bale(w, STACK * (FLOOR + 66 + 104 * y) + a * x * 188 + s * z * 118, STACK, a, n)
                n += 1
    cow(w, STACK, a, 212)
    for i, d in enumerate(SPARE):
        f = line(d, 1.3 * i)
        bale(w, d * (FLOOR + 66), d, f, i)
        if i % 2:
            bale(w, d * (FLOOR + 170) + f * 40, d, W.unit(f + np.cross(d, f) * 0.3), i)
    tractor(w, TRACTOR, W.unit(np.cross(AXIS, TRACTOR)))
    pig(w, TROUGH, line(TROUGH, 0.6))
    for i, d in enumerate(FLOCK):
        sheep(w, d, W.unit(TRACTOR - d * float(TRACTOR @ d)), i)
    fork(w, FORK, line(FORK, 0.3))
    w.part = "rafter"                                          # and who is on them
    for k, (lo, z) in enumerate(((0.95, 540), (2.35, 640), (3.9, 520), (5.35, 620), (0.9, -800))):
        g = W.unit(np.cross(AXIS, at(0, lo)))
        c = at(0, lo) * 560 + AXIS * z
        L = math.sqrt(1060 ** 2 - float(c @ c))
        w.rod([c - g * L, c + g * L], 58, 58, 86, RUBY if k % 2 else JADE, normal=AXIS, fill=0.95)
        for j, x in enumerate(() if z < 0 else (-0.55, -0.12, 0.42) if k % 2 else (-0.30, 0.25)):
            hen(w, c + g * L * x + AXIS * 40, AXIS, W.unit(-at(0, lo) + g * 0.6 * math.sin(2 * j + k)), k + j)
        if z > 0:
            lantern(w, c + g * L * (0.12 if k % 2 else -0.02) - AXIS * 30, 190 + 60 * (k % 3), k)
        w.part = "rafter"
    w.part = "frame"
    up = W.unit(AXIS - GATE * float(AXIS @ GATE))
    sd = np.cross(up, GATE)
    ed = [(-0.40, -0.42), (-0.40, 0.42), (0.0, 0.64), (0.40, 0.42), (0.40, -0.42)]
    for (x0, y0), (x1, y1) in zip(ed, ed[1:]):
        w.rod([W.unit(GATE + sd * (x0 + (x1 - x0) * t) + up * (y0 + (y1 - y0) * t)) * (WALL - 24) for t in np.linspace(0.03, 0.97, 13 if x0 == x1 else 8)], 56, 46, 58, RUBY, normal=GATE, fill=0.95)
    w.part = "door"                                            # one of the pair, swung in
    h = W.unit(GATE + sd * 0.40) * (WALL - 60)
    g = W.unit(sd * 0.25 - GATE)
    o = np.cross(up, g)
    for x in range(5):
        for y in range(-4, 5):
            w.plate(h + g * (44 + 66 * x) + up * y * 92, o, up, (61, 15, 87), RUBY if (x in (0, 4) or abs(y) in (0, 4)) else JADE)
    w.part = "plank"
    cols = 44
    for k in range(cols):
        lo = math.tau * k / cols
        for r in range(17):
            la = -1.32 + 2.64 * (r + 0.5 * (k % 2) + 0.25) / 17
            if abs(la) > 1.32 or (math.cos(la) < 0.55 and k % 2) or (math.cos(la) < 0.30 and k % 4):
                continue
            wide = (1 if math.cos(la) >= 0.55 else 2 if math.cos(la) >= 0.30 else 4)
            d = at(la, lo)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(d, np.cross(AXIS, d))), (math.tau * math.cos(la) * WALL / cols * wide * 0.92, 15, 2.64 / 17 * WALL * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.62, [STACK, TRACTOR]) and rest(d, 0.5, [TROUGH]) and rest(d, 0.34, FLOCK + SPARE) and rest(d, 0.2, [FORK])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.18)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "cow head", "bell", "hen", "sheep")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_a = W.unit(np.cross(AXIS, STACK))
_s = np.cross(STACK, _a)
_ta = W.unit(np.cross(AXIS, TRACTOR))
SHOTS = {
    "whole": eye(at(0.02, 2.72) * 960, at(0.10, 1.95) * 660, AXIS, 104),
    "cow": eye(STACK * 900 + _a * 330 + _s * 460, STACK * 830 + _a * 60, STACK, 92),
    "tractor": eye(TRACTOR * 720 + _ta * 540 + np.cross(TRACTOR, _ta) * 400, TRACTOR * 640, TRACTOR, 92),
    "pig": eye(TROUGH * 780 + line(TROUGH, 0.6) * 480 + np.cross(TROUGH, line(TROUGH, 0.6)) * 260, TROUGH * 590, TROUGH, 82),
    "hens": eye(at(0.50, 3.15) * 860, at(0.72, 2.35) * 850, AXIS, 94),
    "sheep": eye(at(-0.36, 2.72) * 860, at(-0.75, 2.05) * 570, AXIS, 92),
    "gate": eye(at(0.10, 0.75) * 640, GATE * 1100, AXIS, 96),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Feather", "clumps"), "sky": "Foothills"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Porcupine", "element": "Time", "count": 2},
    {"species": "Bison", "element": "Charge", "count": 4},
    {"species": "VelvetWorm", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
