#!/usr/bin/env python3
"""Caught four times: a falling cat, a galloping horse, an inchworm, a poppy."""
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


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def curve(f, pts, w0, w1, part, step=6.0):
    """A bent line of tiles through the points, from one width to another."""
    P0 = [np.asarray(p, float) for p in pts]
    fine = []
    for i in range(len(P0) - 1):
        a, b = P0[max(0, i - 1)], P0[i]
        c, d = P0[i + 1], P0[min(len(P0) - 1, i + 2)]
        for k in range(12):
            t = k / 12
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fine.append(P0[-1])
    s = [0.0]
    for p, q in zip(fine, fine[1:]):
        s.append(s[-1] + float(np.linalg.norm(q - p)))
    n = max(1, round(s[-1] / step))

    def on(u):
        j = min(len(fine) - 2, max(0, int(np.searchsorted(s, u)) - 1))
        return fine[j] + (fine[j + 1] - fine[j]) * ((u - s[j]) / max(1e-6, s[j + 1] - s[j]))
    for i in range(n):
        a, b = on(s[-1] * i / n), on(s[-1] * (i + 1) / n)
        q = (i + 0.5) / n
        w = w0 + (w1 - w0) * q
        f.plate((a + b) * 0.5, NEAR, W.unit(b - a), (w, max(1.8, w * 0.9), float(np.linalg.norm(b - a)) * 0.92), part)


