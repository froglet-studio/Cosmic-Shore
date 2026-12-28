#!/usr/bin/env python3
"""A chimpanzee's fishing stem, a thrush's anvil, and two birds that share a trunk."""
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


def birdy(f, o, e, k, prof, bill, tail, part="bird", eye=(24.0, 3.0), wing=None):
    """A bird side on: e runs from its tail to its bill, its back on the upper side of that."""
    s = np.cross(e, NEAR)
    for x, c, h in prof:
        f.plate(o + e * (x * k) + s * (c * k), NEAR, s, (5.7 * k, 20.0 * k * min(1.0, h / 15.0), h * k), part)
    x, c, L, a, w = bill
    f.plate(o + e * ((x + L / 2) * k) + s * (c * k), NEAR, W.unit(e + s * a), (w * k, 4.0, L * k), "bill")
    x, c, L, a, w = tail
    d = W.unit(-e + s * a)
    for m in range(max(1, round(L / 7.0))):
        f.plate(o + e * (x * k) + s * (c * k) + d * ((3.5 + 7.0 * m) * k), NEAR, d, (w * k, 5.0, 6.5 * k), "tail")
    f.plate(o + e * (eye[0] * k) + s * (eye[1] * k) + NEAR * (12.2 * k), NEAR, e, (4.4 * k, 3.4, 4.4 * k), "eye")
    if wing:
        for m, (x, c, w) in enumerate(wing):
            f.plate(o + e * (x * k) + s * (c * k) + NEAR * (12.0 * k), NEAR, W.unit(-e - s * 0.1), (w * k, 3.4, 8.4 * k), "wing")


