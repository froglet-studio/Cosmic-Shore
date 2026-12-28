#!/usr/bin/env python3
"""How a trilobite rolled itself up: flat from above, arching with its tail coming under, and shut tight in a ball."""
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

def rolls_up_the_shutters():
    """How a trilobite rolled itself up, in three pictures from the top down, from above, a body in three lobes behind a wide head with crescent eyes and two long cheek spines; from the side on the mud, its back arched and its tail coming under;
    and shut tight in a ball, tail tucked under its head shield."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 14, *a, **k)
    def bug(P, up, ox, oy, part_legs, eye_at=0):
        P = np.array(P, float)
        L = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
        n = 15
        for i in range(n):
            s = L[-1] * (i + 0.5) / n
            g = lambda v: np.array([np.interp(v, L, P[:, 0]), np.interp(v, L, P[:, 1])])
            p, d = g(s), g(min(L[-1], s + 1)) - g(max(0, s - 1))
            d = d / np.linalg.norm(d)
            o = np.array([-d[1], d[0]]) * up
            size = 1.0 - 0.45 * (i / (n - 1)) ** 1.4
            D, O = RIGHT * d[0] + UP * d[1], RIGHT * o[0] + UP * o[1]
            c = at(ox + p[0], oy + p[1])
            w = L[-1] / n * 0.86
            for z, h, tilt in ((0, 11.0, 0.0), (13, 6.0, 0.5), (-13, 6.0, -0.5)):
                z, h = z * size, h * size
                f.plate(c + NEAR * z + O * (5.5 * size if z == 0 else 1.0), W.unit(O + NEAR * tilt), D, (13.0 * size, h, w), "ring of the back")
            if part_legs and i > 2:
                for z in (-8, 8):
                    q = p - o * 6
                    chain(f, ((ox + q[0], oy + q[1], z), (ox + q[0] - 2, oy + q[1] - 9, z * 1.4)), 2.2, 1.6, "small leg", 2.2, step=4.6)
        return P[0]
    def head(ox, oy, x, y, a):
        c, s = math.cos(a), math.sin(a)
        T = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
        beast(f, ox, oy, [T(u, v) for u, v in ((-3, -7), (-4, 12), (6, 15), (16, 11), (24, 2), (25, -6), (10, -8))], "head shield", None, 4.0, 3.4, 9.0)
        e = T(9, 17)
        orb(f, ox + e[0], oy + e[1], 6, 5.0, "bulging eye", 3.0)
    # from above, head to the right
    ox, oy = 0.0, 62.0
    for y in (-42.0, -110.0):
        for i in range(13):
            f.plate(at(-48 + 8 * i, y + 1.2 * math.sin(1.7 * i)), NEAR, RIGHT, (6.0, 16.0, 7.5), "mud")
    for i in range(11):
        x = 6 - 6.2 * i
        w = 27 * (1 - 0.5 * (i / 10) ** 1.7)
        f.plate(at(x, oy, 5.0), NEAR, RIGHT, (9.5 * (1 - 0.03 * i), 5.0, 5.2), "ring of the middle lobe")
        for s in (-1, 1):
            for j in range(3):
                v = 9 + (w - 9) * (j + 0.5) / 3
                f.plate(at(x - 1.2 * j, oy + s * v, 3.0 - 2.0 * j), W.unit(NEAR + UP * s * 0.25 * (j + 1)), RIGHT, ((w - 9) / 3 * 0.9, 4.0, 4.8), "ring of the side lobe")
    rim(f, [(-64, oy - 13), (-74, oy - 11), (-80, oy), (-74, oy + 11), (-64, oy + 13)], "tail shield", 4.6, 5.0, 0.0, 5.0, closed=False)
    for v in (-5, 5):
        f.plate(at(-69, oy + v), NEAR, RIGHT, (7.0, 4.0, 7.0), "tail shield")
    head_line = [(12, oy - 34), (20, oy - 31), (34, oy - 24), (43, oy - 12), (46, oy), (43, oy + 12), (34, oy + 24), (20, oy + 31), (12, oy + 34)]
    rim(f, head_line, "edge of the head shield", 5.0, 6.0, 0.0, 5.0, closed=False)
    for s in (-1, 1):
        chain(f, ((12, oy + s * 34, 0), (-8, oy + s * 38, 0), (-30, oy + s * 38, 0)), 4.4, 1.8, "cheek spine", 4.0, step=6.0)
        for q in (-60, -30, 0, 30, 60):
            q = math.radians(q)
            f.plate(at(18 + 8 * math.cos(q), oy + s * 17 + 9 * math.sin(q), 6.0), NEAR, W.unit(UP * math.cos(q) - RIGHT * math.sin(q)), (4.2, 5.0, 4.6), "crescent eye")
    for x, w in ((14, 6), (21, 7), (28, 8), (35, 7)):
        for v in (-1, 1):
            f.plate(at(x, oy + v * w * 0.55, 6.0), NEAR, RIGHT, (w, 6.0, 6.2), "bulge of the head")
    # half way
    oy = -20.0
    bug([(15, 14), (6, 24), (-10, 28), (-26, 21), (-33, 6), (-28, -8), (-14, -11)], -1.0, ox, oy, False)
    head(ox, oy, 16, 12, -0.45)
    # shut
    oy = -88.0
    bug([(21 * math.cos(q) - 2, 6 + 21 * math.sin(q)) for q in [math.radians(28 + 26 * i) for i in range(11)]], -1.0, ox, oy, False)
    head(ox, oy, 17, 11, -1.15)
    for y in (14.0, -60.0):
        arrow(f, (62, y + 12, 0), (62, y - 10, 0), 5.0)
    lit(f, clear=16.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RollsUpTheShutters": (rolls_up_the_shutters, "How a trilobite rolled itself up: flat from above, arching with its tail coming under, and shut tight in a ball.", "It worked for three hundred million years. Then it did not. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
