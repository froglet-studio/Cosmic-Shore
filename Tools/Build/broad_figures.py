#!/usr/bin/env python3
"""Four plants with one broad thing to show: a fan palm, an elephant's ear, a kangaroo paw and a mushroom coral (FigureFlora).

    python3 Tools/Build/broad_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All four stand on the ground; MushroomCoral suits water. Written into the game by author_figure_flora_assets.py. The
crystal is at the origin and +y is the way the plant grows.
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


def fan_palm():
    """A fan palm: a ringed trunk, and at its top round pleated fans the size of a room, each cut into points round the edge."""
    f = Figure()
    foot = polar(9.8, 0.6) - UP * 13.0
    trunk = walk(foot, lambda t: UP + polar(1, 0.6 + 2.4 * t) * 0.30, 12, 5.8)
    for j, (c, g, L, t) in enumerate(trunk):
        w = 5.6 - 1.6 * t + (0.9 if j % 2 else 0.0)
        f.plate(c, square(polar(1, 0.5 * j), g), g, (w, w, L * 0.93), "trunk", j == 0)
    p, g = tip(trunk)
    f.plate(p + g * 2.2, square(polar(1, 0.2), g), g, (5.4, 5.4, 4.2), "trunk")
    for k in range(9):
        up = (1.5, 0.45, -0.35)[k % 3]
        a = k * TAU / 9 + 0.2
        o = W.unit(polar(1, a) + UP * up)
        side = polar(1, a + math.pi / 2)
        post = walk(p + g * 3.0 + o * 3.0, lambda t, o=o: o - UP * 0.35 * t, 5, 5.6)
        stalk(f, post, lambda t: 1.9, "stem", False)
        e, d = tip(post)
        n = W.unit(W.np.cross(side, d))
        for s in range(13):                                 # the pleats: neighbours tilt opposite ways
            u = (s - 6) * 0.315
            v = W.unit(d * math.cos(u) + side * math.sin(u))
            h = W.unit(W.np.cross(n, v))
            m = 1 if s % 2 else -1
            R = 24.0 - 0.10 * (s - 6) ** 2
            for y, w, L in ((0.20, 0.62, 0.17), (0.39, 0.31, 0.19), (0.60, 0.30, 0.21), (0.84, 0.16, 0.25)):
                if y < 0.3 and s % 2:
                    continue
                sag = -UP * (R * y) ** 2 * 0.010
                f.plate(e + v * R * y + sag, W.unit(n + h * m * 0.55), W.unit(v - UP * 0.020 * R * y), (R * y * w, 1.1, R * L), "fan")
    return f.finish(12.0, heart=ROOM)


def elephant_ear():
    """An elephant's ear: tall stalks that bow at the top, and from each hangs one huge heart of a leaf with pale ribs."""
    f = Figure()
    for k, (turn, tall, S) in enumerate(((0.3, 9, 1.0), (1.75, 6, 0.86), (3.1, 10, 0.94), (4.35, 5, 0.74), (5.4, 7, 0.82))):
        o, side = polar(1, turn), polar(1, turn + math.pi / 2)
        post = walk(o * 9.6 - UP * 13.0, lambda t, o=o: UP * (1.0 - 0.75 * t * t) + o * (0.18 + 0.85 * t * t), tall, 5.8)
        stalk(f, post, lambda t: 3.2 - 1.4 * t, "stem")
        e, g = tip(post)
        d = W.unit(o * 0.42 - UP)                           # the leaf hangs, its face outward
        n = W.unit(o + UP * 0.42)
        L = 40.0 * S
        e = e + o * 1.2
        for y in range(8):                                  # the rib, from a little above the stalk's end to the point
            t = (y + 0.5) / 8
            f.plate(e + d * L * 0.88 * t + n * (0.8 - 3.0 * t * t), n, W.unit(d - n * 0.15 * t), (2.4 - 1.5 * t, 2.0, L * 0.88 / 8 * 0.93), "rib")
        for t, w in ((-0.20, 0.30), (-0.06, 0.62), (0.08, 0.78), (0.22, 0.80), (0.36, 0.72), (0.50, 0.58), (0.64, 0.42), (0.77, 0.25), (0.89, 0.11)):
            for m in (-1, 1):
                inner = 0.12 if t < -0.1 else 0.035
                for a0, a1 in ((inner, inner + (w - inner) * 0.5), (inner + (w - inner) * 0.5, w)):
                    if a1 * L < 5.0 and a0 > inner:
                        continue
                    mid, wide = (a0 + a1) / 2 * L * 0.62, (a1 - a0) * L * 0.62
                    if w * L * 0.62 < 6.0:
                        mid, wide = w * L * 0.31 + 0.8, w * L * 0.62
                    out = W.unit(side * m - n * (0.10 + 0.9 * a0) + d * 0.18)
                    c = e + d * L * t + out * mid - n * (3.0 * t * t if t > 0 else 0)
                    f.plate(c, W.unit(W.np.cross(d, out)), W.unit(d - out * float(W.np.dot(d, out))), (wide * 0.94, 1.2, L * 0.125), "blade")
                    if w * L * 0.62 < 6.0:
                        break
    return f.finish(14.0, heart=ROOM)


