#!/usr/bin/env python3
"""The Mandelbrot set, three blood cells and the road of Venus (FigureFlora).

    python3 Tools/Build/scope_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from primer_figures import F, X, Y, ribbon, spot
from small_figures import cord
from wild_figures import ROOM
import world as W

np = W.np


def same_again():
    """The most famous shape in mathematics, cut out of a flat sheet: a heart lying on its side, a round bud on its nose, a needle in front, and smaller buds all round the edge, each with buds of its own. Big tiles where there is room and small ones along the edge, so that the edge is as ragged as it truly is. Its own contour lines stand round it, each nearer to you, so that you fly down into it. The crystal floats just in front of the heart."""
    f = Figure()
    k, s = 78.0, 6.2
    hub = complex(-0.42, 0.0)

    def inside(c):
        z = np.zeros_like(c)
        ok = np.ones(c.shape, bool)
        for _ in range(90):
            z[ok] = z[ok] ** 2 + c[ok]
            ok &= np.abs(z) < 2.0
        return ok

    def share(q, half):          # how much of a tile lies in the set
        u = np.linspace(-half, half, 7)
        g = q[0] + 1j * q[1] + (u[None] + 1j * u[:, None])
        return float(inside(g / k + hub).mean())
    lay = -17.0
    first = True
    for i in range(-22, 20):
        for j in range(-17, 18):
            q = (s * i, s * j)
            full = share(q, s / 2)
            if full > 0.93:
                near = first and abs(q[0]) + abs(q[1]) < 8.0
                f.plate(spot(q[0], q[1], lay), F, X, (s * 0.95, 5.0, s * 0.95), "set", root=near)
                first = first and not near
            elif full > 0.02:
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        p = (q[0] + a * s / 3, q[1] + b * s / 3)
                        if share(p, s / 6) > 0.34:
                            f.plate(spot(p[0], p[1], lay), F, X, (s / 3 * 0.94, 4.0, s / 3 * 0.94), "edge")
    def flight(c):          # how soon a point flies off: small far out, large near the edge
        z = 0j
        for n in range(60):
            z = z * z + c
            if abs(z) > 60.0:
                return n + 1 - math.log2(math.log(abs(z)))
        return 60.0
    mid = complex(-0.62, 0.0)
    for g, level in enumerate((4.7, 3.5, 2.75)):          # its own contour lines, rising toward you like the rows of a theatre
        ring = []
        for a in np.linspace(0, TAU, 361):
            lo, hi = 0.0, 4.0
            for _ in range(26):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if flight(mid + m * np.exp(1j * a)) > level else (lo, m)
            c = (mid + lo * np.exp(1j * a) - hub) * k
            ring.append(spot(c.real, c.imag, lay + 6.0 + 9.0 * g))
        cord(f, np.array(ring), 5.6 - 0.6 * g, 3.4, "contour", step=9.0, toward=lambda p: F, fill=0.96)
        for a in range(18, 360, 36):          # and a strut here and there to carry the next
            if g:
                p, q = past[a], ring[a]
                d = W.unit(q - p)
                n = max(1, round((float(np.linalg.norm(q - p)) - 5.0) / 8.0))
                for i in range(n):
                    f.plate(p + (q - p) * (i + 0.5) / n, F - d * float(F @ d), d, (2.0, 2.0, min(7.0, float(np.linalg.norm(q - p)) / n * 0.7)), "strut")
        past = ring
    for i in range(7):          # the needle, thinner than any tile
        x = (complex(-1.44 - 0.085 * i, 0.0) - hub).real * k
        f.plate(spot(x, 0.0, lay), F, X, (2.4 - 0.2 * i, 2.4 - 0.2 * i, 6.0), "needle")
    return f.finish(13.0, heart=ROOM)


def red_tide():
    """Three blood cells tumbling past each other: each a round cushion with a fat rim and a dent in both faces, one seen flat, one edge on, one leaning. The crystal is in the space between them."""
    f = Figure()

    def cell(c, axis, r, root=False):
        T = W.unit(axis)
        e1 = W.unit(np.cross(T, Y if abs(float(T @ Y)) < 0.9 else X))
        e2 = np.cross(T, e1)

        def half(q):          # the true shape of one, as measured
            return r * math.sqrt(max(0.0, 1 - q * q)) * (0.105 + 1.0 * q * q - 0.56 * q ** 4) * 1.02
        qs = [0.0, 0.20, 0.40, 0.59, 0.77, 0.91]
        for s in (1.0, -1.0):
            for g in range(len(qs)):
                q0 = qs[g]
                q1 = qs[g + 1] if g + 1 < len(qs) else 0.985
                q = (q0 + q1) / 2
                n = max(3, round(TAU * r * q / 9.0))
                rise = half(q1) - half(q0)
                long = math.hypot(r * (q1 - q0), rise)
                for k in range(n):
                    a = (k + 0.5 * (g % 2)) * TAU / n
                    o = e1 * math.cos(a) + e2 * math.sin(a)
                    d = (o * r * (q1 - q0) + T * s * rise) / long
                    nr = (T * s * r * (q1 - q0) - o * rise) / long
                    f.plate(c + o * r * q + T * s * (half(q0) + half(q1)) / 2, nr, d, (TAU * r * q / n * 0.93, 3.0, long * 0.93), "cell", root=root and s > 0 and g == 5 and k == 0)
        n = round(TAU * r / 9.0)
        for k in range(n):
            a = k * TAU / n
            o = e1 * math.cos(a) + e2 * math.sin(a)
            f.plate(c + o * r * 0.995, o, T, (TAU * r / n * 0.93, 3.0, half(0.97) * 1.7), "rim")
    cell(spot(-38.0, 30.0, -16.0), F + X * 0.30 - Y * 0.10, 43.0, root=True)
    cell(spot(44.0, 12.0, -8.0), X * 0.93 + F * 0.42 + Y * 0.30, 41.0, root=True)
    cell(spot(2.0, -50.0, 2.0), Y * 0.80 + F * 0.62 - X * 0.22, 42.0, root=True)
    return f.finish(13.0, heart=ROOM)


def venus_rose():
    """The road Venus takes round the Earth, seen from the Earth: eight years of it, in one unbroken line that comes in close five times, turns a small loop and swings out again, and ends where it began. Five petals, a five-pointed heart, and the crystal where you would be standing."""
    f = Figure()
    k = 54.0
    t = np.linspace(0, 16 * math.pi, 9000)
    z = np.exp(1j * t) - 0.723 * np.exp(1j * t * 13 / 8)
    z = z * np.exp(1j * 0.31) * k
    deep = 13.0 * np.sin(t * 5 / 8)          # once up and down to a petal: every one of its crossings is clear
    fine = X[None] * z.real[:, None] + Y[None] * z.imag[:, None] + F[None] * deep[:, None]
    away = np.abs(z[:-1])
    close = [i for i in range(len(away)) if away[i] < away[i - 1] and away[i] <= away[(i + 1) % len(away)] and away[i] < 0.5 * k]
    line = np.concatenate([fine[:-1], fine[:-1]])
    for a, b in zip(close, close[1:] + [close[0] + len(away)]):          # five petals, each growing from its own inner point
        cord(f, line[a:b + 1], 5.0, 3.6, "road", step=8.6, toward=lambda p: F, fill=0.97, root=True)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "SameAgain": (same_again, "a heart lying on its side, a round bud on its nose with a needle in front, and smaller buds all round the edge carrying buds of their own",
        "Go in as far as you like. It will be there before you. Each element is its own plant."),
    "RedTide": (red_tide, "three round cushions with fat rims and a dent in both faces, tumbling past each other",
        "Once round takes a minute. They have never asked where they are going. Each element is its own plant."),
    "VenusRose": (venus_rose, "one unbroken line that comes in close five times, turns a small loop and swings out again, making five petals round an open middle",
        "Eight years to draw, and it lands on its own beginning. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
