#!/usr/bin/env python3
"""Five garden plants with an outline of their own: a packed column of bells, a wrapped heart, a shrub of springs, a coil of funnels and a daisy with its skirt down (FigureFlora).

    python3 Tools/Build/bed_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Hyacinth, Cabbage, CorkscrewHazel, MorningGlory and Coneflower all stand on the ground.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bold_figures import square
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from showy_figures import ring
from wild_figures import ROOM, UP, strap, walk
import world as W


def hyacinth():
    """A hyacinth: a fat bulb, a sheath of channelled leaves, and one thick column packed with curled stars."""
    f = Figure()
    o = polar(1, 0.6)
    stem = walk(o * 11.0 - UP * 7.0, lambda t: UP + o * (0.10 - 0.18 * t), 15, 5.6)
    stalk(f, stem, lambda t: 4.4 - 2.0 * t)
    for row in range(6):                                    # the column: four rings of open stars with gaps between them, then buds
        c, g, L, t = stem[(5, 7, 9, 11, 13, 14)[row]]
        star = row < 4
        size = (1.22, 1.26, 1.16, 1.0, 1.0, 0.72)[row]
        for i in range(4):
            v = polar(1, (i + 0.5 * (row % 2)) * TAU / 4)
            d = W.unit(v + UP * (-0.25 + 0.13 * row))
            x, z = frame(d)
            f.plate(c + d * 6.4 * size, square(UP, d), d, (2.8 * size, 2.8 * size, 8.4 * size), "tube")
            if not star:
                f.plate(c + d * 10.6 * size, square(UP, d), d, (4.0 * size, 4.0 * size, 4.4 * size), "bud")
                continue
            for s in range(6):                              # six lobes, thrown right back
                u = ring(d, x, z, s * TAU / 6)
                f.plate(c + (d * 11.6 + u * 3.6) * size, W.unit(d + u * 0.35), W.unit(u - d * 0.35), (2.7 * size, 1.0, 5.4 * size), "petal")
    for k in range(7):                                      # leaves: stiff, folded, a little shorter than the flower
        a = 0.6 + k * TAU / 7 + 0.3
        v = polar(1, a)
        leaf = walk(o * 11.0 + v * 4.6 - UP * 6.0, lambda t, v=v: UP * (1.0 - 0.55 * t) + v * (0.42 + 0.95 * t * t), 9, 4.4 + 0.5 * (k % 3))
        strap(f, leaf, polar(1, a + math.pi / 2), lambda t: 7.0 * math.sin(math.pi * min(1.0, 0.30 + 0.66 * t)) + 0.6, lanes=2, thick=1.1, keel=0.42, part="leaf", fill=0.96)
    for row in range(3):                                    # the bulb's skins
        p = (0.75, 1.35, 1.95)[row]
        for i in range(8):
            v = polar(1, (i + 0.5 * (row % 2)) * TAU / 8)
            n = W.unit(v * math.sin(p) + UP * math.cos(p))
            f.plate(o * 11.0 - UP * 11.0 + n * 7.6, n, square(UP, n), (TAU * 7.6 * math.sin(p) / 8 * 0.96, 1.2, 5.0), "bulb")
    return f.finish(12.0, heart=ROOM)


def cabbage():
    """A cabbage: a tight round heart wrapped in leaves, and a wide ruff of big ribbed ones lying open round it."""
    f = Figure()
    o = polar(1, 0.6)
    base = o * 24.0 - UP * 9.0
    root = walk(-UP * 4.0 + o * 8.6, lambda t: o * 1.0 - UP * 0.35 * (1 - t), 4, 3.6)
    stalk(f, root, lambda t: 3.4, "stem")
    core = base + UP * 20.0
    R = 16.5
    for row in range(5):                                    # the heart: big leaves shut over one another, each lapping the next
        p = (0.30, 0.80, 1.30, 1.80, 2.30)[row]
        count = (3, 6, 8, 8, 6)[row]
        for i in range(count):
            q = i * TAU / count + 0.4 * row
            v, side = polar(1, q), polar(1, q + math.pi / 2)
            n = W.unit(v * math.sin(p) + UP * math.cos(p))
            f.plate(core + n * R, W.unit(n + side * 0.22), square(UP if p > 0.35 else v, n), (TAU * R * math.sin(p) / count * 1.02, 1.3, 8.0), "heart")
    for tier, (count, r0, up, long, wide, off) in enumerate(((5, 9.0, 1.05, 29.0, 20.0, 0.2), (7, 9.0, 0.42, 36.0, 20.0, 0.7))):
        for i in range(count):
            a = i * TAU / count + off
            v, side = polar(1, a), polar(1, a + math.pi / 2)
            leaf = walk(base + v * (r0 - 2.0) + UP * (4.0 - 1.6 * tier), lambda t, v=v, up=up: v * (1.15 - 0.35 * t) + UP * (up * (0.35 + 1.0 * t) - (0.9 * t * t if tier else 0.25 * t * t)), 7, long / 7)
            strap(f, leaf, side, lambda t, wide=wide: wide * math.sin(math.pi * (0.10 + 0.74 * t)) ** 0.75, lanes=3, thick=1.1, keel=0.26, part="leaf", fill=0.96)
            for c, g, L, t in leaf[1:6]:                    # the pale rib
                f.plate(c - W.unit(W.np.cross(side, g)) * -1.4, square(side, g), g, (1.6, 1.6, L * 1.02), "rib")
    return f.finish(12.0, heart=ROOM)


def corkscrew_hazel():
    """A corkscrew hazel: every bough and twig wound like a spring, bare but for hanging catkins."""
    f = Figure()

    def wind(start, d, n, L, turns, amp, phase, lift=0.0):
        d = W.unit(d)
        x, z = frame(d)
        pts = [start]
        for i in range(n):
            t = (i + 0.5) / n
            q = phase + turns * TAU * t
            e = W.unit(d + UP * lift * t + (x * math.cos(q) + z * math.sin(q)) * amp)
            pts.append(pts[-1] + e * L)
        out = []
        for i in range(n):
            e = pts[i + 1] - pts[i]
            out.append(((pts[i] + pts[i + 1]) / 2, W.unit(e), float(W.np.linalg.norm(e)), i / (n - 1)))
        return out

    def catkin(at, k):
        line = walk(at, lambda t: -UP + polar(1, k * 1.7) * 0.18, 5, 3.0)
        for i, (c, g, L, t) in enumerate(line):
            for m in range(2):
                v = polar(1, i * 0.9 + m * math.pi / 2)
                f.plate(c, v, g, (3.0 * (1.0 - 0.45 * t), 1.6, L * 0.92), "catkin")

    k = 0
    for b, (a, long, lean) in enumerate(((0.4, 13, 0.30), (1.7, 11, 0.62), (2.9, 12, 0.45), (4.2, 10, 0.75), (5.4, 12, 0.40))):
        o = polar(1, a)
        bough = wind(o * 9.8 - UP * 7.0, UP + o * lean, long * 3 // 2, 4.8, 1.9 + 0.2 * (b % 3), 0.80, a + 1.0, 0.3)
        stalk(f, bough, lambda t: 4.2 - 2.4 * t, "bough")
        for j in range(5, long * 3 // 2, 3):
            c, g, L, t = bough[j]
            v = W.unit(polar(1, a + j * 2.1) + UP * (0.55 - 0.3 * (j % 3)) + o * 0.5)
            twig = wind(c, v, 8, 3.9 - 0.9 * t, 1.5, 0.95, j * 1.3)
            stalk(f, twig, lambda s: 1.9 - 0.9 * s, "twig", False)
            if j % 2:
                for q in (0, 1):
                    catkin(twig[4 + 3 * q][0] - UP * 1.2, k)
                    k += 1
            curl = wind(twig[4][0], W.unit(v * 0.4 + W.np.cross(v, UP) * (1 if j % 2 else -1) + UP * 0.3), 6, 2.6, 1.2, 1.05, j * 0.7)
            stalk(f, curl, lambda s: 1.2 - 0.4 * s, "twig", False)
        end = tip(bough)[0]
        crook = wind(end, W.unit(o * 0.8 + UP * 0.2), 8, 3.4, 1.7, 1.1, a)
        stalk(f, crook, lambda s: 1.8 - 0.8 * s, "twig", False)
    return f.finish(12.0, heart=ROOM)


def morning_glory():
    """A morning glory: one twine that climbs in a coil round nothing at all, heart leaves on it, and wide funnels with a star in each."""
    f = Figure()
    n = 34
    for k in range(2):                                      # two twines wound the same way, opposite each other
        a0 = 0.5 + k * math.pi
        def spot(t, a0=a0):
            a = a0 + 2.15 * TAU * t
            r = 12.5 - 7.0 * t + 1.2 * math.sin(9.0 * t)
            return polar(1, a) * r + UP * (-7.0 + (92.0 - 18.0 * k) * t)
        pts = [spot(i / n) for i in range(n + 1)]
        line = []
        for i in range(n):
            d = pts[i + 1] - pts[i]
            L = float(W.np.linalg.norm(d))
            line.append(((pts[i] + pts[i + 1]) / 2, d / L, L, i / (n - 1)))
        stalk(f, line, lambda t: 2.4 - 1.1 * t, "twine")
        for j in range(4, n - 1, 3):                        # a heart leaf at every third joint
            c, g, L, t = line[j]
            v = W.unit(W.np.array([c[0], 0.0, c[2]]))
            size = 1.15 - 0.45 * t
            if (j + k) % 2 == 0 and j > 6:                  # or a flower
                arm = walk(c + v, lambda s, v=v: v + UP * 0.35, 2, 3.6 * size)
                stalk(f, arm, lambda s: 1.3, "arm", False)
                at, _ = tip(arm)
                if t > 0.80:                                # a furled bud
                    for i in range(3):
                        u = polar(1, i * TAU / 3)
                        f.plate(at + W.unit(v + UP * 0.6) * 4.0 + u * 0.7, square(UP, W.unit(v + UP * 0.6)), W.unit(v + UP * 0.6 + u * 0.12), (1.9, 1.9, 9.0), "bud")
                    continue
                ax = W.unit(v + UP * 0.42)
                x, z = frame(ax)
                r = 11.5 * size
                for i in range(5):
                    for s, (w0, up0, w1, up1, part) in enumerate(((0.10, 0.0, 0.26, 0.62, "throat"), (0.26, 0.62, 0.62, 0.98, "funnel"), (0.62, 0.98, 1.04, 1.02, "funnel"))):
                        for m in ((0,) if s == 0 else (-1, 1)):
                            q = i * TAU / 5 + m * TAU / 20
                            u = ring(ax, x, z, q)
                            p0, p1 = at + ax * up0 * r + u * w0 * r, at + ax * up1 * r + u * w1 * r
                            e = W.unit(p1 - p0)
                            wide = TAU * (w0 + w1) / 2 * r / (5 if s == 0 else 10) * 0.96
                            f.plate((p0 + p1) / 2, square(ax - u * 0.6, e), e, (wide, 1.0, float(W.np.linalg.norm(p1 - p0)) * 0.98), part)
                    u = ring(ax, x, z, i * TAU / 5)         # the star: a rib up the middle of each fifth
                    p0, p1 = at + ax * 0.70 * r + u * 0.24 * r, at + ax * 1.10 * r + u * 0.98 * r
                    f.plate((p0 + p1) / 2, square(ax - u, W.unit(p1 - p0)), W.unit(p1 - p0), (1.3, 1.0, float(W.np.linalg.norm(p1 - p0))), "star")
                continue
            arm = walk(c + v, lambda s, v=v: v + UP * 0.5, 1, 3.4 * size)
            stalk(f, arm, lambda s: 1.2, "arm", False)
            at, _ = tip(arm)
            d = W.unit(v - UP * 0.55)
            s0 = W.unit(W.np.cross(UP, v))
            for m in (-1, 1):                               # two lobes behind the stalk, one point in front
                lobe = walk(at + s0 * m * 0.8 - d * 1.0, lambda s, m=m: s0 * m * (0.95 - 1.25 * s) + d * (0.10 + 1.1 * s), 5, 3.5 * size)
                strap(f, lobe, W.unit(s0 * m - d * 0.2), lambda s: size * 7.4 * math.sin(math.pi * (0.26 + 0.70 * s)), lanes=1, thick=1.0, part="leaf", fill=0.98)
            mid = walk(at + d * 1.2, lambda s: d, 3, 4.0 * size)
            strap(f, mid, s0, lambda s: size * (8.6 - 7.0 * s), lanes=1, thick=1.0, part="leaf", fill=0.98)
    return f.finish(12.0, heart=ROOM)


def coneflower():
    """A coneflower: a high spiked dome with its petals hanging down round it like a skirt."""
    f = Figure()
    for k, (a, tall, r, lean) in enumerate(((0.4, 78.0, 9.6, 0.24), (2.4, 56.0, 8.4, 0.36), (4.5, 66.0, 7.4, 0.30))):
        o = polar(1, a)
        line = walk(o * 10.8 - UP * 7.0, lambda t, o=o: UP + o * (lean - lean * 1.1 * t), 10, tall / 10)
        stalk(f, line, lambda t: 3.0 - 1.0 * t)
        at, g = tip(line)
        x, z = frame(g)
        for i in range(9):                                  # green cup under the dome
            v = ring(g, x, z, i * TAU / 9)
            f.plate(at + g * 1.2 + v * r * 0.42, W.unit(v - g * 1.3), W.unit(v + g * 0.55), (r * 0.30, 1.0, r * 0.80), "cup")
        turn = math.pi * (3.0 - math.sqrt(5.0))
        N = 62
        for i in range(N):                                  # the dome: spines on a sunflower's spiral, standing straight off it
            p = math.acos(1.0 - 1.02 * (i + 0.5) / N)
            d = W.unit(ring(g, x, z, i * turn) * math.sin(p) + g * 1.15 * math.cos(p))
            f.plate(at + g * 1.6 + d * r * 0.92, square(g if p > 0.3 else x, d), d, (r * 0.13, r * 0.13, r * 0.44), "spine")
        for i in range(16):                                 # the dome's skin, inside the spines
            p = 0.45 if i < 5 else 1.10
            q = i * TAU / 5 if i < 5 else (i - 5) * TAU / 11
            d = W.unit(ring(g, x, z, q) * math.sin(p) + g * 1.15 * math.cos(p))
            f.plate(at + g * 1.6 + d * r * 0.62, d, square(g, d), (r * (0.60 if i < 5 else 0.34), 1.2, r * 0.56), "dome")
        for i in range(13):                                 # the skirt
            v = ring(g, x, z, i * TAU / 13)
            long = r * (2.5 + 0.2 * (i % 3))
            petal = walk(at + g * 1.0 + v * r * 0.86, lambda t, v=v: v * (0.95 - 0.55 * t) - g * (0.25 + 1.0 * t), 5, long / 5)
            strap(f, petal, W.unit(W.np.cross(g, v)), lambda t: r * 0.50 * math.sin(math.pi * (0.26 + 0.62 * t)) ** 0.7, lanes=1, thick=1.0, part="petal", fill=0.96)
        for j in (2, 4, 6):                                 # rough leaves up the stem
            c, h, L, t = line[j]
            for m in range(2):
                v = polar(1, a + j * 0.8 + m * math.pi)
                size = 1.25 - 0.10 * j
                leaf = walk(c + v, lambda s, v=v: v + UP * (0.9 - 1.5 * s), 5, 4.0 * size)
                strap(f, leaf, W.unit(W.np.cross(UP, v)), lambda s: size * 8.0 * math.sin(math.pi * (0.14 + 0.82 * s)) ** 1.1 + 0.4, lanes=2, thick=1.0, keel=0.20, part="leaf", fill=0.95)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Hyacinth": (hyacinth, "a thick column packed with curled stars, in a sheath of folded leaves on a fat bulb",
        "A thick column packed with curled stars, standing in its own leaves. You will know where it is long before you see it. Each element is its own plant."),
    "Cabbage": (cabbage, "a tight round heart wrapped in leaves, with a wide ruff of ribbed ones lying open round it",
        "A tight round heart, wrapped, and wrapped again, and a wide ruff of ribbed leaves lying open round it. Nobody has seen the middle. Each element is its own plant."),
    "CorkscrewHazel": (corkscrew_hazel, "a bare shrub whose every bough and twig is wound like a spring, hung with catkins",
        "Every bough and twig is wound like a spring, and it is hung with small soft tails. It set out for the light and kept changing its mind. Each element is its own plant."),
    "MorningGlory": (morning_glory, "a twine that climbs in a coil, hung with heart leaves and wide starred funnels",
        "A twine that climbs in a coil round something that is not there any more, hung with wide starred funnels. Up before you, always. Each element is its own plant."),
    "Coneflower": (coneflower, "a high spiked dome with its petals hanging down round it like a skirt",
        "A high spiked dome with its petals hanging down round it like a skirt. Everything with a tongue comes here in the end. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
