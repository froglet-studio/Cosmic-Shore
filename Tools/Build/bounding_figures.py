#!/usr/bin/env python3
"""Fast work: one hop of a kangaroo, an owl and a mouse."""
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


def spring_heeled():
    """One hop of a kangaroo, caught four times from left to right: crouched low with its forelegs down and the tail flat behind, thrown up off its long hind feet, stretched out flat in the middle of the air with the tail straight back, and coming down feet first."""
    f = Figure()
    B = -46.0

    def roo(cx, cy, lean, thigh, shin, foot, tail, arms, k=1.0):
        """lean: the back's angle from level. thigh, shin, foot, tail, arms: which way each points, in turns of the picture."""
        dr = lambda a: at(math.cos(a), math.sin(a))
        h = dr(lean)
        u = dr(lean + math.pi / 2)
        hip = at(cx, cy)
        body(f, [hip - h * 7 * k, hip, hip + h * 10 * k, hip + h * 22 * k, hip + h * 30 * k], [5.0 * k, 10.0 * k, 9.4 * k, 6.4 * k, 3.6 * k], [4.8 * k, 8.4 * k, 7.6 * k, 5.2 * k, 3.4 * k], 7, 11, "body", thick=2.4)
        neck = dr(max(lean + 0.35, 0.55))
        s = hip + h * 28 * k + u * 1.0
        body(f, [s, s + neck * 8 * k, s + neck * 15 * k], [4.2 * k, 3.2 * k, 3.2 * k], [4.0 * k, 3.2 * k, 3.2 * k], 3, 8, "neck", thick=2.0)
        e = s + neck * 16.5 * k
        g = dr(min(0.05, lean - 0.5) if lean < 0.5 else -0.12)
        w = at(-float(g @ UP), float(g @ RIGHT))
        for z in (-1.0, 1.0):                                    # long ears first
            d = W.unit(w * 1.0 - g * 0.55 + NEAR * 0.35 * z)
            for i in range(2):
                f.plate(e + w * 3.0 + NEAR * 2.6 * z + d * (3.8 + 4.4 * i), W.unit(NEAR + g * 0.5), d, (4.2 - 1.0 * i, 2.0, 4.2), "ear")
            orb(f, *[float((e + g * 3.4 * k + w * 1.8 + NEAR * z * 4.0) @ v) for v in (RIGHT, UP, NEAR)], 1.5, "eye", 1.4)
        body(f, [e - g * 3 * k, e + g * 1.5 * k, e + g * 7 * k, e + g * 12 * k], [3.4 * k, 4.6 * k, 3.4 * k, 2.2 * k], [3.2 * k, 4.0 * k, 3.0 * k, 2.0 * k], 4, 8, "head", thick=2.0)
        for z in (-1.0, 1.0):
            side = NEAR * z * 7.4 * k
            a = hip + side + h * 1.0
            t = dr(thigh)
            body(f, [a - t * 3 * k, a + t * 4 * k, a + t * 11 * k, a + t * 17 * k], [6.0 * k, 7.4 * k, 5.2 * k, 3.2 * k], [3.4 * k, 4.0 * k, 3.4 * k, 2.8 * k], 4, 8, "thigh", thick=2.2)
            b = a + t * 17 * k
            c = b + dr(shin) * 17 * k
            bar(f, b, c, 4.6 * k, 4.2 * k, "shin", 5.6)
            bar(f, c, c + dr(foot) * 17 * k, 3.8 * k, 4.0 * k, "foot", 5.6)
            m = hip + h * 24 * k + NEAR * z * 5.6 * k - u * 2.0
            bar(f, m, m + dr(arms) * 8 * k, 3.2 * k, 3.0 * k, "arm", 4.4)
            bar(f, m + dr(arms) * 8 * k, m + dr(arms) * 8 * k + dr(arms + 0.9) * 7 * k, 2.6 * k, 2.6 * k, "arm", 4.0)
        p = hip - h * 8 * k                                       # the tail, thick at the root
        a0 = lean + math.pi
        for i in range(9):
            q = i / 8
            d = dr(a0 + (tail - a0) * min(1.0, 0.35 + 1.0 * q))
            r = (4.8 * (1 - q) + 1.4) * k
            for j in range(4 if i < 6 else 3):
                ang = TAU * j / (4 if i < 6 else 3) + 0.4
                o = W.unit(np.cross(d, NEAR)) * math.cos(ang) + NEAR * math.sin(ang)
                f.plate(p + d * 2.6 * k + o * r * 0.62, o, d, (r * 1.05, r * 0.6, 4.8 * k), "tail")
            p = p + d * 5.2 * k
    P = math.pi
    roo(-80.0, B + 20.0, 0.12, -0.55, P + 0.75, 0.0, P + 0.28, -1.5, 0.74)
    roo(-28.0, B + 42.0, 0.80, -1.75, -1.95, -1.35, P + 1.00, -0.7, 0.74)
    roo(34.0, B + 82.0, 0.16, P + 0.55, P + 0.10, P + 0.45, P - 0.10, -0.9, 0.74)
    roo(74.0, B + 41.0, 0.10, -0.50, -1.15, -0.35, P - 0.45, -0.8, 0.74)
    ground(f, -98.0, 98.0, B - 3.0, rows=5, deep=28.0)
    for x in (-12.0, 12.0, 44.0):                                   # tufts of dry grass
        for j in range(5):
            d = W.unit(at(0.35 * (j - 2), 1.0))
            f.plate(at(x + 1.8 * (j - 2), B + 0.4) + d * 5.0, NEAR, d, (1.7, 1.7, 8.6), "grass")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def not_a_sound():
    """An owl taking a mouse, in three pictures from left to right: gliding down with its wings spread wide while the mouse sits below, throwing its wings up and its feet forward over it, and lifting away with the mouse hanging from its claws and nothing on the ground but its own empty place."""
    f = Figure()
    B = -62.0

    def owl(cx, cy, up, feet, k=1.0):
        """Looking at you. up: how far the wings are lifted (turns of the picture from level); feet: how far down they reach."""
        P_ = lambda x, y, z=0.0: at(cx + k * x, cy + k * y, k * z)
        for g in (-1.0, 1.0):                                    # two round faces' halves, an eye in each
            c = P_(4.6 * g, 15.0, 9.0)
            f.plate(c + NEAR * 1.6, NEAR, UP, (3.2 * k, 3.0, 3.2 * k), "eye")
            for j in range(9):
                a = TAU * (j + 0.5) / 9
                o = at(math.cos(a), math.sin(a))
                if g * float(o @ RIGHT) < -0.55:
                    continue
                f.plate(c + o * 5.0 * k - NEAR * 1.0, W.unit(NEAR + o * 0.3), W.unit(at(-math.sin(a), math.cos(a))), (3.2 * k, 2.2, 3.1 * k), "face")
        f.plate(P_(0, 13.4, 11.6), W.unit(NEAR + UP * 0.6), W.unit(at(0, -1.0, 0.5)), (2.2, 2.2, 4.6), "beak")
        body(f, [P_(0, 23), P_(0, 19), P_(0, 11)], [5.6 * k, 10.0 * k, 10.0 * k], [4.6 * k, 7.0 * k, 6.6 * k], 3, 12, "head", thick=2.2, skip=lambda p: float(p @ NEAR) > 5.0 * k)
        body(f, [P_(0, 9), P_(0, 2), P_(0, -8), P_(0, -15)], [8.4 * k, 9.6 * k, 7.6 * k, 4.0 * k], [6.2 * k, 7.2 * k, 6.0 * k, 3.6 * k], 5, 12, "body", thick=2.2)
        for j in range(5):                                       # the short tail
            d = W.unit(at(0.24 * (j - 2), -1.0, -0.3))
            f.plate(P_(1.6 * (j - 2), -17, -2) + d * 6.0 * k, W.unit(NEAR + UP * 0.2), d, (3.2 * k, 2.0, 11.0 * k), "tail")
        for g in (-1.0, 1.0):                                    # broad wings with fingered ends
            a1, a2 = up, up * 1.35 - 0.10
            arm, hand = at(g * math.cos(a1), math.sin(a1)), at(g * math.cos(a2), math.sin(a2))
            s = P_(8.6 * g, 6.0, -1.0)
            el = s + arm * 17.0 * k
            for i in range(9):
                q = (i + 0.5) / 9
                along = arm if q < 0.5 else hand
                m = s + arm * 17.0 * k * min(1.0, q / 0.5) + hand * 18.0 * k * max(0.0, (q - 0.5) / 0.5)
                back = at(float(along @ UP) * g, -float(along @ RIGHT) * g)
                f.plate(m, NEAR, along, (4.2 * k, 3.4, 3.7 * k), "wing")
                chord = (17.0 - 4.0 * abs(q - 0.45)) * k
                for j in range(3):
                    f.plate(m + back * (2.4 * k + chord * (j + 0.5) / 3) - NEAR * (0.6 + 0.6 * j), NEAR, along, (chord / 3 * 0.9, 2.0, 3.6 * k), "wing")
            tip = el + hand * 18.0 * k
            for j in range(5):
                h = a2 - 0.30 * j
                d = at(g * math.cos(h), math.sin(h))
                back = at(float(hand @ UP) * g, -float(hand @ RIGHT) * g)
                f.plate(tip + back * 3.8 * k * j + d * 6.4 * k, NEAR, d, (3.0 * k, 2.0, 11.0 * k), "finger")
        for g in (-1.0, 1.0):
            a = P_(4.0 * g, -13.0, 5.0)
            b = P_(4.6 * g, -13.0 - feet, 9.0)
            bar(f, a, b, 4.0 * k, 4.0 * k, "leg", 5.0)
            for j in (-1, 0, 1):
                d = W.unit(at(0.55 * j, -0.7, 0.6))
                f.plate(b + d * 3.4, W.unit(np.cross(d, RIGHT)), d, (1.7, 1.7, 5.6), "claw")

    def mouse(cx, cy, hang=False):
        h, u = (W.unit(at(0.35, 1.0)), W.unit(at(-1.0, 0.35))) if hang else (LEFT_, UP)
        c = at(cx, cy, 8.0 if hang else 6.0)
        body(f, [c - h * 7, c - h * 3, c + h * 3, c + h * 8, c + h * 12], [2.6, 5.0, 4.8, 3.2, 1.4], [2.6, 4.8, 4.6, 3.2, 1.4], 5, 8, "mouse", thick=2.0)
        for z in (-1.0, 1.0):
            f.plate(c + h * 6.4 + u * 4.8 + NEAR * 2.8 * z, W.unit(h + NEAR * 0.7 * z), u, (4.2, 1.8, 4.2), "ear")
        p = c - h * 8
        for i in range(5):
            d = W.unit(-h + u * 0.5 * math.sin(1.1 * i + 0.6))
            f.plate(p + d * 2.4, W.unit(np.cross(d, NEAR)), d, (1.6, 1.6, 4.4), "mouse tail")
            p = p + d * 4.8
    LEFT_ = at(-1.0, 0.0)
    owl(-52.0, 44.0, 0.10, 2.0, 0.84)
    mouse(-78.0, B + 11.0)
    owl(-31.0, -27.0, 1.05, 9.0, 0.84)
    mouse(-33.0, B + 8.6)
    owl(56.0, 26.0, 0.36, 5.0, 0.90)
    mouse(56.0, -8.0, hang=True)
    ground(f, -98.0, 98.0, B, rows=5, deep=28.0)
    for x in (-92.0, 2.0, 30.0, 58.0, 86.0):
        for j in range(5):
            d = W.unit(at(0.30 * (j - 2), 1.0))
            f.plate(at(x + 1.8 * (j - 2), B + 3.4, -8.0) + d * 6.6, NEAR, d, (1.7, 1.7, 11.0), "grass")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SpringHeeled": (spring_heeled, "One hop of a kangaroo caught four times: crouched, thrown up off its long feet, stretched flat in the air, coming down feet first", "The faster it goes, the less it costs, and it has told nobody how. Each element is its own plant."),
    "NotASound": (not_a_sound, "An owl taking a mouse in three pictures: gliding down over it, wings thrown up and feet out, lifting away with the mouse in its claws", "The mouse heard nothing, and was listening. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
