"""A forest that was collected. Somebody walked through it once, for a whole summer, and pressed one of everything.

The core is the spine of the book. The pages stand open round it, and what is on them has no thickness any more: a fern, a
poppy, a twig with its leaves laid out so that each can be counted. Strips of paper hold them down. Something has eaten
holes in two of the sheets, and those are the doors.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "herbarium"
SEED = 1061
NAME = "The Herbarium"
DESCRIPTION = "Someone once picked one of everything in a forest and pressed it in a book. The book stands open round the core. Fly between the pages, along a fern as flat as its own shadow. The bookworms have made the only doors, so if you want the next page, look for a hole."
ORIGIN = {
    "maker": "a collector, long gone home",
    "today": "a flora that is taken is gone",
    "needs": "a record: a cell that keeps, flat on a page, one of each flora that has ever grown in it",
}
AX = W.unit(np.array([0.18, 0.94, 0.28]))
X, Y = W.tangent_pair(AX)
PAGES = 10
HOLES = {2: (840, 0.10, 128), 4: (800, -0.45, 120), 7: (900, 0.42, 124), 9: (790, 0.0, 118)}


class Page:
    """One sheet. A place on it is (r, latitude); specimens lie `lift` off its face."""

    def __init__(self, i):
        a = i * math.tau / PAGES
        self.e = X * math.cos(a) + Y * math.sin(a)
        self.n = np.cross(AX, self.e)

    def at(self, x, y, lift=0.0):
        return self.e * x + AX * y + self.n * lift

    def go(self, a):
        return self.e * math.cos(a) + AX * math.sin(a)


def paper(w, pg, i):
    hole = HOLES.get(i)
    if hole:
        hx, hy, hr = hole[0] * math.cos(hole[1]), hole[0] * math.sin(hole[1]), hole[2]
    w.part = "page"
    rows = np.linspace(462, 1128, 9)
    for a, b in zip(rows[:-1], rows[1:]):
        r = (a + b) / 2
        n = round(2.24 * r / 92)
        for j in range(n):
            lat = 1.12 * ((j + 0.5) / n * 2 - 1)
            p = pg.at(r * math.cos(lat), r * math.sin(lat))
            if hole and math.hypot(r * math.cos(lat) - hx, r * math.sin(lat) - hy) < hr + 38:
                continue
            w.plate(p, pg.n, W.unit(p), (2.24 * r / n * 0.955, 5, (b - a) * 0.955), W.BLUE)
    if hole:                                                    # the bitten edge
        w.part = "bite"
        for j in range(16):
            h = j * math.tau / 16
            q = hr * (1.0 + 0.10 * (j % 2))
            g = pg.go(h)
            w.plate(pg.at(hx + q * math.cos(h), hy + q * math.sin(h)), pg.n, g, (40, 9, 24), W.TEAMS[i % 3])


def line(w, pg, f, wide, step, dom, lift, taper=None, thick=7):
    """A flat stem: f(t) gives (x, y) on the page."""
    q = [f(t) for t in np.linspace(0, 1, 40)]
    L = sum(math.dist(a, b) for a, b in zip(q, q[1:]))
    m = max(2, round(L / step))
    p = [f(t) for t in np.linspace(0, 1, m + 1)]
    for k, (a, b) in enumerate(zip(p, p[1:])):
        A, B = pg.at(*a, lift), pg.at(*b, lift)
        w.plate((A + B) / 2, pg.n, B - A, (wide * (taper((k + 0.5) / m) if taper else 1), thick, math.dist(a, b) * 0.95), dom)


def blade(w, pg, o, a, L, wide, dom, lift, bend=0.0, n=7, cols=2, prof=None):
    """A flat leaf from o at angle a, `bend` radians round by its end."""
    prof = prof or (lambda v: math.sin(math.pi * (0.10 + 0.84 * v)) ** 0.8)
    c = [np.array(o, float)]
    for k in range(n):
        h = a + bend * (k + 0.5) / n
        c.append(c[-1] + np.array([math.cos(h), math.sin(h)]) * L / n)
    for k in range(n):
        h = a + bend * (k + 0.5) / n
        g = pg.go(h)
        s = np.array([-math.sin(h), math.cos(h)])
        m = (c[k] + c[k + 1]) / 2
        W_ = wide * prof((k + 0.5) / n)
        for j in range(cols):
            q = m + s * W_ * ((j + 0.5) / cols - 0.5)
            w.plate(pg.at(q[0], q[1], lift), pg.n, g, (W_ / cols * 0.90, 6, L / n * 0.93), dom)
    return c[-1]


def polar(r, lat):
    return (r * math.cos(lat), r * math.sin(lat))


def fern(w, pg, lift, dom, acc):
    f = lambda t: polar(800 + 130 * math.sin(3.0 * t + 0.2), -0.86 + 1.70 * t)
    w.part = "stalk"
    line(w, pg, f, 20, 40, dom, lift, lambda t: 1.2 - 0.7 * t)
    w.part = "frond"
    for k in range(17):
        t = 0.12 + 0.052 * k
        a, b = f(t), f(t + 0.01)
        h = math.atan2(b[1] - a[1], b[0] - a[0])
        L = 285 * math.sin(math.pi * (0.20 + 0.72 * t)) ** 0.9
        for z in (-1, 1):
            u = h + z * 1.12
            o = (a[0] + 17 * math.cos(u), a[1] + 17 * math.sin(u))
            blade(w, pg, o, u, L, 48, dom if k % 6 else acc, lift, -0.35 * z, n=max(3, round(L / 40)), prof=lambda v: 1.0 - 0.72 * v)


def poppy(w, pg, lift, dom, acc):
    for j in range(3):
        top = polar((680, 960, 830)[j], (0.10, 0.42, 0.78)[j])
        base = polar(760 + 40 * j, -0.88)
        f = lambda t: (base[0] + (top[0] - base[0]) * t + 60 * math.sin(math.pi * t) * (j - 1), base[1] + (top[1] - base[1]) * t)
        w.part = "stalk"
        line(w, pg, f, 15, 42, dom, lift)
        w.part = "petal"
        for k in range(5):                                      # laid open, each petal a fan
            a = 0.4 + j + k * math.tau / 5
            o = (top[0] + 28 * math.cos(a), top[1] + 28 * math.sin(a))
            blade(w, pg, o, a, 118, 118, acc, lift + (7 if k % 2 else 0), 0, n=3, cols=3, prof=lambda v: 0.42 + 0.62 * v)
        w.part = "eye"
        for k in range(6):
            a = k * math.tau / 6
            w.plate(pg.at(top[0] + 19 * math.cos(a), top[1] + 19 * math.sin(a), lift + 19), pg.n, pg.go(a), (11, 9, 24), dom)
        w.part = "frond"
        for k in range(4):                                      # a torn leaf at the foot
            q = f(0.10 + 0.12 * k)
            blade(w, pg, q, 1.57 + (1.0 if (k + j) % 2 else -1.0), 150 - 14 * k, 40, dom, lift + 6, 0.3, n=4, cols=2, prof=lambda v: 0.7 + 0.5 * math.cos(9 * v))


def maple(w, pg, lift, dom, acc):
    f = lambda t: polar(690 + 330 * t, -0.84 + 1.5 * t - 0.12 * math.sin(5 * t))
    w.part = "stalk"
    line(w, pg, f, 24, 42, dom, lift, lambda t: 1.3 - 0.8 * t)
    for k in range(8):
        t = 0.14 + 0.115 * k
        a, b = f(t), f(t + 0.01)
        h = math.atan2(b[1] - a[1], b[0] - a[0]) + (0.95 if k % 2 else -0.95)
        g = lambda s: (a[0] + 78 * s * math.cos(h), a[1] + 78 * s * math.sin(h))
        w.part = "stalk"
        line(w, pg, lambda s: g(0.18 + 0.75 * s), 10, 32, dom, lift)
        w.part = "maple"
        o = g(1.0)
        for z, (da, L) in enumerate(((0, 150), (0.80, 122), (-0.80, 122), (1.65, 82), (-1.65, 82))):
            u = h + da
            blade(w, pg, (o[0] + 24 * math.cos(u), o[1] + 24 * math.sin(u)), u, L, 74, acc if k % 4 != 3 else T.after(acc) if T.after(acc) != dom else T.after(acc, 2), lift + (6 if z % 2 else 0), 0, n=4, cols=2, prof=lambda v: (0.60, 1.0, 0.72, 0.30)[min(3, int(v * 4))])


def iris(w, pg, lift, dom, acc):
    w.part = "frond"
    for k in range(7):
        o = polar(690 + 42 * k, -0.86)
        blade(w, pg, o, 1.52 - 0.045 * (k - 1), 880 - 80 * abs(k - 2), 50, dom, lift, -0.07 * (k - 1), n=18, cols=1, prof=lambda v: 1.05 - 0.75 * v ** 2)
    top = polar(960, 0.66)
    w.part = "petal"
    for k, (a, L) in enumerate(((1.57, 170), (0.75, 160), (2.40, 160), (-0.5, 190), (3.64, 190), (-1.57, 150))):
        blade(w, pg, (top[0] + 24 * math.cos(a), top[1] + 24 * math.sin(a)), a, L, 92, acc, lift + 11, (0.6 if k == 3 else -0.6 if k == 4 else 0), n=5, cols=3)


def vine(w, pg, lift, dom, acc):
    f = lambda t: polar(800 + 210 * math.sin(7.5 * t), -0.90 + 1.80 * t)
    w.part = "stalk"
    line(w, pg, f, 15, 38, dom, lift)
    for k in range(13):
        t = 0.05 + 0.072 * k
        a, b = f(t), f(t + 0.01)
        h = math.atan2(b[1] - a[1], b[0] - a[0]) + (1.25 if k % 2 else -1.25)
        o = (a[0] + 40 * math.cos(h), a[1] + 40 * math.sin(h))
        w.part = "frond"                                        # a heart
        blade(w, pg, o, h, 128, 124, acc if k % 5 == 2 else dom, lift + 5, 0, n=5, cols=4, prof=lambda v: (0.86, 1.0, 0.80, 0.52, 0.22)[min(4, int(v * 5))])
        if k % 3 == 0:                                          # and across from it a spring, pressed flat
            u = h + math.pi
            c = (a[0] + 86 * math.cos(u), a[1] + 86 * math.sin(u))
            w.part = "tendril"
            line(w, pg, lambda s: (c[0] + (58 - 44 * s) * math.cos(u + math.pi + 9.5 * s), c[1] + (58 - 44 * s) * math.sin(u + math.pi + 9.5 * s)), 9, 21, acc, lift)


def moth(w, pg, lift, dom, acc):
    """It was asleep in the grass, and got pressed with the rest."""
    c = polar(830, 0.02)
    w.part = "moth"
    for k in range(9):
        w.plate(pg.at(c[0], c[1] - 150 + 34 * k, lift + 8), pg.n, AX, (34 - 2.6 * abs(k - 5), 12, 31), dom)
    third = T.after(dom) if T.after(dom) != acc else T.after(dom, 2)
    for z in (-1, 1):
        for a0, L, R0 in ((0.52, 1.0, 330), (-0.55, 0.8, 285)):
            for i in range(6):                                  # wings: rings of scale, banded
                for j in range(5):
                    r = 38 + (R0 - 30) * (i + 0.5) / 6
                    sp = 0.80
                    h = a0 + sp * ((j + 0.5) / 5 - 0.5)
                    u = h if z > 0 else math.pi - h
                    eye = i == 3 and j == 2
                    w.plate(pg.at(c[0] + r * math.cos(u), c[1] + r * math.sin(u), lift + 6), pg.n, pg.go(u), (r * sp / 5 * 0.90, 7, (R0 - 30) / 6 * 0.92), third if eye or i == 5 else acc if i % 3 else dom)
        line(w, pg, lambda t: (c[0] + z * (12 + 90 * t), c[1] + 170 + 90 * t - 50 * t * t), 9, 24, dom, lift + 8)


def build(w):
    kinds = (fern, poppy, vine, maple, iris)
    for i in range(PAGES):
        pg = Page(i)
        paper(w, pg, i)
        dom = W.TEAMS[i % 3]
        acc = T.after(dom, 1 + (i // 3) % 2)
        hole = HOLES.get(i)
        for z in (1, -1):
            if hole and z < 0:
                continue
            kind = moth if (i, z) == (6, 1) else kinds[(i * 2 + (z < 0) * 3) % 5]
            d2 = dom if z > 0 else T.after(dom)
            a2 = acc if z > 0 else T.after(dom, 2)
            kind(w, pg, z * 15, d2, a2)
            w.part = "tape"                                     # what holds it down
            for t in (-0.62, -0.30, 0.55):
                p = polar(790, t)
                w.plate(pg.at(p[0], p[1], z * 27), pg.n, pg.go(0.3 + t), (24, 4, 130), W.TEAMS[(W.TEAMS.index(d2) + 2) % 3])
            w.part = "label"                                    # and what it was called
            for q in range(4):
                p = polar(1030, -0.80)
                w.plate(pg.at(p[0] + (0 if q % 2 else 14), p[1] + 34 * q, z * 15), pg.n, pg.e, (13, 6, 150 - 26 * (q % 3)), a2)
        for lat in (-0.5, 0.1, 0.6):
            p = polar(560, lat)
            w.sow(pg.at(p[0], p[1], 118), pg.n, W.WATER)


P6 = Page(6)
P2 = Page(2)
P0 = Page(0)
SHOTS = {
    "whole": {"pos": (AX * 1010 + W.unit(P0.e + Page(1).e) * 400).tolist(), "target": (-W.unit(P0.e + Page(1).e) * 60 + AX * 60).tolist(), "fov": 98},
    "page": {"pos": P0.at(830, 20, 330).tolist(), "target": P0.at(790, 0, 0).tolist(), "fov": 104},
    "moth": {"pos": P6.at(830, -90, 350).tolist(), "target": P6.at(830, 10, 0).tolist(), "fov": 96},
    "door": {"pos": P2.at(860, -40, 330).tolist(), "target": P2.at(835, 84, 0).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Halfwayin", "membrane": "Butterflies", "cytoplasm": ("Pencil", "clumps"), "sky": "Notgettingup"}
FLORA = [
    {"species": "GlowThreads", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "Saxifrage", "element": "Charge", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.6},
    {"species": "StarMoss", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Mass"), ("Beetle", "Charge"), ("LeafInsect", "Space"), ("LeafInsect", "Time"), ("Wisp", "Space"))]
HIVES = []
