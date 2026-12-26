#!/usr/bin/env python3
"""Three plants that stand apart by their outline: a fountain of three-edged stems with flaming fruit, spiny cones in stiff ruffs, and a pale tree with banded bark (FigureFlora).

    python3 Tools/Build/spire_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Pitaya, SeaHolly and Birch all stand on the ground.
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


def pitaya():
    """A dragon fruit: a stout post, a fountain of three-edged stems that arch over and hang, and at the end of some a round fruit in flames of scale."""
    f = Figure()
    o0 = polar(1, 0.6)
    post = walk(o0 * 12.0 - UP * 8.0, lambda t: UP - o0 * 0.10, 8, 6.4)
    stalk(f, post, lambda t: 7.0 - 1.2 * t, "post")
    top, _ = tip(post)
    for k in range(7):
        a = 0.6 + k * TAU / 7
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        n = (13, 10, 12, 9, 13, 10, 11)[k]
        arm = walk(top - UP * 2.0 + o * 2.4, lambda t, o=o: UP * (1.0 - 2.9 * t) + o * (0.75 + 0.55 * math.sin(math.pi * t)), n, 4.9)
        for j, (c, g, L, t) in enumerate(arm):              # three wings on a thin core, scalloped along the edge
            x = square(UP + o * 0.4, g) if abs(float(g @ UP)) < 0.95 else square(o, g)
            z = W.unit(W.np.cross(g, x))
            w = (4.6 if j % 2 else 3.7) * (1.0 - 0.25 * t)
            f.plate(c, x, g, (1.8, 1.8, L * 0.97), "core")
            for i in range(3):
                v = ring(g, x, z, i * TAU / 3 + math.pi / 6)
                f.plate(c + v * (0.9 + w / 2), W.unit(W.np.cross(g, v)), g, (w, 1.1, L * 0.95), "wing")
        if k % 2 == 0:                                      # the fruit
            e, g = tip(arm)
            r = (8.4, 0, 7.4, 0, 8.0, 0, 7.0)[k]
            ax = W.unit(g - UP * 0.4)
            x, z = frame(ax)
            at = e + ax * (r * 1.12)
            for row, h in enumerate((-0.68, -0.16, 0.38, 0.80)):
                s = math.sqrt(1 - h * h)
                m = 6 if row in (0, 3) else 8
                for i in range(m):
                    v = ring(ax, x, z, (i + 0.5 * (row % 2)) * TAU / m)
                    d = W.unit(v * s + ax * h / 1.15)
                    p = at + v * s * r + ax * h * r * 1.15
                    t0 = square(ax, d)
                    f.plate(p, d, t0, (TAU * r * s / m * 0.97, 1.4, r * 0.60), "skin")
                    if (i + row) % 2 == 0 or row == 3:      # a flame of scale, curling away toward the tip
                        q = W.unit(t0 * 1.0 + d * (0.55 if row < 3 else 0.25))
                        f.plate(p + d * 1.2 + q * r * 0.38, W.unit(W.np.cross(q, W.np.cross(d, q))), q, (r * 0.34, 1.0, r * 0.62), "flame")
    return f.finish(12.0, heart=ROOM)


def sea_holly():
    """A sea holly: a stiff branching stem, and on every branch a tall spiny cone sitting in a wide flat ruff of forked blades."""
    f = Figure()

    def head(c, ax, r):
        x, z = frame(ax)
        for row in range(5):                                # the cone: small spiny studs in a spiral
            u = row / 4
            rr = r * 0.52 * math.cos(u * 1.25)
            m = (9, 9, 8, 6, 3)[row]
            for i in range(m):
                v = ring(ax, x, z, (i + 0.5 * (row % 2)) * TAU / m)
                d = W.unit(v * (1.0 - 0.55 * u) + ax * (0.35 + 0.9 * u))
                f.plate(c + ax * r * (0.22 + 1.05 * u) + v * rr, square(ax if u < 0.9 else x, d), d, (r * 0.24, r * 0.24, r * 0.42), "stud")
        for i in range(8):                                  # the ruff: eight broad blades, each with three points
            v = ring(ax, x, z, i * TAU / 8)
            across = W.unit(W.np.cross(ax, v))
            blade = walk(c + v * r * 0.50, lambda s, v=v, ax=ax: v + ax * (0.05 + 0.40 * s), 3, r * 0.46)
            strap(f, blade, across, lambda s: r * (0.52 + 0.10 * s), lanes=1, thick=1.1, part="ruff", fill=0.98)
            e, g = tip(blade)
            for q in (-1, 0, 1):
                d = W.unit(g + across * q * 0.75)
                f.plate(e + across * q * r * 0.20 + d * r * (0.36 if q == 0 else 0.30), square(ax, d), d, (r * 0.17, 1.0, r * (0.68 if q == 0 else 0.50)), "point")

    for k, (a, r0, tall) in enumerate(((0.5, 11.0, 11), (2.6, 11.5, 6), (4.6, 11.5, 8))):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        stem = walk(o * r0 - UP * 7.0, lambda t, o=o: UP + o * (0.05 + 0.25 * t), tall, 5.6)
        stalk(f, stem, lambda t: 3.2 - 1.0 * t, "stem")
        e, g = tip(stem)
        head(e, W.unit(g + o * 0.10), (11.0, 9.4, 10.2)[k])
        for m in ((-1, 1) if k == 0 else (1,) if k == 2 else ()):
            c = stem[tall // 2 + (m > 0)][0]
            arm = walk(c, lambda t, o=o, m=m, side=side: side * m * (1.2 - 0.6 * t) + UP * (0.35 + 0.6 * t) + o * 0.35, 4, 5.6)
            stalk(f, arm, lambda t: 2.0, "stem", False)
            e, g = tip(arm)
            head(e, W.unit(g + side * m * 0.4), (7.0, 0.0, 6.8)[k])
        for i in range(4):                                  # broad toothed leaves at the foot
            v = W.unit(o * 0.6 + polar(1, a + (i - 1.5) * 0.8))
            leaf = walk(stem[0][0], lambda s, v=v: v + UP * (0.6 - 0.9 * s), 4, 4.2)
            strap(f, leaf, W.unit(W.np.cross(UP, v)), lambda s: 7.6 * math.sin(math.pi * (0.22 + 0.66 * s)), lanes=1, thick=1.0, part="leaf", fill=0.97)
    return f.finish(12.0, heart=ROOM)


def birch():
    """A silver birch: three slim pale trunks banded with dark scars, fine boughs that lift and then trail, small leaves strung along them, and catkins."""
    f = Figure()
    for q, (a, r0, tall, lean) in enumerate(((0.3, 11.0, 19, 0.10), (2.5, 11.5, 14, 0.24), (4.5, 11.5, 16, 0.18))):
        o = polar(1, a)
        trunk = walk(o * r0 - UP * 8.0, lambda t, o=o, lean=lean: UP + o * (lean + 0.18 * math.sin(3.0 * t)), tall, 5.4)
        for j, (c, g, L, t) in enumerate(trunk):            # bark in drums, with a proud dark band between some
            x, z = frame(g)
            w = 5.0 - 3.0 * t
            band = j % 2 == 1 and t < 0.8
            f.plate(c - g * (0.9 if band else 0.0), x, g, (w, w, L * 0.95 - (1.9 if band else 0.0)), "bark", j == 0)
            if band:
                f.plate(c + g * (L * 0.5 - 1.0), x, g, (w * 1.5, w * 1.5, 1.3), "scar")
        first = 6 if q == 0 else 5
        for j in range(first, tall, 2):
            c, g, L, t = trunk[j]
            for m in range(2):
                v = polar(1, a + 2.4 * j + m * math.pi)
                reach = 7 - int(4 * (j - first) / max(1, tall - first))
                bough = walk(c, lambda s, v=v: v * (1.0 - 0.45 * s) + UP * (0.85 - 2.3 * s), reach, 4.6)
                stalk(f, bough, lambda s: 1.7 - 0.7 * s, "bough", False)
                for i, (p, h, l, s) in enumerate(bough):
                    if i == 0:
                        continue
                    b = W.unit(W.np.cross(h, UP + v * 0.1))
                    for w in (-1, 1):
                        d = W.unit(b * w * 0.9 + h * 0.5 - UP * 0.25)
                        f.plate(p + d * 3.1, square(UP + v * 0.6, d), d, (3.8, 0.9, 4.6), "leaf")
                e, h = tip(bough)
                if (j + m) % 2 == 0:                        # a catkin
                    cat = walk(e, lambda s: -UP + v * 0.1, 3, 2.7)
                    stalk(f, cat, lambda s: 2.2 - 0.8 * s, "catkin", False)
                else:
                    f.plate(e + h * 2.2, square(v, h), h, (3.6, 0.9, 4.2), "leaf")
        e, g = tip(trunk)
        f.plate(e + g * 2.4, square(o, g), g, (3.6, 0.9, 4.6), "leaf")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Pitaya": (pitaya, "a stout post with a fountain of three-edged stems, and round fruit in flames of scale at their ends",
        "A fountain of three-edged stems with fruit that looks as though it is on fire. It isn't. It tastes of almost nothing. Each element is its own plant."),
    "SeaHolly": (sea_holly, "stiff branching stems with a spiny cone on each, sitting in a wide flat ruff of forked blades",
        "A spiny cone in a stiff ruff, dressed for a portrait. Do not adjust its collar. Each element is its own plant."),
    "Birch": (birch, "slim pale trunks banded with scars, with fine trailing boughs of small leaves and catkins",
        "Slim pale trunks with dark bands, and boughs so fine that they trail. Every scar looks a little like an eye. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