def arrow(f, a, b, part, w=2.6):
    """A line of tiles with two barbs at its far end."""
    bar(f, a, b, w, 2.4, part, 5.4)
    d = W.unit(b - a)
    s = W.unit(np.cross(NEAR, d))
    for g in (-1.0, 1.0):
        v = W.unit(-d + s * 0.8 * g)
        f.plate(b + d * 4.4 + v * 6.4, NEAR, v, (w, 2.4, 9.6), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def lands_on_its_feet():
    """How a cat falls, caught four times on the way down: on its back with its legs in the air, then its front half turned over while its back half still looks up, then all of it the right way round with its legs reaching down, then on the ground on four bent legs with its back arched and its tail up."""
    f = Figure()

    def cat(cx, cy, tilt, front, rear, reach, arch, tail):
        """front and rear: how far each half has turned over, 0 with its feet down and pi on its back."""
        c, s = math.cos(tilt), math.sin(tilt)
        u, v = at(c, s), at(-s, c)

        def low(q):                                               # where its belly looks, q along it from rear to front
            a = rear + (front - rear) * min(1.0, max(0.0, (q + 9.0) / 18.0))
            return -v * math.cos(a) + NEAR * math.sin(a)
        o = at(cx, cy)
        way = [(-18.0, -1.0), (-13.0, 0.0), (-5.0, 1.0 + arch), (4.0, 1.0 + arch), (12.0, 1.0), (17.0, 1.0)]
        body(f, [o + u * x - low(x) * y for x, y in way], [2.8, 6.0, 5.4, 5.8, 6.2, 3.4], [2.8, 5.8, 5.2, 5.6, 6.0, 3.4], 10, 12, "cat", thick=2.2)
        up = -low(20.0)
        h = o + u * 23.0 + up * 5.0
        side = W.unit(np.cross(u, up))
        shell(f, h, side, up, u, 6.4, 6.4, 6.2, 4, 9, "head", thick=2.4)
        f.plate(h + u * 7.4 - up * 1.6, u, side, (3.6, 2.6, 5.0), "muzzle")
        for g in (-1.0, 1.0):
            f.plate(h + up * 8.6 + side * 4.0 * g, W.unit(u + side * 0.4 * g), W.unit(up + side * 0.35 * g), (4.6, 2.2, 6.4), "ear")
            f.plate(h + up * 13.0 + side * 5.2 * g, W.unit(u + side * 0.4 * g), W.unit(up + side * 0.35 * g), (2.2, 2.0, 3.2), "ear")
        for q, ahead in ((11.0, 0.45), (-12.0, -0.35)):
            b = low(q)
            w = W.unit(np.cross(u, b))
            for g in (-1.0, 1.0):
                p0 = o + u * q + b * 4.0 + w * 4.4 * g
                d0 = W.unit(b + u * (ahead * (1.0 if reach > 0.7 else -0.9)) + w * 0.18 * g)
                p1 = p0 + d0 * 9.0 * (0.72 + 0.28 * reach)
                d1 = W.unit(b + u * ahead * (0.2 if reach > 0.7 else 1.3) + w * 0.10 * g)
                p2 = p1 + d1 * 9.4 * (0.62 + 0.38 * reach)
                for a, e, r in ((p0, p1, 4.4), (p1, p2, 3.4)):
                    t = W.unit(e - a)
                    f.plate((a + e) * 0.5, W.unit(np.cross(t, w)), t, (r, r, float(np.linalg.norm(e - a)) * 0.94), "leg")
                f.plate(p2 + b * 1.6 + u * 1.6, b, u, (4.0, 2.2, 5.0), "paw")
        curve(f, [o - u * 18.0 - low(-18.0) * 1.0] + [o + u * x - low(-18.0) * y for x, y in tail], 3.4, 2.4, "tail", 5.6)
    cat(-34.0, 76.0, 0.0, math.pi, math.pi, 0.75, 0.0, [(-26.0, -4.0), (-33.0, -12.0), (-34.0, -20.0)])
    cat(32.0, 38.0, 0.05, 0.35, math.pi, 0.6, 0.0, [(-26.0, 4.0), (-34.0, 4.0), (-41.0, -1.0)])
    cat(-32.0, -16.0, -0.18, 0.0, 0.0, 1.0, 2.0, [(-25.0, 6.0), (-31.0, 14.0), (-33.0, 23.0)])
    cat(34.0, -66.0, 0.0, 0.0, 0.0, 0.45, 6.0, [(-24.0, 7.0), (-26.0, 16.0), (-23.0, 26.0)])
    for i in range(13):                                           # the floor
        x = -13.0 + 7.7 * (i + 0.5)
        for g in range(4):
            f.plate(at(x, -89.0, 12.0 - 7.4 * g), UP, RIGHT, (6.8, 3.4, 7.1), "floor")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def four_feet_off():
    """One stride of a galloping horse in four pictures: gathered with all four feet off the ground and bunched under the belly, then coming down on a hind foot, then stretched long with the forelegs reaching, then thrown up again off the last foreleg. Mane and tail stream out behind."""
    f = Figure()

    def horse(cx, cy, tilt, legs, nod):
        c, s = math.cos(tilt), math.sin(tilt)

        def to(x, y, z=0.0):
            return at(cx + c * x - s * y, cy + s * x + c * y, z)
        body(f, [to(x, y) for x, y in ((-24.0, 1.0), (-18.0, 2.0), (-8.0, 0.0), (4.0, 0.0), (14.0, 1.0), (20.0, 3.0))], [3.6, 8.4, 7.4, 7.8, 8.6, 4.6], [3.0, 7.0, 6.6, 6.8, 6.8, 3.6], 9, 12, "horse", thick=2.4)
        body(f, [to(16.0, 5.0), to(23.0, 12.0 + nod * 0.4), to(30.0, 19.0 + nod)], [6.6, 5.2, 4.0], [4.6, 3.6, 3.0], 4, 8, "neck", thick=2.4)
        body(f, [to(29.0, 21.0 + nod), to(36.0, 16.6 + nod), to(43.0, 11.0 + nod), to(47.0, 8.0 + nod)], [5.0, 4.4, 3.2, 3.0], [3.4, 3.0, 2.6, 2.4], 5, 8, "head", thick=2.2)
        for g in (-1.0, 1.0):
            f.plate(to(28.6, 27.0 + nod, 2.0 * g), NEAR, W.unit(to(-0.3, 1.0) - to(0.0, 0.0)), (2.4, 2.0, 5.0), "ear")
        for i in range(4):                                        # mane
            f.plate(to(25.0 - 4.4 * i, 24.4 + nod - 5.0 * i), NEAR, W.unit(to(-1.0, 0.28) - to(0.0, 0.0)), (4.4, 3.4, 11.0), "mane")
        for g in (-1.0, 0.0, 1.0):
            curve(f, [to(-25.0, 5.0 + 1.2 * g), to(-34.0, 8.0 + 3.0 * g), to(-45.0 + 2.0 * g, 3.0 + 6.0 * g)], 3.6, 2.6, "tail", 5.6)
        for k, way in enumerate(legs):
            z = 4.0 if k % 2 == 0 else -4.0
            pts = [to(x, y, z) for x, y in way]
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                L = float(np.linalg.norm(b - a))
                n = max(1, round(L / 7.0))
                w = (5.6, 3.8, 3.0)[min(i, 2)]
                for j in range(n):
                    f.plate(a + (b - a) * (j + 0.5) / n, NEAR, W.unit(b - a), (w, w * 0.85, L / n * 0.93), "leg")
            f.plate(pts[-1], NEAR, W.unit(pts[-1] - pts[-2]), (3.8, 3.4, 3.4), "hoof")
    # near fore, far fore, near hind, far hind: shoulder or hip, knee, fetlock, hoof
    horse(-46.0, 42.0, 0.0, ([(14.0, -5.0), (19.0, -14.0), (8.0, -18.0), (4.0, -22.0)], [(12.0, -5.0), (14.0, -16.0), (3.0, -16.0), (-2.0, -19.0)], [(-18.0, -4.0), (-10.0, -14.0), (-4.0, -22.0), (2.0, -25.0)], [(-19.0, -4.0), (-14.0, -15.0), (-13.0, -24.0), (-7.0, -28.0)]), 0.0)
    horse(47.0, 50.0, 0.10, ([(14.0, -5.0), (24.0, -8.0), (20.0, -19.0), (17.0, -24.0)], [(13.0, -5.0), (20.0, -13.0), (11.0, -19.0), (6.0, -22.0)], [(-18.0, -4.0), (-14.0, -15.0), (-16.0, -26.0), (-11.0, -31.0)], [(-19.0, -4.0), (-9.0, -10.0), (-7.0, -21.0), (0.0, -24.0)]), 2.0)
    horse(-46.0, -50.0, 0.0, ([(14.0, -4.0), (27.0, -8.0), (38.0, -13.0), (44.0, -17.0)], [(13.0, -5.0), (22.0, -14.0), (30.0, -22.0), (33.0, -28.0)], [(-18.0, -3.0), (-28.0, -11.0), (-38.0, -14.0), (-44.0, -19.0)], [(-19.0, -4.0), (-23.0, -15.0), (-32.0, -22.0), (-36.0, -28.0)]), -4.0)
    horse(47.0, -42.0, -0.08, ([(14.0, -5.0), (16.0, -16.0), (13.0, -26.0), (15.0, -31.0)], [(13.0, -5.0), (22.0, -11.0), (14.0, -19.0), (9.0, -20.0)], [(-18.0, -3.0), (-24.0, -13.0), (-35.0, -14.0), (-41.0, -11.0)], [(-19.0, -4.0), (-20.0, -15.0), (-31.0, -19.0), (-37.0, -18.0)]), -2.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def measures_the_twig():
    """How an inchworm walks, on four twigs one under another: stretched out flat holding on at both ends, its tail drawn up to its hands so that all of it stands in a high loop, then its front let go and reaching out ahead, then flat again one length further along."""
    f = Figure()
    X0 = -78.0
    rows = ((76.0, [(-2.0, 0.0), (8.0, 1.6), (22.0, 1.2), (38.0, 1.6), (52.0, 1.2), (64.0, 0.0)]),
            (22.0, [(42.0, 0.0), (43.0, 10.0), (41.0, 22.0), (47.0, 33.0), (57.0, 33.0), (63.0, 22.0), (61.0, 10.0), (63.0, 0.0)]),
            (-40.0, [(44.0, 0.0), (46.0, 9.0), (54.0, 20.0), (66.0, 27.0), (80.0, 29.0), (94.0, 25.0), (104.0, 18.0)]),
            (-86.0, [(46.0, 0.0), (56.0, 1.6), (70.0, 1.2), (86.0, 1.6), (100.0, 1.2), (112.0, 0.0)]))
    for r, (y, way) in enumerate(rows):
        for i in range(24):                                       # the twig, with leaves
            x = -88.0 + 176.0 * (i + 0.5) / 24
            for g in range(4):
                a = TAU * g / 4 + 0.6
                f.plate(at(x, y - 7.0 + 1.2 * math.sin(0.5 * i + r)) + at(0.0, math.cos(a), math.sin(a)) * 2.6, at(0.0, math.cos(a), math.sin(a)), RIGHT, (3.6, 2.0, 6.8), "twig")
        for x, g in ((-70.0 + 20.0 * r, -1.0), (74.0 - 12.0 * r, -1.0)):
            d = W.unit(at(0.8, g))
            for i in range(3):
                f.plate(at(x, y - 10.0) + d * (3.0 + 5.4 * i), W.unit(NEAR + UP * 0.3), d, ((4.4, 7.0, 4.0)[i], 2.0, 5.0), "leaf")
        # the worm, and its feet at the two ends
        n = len(way)
        rad = [3.0] + [4.2] * (n - 2) + [3.6]
        length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(way, way[1:]))
        body(f, [at(X0 + x, y + 1.0 + v) for x, v in way], rad, rad, max(8, round(length / 5.4)), 8, "worm", thick=2.0)
        hx, hv = way[-1]
        orb(f, X0 + hx + 4.0, y + 2.0 + hv, 0.0, 4.4, "head", 2.0)
        for x, v in (way[0], way[-1]):
            for k in (-1.0, 1.0):
                if v < 2.0:
                    f.plate(at(X0 + x + 2.6 * k, y - 3.6, 2.0), NEAR, UP, (1.9, 2.4, 3.4), "foot")
        if r == 2:
            for k in range(3):
                f.plate(at(X0 + 88.0 + 5.0 * k, y + 20.0 - 2.4 * k, 2.0), NEAR, W.unit(at(0.3, -1.0)), (1.9, 1.9, 4.4), "foot")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def by_morning():
    """A poppy opening, in four pictures from left to right: a shut bud hanging its head on a bent stalk, the head come up and the bud split with a crumpled edge showing, a deep cup, and the flower wide open with a crown of threads round its button."""
    f = Figure()

    def ring(c, up, out, tilt, n, L, wide, part, turn=0.0, rows=3):
        """n petals round the axis up, each leaning out by tilt from it."""
        a1 = W.unit(np.cross(up, NEAR if abs(float(up @ NEAR)) < 0.9 else RIGHT))
        a2 = np.cross(up, a1)
        for k in range(n):
            a = TAU * k / n + turn
            d = a1 * math.cos(a) + a2 * math.sin(a)
            t = np.cross(up, d)
            p = c + d * out
            for i in range(rows):
                q = (i + 0.5) / rows
                an = tilt * (0.55 + 0.75 * q)
                e = up * math.cos(an) + d * math.sin(an)
                nn = d * math.cos(an) - up * math.sin(an)
                w = wide * (0.22 + 0.90 * math.sin(math.pi * (0.06 + 0.58 * q)))
                m = max(1, round(w / 6.4))
                for j in range(m):
                    b = (j + 0.5) / m - 0.5
                    f.plate(p + e * L / rows * 0.5 + t * w * b - d * 1.6 * abs(b) * w * 0.2, W.unit(nn + t * 0.7 * b), e, (w / m * 0.90, 2.4, L / rows * 0.92), part)
                p = p + e * L / rows

    def stalk(pts):
        curve(f, [at(*p) for p in pts], 3.4, 3.0, "stalk", 6.4)

    def leaf(x, y, s):
        for i in range(3):
            d = W.unit(at(s, 0.9 - 0.45 * i))
            f.plate(at(x, y) + at(s * (4.0 + 5.2 * i), 3.4 + 4.0 * i - 1.4 * i * i), W.unit(NEAR + UP * 0.3), d, ((4.0, 6.6, 3.8)[i], 2.2, 6.0), "leaf")
    B = -78.0
    stalk([(-78.0, B), (-80.0, -40.0), (-77.0, 0.0), (-80.0, 32.0), (-73.0, 47.0), (-64.0, 41.0), (-63.0, 32.0)])
    shell(f, at(-63.0, 19.0), UP, RIGHT, NEAR, 12.0, 8.0, 7.6, 7, 11, "bud", thick=2.6)
    stalk([(-32.0, B), (-30.0, -40.0), (-34.0, 0.0), (-32.0, 34.0)])
    ring(at(-32.0, 36.0), UP, 4.0, 0.42, 2, 24.0, 15.0, "bud", 0.4)
    ring(at(-32.0, 38.0), UP, 2.4, 0.16, 4, 29.0, 9.0, "petal", 1.1)
    stalk([(22.0, B), (25.0, -40.0), (20.0, -4.0), (23.0, 24.0)])
    ring(at(23.0, 26.0), UP, 4.4, 0.62, 4, 32.0, 27.0, "petal", 0.3, 5)
    stalk([(70.0, B), (67.0, -40.0), (71.0, -2.0), (68.0, 26.0)])
    face = W.unit(UP * 0.55 + NEAR)
    c = at(68.0, 38.0)
    ring(c, face, 5.4, 1.28, 4, 28.0, 24.0, "petal", 0.78, 4)
    shell(f, c + face * 3.0, face, W.unit(np.cross(face, RIGHT)), RIGHT, 4.6, 5.0, 5.0, 4, 8, "button", thick=2.0)
    ring(c + face * 4.0, face, 7.0, 0.62, 12, 6.0, 1.8, "thread", 0.0, 1)
    for x, y, s in ((-80.0, -52.0, 1.0), (-79.0, -30.0, -1.0), (-30.0, -50.0, 1.0), (-32.0, -26.0, -1.0), (24.0, -52.0, -1.0), (22.0, -28.0, 1.0), (68.0, -50.0, 1.0), (69.0, -28.0, -1.0)):
        leaf(x, y, s)
    for i in range(24):
        x = -92.0 + 184.0 * (i + 0.5) / 24
        for g in range(3):
            f.plate(at(x, B - 2.0 + 1.0 * math.sin(1.7 * i + g), 8.0 - 7.4 * g), UP, RIGHT, (6.8, 3.4, 7.1), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LandsOnItsFeet": (lands_on_its_feet, "How a cat falls, caught four times: on its back, its front half turned over, all the right way round with legs reaching, on the ground with its back arched", "It has nothing to push against, and pushes. Each element is its own plant."),
    "FourFeetOff": (four_feet_off, "One stride of a galloping horse in four pictures, gathered with every foot off the ground, a hind foot down, stretched long, off the last foreleg", "People argued about it for two thousand years, and it was too fast to ask. Each element is its own plant."),
    "MeasuresTheTwig": (measures_the_twig, "How an inchworm walks on four twigs: stretched flat, drawn up in a high loop, reaching out ahead, flat again one length further on", "It is measuring something and will not say for whom. Each element is its own plant."),
    "ByMorning": (by_morning, "A poppy opening in four pictures: a bud hanging its head, the bud split, a deep cup, the flower wide open", "It was folded in the dark by someone in a great hurry. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