def kangaroo_paw():
    """A kangaroo paw: straight leaves, and tall branched stems that end in a row of furry tubes, each split at its mouth into claws."""
    f = Figure()

    def paw(at, go, side, s, n):
        """A row of tubes fanned like toes, all bent the same way."""
        for i in range(n):
            u = (i - (n - 1) / 2) * 0.62
            v = W.unit(go * math.cos(u) + side * math.sin(u))
            out = W.unit(W.np.cross(side, go))
            tube = walk(at + v * 3.2 * s, lambda t, v=v, out=out: v + out * 0.9 * t, 4, 5.4 * s)
            for j, (c, g, L, t) in enumerate(tube):
                x, z = frame(g)
                r = (1.1, 1.7, 2.1, 2.3)[j] * s
                for q in range(4):
                    b = ring(g, x, z, q * TAU / 4)
                    f.plate(c + b * r * 0.86, b, g, (r * 1.15, 1.0 * s, L * 0.92), "tube")
            e, g = tip(tube)
            x, z = frame(g)
            for q in range(5):                              # the claws, thrown wide open
                b = ring(g, x, z, q * TAU / 5)
                d = W.unit(b + g * 0.55)
                f.plate(e + b * 2.2 * s + d * 3.3 * s, square(g, d), d, (1.4 * s, 1.0 * s, 6.4 * s), "claw")

    for k, (turn, tall, lean) in enumerate(((0.2, 11, 0.20), (2.3, 7, 0.60), (4.3, 5, 0.85))):
        o, side = polar(1, turn), polar(1, turn + math.pi / 2)
        stem = walk(o * 9.4 - UP * 13.0, lambda t, o=o, lean=lean: UP + o * lean * (1 - 0.6 * t), tall, 5.9)
        stalk(f, stem, lambda t: 2.8 - 0.8 * t, "stem")
        p, g = tip(stem)
        paw(p, W.unit(g + o * 0.3), side, 1.25, 4)
        if k == 1:
            continue
        j = tall // 2 - (k == 2)
        c = stem[j][0]
        d = W.unit(UP * 0.55 + side * (1 if k % 2 else -1) + o * 0.3)
        arm = walk(c + d * 1.8, lambda t, d=d: d + UP * 0.5 * t, 4, 5.4)
        stalk(f, arm, lambda t: 1.7, "stem", False)
        q, h = tip(arm)
        paw(q, h, W.unit(W.np.cross(h, o)), 0.95, 3)
    for k in range(9):                                      # sword leaves in fans at the foot
        turn = k * TAU / 9 + 0.75
        o = polar(1, turn)
        leaf = walk(o * 9.6 - UP * 12.6, lambda t, o=o: UP * (1.0 - 0.9 * t * t) + o * (0.45 + 0.7 * t), (6, 5, 7)[k % 3], 5.4)
        v = polar(1, turn + math.pi / 2)
        for j, (c, g, L, t) in enumerate(leaf):
            f.plate(c, W.unit(W.np.cross(v, g)), g, (3.4 * (1 - t) ** 0.6 + 0.8, 1.2, L * 0.93), "leaf", j == 0)
    return f.finish(12.0, heart=ROOM)


