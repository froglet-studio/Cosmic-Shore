#!/usr/bin/env python3
"""One beat: a coast's wind, a frog's leap, a gull's wings."""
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


def there_and_back():
    """Why the wind on a coast turns round, in two pictures: above, by day with the sun out, air rising over the warm land, going out high over the sea, sinking there and blowing in low to the shore, below, by night with the moon and stars, the same ring of air going the other way."""
    f = Figure()

    def ring(cx, cy, rx, ry, way):
        """Four bent arrows round an oval; way is 1 clockwise."""
        for q in range(4):
            a0 = math.pi / 2 * q + 0.30
            n = 6
            pts = [(cx + rx * math.cos(a0 + 0.95 * k / n), cy + ry * math.sin(a0 + 0.95 * k / n)) for k in range(n + 1)]
            if way > 0:
                pts = pts[::-1]
            pts = [at(*p, 4.0) for p in pts]
            for a, b in zip(pts, pts[1:]):
                f.plate((a + b) * 0.5, NEAR, W.unit(b - a), (3.4, 2.8, float(np.linalg.norm(b - a)) * 0.92), "air")
            d = W.unit(pts[-1] - pts[-2])
            s = W.unit(np.cross(NEAR, d))
            for g in (-1.0, 1.0):
                v = W.unit(-d + s * 0.85 * g)
                f.plate(pts[-1] + d * 5.0 + v * 6.2, NEAR, v, (3.4, 2.8, 9.4), "air")
    for y0, day in ((8.0, True), (-104.0, False)):
        for i in range(12):                                       # the land, a block with a slope to the sea
            x = -94.0 + 7.6 * (i + 0.5)
            t = 17.0 - (max(0, i - 8) * 4.6)
            m = max(1, round((t + 5.0) / 6.6))
            for j in range(m):
                f.plate(at(x, y0 - 5.0 + (t + 5.0) * (j + 0.5) / m, 0.0), NEAR, RIGHT, ((t + 5.0) / m * 0.9, 5.0, 7.0), "land")
            for g in range(2):
                f.plate(at(x, y0 + t + 1.4, -8.0 - 7.4 * g), UP, RIGHT, (6.8, 2.6, 7.0), "land")
        for r in range(2):                                        # the sea, two rows of ripples
            for i in range(14):
                x = 0.0 + 6.9 * (i + 0.5)
                if y0 + 7.0 * r < -8.0 or x > 14.0 or y0 > 0:
                    f.plate(at(x, y0 + 2.0 - 7.4 * r + 2.0 * math.sin(1.75 * i + r), 0.0), W.unit(NEAR + UP * 0.5), W.unit(at(1.0, 0.5 * math.cos(1.75 * i + r))), (5.0, 2.8, 6.9), "sea")
        for x, tall in ((-82.0, 9.0), (-66.0, 11.0)):              # trees
            b = y0 + 19.0
            f.plate(at(x, b + tall * 0.5, -4.0), NEAR, UP, (3.4, 3.4, tall * 0.94), "trunk")
            shell(f, at(x, b + tall + 6.4, -4.0), UP, RIGHT, NEAR, 7.4, 7.0, 6.4, 5, 9, "crown", thick=2.2)
        ring(2.0, y0 + 50.0, 48.0, 27.0, 1.0 if day else -1.0)
        if day:                                                   # up over the land at the left, out to the right above
            orb(f, 74.0, y0 + 84.0, 0.0, 10.0, "sun", 2.8)
            for k in range(12):
                a = TAU * k / 12
                d = at(math.cos(a), math.sin(a))
                f.plate(at(74.0, y0 + 84.0) + d * 16.4, NEAR, d, (2.8, 2.4, 6.0), "ray")
        else:
            pts = [(74.0 + 11.0 * math.cos(a), y0 + 82.0 + 11.0 * math.sin(a)) for a in [math.radians(50.0 + 260.0 * i / 9) for i in range(10)]]
            pts2 = [(79.0 + 9.4 * math.cos(a), y0 + 84.5 + 9.4 * math.sin(a)) for a in [math.radians(80.0 + 200.0 * i / 7) for i in range(8)]]
            for way, w in ((pts, 3.4), (pts2, 2.6)):
                for (xa, ya), (xb, yb) in zip(way, way[1:]):
                    bar(f, at(xa, ya), at(xb, yb), w, 3.0, "moon", 9.0)
            for x, y in ((-44.0, 86.0), (-20.0, 92.0), (44.0, 90.0), (-74.0, 78.0)):
                for k in range(4):
                    a = TAU * k / 4 + 0.4
                    d = at(math.cos(a), math.sin(a))
                    f.plate(at(x, y0 + y) + d * 2.8, NEAR, d, (2.0, 2.0, 5.0), "star")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def one_leap():
    """One leap of a frog, caught four times along the bow of it: sitting folded on the ground, thrown up with its hind legs stretched out straight behind, sailing at the top with its legs drawing in, and coming down hands first."""
    f = Figure()

    def frog(cx, cy, tilt, hind, fore):
        """hind and fore: joints from the hip and the shoulder, x ahead and y up, in the frog's own frame."""
        c, s = math.cos(tilt), math.sin(tilt)

        def to(x, y, z=0.0):
            return at(cx + c * x - s * y, cy + s * x + c * y, z)
        body(f, [to(-15.0, -1.0), to(-10.0, 0.6), to(-2.0, 2.4), to(6.0, 2.6), to(13.0, 1.4), to(18.0, 0.0)], [3.0, 6.0, 8.4, 8.4, 6.6, 2.6], [3.0, 6.4, 8.6, 9.0, 7.6, 3.0], 9, 12, "frog", thick=2.4)
        for z in (-1.0, 1.0):
            e = to(9.6, 11.0, 5.6 * z)
            shell(f, e, UP, RIGHT, NEAR, 4.4, 4.4, 4.0, 3, 6, "eye", thick=2.0)
            f.plate(e + at(1.0, 0.6, 5.4 * z), NEAR, RIGHT, (2.6, 2.0, 2.6), "eye")
            for way, z0, z1, w in ((hind, 7.0, 11.0, 5.2), (fore, 7.0, 9.0, 3.4)):
                pts = [to(x, y, z * (z0 + (z1 - z0) * i / (len(way) - 1))) for i, (x, y) in enumerate(way)]
                for i, (a, b) in enumerate(zip(pts, pts[1:])):
                    L = float(np.linalg.norm(b - a))
                    n = max(1, round(L / 6.4))
                    t = W.unit(b - a)
                    v = W.unit(np.cross(NEAR, t))
                    ww = w * (1.0 - 0.26 * i)
                    for k in range(n):
                        f.plate(a + (b - a) * (k + 0.5) / n, W.unit(np.cross(t, v)), t, (ww, ww * 0.8, L / n * 0.92), "leg")
                e = pts[-1]
                t = W.unit(pts[-1] - pts[-2])
                v = W.unit(np.cross(NEAR, t))
                for g in (-1.0, 0.0, 1.0):                         # toes
                    d = W.unit(t + v * 0.55 * g)
                    f.plate(e + d * 3.8, NEAR, d, (1.9, 1.9, 5.6), "toe")
    G = -66.0
    frog(-70.0, G + 21.0, 0.62, [(-11.0, -4.0), (2.0, -4.0), (-11.0, -12.0), (-1.0, -17.0)], [(9.0, -4.0), (7.0, -12.0), (9.0, -23.0)])
    frog(-37.0, 30.0, 0.92, [(-12.0, -2.0), (-24.0, -5.0), (-36.0, -2.0), (-45.0, -5.0)], [(8.0, -5.0), (1.0, -10.0), (-7.0, -11.0)])
    frog(33.0, 58.0, 0.0, [(-11.0, -2.0), (-20.0, -11.0), (-31.0, -5.0), (-39.0, -10.0)], [(9.0, -5.0), (15.0, -11.0), (22.0, -9.0)])
    frog(72.0, -18.0, -0.80, [(-11.0, 0.0), (-13.0, -11.0), (-23.0, -5.0), (-29.0, -11.0)], [(9.0, -4.0), (18.0, -8.0), (27.0, -4.0)])
    for i in range(30):                                           # the bow it makes
        q = (i + 0.5) / 30
        x = -62.0 + 150.0 * q
        y = G + 24.0 + 4 * 74.0 * q * (1.0 - q) * 0.86
        x1, y1 = x + 1.5, y + (4 * 74.0 * (1.0 - 2.0 * q) * 0.86 / 150.0) * 1.5
        f.plate(at(x, y - 12.0, 0.0), NEAR, W.unit(at(x1 - x, y1 - y)), (2.0, 2.0, 4.0), "path")
    for i in range(25):                                           # the ground
        x = -96.0 + 7.7 * (i + 0.5)
        for g in range(4):
            f.plate(at(x, G - 4.0 + 1.2 * math.sin(1.9 * i + g), 12.0 - 7.4 * g), W.unit(UP + RIGHT * 0.12 * math.sin(2.0 * i + g)), RIGHT, (6.8, 3.4, 7.1), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def one_wingbeat():
    """One beat of a bird's wings in four pictures, the same gull each time and all flying to the right: wings thrown straight up, wings coming down and out to the sides, wings swept right down under the body, and wings folding at the wrist to come up again."""
    f = Figure()

    def gull(cx, cy, arm, hand):
        """arm and hand: how high each half of the wing points, in radians from level."""
        way = [(-25.0, 1.0), (-18.0, 0.6), (-9.0, 0.0), (2.0, 0.0), (11.0, 1.0), (17.0, 3.0), (22.0, 4.0)]
        body(f, [at(cx + x, cy + y) for x, y in way], [1.8, 3.0, 4.4, 5.2, 4.2, 4.6, 2.6], [1.8, 3.0, 4.4, 5.0, 4.2, 4.4, 2.4], 9, 10, "gull", thick=2.4)
        f.plate(at(cx + 26.4, cy + 3.4), NEAR, W.unit(at(1.0, -0.15)), (2.4, 2.4, 6.0), "bill")
        for g in (-1.0, 0.0, 1.0):                                # the tail
            d = W.unit(at(-1.0, 0.04, 0.32 * g))
            f.plate(at(cx - 26.0, cy + 1.0, 2.4 * g) + d * 5.0, UP, d, (4.0, 2.0, 9.6), "tail")
        for z in (-1.0, 1.0):
            p = at(cx + 3.0, cy + 3.0, 4.6 * z)
            for k in range(7):
                a = arm if k < 3 else hand
                d = W.unit(UP * math.sin(a) + NEAR * math.cos(a) * z - RIGHT * (0.0 if k < 3 else 0.30))
                step = 6.0
                p1 = p + d * step
                c = 21.0 - 2.2 * k if k < 6 else 6.0              # how broad it is there
                n = W.unit(np.cross(d, RIGHT))
                m = 2 if c > 9.0 else 1
                for j in range(m):
                    f.plate((p + p1) * 0.5 + RIGHT * (4.0 - c * (j + 0.5) / m), n, RIGHT, (step * 0.90, 2.4, c / m * 0.92), "wing")
                p = p1
    gull(-48.0, 32.0, 1.25, 1.42)
    gull(43.0, 34.0, 0.35, 0.10)
    gull(-43.0, -30.0, -0.80, -1.15)
    gull(44.0, -40.0, 0.95, -0.75)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThereAndBack": (there_and_back, "Why the wind on a coast turns round: by day a ring of air in from the sea under the sun, by night the same ring the other way under the moon", "It has never once kept what it took. Each element is its own plant."),
    "OneLeap": (one_leap, "One leap of a frog caught four times along its bow: folded, thrown up with legs straight behind, sailing, coming down hands first", "It decided to be over there, and most of the work was already done. Each element is its own plant."),
    "OneWingbeat": (one_wingbeat, "One beat of a gull's wings in four pictures: straight up, out to the sides, swept down, folding at the wrist", "Down is the word that keeps it up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
