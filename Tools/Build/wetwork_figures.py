#!/usr/bin/env python3
"""Water at work: a drop, a wave, a jellyfish's stroke."""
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


def ring(f, cx, cy, r, part, wide=5.4, thick=3.0, tilt=0.34, lift=0.0):
    """A ring lying on water, seen a little from above."""
    n = max(6, round(TAU * r / 6.8))
    for i in range(n):
        a = TAU * (i + 0.5) / n
        o = at(math.cos(a), 0.0, math.sin(a))
        f.plate(at(cx, cy + lift, 0.0) + o * r, W.unit(UP + o * tilt), W.unit(at(-math.sin(a), 0.0, math.cos(a))), (wide, thick, TAU * r / n * 0.88), part)


def one_drop():
    """One drop of water, caught four times: hanging in the air over still water, the crown it throws up, the tall column that jumps out of the middle with a bead let go at its top, and the rings running out over water gone flat."""
    f = Figure()

    def pool(cx, cy, r, hole=0.0):
        k = r
        while k > max(hole, 2.0):
            ring(f, cx, cy, k, "water", 5.8, 3.0, 0.0)
            k -= 6.6
    XL, XR, T, B = -46.0, 48.0, 16.0, -80.0
    pool(XL, T, 32.0)
    c = at(XL, T + 37.0)
    for i in range(6):                                           # the drop: a round foot and a drawn-out top
        q = (i + 0.5) / 7
        y = -10.0 + 34.0 * q
        r = 10.6 * math.sqrt(max(0.0, 1.0 - ((q - 0.32) / 0.34) ** 2)) if q < 0.32 else 10.6 * (1.0 - (q - 0.32) / 0.68) ** 1.15
        n = max(3, round(TAU * max(r, 1.6) / 6.4))
        for j in range(n):
            a = TAU * (j + 0.5 * (i % 2)) / n
            o = at(math.cos(a), 0.0, math.sin(a))
            f.plate(c + UP * y + o * max(r, 1.4), W.unit(o + UP * (0.45 if q > 0.32 else -0.5 * (1 - q / 0.32))), W.unit(np.cross(UP, o)), (4.7, 2.4, TAU * max(r, 1.6) / n * 0.86), "drop")
    f.plate(c + UP * 22.6, NEAR, UP, (3.6, 3.6, 8.0), "drop")
    pool(XR, T, 32.0, hole=17.0)                                 # the crown
    n = 14
    for j in range(n):
        a = TAU * (j + 0.5) / n
        o, s = at(math.cos(a), 0.0, math.sin(a)), at(-math.sin(a), 0.0, math.cos(a))
        for i in range(4):
            r = 15.0 + 0.55 * i * i + 1.2 * i
            f.plate(at(XR, T + 4.6 + 5.8 * i) + o * r, W.unit(o - UP * (0.12 + 0.12 * i)), W.unit(UP + o * (0.12 + 0.16 * i)), (TAU * r / n * (0.86 if i < 3 else 0.66), 2.6, 5.4), "crown")
        d = W.unit(UP + o * 0.75)
        p = at(XR, T + 25.4) + o * 23.6
        f.plate(p + d * 3.0, W.unit(np.cross(d, s)), d, (3.6, 2.6, 6.8), "crown")
        if j % 2 == 0:
            orb(f, *[float((p + d * 13.0) @ e) for e in (RIGHT, UP, NEAR)], 2.7, "bead", 1.8)
    pool(XL, B, 34.0, hole=9.0)                                  # the column
    for i in range(8):
        q = i / 7
        r = 8.6 * (1.0 - q) ** 1.5 + 2.7
        n = max(3, round(TAU * r / 6.0))
        for j in range(n):
            a = TAU * (j + 0.5 * (i % 2)) / n
            o = at(math.cos(a), 0.0, math.sin(a))
            f.plate(at(XL, B + 4.0 + 5.4 * i) + o * r, W.unit(o + UP * 0.6 * (1.0 - q)), W.unit(np.cross(UP, o)), (5.0, 2.4, TAU * r / n * 0.86), "column")
    orb(f, XL, B + 50.0, 0.0, 4.6, "column", 2.4)
    orb(f, XL, B + 68.0, 0.0, 6.6, "bead", 2.4)
    for k, r in enumerate((6.0, 17.0, 29.0, 42.0)):                # the rings running out
        ring(f, XR, B, r, "ring", 4.6, 3.0, 0.5, 2.2)
        ring(f, XR, B, r + 4.9, "ring", 4.4, 3.0, -0.5, 1.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def runs_out_of_floor():
    """One sea wave coming ashore, caught four times from left to right: a low round swell, the same wave stood up steep, curled right over with a hollow under its lip, and fallen in a heap of foam that runs up the sloping sand."""
    f = Figure()
    D = 22.0                                                      # half as deep as this

    def skin(pts, part, off=0.0, rows=5):
        """A sheet laid along a line and drawn out toward you."""
        L = [np.array(p, float) for p in pts]
        for a, b in zip(L, L[1:]):
            n = max(1, round(float(np.hypot(*(b - a))) / 6.4))
            t = W.unit(at(*(b - a)))
            nrm = W.unit(np.cross(NEAR, t))
            for i in range(n):
                m = a + (b - a) * (i + 0.5) / n
                for z in range(rows):
                    f.plate(at(m[0], m[1], -D + 2 * D * (z + 0.5) / rows) + nrm * off, nrm, t, (2 * D / rows * 0.93, 3.0, float(np.hypot(*(b - a))) / n * 0.92), part)

    def smooth(pts, k=6):
        out = []
        P_ = [pts[0]] + list(pts) + [pts[-1]]
        for i in range(1, len(P_) - 2):
            p0, p1, p2, p3 = [np.array(p, float) for p in P_[i - 1:i + 3]]
            for j in range(k):
                q = j / k
                out.append(tuple(0.5 * (2 * p1 + (p2 - p0) * q + (2 * p0 - 5 * p1 + 4 * p2 - p3) * q * q + (3 * p1 - p0 - 3 * p2 + p3) * q ** 3)))
        out.append(tuple(pts[-1]))
        keep = [out[0]]
        for p in out[1:]:
            if math.hypot(p[0] - keep[-1][0], p[1] - keep[-1][1]) > 5.6:
                keep.append(p)
        return keep
    S = -20.0
    sea = [(-96, S), (-88, S + 3), (-78, S + 13), (-70, S + 16), (-61, S + 13), (-52, S + 3), (-44, S + 1),
           (-36, S + 9), (-26, S + 27), (-16, S + 37), (-9.5, S + 37), (-9, S + 26), (-11, S + 13), (-7, S + 4), (0, S + 1),
           (8, S + 11), (18, S + 33), (30, S + 48), (42, S + 48), (51, S + 40), (54, S + 29)]
    skin(smooth(sea), "wave")
    skin(smooth([(48.5, S + 27), (45, S + 37), (36, S + 41), (28, S + 32), (26, S + 19), (31, S + 8), (41, S + 3), (52, S + 3)]), "hollow")
    wall = smooth(sea) + [(48.5, S + 27), (45, S + 37), (36, S + 41), (28, S + 32), (26, S + 19), (31, S + 8), (41, S + 3), (52, S + 3), (60, S + 2), (76, S + 2), (92, S - 3)]
    floor = lambda x: S - 44.0 + 40.0 * (max(0.0, x + 92.0) / 189.0) ** 1.3
    side = wall + [(x, floor(x) + 3.0) for x in range(92, -97, -8)]

    def within(x, y):
        s, j, near = False, len(side) - 1, 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9)))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 2.4
    for i in range(-15, 16):                                      # the cut side of the water
        x = 6.4 * i
        run = []
        for j in range(-90, 50):                                  # each column cut to the height the water has there
            y = 0.8 * j
            if within(x, y):
                run.append(y)
            if run and (not within(x, y) or j == 49):
                lo, hi = run[0] - 0.4, run[-1] + 0.4
                n = max(1, round((hi - lo) / 6.4))
                for k in range(n if hi - lo > 5.0 else 0):
                    f.plate(at(x, lo + (hi - lo) * (k + 0.5) / n, D - 2.0), NEAR, UP, (5.9, 2.8, (hi - lo) / n * 0.92), "water")
                run = []
    for i in range(3):                                            # drops off the lip
        orb(f, 55.0 + 2.0 * i, S + 20.0 - 6.6 * i, -12.0 + 12.0 * i, 2.5, "foam", 1.6)
    for x, y, r, z in ((62, 8, 7.4, -13), (63, 8, 7.4, 6), (71, 15, 6.4, -4), (73, 5, 6.6, 15), (75, 7, 6.6, -16), (84, 8, 5.4, 4), (92, 6, 4.0, -9), (93, 6, 4.0, 13), (66, 21, 4.6, 12), (80, 17, 3.6, -13)):
        orb(f, x, S + y, z, r, "foam", 2.4)
    for i in range(27):                                           # the floor, climbing to the right
        x = -92.0 + 7.0 * (i + 0.5)
        y = S - 44.0 + 40.0 * ((x + 92.0) / 189.0) ** 1.3
        dy = 40.0 * 1.3 / 189.0 * ((x + 92.0) / 189.0) ** 0.3
        t = W.unit(at(1.0, dy))
        for z in range(5):
            f.plate(at(x, y, -D + 2 * D * (z + 0.5) / 5), W.unit(np.cross(NEAR, t)), t, (2 * D / 5 * 0.93, 5.0, 6.5), "sand")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def squeeze_and_glide():
    """One stroke of a jellyfish, caught four times and climbing to the right: the bell wide and shallow, half shut, squeezed narrow and tall with a puff of water behind it, and wide again, higher up, its long threads trailing."""
    f = Figure()

    def bell(cx, cy, r, h, flare, threads, n=0):
        turn = -0.30
        ax, sd = at(-math.sin(turn), math.cos(turn)), at(math.cos(turn), math.sin(turn))
        c = at(cx, cy)
        rows = 6
        for i in range(rows):
            q = (i + 0.55) / rows
            a = 0.5 * math.pi * q
            rr = r * math.sin(a) ** 0.85 * (1.0 - flare * max(0.0, q - 0.55))
            y = h * math.cos(a)
            m = max(3, round(TAU * rr / 7.0))
            for j in range(m):
                b = TAU * (j + 0.5 * (i % 2)) / m
                o = sd * math.cos(b) + NEAR * math.sin(b)
                nrm = W.unit(o * h * math.sin(a) + ax * r * math.cos(a))
                f.plate(c + ax * y + o * rr, nrm, W.unit(np.cross(nrm, W.unit(np.cross(ax, o)))), (TAU * rr / m * 0.9, 2.6, float(math.hypot(h, r)) / rows * 0.98), "bell")
        edge = r * (1.0 - flare * 0.45)
        for j in range(8):                                       # the threads
            b = TAU * (j + 0.5) / 8
            o = sd * math.cos(b) + NEAR * math.sin(b)
            pts = [c + o * edge * 0.95 - ax * (3.0 + 6.0 * k) + o * threads * k * (1 - 0.06 * k) + sd * 1.6 * math.sin(1.1 * k + j) for k in range(7)]
            for p, q_ in zip(pts, pts[1:]):
                d = W.unit(q_ - p)
                f.plate((p + q_) / 2, W.unit(np.cross(d, W.unit(np.cross(ax, o)))), d, (1.9, 1.9, 5.3), "thread")
        for j in range(4):                                       # the frilled arms in the middle
            b = TAU * (j + 0.25) / 4
            o = sd * math.cos(b) + NEAR * math.sin(b)
            for k in range(5):
                f.plate(c - ax * (2.0 + 6.2 * k) + o * (3.4 + 0.7 * (k % 2)), o, ax, (4.6 - 0.5 * k, 2.2, 5.6), "arm")
        return c, ax, sd
    bell(-66.0, -30.0, 25.0, 13.0, -0.10, 1.6)
    bell(-22.0, -4.0, 19.0, 20.0, 0.25, 0.2)
    c, ax, sd = bell(22.0, 22.0, 14.0, 28.0, 0.55, -0.4)
    for k in range(3):                                           # the puff it throws back
        r = 7.0 + 3.0 * k
        m = round(TAU * r / 6.0)
        for j in range(m):
            b = TAU * (j + 0.5) / m
            o = sd * math.cos(b) + NEAR * math.sin(b)
            f.plate(c - ax * (50.0 + 8.0 * k) + o * r, W.unit(o - ax * 0.6), W.unit(np.cross(ax, o)), (4.6, 2.4, TAU * r / m * 0.88), "puff")
    bell(76.0, 46.0, 25.0, 13.0, -0.10, 1.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneDrop": (one_drop, "One drop of water caught four times: falling, throwing up a crown, a column jumping from the middle with a bead at its top, rings running out over flat water", "It goes in, and the water argues, and the water forgets. Each element is its own plant."),
    "RunsOutOfFloor": (runs_out_of_floor, "One sea wave coming ashore, caught four times: a low swell, stood up steep, curled over its own hollow, fallen in foam on the sloping sand", "It has come a thousand miles and trips on the last step. Each element is its own plant."),
    "SqueezeAndGlide": (squeeze_and_glide, "One stroke of a jellyfish caught four times, climbing: bell wide, half shut, squeezed tall with a puff of water behind, and wide again", "Most of getting there is the part where it does nothing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
