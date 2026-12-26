#!/usr/bin/env python3
"""Five plants known by their heads: domes, scales, urns, cones and joints (FigureFlora).

    python3 Tools/Build/showy_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Hydrangea stands in shade, Artichoke on open ground, Bromeliad needs no ground (sow it on boughs and walls), Hops climbs, Cholla stands on
dry ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from bold_figures import square
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from wild_figures import ROOM, UP, strap, walk
import world as W


def ring(ax, x, z, b):
    """The direction at angle b round an axis whose frame is x, z."""
    return x * math.cos(b) + z * math.sin(b)


def hydrangea():
    """A hydrangea: domes as wide as the leaves below them, each dome built of small flat four-petalled florets that touch edge to edge."""
    f = Figure()
    for k, (a, tall, r) in enumerate(((0.2, 44.0, 14.5), (1.5, 30.0, 12.0), (2.8, 38.0, 13.0), (4.1, 25.0, 11.0), (5.3, 34.0, 12.0))):
        o = polar(1, a)
        stem = walk(o * 9.8 - UP * 7.0, lambda t, o=o: UP + o * (0.95 - 0.55 * t), 6, tall / 6)
        stalk(f, stem, lambda t: 3.0 - 0.9 * t)
        top, ax = tip(stem)
        x, z = frame(ax)
        n = int(1.65 * r)
        for i in range(n):                                  # florets over a little more than half a ball
            c = 1 - 1.18 * (i + 0.5) / n
            s = math.sqrt(max(0.0, 1 - c * c))
            v = W.unit(ring(ax, x, z, i * W.GOLDEN) * s + ax * c)
            at = top + ax * r * 0.10 + v * r * (0.96 + 0.05 * (i % 2))
            p, q = frame(v)
            if i % 4 == 0:                                  # its thread down to the stem
                f.plate(top + ax * r * 0.10 + v * r * 0.50, p, v, (0.9, 0.9, r * 0.84), "thread")
            for j in range(4):
                e = W.unit(ring(v, p, q, j * TAU / 4 + 0.7 * i) + v * 0.10)
                f.plate(at + e * r * 0.19, square(v, e), e, (r * 0.31, 0.9, r * 0.33), "floret")
            f.plate(at + v * 0.7, p, v, (1.4, 1.4, 1.4), "eye")
        for j in (2, 4):                                    # broad toothed leaves in pairs, each pair a quarter turn on
            c, g, L, t = stem[j]
            for m in (-1, 1):
                out = W.unit(polar(1, a + (0.4 if j == 2 else 0.4 + math.pi / 2)) * m + o * 0.25)
                path = walk(c + out * 1.4, lambda t, out=out: out + UP * (0.45 - 1.05 * t), 5, 3.5)
                strap(f, path, W.unit(np.cross(UP, out)), lambda t: 11.0 * math.sin(math.pi * (0.20 + 0.72 * t)) ** 0.9, lanes=2, thick=0.8, keel=0.22, part="leaf", fill=0.95)
    return f.finish(12.0, heart=ROOM)


def artichoke():
    """An artichoke: a great bud of thick scales laid like roof tiles on a ribbed pole, one more with its brush let out, over long torn silver leaves."""
    f = Figure()

    def bud(top, ax, r, open_):
        x, z = frame(ax)
        rows = 7
        for j in range(rows):                               # scales, from the wide foot to the closed point
            t = j / (rows - 1)
            w = r * (0.62 + 0.42 * math.sin(math.pi * (0.20 + 0.75 * t))) * (1.0 - (0.10 if open_ else 0.62) * t ** 1.7)
            n = 9 if j < 5 else 7
            for i in range(n):
                v = ring(ax, x, z, (i + 0.5 * (j % 2)) * TAU / n)
                e = W.unit(ax * (0.65 + 0.7 * t) + v * (0.62 - (0.35 if open_ else 1.05) * t))
                at = top + ax * r * (0.10 + 1.55 * t) + v * w
                q = square(v, e)
                f.plate(at, q, e, (r * 0.66 * (1 - 0.25 * t), r * 0.15, r * 0.52), "scale")
                f.plate(at + e * r * 0.40, q, W.unit(e - v * 0.10), (r * 0.36 * (1 - 0.25 * t), r * 0.13, r * 0.32), "point")
        f.plate(top + ax * r * 0.7, x, ax, (r * 0.8, r * 0.8, r * 1.4), "core")
        if open_:                                           # the brush
            for i in range(46):
                c = 1 - 0.55 * (i + 0.5) / 46
                v = W.unit(ring(ax, x, z, i * W.GOLDEN) * math.sqrt(1 - c * c) + ax * c)
                f.plate(top + ax * r * 1.35 + v * r * 0.95, square(x if abs(float(np.dot(x, v))) < 0.9 else z, v), v, (r * 0.10, r * 0.10, r * 1.25), "brush")

    for a, tall, r, open_ in ((0.4, 46.0, 12.5, False), (2.4, 60.0, 9.5, True), (4.4, 30.0, 8.5, False)):
        o = polar(1, a)
        stem = walk(o * 10.0 - UP * 7.0, lambda t, o=o: UP + o * (0.45 - 0.30 * t), 7, tall / 7)
        stalk(f, stem, lambda t: 4.0 - 0.9 * t)
        top, ax = tip(stem)
        bud(top, ax, r, open_)
    for k in range(9):                                      # leaves, arched and torn to the midrib
        a = k * W.GOLDEN + 1.2
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        rib = walk(o * 9.6 - UP * 6.4, lambda t, o=o: UP * (1.25 - 2.3 * t) + o * (0.55 + 0.5 * t), 9, 5.0)
        strap(f, rib, side, lambda t: 2.4 - 1.4 * t, thick=1.3, part="rib", root=True, fill=0.96)
        for j, (c, g, L, t) in enumerate(rib[1:], 1):
            n = W.unit(np.cross(g, side))
            n = n if n[1] > 0 else -n
            long = 9.5 * math.sin(math.pi * (0.16 + 0.74 * t))
            for m in (-1, 1):
                e = W.unit(side * m + g * 0.75 + n * 0.25)
                f.plate(c + e * long * 0.52, square(n, e), e, (3.6 * (1 - 0.4 * t), 0.8, long), "leaf")
    return f.finish(12.0, heart=ROOM)


def bromeliad():
    """A bromeliad: an urn of stiff arching straps that holds the rain, and out of it a flat spike of folded boat-shaped bracts, left and right."""
    f = Figure()
    for k in range(17):                                     # straps, the outer ones long and bent right over
        a = k * W.GOLDEN
        t0 = k / 16
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        long = 46.0 - 17.0 * t0
        path = walk(o * (9.6 - 1.4 * t0) - UP * (7.0 - 3.0 * t0), lambda t, o=o, t0=t0: UP * (1.15 - (2.1 - 1.2 * t0) * t) + o * (0.42 + (0.95 - 0.5 * t0) * t), 9, long / 9)
        strap(f, path, side, lambda t: 7.4 * (1.0 - 0.78 * max(0.0, t - 0.25) / 0.75), lanes=2, thick=0.9, keel=0.30, part="strap", root=True, fill=0.96)
        for j in range(1, 8, 2):                            # teeth on the edge
            c, g, L, t = path[j]
            for m in (-1, 1):
                w = 3.7 * (1.0 - 0.78 * max(0.0, t - 0.25) / 0.75)
                e = W.unit(side * m + g * 0.6)
                f.plate(c + side * m * w + UP * 0.8 + e * 0.9, square(UP, e), e, (0.8, 0.7, 2.2), "tooth")
    pole = walk(polar(9.0, 0.6) - UP * 2.0, lambda t: UP + polar(1, 0.6) * (-0.10 + 0.55 * t * t), 13, 5.4)
    stalk(f, pole, lambda t: 3.0 - 1.2 * t, "pole")
    flat = polar(1, 0.6)                                    # the plane the spike lies in
    for j, (c, g, L, t) in enumerate(pole[4:], 0):
        lat = W.unit(flat - g * float(np.dot(flat, g)))
        m = 1 if j % 2 else -1
        big = 1.0 - 0.055 * j
        face = W.unit(np.cross(g, lat))
        path = walk(c + lat * m * 1.0, lambda t, lat=lat, m=m, g=g: lat * m * (1.0 - 0.25 * t) + g * (0.30 + 0.95 * t), 5, 4.2 * big)
        for s in (-1, 1):                                   # two sides of a boat, open along the top
            strap(f, [(cc + face * s * 1.5 * big * math.sin(math.pi * (0.15 + 0.8 * tt)), gg, LL, tt) for cc, gg, LL, tt in path], W.unit(np.cross(face, lat * m)), lambda t: 6.8 * big * math.sin(math.pi * (0.24 + 0.68 * t)), thick=1.0, part="boat", fill=0.96)
        for i in range(3):                                  # what looks out of it
            cc, gg, LL, tt = path[1 + i]
            e = W.unit(g * 1.2 + lat * m * (0.1 + 0.25 * i))
            f.plate(cc + e * 4.4 * big, face, e, (1.5, 1.5, 4.6 * big), "flower")
    end, g = tip(pole)
    f.plate(end + g * 2.4, polar(1, 0.6 + math.pi / 2), g, (2.6, 2.6, 5.4), "boat")
    return f.finish(12.0, heart=ROOM)


def hops():
    """Hops: two rough bines wound round each other and round nothing, hung with pale papery cones and three-fingered leaves in pairs."""
    f = Figure()
    n, high = 40, 98.0
    lines = []
    for b in range(2):
        pts = []
        for j in range(n + 1):
            t = j / n
            r = 13.0 - 5.0 * t
            pts.append(polar(r, b * math.pi + 0.4 + 4.0 * math.pi * t) + UP * (-7.0 + high * t))
        path = [((p + q) / 2, W.unit(q - p), float(np.linalg.norm(q - p)), (j + 0.5) / n) for j, (p, q) in enumerate(zip(pts, pts[1:]))]
        stalk(f, path, lambda t: 2.8 - 1.3 * t)
        lines.append(path)

    def cone(at, big):
        f.plate(at - UP * 0.8, polar(1, 0.2), -UP, (1.0, 1.0, 2.6), "thread")
        for j in range(5):                                  # papery scales, five to a row, each row tucked under the last
            t = j / 4
            w = big * 4.6 * math.sin(math.pi * (0.30 + 0.56 * t))
            for i in range(5):
                v = polar(1, (i + 0.5 * (j % 2)) * TAU / 5)
                e = W.unit(-UP + v * (0.42 - 0.50 * t))
                f.plate(at - UP * (3.4 + big * 2.9 * j) + v * w * 0.70, square(v, e), e, (w * 0.96, 1.0, big * 4.0), "cone")

    for b, path in enumerate(lines):
        for j in range(5, n, 7):
            c, g, L, t = path[j]
            o = W.unit(np.array([c[0], 0.0, c[2]]))
            for m in (-1, 1):                               # a pair of leaves, held out flat
                out = W.unit(o * 0.9 + np.cross(UP, o) * m)
                up = walk(c + out * 1.0, lambda t, out=out: out + UP * (0.5 - 0.5 * t), 2, 3.8)
                stalk(f, up, lambda t: 1.3, "leafstalk", False)
                at, _ = tip(up)
                face = W.unit(UP + out * 0.35)
                e0 = square(out, face)
                s0 = W.unit(np.cross(face, e0))
                size = 12.5 - 4.5 * t
                for q, long in ((-1.0, 0.85), (0.0, 1.15), (1.0, 0.85)):
                    e = W.unit(e0 * math.cos(q) + s0 * math.sin(q))
                    f.plate(at + e * size * 0.40 * long, square(face, e), e, (size * 0.50, 0.8, size * 0.70 * long), "leaf")
                    f.plate(at + e * size * 0.90 * long, square(face, e), e, (size * 0.28, 0.7, size * 0.38 * long), "leaf")
        for j in (15, 22, 29, 36):                          # and branches hung with cones, clear of the leaves
            c, g, L, t = path[j]
            o = W.unit(np.array([c[0], 0.0, c[2]]))
            arm = walk(c + o * 1.0, lambda t, o=o: o + UP * (0.55 - 1.2 * t), 4, 4.0)
            stalk(f, arm, lambda t: 1.4, "branch", False)
            cone(tip(arm)[0], 1.15 - 0.25 * t)
    return f.finish(12.0, heart=ROOM)


def cholla():
    """A cholla cactus: a short trunk that forks and forks again into slim round-ended joints, every knob with its star of spines, flowers at the tips."""
    f = Figure()

    def joint(start, ax, long, r, root=False):
        """One joint: a round core, and a knob with a star of spines at every turn of a spiral."""
        x, z = frame(ax)
        rows = max(3, int(round(long / 4.0)))
        for j in range(rows):
            t = (j + 0.5) / rows
            w = r * (1 - (2 * t - 1) ** 4 * 0.40)
            f.plate(start + ax * long * t, x if j % 2 else W.unit(x + z), ax, (w * 1.35, w * 1.35, long / rows * 0.94), "joint", root and j == 0)
            for i in range(4):
                v = ring(ax, x, z, (i + 0.5 * (j % 2)) * TAU / 4)
                e = W.unit(v + ax * 0.55)
                f.plate(start + ax * long * t + v * w * 0.95 + e * 2.2, square(ax, e), e, (0.8, 0.8, 5.2), "spine")
        return start + ax * long

    def flower(end, ax, turn):
        x, z = frame(ax)
        for i in range(6):
            e = W.unit(ring(ax, x, z, i * TAU / 6 + turn) + ax * 0.8)
            f.plate(end + e * 3.0, square(ax, e), e, (3.4, 0.9, 5.4), "petal")
        f.plate(end + ax * 1.6, x, ax, (2.0, 2.0, 2.6), "eye")

    def grow(start, ax, level, turn):
        end = joint(start, ax, (15.0, 11.5)[level], (3.2, 2.7)[level])
        if level == 1:
            return flower(end, ax, turn)
        x, z = frame(ax)
        for i in range(3):                                  # three more from the round end of each
            v = ring(ax, x, z, turn + i * TAU / 3)
            go = W.unit(ax * 0.55 + v * 0.95 + UP * 0.25)
            grow(end + go * 2.6, go, level + 1, turn + 0.9)

    for k, (a, lean, tall) in enumerate(((0.3, 0.30, 34.0), (2.4, 0.75, 16.0), (4.5, 0.55, 24.0))):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        ax = W.unit(UP + o * lean)
        top = joint(o * 10.6 - UP * 7.0, ax, tall, 4.0, True)
        for v in (o * 1.0, side * 0.9 - o * 0.35, -side * 0.9 - o * 0.35):          # a crown of three arms on each trunk
            go = W.unit(v + UP * 0.75)
            grow(top + go * 2.8, go, 0, 0.7 + k)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Hydrangea": (hydrangea, "domes of flat four-petalled florets over broad paired leaves",
        "Domes of small flat florets, every one touching the next, over leaves as wide as a wing. It tells you what the ground is made of. Each element is its own plant."),
    "Artichoke": (artichoke, "great buds of thick overlapping scales over long torn silver leaves",
        "Scales laid like roof tiles round something it does not wish to discuss. Leave one long enough and it lets out a brush of blue fire. Each element is its own plant."),
    "Bromeliad": (bromeliad, "an urn of arching straps with a flat spike of folded boats standing in it",
        "An urn of stiff straps that keeps its own pond, and a spike of folded boats standing in the middle. It needs no ground at all. Each element is its own plant."),
    "Hops": (hops, "two bines wound round each other, hung with papery cones",
        "Two bines wound round each other and round nothing, hung with papery cones. They always turn the same way. Each element is its own plant."),
    "Cholla": (cholla, "a cactus of fat forking joints in a coat of spines, flowers at the tips",
        "Fat joints that fork and fork again, all in one soft bright coat. It is not soft. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
