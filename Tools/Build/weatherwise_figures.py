#!/usr/bin/env python3
"""A pine cone in two weathers, a crab out of its shell, and a mouthful on its way."""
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
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


def chain(f, pts, w0, w1, part, thick=4.0, step=5.6, z=0.0):
    """A limb along a line of points, thinning from w0 to w1."""
    P = [at(p[0], p[1], p[2] if len(p) > 2 else z) for p in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    T, n = sum(L), max(1, round(sum(L) / step))
    for i in range(n):
        s, k = T * (i + 0.5) / n, 0
        while k < len(L) - 1 and s > L[k]:
            s -= L[k]
            k += 1
        d = W.unit(P[k + 1] - P[k])
        q = (i + 0.5) / n
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n * 0.92), part)


def outline(spine, left, right):
    """A closed outline round a spine drawn from the top down, so far out to its left and so far to its right."""
    P = np.array(spine, float)
    a, b = [], []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = np.array([d[1], -d[0]])                                      # left of the way down
        a.append(tuple(P[i] + n * left[i]))
        b.append(tuple(P[i] - n * right[i]))
    return tuple(a + b[::-1])


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def ball(f, x, y, r, part, thick=3.0):
    shell(f, at(x, y), UP, RIGHT, NEAR, r, r, r, max(4, round(r / 1.9)), max(7, round(r * 1.05)), part, thick=thick)


def ray(f, a, b, part="light", w=2.4, gap=9.0):
    """A dashed line from a to b."""
    a, b = at(*a), at(*b)
    d = b - a
    L = float(np.linalg.norm(d))
    n = max(1, round(L / gap))
    for i in range(n):
        f.plate(a + d * (i + 0.5) / n, NEAR, W.unit(d), (w, 2.4, L / n * 0.72), part)


def drop(f, x, y, k):
    shape(f, ((0, 12), (3.4, 5), (6, -1), (5, -5.4), (0, -7.4), (-5, -5.4), (-6, -1), (-3.4, 5)), x, y, k, "drop", 5.0, 3.0, (), 1.0)


def sun(f, x, y, r, rays=10):
    orb(f, x, y, 0.0, r, "sun", 3.4)
    for i in range(rays):
        u = at(math.cos(TAU * i / rays), math.sin(TAU * i / rays))
        bar(f, at(x, y) + u * (r + 4.0), at(x, y) + u * (r + 12.0), 3.0, 3.0, "sunray", 7.4)


