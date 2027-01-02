#!/usr/bin/env python3
"""Lessons on a wall: lion or tiger, rhinoceros or hippopotamus, puffin or penguin."""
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
        return s and near > 4.4, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (4.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for j in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def mane_or_stripes():
    """A lion's head and a tiger's side by side, face on: the lion's in a great ruff of hair that goes all the way round, the tiger's bare, with stripes cut across the brow and cheeks and a short ruff at the jaw."""
    f = Figure()

    def face(x, tiger):
        c = at(x, 0.0)
        K = 1.12 if tiger else 0.96                              # the tiger's head is the more to see
        eyes = [(14.0 * g, 9.0) for g in (-1.0, 1.0)]

        def gone(X, Y):
            if any(((X - a) / 7.0) ** 2 + ((Y - b) / 5.0) ** 2 < 1.0 for a, b in eyes):
                return True
            return False
        s = 4.0
        for i in range(-10, 10):
            for j in range(-11, 12):
                X, Y = s * (i + 0.5), s * (j + 0.5) + 2.0
                u = abs(X)
                if tiger:
                    if j % 3 == 0 and ((Y > 17.0 and 3.0 < u < 19.0) or (-26.0 < Y < 34.0 and u > 21.0)):
                        continue                                 # a stripe
                    Y += 0.20 * max(0.0, u - 4.0) if Y > 17.0 else 0.26 * max(0.0, u - 18.0)
                q = (X / 36.0) ** 2 + (Y / (41.0 if Y > 0 else 38.0)) ** 2
                if q > 1.0 or gone(X, Y):
                    continue
                z = 17.0 * math.sqrt(1.0 - q)
                f.plate(c + at(X * K, Y * K, z + 2.0), W.unit(NEAR + RIGHT * X * 0.016 + UP * Y * 0.014), UP, (s * K * 0.93, 3.0, s * K * 0.93), "face")
        for k in range(26):                                      # round the back of it
            a = TAU * k / 26
            for z, r in ((-5.0, 0.98), (-14.0, 0.84)):
                f.plate(c + at(36.0 * K * r * math.cos(a), 39.0 * K * r * math.sin(a) + 2.0, z), W.unit(at(math.cos(a), math.sin(a), -0.3)), at(-math.sin(a), math.cos(a)), (8.4, 3.0, 8.6 * K), "back")
        # bridge of the nose, muzzle, chin
        for i in range(6):
            f.plate(c + at(0.0, (12.0 - 4.4 * i) * K, 21.0 + 2.6 * i), W.unit(NEAR + UP * 0.25), UP, (8.0 + 1.2 * i, 3.4, 4.2 * K), "nose")
        f.plate(c + at(0.0, -14.0 * K, 38.0), W.unit(NEAR + UP * 0.2), UP, (19.0, 4.4, 5.4), "nose")
        f.plate(c + at(0.0, -19.6 * K, 38.0), W.unit(NEAR), UP, (9.0, 4.0, 5.0), "nose")
        for g in (-1.0, 1.0):
            m = c + at(10.6 * g, -21.0 * K, 25.0)
            shell(f, m, UP, RIGHT, NEAR, 8.0, 10.6, 9.0, 5, 13, "muzzle", thick=2.8)
            for j in range(3):                                   # whiskers
                w = W.unit(at(g, 0.24 - 0.24 * j, -0.05))
                f.plate(m + w * 22.0 + NEAR * 5.0, NEAR, w, (1.8, 1.8, 20.0), "whisker")
            string(f, [c + at(2.0 * g, -29.5 * K, 33.0), c + at(9.0 * g, -33.0 * K, 30.0), c + at(18.0 * g, -31.0 * K, 24.0)], [2.8, 2.8, 2.4], 0.9, "mouth", step=5.4)
            e = c + at(27.0 * g * K, 37.0 * K, 2.0)              # a round ear
            for r, m2 in ((11.0, 11), (5.4, 6)):
                for k in range(m2):
                    a = TAU * k / m2
                    f.plate(e + at(r * math.cos(a), r * math.sin(a), 3.0 if r > 8 else 0.0), W.unit(NEAR + at(math.cos(a), math.sin(a)) * 0.4), at(-math.sin(a), math.cos(a)), (5.0, 3.0, TAU * r / m2 * 0.86), "ear")
            if tiger:                                            # the ruff at the jaw
                for k in range(6):
                    a = math.radians(-12.0 - 13.0 * k)
                    d = at(math.cos(a) * g, math.sin(a), -0.1)
                    r0 = c + at(38.0 * K * math.cos(a) * g, 38.0 * K * math.sin(a), 0.0)
                    string(f, [r0, r0 + d * 9.0, r0 + d * 17.0 - UP * 4.0], [7.4, 6.4, 2.8], 0.5, "ruff", step=6.0)
        f.plate(c + at(0.0, -38.0 * K, 25.0), W.unit(NEAR - UP * 0.4), RIGHT, (7.0, 3.4, 15.0), "chin")
        if not tiger:
            for ring, (r, n, L, z) in enumerate(((39.0, 26, 17.0, -2.0), (47.0, 29, 19.0, -10.0), (55.0, 32, 18.0, -18.0))):
                for k in range(n):                               # hair, three deep
                    a = TAU * (k + 0.5 * (ring % 2)) / n
                    if ring == 0 and 0.62 < a < math.pi - 0.62 and (0.62 < a < 1.05 or a > math.pi - 1.05):
                        continue
                    d = at(math.cos(a), math.sin(a), -0.25)
                    droop = at(0.0, -0.30, 0.0)
                    p0 = c + at(r * math.cos(a), r * 1.04 * math.sin(a) - (4.0 if math.sin(a) < 0 else 0.0), z)
                    L2 = L * (1.0 + 0.16 * math.sin(5.0 * k + ring))
                    string(f, [p0, p0 + (d + droop * 0.5) * L2 * 0.55, p0 + (d + droop) * L2], [6.4, 5.8, 3.0], 0.55, "mane", step=7.4)
    face(-58.0, False)
    face(66.0, True)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


RHINO = [(-60, 18), (-66, 8), (-66, -8), (-60, -18), (-62, -32), (-64, -44), (-46, -44), (-46, -32), (-42, -20), (-24, -18), (0, -20), (18, -16), (22, -28), (21, -44), (38, -44), (37, -30), (39, -14), (46, -8), (56, -18), (68, -28), (80, -27), (84, -18), (81, -7), (72, 0), (62, 6), (50, 14), (42, 20), (28, 30), (14, 27), (0, 24), (-20, 28), (-42, 28)]
HIPPO = [(-62, 14), (-68, 2), (-66, -14), (-60, -24), (-60, -36), (-44, -36), (-42, -26), (-20, -30), (6, -30), (20, -25), (22, -36), (38, -36), (38, -22), (46, -14), (56, -20), (72, -23), (84, -18), (87, -6), (84, 6), (72, 6), (62, 14), (58, 21), (48, 22), (36, 22), (16, 25), (-10, 27), (-40, 25)]


def horn_or_mouth():
    """A rhinoceros and a hippopotamus, one over the other, side on: the rhinoceros with two horns on its nose, a hump at the shoulder and folds in its hide, the hippopotamus low and round as a barrel on short legs, a huge blunt muzzle and small ears, standing at the edge of the water."""
    f = Figure()
    shape(f, RHINO, -6.0, 52.0, 1.02, "rhino", deep=19.0, holes=((57.0, -5.0, 3.4),) + tuple((-38.0 + 1.2 * j, 22.0 - 4.6 * j, 2.2) for j in range(8)) + tuple((17.0 - 0.8 * j, 24.0 - 4.6 * j, 2.2) for j in range(8)))
    shape(f, HIPPO, 6.0, -52.0, 1.02, "hippo", deep=24.0, holes=((57.0, 9.0, 3.4),) + tuple((58.0 + 4.6 * j, -12.0 + 0.5 * j, 2.5) for j in range(6)), flip=-1.0)
    for g in (-1.0, 1.0):                                        # horns with some body to them, and ears
        for a, b, w in (((77.0, -5.0), (88.0, 27.0), 11.0), ((65.0, 4.0), (69.0, 20.0), 8.0)):
            p, q = at(-6.0 + 1.02 * a[0], 52.0 + 1.02 * a[1], 4.0 * g), at(-6.0 + 1.02 * b[0], 52.0 + 1.02 * b[1], 1.0 * g)
            string(f, [p, (p + q) / 2 + RIGHT * 3.0 - UP * 1.0, q], [w, w * 0.72, 3.0], 0.75, "horn", step=5.4)
        for ox, oy, s, x, y, L in ((-6.0, 52.0, 1.0, 43.0, 22.0, 15.0), (6.0, -52.0, -1.0, 45.0, 23.0, 9.0)):
            b = at(ox + s * x, oy + y, 9.0 * g)
            string(f, [b, b + at(-s * 2.0, L * 0.6, 3.0 * g), b + at(-s * 1.0, L, 4.0 * g)], [5.4, 7.0, 3.4], 0.5, "ear", step=5.0)
        shell(f, at(6.0 - 82.0, -52.0 + 10.0, 9.0 * g), UP, RIGHT, NEAR, 4.4, 5.4, 4.0, 3, 7, "nostril", thick=2.4)
        shell(f, at(6.0 - 57.0, -52.0 + 20.0, 11.0 * g), UP, RIGHT, NEAR, 4.6, 6.0, 4.0, 3, 8, "brow", thick=2.4)
    for ox, oy, s, foot, legs in ((-6.0, 52.0, 1.0, -44.0, ((-50.0, 11.0), (28.0, -11.0))), (6.0, -52.0, -1.0, -36.0, ((-48.0, 11.0), (28.0, -10.0)))):
        for x, a in legs:
            b = at(ox + s * x, oy - 14.0, -20.0)
            hose(f, [b, b + at(s * a * 0.6, (foot + 14.0) * 0.5), at(ox + s * (x + a), oy + foot + 1.0, -20.0)], 9.0, 8.0, 4, "leg", around=8)
        for i in range(17):
            x = -84.0 + 10.4 * i
            for z in (-28.0, -14.0, 0.0, 14.0, 28.0):
                wet = s < 0 and x < -20.0
                f.plate(at(ox + x, oy + 1.02 * foot - 5.0 + (1.6 if wet else 0.8) * math.sin(1.2 * i + z), z), UP, RIGHT, ((5.0 if wet else 12.8), 3.8 if not wet else 2.6, 9.6), "water" if wet else "ground")
    b = at(-6.0 - 66.0, 66.0)                                    # tails
    string(f, [b, b + at(-7.0, -10.0), b + at(-7.0, -27.0)], [4.0, 3.4, 4.6], 0.95, "tail", step=6.4)
    b = at(6.0 + 68.0, -46.0)
    string(f, [b, b + at(6.0, -7.0), b + at(5.0, -16.0)], [4.6, 4.0, 3.4], 0.95, "tail", step=5.4)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def far_ends():
    """A puffin and a penguin side by side, one from each end of the world: the puffin small on a tuft of grass, with a deep striped bill as tall as its face and little fish hung across it, wings half open to fly, the penguin tall on the ice with a thin bill and stiff flippers."""
    f = Figure()

    def bird(o, s, H, wide, part):
        """Upright, facing s, H high."""
        d = RIGHT * s
        pts = [o + UP * H * a + d * H * b for a, b in ((0.03, -0.05), (0.16, -0.01), (0.36, 0.03), (0.55, 0.02), (0.69, 0.0), (0.76, 0.01))]
        hs = [H * wide * k for k in (0.34, 0.84, 1.0, 0.92, 0.62, 0.46)]
        body(f, pts, hs, [h * 0.88 for h in hs], max(9, int(H / 6.6)), 17, part, thick=3.0)
        return d
    # from the south
    o = at(54.0, -92.0)
    H = 178.0
    d = bird(o, -1.0, H, 0.19, "penguin")
    h = o + UP * H * 0.835 + d * 3.0
    shell(f, h, UP, d, NEAR, 17.0, 19.0, 16.0, 9, 17, "head", thick=3.0, skip=lambda p: math.hypot(float((p - h) @ d) - 7.0, float((p - h) @ UP) - 3.0) < 4.0)
    string(f, [h + d * 16.0 + UP * 1.0, h + d * 32.0 + UP * 1.0, h + d * 47.0 - UP * 6.0], [9.0, 6.4, 3.0], 0.8, "bill", step=6.0)
    for g in (-1.0, 1.0):
        b = o + UP * H * 0.62 + NEAR * g * 26.0 - d * 2.0
        for q, w in ((0.0, 13.0), (1.0, 14.0), (2.0, 14.0), (3.0, 13.0), (4.0, 11.0), (5.0, 8.0), (6.0, 5.0)):
            f.plate(b - UP * 10.0 * q - d * (2.6 * q + 0.3 * q * q) + NEAR * g * (4.0 + 1.0 * q), W.unit(NEAR * g + UP * 0.1), W.unit(-UP - d * (0.26 + 0.06 * q)), (w, 3.4, 9.8), "flipper")
        for k in (-1.0, 0.0, 1.0):
            string(f, [o + NEAR * g * 13.0 + d * 6.0 + UP * 1.0, o + NEAR * (g * 13.0 + 6.0 * k) + d * 24.0 - UP * 2.0], [6.0, 5.0], 0.7, "foot", step=6.0)
    string(f, [o + UP * 8.0 - d * 20.0, o - d * 33.0 - UP * 1.0], [11.0, 5.0], 0.5, "tail", step=6.0)
    for i in range(9):
        for j in range(5):
            x, z = 54.0 - 46.0 + 11.4 * i, -30.0 + 15.0 * j
            f.plate(at(x, -98.0 - (1.0 if (i + j) % 2 else 0.0), z), UP, RIGHT, (14.0, 5.0, 10.6), "ice")
            if j == 4 or i in (0, 8):
                f.plate(at(x, -108.0, z), NEAR if j == 4 else RIGHT * (i - 4.0) / 4.0, UP, (10.4, 4.0, 10.0), "ice")
    # from the north
    o = at(-62.0, -52.0)
    H = 100.0
    d = bird(o, 1.0, H, 0.26, "puffin")
    h = o + UP * H * 0.90 + d * 3.0
    eye = h + d * 5.0 + UP * 5.0
    shell(f, h, UP, d, NEAR, 18.0, 19.0, 16.0, 9, 17, "head", thick=3.0, skip=lambda p: math.hypot(float((p - eye) @ d), float((p - eye) @ UP)) < 4.6)
    for i in range(6):                                           # a deep bill in upright stripes
        q = (i + 0.5) / 6
        tall = 27.0 * (1.0 - q ** 1.7) + 4.0
        n = max(1, round(tall / 6.4))
        for k in range(n):
            y = tall * ((k + 0.5) / n - 0.5) - 3.0 - 7.0 * q * q
            for g in (-1.0, 1.0):
                f.plate(h + d * (15.5 + 32.0 * q) + UP * y + NEAR * g * (6.4 - 5.0 * q), W.unit(NEAR * g + d * 0.24), UP, (3.8 if i in (1, 3) else 5.0, 3.0, tall / n * 0.94), "bill")
    for k in range(3):                                           # what it has caught, crosswise
        c = h + d * (21.0 + 9.0 * k) - UP * (20.0 - 2.4 * k)
        for g in (-1.0, 1.0):
            string(f, [c + NEAR * g * 3.0, c + NEAR * g * 12.0 - UP * 7.0, c + NEAR * g * 16.0 - UP * 21.0], [3.4, 5.2, 2.0], 0.6, "fish", step=5.4)
    for g in (-1.0, 1.0):                                        # wings up
        b = o + UP * H * 0.60 + NEAR * g * 22.0 - d * 7.0
        v = W.unit(UP * 0.62 - d * 0.70 + NEAR * g * 0.50)
        e = W.unit(np.cross(v, NEAR * g + UP * 0.2))
        for i in range(7):
            q = (i + 0.5) / 7
            w = 21.0 * (1.0 - 0.7 * q * q)
            for t in (-1.0, 1.0):
                f.plate(b + v * 52.0 * q + e * t * w * 0.26, W.unit(np.cross(e, v)), v, (w * 0.47, 3.0, 6.8), "wing")
        for k in (-1.0, 0.0, 1.0):
            string(f, [o + NEAR * g * 9.0 + d * 4.0, o + NEAR * (g * 9.0 + 5.0 * k) + d * 17.0 - UP * 3.0], [5.0, 4.4], 0.7, "foot", step=5.4)
    for i in range(9):                                           # a turf over rock
        for j in range(5):
            x, z = -62.0 - 44.0 + 11.0 * i, -28.0 + 14.0 * j
            f.plate(at(x, -58.0 - 0.10 * abs(i - 4) ** 2.4, z), W.unit(UP + RIGHT * 0.09 * (i - 4)), RIGHT, (13.0, 5.0, 10.2), "turf")
            if j in (0, 4) and abs(i - 4) < 4:
                for y in range(4):
                    if (i * 3 + y * 5) % 7 != 0:
                        f.plate(at(x, -68.0 - 10.4 * y - 0.10 * abs(i - 4) ** 2.4, z * (1.0 - 0.05 * y)), W.unit(NEAR * (j - 2)), UP, (10.0, 5.0, 9.6), "rock")
    for k in range(11):
        r = at(-62.0 - 42.0 + 8.4 * k, -56.0, 24.0 * math.sin(2.0 * k))
        string(f, [r, r + at(3.0 * math.sin(k), 10.0), r + at(8.0 * math.sin(1.7 * k), 17.0 + 3.0 * math.sin(k))], [3.0, 2.8, 2.0], 0.8, "grass", step=6.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ManeOrStripes": (mane_or_stripes, "A lion's head beside a tiger's, face on: one in a great ruff of hair, one with stripes cut across it", "One wears its crown outside and the other had it written on. Each element is its own plant."),
    "HornOrMouth": (horn_or_mouth, "A rhinoceros over a hippopotamus, side on: two horns and a hump, a barrel and a great blunt mouth", "Give both of them the path. Each element is its own plant."),
    "FarEnds": (far_ends, "A puffin on a grassy rock beside a penguin on the ice: a deep striped bill with fish across it, and a thin one", "They have never met. There is a whole world in the way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
