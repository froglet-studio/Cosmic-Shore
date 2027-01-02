#!/usr/bin/env python3
"""A honeybee swarm choosing a home: the cluster waits on its bough while scouts look over a hole in a tree."""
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


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def puffs(f, cx, cy, cz, r, part, size=7.4):
    k = int(6 + 0.103 * r * r)
    for i in range(k):
        z = 1.0 - (2.0 * i + 1.0) / k
        q = 2.39996 * i
        o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
        f.plate(at(cx, cy, cz) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.3)), (size, 3.4, size), part)


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")


def bee(f, x, y, z, a, k=1.0):
    """A bee from above: a striped body and two pairs of wings."""
    t = math.radians(a)
    d, n = RIGHT * math.cos(t) + UP * math.sin(t), UP * math.cos(t) - RIGHT * math.sin(t)
    c = at(x, y, z)
    for u, w in ((4.6, 3.0), (1.4, 4.0), (-2.0, 4.0), (-5.0, 2.8)):
        f.plate(c + d * u * k, NEAR, d, (w * k, 3.6, 2.6 * k), "bee")
    for s in (-1, 1):
        e = W.unit(n * s - d * 0.45)
        f.plate(c + d * 1.4 * k + e * 5.0 * k, NEAR, e, (2.8 * k, 1.8, 6.4 * k), "bee's wing")


def votes_by_dancing():
    """A honeybee swarm choosing a new home: a cluster of bees as long as an arm hanging from a leafy bough at the upper left, tapering to a point; scouts flying in a line from it to the right; and at the right a standing tree with a round hole in its trunk, one scout sitting at the hole and one walking beside it."""
    f = Figure()
    chain(f, ((-104, 78, 0), (-70, 82, 0), (-30, 78, 0), (6, 84, 0)), 11.0, 5.0, "bough", 11.0)
    for x, y, a in ((-96, 88, 70), (-78, 92, 110), (-20, 88, 80), (2, 92, 40), (10, 84, -10), (-6, 74, -50)):
        t = math.radians(a)
        d, n = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        shape(f, [tuple(float(v) for v in np.array([x, y]) + d * u + n * w) for u, w in ((0, 0), (7, 6), (15, 6), (25, 0), (15, -6), (7, -6))], 0, 0, 1.0, "leaf", 1.0, 3.2)
    r = 0
    for j in range(13):
        y = 68 - 9.6 * j
        half = 34 * math.sqrt(max(0.0, 1 - ((j - 3.2) / 10.2) ** 2)) if j > 3 else 26 + 2.6 * j
        n = max(1, round(2 * half / 11.5))
        for i in range(n):
            x = -48 + (i - (n - 1) / 2) * 11.5 + (3 if j % 2 else -3) * (n > 1)
            r += 1
            bee(f, x, y, 8 * math.cos((x + 48) / 40), 90 + 50 * math.sin(r * 2.4), 1.0)
    for x, y, a in ((4, 34, -18), (24, 14, -24), (20, 50, 8), (42, 36, -30), (34, -12, 200)):
        bee(f, x, y, 4, a, 1.15)
    cx, cy, h = 78.0, 0.0, 12.0
    for i in range(-2, 3):
        for j in range(30):
            y = 92 - 6.4 * j
            wob = 2.0 * math.sin(j * 0.35)
            x = cx + 9.0 * i + wob
            if math.hypot(x - cx, y - cy) < h + 3.5:
                continue
            f.plate(at(x, y, 5 - 2.2 * i * i), W.unit(NEAR + RIGHT * 0.34 * i), W.unit(UP + RIGHT * 0.12 * math.sin(j * 1.3 + i)), (8.0, 6.0, 6.0), "bark")
    rim(f, [(cx + h * math.cos(TAU * i / 20), cy + h * math.sin(TAU * i / 20)) for i in range(20)], "lip of the hole", 4.0, 8.0, z=7, step=4.0)
    for e, pts in ((1, ((98, -88), (106, -94), (112, -97))), (-1, ((58, -88), (48, -94), (38, -97)))):
        chain(f, [(x, y, 0) for x, y in pts], 9.0, 4.0, "root", 8.0)
    chain(f, ((66, 60, 0), (50, 74, 0), (42, 90, 0)), 8.0, 4.0, "branch", 7.0)
    bee(f, cx - 8, cy - 9, 13, 60, 1.25)
    bee(f, cx + 6, cy - 34, 12, 100, 1.25)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "VotesByDancing": (votes_by_dancing, "A honeybee swarm choosing a home: the cluster waits on its bough while scouts look over a hole in a tree.", "Nobody moves until they all agree. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
