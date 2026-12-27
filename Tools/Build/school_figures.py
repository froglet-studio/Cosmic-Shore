#!/usr/bin/env python3
"""A leaning world at four times of its year, a world that takes equal shares of its ring in equal times, and light brought to a point (FigureFlora).

    python3 Tools/Build/school_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from anatomy_figures import bar
from flora_figure import TAU, Figure
from orbit_figures import globe
from primer_figures import F, X, Y, ribbon, spot
from wild_figures import ROOM
import world as W

np = W.np


def hoop(f, c, axis, r, wide, thick, part, step=9.0, root=False, skip=None):
    """A flat ring of pieces about an axis."""
    e1 = W.unit(np.cross(axis, F + X * 0.13))
    e2 = np.cross(axis, e1)
    n = max(6, round(TAU * r / step))
    for i in range(n):
        a = (i + 0.5) * TAU / n
        o = e1 * math.cos(a) + e2 * math.sin(a)
        p = c + o * r
        if skip and skip(p):
            continue
        f.plate(p, o, np.cross(axis, o), (wide, thick, TAU * r / n * 0.93), part, root=root and i % 4 == 0)


def four_leans():
    """Why there is a summer: a sun in the middle and one world drawn at four places round its ring, always leaning the same way, so that one end of it is toward the sun here and away from it there. Each has its belt and a pole through it. The crystal is in the sun."""
    f = Figure()
    up = W.unit(Y * 0.80 + F * 0.60)
    e2 = W.unit(np.cross(X, up))
    globe(f, up * 0.0, 21.0, "sun", up, skip=lambda d: float(d @ F) > 0.86, root=True)
    lean = W.unit(up * math.cos(0.44) + X * math.sin(0.44))
    long, short, r = 104.0, 92.0, 15.0
    places = [X * long * math.cos(a) + e2 * short * math.sin(a) for a in (0.0, TAU / 4, TAU / 2, 3 * TAU / 4)]
    n = 66
    for i in range(n):          # the ring they ride
        a = (i + 0.5) * TAU / n
        p = X * long * math.cos(a) + e2 * short * math.sin(a)
        if min(float(np.linalg.norm(p - c)) for c in places) < r + 5.5:
            continue
        f.plate(p, up, W.unit(-X * long * math.sin(a) + e2 * short * math.cos(a)), (3.4, 2.6, 8.8), "ring")
    for k, c in enumerate(places):
        globe(f, c, r, "world", lean)
        hoop(f, c, lean, r + 4.4, 4.0, 2.6, "belt", step=8.8)
        for s in (-1.0, 1.0):
            bar(f, c + lean * s * (r + 3.0), c + lean * s * (r + 20.0), 3.8, 3.8, "pole", step=8.5, face=F)
        d = W.unit(c)          # a line of light, which also holds the ring
        gap = float(np.linalg.norm(c))
        for q in np.arange(28.0, gap - r - 4.0, 10.5):
            f.plate(d * q, W.unit(np.cross(d, up)), d, (2.0, 2.0, 5.0), "light")
    return f.finish(13.0, heart=ROOM)


def equal_shares():
    """How a world keeps time on a ring that is not round: near its sun it hurries and far from it dawdles, and a line from the sun to the world sweeps out the same room every month. Two such months are filled in, a short fat one and a long thin one. The crystal is over the long one."""
    f = Figure()
    a, c = 94.0, 50.0
    b = math.sqrt(a * a - c * c)
    lift = -36.0
    sun = np.array([c, lift])

    def on(t):          # a place on the ring
        return np.array([a * math.cos(t), lift + b * math.sin(t)])
    run = np.array([on(t) for t in np.linspace(0.0, TAU, 200)])
    ribbon(f, run, (0.0,), 8.0, 3.6, "ring", step=8.8, root=False)

    def room(t0, t1):
        p = np.array([on(t) - sun for t in np.linspace(t0, t1, 60)])
        return abs(float(np.sum(p[:-1, 0] * p[1:, 1] - p[:-1, 1] * p[1:, 0]))) / 2
    near = room(-0.62, 0.62)
    w = 0.05
    while room(math.pi - w, math.pi + w) < near:
        w += 0.005
    for t0, t1 in ((-0.62, 0.62), (math.pi - w, math.pi + w)):
        edges = [on(t0), on(t1)]
        for e in edges:
            d = (e - sun) / float(np.linalg.norm(e - sun))
            p, q = sun + d * 14.0, e - d * 5.0
            bar(f, spot(p[0], p[1], 0.0), spot(q[0], q[1], 0.0), 4.4, 4.4, "sweep", step=8.8)
        far = max(float(np.linalg.norm(e - sun)) for e in edges)
        for s in np.arange(20.0, far, 7.4):          # filled with slats
            lo, hi = (e - sun for e in edges)
            p, q = (v / float(np.linalg.norm(v)) * s for v in (lo, hi))
            gap = float(np.linalg.norm(q - p))
            if gap < 9.0:
                continue
            m = max(1, round((gap - 4.0) / 9.6))
            for i in range(m):
                z = sun + p + (q - p) * (2.0 + (gap - 4.0) * (i + 0.5) / m) / gap
                limit = 1.0 - ((z[0] / a) ** 2 + ((z[1] - lift) / b) ** 2)
                if limit < 0.09:
                    continue
                f.plate(spot(z[0], z[1], -1.0), F, X * (q - p)[0] / gap + Y * (q - p)[1] / gap, (6.8, 2.6, (gap - 4.0) / m * 0.95), "month", root=abs(z[0]) < 12.0)
    globe(f, spot(sun[0], sun[1], 0.0), 10.0, "sun", Y)
    w0 = on(2.0)
    globe(f, spot(w0[0], w0[1], 0.0), 8.0, "world", Y)
    return f.finish(13.0, heart=ROOM)


def to_a_point():
    """Light brought to a point: five rays come in side by side, go through a bulging glass, lean together, meet, cross and part again. The crystal is where they meet."""
    f = Figure()
    glass, tall = -60.0, 46.0

    def bulge(r):
        return 13.0 * (1.0 - (r / tall) ** 2)
    for s in (-1.0, 1.0):          # the glass, in rings on both faces
        for r in (6.0, 15.0, 24.0, 33.0, 42.0):
            c = X * (glass + s * bulge(r))
            tilt = math.atan(2 * 13.0 * r / tall ** 2)
            n = max(6, round(TAU * r / 9.0))
            for i in range(n):
                q = (i + 0.5) * TAU / n
                o = Y * math.cos(q) + F * math.sin(q)
                f.plate(c + o * r, W.unit(X * s * math.cos(tilt) + o * math.sin(tilt)), np.cross(X, o), (8.0, 2.6, TAU * r / n * 0.93), "glass")
    for v in (-34.0, -17.0, 0.0, 17.0, 34.0):
        p = Y * v + X * glass
        bar(f, Y * v + X * (glass - 52.0), p - X * (bulge(abs(v)) + 3.5), 4.0, 4.0, "ray", step=9.4)
        d = W.unit(-p)
        clear = 13.0 if v == 0.0 else 17.0
        bar(f, d * -clear, p + d * (bulge(abs(v)) + 5.0), 4.0, 4.0, "ray", step=9.4, root=v == 0.0)
        bar(f, d * clear, d * 88.0, 4.0, 4.0, "ray", step=9.4, root=True)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "FourLeans": (four_leans, "a sun in the middle of a ring with one small world at each quarter of it, each with a pole through it and every pole leaning the same way",
        "It never straightens up. That is all a summer is. Each element is its own plant."),
    "EqualShares": (equal_shares, "a long ring with a sun set off its middle, and two slices filled in from the sun to the ring, one short and fat and one long and thin",
        "Hurry when you are near, dawdle when you are far, and it comes out even. Each element is its own plant."),
    "ToAPoint": (to_a_point, "five straight rays side by side, a glass bulging on both faces, and the rays leaning together beyond it, crossing and parting",
        "Everything in here is aimed at you. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