def mushroom_coral():
    """A mushroom coral: a great loose dome made of nothing but standing blades that all run from a slit at the top to the rim, with two young ones on stalks beside it."""
    f = Figure()

    def dome(at, ax, long, wide, high, blades, storeys, thick):
        """Blades stand on edge along the lines from the slit to the rim of an oval dome."""
        x, z = square(polar(1, 0.4), ax), None
        z = W.unit(W.np.cross(ax, x))
        for s in range(blades):
            a = (s + 0.5) * TAU / blades
            rim = x * math.cos(a) * long + z * math.sin(a) * wide
            top = x * math.cos(a) * (long - wide) * 0.85 + z * math.sin(a) * 1.6 * thick
            tall = (4.6, 2.6, 3.6, 2.6)[s % 4] * thick
            pts = []
            for i in range(storeys + 1):
                t = i / storeys
                pts.append(at + top + (rim - top) * t + ax * (high * math.cos(t * math.pi / 2) ** 0.8 if t < 1 else 0.0))
            first = 1 if s % 2 else 0
            for i in range(first, storeys):
                p, q = pts[i], pts[i + 1]
                g = W.unit(q - p)
                L = float(W.np.linalg.norm(q - p))
                across = W.unit(W.np.cross(g, W.unit(rim * 0.6 + ax * high * 0.6)))
                f.plate((p + q) / 2, across, g, (tall, 1.15 * thick, L * 0.93), "blade" if s % 4 else "ridge")

    dome(UP * 6.0, UP, 38.0, 27.0, 20.0, 48, 6, 1.0)
    for i in range(12):                                     # the skirt under the rim
        a = (i + 0.5) * TAU / 12
        r = polar(1, a)
        f.plate(polar(1, 0.4) * 0 + UP * 1.0 + r * 15.0, W.unit(UP * 1.0 + r * 0.2), r, (6.4, 1.6, 9.0), "foot")
    for i in range(6):                                      # what it stands on
        a = i * TAU / 6
        r = polar(1, a)
        leg = walk(r * 9.8 - UP * 13.0, lambda t, r=r: UP + r * 0.12, 2, 5.8)
        stalk(f, leg, lambda t: 4.2, "foot")
    for turn, tall, S in ((1.9, 5, 0.42), (4.9, 3, 0.34)):  # the young ones, still on their stalks
        o = polar(1, turn)
        post = walk(o * 21.0 - UP * 11.0, lambda t, o=o: o * (1.1 - 0.8 * t) + UP * (0.25 + 0.9 * t), tall, 5.6)
        stalk(f, post, lambda t: 3.2, "foot")
        e, g = tip(post)
        dome(e + g * 1.0, W.unit(g + UP * 0.6), 34.0 * S, 28.0 * S, 17.0 * S, 20, 3, 0.8)
    return f.finish(16.0, heart=ROOM)


SPECIES = {
    "FanPalm": (fan_palm, "a ringed trunk under round pleated fans cut into points",
        "Nine fans, and it has never once been warm enough to need them. Each element is its own plant."),
    "ElephantEar": (elephant_ear, "tall bowed stalks, each hanging one huge heart-shaped leaf",
        "It is listening. It has been listening the whole time. Each element is its own plant."),
    "KangarooPaw": (kangaroo_paw, "tall stems that end in a row of furry tubes with claws at their mouths",
        "Do not shake it by the hand, however politely it asks. Each element is its own plant."),
    "MushroomCoral": (mushroom_coral, "a wide dome of standing blades that run from a slit at the top to the rim",
        "One animal, one mouth, and several hundred walls to keep it private. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
