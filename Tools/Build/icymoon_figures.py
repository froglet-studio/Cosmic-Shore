#!/usr/bin/env python3
"""A moon with a sea inside: cut through: a cracked shell of ice, deep water, a heart of rock, and spray at its south pole."""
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

def warm_underneath():
    """A moon with a sea inside it, cut clean through the middle: a shell of ice, two tiles thick, under it a deep ring of water with waves in it, and a round ball of rock at the heart
    with little chimneys smoking on it; at the bottom of the moon the ice is cracked in three places and its water sprays out into space; the banded planet with its ring that it goes round stands small and far off, up at the right."""
    f = Figure()
    R = 60.0
    ox, oy = 0.0, 0.0
    def circle(r, part, w, step, deep=6.0, wob=0.0, cracks=()):
        n = round(TAU * r / step)
        for i in range(n):
            a = TAU * i / n
            if any(abs(a - c) < 0.05 for c in cracks):
                continue
            rr = r + wob * math.sin(9 * a)
            f.plate(at(ox + rr * math.cos(a), oy + rr * math.sin(a)), NEAR, UP * math.cos(a) - RIGHT * math.sin(a), (w, deep, TAU * r / n * 0.92), part)
    vents = [math.radians(d) for d in (246, 270, 294)]
    circle(R, "shell of ice", 5.4, 5.8, 10.0, cracks=vents)
    circle(R - 6.5, "shell of ice", 5.4, 5.8, 10.0, cracks=vents)
    for r in (47, 40.5, 34):
        circle(r, "water", 1.8, 5.4, 4.0, wob=1.8)
    for r in (24, 18, 13):
        circle(r, "heart of rock", 5.6, 5.8, 9.0)
    for d in (205, 250, 290, 335, 35, 90, 145):
        a = math.radians(d)
        for k in range(2):
            r = 28.2 + 3.4 * k
            f.plate(at(ox + r * math.cos(a), oy + r * math.sin(a), 2), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (3.8 - 1.4 * k, 5.0, 3.4), "smoking chimney")
    for i, a in enumerate(vents):
        for j in range(7):
            r = R + 5 + 7.4 * j
            m = 1 + (j + 1) // 2
            for e in range(m):
                b = a + (e - (m - 1) / 2) * 0.085
                s = 3.0 + 0.35 * j
                f.plate(at(ox + (r + 2.4 * (e % 2)) * math.cos(b), oy + (r + 2.4 * (e % 2)) * math.sin(b)), W.unit(NEAR + RIGHT * 0.4 * math.sin(e + j)), W.unit(RIGHT * math.cos(b + e) + UP * math.sin(b + e)), (s, s, s * 1.2), "spray of ice")
    px, py = 84.0, 70.0
    for i in range(7):
        y = -13.5 + 4.5 * i
        w = math.sqrt(max(4, 17 ** 2 - y * y))
        n = max(2, round(2 * w / 5.4))
        for k in range(n):
            f.plate(at(px - w + 2 * w * (k + 0.5) / n, py + y), NEAR, RIGHT, (3.4 if i % 2 else 2.0, 4.0, 2 * w / n * 0.9), "banded planet far off")
    for i in range(40):
        q = TAU * i / 40
        for rr in (25.0, 30.0):
            x, y = rr * math.cos(q), rr * 0.3 * math.sin(q)
            if math.sin(q) > 0 and abs(x) < 17:
                continue
            u, v = -math.sin(q), 0.3 * math.cos(q)
            k = math.hypot(u, v)
            f.plate(at(px + x + 0.25 * y, py + y + 0.18 * x, 6 if math.sin(q) < 0 else -4), NEAR, W.unit(RIGHT * u + UP * (v + 0.18 * u)), (2.0, 2.4, TAU * rr * k / 40 * 0.9), "ring of the planet")
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WarmUnderneath": (warm_underneath, "A moon with a sea inside: cut through: a cracked shell of ice, deep water, a heart of rock, and spray at its south pole.", "Nobody has looked in yet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
