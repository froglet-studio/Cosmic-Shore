#!/usr/bin/env python3
"""Plants of the garden and the hedge (FigureFlora).

    python3 Tools/Build/garden_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Pumpkin creeps over open ground, Cyclamen stands under trees, Dahlia and Teasel stand on open ground, Fuchsia arches over a bank.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from bold_figures import square
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from wild_figures import ROOM, UP, strap, walk
import world as W


def stalk(f, path, width, part="stem", root=True):
    """A round stem along a walk; `width` is a function of how far along it is."""
    for j, (c, g, L, t) in enumerate(path):
        o = square(polar(1, 0.3) if abs(g[1]) > 0.5 else UP, g)
        f.plate(c, o, g, (width(t), width(t), L * 0.94), part, root and j == 0)


def frame(ax):
    """Two directions square to an axis and to each other."""
    x = square(polar(1, 0.7) if abs(ax[1]) > 0.5 else UP, ax)
    return x, W.unit(np.cross(ax, x))


def pumpkin():
    """A pumpkin vine: ribbed globes sitting on the ground, a creeping stem with curled threads, and wide leaves held up like parasols."""
    f = Figure()

    def globe(at, r, turn, ribs=10, rows=7):
        for i in range(ribs):
            a = turn + i * TAU / ribs
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            for j in range(rows):
                p = math.pi * (j + 0.5) / rows
                rr, h = r * (0.10 + 0.90 * math.sin(p) ** 0.7), -r * 0.66 * math.cos(p) * (1 - 0.25 * abs(math.cos(p)) ** 3)          # flat, and dimpled at both ends
                along = W.unit(o * math.cos(p) + UP * 0.72 * math.sin(p))
                nrm = W.unit(np.cross(side, along))
                nrm = nrm if float(np.dot(nrm, o * math.sin(p) - UP * math.cos(p))) > 0 else -nrm
                f.plate(at + o * rr + UP * h, nrm, along, (max(1.5, rr * TAU / ribs * 0.60), r * 0.30, r * math.pi / rows * 0.86), "rind")          # a thick bar, and a groove before the next
        neck = walk(at + UP * r * 0.56, lambda t: UP * (1.2 - 0.9 * t) + polar(1, turn) * 1.2 * t, 4, r * 0.16)
        stalk(f, neck, lambda t: r * (0.26 - 0.08 * t), "neck", False)
        return tip(neck)[0]

    globe(polar(32.0, 0.5) + UP * 7.0, 20.0, 0.2, 11, 8)
    globe(polar(26.0, 3.5), 11.0, 1.1, 9, 6)
    for b, end in ((0.5, 13.0), (3.5, 17.0)):               # a runner to each globe
        stalk(f, walk(polar(9.6, b) - UP * 3.0, lambda t, b=b: polar(1, b) + UP * 0.3, 2, (end - 9.6) / 2), lambda t: 2.4)
    for k, a0 in enumerate((1.75, 2.75, 4.9)):              # the vine, three arms over the ground
        arm = walk(polar(10.0, a0) - UP * 6.4, lambda t, a0=a0, k=k: polar(1, a0 + 1.0 * math.sin(4.0 * t + k)) + UP * 0.10 * math.cos(9.0 * t), 10, 6.0)
        stalk(f, arm, lambda t: 2.4 - 1.0 * t)
        for j in (3, 7):                                 # leaves on their stalks
            c, g, L, t = arm[j]
            side = W.unit(np.cross(UP, g)) * (1 if (j + k) % 2 else -1)
            up = walk(c, lambda t, side=side: UP + side * (0.15 + 0.35 * t), 4, 5.2 + 1.0 * ((j + k) % 3))
            stalk(f, up, lambda t: 1.6, "leafstalk", False)
            top, _ = tip(up)
            face = W.unit(UP + side * 0.35)
            x, z = frame(face)
            size = 16.0 - 0.7 * j
            f.plate(top + face * 0.8, face, x, (size * 0.52, 1.0, size * 0.52), "leaf")
            for i in range(5):                              # five lobes round the stalk
                b = i * TAU / 5
                v = x * math.cos(b) + z * math.sin(b)
                v = W.unit(v - face * 0.16)
                f.plate(top + face * 0.6 + v * size * 0.56, square(face, v), v, (size * 0.60, 0.9, size * 0.50), "leaf")
                e = W.unit(v - face * 0.25)
                f.plate(top + v * size * 0.98, square(face, e), e, (size * 0.34, 0.8, size * 0.32), "leaf")
        c, g = tip(arm)
        curl = walk(c, lambda t, g=g: g * math.cos(9.0 * t) + UP * (0.2 + abs(math.sin(9.0 * t))) + np.cross(UP, g) * math.sin(9.0 * t), 9, 2.4)
        stalk(f, curl, lambda t: 1.0, "thread", False)
    return f.finish(12.0, heart=ROOM)


def fuchsia():
    """A fuchsia: arching stems that bend over with the weight of their flowers, each flower four lifted wings over a rolled skirt and long threads below."""
    f = Figure()

    def flower(at, big):
        f.plate(at - UP * 2.0 * big, polar(1, 0.4), -UP, (0.8, 0.8, 4.0 * big), "thread")
        f.plate(at - UP * 5.0 * big, polar(1, 0.4), -UP, (2.2 * big, 2.2 * big, 2.4 * big), "tube")
        f.plate(at - UP * 7.8 * big, polar(1, 0.4), -UP, (2.8 * big, 2.8 * big, 3.0 * big), "tube")
        neck = at - UP * 9.2 * big
        for i in range(4):                                  # four wings, out and then up
            a = 0.4 + i * TAU / 4
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            strap(f, walk(neck + o * 1.6 * big, lambda t, o=o: o * (1.0 - 0.2 * t) + UP * (-0.35 + 1.5 * t), 4, 2.6 * big), side, lambda t: big * 4.2 * math.sin(math.pi * (0.28 + 0.62 * t)), thick=0.8, part="wing", fill=0.94)
        for i in range(8):                                  # the skirt
            a = i * TAU / 8
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            for r, h, s, lean in ((2.5, 2.4, 2.4, 0.42), (3.4, 5.4, 3.0, 0.16)):
                e = W.unit(-UP + o * lean)
                f.plate(neck + o * r * big - UP * h * big, square(o, e), e, (s * big, 0.9, 3.2 * big), "skirt")
        for i in range(5):                                  # threads
            o = polar(1, i * TAU / 5)
            long = (13.0 + 2.0 * (i % 2) + (5.0 if i == 0 else 0.0)) * big
            e = W.unit(-UP + o * 0.10)
            f.plate(neck + o * 0.9 * big + e * (5.0 * big + long / 2 - 3.0), o, e, (0.7, 0.7, long), "thread")
            f.plate(neck + o * 0.9 * big + e * (5.0 * big + long - 2.4), o, e, (1.4, 1.4, 1.8), "bead")

    for k in range(5):
        a = k * TAU / 5 + 0.25
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        n, seg = 11, 7.4 + 0.8 * math.sin(2.4 * k)
        arch = walk(o * 10.0 - UP * 7.0, lambda t, o=o: UP * (1.9 - 2.4 * t) + o * (0.30 + 0.8 * t), n, seg)
        stalk(f, arch, lambda t: 2.6 - 1.4 * t)
        for j, (c, g, L, t) in enumerate(arch[1:9:2], 2):      # leaves in pairs
            for m in (-1, 1):
                e = W.unit(side * m + g * 0.5 + UP * 0.15)
                strap(f, walk(c + side * m * 1.0, lambda t, e=e: e - UP * 0.5 * t, 3, 3.8), W.unit(np.cross(UP, e)), lambda t: 5.2 * math.sin(math.pi * (0.30 + 0.60 * t)), thick=0.7, part="leaf", fill=0.94)
        for j, big in ((6, 2.0), (10, 1.6)):
            flower(arch[j][0] - UP * 0.8, big)
    return f.finish(12.0, heart=ROOM)


def cyclamen():
    """Cyclamen: petals swept straight back like ears in the wind over a nodding mouth, on bare bent stems above a mat of marbled hearts."""
    f = Figure()
    for k in range(8):
        a = k * W.GOLDEN
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        tall = 45.0 + 13.0 * math.sin(1.7 * k + 0.6)
        stem = walk(o * (9.6 + 0.8 * (k % 3)) - UP * 6.0, lambda t, o=o: UP * (1.0 - 1.7 * max(0.0, t - 0.72) / 0.28) + o * (0.16 + 0.9 * max(0.0, t - 0.72) / 0.28), 10, tall / 10)
        stalk(f, stem, lambda t: 1.7 - 0.4 * t)
        at, _ = tip(stem)
        face = W.unit(-UP + o * 0.5)                        # the mouth looks down and out
        x, z = frame(face)
        for i in range(6):
            b = i * TAU / 6
            v = x * math.cos(b) + z * math.sin(b)
            f.plate(at + v * 1.7 + face * 0.4, v, face, (1.7, 0.9, 2.4), "mouth")
        for i in range(5):                                  # five petals, out of the mouth and straight back up
            b = i * TAU / 5 + 0.3
            v = x * math.cos(b) + z * math.sin(b)
            s = W.unit(np.cross(face, v))
            strap(f, walk(at + face * 1.5 + v * 2.2, lambda t, v=v, face=face, s=s: v * (1.1 - 1.0 * t) - face * (0.1 + 1.9 * t) + s * 0.45 * t, 5, 2.5), s, lambda t: 3.7 * math.sin(math.pi * (0.24 + 0.66 * t)), thick=0.9, part="petal", fill=0.95)
    for k in range(13):                                     # hearts
        a = k * W.GOLDEN + 0.9
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        out = 9.0 + 17.0 * (((k * 5) % 13) / 13)
        up = walk(o * 9.4 - UP * 7.0, lambda t, o=o, out=out: o * out / 13 + UP * (0.55 - 0.45 * t), 3, (out + 3) / 4)
        stalk(f, up, lambda t: 1.4, "leafstalk")
        at, _ = tip(up)
        face = W.unit(UP + o * 0.25)
        e = W.unit(o - face * float(np.dot(o, face)))
        s = W.unit(np.cross(face, e))
        big = 5.8 + 1.4 * ((k * 3) % 4) / 3
        for m in (-1, 1):                                   # two round shoulders, two cheeks and a point
            f.plate(at + s * m * big * 0.52 - e * big * 0.26, face, e, (big * 0.94, 1.0, big * 0.80), "leaf")
            f.plate(at + s * m * big * 0.40 + e * big * 0.52, face, W.unit(e - s * m * 0.35), (big * 0.74, 1.0, big * 0.70), "mark")
        f.plate(at + e * big * 1.10, face, e, (big * 0.56, 1.0, big * 0.52), "leaf")
    return f.finish(12.0, heart=ROOM)


def dahlia():
    """Dahlias: great globes of rolled petals laid in spirals, each petal a little shorter than the last, on hollow stems with toothed leaves."""
    f = Figure()
    for k, (a, tall, r) in enumerate(((0.3, 47.0, 14.0), (2.5, 34.0, 11.0), (4.4, 24.0, 8.4))):
        o = polar(1, a)
        stem = walk(o * 10.2 - UP * 7.0, lambda t, o=o: UP + o * (0.55 - 0.35 * t), 7, tall / 7)
        stalk(f, stem, lambda t: 3.0 - 0.5 * t)
        top, _ = tip(stem)
        ax = W.unit(UP + o * 0.75)                          # the face looks up and out
        x, z = frame(ax)
        mid = top + ax * r * 0.42
        n = int(58 + 3 * r)
        for i in range(n):
            c = 1 - 1.62 * (i + 0.5) / n                    # 1 at the middle of the face, down past the waist
            s = math.sqrt(max(0.0, 1 - c * c))
            b = i * W.GOLDEN
            v = W.unit(x * s * math.cos(b) + z * s * math.sin(b) + ax * c)
            t = i / n
            long = r * (0.26 + 0.34 * t ** 0.7)
            wide = r * (0.12 + 0.20 * t ** 0.7)
            e = W.unit(v - ax * 0.35 * t)
            q = square(ax if abs(float(np.dot(ax, e))) < 0.95 else x, e)
            f.plate(mid + v * r * 0.52 + e * long * 0.42, q, e, (wide, wide * 0.42, long), "petal")
            if t > 0.30:                                    # a pointed end on each of the outer ones
                f.plate(mid + v * r * 0.52 + e * long * 1.10, q, W.unit(e + ax * 0.25), (wide * 0.55, wide * 0.34, long * 0.42), "petal")
        for i in range(6):                                  # the cup behind
            b = i * TAU / 6
            v = x * math.cos(b) + z * math.sin(b)
            f.plate(top + v * r * 0.20 - ax * 0.4, W.unit(v - ax), W.unit(v + ax * 0.6), (r * 0.20, 0.9, r * 0.34), "cup")
        for j in (1, 3) if k < 2 else (1,):                 # leaves in pairs, each a midrib of three leaflets
            c, g, L, t = stem[j]
            for m in (-1, 1):
                out = W.unit(polar(1, a + math.pi / 2 + 0.9 * j) * m)
                rib = walk(c + out * 1.4, lambda t, out=out: out + UP * (0.55 - 1.1 * t), 4, 4.2)
                stalk(f, rib, lambda t: 1.3, "leafstalk", False)
                for q, (cc, gg, LL, tt) in enumerate(rib[1:]):
                    lat = W.unit(np.cross(UP, gg))
                    for h in (-1, 1):
                        e = W.unit(lat * h + gg * 0.9)
                        f.plate(cc + e * 2.9, square(UP, e), e, (3.2, 0.8, 5.0), "leaf")
                end, g2 = tip(rib)
                f.plate(end + g2 * 2.8, square(UP, g2), g2, (4.0, 0.8, 5.8), "leaf")
    return f.finish(12.0, heart=ROOM)


def teasel():
    """Teasels: egg-shaped combs of spikes on prickled poles, each held in a cage of long bracts that curve up past it, over cups made by paired leaves."""
    f = Figure()
    for k, (a, tall, r) in enumerate(((0.2, 62.0, 6.6), (1.7, 44.0, 5.6), (3.1, 54.0, 6.2), (4.7, 36.0, 5.0))):
        o = polar(1, a)
        stem = walk(o * 10.4 - UP * 7.0, lambda t, o=o: UP + o * (0.22 - 0.12 * t), 9, tall / 9)
        stalk(f, stem, lambda t: 2.6 - 0.7 * t)
        for j, (c, g, L, t) in enumerate(stem[1:], 1):      # prickles
            for m in range(3):
                v = polar(1, a + 1.1 * j + m * TAU / 3)
                e = W.unit(v - UP * 0.35)
                f.plate(c + e * 2.0, square(UP, e), e, (0.7, 0.7, 2.2), "spine")
        for j in (2, 5):                                    # paired leaves that meet round the stem and hold water
            c, g, L, t = stem[j]
            for m in (-1, 1):
                out = polar(1, a + 0.8 + 1.2 * j) * m
                strap(f, walk(c + out * 1.2, lambda t, out=out: out + UP * (0.95 - 1.5 * t), 5, 3.8 - 0.3 * j), W.unit(np.cross(UP, out)), lambda t: 4.6 * (1 - 0.80 * t), thick=0.8, part="leaf", fill=0.95)
        top, ax = tip(stem)
        x, z = frame(ax)
        rows, long = 9, r * 3.0
        for j in range(rows):                               # the comb
            t = (j + 0.5) / rows
            w = r * math.sin(math.pi * (0.13 + 0.74 * t)) ** 0.8
            f.plate(top + ax * long * t, x, ax, (w * 1.25, w * 1.25, long / rows * 0.9), "core")
            n = max(5, int(1.35 * w) + 3)
            for i in range(n):
                b = (i + 0.5 * (j % 2)) * TAU / n
                v = x * math.cos(b) + z * math.sin(b)
                e = W.unit(v + ax * (0.35 + 0.9 * t))
                f.plate(top + ax * long * t + v * w * 0.78 + e * 1.8, square(ax, e), e, (0.9, 0.9, 3.6), "spike")
        for i in range(8):                                  # the cage
            b = i * TAU / 8
            v = x * math.cos(b) + z * math.sin(b)
            high = long * (1.45 if i % 2 == 0 else 1.05)
            strap(f, walk(top + v * 1.6, lambda t, v=v, ax=ax: v * (1.5 - 2.0 * t) + ax * (0.05 + 1.5 * t), 7, high / 7), W.unit(np.cross(ax, v)), lambda t: 1.5 * (1 - 0.6 * t), thick=0.8, part="bract", fill=0.95)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Pumpkin": (pumpkin, "ribbed globes on a creeping vine under parasol leaves",
        "Ribbed globes sitting on the ground, a vine that goes everywhere, and wide leaves held up like parasols. It was the size of a fist last week. Each element is its own plant."),
    "Fuchsia": (fuchsia, "arching stems hung with winged, skirted flowers",
        "Arching stems bent over with the weight of their flowers: four lifted wings, a rolled skirt, and long threads hanging out below. Each element is its own plant."),
    "Cyclamen": (cyclamen, "nodding flowers with petals swept straight back, over marbled hearts",
        "The face looks at the ground and the petals fly straight back, as if it were falling very fast. It is not. Each element is its own plant."),
    "Dahlia": (dahlia, "great globes of rolled petals on hollow stems",
        "A globe of rolled petals laid in spirals, every one a little shorter than the last. Somebody counted once, and then sat down. Each element is its own plant."),
    "Teasel": (teasel, "egg-shaped combs of spikes in a cage of long bracts",
        "An egg of spikes on a prickled pole, in a cage of its own long bracts, over leaves that hold the rain. Finches manage. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
