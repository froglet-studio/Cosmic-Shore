"""Slipper orchids on the boughs of a cloud forest: every flower a trap with a stair out of the back.

The pouch is slick inside. A bee falls in, finds the one ladder of hairs, and squeezes out under the pollen, which was the
point. Above the pouch stands a striped hood; to either side hangs a petal like a ribbon, longer than the plant, twisted all
the way down. They grow in baskets of their own roots, on the undersides of boughs, over nothing.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "slipperorchids"
SEED = 691
NAME = "Slipper Orchids"
DESCRIPTION = "Orchids as big as ships on the boughs of a cloud forest, each with a pouch to fall into and a stair out of the back. Dive in at the mouth, out by the heel, and down a twisted ribbon of petal."
ORIGIN = {
    "maker": "living orchids, which trick one bee and no other",
    "today": "a flower gives its crystal to whoever touches it",
    "needs": "a pouch with one way in and another out, which marks the pilot who takes it with pollen for the next",
}
N = 9


def ribbon(w, a, g, up, L, wide, turns, dom, edge):
    """A long twisted petal that falls away under its own weight."""
    f = lambda t: a + g * L * 0.34 * math.sin(min(1, t * 2.2) * math.pi / 2) - up * L * (0.95 * t ** 1.35 - 0.16 * math.sin(math.pi * min(1, 2.4 * t)))
    n = 17
    w.part = "ribbon"
    for i in range(n):
        p, q = f(i / n), f((i + 1) / n)
        t = (i + 0.5) / n
        x = np.cross(q - p, up + 0.2 * g)
        x = W.unit(x)
        nrm = W.unit(np.cross(x, q - p))
        c, s = math.cos(turns * math.tau * t ** 1.3), math.sin(turns * math.tau * t ** 1.3)
        side = x * c + nrm * s
        b = wide * (1 - 0.62 * t)
        for v in (-1, 1):
            w.plate((p + q) / 2 + side * v * b * 0.26, np.cross(side, q - p), q - p, (b * 0.48, 4, np.linalg.norm(q - p) * 0.95), edge if i % 4 == 0 else dom)


def flower(w, c, g, up, S, dom, edge, k):
    """c the middle, g the way it faces, up its top."""
    g = W.unit(g)
    up = W.unit(up - g * (up @ g))
    s = np.cross(up, g)
    # the hood: a broad pointed sepal, pleated, standing up behind and leaning over
    w.part = "hood"
    m = 9
    for i in range(m):
        a = (i - (m - 1) / 2) / ((m - 1) / 2)
        L = S * (1.42 - 0.42 * a * a)
        f = lambda t: c + up * (S * 0.18 + L * math.sin(1.25 * t) * 0.92) + s * a * S * (0.16 + 0.52 * math.sin(math.pi * (0.10 + 0.72 * t))) + g * S * (0.46 * t * t - 0.10 + 0.16 * a * a)
        for z in range(5):
            p, q = f(z / 5), f((z + 1) / 5)
            n = W.unit(np.cross(q - p, s) - s * a * 0.4)
            gap = S * (0.16 + 0.52 * math.sin(math.pi * (0.10 + 0.72 * (z + 0.5) / 5))) * 2 / (m - 1)
            w.plate((p + q) / 2 + n * (4 if i % 2 else -4), n, q - p, (gap * 0.90, 5, np.linalg.norm(q - p) * 0.95), edge if i % 2 == 0 and z < 4 else dom)
    # the pouch: an egg hung forward and down, open on top, with a hole at the heel on each side
    w.part = "pouch"
    ax = W.unit(up * 0.93 - g * 0.36)
    pc = c + g * S * 0.40 - up * S * 0.52
    u = W.unit(g - ax * (g @ ax))
    v_ = np.cross(ax, u)
    R = S * 0.52
    rows, H = 8, S * 1.28
    prof = lambda t: R * math.sin(math.pi * (0.07 + 0.70 * t)) ** 0.62
    for r in range(rows):
        t0, t1 = r / rows, (r + 1) / rows
        n = 16
        for i in range(n):
            a = (i + 0.5 * (r % 2)) * math.tau / n
            o = u * math.cos(a) + v_ * math.sin(a)
            if math.cos(a) < -0.62 and 3 <= r <= 5:
                continue                                        # the heel: the way out
            p, q = pc + ax * H * (t0 - 0.5) + o * prof(t0), pc + ax * H * (t1 - 0.5) + o * prof(t1)
            w.plate((p + q) / 2, W.unit(o - ax * (prof(t1) - prof(t0)) / (H / rows)), q - p, (prof((t0 + t1) / 2) * math.tau / n * 0.92, 6, np.linalg.norm(q - p) * 0.93), dom)
    w.part = "lip"
    lip = pc + ax * H * 0.5
    for i in range(18):                                         # rolled rim
        a = i * math.tau / 18
        o = u * math.cos(a) + v_ * math.sin(a)
        if math.cos(a) < -0.8:
            continue
        w.plate(lip + o * (prof(1.0) + 9) + ax * 5, W.unit(ax + o * 0.5), np.cross(ax, o), (17, 10, prof(1.0) * math.tau / 18 * 0.95), edge)
    w.part = "ladder"                                           # hairs up the inside of the back
    for z in range(6):
        t = 0.12 + 0.09 * z
        w.plate(pc + ax * H * (t - 0.5) - u * (prof(t) - 13), ax, v_, (9, 5, R * 0.5), W.BLUE)
    w.part = "shield"                                           # the glossy plate in the middle, over the pollen
    for i in range(7):
        a = i * math.tau / 6
        o = (s * math.cos(a) + up * math.sin(a)) * (S * 0.115 if i < 6 else 0)
        w.plate(c + g * S * 0.16 + o + up * S * 0.12, g, up, (S * 0.11, 8, S * 0.12), edge if i < 6 else W.BLUE)
    for q in (-1, 1):
        ribbon(w, c + s * q * S * 0.15, s * q, up, S * 3.0, S * 0.27, 2.2 * q, dom, edge)
    # a second sepal behind the pouch
    w.part = "back"
    for i in (-1, 0, 1):
        for z in range(4):
            t = (z + 0.5) / 4
            w.plate(c - g * S * (0.10 + 0.12 * t) - up * S * (0.15 + 1.15 * t) + s * i * S * 0.19 * math.sin(math.pi * (0.2 + 0.7 * t)), g, up, (S * 0.18 * math.sin(math.pi * (0.2 + 0.7 * t)), 5, S * 0.27), dom)


def build(w):
    feet = T.spread(N, 691, jitter=0.3)
    k = 0
    for i, d in enumerate(feet):
        bark = W.TEAMS[i % 3]
        o = T.round_about(d, i * 1.9)
        s = np.cross(d, o)
        axis = lambda t: d * (T.FLOOR + 5 + 560 * t) + o * 60 * math.sin(2.6 * t + i)
        w.part = "trunk"
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 22)], lambda t: 36 - 12 * t + 24 * math.exp(-10 * t), 7, 42, bark, thick=9, stagger=0.5, twist=0.8)
        for j in range(3):                                      # three great boughs that go out level and hold a flower each
            a = j * math.tau / 3 + i * 1.1
            g = o * math.cos(a) + s * math.sin(a)
            b0 = axis((0.80, 0.95, 0.60)[j])
            L = (300, 240, 330)[j]
            f = lambda t: b0 + g * L * t + d * 70 * math.sin(2.3 * t) + np.cross(d, g) * 30 * math.sin(4 * t + j)
            w.part = "bough"
            T.stem(w, [f(t) for t in np.linspace(0.05, 1, 14)], lambda t: 21 - 13 * t, 6, 34, bark, thick=7, stagger=0.5)
            w.part = "moss"
            for z in range(7):                                  # moss let down from it
                p = f(0.2 + 0.11 * z)
                l = 46 + 30 * math.sin(z * 2.1 + j + i)
                w.rod([p - d * (21 + l * u) + g * 5 * math.sin(5 * u + z) for u in (0, 0.5, 1)], 10, 5, l * 0.5, bark, normal=g)
            p = f(0.72)
            u = W.unit(p)
            S = 92 + 10 * math.sin(k * 2.2)
            dom = T.after(bark, 1 + (k % 2))
            edge = T.after(dom, 1 if T.after(dom) != bark else 2)
            w.part = "basket"                                   # the plant: roots round the bough, strap leaves, a bowed stalk
            for z in range(9):
                h = T.round_about(W.unit(f(0.75) - f(0.69)), z * math.tau / 9)
                q = p + W.unit(f(0.75) - f(0.69)) * (z % 3 - 1) * 26
                w.rod([q + h * 26, q + h * 34 - u * 10, q + h * 22 - u * 58 + g * 14 * math.sin(z)], 7, 6, 26, dom, normal=h)
            for z in range(6):
                h = W.unit(np.cross(u, g) * (1 if z % 2 else -1) + g * (z - 2.5) * 0.35)
                w.part = "strap"
                e = lambda t: p + u * (24 + 74 * t - 118 * t * t) + h * (18 + 128 * t)
                for v in range(4):
                    x0, x1 = e(v / 4), e((v + 1) / 4)
                    w.plate((x0 + x1) / 2, np.cross(np.cross(h, u), x1 - x0), x1 - x0, (25 - 3 * v, 5, np.linalg.norm(x1 - x0) * 0.94), dom)
            way = W.unit(g * 0.75 + np.cross(u, g) * 0.6 * (1 if k % 2 else -1))
            c = p + way * 118 - u * 34
            w.part = "stalk"
            w.rod([p + (c - way * 24 - p) * t + u * 74 * math.sin(math.pi * t) for t in np.linspace(0.1, 1, 9)], 9, 9, 26, dom, normal=way)
            flower(w, c, way, u, S, dom, edge, k)
            w.sow(f(0.42) - d * 22, -d, W.LEDGE)
            k += 1
        for j in range(4):
            b = T.ground(d, T.round_about(d, j * math.pi / 2 + i), 128, 2)
            w.sow(b, b, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, trunk=W.TEAMS[1], bough=W.TEAMS[1], basket=W.TEAMS[1], moss=W.TEAMS[1], pouch=W.TEAMS[2], lip=W.TEAMS[2], strap=W.TEAMS[0], hood=W.TEAMS[0], ribbon=W.TEAMS[0], back=W.TEAMS[0], stalk=W.TEAMS[0], shield=W.TEAMS[0])


D0 = T.spread(N, 691, jitter=0.3)[3]
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
}


def _shots():
    i, j, k = 3, 0, 9
    d = D0
    o = T.round_about(d, i * 1.9)
    s = np.cross(d, o)
    a = j * math.tau / 3 + i * 1.1
    g = o * math.cos(a) + s * math.sin(a)
    b0 = d * (T.FLOOR + 5 + 560 * 0.80) + o * 60 * math.sin(2.6 * 0.80 + i)
    p = b0 + g * 300 * 0.72 + d * 70 * math.sin(2.3 * 0.72) + np.cross(d, g) * 30 * math.sin(4 * 0.72 + j)
    u = W.unit(p)
    way = W.unit(g * 0.75 + np.cross(u, g) * 0.6)
    c = p + way * 118 - u * 34
    SHOTS["flower"] = {"pos": (c + way * 330 - u * 20).tolist(), "target": (c - u * 50).tolist(), "fov": 78}
    SHOTS["pouch"] = {"pos": (c + way * 150 + u * 120).tolist(), "target": (c + way * 30 - u * 60).tolist(), "fov": 84}
    SHOTS["wood"] = {"pos": (d * 640 + s * 470).tolist(), "target": (d * 880).tolist(), "fov": 92}


_shots()
PARTS = {"nucleus": "Itsuitsyou", "membrane": "Cloudrepairs", "cytoplasm": ("Hoverby", "clumps"), "sky": "Bothways"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Charge", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Frond", "element": "Space", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "GhostBells", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Space"), ("Bee", "Charge"), ("TreeFrog", "Charge"), ("Draco", "Time"), ("Toucan", "Mass"), ("Silkmoth", "Space"))]
HIVES = [("Bee Hive", "Time")]
