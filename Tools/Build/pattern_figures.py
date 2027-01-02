#!/usr/bin/env python3
"""A leaf's breathing pore, the tiling that never repeats and the circles that are all linked (FigureFlora).

    python3 Tools/Build/pattern_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from primer_figures import F, X, Y, ribbon, smooth, spot
from small_figures import cord
from wild_figures import ROOM
import world as W

np = W.np


def small_breath():
    """One breathing pore of a leaf, as the microscope shows it: two fat curved cells lying lip to lip like a mouth a little open, their inner lips thick, green grains inside them, and all round them flat cells that fit together like pieces of a jigsaw. The crystal is in the open pore, and you can fly through."""
    f = Figure()
    for s in (-1, 1):          # the two beans, blunt at both ends, with a gap between them top and bottom
        n = 13
        a0 = 0.32
        for i in range(n):
            a = a0 + (math.pi - 2 * a0) * (i + 0.5) / n
            c = np.array([s * (1.5 + 33.0 * math.sin(a)), 66.0 * math.cos(a)])
            d = np.array([s * 33.0 * math.cos(a), -66.0 * math.sin(a)])
            long = float(np.linalg.norm(d)) * (math.pi - 2 * a0) / n
            d = d / float(np.linalg.norm(d))
            u = np.array([-d[1], d[0]])
            u = u * (1.0 if u[0] * s > 0 else -1.0)          # outward
            r = 15.5 if 0 < i < n - 1 else 11.5
            for k in range(9):
                th = (k + 0.5) * TAU / 9
                o = spot(*(u * math.cos(th)), 0.0) + F * math.sin(th)
                inner = math.cos(th) < -0.7
                if 0.25 < th < 2.5 and i % 2 and not inner:          # windows in the near side, to see the grains
                    continue
                f.plate(spot(*c, 0.0) + o * r, W.unit(o), spot(*d), (TAU * r / 9 * 0.92, 7.0 if inner else 3.0, long * (0.94 + 0.10 * math.cos(th))), "lip" if inner else "guard cell", root=(i == n // 2 and inner))
            if i % 2 == 0:          # a green grain
                f.plate(spot(*c, 3.0), F, W.unit(spot(*d) + spot(*u) * 0.8 * (-1) ** (i // 2)), (6.0, 6.0, 9.0), "grain")
            if i in (0, n - 1):
                f.plate(spot(*(c + d * (long * 0.62) * (-1 if i == 0 else 1)), 0.0), spot(*d), spot(*u), (13.0, 3.2, 13.0), "guard cell")
    # the jigsaw cells round it: six, no two the same size, with deep round lobes where they fit into each other
    spokes = [0.35, 1.45, 2.45, 3.55, 4.55, 5.55]
    for k, a in enumerate(spokes):
        g = np.array([math.cos(a), math.sin(a)])
        start = 1.0 / math.sqrt((g[0] / 51.0) ** 2 + (g[1] / 73.0) ** 2)
        t = np.array([-g[1], g[0]])
        line = [tuple(g * (start + 84.0 * q) + t * 11.0 * math.sin(q * TAU * (1.5 if k % 2 else 2.0))) for q in np.linspace(0, 1, 60)]
        ribbon(f, np.array(line), (-3.0,), 9.0, 4.2, "wall", step=7.2)
        b = spokes[(k + 1) % 6] + (TAU if k == 5 else 0.0)
        edge = []
        for q in np.linspace(0, 1, 120):
            w = a + (b - a) * q
            h = np.array([math.cos(w), math.sin(w)])
            edge.append(tuple(h * (1.0 / math.sqrt((h[0] / 54.0) ** 2 + (h[1] / 80.0) ** 2) + 78.0 + 11.0 * math.sin(q * TAU * (2 if k % 3 else 1)))))
        ribbon(f, np.array(edge), (-3.0,), 9.0, 4.2, "wall", step=7.2)
    return f.finish(13.0, heart=ROOM)


def never_repeats():
    """The tiling that never repeats: two shapes of lozenge, a fat one and a thin one, fitted edge to edge round a five-pointed star, with every thin one filled. It has five-fold turns everywhere and no row that comes round again. It is bent like a shallow bowl, with the crystal in front of its middle."""
    f = Figure()
    gold = (1 + math.sqrt(5)) / 2
    tri = []          # the usual way: cut triangles into smaller ones, over and over
    for i in range(10):
        b, c = (np.exp(1j * (2 * i + q) * math.pi / 10) for q in (-1, 1))
        if i % 2 == 0:
            b, c = c, b
        tri.append((0, 0j, b, c))
    for _ in range(3):
        new = []
        for kind, a, b, c in tri:
            if kind == 0:
                p = a + (b - a) / gold
                new += [(0, c, p, b), (1, p, c, a)]
            else:
                q, r = b + (a - b) / gold, b + (c - b) / gold
                new += [(1, r, c, a), (1, q, r, b), (0, r, q, a)]
        tri = new
    size = 120.0

    def lift(z):
        z = z * size
        r = abs(z)
        return spot(z.real, z.imag, -20.0 + r * r / 520.0)

    def square_on(z):
        z = z * size
        return W.unit(F - X * (2 * z.real / 520.0) - Y * (2 * z.imag / 520.0))
    seen, thin = {}, {}
    for kind, a, b, c in tri:
        for p, q in ((a, b), (a, c)):
            m = (p + q) / 2
            seen[(round(m.real, 4), round(m.imag, 4))] = (p, q)
        if kind == 0:
            m = (b + c) / 2
            thin[(round(m.real, 4), round(m.imag, 4))] = (a, b, c)
    first = True
    for (u, v), (p, q) in sorted(seen.items(), key=lambda e: abs(complex(*e[0]))):
        for i in range(3):          # every edge in three pieces, standing up like the walls of a comb
            m = p + (q - p) * (0.08 + 0.84 * (i + 0.5) / 3)
            d = lift(q) - lift(p)
            f.plate(lift(m), square_on(m), W.unit(d), (3.6, 6.0, float(np.linalg.norm(d)) * 0.27), "edge", root=first)
            first = False
    for (u, v), (a, b, c) in thin.items():          # a thin lozenge is long and narrow, so one long tile fills it
        m = complex(u, v)
        d = lift(m + (m - a)) - lift(a)
        for e in (-1, 1):
            f.plate(lift(m + (m - a) * 0.25 * e), square_on(m), W.unit(d), (size * abs(b - m) * 0.74, 6.0, float(np.linalg.norm(d)) * 0.24), "thin tile")
    return f.finish(13.0, heart=ROOM)


def all_linked():
    """Circles, every one of them a perfect circle and every one linked once with every other: one hoop in the middle, a sleeve of hoops leaning round it, and a wide sleeve of hoops leaning round that. They sweep like the grain of a wound rope closed into a ring. The crystal is in the hole."""
    f = Figure()
    size = 47.0
    e1 = X
    e2 = W.unit(Y * 0.80 - F * 0.60)
    e3 = np.cross(e1, e2)
    for q, (h, n, wide, skip) in enumerate(((0.0, 1, 7.0, 0), (0.40, 6, 4.6, 0), (math.pi / 4, 14, 4.8, 0))):
        for k in range(n - skip):
            a = TAU * (k + 0.5) / n
            pts, mids = [], []
            for t in np.linspace(0, TAU, 721):
                p = np.array([math.cos(h) * math.cos(t), math.cos(h) * math.sin(t), math.sin(h) * math.cos(t + a), math.sin(h) * math.sin(t + a)])
                r = p[:3] / (1.0 - p[3])
                pts.append((e1 * r[0] + e2 * r[1] + e3 * r[2]) * size)
            pts = np.array(pts)
            run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
            step = 8.4 if q < 2 else 9.4
            even = np.linspace(0.0, run[-1], round(run[-1] / step) + 1)          # whole steps, so that every hoop closes
            pts = np.stack([np.interp(even, run, pts[:, c]) for c in range(3)], axis=1)

            def out(p):          # away from the middle hoop
                flat = p - e3 * float(p @ e3)
                return W.unit(p - W.unit(flat) * size) if h else W.unit(p)
            cord(f, pts, wide, 3.2 if h else 7.0, ("heart hoop", "inner hoops", "outer hoops")[q], step=step * 0.5, toward=out, fill=0.98, root=(q == 0 or k % 4 == 0))
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "SmallBreath": (small_breath, "two fat curved cells lying lip to lip like a mouth a little open, with jigsaw walls all round",
        "A leaf has a hundred thousand of these, and they all open at breakfast. Each element is its own plant."),
    "NeverRepeats": (never_repeats, "a shallow bowl of fat and thin lozenges fitted edge to edge round a five-pointed star",
        "You will think you have found the pattern. Each element is its own plant."),
    "AllLinked": (all_linked, "a ring of leaning hoops round a ring of leaning hoops round one hoop, each hoop linked with every other",
        "Pull on one and you have them all. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
