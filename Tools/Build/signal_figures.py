#!/usr/bin/env python3
"""All that can still be reached from here, a ray of light inside a drop of rain, and the oldest wheel there is (FigureFlora).

    python3 Tools/Build/signal_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from primer_figures import F, X, Y, ribbon, smooth, spot
from passing_figures import turned
from wild_figures import ROOM
import world as W

np = W.np


def from_here():
    """Everywhere a flash of light could have come from to be here now, and everywhere it can still get to: two cones, one on the other, point to point, with a flat floor between them that is this moment, and one wandering path that comes up through the lower cone and goes on through the upper. The crystal is here and now, where the points meet."""
    f = Figure()
    lean = W.unit(Y * 0.93 + F * 0.37)
    side = W.unit(np.cross(X, lean))
    for u in np.arange(-88.0, 89.0, 11.0):          # this moment
        for v in np.arange(-55.0, 56.0, 11.0):
            if math.hypot(u, v) < 15.0:
                continue
            f.plate(X * u + side * v, lean, X, (10.2, 3.0, 10.2), "now", root=math.hypot(u, v) < 17.0)
    for s in (1.0, -1.0):
        for i in range(12):          # the rays
            a = (i + 0.5) * TAU / 12
            o = X * math.cos(a) + side * math.sin(a)
            d = W.unit(o * 0.66 + lean * s)
            for k in range(10):
                p = d * (19.0 + 11.4 * k)
                f.plate(p, W.unit(o - d * float(o @ d)), d, (5.4 if k < 2 else 6.8, 3.0, 10.8), "light", root=k == 0 and i % 3 == 0)
        for h in (52.0, 104.0):          # as far as it has got
            r = h * 0.66
            n = round(TAU * r / 10.4)
            for i in range(n):
                a = i * TAU / n
                o = X * math.cos(a) + side * math.sin(a)
                f.plate(o * r + lean * s * h, o, X * -math.sin(a) + side * math.cos(a), (5.4, 3.0, TAU * r / n * 0.94), "light")
    for s in (1.0, -1.0):          # somebody's path
        last = None
        for q in np.linspace(0.0, 1.0, 11):
            p = lean * s * (17.0 + 100.0 * q) + X * (15.0 * math.sin(q * 5.2) * q ** 0.5) + side * (9.0 * math.sin(q * 4.0))
            if last is not None:
                d = p - last
                f.plate((p + last) / 2, W.unit(np.cross(d, side)), W.unit(d), (6.6, 6.6, float(np.linalg.norm(d)) * 0.92), "path", root=q < 0.15)
            last = p
    return f.finish(13.0, heart=ROOM)


def inside_a_drop():
    """Why there is a rainbow: one ray of sunlight goes into a round drop of rain, bends as it enters, strikes the back of the drop, turns round, and bends again on the way out, each colour by a little more than the last, so that what went in as one line comes out as a fan. The crystal is in the middle of the drop."""
    f = Figure()
    R = 64.0
    n = round(TAU * R / 10.0)
    for z in (-11.0, 0.0, 11.0):          # the drop
        r = R if z == 0.0 else R - 2.0
        for i in range(n):
            a = (i + 0.5 * (z != 0.0)) * TAU / n
            o = X * math.cos(a) + Y * math.sin(a)
            f.plate(o * r + F * z, W.unit(o + F * z * 0.02), X * -math.sin(a) + Y * math.cos(a), (10.0, 3.0, TAU * r / n * 0.94), "drop")
    into = 127.0
    at = lambda a, r=R - 3.0: np.array([r * math.cos(math.radians(a)), r * math.sin(math.radians(a))])
    p1 = at(into, R + 3.0)
    ribbon(f, np.linspace(p1 + np.array([-92.0, 0.0]), p1, 20), (0.0,), 7.0, 7.0, "sunlight", step=10.0)
    for j, r in enumerate((33.0, 36.0, 39.0, 42.0)):          # the colours
        a2 = into - (180.0 - 2 * r)
        a3 = a2 - (180.0 - 2 * r)
        turn = math.radians(-(180.0 + 2 * 53.0 - 4 * r))
        z = 7.5 - 5.0 * j
        if j in (0, 3):
            ribbon(f, np.linspace(at(into), at(a2), 24), (0.0,), 5.0, 4.0, "colour", step=9.6, root=True)
            ribbon(f, np.linspace(at(a2), at(a3), 24), (0.0,), 5.0, 4.0, "colour", step=9.6)
        out = at(a3, R + 3.0)
        ribbon(f, np.linspace(out, out + np.array([math.cos(turn), math.sin(turn)]) * 88.0, 20), (0.0,), 6.0, 5.0, "colour", step=9.6)
    return f.finish(13.0, heart=ROOM)


def oldest_wheel():
    """The oldest wheel there is, and one of the smallest: rings set in the two skins of a bacterium, turned by nothing but the leak of charge through the wall, with a bent hook on the top and a long corkscrew tail that pushes the whole creature along. The crystal is on the axle, between the rings."""
    f = Figure()
    for y, part, gap in ((26.0, "outer skin", 25.0), (-24.0, "inner skin", 31.0)):          # the skins, each two layers
        for dy in (4.6, -4.6):
            for u in np.arange(-93.0, 94.0, 9.8):
                for v in np.arange(-24.5, 25.0, 9.8):
                    if math.hypot(u, v) < gap or (dy < 0 and v < 24.0 and abs(u) < 92.0):
                        continue
                    f.plate(spot(u, y + dy, v), Y, X, (9.0, 5.6, 9.0), part)
    for y0, y1, r, part in ((19.0, 33.0, 19.0, "ring"), (-31.0, -17.0, 25.0, "ring"), (-54.0, -38.0, 30.0, "drive ring")):          # the wheels
        turned(f, [(0.0, r), (y1 - y0, r)], Y, Y * y0, part, thick=5.0, tile=8.6)
    for k in range(5):          # spokes tie the wheels to the axle
        a = (k + 0.5) * TAU / 5
        o = X * math.cos(a) + F * math.sin(a)
        for y, r in ((26.0, 19.0), (-24.0, 25.0), (-46.0, 30.0)):
            for q in np.arange(9.0, r - 3.0, 8.0):
                f.plate(o * q + Y * y, Y, o, (4.0, 3.0, 7.4), "axle", root=y > -30.0 and q == 9.0)
    turned(f, [(0.0, 5.0), (9.0, 5.0), (18.0, 5.0), (27.0, 5.0)], Y, Y * -53.0, "axle", tile=8.0)
    turned(f, [(0.0, 5.0), (9.0, 5.0), (18.0, 5.0), (27.0, 5.5)], Y, Y * 19.0, "axle", tile=8.0)
    hook = smooth([(0.0, 46.0), (1.0, 58.0), (8.0, 69.0), (20.0, 74.0)], closed=False, passes=3)
    ribbon(f, hook, (-4.0, 4.0), 9.0, 7.0, "hook", step=8.6)
    head = W.unit(X * 0.96 + Y * 0.28)
    e1 = W.unit(Y - head * float(Y @ head))
    start = X * 24.0 + Y * 74.0
    last = None
    for q in np.linspace(0.0, 1.0, 30):          # the tail
        a = q * TAU * 2.6
        w = 17.0 * min(1.0, q * 5.0)
        p = start + head * (112.0 * q) + (e1 * math.sin(a) + F * math.cos(a) * 0.8) * w
        if last is not None:
            d = p - last
            u = W.unit(d)
            f.plate((p + last) / 2, W.unit(F - u * float(F @ u)), u, (7.4, 7.4, float(np.linalg.norm(d)) * 0.92), "tail")
        last = p
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "FromHere": (from_here, "two open cones point to point, one up and one down, a flat floor of tiles where they meet, and one wandering line that runs through both",
        "Everything outside the cone is none of your business yet. Each element is its own plant."),
    "InsideADrop": (inside_a_drop, "a round hoop with one straight line going in, turning at the back wall, and coming out below as a spread fan of lines",
        "It went in white and changed its mind. Each element is its own plant."),
    "OldestWheel": (oldest_wheel, "rings on one axle set through two flat skins, a bent hook on top and a long corkscrew tail",
        "It was turning long before anybody thought of it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
