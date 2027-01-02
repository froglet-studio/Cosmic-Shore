#!/usr/bin/env python3
"""Side by side: an alligator and a crocodile, a butterfly and a moth, and four tracks in the snow."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * x + UP * y + NEAR * z


def two_grins():
    """An alligator and a crocodile side by side, heads up, seen from above: one with a broad snout as round as a spade and no teeth showing, the other with a narrow snout like a wedge and a row of teeth outside its lips, both plated down the back with a long keeled tail."""
    f = Figure()

    def back(x0, widths, tooth):
        """A body from above: rows across it, arched, with ridged plates."""
        ys = [(104.0, widths[0] * 0.45), (97.0, widths[0]), (92.0, widths[1]), (76.0, widths[2]), (60.0, widths[3]), (46.0, widths[4]), (38.0, 13.0), (22.0, 17.0), (0.0, 20.0), (-22.0, 17.0), (-36.0, 12.0), (-60.0, 9.0), (-88.0, 6.4), (-116.0, 4.0), (-134.0, 2.0)]
        Y = [-a for a, b in ys]
        R = [b for a, b in ys]
        bend = lambda y: 0.0 if y > -30.0 else 9.0 * math.sin((-30.0 - y) * 0.042)
        n = 36
        for i in range(n):
            y = 101.0 - 233.0 * (i + 0.5) / n
            r = float(np.interp(-y, Y, R))
            m = max(1, int(round(2.05 * r / 6.6)))
            for k in range(m):
                u = (k + 0.5) / m * 2.0 - 1.0
                z = 0.62 * r * math.sqrt(max(0.0, 1.0 - u * u))
                hd = y > 46.0
                if hd and 54.0 < y < 66.0 and 0.30 < abs(u) < 0.66:
                    continue                                     # the eyes stand here
                ridge = 2.6 if (not hd and k % 2 == i % 2) else 0.0
                f.plate(at(x0 + bend(y) + u * r, y, (z if not hd else z * 0.8) + ridge), W.unit(NEAR + RIGHT * u * 0.9), UP, (2.05 * r / m * 0.92, 3.4 + ridge * 0.5, 233.0 / n * 0.92), "head" if hd else "scute")
        for g in (-1.0, 1.0):
            r60 = float(np.interp(-60.0, Y, R))
            shell(f, at(x0 + 0.48 * r60 * g, 60.0, 10.0), NEAR, RIGHT, UP, 5.4, 4.6, 5.4, 4, 9, "eye", thick=2.4)
            shell(f, at(x0 + 3.4 * g, 98.0, 7.0), NEAR, RIGHT, UP, 3.4, 2.6, 3.0, 3, 6, "nostril", thick=2.0)
            for y, d in ((26.0, 1.0), (-24.0, -1.0)):
                r = at(x0 + 15.0 * g, y, 2.0)
                q = r + at(15.0 * g, 6.0 * d)
                w = q + at(5.0 * g, 14.0 * d)
                string(f, [r, q, w], [9.0, 7.4, 6.0], 0.9, "leg", step=5.6)
                for k in range(4):
                    v = W.unit(UP * d + RIGHT * (0.55 * (k - 1.5) + 0.2 * g))
                    f.plate(w + v * 6.4, NEAR, v, (2.8, 2.6, 8.4), "toe")
            if tooth:
                for k in range(9):
                    y = 99.0 - 5.6 * k
                    r = float(np.interp(-y, Y, R))
                    f.plate(at(x0 + (r + 3.6) * g, y, 1.0), NEAR, W.unit(RIGHT * g + UP * 0.2), (2.8, 2.6, 6.4 if k != 3 else 8.4), "tooth")
        for k in range(9):                                       # the keel of the tail
            y = -46.0 - 9.0 * k
            f.plate(at(x0 + bend(y), y, 0.62 * float(np.interp(-y, Y, R)) + 6.0), RIGHT, UP, (6.0, 2.4, 7.4), "keel")
    back(-46.0, (11.0, 15.4, 16.4, 17.0, 19.0), False)
    back(46.0, (4.6, 7.4, 8.4, 11.4, 17.0), True)
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


def day_and_night():
    """A butterfly and a moth: above, the butterfly at rest on a flower with its wings shut upright over its back and a knob on the end of each feeler; below, the moth flat on a leaf with its wings spread like a cloak, a fat furred body and feelers like two combs."""
    f = Figure()

    def wing(o, out, back, edge, part, holes=(), lift=0.0, nn=None, step=7.0):
        """A flat wing drawn on a grid: out and back its two directions, edge a closed outline in them."""
        from math import floor
        xs, ys = [p[0] for p in edge], [p[1] for p in edge]
        nn = W.unit(np.cross(out, back)) if nn is None else nn

        def inside(x, y):
            c = False
            j = len(edge) - 1
            for i in range(len(edge)):
                (x0, y0), (x1, y1) = edge[i], edge[j]
                if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                    c = not c
                j = i
            return c
        for i in range(int(floor(min(xs) / step)), int(max(xs) / step) + 1):
            for k in range(int(floor(min(ys) / step)), int(max(ys) / step) + 1):
                x, y = (i + 0.5) * step, (k + 0.5) * step
                if inside(x, y) and not any(math.hypot(x - a, y - b) < r for a, b, r in holes):
                    f.plate(o + out * x + back * y + nn * lift * (x * 0.03 + 0.2 * (k % 2)), nn, out, (step * 0.92, 2.4, step * 0.92), part)
    o = at(4.0, 52.0)                                            # the butterfly, side on, looking right
    d, u = W.unit(RIGHT * 0.96 + UP * 0.28), W.unit(UP * 0.96 - RIGHT * 0.28)
    body(f, [o - d * 30.0, o - d * 12.0, o + d * 6.0, o + d * 17.0], [2.8, 5.0, 6.4, 5.0], [2.8, 4.6, 6.0, 5.0], 9, 9, "butterfly", thick=2.4)
    shell(f, o + d * 22.0, d, u, NEAR, 5.4, 5.4, 5.4, 4, 9, "butterfly", thick=2.4)
    for z in (-3.0, 3.0):
        ps = [o + d * 25.0 + u * 4.0 + NEAR * z, o + d * 34.0 + u * 17.0 + NEAR * z * 2.0, o + d * 45.0 + u * 27.0 + NEAR * z * 2.6]
        string(f, ps, [2.2, 2.0, 2.0], 0.95, "feeler", step=5.4)
        shell(f, ps[-1] + d * 3.0 + u * 2.0, d, u, NEAR, 3.6, 3.0, 3.0, 3, 6, "knob", thick=2.0)
        for x in (-2.0, 6.0, 13.0):
            string(f, [o + d * x - u * 6.0 + NEAR * z, o + d * (x + 4.0) - u * 14.0 + NEAR * z * 2.0, o + d * (x + 2.0) - u * 21.0 + NEAR * z * 2.0], [2.4, 2.0, 1.8], 0.9, "leg", step=5.0)
    fore = [(10.0, 9.0), (24.0, 28.0), (32.0, 54.0), (27.0, 68.0), (12.0, 60.0), (-3.0, 36.0), (-1.0, 9.0)]
    hind = [(-7.0, 9.0), (-11.0, 36.0), (-20.0, 48.0), (-42.0, 42.0), (-50.0, 24.0), (-38.0, 8.0), (-16.0, 2.0)]
    for z in (-3.4, 3.4):                                        # shut, so the two sides lie together
        s = 1.0 if z > 0 else -1.0
        wing(o + NEAR * z, d, u, fore, "wing", holes=((18.0, 46.0, 5.0),), nn=NEAR * s, step=5.6)
        wing(o + NEAR * z, d, u, hind, "wing", holes=((-28.0, 28.0, 6.0),), nn=NEAR * s, step=5.6)
    h = at(8.0, 24.0)                                            # its flower
    for k in range(12):
        a = TAU * k / 12
        v = W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a) + UP * 0.10)
        for i in range(2):
            f.plate(h + v * (11.0 + 9.4 * i), W.unit(UP - v * 0.1), v, (6.0 + 1.6 * i, 2.4, 9.0), "petal")
    shell(f, h + UP * 2.0, UP, RIGHT, NEAR, 4.0, 7.4, 7.4, 3, 9, "eye", thick=2.4)
    string(f, [h - UP * 3.0, h - UP * 16.0 + RIGHT * 2.0, h - UP * 30.0 + RIGHT * 1.0], [3.6, 3.4, 3.4], 0.95, "stem", step=5.4)
    tilt = 0.40                                                  # the moth, from above, tipped toward us
    N = W.unit(NEAR * math.cos(tilt) + UP * math.sin(tilt))
    V = W.unit(UP * math.cos(tilt) - NEAR * math.sin(tilt))
    m = at(0.0, -72.0, 10.0)
    for i in range(12):                                          # its fat furred body
        t = (i + 0.5) / 12
        r = float(np.interp(t, [0, 0.12, 0.30, 0.50, 0.80, 1.0], [6.0, 10.0, 12.4, 10.4, 8.6, 3.0]))
        q = m + V * (32.0 - 66.0 * t)
        for k in range(max(7, int(math.pi * r / 4.6))):
            n = max(7, int(math.pi * r / 4.6))
            b = math.pi * (k + 0.5) / n
            uu = RIGHT * math.cos(b) + N * math.sin(b)
            f.plate(q + uu * r, W.unit(uu + V * 0.4), W.unit(-V + uu * 0.34), (math.pi * r / n * 0.9, 2.4, 7.0), "fur")
    for g in (-1.0, 1.0):
        out = RIGHT * g
        fw = [(9.0, 22.0), (34.0, 38.0), (66.0, 40.0), (76.0, 31.0), (62.0, 6.0), (36.0, -7.0), (10.0, -2.0)]
        hw = [(9.0, -4.0), (34.0, -9.0), (58.0, 1.0), (58.0, -20.0), (44.0, -40.0), (24.0, -42.0), (9.0, -22.0)]
        wing(m, out, V, fw, "wing", holes=((43.0, 18.0, 6.4),), nn=N, step=5.8)
        wing(m - N * 4.0, out, V, hw, "wing", holes=((34.0, -24.0, 6.0),), nn=N, step=5.8)
        ps = [m + V * 36.0 + out * 4.0, m + V * 49.0 + out * 13.0, m + V * 58.0 + out * 26.0]
        string(f, ps, [2.8, 2.6, 2.0], 0.95, "comb", step=5.0)
        for k in range(6):
            t = (k + 0.6) / 6 * 2
            j = min(int(t), 1)
            p = ps[j] * (1 - t + j) + ps[j + 1] * (t - j)
            v = W.unit(ps[j + 1] - ps[j])
            e = W.unit(np.cross(N, v))
            for s in (-1.0, 1.0):
                L = 10.0 - 1.1 * k
                f.plate(p + (e * s + v * 0.35) * (1.6 + L * 0.5), N, W.unit(e * s + v * 0.35), (2.2, 1.8, L), "comb")
    lit(f, clear=18.0, far=165.0)
    return f.finish(38.0, heart=8.0)


def who_went_by():
    """Four slabs of snow, each with the tracks of somebody who has gone: a bear's broad foot with five toes and five claws, a deer's two split drops, a hare's two long feet before two small ones, and a heron's thin three toes and a spur."""
    f = Figure()
    S = 54.0

    def oval(cx, cy, rx, ry, a=0.0):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        return lambda x, y: (((x - cx) * ca + (y - cy) * sa) / rx) ** 2 + ((-(x - cx) * sa + (y - cy) * ca) / ry) ** 2 < 1.0

    def bar(x0, y0, x1, y1, w0, w1):
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy

        def inside(x, y):
            t = ((x - x0) * dx + (y - y0) * dy) / L2
            return -0.04 < t < 1.04 and abs((x - x0) * dy - (y - y0) * dx) / math.sqrt(L2) < w0 + (w1 - w0) * min(1.0, max(0.0, t))
        return inside

    def slab(o, right, up, holes, step=4.7):
        n = W.unit(np.cross(right, up))
        n = n if n @ NEAR > 0 else -n
        m = int(S / step)
        for i in range(-m, m + 1):
            for k in range(-m, m + 1):
                x, y = i * step, k * step
                if max(abs(x), abs(y)) > S - 2.0:
                    continue
                if any(h(x, y) for h in holes):
                    continue
                f.plate(o + right * x + up * y + n * 1.6 * math.sin(0.5 * i + 0.3 * k), n, up, (step * 0.93, 4.0, step * 0.93), "snow")
    bear = [oval(0.0, -14.0, 25.0, 15.0), oval(0.0, -27.0, 15.0, 15.0)]
    for k, (x, y) in enumerate(((-25.0, 9.0), (-13.5, 16.5), (0.0, 19.0), (13.5, 16.5), (25.0, 9.0))):
        bear += [oval(x, y, 4.9, 6.4), bar(x * 1.10, y + 12.0, x * 1.20, y + 21.0, 2.7, 2.2)]
    deer = []
    for cx, cy in ((-15.0, 21.0), (15.0, -21.0)):
        for g in (-1.0, 1.0):
            deer += [oval(cx + 7.4 * g, cy - 4.0, 5.2, 13.0, -6.0 * g), bar(cx + 5.4 * g, cy + 4.0, cx + 3.4 * g, cy + 19.0, 4.4, 2.2)]
    hare = [oval(-17.0, 20.0, 6.6, 18.0, 5.0), oval(17.0, 20.0, 6.6, 18.0, -5.0), oval(-3.0, -13.0, 6.0, 8.4), oval(4.0, -36.0, 6.0, 8.4)]
    heron = [bar(0.0, -13.0, 0.0, 42.0, 3.3, 2.7), bar(0.0, -13.0, -33.0, 27.0, 3.5, 2.9), bar(0.0, -13.0, 33.0, 27.0, 3.5, 2.9), bar(0.0, -13.0, 9.0, -43.0, 3.3, 2.7), oval(0.0, -13.0, 6.4, 6.4)]
    for o, holes, a in ((at(-62.0, 62.0), bear, 5.0), (at(62.0, 62.0), deer, -5.0), (at(-62.0, -62.0), hare, 5.0), (at(62.0, -62.0), heron, -5.0)):
        r = math.radians(a)
        slab(o, W.unit(RIGHT * math.cos(r) + NEAR * math.sin(r)), UP, holes)
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoGrins": (two_grins, "two long plated things side by side, one with a spade for a face, one with a wedge and its teeth outside",
        "One you see later, one you see in a while. Each element is its own plant."),
    "DayAndNight": (day_and_night, "one with its hands folded over its back on a flower, one with its cloak spread on the dark, and the feelers of each to tell them by",
        "They share a garden and have never met. Each element is its own plant."),
    "WhoWentBy": (who_went_by, "four white squares with holes in them: a broad one with five claws, two split drops, two long before two short, and a thin arrow",
        "The page is read in the morning and rubbed out by noon. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