def goes_fishing():
    """A chimpanzee fishing for termites: the ape sat side on at the left with long arms and round ears, one hand reaching a thin stem into a hole in the side of a tall lumpy termite mound at the right, termites clinging along the stem."""
    f = Figure()
    for i in range(16):
        f.plate(at(-92.0 + 12.0 * i, -84.0 - 1.6 * (i % 2)), UP, RIGHT, (48.0, 9.0, 11.2), "ground")
    for j in range(17):                                                   # the mound
        y = -76.0 + 9.4 * j
        q = j / 16.0
        w = 36.0 * (1.0 - q) ** 0.72 + 7.0 + 3.0 * math.sin(2.1 * j)
        for i in range(5):
            a = (i - 2) * 0.62
            if j == 7 and i == 0:
                continue                                                 # the hole
            d = at(math.sin(a), 0.0, math.cos(a))
            f.plate(at(62.0 + 3.0 * math.sin(j * 1.3), y, -8.0) + d * w, W.unit(d + UP * 0.25), W.unit(np.cross(UP, d)), (8.9, 6.0, 0.6 * w + 1.4), "mound")
    X, Y = -48.0, -78.0                                                    # the ape, sat with knees up
    back = ((-13.0, 17.0, 0.0), (-13.5, 18.5, 7.0), (-13.0, 19.0, 14.0), (-11.6, 19.0, 21.0), (-9.4, 19.4, 28.0), (-7.0, 20.0, 35.0), (-4.0, 21.0, 42.0), (0.0, 21.0, 49.0), (3.0, 18.0, 56.0))
    for c, h, y in back:
        f.plate(at(X + c, Y + 6.0 + y), NEAR, RIGHT, (6.5, 28.0, h * 1.45), "ape")
    H = at(X + 14.0, Y + 78.0)
    for dy, dx, w in ((-10.0, 3.0, 20.0), (-3.6, 4.0, 27.0), (2.8, 1.0, 24.0), (9.2, -3.0, 21.0), (15.0, -5.0, 14.0)):
        f.plate(H + at(dx, dy), NEAR, RIGHT, (5.9, 22.0, w), "head")
    for w, dy in ((9.0, -8.6), (9.0, -3.6)):                             # the muzzle
        f.plate(H + at(20.0, dy), NEAR, RIGHT, (4.6, 14.0, w), "muzzle")
    f.plate(H + at(-6.0, 1.0, 13.0), NEAR, UP, (11.0, 4.0, 13.0), "ear")
    f.plate(H + at(10.0, 5.0, 12.6), NEAR, UP, (4.0, 3.0, 4.0), "eye")
    chain(f, ((X - 2.0, Y + 6.0), (X + 30.0, Y + 36.0), (X + 36.0, Y + 1.0), (X + 50.0, Y - 0.5)), 15.0, 8.0, "leg", 9.0, z=15.0)
    chain(f, ((X - 2.0, Y + 50.0), (X + 14.0, Y + 24.0), (X + 34.0, Y + 45.0)), 12.0, 8.0, "arm", 8.0, z=23.0)      # the near arm on its knee
    chain(f, ((X + 8.0, Y + 52.0), (X + 30.0, Y + 62.0), (X + 52.0, Y + 66.0)), 11.0, 8.0, "arm", 9.0, z=0.0)       # the far arm fishing
    a, b = at(X + 48.0, Y + 68.0), at(34.0, -10.0)
    chain(f, ((X + 50.0, Y + 68.0), (12.0, -5.0 - 9.0), (30.0, -11.0)), 3.0, 2.4, "stem", 3.0)
    for q in (0.25, 0.5, 0.75):                                          # termites on it
        c = at(X + 54.0 + (30.0 - X - 54.0) * q, -8.0 - 1.0 * q)
        for m, w in enumerate((3.4, 4.4)):
            f.plate(c + at(3.6 * m, 1.6), NEAR, RIGHT, (w, 4.0, 3.4), "termite")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def anvil():
    """A song thrush at its anvil: the spotted bird side on, leaning over to a whole snail that is crossing the flat stone where it breaks them, and bits of broken shell lying about its feet."""
    f = Figure()
    for i in range(16):
        f.plate(at(-92.0 + 12.0 * i, -74.0 - 1.6 * (i % 2)), UP, RIGHT, (50.0, 9.0, 11.2), "ground")
    e = W.unit(at(0.97, 0.24))
    K_ = 1.12
    birdy(f, at(-52.0, 0.0), e, K_, ((-22.0, 1.0, 12.0), (-16.0, 0.0, 19.0), (-10.0, -1.0, 24.0), (-4.0, -2.0, 27.0), (2.0, -2.4, 28.0), (8.0, -2.0, 26.0), (14.0, 0.0, 21.0), (20.0, 3.4, 15.0), (26.0, 5.0, 17.0), (32.0, 5.4, 18.0), (38.0, 5.4, 14.0)),
          (41.0, 5.0, 16.0, -0.45, 5.4), (-22.0, 2.0, 30.0, -0.12, 11.0), eye=(33.0, 8.0), wing=((6.0, 2.0, 10.0), (-2.0, 1.4, 13.0), (-10.0, 1.4, 12.0), (-18.0, 2.0, 9.0), (-26.0, 3.0, 6.0)))
    for g in (-1.0, 1.0):
        chain(f, ((-50.0 + 6.0 * g, -18.0), (-54.0 + 6.0 * g, -42.0), (-49.0 + 6.0 * g, -67.0)), 4.4, 3.6, "leg", 4.0, z=6.0 * g)
        for a in (-9.0, 0.0, 9.0):
            f.plate(at(-46.0 + 6.0 * g + (6.0 if a else 7.0), -68.0, 6.0 * g + a * 0.5), UP, W.unit(at(1.0, 0.0, a * 0.06)), (2.6, 2.8, 11.0), "leg")
    for i, (x, y) in enumerate(((-40.0, -11.0), (-31.0, -8.0), (-35.0, -1.0), (-26.0, 1.0), (-50.0, -13.0))):        # spots
        f.plate(at(x, y, 17.0), NEAR, UP, (4.0, 3.0, 5.0), "spot")
    for i, w in enumerate((56.0, 64.0)):                                  # the stone
        f.plate(at(54.0 + 2.0 * i, -55.0 - 8.4 * i), NEAR, RIGHT, (7.8, 42.0 + 3.0 * i, w), "stone")
    B = at(60.0, -24.0)                                                   # a whole snail on it, coming this way
    for i in range(7):
        x = -18.0 + 6.0 * i
        h = 2.0 * math.sqrt(21.0 ** 2 - x * x)
        f.plate(B + at(x, 0.0), NEAR, UP, (5.6, 20.0, h), "shell")
    for i in range(20):                                                  # the coil on its side
        q = i / 19.0
        a, rr = -2.2 - 2.1 * TAU * q, 18.0 * (1.0 - 0.86 * q)
        d = at(math.cos(a), math.sin(a))
        f.plate(B + d * rr + NEAR * 12.4, NEAR, W.unit(np.cross(d, NEAR)), (3.4, 4.0, max(3.0, rr * 2.1 * TAU / 19 * 0.8)), "coil")
    chain(f, ((86.0, -48.4), (60.0, -47.0), (36.0, -46.0), (26.0, -36.0)), 7.0, 9.0, "snail", 13.0)
    for g in (-1.0, 1.0):
        chain(f, ((24.0, -31.0), (16.0 - 2.0 * g, -20.0)), 2.6, 2.6, "feeler", 3.0, z=4.6 * g)
        f.plate(at(15.0 - 2.0 * g, -18.0, 4.6 * g), NEAR, UP, (4.2, 4.2, 4.2), "feeler")
    for x, y, a in ((10.0, -64.0, 0.4), (-12.0, -64.0, 1.2), (-76.0, -64.0, 0.6)):   # broken bits
        for m in range(4):
            d = at(math.cos(a + 0.8 * m), math.sin(a + 0.8 * m))
            f.plate(at(x, y) + d * 6.6, NEAR, W.unit(np.cross(d, NEAR)), (3.6, 10.0, 5.0), "bit")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def one_up_one_down():
    """Two birds that share a trunk by working it opposite ways: a tall trunk of rough bark in the middle, on its left a treecreeper going up with a thin curved bill and its stiff tail propped on the bark, on its right a nuthatch coming down head first with a straight dagger of a bill and a short tail."""
    f = Figure()
    for j in range(23):
        y = -110.0 + 9.4 * j
        for i in range(3):
            x = (i - 1) * 13.4 + 1.6 * math.sin(1.7 * j + 2.0 * i)
            f.plate(at(x, y + 3.0 * (i % 2), -20.0 + 2.0 * ((i * 2 + j) % 3)), NEAR, UP, (13.2, 10.0, 9.2), "bark")
    for x, y, g in ((0.0, 98.0, 1.0), (0.0, 78.0, -1.0)):                  # broken stubs
        chain(f, ((14.0 * g, y, -18.0), (34.0 * g, y + 12.0, -18.0), (52.0 * g, y + 14.0, -18.0)), 9.0, 5.0, "stub", 8.0)
    # creeper: climbing, close to the bark
    e = W.unit(at(0.16, 1.0)); o = at(-46.0, 12.0)
    # its back is away from the trunk
    s = W.unit(np.cross(e, NEAR))
    def bird(o, e, s, k, prof, bill, tail, tw, eye, wing):
        for x, c, h in prof:
            f.plate(o + e * (x * k) + s * (c * k), NEAR, s, (5.6 * k, 20.0 * k, h * k), "bird")
        chain(f, tuple((float((o + e * (a * k) + s * (b * k)) @ RIGHT), float((o + e * (a * k) + s * (b * k)) @ UP)) for a, b in bill), 5.0 * k, 2.6 * k, "bill", 4.0, 5.0)
        chain(f, tuple((float((o + e * (a * k) + s * (b * k)) @ RIGHT), float((o + e * (a * k) + s * (b * k)) @ UP)) for a, b in tail), tw * k, tw * 0.55 * k, "tail", 5.0)
        f.plate(o + e * (eye[0] * k) + s * (eye[1] * k) + NEAR * (11.0 * k), NEAR, e, (3.8 * k, 3.4, 3.8 * k), "eye")
        for x, c, w in wing:
            f.plate(o + e * (x * k) + s * (c * k) + NEAR * (11.6 * k), NEAR, e, (w * k, 3.4, 8.0 * k), "wing")
        for x in (-6.0, 5.0):
            a, b = o + e * (x * k) - s * (9.0 * k) + NEAR * 7.0, o + e * ((x + 5.0) * k) - s * (20.0 * k) + NEAR * 5.0
            bar(f, a, b, 3.4, 3.4, "foot", 6.0)
            for g in (-1.0, 0.0, 1.0):
                f.plate(b - s * 3.0 + e * (4.0 * g), NEAR, W.unit(-s + e * 0.8 * g), (2.4, 2.8, 8.0), "foot")
    bird(o, e, s, 1.25, ((-18.0, 0.0, 11.0), (-12.0, 0.0, 16.0), (-6.0, 0.6, 19.0), (0.0, 1.0, 20.0), (6.0, 1.0, 19.0), (12.0, 1.0, 17.0), (18.0, 0.0, 15.0), (24.0, -1.0, 11.0)),
         ((26.0, -1.0), (34.0, -3.0), (40.0, -8.0), (43.0, -14.0)), ((-19.0, -1.0), (-34.0, -6.0), (-50.0, -13.0)), 8.0, (20.0, 1.0), ((4.0, 3.0, 9.0), (-4.0, 3.0, 11.0), (-12.0, 3.0, 8.0)))
    e = W.unit(at(0.1, -1.0)); s = W.unit(np.cross(e, NEAR))
    bird(at(49.0, -20.0), e, s, 1.4, ((-18.0, 0.0, 13.0), (-12.0, 0.0, 19.0), (-6.0, 0.0, 23.0), (0.0, 0.0, 24.0), (6.0, 0.6, 23.0), (12.0, 1.4, 20.0), (18.0, 3.0, 18.0), (24.0, 4.0, 15.0)),
         ((26.0, 4.0), (34.0, 5.0), (43.0, 6.0)), ((-19.0, 1.0), (-32.0, 3.0)), 11.0, (20.0, 5.0), ((4.0, 3.0, 11.0), (-4.0, 3.0, 13.0), (-12.0, 3.0, 10.0), (-20.0, 3.0, 6.0)))
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GoesFishing": (goes_fishing, "A chimpanzee fishing termites out of their mound with a stem.", "Pick a good stem, and be patient. Each element is its own plant."),
    "Anvil": (anvil, "A song thrush and a snail at the stone where it breaks them, bits of old shell about its feet.", "It keeps one favourite stone. Each element is its own plant."),
    "OneUpOneDown": (one_up_one_down, "A treecreeper going up a trunk and a nuthatch coming down it head first.", "Neither has ever seen what the other finds. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
