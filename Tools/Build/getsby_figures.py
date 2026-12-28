#!/usr/bin/env python3
"""How they get by: a gibbon, a tortoise and a grasshopper."""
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


def hand_over_hand():
    """How a gibbon travels, in three pictures along one long bough: hanging by one arm with its legs tucked and the other arm trailing, at the bottom of the swing with both long arms spread between two holds, and hanging from the far hand with the first one let go and reaching on."""
    f = Figure()
    B = 26.0

    def ape(x, y, tilt, near, far, tuck, k=1.0):
        """x, y: its shoulders; near, far: where each hand is; tuck: how far the knees are drawn up."""
        down = W.unit(at(-math.sin(tilt), -math.cos(tilt)))
        out = W.unit(np.cross(down, NEAR))                               # to its front
        c = at(x, y)
        body(f, [c + down * q * k for q in (-2.0, 5.0, 13.0, 21.0, 28.0)], [5.4 * k, 9.0 * k, 8.0 * k, 6.8 * k, 5.4 * k], [5.4 * k, 8.0 * k, 7.2 * k, 6.4 * k, 5.0 * k], 5, 9, "body", thick=2.8)
        h = c - down * 9.0 * k + out * 6.0 * k                           # a small round head, a pale ring of face
        shell(f, h, UP, RIGHT, NEAR, 8.0 * k, 8.4 * k, 8.0 * k, 4, 8, "head", thick=2.8)
        f.plate(h + out * 9.6 * k - UP * 1.4 * k, out, UP, (6.4 * k, 4.0, 6.4 * k), "muzzle")
        for g in (-1.0, 1.0):
            f.plate(h + out * 5.0 * k + UP * 2.6 * k + NEAR * 8.6 * g * k, W.unit(NEAR * g + out * 0.4), UP, (3.4, 2.6, 3.4), "eye")
        for g, hand in ((1.0, near), (-1.0, far)):                       # arms longer than all the rest of it
            a = c + down * 3.0 * k + NEAR * 8.0 * g * k
            b = at(hand[0], hand[1], 4.0 * g)
            e = (a + b) / 2 + W.unit(np.cross(NEAR, b - a)) * 3.0 * g
            bar(f, a, e, 5.4 * k, 4.6, "arm", 5.6)
            bar(f, e, b, 4.4 * k, 4.0, "arm", 5.6)
            v = W.unit(b - e)
            f.plate(b + v * 3.0, NEAR, v, (5.6 * k, 5.0, 6.0), "hand")
        for g in (-1.0, 1.0):
            hip = c + down * 27.0 * k + NEAR * 5.4 * g * k
            kn = hip + W.unit(out * (0.3 + tuck) + down * (1.0 - 0.6 * tuck)) * 15.0 * k + out * 2.0 * g
            ft = kn + W.unit(down * 0.7 - out * (0.2 + 0.5 * tuck)) * 13.0 * k
            bar(f, hip, kn, 6.4 * k, 5.4, "leg", 5.0)
            bar(f, kn, ft, 4.6 * k, 4.2, "leg", 5.0)
            f.plate(ft + out * 3.0, down, out, (4.4 * k, 3.0, 9.0 * k), "foot")
    ape(-66.0, B - 48.0, -0.18, (-58.0, B - 9.0), (-93.0, B - 74.0), 0.8)
    ape(0.0, B - 50.0, 0.0, (-32.0, B - 9.0), (32.0, B - 9.0), 0.5)
    ape(64.0, B - 48.0, 0.18, (93.0, B - 26.0), (56.0, B - 9.0), 0.8)
    n = 27
    for i in range(n):                                                   # the bough
        x = -97.0 + 194.0 * (i + 0.5) / n
        r = 6.0 + 0.9 * math.sin(1.9 * i)
        for j in range(7):
            a = TAU * (j + 0.5 * (i % 2)) / 7
            o = UP * math.cos(a) + NEAR * math.sin(a)
            f.plate(at(x, B + 1.4 * math.sin(0.4 * i)) + o * r, o, RIGHT, (5.2, 2.8, 194.0 / n * 0.92), "bough")
    for i, x in enumerate((-80.0, -38.0, 8.0, 44.0, 84.0)):              # leaves above it
        for g in (-1.0, 0.0, 1.0):
            v = W.unit(at(0.75 * g, 1.0, 0.4 * math.sin(i + g)))
            for j, w in enumerate((3.0, 7.0, 8.4, 5.4)):
                f.plate(at(x, B + 7.0) + v * (3.0 + 4.6 * j), W.unit(NEAR - UP * 0.2), v, (w, 2.2, 4.3), "leaf")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def nobody_home():
    """How a tortoise shuts up its house, in three pictures side on, two over one: walking with its neck stretched out, stopped with its head half in and its legs drawing up, and nothing left but the domed shell with a claw or two at the holes."""
    f = Figure()

    def tortoise(cx, B, out, k=1.0):
        """out: 1 walking, 0 shut."""
        lift = 15.0 * out * k + 7.5
        a, b, d = 34.0 * k, 23.0 * k, 23.0 * k
        base = B + lift
        rows = 3
        for i in range(rows):                                            # the high dome, in big plates
            t0, t1 = 0.5 * math.pi * i / rows, 0.5 * math.pi * (i + 1) / rows
            t = (t0 + t1) / 2
            m = max(3, round(TAU * 29.0 * k * math.cos(t) / 16.5))
            for j in range(m):
                q = TAU * (j + 0.5 * (i % 2)) / m
                o = at(a * math.cos(t) * math.cos(q), b * math.sin(t), d * math.cos(t) * math.sin(q))
                nn = W.unit(at(math.cos(t) * math.cos(q) / a, math.sin(t) / b, math.cos(t) * math.sin(q) / d))
                along = W.unit(at(-a * math.sin(q), 0.0, d * math.cos(q)))
                w = math.hypot(a * math.sin(q), d * math.cos(q)) * math.cos(t) * TAU / m
                L = math.hypot(b * math.cos(t), 29.0 * k * math.sin(t)) * (t1 - t0)
                f.plate(at(cx, base) + o, nn, along, (L * 0.86, 3.6, w * 0.86), "shell")
                f.plate(at(cx, base) + o + nn * 3.6, nn, along, (L * 0.42, 3.0, w * 0.42), "boss")
        m = 22                                                           # the rim, flared
        for j in range(m):
            q = TAU * j / m
            o = at((a + 2.5) * math.cos(q), 0.0, (d + 2.5) * math.sin(q))
            f.plate(at(cx, base - 3.0) + o, W.unit(o + UP * 14.0), W.unit(at(-a * math.sin(q), 0.0, d * math.cos(q))), (7.0, 3.0, TAU * 31.0 * k / m * 0.88), "rim")
        for g in (-1.0, 1.0):
            for x in (-20.0, 21.0):
                if out > 0.1:
                    L = lift - 3.0
                    top = at(cx + x * k, base - 5.0, 21.0 * g * k)
                    for i in range(3):
                        f.plate(top - UP * L * (i + 0.5) / 3 + RIGHT * (2.4 * g if out > 0.9 else 0.0) * i, NEAR * g, UP, (12.0 * k, 8.0, L / 3 * 0.92), "leg")
                else:
                    for i in range(3):
                        f.plate(at(cx + (x + 3.6 * (i - 1)) * k, B + 2.6, (d - 1.0) * g), NEAR * g, UP, (2.6, 3.0, 4.6), "claw")
        if out > 0.1:
            neck = (26.0 if out > 0.9 else 7.0) * k
            root = at(cx + a * 0.95, base + 2.0)
            v = W.unit(at(1.0, 0.55 if out > 0.9 else 0.1))
            n = max(1, round(neck / 5.4))
            for i in range(n):
                for j in range(6):
                    t = TAU * j / 6
                    o = W.unit(np.cross(v, NEAR)) * math.cos(t) + NEAR * math.sin(t)
                    f.plate(root + v * neck * (i + 0.5) / n + o * 4.6 * k, o, v, (4.8 * k, 2.6, neck / n * 0.9), "neck")
            h = root + v * (neck + 5.0 * k)
            for e, w in ((-3.4, 9.0), (1.4, 11.0), (6.0, 7.4)):
                for g in (-1.0, 1.0):
                    f.plate(h + RIGHT * e * k + NEAR * 3.0 * g * k, NEAR * g, RIGHT, (w * k, 4.0, 4.4 * k), "head")
            for g in (-1.0, 1.0):
                f.plate(h + at(2.6 * k, 2.0 * k, 6.6 * g * k), NEAR * g, UP, (3.0, 2.4, 3.0), "eye")
            for i in range(2):
                f.plate(at(cx - a - (2.0 + 4.0 * i), base - 3.0 - 2.0 * i), UP, RIGHT, (4.4 - 1.6 * i, 3.4, 4.6), "tail")
        for i in range(13):
            for g in range(3):
                f.plate(at(cx - 46.0 + 7.6 * i, B - 2.4 + 0.5 * math.sin(1.7 * i + g), 18.0 - 18.0 * g), UP, RIGHT, (16.0, 4.0, 7.1), "ground")
    tortoise(-54.0, 16.0, 1.0)
    tortoise(50.0, 16.0, 0.45)
    tortoise(0.0, -68.0, 0.0, 1.15)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def two_folded_levers():
    """How a grasshopper jumps, in three pictures along the bow of it: crouched on the ground with its hind knees folded high above its back, thrown up with both hind legs kicked out straight behind, and flying with four wings spread."""
    f = Figure()
    B = -66.0

    def hopper(cx, cy, tilt, legs, wings, k=1.0):
        d = at(math.cos(tilt), math.sin(tilt))
        u = W.unit(np.cross(d, NEAR))
        c = at(cx, cy)
        P = lambda a, b, z=0.0: c + d * a * k + u * b * k + NEAR * z * k
        side = ((-29, -2), (-27, 2.6), (-10, 6), (6, 8), (15, 10.5), (21, 10), (25, 4), (24.5, -5), (21, -11), (16, -9.5), (13, -6.5), (0, -7.5), (-14, -6))
        q = [P(a, b) for a, b in side]                                   # body and blunt horse's face in one outline
        shape(f, [(float(p @ RIGHT), float(p @ UP)) for p in q], 0.0, 0.0, 1.0, "body", deep=4.0, step=4.8)
        for g in (-1.0, 1.0):
            f.plate(P(19, 4, 9.6 * g), NEAR * g, u, (4.4 * k, 3.0, 5.0 * k), "eye")
            bar(f, P(24, 9, 2.4 * g), P(40, 18, 6.0 * g), 2.2, 2.0, "feeler", 5.2)
            for a0, a1 in ((10, 15), (3, -2)):                           # four small legs
                kn = P(a0 + 0.6 * (a1 - a0) + 2.0, -10, 11.0 * g)
                bar(f, P(a0, -4, 5.0 * g), kn, 2.6, 2.4, "leg", 4.8)
                end = at(float(kn @ RIGHT) + 2.0, B + 3.0, float(kn @ NEAR) + 2.0 * g) if legs == "folded" else P(a1 - 4, -19, 10.0 * g)
                bar(f, kn, end, 2.2, 2.2, "leg", 4.8)
            hip = P(-3, 0, 10.4 * g)
            if legs == "folded":
                knee, foot = P(-22, 26, 12.0 * g), at(cx - 20.0 * k, B + 3.4, 12.0 * g)
            else:
                knee, foot = P(-30, -9, 12.0 * g), P(-58, -20, 12.0 * g)
            v = W.unit(knee - hip)                                       # the great thigh, thick then thin
            L = float(np.linalg.norm(knee - hip))
            for i, w in enumerate((9.0, 11.0, 9.6, 7.4, 5.0, 4.4)):
                f.plate(hip + v * L * (i + 0.5) / 6, W.unit(NEAR * g), v, (w * k, 3.4, L / 6 * 0.93), "thigh")
            bar(f, knee, foot, 2.8, 2.6, "shin", 5.4)
            f.plate(foot + d * 1.5, UP, d, (3.0, 2.2, 6.0), "toe")
            if wings:                                                    # long narrow fore wing, broad pleated hind wing
                for (root, out, n, ch0, ch1) in ((8.0, W.unit(u + NEAR * 0.5 * g + d * 0.45), 9, 7.0, 12.5), (0.0, W.unit(u * 0.9 + NEAR * 0.8 * g - d * 0.42), 7, 7.0, 17.0)):
                    s = W.unit(np.cross(NEAR * g, out)) * (1.0 if g > 0 else 1.0)
                    s = W.unit(-d + out * float(d @ out))
                    for i in range(n):
                        w = ch0 + (ch1 - ch0) * math.sin(math.pi * (i + 0.8) / (n + 0.6))
                        m = max(1, round(w / 6.0))
                        for j in range(m):
                            f.plate(P(root, 6, 3.0 * g) + out * (4.0 + 5.2 * i) * k + s * w * (j + 0.5) / m, W.unit(np.cross(out, s)), out, (w / m * 0.88, 1.9, 4.8 * k), "wing")
            else:
                for i in range(6):                                       # wings laid along its back
                    f.plate(P(3 - 6.4 * i, 5.0 - 0.5 * i, 8.4 * g), W.unit(NEAR * g + u * 0.5), d, (6.2 * k, 2.4, 5.9 * k), "case")
    hopper(-54.0, B + 24.0, 0.12, "folded", False, 1.25)
    hopper(-20.0, 34.0, 0.72, "kicked", False, 1.0)
    hopper(62.0, 30.0, 0.05, "kicked", True, 1.0)
    ground(f, -98.0, -14.0, B, rows=4, deep=24.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HandOverHand": (hand_over_hand, "A gibbon travelling along a bough in three pictures: hanging by one arm, both long arms spread between two holds, and reaching on from the far hand.", "It keeps one hand on the world at a time. Each element is its own plant."),
    "NobodyHome": (nobody_home, "A tortoise shutting itself in, in three pictures: walking with its neck out, its head half in, and only the domed shell.", "It is in, but it is not in to you. Each element is its own plant."),
    "TwoFoldedLevers": (two_folded_levers, "A grasshopper jumping in three pictures: crouched with its knees above its back, kicked off with both legs straight, and flying with its wings spread.", "It is all knees until it is all sky. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
