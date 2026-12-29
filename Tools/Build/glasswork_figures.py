#!/usr/bin/env python3
"""Three more drifters whose bodies are glass: a stair of rods, a chain of drums with long bristles, and two stars joined at the waist (FigureFlora).

    python3 Tools/Build/glasswork_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All three drift, so they need no ground. Written into the game by author_figure_flora_assets.py. The crystal is at the
origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure, polar
from garden_figures import frame
from openwork_figures import bar
from showy_figures import ring
from wild_figures import ROOM, UP
import world as W


def hoop(f, c, axis, r, n, wide, thick, part, root=False, turn=0.0):
    """One closed ring of n bars round `axis`."""
    x, z = frame(axis)
    for i in range(n):
        e, e2 = ring(axis, x, z, turn + (i - 0.5) * TAU / n), ring(axis, x, z, turn + (i + 0.5) * TAU / n)
        bar(f, c + e * r, c + e2 * r, W.unit(e + e2), wide, thick, part, root and i == 0)


def asterionella():
    """An Asterionella: long glass rods joined only by their inner ends, each a step round and a step up from the last."""
    f = Figure()
    n, inner, L = 25, 15.0, 72.0
    for k in range(n):
        a = k * TAU / 9.0
        d = W.unit(polar(1.0, a) + UP * (0.30 * (k - n / 2) / n))
        base = polar(inner, a) + UP * (3.7 * (k - (n - 1) / 2))
        x, z = frame(d)
        fat = lambda t: 1.9 + 2.0 * max(0.0, 1 - t / 0.10) + 1.6 * max(0.0, (t - 0.90) / 0.10)          # a big knuckle at the hub, a small one at the tip
        stops = (0.0, 0.10, 0.24, 0.40, 0.56, 0.73, 0.90, 1.0)
        for i in range(3):
            o = ring(d, x, z, i * TAU / 3 + 0.5)
            for j in range(len(stops) - 1):
                t0, t1 = stops[j], stops[j + 1]
                bar(f, base + d * (L * t0) + o * fat(t0), base + d * (L * t1) + o * fat(t1), o, 3.0, 1.2, "glass", k == n // 2 and i == 0 and j == 0)
        for t, r in ((0.0, 5.0), (1.0, 5.2)):                    # the two knuckles
            hoop(f, base + d * (L * t + (-1.4 if t == 0.0 else 1.4)), d, r, 6, 2.6, 1.8, "knuckle")
        if k < n - 1:                                            # the seam that winds up the middle and holds every step
            nxt = polar(inner - 1.6, a + TAU / 9.0) + UP * (3.7 * (k + 1 - (n - 1) / 2))
            bar(f, polar(inner - 1.6, a) + UP * (3.7 * (k - (n - 1) / 2)), nxt, polar(1.0, a + TAU / 18.0), 4.6, 1.6, "seam")
        for t in (0.30, 0.50, 0.70):                             # gold inside, seen between the rails
            f.plate(base + d * (L * t), x, d, (1.8, 1.8, 7.0), "gold")
    return f.finish(12.0, heart=ROOM)


def chaetoceros():
    """A Chaetoceros: a chain of glass drums with a window between each two, and four long hairs out of every window."""
    f = Figure()
    m, R, H, gap, n = 7, 17.0, 17.0, 9.0, 14
    step = H + gap
    bend = lambda y: 10.0 * math.sin(y / 62.0)                   # the chain is a slow curve
    mid = lambda y: UP * y + polar(bend(y), 0.6)
    for k in range(m):
        y0 = (k - m / 2) * step + gap / 2
        for i in range(n):                                       # the wall of the drum: staves with a slit between
            o = polar(1.0, (i + 0.5) * TAU / n)
            bar(f, mid(y0 + 1.6) + o * R, mid(y0 + H - 1.6) + o * R, o, 5.4, 1.2, "drum", k == m // 2 and i == 0, fill=0.90)
        for y in (y0, y0 + H):
            hoop(f, mid(y), UP, R + 0.9, n, 3.0, 2.0, "rim")
        for i in range(3):                                       # gold inside
            o = polar(1.0, i * TAU / 3 + 0.8 * k)
            f.plate(mid(y0 + H / 2) + o * 13.4, o, UP, (5.0, 1.4, 8.0), "gold")
    for k in range(m + 1):                                       # the hairs: they leave a window crossing, and sweep to their own end of the chain
        y = (k - m / 2) * step
        last = k in (0, m)
        for i in range(4):
            a = 0.6 + i * TAU / 4 + 0.30 * (-1) ** i + 0.22 * k
            lean = (k - m / 2) / (m / 2)
            o = polar(1.0, a)
            L, parts = (92.0, 13) if last else (112.0, 12)
            pts = []
            for j in range(parts + 1):
                t = j / parts
                pts.append(mid(y) + o * (R + 0.5 + (L * 0.55 if last else L) * (t - (0.22 * t * t if not last else 0.0))) + UP * ((L * 0.85 if last else 62.0 * abs(lean) + 8.0) * (1 if lean > 0 else -1) * t ** 1.6))
            for j in range(parts):
                w = 2.6 - 1.5 * j / parts
                side = W.np.cross(o, UP)
                bar(f, pts[j], pts[j + 1], side, w, w, "hair", fill=0.93)
                if j in (3, 6, 9):                               # small barbs
                    f.plate(pts[j] + UP * 1.6, side, W.unit(o + UP * 0.9), (1.0, 1.0, 4.4), "barb")
        for i in range(4):                                       # posts that hold one drum off the next
            if not last:
                o = polar(1.0, (i + 0.5) * TAU / 4)
                bar(f, mid(y - gap / 2 + 0.6) + o * (R - 1.2), mid(y + gap / 2 - 0.6) + o * (R - 1.2), o, 2.4, 1.8, "rim")
    return f.finish(12.0, heart=ROOM)


def staurastrum():
    """A Staurastrum: two three-armed stars joined at a narrow waist, one turned against the other, every arm toothed and forked."""
    f = Figure()
    m = 24
    rows = ((2.0, 13.6, 0.0), (9.0, 17.0, 2.0), (18.0, 25.0, 7.0), (28.0, 28.0, 10.0), (37.0, 22.0, 6.0), (43.0, 10.0, 1.0))          # height, radius, how three-cornered
    for s in (-1, 1):
        turn = 0.0 if s > 0 else TAU / 6
        def skin(j, u):
            h, r, c = rows[j]
            return polar(r + c * math.cos(3 * (u - turn)), u) + UP * (s * h)
        for j in range(len(rows) - 1):
            wide = m if j < 4 else m // 2
            for i in range(wide):
                u = (i + 0.5 * (j % 2)) * TAU / wide
                p, q = skin(j, u), skin(j + 1, u)
                mid = (p + q) / 2
                out = W.unit(polar(1.0, u) * (0.5 if j >= 3 else 1.0) + UP * (s * (-0.5, -0.6, -0.1, 0.8, 1.4)[j]))
                across = TAU * float(W.np.hypot(mid[0], mid[2])) / wide
                bar(f, p, q, out, across * 0.74, 1.5, "coat", s > 0 and j == 0 and i == 0, fill=0.88)
        for i in range(3):                                       # the arms
            a = turn + i * TAU / 3
            o = polar(1.0, a)
            axis = lambda t: polar(35.0 + 62.0 * t, a) + UP * (s * (28.0 + 9.0 * t + 15.0 * t * t))
            parts = 6
            for j in range(parts):
                t0, t1 = j / parts, (j + 1) / parts
                d = W.unit(axis(t1) - axis(t0))
                x, z = frame(d)
                r0, r1 = 7.0 - 4.0 * t0, 7.0 - 4.0 * t1
                for q in range(5):
                    e = ring(d, x, z, q * TAU / 5)
                    bar(f, axis(t0) + e * r0, axis(t1) + e * r1, e, 1.0 + 0.95 * (r0 + r1) / 2 * 0.8, 1.2, "arm")
                for q in range(5):                               # a ruff of teeth at every joint
                    e = ring(d, x, z, (q + 0.5) * TAU / 5)
                    f.plate(axis(t0) + e * (r0 + 2.4), d, W.unit(e + d * 0.4), (1.6, 1.2, 5.0), "tooth")
            tip = axis(1.0)
            d = W.unit(axis(1.0) - axis(0.9))
            x, z = frame(d)
            for q in range(4):                                   # and a fork at the end
                e = W.unit(d + ring(d, x, z, q * TAU / 4 + 0.4) * 0.75)
                bar(f, tip + e * 1.6, tip + e * 10.0, d, 2.2, 1.6, "tooth")
                bar(f, tip + e * 10.0, tip + e * 18.0, d, 1.3, 1.1, "tooth")
    hoop(f, UP * 0.0, UP, 14.4, 16, 3.4, 1.8, "waist")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Asterionella": (asterionella, "long glass rods joined at their inner ends, climbing round like a stair",
        "A staircase of glass with no wall to hold it up. Each step is somebody. Each element is its own plant."),
    "Chaetoceros": (chaetoceros, "a chain of glass drums with four long hairs sweeping out of every gap",
        "A string of small glass drums, and hairs ten times longer than it needs. It says they help it float. Each element is its own plant."),
    "Staurastrum": (staurastrum, "two three-armed stars joined at a narrow waist, every arm toothed and forked",
        "Two stars, back to back, sharing one waist. When it wants company it lets go. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
