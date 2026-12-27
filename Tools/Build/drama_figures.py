#!/usr/bin/env python3
"""Small dramas: leafcutter ants going home, a cuckoo in a warbler's nest, a trapdoor spider (FigureFlora).

    python3 Tools/Build/drama_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, cloud, string
from wild_figures import ROOM, UP
import world as W

np = W.np


def turn(a):
    return RIGHT * math.cos(a) + NEAR * math.sin(a)


def shell(f, c, x, y, z, a, b, d, rows, m, part, thick=2.6, lo=0.0, hi=1.0, skip=None):
    """A closed skin round an egg: half sizes a along x, b along y, d along z; tiled in rows down the y axis."""
    for i in range(rows):
        t = math.pi * (lo + (hi - lo) * (i + 0.5) / rows)
        s, u = math.sin(t), math.cos(t)
        n = max(4, int(round(m * s ** 0.8)))
        for k in range(n):
            g = TAU * (k + 0.5 * (i % 2)) / n
            e = x * math.cos(g) * s * a + z * math.sin(g) * s * d
            p = c + e + y * u * b
            if skip and skip(p):
                continue
            o = W.unit(x * math.cos(g) * s / a + z * math.sin(g) * s / d + y * u / b)
            w = W.unit(z * math.cos(g) * d - x * math.sin(g) * a)
            wide = TAU / n * s * math.hypot(z.dot(w) * d, x.dot(w) * a)
            f.plate(p, o, np.cross(o, w), (max(2.0, wide * 0.94), thick, math.pi * (hi - lo) / rows * math.hypot(a * u, b * s) * 0.94), part)


def lit(f):
    """The limb from the crystal goes to the nearest prism that stands clear of its room."""
    d = np.linalg.norm(np.array(f.c), axis=1)
    d[d < 24.0] = 1e9
    f.first[int(np.argmin(d))] = True


def leafcutters():
    """Leafcutter ants going home: a long bough that rises across the view, and along the top of it a line of ants, each holding up a great round piece of cut leaf like a sail, with the leaf they are cutting at the far end, bites out of its edge."""
    f = Figure()
    pts = [RIGHT * -150.0 - UP * 66.0, RIGHT * -70.0 - UP * 40.0 + NEAR * 8.0, RIGHT * 20.0 - UP * 32.0, RIGHT * 100.0 - UP * 4.0 - NEAR * 6.0, RIGHT * 146.0 + UP * 34.0]
    bough = string(f, pts, [19.0, 17.0, 15.0, 12.0, 8.0], 0.95, "bough", step=10.6)

    def on(q):
        i = min(len(bough) - 2, max(0, int(q * (len(bough) - 1))))
        t = q * (len(bough) - 1) - i
        return bough[i] * (1 - t) + bough[i + 1] * t, W.unit(bough[min(i + 2, len(bough) - 1)] - bough[max(0, i - 1)])
    for q, k, r in ((0.13, 1.4, 31.0), (0.43, 1.5, 35.0), (0.74, 1.35, 30.0)):
        p, d = on(q)
        d = -d                                                   # home is down the bough
        u = W.unit(UP - d * float(np.dot(UP, d)))
        c = p + u * (6.0 + 17.0 * k)
        shell(f, c, u, d, NEAR, 5.0 * k, 7.0 * k, 5.0 * k, 3, 6, "ant", thick=2.4)
        shell(f, c - d * 17.0 * k + u * 2.0 * k, u, d, NEAR, 8.4 * k, 11.0 * k, 8.0 * k, 4, 7, "ant", thick=2.6)
        h = c + d * 14.0 * k + u * 3.0 * k
        shell(f, h, u, d, NEAR, 7.6 * k, 7.0 * k, 8.0 * k, 4, 7, "ant", thick=2.4)
        for e in (-1.0, 1.0):
            string(f, [h + d * 4.0 * k + NEAR * e * 4.0, h + d * 13.0 * k - u * 2.0 * k + NEAR * e * 8.0, h + d * 21.0 * k - u * 9.0 * k + NEAR * e * 9.0], [3.2, 3.0, 2.6], 0.95, "feeler", step=8.0)
            for a in (-1.0, 0.0, 1.0):
                k0 = c + NEAR * e * 4.0 + d * a * 3.0
                string(f, [k0, k0 + NEAR * e * 9.0 + d * a * 11.0 * k + u * 6.0, k0 + NEAR * e * 13.0 + d * a * 20.0 * k - u * 19.0 * k], [3.8, 3.6, 2.8], 0.95, "leg", step=9.0)
        lc = h + u * (12.0 + r) * 1.0 - d * 5.0 * k                # the piece of leaf, edge on the wind
        n = W.unit(NEAR + d * 0.30)
        s = W.unit(np.cross(u, n)); w = np.cross(n, s)
        rows = 5
        for i in range(rows):
            y = ((i + 0.5) / rows * 2.0 - 1.0) * r
            half = math.sqrt(max(0.0, r * r - y * y)) * (1.0 if y > -r * 0.5 else 0.8)
            m = max(1, int(round(2 * half / 12.0)))
            for j in range(m):
                x = ((j + 0.5) / m * 2.0 - 1.0) * half
                f.plate(lc + s * x + w * y + n * 5.0 * math.sin(x / r * 1.5 + q * 9.0), W.unit(n - s * 0.2 * math.cos(x / r)), w, (2 * half / m * 0.95, 2.6, 2 * r / rows * 0.95), "leaf")
    b = bough[-1]                                                # the leaf they cut from
    o = W.unit(UP * 0.96 + RIGHT * -0.10)
    n = W.unit(NEAR - o * float(np.dot(NEAR, o)))
    s = np.cross(o, n); s = s if s[0] > 0 else -s
    R = 12
    for i in range(R):
        q = (i + 0.5) / R
        L = 118.0
        half = 44.0 * math.sin(math.pi * (0.06 + 0.90 * q)) ** 0.8
        c = b + o * (8.0 + L * q)
        f.plate(c, n, o, (4.0, 4.0, L / R * 0.97), "rib")
        for e in (-1.0, 1.0):
            m = max(1, int(round(half / 11.0)))
            for j in range(m):
                x = 2.4 + (j + 0.5) / m * half
                p = c + s * e * x + o * x * 0.25
                if any(math.hypot(x * e - bx, L * q - by) < 21.0 for bx, by in ((-42.0, 36.0), (-38.0, 74.0), (42.0, 92.0))):
                    continue                                     # cut away in round bites
                f.plate(p + n * 0.12 * x, W.unit(n - s * e * 0.2), W.unit(o + s * e * 0.25), (half / m * 0.94, 2.6, L / R * 0.95), "leaf")
    lit(f)
    return f.finish(34.0, heart=ROOM)


def cuckoo_in_the_nest():
    """A cuckoo in somebody else's nest: a small woven cup in a fork of twigs, wholly filled by one enormous fat chick with its beak wide open, and a tiny warbler standing on the rim, stretching up to put a grub into it."""
    f = Figure()
    c = UP * -66.0
    for i in range(6):                                           # the nest, too small
        q = (i + 0.5) / 6
        y = -34.0 + 44.0 * q
        r = 52.0 * math.sin(min(1.0, 0.34 + 0.9 * q) * math.pi / 2)
        m = int(round(TAU * r / 15.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            o = turn(a)
            v = W.unit(np.cross(UP, o) + UP * 0.28 * (-1) ** (k + i) + o * 0.1 * math.sin(k * 2.0))
            f.plate(c + o * r + UP * y, W.unit(o - UP * 0.4 * (1 - q)), v, (6.6, 5.0, 20.0), "weave")
    for a, L in ((0.15, 92.0), (3.0, 96.0), (4.6, 70.0)):
        o = turn(a)
        foot = c - UP * 84.0
        string(f, [foot, foot + UP * 22.0 + o * 12.0, c - UP * 26.0 + o * 46.0, c + UP * 22.0 + o * L], [15.0, 12.0, 9.0, 4.0], 0.95, "twig", root=False)
        for i, y in ((0.55, 4.0), (0.85, 18.0)):
            p = c + UP * y + o * (46.0 + (L - 46.0) * i)
            for e in (-1.0, 1.0):
                g = W.unit(o * 0.5 + UP * 0.5 + np.cross(UP, o) * e * 0.8)
                for j in range(3):
                    f.plate(p + g * (8.0 + 9.0 * j), W.unit(UP - g * float(np.dot(UP, g)) + NEAR * 0.4), g, ((10.0, 14.0, 8.0)[j], 2.6, 9.0), "leaf")
    b = c + UP * 52.0                                              # the chick
    rows = 13
    for i in range(rows):
        u = -0.93 + 1.80 * (i + 0.5) / rows
        r = math.sqrt(1.0 - u * u)
        m = max(6, int(round(24 * r)))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            o = turn(a)
            f.plate(b + o * r * 58.0 + UP * u * 62.0, W.unit(o * r / 58.0 + UP * u / 62.0 - UP * 0.004), W.unit(UP * r - o * u), (TAU * r * 58.0 / m * 0.88, 3.6, 62.0 * 1.8 / rows * 0.92 / max(0.6, r)), "chick")
    h = b + UP * 66.0 + RIGHT * 14.0 + NEAR * 8.0
    shell(f, h, RIGHT, UP, NEAR, 27.0, 23.0, 24.0, 7, 12, "head", thick=3.0)
    w = W.unit(RIGHT * 0.92 + UP * 0.26 + NEAR * 0.10)
    q = W.unit(UP - w * float(np.dot(UP, w)))
    for e in (1.0, -1.0):                                        # the gape
        v = W.unit(w + q * e * 0.52)
        for i in range(4):
            f.plate(h + w * 20.0 + v * (6.0 + 9.4 * i), W.unit(np.cross(v, NEAR)), v, (22.0 - 5.0 * i, 4.6, 9.2), "gape")
    for i in range(4):                                           # its stub of a wing
        for j in range(3):
            v = W.unit(-UP + RIGHT * (0.15 + 0.35 * j))
            p = b + RIGHT * (4.0 + 15.0 * j) + NEAR * (62.0 - 5.0 * j) + UP * (20.0 - 4.0 * j) + v * 11.5 * i
            f.plate(p, W.unit(NEAR + RIGHT * 0.3 * j), v, (12.0 - 1.4 * i, 4.6, 10.8), "wing")
    p = c + RIGHT * 100.0 + UP * 92.0 + NEAR * 6.0                    # the warbler
    d = W.unit(UP * 0.86 - RIGHT * 0.40)
    s = np.cross(NEAR, d)
    shell(f, p, s, d, NEAR, 11.0, 20.0, 10.0, 5, 8, "bird", thick=2.6)
    k = p + d * 24.0
    shell(f, k, RIGHT, UP, NEAR, 8.0, 7.4, 7.4, 4, 7, "bird", thick=2.4)
    f.plate(k - RIGHT * 12.0 + UP * 3.0, NEAR, W.unit(-RIGHT + UP * 0.3), (3.8, 3.6, 10.0), "bill")
    f.plate(k - RIGHT * 19.0 + UP * 3.0, NEAR, W.unit(UP + RIGHT * 0.5), (4.6, 4.6, 15.0), "grub")
    for e in (-1.0, 1.0):
        string(f, [p - d * 18.0 + s * e * 2.0, p - d * 48.0 + s * e * 5.0], [5.4, 3.6], 0.95, "tail", step=8.0)
        string(f, [p - d * 12.0 + s * 4.0 + NEAR * e * 4.0, c + RIGHT * (84.0 + 5.0 * e) + UP * 36.0 + NEAR * e * 4.0, c + RIGHT * 66.0 + UP * 12.0], [3.2, 3.0, 3.0], 0.95, "leg", step=8.0)
    lit(f)
    return f.finish(34.0, heart=ROOM)


def trapdoor_spider():
    """A trapdoor spider at home: a block of ground cut open to show a deep silk-lined shaft, its round lid of earth tipped up on a hinge, and the spider just inside with her front legs out over the rim, and a beetle walking past on the grass."""
    f = Figure()
    n = NEAR
    P = lambda x, y, z=0.0: RIGHT * x + UP * y + n * z
    top = 40.0
    h = 12.0
    shaft = lambda y: 10.0 * math.sin(y * 0.022 + 0.4)
    wide = lambda y: 37.0 + (9.0 if y < -100.0 else 0.0)
    for j in range(17):
        y = top - h * (j + 0.5)
        for i in range(22):
            x = (i - 10.5) * h + (h / 2 if j % 2 else 0.0)
            if abs(x) > 122.0 + 5.0 * math.sin(j * 1.9) or abs(x - shaft(y)) < wide(y) + h * 0.55 and y > -146.0:
                continue
            f.plate(P(x, y, 1.6 * math.sin(i * 2.3 + j)), n, UP, (h * 0.93, 5.0, h * 0.93), "earth")
    for j in range(22):                                          # the lining, half a tube going back into the block
        y = top - 8.4 * (j + 0.5)
        if y < -146.0:
            break
        w = wide(y)
        for k in range(9):
            a = math.pi * (k + 0.5) / 9
            o = RIGHT * math.cos(a) - n * math.sin(a)
            if 1 < k < 7:
                continue
            f.plate(P(shaft(y), y, -4.0) + o * w, o, UP, (math.pi * w / 9 * 0.88, 2.4, 7.6), "silk")
    for k in range(20):                                          # the grass
        x = -118.0 + 236.0 * (k + 0.5) / 20
        if -78.0 < x < 62.0:
            continue
        for e in (-0.35, 0.05, 0.4):
            f.plate(P(x + e * 9.0, top + 10.0, 6.0 * math.sin(k * 2.0)), n, W.unit(UP + RIGHT * e), (3.0, 2.4, 18.0 + 5.0 * math.sin(k * 1.7)), "grass")
    hinge = P(shaft(top) - 58.0, top + 6.0, -20.0)                   # the lid
    g = W.unit(UP * 0.92 - RIGHT * 0.12)
    nn = W.unit(RIGHT * 0.62 + NEAR * 0.78 - g * float(np.dot(RIGHT * 0.62 + NEAR * 0.78, g)))
    s = np.cross(nn, g)
    for i in range(7):
        y = (i + 0.5) / 7 * 2.0 - 1.0
        half = 40.0 * math.sqrt(1.0 - y * y * 0.96)
        m = max(2, int(round(2 * half / 13.0)))
        for k in range(m):
            f.plate(hinge + g * (41.0 + 40.0 * y) + s * ((k + 0.5) / m * 2.0 - 1.0) * half, nn, g, (2 * half / m * 0.94, 7.0, 80.0 / 7 * 0.94), "lid")
    c = P(shaft(20.0) + 4.0, 44.0, 14.0)                             # the spider
    shell(f, c - UP * 20.0, RIGHT, UP, n, 17.0, 18.0, 15.0, 6, 10, "spider", thick=2.8)
    shell(f, c + UP * 5.0, RIGHT, UP, n, 13.0, 11.0, 11.0, 5, 9, "spider", thick=2.6)
    for e in (-1.0, 1.0):
        for a, L in ((0.95, 1.0), (0.60, 1.0), (0.16, 0.86)):
            o = RIGHT * e * math.cos(a) + UP * math.sin(a)
            q0 = c + RIGHT * e * 9.0 + UP * 7.0
            string(f, [q0, q0 + o * 22.0 * L + UP * 14.0, q0 + o * 40.0 * L + UP * 4.0 + RIGHT * e * 12.0, q0 + o * 48.0 * L + RIGHT * e * 16.0 - UP * 8.0], [5.4, 5.0, 4.2, 3.0], 0.95, "leg", step=7.4)
        string(f, [c + RIGHT * e * 4.0 + UP * 11.0 + n * 6.0, c + RIGHT * e * 5.0 + UP * 22.0 + n * 9.0], [5.0, 3.0], 0.95, "fang", step=6.0)
    b = P(100.0, top + 26.0, 10.0)                                   # the beetle
    shell(f, b, RIGHT, UP, n, 15.0, 9.4, 10.0, 5, 8, "beetle", thick=2.6)
    shell(f, b - RIGHT * 18.0 - UP * 2.0, RIGHT, UP, n, 6.0, 6.0, 6.0, 3, 6, "beetle", thick=2.4)
    for x in (-9.0, 0.0, 9.0):
        string(f, [b + RIGHT * x - UP * 6.0 + n * 8.0, b + RIGHT * x * 1.7 - UP * 18.0 + n * 12.0], [3.0, 2.6], 0.95, "foot", step=6.0)
    lit(f)
    return f.finish(34.0, heart=ROOM)


SPECIES = {
    "Leafcutters": (leafcutters, "a line of ants along a bough, each holding up a round piece of leaf like a sail",
        "None of them has seen the whole leaf. Each element is its own plant."),
    "CuckooInTheNest": (cuckoo_in_the_nest, "one enormous chick filling a tiny nest, and a small bird stretching up to feed it",
        "Nobody has said anything yet. Each element is its own plant."),
    "TrapdoorSpider": (trapdoor_spider, "a shaft in cut-open ground with its lid tipped up, a spider reaching out of it and a beetle going by",
        "It was not open a moment ago. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
