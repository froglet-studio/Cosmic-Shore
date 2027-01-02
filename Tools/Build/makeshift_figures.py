#!/usr/bin/env python3
"""Ants and a cat, making do with what there is."""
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


def over_each_other():
    """How ants cross a gap, in three pictures from the top down, each with the broken ends of the same twig to left and right: ants stopped at both edges, a chain of ants holding on to one another halfway over, and the whole gap bridged by ants with another ant walking across on their backs."""
    f = Figure()

    def ant(x, y, a, k=1.0, face=1.0, low=0.0):
        """Side on, a the slope it stands at."""
        c, s = math.cos(a), math.sin(a)
        w = lambda u, v, z=0.0: at(x + k * (face * u * c - v * s), y + k * (face * u * s + v * c), z * k)
        al, up = W.unit(at(face * c, face * s)), W.unit(at(-s, c))
        for u, v, L, H in ((-10.0, 6.4, 12.0, 9.0), (0.0, 5.6, 7.4, 5.0), (8.4, 7.4, 7.4, 6.6)):   # belly, middle, head
            for g in (-1.0, 1.0):
                f.plate(w(u, v, 2.6 * g), W.unit(NEAR * g + up * 0.25), al, (H * k, 3.8 * k, L * k), "ant")
            f.plate(w(u, v + H * 0.46), up, al, (4.0 * k, 2.4, L * 0.7 * k), "ant")
        for i, u in enumerate((-3.4, 0.0, 3.4)):
            for g in (-1.0, 1.0):
                bar(f, w(u, 4.0, 2.4 * g), w(u * 2.6 + low * i, -2.6, 7.4 * g), 1.7, 1.7, "leg", 9.0)
        for g in (-1.0, 1.0):
            bar(f, w(11.0, 10.0, 1.5 * g), w(16.0, 14.0, 3.6 * g), 1.5, 1.5, "feeler", 7.0)

    def ends(y, gap):
        """The twig, snapped: a ragged end each side of the gap."""
        for s in (-1.0, 1.0):
            chain(f, ((96.0 * s, y - 13.0, 0.0), (70.0 * s, y - 8.0, 0.0), (gap * s, y - 8.0, 0.0)), 9.0, 7.6, "twig", 10.0, 6.6)
            for j in range(3):
                f.plate(at((gap - 3.0 - 2.0 * (j % 2)) * s, y - 11.0 + 3.0 * j, 3.0 * (j - 1)), NEAR, RIGHT, (2.4, 3.0, 7.0), "splinter")
            d = W.unit(at(0.5 * s, -1.0, 0.2))                           # one leaf under each
            for i, w in enumerate((5.0, 10.0, 9.0, 4.0)):
                f.plate(at(84.0 * s, y - 17.0) + d * (3.0 + 6.4 * i), NEAR, d, (w, 2.2, 6.0), "leaf")
    G = 34.0
    ends(58.0, G)
    ant(-78.0, 57.0, 0.0)
    ant(-48.0, 57.0, 0.0)
    ant(-30.0, 58.0, 0.35)
    ant(52.0, 57.0, 0.0, face=-1.0)
    ends(-2.0, G)
    ant(-76.0, -3.0, 0.0)
    ant(-46.0, -3.0, 0.0)
    for i, (x, y, a) in enumerate(((-24.0, -8.0, -0.22), (-5.0, -14.0, -0.30))):
        ant(x, y - 4.0, a)
    ant(12.0, -26.0, -0.45)
    ant(50.0, -3.0, 0.0, face=-1.0)
    ends(-64.0, G)
    for i in range(5):                                                   # the bridge, sagging, each holding the next
        x = -36.0 + 18.0 * i
        ant(x, -75.0 - 7.0 * math.cos(x / 34.0), 0.16 * x / 34.0)
    ant(-2.0, -61.6, 0.0)
    ant(-72.0, -65.0, 0.0)
    ant(66.0, -65.0, 0.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def by_the_light():
    """What a cat's eyes do with the light, three faces of the same cat side by side: under a blazing sun the pupils are two thin upright slits, under a low sun on the horizon they are pointed ovals, and under a crescent moon and stars they are wide and round."""
    f = Figure()
    Y = -26.0
    st = 4.5
    face = ((-27.0, 4.0), (-29.0, 34.0), (-13.0, 24.0), (13.0, 24.0), (29.0, 34.0), (27.0, 4.0), (24.0, -10.0), (13.0, -21.0), (0.0, -25.0), (-13.0, -21.0), (-24.0, -10.0))
    for k, half in enumerate((1.7, 4.0, 7.4)):
        cx = -64.0 + 64.0 * k
        out = [(cx + x, Y + y) for x, y in face]
        for (x0, y0), (x1, y1) in zip(out, out[1:] + out[:1]):
            L = math.hypot(x1 - x0, y1 - y0)
            n = max(1, round(L / 7.0))
            for i in range(n):
                q = (i + 0.5) / n
                f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, -3.0), NEAR, W.unit(at(x1 - x0, y1 - y0)), (3.4, 7.0, L / n * 0.93), "face")
        for i in range(-6, 7):                                           # fur, left out where the eyes are
            for j in range(-5, 7):
                x, y = st * i, st * j
                lim = 24.0 - 0.012 * max(0.0, -y) ** 2 if y < 6 else 24.0
                if abs(x) > lim or y > 21.0 or y < -22.0 or abs(x) > 27.0 + 1.0 * y and y < -8.0:
                    continue
                if min(math.hypot((x - 12.5) / 1.12, y - 4.0), math.hypot((x + 12.5) / 1.12, y - 4.0)) < 11.6:
                    continue
                z = 5.0 - 0.012 * (x * x + y * y)
                f.plate(at(cx + x, Y + y, z), W.unit(NEAR + at(x, y) * 0.02), UP, (st * 0.93, 3.0, st * 0.93), "face")
        for s in (-1.0, 1.0):
            m = 12
            for j in range(m):                                           # the ring of the eye
                a = TAU * j / m
                f.plate(at(cx + 12.5 * s + 9.8 * math.cos(a), Y + 4.0 + 8.6 * math.sin(a), 4.0), W.unit(NEAR + at(math.cos(a), math.sin(a)) * 0.3), at(-math.sin(a), math.cos(a)), (2.4, 4.0, 5.0), "eye")
            for j in range(5):                                           # the pupil, standing upright in it
                v = -1.0 + 2.0 * (j + 0.5) / 5
                w = half * 2.0 * math.sqrt(1.0 - v * v) * 0.92
                f.plate(at(cx + 12.5 * s, Y + 4.0 + 6.8 * v, 6.0), NEAR, UP, (max(1.5, w), 4.0, 2.6), "pupil")
            for j in range(3):                                           # whiskers
                bar(f, at(cx + 8.0 * s, Y - 11.0 - 2.0 * j, 7.0), at(cx + 28.0 * s, Y - 8.0 - 6.0 * j, 8.0), 1.4, 1.4, "whisker", 7.0)
        f.plate(at(cx, Y - 8.0, 8.0), NEAR, UP, (6.4, 4.0, 4.0), "nose")
        for s in (-1.0, 1.0):
            f.plate(at(cx + 3.6 * s, Y - 14.0, 7.6), NEAR, W.unit(at(1.0, -0.5 * s)), (2.0, 2.4, 6.4), "mouth")
    H = 44.0
    orb(f, -64.0, H, 0.0, 10.0, "sun", 3.0)
    for j in range(12):
        a = TAU * j / 12
        f.plate(at(-64.0 + 17.0 * math.cos(a), H + 17.0 * math.sin(a)), NEAR, at(math.cos(a), math.sin(a)), (2.8, 2.4, 7.4), "ray")
    for i in range(4):                                                   # half a sun on a horizon
        r = 3.0 + 3.6 * i
        m = max(2, round(math.pi * r / 5.0))
        for j in range(m):
            a = math.pi * (j + 0.5) / m
            f.plate(at(r * math.cos(a), H - 9.0 + r * math.sin(a)), NEAR, at(math.cos(a), math.sin(a)), (math.pi * r / m * 0.9, 4.0, 3.4), "sun")
    for j in range(6):
        a = math.pi * (j + 0.5) / 6
        f.plate(at(21.0 * math.cos(a), H - 9.0 + 21.0 * math.sin(a)), NEAR, at(math.cos(a), math.sin(a)), (2.8, 2.4, 6.4), "ray")
    for j in range(7):
        f.plate(at(-22.0 + 7.4 * j, H - 13.4), UP, RIGHT, (7.0, 2.6, 6.6), "horizon")
    for i in range(13):                                                  # a crescent moon
        a = math.pi * (0.32 + 1.36 * i / 12)
        w = 7.4 * math.sin(math.pi * (i + 0.6) / 13.2)
        f.plate(at(66.0 + (15.0 - w / 2) * math.cos(a), H + (15.0 - w / 2) * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (max(1.6, w), 5.0, 4.6), "moon")
    for x, y in ((82.0, 58.0), (44.0, 60.0), (84.0, 34.0), (74.0, 46.0)):
        for j in range(4):
            a = TAU * j / 4
            f.plate(at(x + 3.0 * math.cos(a), y + 3.0 * math.sin(a)), NEAR, at(math.cos(a), math.sin(a)), (1.9, 1.9, 4.4), "star")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OverEachOther": (over_each_other, "Ants crossing a gap in three pictures, each with the same broken twig: stopped at the edges, a chain halfway over, and a whole bridge of ants with one walking on it.", "None of them gave the order. Each element is its own plant."),
    "ByTheLight": (by_the_light, "Three faces of one cat: slits for pupils under a high sun, pointed ovals under a low one, and wide round pupils under a moon.", "You can tell the time by her, roughly. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
