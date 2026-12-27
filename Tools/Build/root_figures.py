#!/usr/bin/env python3
"""Plants whose secret is at the foot: a mandrake, a peanut and a mushroom in a net skirt (FigureFlora).

    python3 Tools/Build/root_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All three stand on the ground; the mandrake and the peanut are shown lifted out of it, root and all. Written into the
game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure, polar
from garden_figures import frame
from openwork_figures import bar
from showy_figures import ring
from spring_figures import tube
from wild_figures import ROOM, UP
import world as W

np = W.np


def lathe(f, pts, radii, n, thick, part, fill=0.92, root=False, skip=None):
    """A solid of staves round a bent axis: radii[k] is the girth at pts[k]."""
    m = len(pts) - 1
    for k in range(m):
        d0 = W.unit(pts[min(k + 1, m)] - pts[max(k - 1, 0)])
        d1 = W.unit(pts[min(k + 2, m)] - pts[k])
        x0, z0 = frame(d0)
        x1, z1 = frame(d1)
        for i in range(n):
            if skip and skip(k, i):
                continue
            a = (i + 0.5 * (k % 2)) * TAU / n
            p = pts[k] + ring(d0, x0, z0, a) * radii[k]
            q = pts[k + 1] + ring(d1, x1, z1, a) * radii[k + 1]
            out = W.unit(ring(d0, x0, z0, a) + ring(d1, x1, z1, a))
            wide = max(1.4, TAU * (radii[k] + radii[k + 1]) / 2 / n * fill)
            bar(f, p, q, out, wide, thick, part, root and k == 0 and i == 0)


def veiled_lady():
    """A veiled lady: a pitted bell of a cap, a white stalk, and a net skirt let down from under the cap nearly to the ground."""
    f = Figure()
    cap = ((19.0, -13.0), (20.0, -4.0), (18.0, 6.0), (13.5, 15.0), (7.0, 22.0), (3.4, 25.0))
    n = 12
    for k, ((r0, y0), (r1, y1)) in enumerate(zip(cap, cap[1:])):          # the cap is all pits: ridges round, ridges up
        for i in range(n):
            a, b = (i + 0.5 * (k % 2)) * TAU / n, (i + 0.5 * ((k + 1) % 2)) * TAU / n
            for e in (b, b - TAU / n if k % 2 == 0 else b + TAU / n):
                bar(f, polar(r0, a, y0), polar(r1, e, y1), polar(1.0, a), 2.6, 2.4, "ridge", k == 0 and i == 0 and e == b)
        for i in range(n):
            a, b = (i + 0.5 * (k % 2)) * TAU / n, (i + 1 + 0.5 * (k % 2)) * TAU / n
            bar(f, polar(r0, a, y0), polar(r0, b, y0), polar(1.0, (a + b) / 2), 2.2, 2.0, "ridge")
    for i in range(6):          # the hole at the very top
        bar(f, polar(3.6, i * TAU / 6, 25.6), polar(3.6, (i + 1) * TAU / 6, 25.6), UP, 2.6, 2.0, "eyelet")
    axis = [UP * (-16.0 - 9.0 * k) for k in range(11)]
    lathe(f, axis, [6.0, 7.0, 7.4, 7.6, 7.8, 8.0, 8.2, 8.4, 8.4, 8.0, 7.0], 8, 2.0, "stalk")
    rows, m = 9, 16
    prof = [(14.0 + 36.0 * (j / rows) ** 0.72, -14.0 - 70.0 * j / rows) for j in range(rows + 1)]
    for j in range(rows):          # the veil: a net of open eyes, each row wider than the last
        (r0, y0), (r1, y1) = prof[j], prof[j + 1]
        for i in range(m):
            a = (i + 0.5 * (j % 2)) * TAU / m
            for s in (-0.5, 0.5):
                b = a + s * TAU / m
                bar(f, polar(r0, a, y0), polar(r1, b, y1), polar(1.0, (a + b) / 2), 1.9, 1.5, "veil")
    r, y = prof[-1]
    for i in range(m):          # its hem
        a, b = (i + 0.5 * (rows % 2)) * TAU / m, (i + 0.5 * (rows % 2) + 1) * TAU / m
        p, q = polar(r, a, y), polar(r, b, y)
        c = (p + q) / 2 - UP * 2.4
        bar(f, p, c, polar(1.0, a), 2.4, 1.8, "hem")
        bar(f, c, q, polar(1.0, b), 2.4, 1.8, "hem")
    for i in range(9):          # the egg it broke out of, torn open
        a = i * TAU / 9
        tall = 9.0 + 5.0 * (i % 3 == 0) + 2.0 * (i % 2)
        bar(f, polar(9.0, a, -114.0), polar(16.0, a, -106.0), polar(1.0, a), 9.0, 1.8, "egg")
        bar(f, polar(16.0, a, -106.0), polar(16.5, a, -106.0 + tall), polar(1.0, a), 9.6, 1.6, "egg")
    for a, r, s in ((0.7, 40.0, 1.0), (3.3, 34.0, 0.7)):          # two that have not broken yet
        c = polar(r, a, -114.0 + 11.0 * s)
        ys = (-11.0, -6.0, 1.0, 8.0, 12.0)
        lathe(f, [c + UP * (h * s) for h in ys], [v * s for v in (5.0, 10.0, 11.4, 8.4, 2.4)], 8, 1.8, "egg")
        for t in (0.35, 0.65):          # the white cord that joins them underground
            bar(f, polar(r * (t - 0.2), a, -115.0), polar(r * (t + 0.08), a, -115.0), UP, 2.4, 1.8, "cord")
    return f.finish(12.0, heart=ROOM)


def mandrake():
    """A mandrake pulled up: a rosette of crumpled leaves, apples in the middle, and a root with two arms and two legs."""
    f = Figure()
    for k in range(11):          # broad crumpled leaves, up and over: whole blades, not feathers
        a = k * 2.39996
        o, side = polar(1.0, a), polar(1.0, a + math.pi / 2)
        long, lift = (70.0, 0.55) if k % 3 == 0 else (60.0, 0.95) if k % 3 == 1 else (48.0, 1.5)
        steps = 6
        p = o * 11.0 + UP * -10.0
        for j in range(steps):
            t = (j + 0.5) / steps
            d = W.unit(o + UP * (lift - 1.7 * t ** 1.6))
            step = long / steps
            q = p + d * step
            up = W.unit(np.cross(side, d))
            up = up if up[1] > 0 else -up
            half = (4.0, 11.5, 15.0, 15.5, 12.5, 6.0)[j]
            bar(f, p, q, up, 2.4, 2.2, "vein", k == 0 and j == 0)
            for s in (-1, 1):          # each half: an inner strip along the vein and an outer one turned up in a wave
                inner = min(half, 7.6)
                e = W.unit(side * s + up * 0.22)
                at = (p + q) / 2 + e * 1.5
                f.plate(at + e * inner / 2, W.unit(np.cross(d, e)), d, (inner, 1.1, step * 0.98), "leaf")
                if half > 9.0:
                    g = W.unit(side * s + up * (0.75 if (j + k) % 2 else -0.05))
                    f.plate(at + e * (inner + 0.3) + g * (half - inner) / 2, W.unit(np.cross(d, g)), d, (half - inner, 1.1, step * 0.98), "frill")
            p = q
    for i in range(5):          # the apples, low among the leaves
        a = i * TAU / 5 + 0.3
        c = polar(20.0, a, 9.0 + 3.0 * (i % 2))
        bar(f, polar(12.0, a, -7.0), c - UP * 6.0, polar(1.0, a), 1.8, 1.6, "stem")
        lathe(f, [c + UP * h for h in (-5.6, -2.0, 2.4, 5.6)], [2.6, 5.8, 5.4, 1.8], 6, 1.6, "apple")
    for i in range(8):          # the crown, where the leaves join the neck
        a = i * TAU / 8
        bar(f, polar(5.0, a, -19.0), polar(12.0, a, -10.0), polar(1.0, a), 4.6, 1.8, "crown")
    # the root: a neck, shoulders, a waist, hips
    body = [(5.0, -15.0), (6.4, -21.0), (12.4, -28.0), (14.6, -36.0), (13.4, -45.0), (11.6, -54.0), (13.0, -63.0), (15.2, -71.0), (12.0, -79.0)]
    X = polar(1.0, 0.0)
    Z = polar(1.0, math.pi / 2)
    lathe(f, [UP * y + X * 3.4 * math.sin((y + 15.0) / 11.0) for _, y in body], [r for r, _ in body], 10, 2.2, "root")
    for s in (-1, 1):
        leg = [X * s * 6.5 + UP * -76.0, X * s * 10.0 + UP * -85.0, X * s * 13.0 + UP * -94.0 + Z * 2.0 * s, X * s * 13.6 + UP * -104.0 + Z * 5.0 * s, X * s * 12.0 + UP * -114.0 + Z * 7.0 * s, X * s * 12.4 + UP * -124.0 + Z * 6.0 * s, X * s * 16.0 + UP * -133.0 + Z * 4.0 * s, X * s * 21.0 + UP * -140.0 + Z * 2.0 * s]
        if s > 0:          # no root is the same on both sides: one knee is bent
            leg = [q + X * (6.0 * math.sin(math.pi * h / 7)) - Z * (9.0 * math.sin(math.pi * h / 7)) + UP * (1.6 * h) for h, q in enumerate(leg)]
        lathe(f, leg, [9.0, 9.2, 8.2, 6.8, 5.8, 4.6, 3.0, 1.4], 7, 2.0, "leg")
        arm = [X * s * 11.0 + UP * -31.0, X * s * 19.0 + UP * -34.0, X * s * 26.0 + UP * -41.0, X * s * 30.0 + UP * -50.0 + Z * 2.0, X * s * 29.0 + UP * -60.0 + Z * 6.0, X * s * 24.0 + UP * -68.0 + Z * 11.0, X * s * 20.0 + UP * -74.0 + Z * 15.0]
        if s < 0:
            arm = [q + (UP * 6.0 - X * 3.0) * (h / 6) ** 1.5 * 3.0 for h, q in enumerate(arm)]
        lathe(f, arm, [5.6, 5.2, 4.4, 3.8, 3.0, 2.2, 1.2], 6, 1.8, "arm")
        for h, (at, d) in enumerate(((leg[4], X * s + Z * 0.4), (leg[5], X * -s + Z * s), (arm[3], X * s - UP * 0.5), (leg[2], X * s - UP * 0.3 - Z * s), (leg[6], Z - UP * 0.6), (arm[5], X * s - Z * 0.4), (leg[1], Z * s + X * s * 0.4))):          # hairs
            d = W.unit(d - UP * 0.35)
            bar(f, at + d * 5.0, at + d * 14.0 - UP * 2.0, UP, 1.4, 1.0, "hair")
            bar(f, at + d * 14.0 - UP * 2.0, at + d * 21.0 - UP * 7.0, UP, 1.1, 0.9, "hair")
    for i in range(4):          # rings of old skin round the belly
        y = -40.0 - 9.0 * i
        r = 15.6 - 1.2 * (i == 1) - 1.6 * (i == 2)
        for j in range(3):
            a = i * 1.3 + j * 0.42
            bar(f, polar(r, a, y), polar(r, a + 0.42, y), UP, 1.8, 1.2, "crease")
    return f.finish(12.0, heart=ROOM)


def peanut():
    """A peanut lifted out: a low bush with its leaves in fours and yellow flowers, and pegs that dive into the ground and end in netted shells."""
    f = Figure()

    def shell(c, ax, s, part="shell", open_=False):
        prof = ((-21.0, 2.0), (-17.0, 7.0), (-11.0, 9.6), (-5.0, 8.8), (0.0, 7.0), (5.0, 8.6), (11.0, 9.4), (17.0, 6.4), (21.0, 2.0))
        x, z = frame(ax)
        n = 10
        lathe(f, [c + ax * h * s for h, _ in prof], [r * s for _, r in prof], n, 1.6, part, 0.80, skip=(lambda k, i: ring(ax, x, z, (i + 0.5 * (k % 2)) * TAU / n) @ open_ > 0.35) if open_ is not False else None)
        for h, r in prof[1:-1:2] if open_ is False else ():          # the net on the shell
            for i in range(n):
                a, b = ring(ax, x, z, i * TAU / n), ring(ax, x, z, (i + 1) * TAU / n)
                bar(f, c + (ax * h + a * (r + 1.0)) * s, c + (ax * h + b * (r + 1.0)) * s, ax, 1.5, 1.2, "net")
        if open_ is not False:          # two nuts in their skins
            for h in (-10.5, 10.5):
                lathe(f, [c + ax * (h + g) * s for g in (-6.4, -3.0, 1.6, 6.0)], [2.4 * s, 5.6 * s, 5.8 * s, 1.8 * s], 6, 1.6, "nut")

    arms = 7
    for k in range(arms):          # branches, low and spreading
        a = k * TAU / arms
        o, side = polar(1.0, a), polar(1.0, a + math.pi / 2)
        lift = 0.55 if k % 2 else 0.95
        pts = [o * (11.0 + 10.0 * j) + UP * (-9.0 + 10.0 * lift * j - 1.3 * j * j) for j in range(6)]
        bar(f, o * 4.4 + UP * -22.0, o * 11.0 + UP * -9.5, side, 2.6, 2.2, "branch", k == 0)
        tube(f, pts, 1.5, 3, 2.2, 1.3, "branch", 0.3)
        for j in range(1, 6):          # leaves: two pairs on a stalk
            s = -1 if j % 2 else 1
            d = W.unit(side * s * 0.9 + o * (0.35 if j < 5 else 1.2) + UP * 0.75)
            tip = pts[j] + d * 13.0
            bar(f, pts[j], tip, UP, 1.6, 1.2, "stalk")
            across = W.unit(np.cross(d, UP))
            face = W.unit(np.cross(across, d)) * 1.0
            face = face if face[1] > 0 else -face
            for q, back in enumerate((0.0, 7.0)):
                for e in (-1, 1):
                    v = W.unit(across * e + d * (0.75 if q == 0 else 0.1) + face * 0.12)
                    at = tip - d * back
                    f.plate(at + v * 4.4, face, v, (5.4, 1.0, 7.6), "leaf")
                    f.plate(at + v * 10.4, face, v, (6.6, 1.0, 5.2), "leaf")
        if k % 2 == 0:          # a flower in the fork
            c = pts[2] + UP * 9.0 - side * 4.0
            bar(f, pts[2], c, o, 1.3, 1.1, "stalk")
            f.plate(c + UP * 4.6 - o * 1.6, o, UP, (10.0, 1.2, 8.6), "flower")
            for e in (-1, 1):
                f.plate(c + side * e * 3.0 + o * 2.4, W.unit(side * e + UP * 0.5), o, (4.4, 1.0, 5.6), "flower")
        # the peg: out of the branch, over, and down into the dark
        foot = o * (34.0 if k % 2 else 46.0) + UP * (-66.0 if k % 2 else -52.0)
        start = pts[2]
        peg = [start, start + o * 6.0 + UP * 0.5, start + (foot - start) * np.array([0.55, 0.34, 0.55]), start + (foot - start) * np.array([0.85, 0.66, 0.85]), foot]
        tube(f, peg, 1.0, 3, 1.7, 1.2, "peg", 0.3)
        ax = W.unit(o * 0.85 - UP * 0.65 + side * (0.35 if k % 2 else -0.35))
        s = 1.12 if k % 3 == 0 else 0.92
        shell(foot + ax * 21.0 * s, ax, s, open_=W.unit(o + UP * 0.8 + side) if k == 3 else False)
    stem = [UP * (-20.0 - 8.4 * j) + polar(1.4 * (j % 2), j) for j in range(11)]
    lathe(f, stem, [4.4, 4.6, 4.6, 4.4, 4.0, 3.6, 3.2, 2.8, 2.2, 1.6, 1.0], 6, 1.8, "root")
    for j in range(5, 11):          # side roots, with the beads that make its own feed
        for s in (0.0, 2.1, 4.2):
            a = j * 1.3 + s
            p = stem[j] + polar(3.0, a)
            q = p + polar(11.0, a) - UP * 4.0
            e = q + polar(8.0, a + 0.3) - UP * 7.0
            bar(f, p, q, UP, 1.5, 1.1, "rootlet")
            bar(f, q, e, UP, 1.2, 1.0, "rootlet")
            f.plate(q, UP, polar(1.0, a), (3.4, 3.4, 3.4), "bead")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "VeiledLady": (veiled_lady, "a pitted bell of a cap on a white stalk, and a net skirt let down from under it nearly to the ground",
        "The net comes down in an hour or two, about breakfast time. By evening it is gone. Each element is its own plant."),
    "Mandrake": (mandrake, "crumpled leaves and a ring of apples over a root with two arms and two legs",
        "They say it screams when it is pulled up. This one has been pulled up. Each element is its own plant."),
    "Peanut": (peanut, "a low bush with its leaves in fours, and pegs that dive into the ground and end in netted shells",
        "It flowers in the light and then buries the result. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
