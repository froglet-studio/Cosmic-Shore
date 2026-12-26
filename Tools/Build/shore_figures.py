#!/usr/bin/env python3
"""Things that stand in a crowd: goose barnacles, sea squirts and a banyan (FigureFlora).

    python3 Tools/Build/shore_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All of them stand on the ground; the barnacles and the sea squirts suit water. Written into the game by
author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from pod_figures import lathe
from showy_figures import ring
from wild_figures import ROOM, UP, walk
import world as W

GOLD = 2.39996


def goose_barnacle():
    """Goose barnacles: rubbery necks from one foot, each with a white plated beak that opens to let a comb of feathers out."""
    f = Figure()
    for i, (turn, far, high, S, out) in enumerate(((0.3, 15.0, 8, 1.1, 0.35), (1.5, 17.0, 4, 0.9, 0.9), (2.7, 15.0, 10, 1.15, 0.30), (3.9, 17.0, 5, 0.95, 0.85), (5.1, 15.5, 6, 1.0, 0.6))):
        o, v = polar(1, turn), polar(1, turn + math.pi / 2)
        neck = walk(o * far - UP * 13.0, lambda t: UP + o * out * (0.2 + 1.1 * t) + v * 0.3 * math.sin(5 * t + i), high, 5.8)
        stalk(f, neck, lambda t: 3.0 * S, "core")
        for c, g, L, t in neck:                                  # the neck is a hose, six staves round
            x, z = frame(g)
            for q in range(6):
                b = ring(g, x, z, q * TAU / 6)
                f.plate(c + b * 3.4 * S, b, g, (3.0 * S, 1.3, L * 0.94), "neck", False)
        p, g = tip(neck)
        side = W.unit(v - g * float(W.np.dot(v, g)))             # the beak is flat, and opens along its front edge
        front = W.unit(W.np.cross(side, g))
        for s in (-1, 1):
            for (h, u, w, l, a) in ((4.4, -3.0, 6.4, 8.4, -0.10), (4.8, 3.2, 5.6, 8.0, 0.18), (12.0, -2.2, 7.0, 7.4, 0.10), (18.2, -0.6, 4.4, 6.0, 0.26)):
                d = W.unit(g + front * a - side * s * (0.10 + 0.012 * h))
                at = p + (g * h + front * u + side * s * (4.2 - 0.14 * h)) * S
                f.plate(at, W.unit(side * s - d * float(W.np.dot(side * s, d))), d, (w * S, 1.6, l * S), "shell")
        keel = walk(p - front * 6.6 * S + g * 1.0, lambda t: g + front * (0.05 + 0.7 * t), 4, 5.4 * S)
        stalk(f, keel, lambda t: (2.4 - 0.8 * t) * S, "keel", False)
        for q in range(6):                                       # the feathers, curling out of the open side
            e = W.unit(front * 1.0 + g * (0.9 - 0.32 * q))
            comb = walk(p + (g * (14.0 - 1.3 * q) + front * 4.6) * S, lambda t, e=e: e + g * 0.9 * t - front * 0.5 * t, 3, 4.2 * S)
            stalk(f, comb, lambda t: (1.3 - 0.6 * t) * S, "comb", False)
    return f.finish(12.0, heart=ROOM)


def sea_squirt():
    """Sea squirts: a huddle of soft urns, each with one mouth straight up and a second one looking out sideways."""
    f = Figure()
    for i, (turn, far, S, tilt) in enumerate(((0.4, 27.0, 1.2, 0.12), (1.75, 24.0, 0.8, 0.35), (3.0, 29.0, 1.45, 0.08), (4.3, 25.0, 0.9, 0.30), (5.4, 24.0, 0.7, 0.45))):
        o = polar(1, turn)
        ax = W.unit(UP + o * tilt)
        p = o * far - UP * 13.0
        x, z = frame(ax)
        n = max(2, round((far - 9.0) / 5.8))                      # one runner joins them all underneath
        run = walk(o * 9.0 - UP * 14.0, lambda t: o, n, (far - 9.0) / n)
        stalk(f, run, lambda t: 2.6, "runner")
        stalk(f, walk(p + ax * 1.0, lambda t, ax=ax: ax, 4, 5.4 * S), lambda t: 2.6 * S, "core", False)
        lathe(f, p, ax, [(0, 4.6 * S), (4.0 * S, 7.6 * S), (12.0 * S, 9.4 * S), (20.0 * S, 8.0 * S), (25.0 * S, 4.6 * S), (31.0 * S, 4.4 * S), (34.0 * S, 6.6 * S)], 9, "urn", 1.4)
        b = ring(ax, x, z, turn * 1.7)                           # the second mouth, on a short bent pipe
        d = W.unit(b + ax * 0.75)
        lathe(f, p + (ax * 17.0 + b * 8.4) * S, d, [(0, 3.6 * S), (5.0 * S, 3.2 * S), (8.0 * S, 5.0 * S)], 7, "urn", 1.3)
        for q in range(6):                                       # rays standing round the top mouth
            e = ring(ax, x, z, (q + 0.5) * TAU / 6)
            g = W.unit(e + ax * 0.7)
            f.plate(p + (ax * 36.0 + e * 7.6) * S, W.unit(W.np.cross(ax, e)), g, (2.2 * S, 1.1, 3.8 * S), "ray", False)
    return f.finish(12.0, heart=ROOM)


def banyan():
    """A banyan: a low wide roof of leaves, held up on a dozen pillars it let down itself."""
    f = Figure()
    base = polar(14.0, 0.5) - UP * 13.0
    trunk = walk(base, lambda t: UP - polar(1, 0.5) * 0.28 * t, 8, 5.8)
    stalk(f, trunk, lambda t: 6.4 - 1.0 * t, "trunk")
    for q in range(4):                                           # the trunk is a bundle: ropes laid up against it
        b = polar(1, 0.5 + 0.7 + q * TAU / 4)
        rope = walk(base + b * 7.6, lambda t, b=b: UP - b * 0.10 - polar(1, 0.5) * 0.28 * t, 7, 5.8)
        stalk(f, rope, lambda t: 2.4, "rope")
    top = tip(trunk)[0]
    for i in range(6):
        d = polar(1, 0.9 + i * TAU / 6)
        v = polar(1, 0.9 + i * TAU / 6 + math.pi / 2)
        long = (9, 7, 9, 8, 9, 7)[i]
        arm = walk(top + d * 3.4, lambda t, d=d, v=v, i=i: d + UP * (0.55 - 0.75 * t) + v * 0.22 * math.sin(4 * t + i), long, 5.8)
        stalk(f, arm, lambda t: 4.2 - 1.8 * t, "limb", False)
        for j in ((3, 6) if long < 9 else (3, 5, 8)):            # the pillars: thin at the top, thickening as they reach the ground
            c = arm[j][0]
            n = max(2, int((c[1] + 11.0 - 2.4) / 5.8))
            if j == 5 and i % 2 == 0:
                n = max(2, n // 2)                               # one that has not arrived yet
            drop = walk(c - UP * 2.4, lambda t, i=i, j=j: -UP + v * 0.05 * math.sin(7 * t + i + j), n, 5.7)
            stalk(f, drop, lambda t: 1.6 + 1.2 * t, "pillar", False)
        for j in range(1, long):                                 # the roof: broad leaves laid flat along the top
            c, g = arm[j][0], arm[j][1]
            for s in (-1, 0, 1):
                if s == 0 and j % 2:
                    continue
                e = W.unit(g + v * s * 1.3 + UP * 0.12)
                n2 = W.unit(UP - e * float(W.np.dot(UP, e)))
                f.plate(c + UP * (4.4 if s else 6.6) + v * s * 5.4, n2, e, (6.2, 1.3, 9.0), "leaf")
    for i in range(5):
        e = W.unit(polar(1, i * TAU / 5) + UP * 0.25)
        f.plate(top + UP * 7.6 + polar(1, i * TAU / 5) * 5.0, W.unit(UP - e * float(W.np.dot(UP, e))), e, (6.0, 1.3, 8.4), "leaf")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "GooseBarnacle": (goose_barnacle, "rubbery necks, each with a plated beak that lets out a comb of feathers",
        "People once believed geese grew out of these. The barnacles never denied it. Each element is its own plant."),
    "SeaSquirt": (sea_squirt, "a huddle of soft urns, each with one mouth up and one to the side",
        "In at the top, out at the side. That is the whole plan. Each element is its own plant."),
    "Banyan": (banyan, "a wide low roof of leaves standing on pillars it let down itself",
        "It is one tree. It has been told there are several. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
