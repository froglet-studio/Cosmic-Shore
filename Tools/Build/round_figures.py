#!/usr/bin/env python3
"""Four plants that carry something round and full: a lotus pod, pine cones, pussy willow and bubble coral (FigureFlora).

    python3 Tools/Build/round_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All four stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y
is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bold_figures import square
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from pod_figures import lathe
from showy_figures import ring
from wild_figures import ROOM, UP, walk
import world as W


def lotus_pod():
    """Lotus in autumn: tall bare stems, and on each a shower head of a pod, flat on top, with a fat seed looking out of every hole."""
    f = Figure()
    for k, (turn, tall, S, nod) in enumerate(((0.4, 13, 1.15, 0.35), (2.6, 9, 0.95, 1.05), (4.6, 5, 0.85, 0.75))):
        o = polar(1, turn)
        stem = walk(o * 13.0 - UP * 13.0, lambda t, o=o, nod=nod: UP * (1 - 0.35 * nod * t ** 3) + o * (0.10 + nod * t ** 3), tall, 5.8)
        stalk(f, stem, lambda t: 2.8 - 0.6 * t, "stem")
        p, g = tip(stem)
        x, z = frame(g)
        lathe(f, p, g, [(0, 2.0 * S), (5 * S, 5.4 * S), (11 * S, 10.0 * S), (17 * S, 14.6 * S), (20.6 * S, 15.6 * S)], 12, "pod", 1.4)
        top = p + g * 20.0 * S
        f.plate(top, x, g, (5.6 * S, 5.6 * S, 1.6), "face")
        for r, n, w in ((6.8, 7, 5.6), (12.0, 12, 6.0)):      # the flat top, and the seeds standing in it
            for i in range(n):
                b = ring(g, x, z, (i + 0.5 * (r > 7)) * TAU / n)
                f.plate(top + b * r * S, W.unit(W.np.cross(g, b)), g, (w * 0.9 * S, 5.0 * S, 1.4), "face")
        for r, n in ((0.0, 1), (6.4, 6), (11.2, 11)):
            for i in range(n):
                b = ring(g, x, z, (i + 0.25) * TAU / n)
                f.plate(top + b * r * S + g * 2.2 * S, b, g, (3.0 * S, 3.0 * S, 3.6 * S), "seed")
        for i in range(12):                                 # the withered beard under it
            b = ring(g, x, z, i * TAU / 12)
            d = W.unit(b * 0.8 - g * 0.9)
            f.plate(p + g * 1.0 + d * 4.8 * S, square(g, d), d, (1.1, 1.0, 7.0 * S), "beard")
    return f.finish(12.0, heart=ROOM)


def pine_cone():
    """Pine cones: a bent bough with needles in bundles, and two great open cones hanging from it, every scale with a thick lip."""
    f = Figure()
    side = polar(1, 0.5)
    wob = polar(1, 0.5 + math.pi / 2)
    lean = lambda t: 2.0 * max(0.0, (t - 0.25) / 0.75) ** 1.2
    bough = walk(side * -11.0 + wob * 8.0 - UP * 13.0, lambda t: UP * math.cos(lean(t)) + side * (0.10 + math.sin(lean(t))) + wob * 0.12 * math.sin(8 * t), 22, 5.8)
    stalk(f, bough, lambda t: 5.6 - 2.8 * t, "bough")

    def cone(p, d, S):
        """`d` the way it hangs. Scales in a spiral, open like a pagoda."""
        x, z = frame(d)
        rows = 7
        for r in range(rows):
            y = (r + 0.5) / rows
            R = S * (6.0 + 14.5 * math.sin(math.pi * (0.20 + 0.74 * y)))
            c = p + d * S * 46.0 * y
            f.plate(c, x, d, (5.0 * S, 5.0 * S, S * 46.0 / rows * 0.96), "core", False)
            for i in range(7):
                b = ring(d, x, z, (i + 0.5 * (r % 2)) * TAU / 7)
                g = W.unit(b + d * (0.75 - 0.75 * y))           # open: the top ones hang, the last ones stand straight out
                h = W.unit(b - d * 0.35)                        # and every tip turns back up
                k = c + g * R * 0.72
                f.plate(c + g * R * 0.42, W.unit(d - g * float(W.np.dot(d, g))), g, (R * 0.40, 1.4, R * 0.62), "scale")
                f.plate(k + h * R * 0.12, W.unit(d - h * float(W.np.dot(d, h))), h, (R * 0.62, 2.8 * S, R * 0.34), "lip")

    for j, S, tilt in ((11, 0.80, 0.35), (18, 1.05, -0.10)):
        d = W.unit(-UP + wob * tilt)
        cord = walk(bough[j][0] - UP * 2.2, lambda t, d=d: d, 1, 5.0)
        stalk(f, cord, lambda t: 2.6, "bough", False)
        cone(tip(cord)[0], d, S)

    def tuft(p, d, S):
        x, z = frame(d)
        for i in range(9):
            b = ring(d, x, z, i * TAU / 9)
            for q, (c, g, L, t) in enumerate(walk(p, lambda t, b=b: d + b * (0.55 if i % 3 else 0.2) - UP * 0.25 * t, 4, 6.0 * S)):
                f.plate(c, square(b, g), g, (1.3, 1.0, L * 0.96), "needle")

    for j, a, S in ((5, 2.4, 0.9), (8, 5.2, 1.0), (11, 1.2, 1.0), (14, 3.9, 1.05), (17, 1.6, 1.0), (20, 4.4, 0.9)):
        c, g = bough[j][0], bough[j][1]
        x, z = frame(g)
        b = ring(g, x, z, a)
        b = W.unit(b + UP * 0.9)
        twig = walk(c + b * 1.8, lambda t, b=b, g=g: b + g * 0.4, 2, 5.0)
        stalk(f, twig, lambda t: 2.0, "bough", False)
        tuft(*tip(twig), S)
    tuft(*tip(bough), 1.1)
    return f.finish(12.0, heart=ROOM)


def pussy_willow():
    """Pussy willow in late winter: long bare wands, and up each one fat silver paws, every one still wearing half its brown cap."""
    f = Figure()
    for k, (turn, tall, lean, r) in enumerate(((0.3, 17, 0.10, 12.6), (1.7, 13, 0.30, 13.0), (3.0, 15, 0.20, 12.6), (4.3, 11, 0.42, 13.0), (5.4, 14, 0.26, 13.4))):
        o = polar(1, turn)
        wand = walk(o * r - UP * 13.0, lambda t, o=o, lean=lean: UP + o * lean * (0.4 + 0.9 * t), tall, 5.8)
        stalk(f, wand, lambda t: 2.9 - 1.5 * t, "wand")
        for j in range(3, tall, 3):
            c, g = wand[j][0], wand[j][1]
            x, z = frame(g)
            b = ring(g, x, z, (j // 3) * 2.39996 + k)
            d = W.unit(g + b * 0.62)
            S = 1.0 - 0.25 * j / tall
            e = c + b * 1.6
            f.plate(e + d * 1.8 * S + b * 1.4, b, d, (4.6 * S, 1.4, 6.4 * S), "cap")          # half a cap, on the outside
            lathe(f, e, d, [(0.6 * S, 2.6 * S), (7.0 * S, 4.6 * S), (14.0 * S, 4.2 * S), (20.0 * S, 1.6 * S)], 6, "paw")
        p, g = tip(wand)
        lathe(f, p, g, [(0, 1.8), (5.6, 3.9), (11.6, 3.6), (17.0, 1.2)], 6, "paw")
    return f.finish(12.0, heart=ROOM)


def bubble_coral():
    """Bubble coral: sharp stone blades below, and above them balloons, dozens, jostling, no two the same size."""
    f = Figure()

    def bubble(p, d, R):
        """A balloon on a short neck, a little longer than it is wide."""
        lathe(f, p, d, [(0, 0.9), (0.45 * R, 0.80 * R), (1.25 * R, 1.02 * R), (1.95 * R, 0.72 * R), (2.28 * R, 0.16 * R)], 6, "bubble", 1.0)

    seen = []
    for k in range(6):                                      # six blades of stone, fanned round the middle
        a = 0.3 + k * TAU / 6
        o = polar(1, a)
        tall = (7, 5, 6, 4, 7, 5)[k]
        rib = walk(o * 13.0 - UP * 13.0, lambda t, o=o: UP + o * (0.35 + 0.5 * t), tall, 5.8)
        v = polar(1, a + math.pi / 2)
        for j, (c, g, L, t) in enumerate(rib):
            f.plate(c, v, g, (6.4 + 3.4 * t, 2.2, L * 0.96), "stone", j == 0)
        for j, (c, g, L, t) in enumerate(rib):
            if j < 1:
                continue
            out = W.unit(W.np.cross(v, g))
            out = out if float(W.np.dot(out, o)) > 0 else -out
            for m, w in ((-1, 0.9), (1, 0.9), (0, 1.0)):
                R = (5.2, 7.0, 6.0, 8.0, 5.6)[(j * 3 + m + k) % 5] * (0.80 + 0.35 * t)
                d = W.unit(v * m * 1.0 + out * (0.55 if m else 1.0) + g * (0.45 + 0.5 * t))
                p = c + d * 2.6
                mid = p + d * 1.15 * R
                while R > 4.4 and any(float(W.np.linalg.norm(mid - q)) < 0.86 * (R + s) for q, s in seen):
                    R *= 0.88
                    mid = p + d * 1.15 * R
                if R > 4.4 and float(W.np.linalg.norm(mid)) > 11.0 + R:
                    seen.append((mid, R))
                    bubble(p, d, R)
        p, g = tip(rib)
        R = 8.6 - 0.5 * (k % 3)
        seen.append((p + g * 1.15 * R, R))
        bubble(p, g, R)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "LotusPod": (lotus_pod, "tall stems with flat-topped pods, a seed looking out of every hole",
        "Something is looking at you out of every hole. It is a seed. Each element is its own plant."),
    "PineCone": (pine_cone, "a bent bough with bundled needles and two great open cones",
        "It opens when the weather is good. It has opened. Each element is its own plant."),
    "PussyWillow": (pussy_willow, "bare wands with fat silver paws all the way up",
        "Every paw is asleep. Fly quietly. Each element is its own plant."),
    "BubbleCoral": (bubble_coral, "stone blades crowded with balloons of every size",
        "Nobody has popped one yet, and everybody has thought about it. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