def dry_or_wet():
    """A pine cone tells the weather, in two pictures side by side, each cone hung from a needled twig: left, under a cloud and in the rain, its scales shut tight as a fish; right, under the sun, every scale held out and winged seeds dropping from under them."""
    f = Figure()
    for s in (-1.0, 1.0):
        X = 46.0 * s
        chain(f, ((X - 40.0 * s, 54.0, 0.0), (X - 12.0 * s, 48.0, 0.0), (X + 14.0 * s, 47.0, 0.0), (X + 38.0 * s, 53.0, 0.0)), 5.0, 4.0, "twig", 5.0, 7.0)
        for q, a in ((-30.0, 1.0), (-22.0, 1.35), (28.0, 1.1), (34.0, 0.6), (30.0, -0.5), (-32.0, -1.0), (36.0, 0.05)):   # needles
            u = W.unit(at(s * math.cos(a), math.sin(a)))
            bar(f, at(X + q * s, 50.0) + u * 4.0, at(X + q * s, 50.0) + u * 21.0, 2.0, 2.0, "needle", 8.0)
        orb(f, X, 38.0, 0.0, 5.0, "stalk", 3.0)
        n = 9 if s < 0.0 else 7
        for row in range(n):                                             # scales in rings, big end up
            q = row / (n - 1)
            y = 28.0 - 78.0 * q
            r = 17.0 * math.sin(math.pi * (0.24 + 0.70 * q)) ** 0.8
            m = max(5, int(round(TAU * r / (10.5 if s < 0.0 else 12.5))))
            for i in range(m):
                a = TAU * (i + 0.5 * (row % 2)) / m
                o = at(math.sin(a), 0.0, math.cos(a))
                if s < 0.0:
                    d = W.unit(-UP + o * 0.12)
                    f.plate(at(X, y) + o * r, W.unit(np.cross(d, np.cross(o, d))), d, (min(12.0, TAU * r / m * 0.96), 3.4, 9.0), "scale")
                else:
                    d = W.unit(o - UP * 0.35 + UP * 0.9 * (q - 0.35))
                    f.plate(at(X, y) + o * (r * 0.95 + 6.0), W.unit(np.cross(d, np.cross(UP, d))), d, (min(11.0, TAU * (r + 8.0) / m * 0.8), 3.4, 16.0), "scale")
    for x, y, r in ((-72.0, 86.0, 11.0), (-56.0, 93.0, 14.0), (-37.0, 91.0, 13.0), (-22.0, 85.0, 10.0)):
        orb(f, x, y, 0.0, r, "cloud", 4.0)
    for x, y in ((-84.0, 26.0), (-76.0, -8.0), (-88.0, -40.0), (-15.0, -28.0), (-72.0, -66.0), (-22.0, -62.0)):
        drop(f, x, y, 1.2)
    sun(f, 50.0, 90.0, 12.0)
    for x, y, a in ((22.0, -66.0, -0.5), (42.0, -84.0, 0.6), (62.0, -76.0, -0.8), (86.0, -56.0, 0.4)):
        u = W.unit(at(math.sin(a), math.cos(a)))
        orb(f, x, y, 0.0, 3.6, "seed", 2.6)
        for i, w in enumerate((5.4, 7.0, 5.0)):
            f.plate(at(x, y) + u * (6.6 + 5.4 * i), NEAR, u, (w, 2.4, 5.2), "wing")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def comes_out_soft():
    """How a crab grows, in three pictures seen from above, two over two: a crab at home in its hard shell; the shell split along the back edge and the crab backing out of it; and the crab, half as big again, beside its empty old shell."""
    f = Figure()

    def crab(cx, cy, k, part, claws=1.0, hollow=False, legs=True):
        body = ((-20, 2), (-17, 10), (-9, 14), (0, 15), (9, 14), (17, 10), (20, 2), (14, -8), (6, -12), (-6, -12), (-14, -8))
        if hollow:
            pts = [(cx + k * x, cy + k * y) for x, y in body]
            for p, q in zip(pts, pts[1:] + pts[:1]):
                bar(f, at(*p), at(*q), 4.0, 5.0, part, 5.4)
        else:
            shape(f, body, cx, cy, k, part, 10.0 * k, 4.8, (), 1.0)
        for s in (-1.0, 1.0):
            bar(f, at(cx + 5.0 * k * s, cy + 15.0 * k), at(cx + 6.0 * k * s, cy + 21.0 * k), 2.6, 2.6, "eyestalk", 6.0)
            if not hollow:
                f.plate(at(cx + 6.4 * k * s, cy + 23.0 * k), NEAR, UP, (4.4, 4.0, 4.0), "eye")
            if legs:
                for i, (a, l) in enumerate(((0.25, 21.0), (-0.1, 23.0), (-0.45, 22.0), (-0.85, 19.0))):
                    p = at(cx + s * k * (18.0 - 2.4 * i), cy + k * (1.0 - 3.4 * i))
                    u = at(s * math.cos(a), math.sin(a))
                    m = p + u * l * 0.5 * k + UP * 3.0 * k
                    e = p + u * l * k - UP * 4.0 * k
                    bar(f, p, m, 3.4 * k, 3.0, "leg", 6.4)
                    bar(f, m, e, 2.6 * k, 2.6, "leg", 6.4)
            c = claws
            q = at(cx + 24.0 * k * s, cy + 19.0 * k * c)
            bar(f, at(cx + 16.0 * k * s, cy + 9.0 * k), q, 5.0 * k, 4.4, "arm", 6.0)
            u = W.unit(at(-0.35 * s, 1.0))
            e = np.cross(u, NEAR)
            for i, w in enumerate((8.0, 9.0)):
                f.plate(q + u * k * (3.0 + 5.4 * i), NEAR, u, (w * k, 5.0, 5.2 * k), "claw")
            for g in (-1.0, 1.0):
                f.plate(q + u * 15.5 * k + e * 2.9 * g * k, NEAR, W.unit(u - e * 0.15 * g), (3.0 * k, 4.0, 8.0 * k), "claw")
    crab(-58.0, 34.0, 0.9, "crab")
    crab(48.0, 52.0, 0.9, "old", hollow=True, legs=True)
    crab(48.0, 30.0, 0.84, "crab", claws=0.2, legs=False)
    crab(-52.0, -44.0, 0.9, "old", hollow=True)
    crab(44.0, -56.0, 1.3, "crab")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def one_way_in():
    """How a mouthful gets down, in three pictures side by side, each a soft pipe cut open down its length with a round lump of food in it: high up with the pipe squeezed shut above the lump, half way down, and near the bottom, an arrow beside each squeeze."""
    f = Figure()
    for n, x in enumerate((-62.0, 0.0, 62.0)):
        yb = (48.0, 0.0, -48.0)[n]
        for s in (-1.0, 1.0):
            P = []
            for y in np.linspace(-96.0, 100.0, 31):
                w = 11.0 + 9.0 * math.exp(-((y - yb) / 15.0) ** 2) - 7.5 * math.exp(-((min(y, yb + 40.0) - yb - 31.0) / 12.0) ** 2)
                P.append((x + s * w, float(y), 0.0))
            chain(f, P, 5.4, 5.4, "wall", 15.0, 6.6)
        orb(f, x, yb, 0.0, 13.0, "food", 4.0)
        for s in (-1.0, 1.0):                                             # the squeeze
            a, b = at(x + s * 28.0, yb + 31.0), at(x + s * 11.0, yb + 31.0)
            arrow(f, a, b, 4.0, "squeeze")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ComesOutSoft": (comes_out_soft, "How a crab grows, in pictures from above: a crab in its hard shell, backing out of it, and bigger beside the empty one.", "Nothing to wear for a week. Each element is its own plant."),
    "OneWayIn": (one_way_in, "How a mouthful gets down: a soft pipe cut open three times, squeezed shut just above a round lump that is lower each time.", "It works standing on your head. Each element is its own plant."),
    "DryOrWet": (dry_or_wet, "A pine cone telling the weather: shut tight under a rain cloud, and wide open under the sun with winged seeds dropping out.", "It has never been wrong about today. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
