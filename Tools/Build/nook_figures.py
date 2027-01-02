#!/usr/bin/env python3
"""Plants with room in them: a treehouse, an old boot full of flowers and an elephant clipped out of box (FigureFlora).

    python3 Tools/Build/nook_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from arbor_figures import flower
from bowl_figures import rind
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, cloud, lathe, string, turned
from market_figures import bent
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np


def boards(f, p, q, up, high, nrm, part, step=8.6, skip=None):
    """A wall of boards from p to q, `high` along `up`; `skip(u, h)` leaves a hole."""
    long = float(np.linalg.norm(q - p))
    n, m = max(1, round(long / step)), max(1, round(high / step))
    d = (q - p) / long
    for i in range(n):
        for j in range(m):
            u, h = (i + 0.5) / n, (j + 0.5) / m
            if skip is None or not skip(u, h):
                f.plate(p + (q - p) * u + up * high * h, nrm, d, (high / m * 0.94, 3.0, long / n * 0.94), part)


def treehouse():
    """A treehouse: a stout trunk forking under a plank deck, a little hut on it with an open door and a pitched roof, a rope ladder down to the ground and the crown of the tree over all of it."""
    f = Figure()
    low = -126.0
    A, B = W.unit(RIGHT * 0.92 - NEAR * 0.39), W.unit(NEAR * 0.92 + RIGHT * 0.39)          # A along the deck, B out of the door
    foot = UP * low - B * 14.0
    deck = -26.0
    P, r = bent([foot, foot + UP * 34.0 - A * 3.0, foot + UP * 70.0 + A * 3.0, foot + UP * (deck - low - 3.0)], [27.0, 18.0, 16.0, 17.0], 8.8)
    lathe(f, P, r, 12, 3.2, "trunk", root=True)
    for k in range(6):
        o = turned(k, 6, 0.4)
        string(f, [foot + o * 23.0 + UP * 9.0, foot + o * 38.0 + UP * 3.0, foot + o * 54.0 - UP * 2.0], [10.0, 8.0, 4.0], 0.8, "trunk")
    for i in range(14):          # the deck
        for j in range(12):
            f.plate(A * (i - 6.5) * 8.8 + B * (j - 5.5) * 8.8 + UP * deck, UP, A, (8.2, 3.4, 8.3), "deck")
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):          # the braces under it
        string(f, [foot + UP * 52.0 + A * a * 13.0 + B * b * 10.0, A * a * 48.0 + B * b * 42.0 + UP * (deck - 4.0)], [8.0, 7.0], 0.9, "brace")
    x0, x1, y0, y1, tall = -40.0, 34.0, -48.0, 12.0, 46.0          # the hut
    base = UP * (deck + 2.0)
    door = lambda u, h: 0.34 < u < 0.70 and h < 0.84
    hole = lambda u, h: 0.30 < u < 0.70 and 0.34 < h < 0.84
    boards(f, A * x0 + B * y1 + base, A * x1 + B * y1 + base, UP, tall, B, "wall", skip=door)
    boards(f, A * x0 + B * y0 + base, A * x1 + B * y0 + base, UP, tall, -B, "wall", skip=hole)
    for x, e in ((x0, -1.0), (x1, 1.0)):
        boards(f, A * x + B * y0 + base, A * x + B * y1 + base, UP, tall, A * e, "wall", skip=hole)
        mid = (y0 + y1) / 2
        for row, half in enumerate((22.0, 13.0, 4.5)):          # the gable
            boards(f, A * x + B * (mid - half) + base + UP * (tall + 8.6 * row), A * x + B * (mid + half) + base + UP * (tall + 8.6 * row), UP, 8.6, A * e, "wall")
    mid = (y0 + y1) / 2
    ridge = B * mid + base + UP * (tall + 32.0)
    for e in (-1.0, 1.0):          # the roof
        eave = B * (mid + e * 42.0) + base + UP * (tall - 7.0)
        down = eave - ridge
        nrm = W.unit(np.cross(A, down)) * (1.0 if float(np.dot(np.cross(A, down), UP)) > 0 else -1.0)
        for j in range(7):
            for i in range(11):
                f.plate(ridge + down * (j + 0.5) / 7 + A * (-3.0 + (i - 5.0 + 0.5 * (j % 2) - 0.25) * 8.8) + nrm * 2.0, W.unit(nrm + W.unit(down) * 0.22), W.unit(down), (8.2, 2.4, 9.4), "roof")
    for i, x in enumerate((-56.0, -28.0, 0.0, 28.0, 56.0)):          # the rail in front
        if i != 3:
            string(f, [A * x + B * 47.0 + UP * (deck + 3.0), A * x + B * 47.0 + UP * (deck + 25.0)], [4.6, 4.6], 0.9, "rail")
    string(f, [A * -58.0 + B * 47.0 + UP * (deck + 26.0), A * 4.0 + B * 47.0 + UP * (deck + 26.0)], [5.0, 5.0], 0.9, "rail")
    for e in (-1.0, 1.0):          # the rope ladder
        string(f, [A * (34.0 + e * 11.0) + B * 50.0 + UP * (deck + 2.0), A * (34.0 + e * 11.0) + B * 55.0 + UP * (low + 4.0)], [3.8, 3.8], 0.9, "rope")
    for i in range(8):
        h = deck - 8.0 - i * 11.0
        bar(f, A * 24.0 + B * 53.0 + UP * h, A * 44.0 + B * 53.0 + UP * h, UP, 5.0, 4.4, "rung")
    rise = foot + UP * 88.0
    for k, (c, rr) in enumerate(((-A * 12.0 - B * 70.0 + UP * 92.0, 44.0), (-A * 66.0 - B * 42.0 + UP * 68.0, 38.0), (A * 60.0 - B * 46.0 + UP * 76.0, 40.0), (-A * 30.0 - B * 12.0 + UP * 116.0, 38.0), (A * 26.0 - B * 18.0 + UP * 118.0, 38.0))):
        s = W.unit((c - rise) * np.array([1.0, 0.0, 1.0]) + 1e-6)
        way = [rise + UP * -4.0 - B * 6.0, -B * 62.0 + A * float(np.dot(c, A)) * 0.5 + UP * (deck + 18.0), -B * 62.0 + A * float(np.dot(c, A)) * 0.9 + UP * 40.0, c]
        string(f, way, [9.0, 8.0, 6.4, 4.0], 0.9, "bough")
        for e in range(4):
            tip = c + turned(e, 4, k) * rr * 0.72 + UP * rr * 0.30
            string(f, [c, c + (tip - c) * 0.5 + UP * 3.0, tip], [4.6, 3.8, 2.8], 0.9, "bough")
        cloud(f, c, rr, 0.78, round(0.064 * rr * rr) + 12)
    return f.finish(13.0, heart=ROOM)


def old_boot():
    """An old boot with a plant in it: a round toecap, a thick sole and heel, a tall leg gone soft at the top, laces hooked across the front with the ends hanging, and flowers standing out of it."""
    f = Figure()
    low = -92.0
    F, S = RIGHT, NEAR          # F to the toe, S across

    def ring(c, x, y, a, b, n):
        return [c + x * math.cos(i * TAU / n) * a + y * math.sin(i * TAU / n) * b for i in range(n)]
    rows = []          # hoops from the toe round to the top of the leg
    n = 22
    for c, ax, a, b in ((F * 92.0 + UP * (low + 25.0), F, 11.0, 13.0), (F * 84.0 + UP * (low + 27.0), F, 21.0, 23.0), (F * 74.0 + UP * (low + 28.0), F, 25.0, 28.0), (F * 63.0 + UP * (low + 28.0), F, 25.0, 30.0), (F * 52.0 + UP * (low + 29.0), W.unit(F + UP * 0.06), 26.0, 29.0), (F * 41.0 + UP * (low + 31.0), W.unit(F + UP * -0.16), 28.0, 27.0), (F * 30.0 + UP * (low + 34.0), W.unit(F - UP * 0.35), 32.0, 26.0),
                        (F * 18.0 + UP * (low + 40.0), W.unit(F - UP * 0.70), 38.0, 26.0), (F * 6.0 + UP * (low + 50.0), W.unit(F * 0.62 - UP), 40.0, 26.0), (-F * 3.0 + UP * (low + 64.0), W.unit(F * 0.25 - UP), 36.0, 26.0), (-F * 7.0 + UP * (low + 75.0), -UP, 32.0, 26.0),
                        (-F * 8.0 + UP * (low + 85.0), -UP, 31.0, 27.0), (-F * 9.0 + UP * (low + 95.0), -UP, 31.0, 28.0), (-F * 9.0 + UP * (low + 105.0), -UP, 32.0, 29.0), (-F * 9.0 + UP * (low + 115.0), -UP, 34.0, 31.0), (-F * 9.0 + UP * (low + 124.0), W.unit(-UP + F * 0.1), 37.0, 34.0)):
        up = W.unit(np.cross(S, ax))          # across the hoop, in the plane of the foot
        up = up if float(np.dot(up, UP + F * 0.8)) > 0 else -up
        rows.append((c, up, ring(c, up, S, a, b, n)))
    for (c0, _, h0), (c1, _, h1) in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            p, q = (h0[i] + h0[j]) / 2, (h1[i] + h1[j]) / 2
            out = W.unit((p + q) / 2 - (c0 + c1) / 2)
            wide = (float(np.linalg.norm(h0[i] - h0[j])) + float(np.linalg.norm(h1[i] - h1[j]))) / 2 * 0.93
            if float(np.linalg.norm(q - p)) > 3.0:
                bar(f, p, q, out, max(2.6, wide), 3.2, "boot")
    for i in range(n):          # the rolled top
        j = (i + 1) % n
        bar(f, rows[-1][2][i] + UP * 3.0, rows[-1][2][j] + UP * 3.0, UP, 6.4, 5.4, "cuff")
    for i in range(17):          # the sole and the heel
        x = -44.0 + 8.9 * i
        half = 27.0 * math.sqrt(max(0.05, 1.0 - max(0.0, (x - 56.0) / 45.0) ** 2)) if x > 56.0 else (24.0 + 3.0 * max(0.0, x / 56.0) if x > -36.0 else 19.0)
        m = max(2, round(half / 4.4))
        for j in range(m):
            s = ((j + 0.5) / m * 2.0 - 1.0) * half
            f.plate(F * x + S * s + UP * (low - 1.0), UP, F, (2.0 * half / m * 0.95, 5.6, 8.4), "sole", root=(i == 8 and j == 0))
            if i < 5:
                for h in (1, 2):
                    f.plate(F * x + S * s + UP * (low - 1.0 - 6.2 * h), UP, F, (2.0 * half / m * 0.95, 5.6, 8.4), "sole")
    front = [(c + up * a, W.unit(up)) for (c, up, h), a in zip(rows[5:16], (28.0, 32.0, 38.0, 40.0, 36.0, 32.0, 31.0, 31.0, 32.0, 34.0, 37.0))]
    pins = front[1:10:2]
    for k, (c, up) in enumerate(pins):          # the laces
        for e in (-1.0, 1.0):
            f.plate(c + up * 1.0 + S * e * 14.0, up, S, (6.4, 6.0, 6.4), "hook")
        bar(f, c + up * 4.4 - S * 14.0, c + up * 4.4, up, 4.4, 3.0, "lace")
        bar(f, c + up * 4.4, c + up * 4.4 + S * 14.0, up, 4.4, 3.0, "lace")
        if k + 1 < len(pins):
            d, u2 = pins[k + 1]
            for e in (-1.0, 1.0):
                string(f, [c + up * 5.6 + S * e * 13.0, (c + d) / 2 + W.unit(up + u2) * 8.0, d + u2 * 5.6 - S * e * 13.0], [4.0, 4.0, 4.0], 0.8, "lace")
    c, up = pins[-1]
    for e in (-1.0, 1.0):
        string(f, [c + up * 5.0 + S * e * 14.0, c + up * 17.0 + S * e * 24.0 - UP * 12.0, c + up * 15.0 + S * e * 27.0 - UP * 38.0], [4.0, 4.0, 4.4], 0.9, "lace")
    top = -F * 9.0 + UP * (low + 124.0)
    for i in range(-3, 4):          # the earth
        for j in range(-3, 4):
            if i * i + j * j < 12:
                f.plate(top + F * i * 8.8 + S * j * 8.6 - UP * 6.0, UP, F, (8.2, 4.0, 8.2), "earth")
    for k in range(11):
        o = turned(k)
        rr = 4.0 + 7.0 * math.sqrt(k)
        b = top + o * rr * 0.9 - UP * 4.0
        c = b + o * (12.0 + rr) + UP * (72.0 - 1.3 * rr + 10.0 * math.sin(k * 2.0))
        way = string(f, [b, b + o * rr * 0.3 + UP * 34.0, c], [3.8, 3.2, 3.0], 0.9, "stem")
        flower(f, c, W.unit(UP * 0.75 + o * 0.5 + S * 0.3), 13.0, 9, turn=k)
        for e in range(3):
            m = way[1 + 2 * e if 1 + 2 * e < len(way) else -2]
            g = turned(e, 3, k * 1.1)
            f.plate(m + g * 7.5 + UP * 3.0, W.unit(UP - g * 0.5), W.unit(g + UP * 0.5), (7.0, 1.8, 15.0), "leaf")
    return f.finish(13.0, heart=ROOM)


def hedge_elephant():
    """An elephant clipped out of box, standing on a strip of turf: a great round back with uncut sprigs along it, four pillar legs with clear air between them, wide flat ears and the trunk curled up over its head."""
    f = Figure()
    A, B = W.unit(RIGHT * 0.86 + NEAR * 0.51), W.unit(NEAR * 0.86 - RIGHT * 0.51)

    def egg(c, ax, long, wide, part, step=8.0):
        ts = np.linspace(0.12, math.pi - 0.12, max(9, round(2.2 * long / step)))
        rind(f, c, ax, [(-long * math.cos(x), wide * math.sin(x)) for x in ts], max(8, round(TAU * wide / step)), part, row=step)
    body = -A * 18.0 + UP * 20.0
    f.plate(A * 37.0 + B * 25.0 - UP * 93.0, UP, A, (6.0, 6.0, 6.0), "leg", root=True)
    egg(body, W.unit(A + UP * 0.08), 74.0, 50.0, "body")
    head = A * 66.0 + UP * 48.0
    egg(head, W.unit(UP + A * 0.25), 36.0, 30.0, "head")
    for a, e in ((26.0, -1.0), (26.0, 1.0), (-58.0, -1.0), (-58.0, 1.0)):
        c = A * a + B * e * 25.0
        P, r = bent([c + UP * 0.0, c - UP * 40.0, c - UP * 76.0, c - UP * 92.0], [19.0, 16.0, 15.0, 18.0], 8.2)
        lathe(f, P, r, 12, 3.2, "leg")
    P, r = bent([head + A * 22.0 - UP * 8.0, head + A * 42.0 - UP * 34.0, head + A * 66.0 - UP * 40.0, head + A * 86.0 - UP * 18.0, head + A * 86.0 + UP * 16.0, head + A * 72.0 + UP * 38.0, head + A * 54.0 + UP * 40.0], [16.0, 13.0, 11.0, 9.4, 8.0, 6.6, 5.4], 8.2)
    lathe(f, P, r, 9, 3.0, "trunk")
    for e in (-1.0, 1.0):          # the ears
        root = head - A * 10.0 + B * e * 24.0 + UP * 8.0
        out = W.unit(B * e * 0.80 - A * 0.60)
        nrm = W.unit(np.cross(out, UP)) * e
        for i in range(8):
            for j in range(10):
                u, v = i / 7.0, (j + 0.5) / 5.0 - 1.0
                if (u * 1.02) ** 2 + (v * (0.86 if v > 0 else 0.78 + 0.25 * u)) ** 2 > 1.05:
                    continue
                f.plate(root + out * (4.0 + 56.0 * u) + UP * (v * 44.0 - 10.0 * u) + nrm * 5.0 * math.sin(u * 3.0), nrm, UP, (7.7, 3.0, 8.4), "ear")
        string(f, [head + A * 18.0 - UP * 18.0 + B * e * 18.0, head + A * 40.0 - UP * 30.0 + B * e * 24.0, head + A * 62.0 - UP * 20.0 + B * e * 26.0], [8.0, 6.4, 3.0], 0.9, "tusk")
    string(f, [body - A * 72.0 + UP * 10.0, body - A * 86.0 - UP * 14.0, body - A * 84.0 - UP * 42.0], [6.0, 5.0, 6.4], 0.9, "tail")
    for k in range(26):          # the growth nobody has cut yet
        a = -0.9 + 1.8 * ((k * 0.618) % 1.0)
        x = -62.0 + 104.0 * (k + 0.5) / 26
        o = UP * math.cos(a) + B * math.sin(a)
        r0 = 50.0 * math.sqrt(max(0.05, 1.0 - (x / 74.0) ** 2))
        b = body + A * x + UP * x * 0.08 + o * (r0 + 2.0)
        tall = 17.0 + 7.0 * math.sin(k * 2.2)
        way = string(f, [b, b + (o + UP * 0.3) * tall], [3.2, 2.6], 0.9, "sprig", step=8.0)
        for m in way[1:]:
            for e in (-1.0, 1.0):
                d = W.unit(o * 0.8 + turned(k, 0, 1.0) * e)
                f.plate(m + d * 5.6, W.unit(np.cross(d, A + UP * 0.1)), d, (5.0, 1.6, 10.0), "leaf")
    for i in range(20):          # the turf
        for j in range(10):
            f.plate(A * (-14.0 + (i - 9.5) * 8.4) + B * (j - 4.5) * 8.4 - UP * 96.0, UP, A, (7.9, 4.0, 7.9), "turf")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "Treehouse": (treehouse, "a stout tree with a plank deck round it, a little hut with an open door and a pitched roof, a rope ladder and the crown over all of it",
        "The tree was asked first. The door is open. Each element is its own plant."),
    "OldBoot": (old_boot, "an old laced boot with a round toecap, a thick sole and heel, and flowers standing out of the top",
        "Nobody has found the other one. Each element is its own plant."),
    "HedgeElephant": (hedge_elephant, "an elephant clipped out of box, four pillar legs with clear air between them, wide flat ears and the trunk curled up over its head",
        "It has not forgotten the shears. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
