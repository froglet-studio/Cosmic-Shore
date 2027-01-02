#!/usr/bin/env python3
"""Birds in the act: a peacock raising its tail, a gannet's dive."""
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


def quills(f, c, a, b, d, lean, L, part, keep, n=60, w=2.0, off=1.6):
    """Spines standing off an egg-shaped body (half sizes a, b, d), evenly spread; lean tips them back along RIGHT."""
    for i in range(n):
        y = 1.0 - 2.0 * (i + 0.5) / n
        r, t = math.sqrt(1.0 - y * y), i * 2.399963
        u = at(r * math.cos(t), y, r * math.sin(t))
        if not keep(u):
            continue
        p = c + RIGHT * a * float(u @ RIGHT) + UP * b * float(u @ UP) + NEAR * d * float(u @ NEAR)
        o = W.unit(RIGHT * float(u @ RIGHT) / a + UP * float(u @ UP) / b + NEAR * float(u @ NEAR) / d)
        v = W.unit(o + RIGHT * lean)
        side = np.cross(v, NEAR)
        side = W.unit(side) if np.linalg.norm(side) > 0.2 else UP
        f.plate(p + o * off + v * (L * 0.5 + 0.6), W.unit(np.cross(side, v)), v, (w, w, L), part)


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


def lifts_the_curtain():
    """How a peacock opens its tail, in three pictures, from the top left down and then right: walking side on with the whole train dragging on the ground behind it, the train half lifted in a narrow sheaf, and the full wheel of eyed feathers standing round it, bird face on in the middle."""
    f = Figure()

    def feather(a, d, L, part="quill", eye=True, r=5.2):
        """One long feather from a along d, with an eye at its end facing you."""
        s = W.unit(np.cross(NEAR, d))
        bar(f, a, a + d * (L - 2.0 * r), 2.4, 2.2, part, 7.0)
        if eye:
            c = a + d * (L - r)
            f.plate(c, NEAR, d, (4.2, 3.0, 4.2), "pupil")
            for i in range(6):
                b = TAU * i / 6
                o = d * math.cos(b) + s * math.sin(b)
                f.plate(c + o * r, NEAR, W.unit(d * -math.sin(b) + s * math.cos(b)), (2.8, 2.4, 1.05 * r * 0.92), "eye")

    def crest(c, k):
        for j in range(5):
            d = W.unit(at(0.36 * (j - 2), 1.0))
            f.plate(c + d * 5.0 * k, NEAR, d, (1.3, 1.3, 7.0 * k), "crest")
            f.plate(c + d * 10.4 * k, NEAR, d, (2.6, 2.0, 2.8 * k), "crest")

    def legs(cx, gap, y, B):
        for s in (-1.0, 1.0):
            bar(f, at(cx + gap * s, y, 3.0 * s), at(cx + gap * s, B + 2.6, 3.0 * s), 2.4, 2.4, "leg", 7.0)
            for q in (-1, 0, 1):
                d = W.unit(at(0.7 * q, 0.0, 1.0)) if gap > 3.5 else W.unit(at(-1.0, 0.0, 0.6 * q))
                f.plate(at(cx + gap * s, B + 1.4, 3.0 * s) + d * 3.6, UP, d, (1.8, 1.8, 6.0), "leg")
    # side on, looking left, train on the ground behind
    x, B = -76.0, 22.0
    body(f, [at(x - 11, B + 27), at(x - 5, B + 22), at(x + 5, B + 21), at(x + 15, B + 20)], [5.0, 8.4, 8.0, 4.0], [4.6, 7.0, 6.6, 3.6], 5, 10, "body", thick=2.4)
    body(f, [at(x - 9, B + 29), at(x - 11.5, B + 37), at(x - 10.5, B + 45), at(x - 12, B + 51)], [4.4, 3.0, 2.5, 2.7], [4.2, 3.0, 2.5, 2.7], 4, 7, "neck", thick=2.0)
    orb(f, x - 13.0, B + 54.0, 0.0, 3.7, "head", 2.0)
    f.plate(at(x - 19.4, B + 53.4), UP, RIGHT, (2.2, 2.2, 5.0), "beak")
    crest(at(x - 12.0, B + 55.6), 0.8)
    legs(x + 0.5, 3.0, B + 12.6, B)
    for j in range(7):                                           # the train: long feathers side by side, sinking to the floor
        z = -9.0 + 3.0 * j
        for i in range(8):
            q0, q1 = i / 8, (i + 1) / 8
            h = lambda q: B + 20.0 - 17.4 * min(1.0, q * 1.5) ** 0.8 + 0.7 * math.sin(2.0 * j)
            a, b = at(x + 16 + 44 * q0, h(q0), z * (0.4 + 0.8 * q0)), at(x + 16 + 44 * q1, h(q1), z * (0.4 + 0.8 * q1))
            d = W.unit(b - a)
            f.plate((a + b) / 2, W.unit(np.cross(NEAR, d)), d, (2.6, 4.4, float(np.linalg.norm(b - a)) * 0.9), "quill")
    for i in range(4):                                           # the eyes, lying in rows along the top of the train
        for j in range(3):
            q = 0.40 + 0.17 * i
            c = at(x + 16 + 44 * q, h(q) + 5.4, (-6.6 + 6.6 * j) * (0.6 + 0.8 * q))
            f.plate(c, W.unit(UP + NEAR * 0.5), RIGHT, (5.4, 2.6, 6.2), "eye")

    def front(cx, B, half, tiers, k):
        """Face on, the feathers fanned to `half` a turn each side of upright."""
        c = at(cx, B + 24.0 * k, -6.0)
        for t, (L0, n, off) in enumerate(tiers):
            for i in range(n):
                a = math.pi / 2 + half * (2.0 * (i + 0.5 * off) / (n - 1 + off) - 1.0) if n > 1 else math.pi / 2
                d = at(math.cos(a), math.sin(a))
                feather(c + d * 13.0 * k - NEAR * 3.4 * t, d, L0, r=4.4)
        body(f, [at(cx, B + 11 * k, 4), at(cx, B + 18 * k, 5), at(cx, B + 27 * k, 6), at(cx, B + 35 * k, 6)], [5.0 * k, 9.0 * k, 7.0 * k, 3.6 * k], [4.4 * k, 7.0 * k, 5.6 * k, 3.4 * k], 5, 10, "body", thick=2.4)
        body(f, [at(cx, B + 36 * k, 7), at(cx, B + 46 * k, 8)], [3.4 * k, 2.7 * k], [3.2 * k, 2.6 * k], 2, 7, "neck", thick=2.0)
        orb(f, cx, B + 50.0 * k, 9.0, 3.9 * k, "head", 2.0)
        f.plate(at(cx, B + 48.8 * k, 14.6), UP, NEAR, (2.2, 2.2, 5.0), "beak")
        crest(at(cx, B + 52.0 * k, 9.0), 0.9 * k)
        legs(cx, 4.4, B + 10.0 * k, B)
    front(-63.0, -80.0, 0.40, ((58.0, 5, 0), (42.0, 4, 0)), 0.9)
    front(45.0, -50.0, 1.60, ((60.0, 15, 0), (44.0, 14, 0), (30.0, 9, 0)), 1.05)
    ground(f, -98.0, -12.0, 19.6, rows=5, deep=24.0)
    ground(f, -94.0, -32.0, -82.4, rows=5, deep=24.0)
    ground(f, 9.0, 82.0, -52.4, rows=5, deep=26.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def folds_into_an_arrow():
    """A gannet's dive, caught four times along its path: gliding with its long wings held out, tipping over with the wings half shut, a straight white arrow with the wings laid right back, and under the water with a fish in its bill and a rope of bubbles behind."""
    f = Figure()

    def gannet(cx, cy, turn, sweep, k=1.0, fish=False):
        """Seen from above. turn: heading, 0 is right. sweep: 0 wings straight out, 1 laid along the body."""
        h, s = at(math.cos(turn), math.sin(turn)), at(-math.sin(turn), math.cos(turn))
        c = at(cx, cy)
        body(f, [c - h * 17 * k, c - h * 9 * k, c + h * 2 * k, c + h * 11 * k, c + h * 19 * k, c + h * 25 * k], [1.6 * k, 4.4 * k, 5.8 * k, 4.8 * k, 3.7 * k, 3.4 * k], [1.6 * k, 4.0 * k, 5.4 * k, 4.6 * k, 3.6 * k, 3.4 * k], 8, 9, "body", thick=2.2)
        for i in range(3):                                       # the dagger bill
            f.plate(c + h * (29.0 + 4.6 * i) * k, NEAR, h, ((3.6, 2.7, 1.7)[i] * k, (3.2, 2.4, 1.7)[i], 4.4 * k), "bill")
        for g in (-1.0, 1.0):
            f.plate(c + h * 24.5 * k + s * g * 3.0 * k + NEAR * 3.6, W.unit(NEAR + s * g), h, (2.0, 2.0, 2.6), "eye")
        for j in range(3):
            d = W.unit(-h + s * 0.22 * (j - 1))
            f.plate(c - h * 17 * k + d * 6.0 * k, NEAR, d, (2.7, 1.8, 10.0 * k), "tail")
        for g in (-1.0, 1.0):                                    # wings: an arm, a hand, three rows of feathers
            a0, a1 = 0.10 + 1.15 * sweep, -0.12 + 1.52 * sweep       # how far back the arm and the hand point
            arm = W.unit(s * g * math.cos(a0) - h * math.sin(a0) + h * 0.45 * (1 - sweep) * 0.6)
            hand = W.unit(s * g * math.cos(a1) - h * math.sin(a1) - h * 0.25 * (1 - sweep))
            back = W.unit(-h + s * g * 0.10)
            p = c + h * 9.0 * k + s * g * 5.0 * k
            LA, LH = 17.0 * k * (1 - 0.25 * sweep), 27.0 * k
            for i in range(9):
                q = (i + 0.5) / 9
                m = p + arm * LA * min(1.0, q / 0.4) + hand * LH * max(0.0, (q - 0.4) / 0.6)
                along = arm if q < 0.4 else hand
                chord = (11.0 * (1 - q) ** 0.6 + 2.4) * k * (1 - 0.35 * sweep)
                bk = W.unit(back - along * float(back @ along))
                n = max(1, round(chord / 5.0))
                f.plate(m, NEAR, along, (3.0 * k, 3.2, 4.4 * k), "wing")
                for j in range(n):
                    f.plate(m + bk * (2.0 * k + chord * (j + 0.5) / n) - NEAR * 0.5, NEAR, along, (chord / n * 0.9, 2.0, 4.3 * k), "wing")
        if fish:
            q = c + h * 38.0 * k
            body(f, [q - s * 12, q - s * 6, q + s * 3, q + s * 10], [1.6, 4.6, 4.2, 1.6], [1.6, 3.4, 3.0, 1.4], 4, 6, "fish", thick=1.8)
            for g in (-1.0, 1.0):
                d = W.unit(s + h * 0.8 * g)
                f.plate(q + s * 11.0 + d * 5.0, NEAR, d, (3.2, 2.0, 8.0), "fish")
    gannet(-64.0, 58.0, 0.0, 0.0, 0.92)
    gannet(4.0, 50.0, -0.75, 0.50, 0.92)
    gannet(44.0, 12.0, -1.45, 0.98, 0.92)
    S = -36.0
    for i in range(27):                                          # the top of the sea, broken where the bird went in
        x = -96.0 + 192.0 * (i + 0.5) / 27
        for g in range(4):
            if abs(x - 50.0) < 9.0 and g in (1, 2):
                continue
            f.plate(at(x, S + 1.5 * math.sin(0.7 * i + 0.9 * g), 12.0 - 8.0 * g), W.unit(UP + RIGHT * 0.2 * math.cos(0.7 * i)), RIGHT, (7.2, 3.4, 6.5), "sea")
    for i in range(9):                                           # the splash
        a = TAU * i / 9
        o = at(math.cos(a), 0.0, math.sin(a))
        d = W.unit(UP + o * 0.6)
        for j in range(2):
            f.plate(at(50.0, S + 5.0) + o * 10.0 + d * (2.0 + 6.6 * j), W.unit(np.cross(d, at(-math.sin(a), 0, math.cos(a)))), d, (3.8 - j, 2.0, 5.8), "splash")
    for i in range(5):
        orb(f, 50.0 + 1.8 * math.sin(2.3 * i), S - 6.0 - 5.4 * i, 1.5 * math.cos(1.9 * i), 2.7 - 0.2 * i, "bubble", 1.6)
    gannet(20.0, S - 40.0, math.pi + 0.18, 0.95, 0.92, fish=True)
    for i in range(3):
        orb(f, 44.0 - 0.6 * i, S - 34.0 - 2.2 * i, -4.0 + 4.0 * i, 1.8, "bubble", 1.4)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LiftsTheCurtain": (lifts_the_curtain, "How a peacock opens its tail in three pictures: walking with the train on the ground, half lifted, the full wheel of eyes round it", "He has carried it all year for eleven seconds of this. Each element is its own plant."),
    "FoldsIntoAnArrow": (folds_into_an_arrow, "A gannet's dive caught four times: gliding, tipping over with wings half shut, a straight arrow, and under water with a fish and bubbles", "It stops being a bird about halfway down. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
