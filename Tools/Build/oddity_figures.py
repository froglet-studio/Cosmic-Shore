#!/usr/bin/env python3
"""Four plants with one odd idea each: a houseleek with its chicks, a moonwort, a Hydnora and a parachute flower (FigureFlora).

    python3 Tools/Build/oddity_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All four stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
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
from wild_figures import ROOM, UP, walk
import world as W


def houseleek():
    """A houseleek: a tight rosette of thick pointed leaves round the crystal, and small copies of itself out on runners."""
    f = Figure()

    def leaf(base, d, n, length, wide, part, first=False):
        """One fat leaf: widest past the middle, then a sharp dark tip."""
        for s, w, L in ((0.17, 0.72, 0.30), (0.49, 1.0, 0.30), (0.78, 0.66, 0.24), (0.96, 0.26, 0.10)):
            f.plate(base + d * length * s, n, d, (wide * w, 2.4 if length > 14 else 1.6, length * L), part, first and s < 0.2)

    for y, r, lift, length, wide, turn, count in ((-7.0, 11.0, 0.10, 25.0, 9.6, 0.0, 9), (-1.0, 11.4, 0.52, 21.0, 8.2, 0.5, 9), (6.0, 11.0, 1.02, 17.0, 6.6, 0.0, 9)):
        for k in range(count):
            a = (k + turn) * TAU / count
            o = polar(1, a)
            d = o * math.cos(lift) + UP * math.sin(lift)
            leaf(o * r + UP * y, d, W.unit(UP * math.cos(lift) - o * math.sin(lift)), length, wide, "leaf", y < -5)
    for k in range(3):                                      # the chicks, out past the leaves on arching runners
        a = (0.5 + 3 * k) * TAU / 9
        o = polar(1, a)
        runner = walk(o * 10.5 - UP * 12.0, lambda t, o=o: o + UP * (0.42 - 0.80 * t), 9, 5.2)
        stalk(f, runner, lambda t: 2.6, "runner")
        e, _ = tip(runner)
        c = e + o * 1.5 + UP * 2.0
        f.plate(c, o, UP, (4.0, 4.0, 4.0), "runner")
        for y, r, lift, length, wide, turn, count in ((0.0, 3.6, 0.15, 11.5, 5.0, 0.0, 7), (3.2, 3.4, 0.75, 9.5, 3.9, 0.5, 7), (5.4, 1.4, 1.35, 7.0, 2.2, 0.0, 3)):
            for j in range(count):
                v = polar(1, a + (j + turn) * TAU / count)
                d = v * math.cos(lift) + UP * math.sin(lift)
                leaf(c + v * r + UP * y, d, W.unit(UP * math.cos(lift) - v * math.sin(lift)), length, wide, "leaf")
    return f.finish(12.0, heart=ROOM)


def moonwort():
    """A moonwort: one stem that forks into a ladder of half-moon fans and a spike of round berries on branches."""
    f = Figure()
    for k in range(3):
        a = 0.2 + k * TAU / 3
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        stem = walk(o * 10.5 - UP * 14.0, lambda t, o=o: UP + o * (0.55 - 0.4 * t), 5, 6.0)
        stalk(f, stem, lambda t: 3.6 - 0.6 * t, "stem")
        e, _ = tip(stem)
        frond = walk(e + o * 1.4, lambda t, o=o: UP * (0.75 + 0.2 * t) + o * 0.80, 10, 6.4)          # the barren half: fans in pairs
        stalk(f, frond, lambda t: 2.4 - t, "stem", False)

        def fan(root, d, n, R):
            u = W.unit(W.np.cross(n, d))
            for i in range(5):
                q = (i - 2) * 0.50
                v = W.unit(d * math.cos(q) + u * math.sin(q))
                f.plate(root + v * R * 0.40, n, v, (R * 0.17, 1.1, R * 0.40), "fan")
                f.plate(root + v * R * 0.82, n, v, (R * 0.37, 1.1, R * 0.36), "fan")

        for j in range(1, 10, 2):
            c, g, L, t = frond[j]
            n = W.unit(W.np.cross(side, g))
            for m in (-1, 1):
                d = W.unit(side * m + g * 0.30)
                fan(c + d * 2.0, d, n, 11.8 - 4.0 * t)
        p, g = tip(frond)
        fan(p, g, W.unit(W.np.cross(side, g)), 9.0)
        spike = walk(e - o * 1.4, lambda t, o=o: UP - o * 0.12, 11, 5.2)          # the fertile half: a bunch of berries
        stalk(f, spike, lambda t: 2.2 - t, "spike", False)
        for j in range(4, 11):
            c, g, L, t = spike[j]
            for m in (-1, 1):
                d = W.unit(side * m + UP * 0.75 + o * (0.35 if j % 2 else -0.35))
                reach = 3 if j < 7 else 2 if j < 10 else 1
                f.plate(c + d * (1.2 + 2.0 * reach), square(o, d), d, (1.0, 1.0, 4.0 * reach), "spike")
                for i in range(reach):
                    b = c + d * (4.6 + 4.0 * i) + UP * 2.6
                    f.plate(b, W.unit(o + side), W.unit(UP + side * 0.6), (3.0, 3.0, 3.0), "berry")
    return f.finish(12.0, heart=ROOM)


def hydnora():
    """A Hydnora: a flower with no leaves that comes straight out of the ground, three thick lobes joined at the top like a cage, with bristles in the gaps."""
    f = Figure()

    def flower(at, s, open_, first):
        """The tube, then three lobes bowed out and joined again over the middle."""
        for k in range(9):
            o = polar(1, k * TAU / 9)
            for j in range(3):
                r = (8.0, 10.0, 12.0)[j]
                f.plate(at + (o * r + UP * (-33.0 + 7.6 * j)) * s, o, UP, (r * 0.62 * s, 2.6 * s, 7.0 * s), "tube", first and j == 2)
        for k in range(3):
            a = k * TAU / 3 + TAU / 18 * 2
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            pts = [o * r + UP * y for r, y in ((12.6, -13.0), (16.6, -5.0), (19.4, 4.0), (19.6, 13.0), (16.8, 22.0), (11.6, 29.6), (5.0, 34.6))]
            if not open_:
                pts = [o * r + UP * y for r, y in ((12.0, -13.0), (12.6, -5.0), (12.0, 3.0), (10.4, 10.0), (7.6, 16.0), (3.8, 20.0))]
            for j in range(len(pts) - 1):
                p, q = pts[j], pts[j + 1]
                g = W.unit(q - p)
                L = float(W.np.linalg.norm(q - p))
                n = W.unit(W.np.cross(side, g))
                n = n if float(W.np.dot(n, o + UP * 0.3)) > 0 else -n
                m = (p + q) / 2
                w = (15.0, 15.5, 14.0, 11.5, 8.6, 5.0)[j] if open_ else (18.0, 17.6, 15.6, 12.0, 6.0)[j]
                f.plate(at + m * s, n, g, (w * 0.46 * s, 3.0 * s, L * 0.92 * s), "lobe")
                for b in (-1, 1):                           # the lobe's two sides, bent back a little
                    e = W.unit(side * b - n * 0.45)
                    f.plate(at + (m + e * w * 0.38 + side * b * 0.4) * s, W.unit(n + side * b * 0.45), g, (w * 0.28 * s, 2.4 * s, L * 0.88 * s), "lobe")
                    if open_ and 0 < j < 5:                 # bristles that reach across the gap
                        for i in (-1, 1):
                            h = W.unit(side * b * 1.0 - n * 0.35 + g * 0.15)
                            f.plate(at + (m + e * (w * 0.52 + 3.0) + g * i * L * 0.24) * s, g, h, (0.9 * s, 0.9 * s, 4.6 * s), "bristle")
                if j % 2 == 1 and s == 1.0:                 # warts down the back
                    f.plate(at + m + n * 3.0, side, W.unit(g + side), (2.6, 2.6, 2.2), "wart")

    flower(UP * 0.0, 1.0, True, True)
    for k, (size, reach) in enumerate(((0.62, 7), (0.44, 6))):          # the root it lives on, with two buds still shut
        a = 1.4 + k * 2.5
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        root = walk(o * 9.0 - UP * 34.0, lambda t, o=o, side=side: o + side * 0.45 * math.sin(4.5 * t) + UP * 0.06, reach, 6.4)
        for j, (c, g, L, t) in enumerate(root):
            f.plate(c, square(UP, g), g, (4.6 - t, 4.6 - t, L * 0.92), "root")
            if j % 2:
                f.plate(c + UP * 3.4, side, UP, (1.8, 1.8, 1.8), "wart")
        e, _ = tip(root)
        flower(e + o * 6.0 * size + UP * 36.0 * size, size, False, False)
    return f.finish(12.0, heart=ROOM)


def parachute():
    """A parachute flower: a swollen vase round the crystal, a thin neck, a funnel, and over it an umbrella on five posts with a fringe round its rim; two smaller ones on the vine."""
    f = Figure()

    def flower(at, s, first):
        """Rings up the vase and neck, then posts, then the umbrella."""
        prof = ((8.0, -15.0), (12.4, -8.0), (13.2, 0.0), (11.0, 8.0), (6.6, 15.0), (4.6, 22.0), (4.6, 29.0), (6.8, 36.0), (11.6, 42.0))
        for j in range(len(prof) - 1):
            (r0, y0), (r1, y1) = prof[j], prof[j + 1]
            r, count = (r0 + r1) / 2, 10
            for k in range(count):
                o = polar(1, (k + 0.5) * TAU / count)
                g = W.unit(o * (r1 - r0) + UP * (y1 - y0))
                L = math.hypot(r1 - r0, y1 - y0)
                f.plate(at + (o * r + UP * (y0 + y1) / 2) * s, W.unit(W.np.cross(polar(1, (k + 0.5) * TAU / count + math.pi / 2), g)), g, (max(1.2, r * 0.56) * s, 1.5 * s, L * 0.92 * s), "vase", first and j == 2)
        for k in range(5):                                  # the posts, bowed out, then the ribs of the umbrella
            a = k * TAU / 5
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            pts = [o * r + UP * y for r, y in ((12.0, 43.0), (17.0, 49.0), (18.6, 56.0))]
            for p, q in zip(pts, pts[1:]):
                g = W.unit(q - p)
                f.plate(at + (p + q) / 2 * s, W.unit(W.np.cross(side, g)), g, (3.0 * s, 1.6 * s, float(W.np.linalg.norm(q - p)) * 0.92 * s), "post")
        dome = ((26.0, 57.0), (20.0, 63.0), (12.6, 66.6), (4.4, 68.0))
        for j in range(3):
            (r0, y0), (r1, y1) = dome[j], dome[j + 1]
            count = (15, 15, 10)[j]
            r = (r0 + r1) / 2
            for k in range(count):
                b = k * TAU / count
                o = polar(1, b)
                g = W.unit(o * (r1 - r0) + UP * (y1 - y0))
                f.plate(at + (o * r + UP * (y0 + y1) / 2) * s, W.unit(W.np.cross(polar(1, b + math.pi / 2), g)), g, (r * TAU / count * 0.86 * s, 1.5 * s, math.hypot(r1 - r0, y1 - y0) * 0.92 * s), "umbrella")
        f.plate(at + UP * 69.4 * s, polar(1, 0), UP, (7.0 * s, 7.0 * s, 1.8 * s), "umbrella")
        for k in range(15):                                 # the fringe
            o = polar(1, k * TAU / 15)
            d = W.unit(o * 0.55 - UP)
            f.plate(at + (o * 28.4 + UP * 53.0) * s, W.unit(o + UP * 0.55), d, (1.3 * s, 0.9 * s, 6.4 * s), "fringe")

    flower(UP * 0.0, 1.0, True)
    for k, (size, turn, n) in enumerate(((0.55, 0.9, 8), (0.42, 3.9, 7))):
        o, side = polar(1, turn), polar(1, turn + math.pi / 2)
        vine = walk(o * 6.0 - UP * 18.0, lambda t, o=o, side=side: o * (1.0 - 0.5 * t) + side * 0.5 * math.cos(5.0 * t) + UP * (-0.35 + 1.1 * t), n, 6.6)
        stalk(f, vine, lambda t: 3.0 - t, "vine", False)
        for j in (2, 5):                                    # heart leaves, one each side
            c, g, L, t = vine[j]
            m = 1 if j == 2 else -1
            d = W.unit(side * m + UP * 0.25)
            v = W.unit(W.np.cross(g, d))
            for y, w in ((3.6, 7.0), (7.4, 8.0), (11.0, 5.4), (13.8, 2.4)):
                f.plate(c + d * y, v, d, (w, 1.4, 3.4), "leaf")
        e, _ = tip(vine)
        flower(e + UP * 15.6 * size, size, False)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Houseleek": (houseleek, "a rosette of thick pointed leaves with small copies of itself out on runners",
        "It sends out three small ones on strings and gets on with being round. Nobody has seen one hurry. Each element is its own plant."),
    "Moonwort": (moonwort, "a stem that forks into a ladder of half-moon fans and a branched spike of berries",
        "Half of it is moons and half of it is berries. People used to say it could open locks. It has never said it couldn't. Each element is its own plant."),
    "Hydnora": (hydnora, "a leafless flower like a cage of three thick lobes joined at the top, with buds on a warty root",
        "No leaves, no stem, no green. A flower came out of the ground and that was all of it. The bristles are only there to make you stay a while. Each element is its own plant."),
    "ParachuteFlower": (parachute, "a swollen vase with a thin neck and an umbrella on five posts, with two smaller ones on a vine",
        "An umbrella on a vase. It keeps the rain off the inside, and the inside is where you were going. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
