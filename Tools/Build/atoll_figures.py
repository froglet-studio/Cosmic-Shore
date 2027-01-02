#!/usr/bin/env python3
"""Sweet potatoes, taro, elderberries and a panicle hydrangea (FigureFlora).

    python3 Tools/Build/atoll_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from wild_figures import ROOM, UP
import world as W

np = W.np


def flat(v, n):
    return W.unit(v - n * float(np.dot(v, n)))


def along(pts, n):
    """n + 1 even points on the smooth line through pts."""
    p = [2 * pts[0] - pts[1]] + list(pts) + [2 * pts[-1] - pts[-2]]
    out = []
    for i in range(12 * n + 1):
        t = min(i / (12 * n) * (len(pts) - 1), len(pts) - 1 - 1e-6)
        k = int(t); t -= k
        a, b, c, d = p[k:k + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    far = np.concatenate([[0.0], np.cumsum([float(np.linalg.norm(b - a)) for a, b in zip(out[:-1], out[1:])])])
    return [out[int(np.argmin(np.abs(far - far[-1] * i / n)))] for i in range(n + 1)]


def blade(f, c, o, n, L, wide, rows, sag=0.0, peak=0.8, part="leaf"):
    """One leaf in two halves, wide(q) across, bending back by sag."""
    s = np.cross(n, o)
    for i in range(rows):
        q = (i + 0.5) / rows
        w = wide(q)
        p = c + o * (L * q) - n * sag * q * q
        g = W.unit(o - n * 2 * sag * q / L)
        for e in (-1.0, 1.0):
            f.plate(p + s * e * (w / 4 + 0.7), W.unit(n - s * e * 0.28), g, (w / 2 * 0.95, 2.4, L / rows * 0.94), part)


def earth(f, hi, X):
    """The top of the ground at height hi, uneven and a clod thick, with crumbs and stones hanging under it."""
    for x in range(29):          # the top of the ground, uneven, a clod thick
        u = (x - 14) / 14
        y = hi + 3.5 * math.sin(x * 1.9) - 7.0 * u * u
        for z, w in ((-13.0, 12.0), (0.0, 13.0), (13.0, 12.0)):
            f.plate(RIGHT * u * X + UP * y + NEAR * z, W.unit(UP + RIGHT * 0.12 * math.cos(x * 1.9)), RIGHT, (w, 7.0, X / 14 * 0.92), "soil", root=(x == 0 and z == 0.0))
    for j in range(26):          # crumbs and stones hang under it on their own roots, thinning downward
        u = ((j * 0.6180) % 1.0) * 2 - 1
        deep = 16.0 + 84.0 * ((j * 0.7549) % 1.0) ** 1.4 * abs(u) ** 0.5
        z = -24.0 + 12.0 * math.sin(j * 2.1)
        p = RIGHT * u * X * 0.96 + UP * (hi - 8.0) + NEAR * z * 0.4
        e = p - UP * deep + NEAR * z * 0.6 + RIGHT * 5.0 * math.sin(j)
        string(f, [p, e], [1.4, 1.2], 0.9, "root", step=14.0)
        f.plate(e, W.unit(NEAR + RIGHT * math.sin(j) * 0.6), W.unit(UP + RIGHT * math.cos(j * 1.7)), (8.0 + 4.0 * math.sin(j * 3.3), 7.0, 9.0), "stone")


def sweet_potato():
    """Sweet potatoes: the top of the ground, uneven and a clod thick, a vine of heart-shaped leaves creeping over it, and in the earth among the stones a hand of swollen tubers spreading from one crown, fat in the middle and drawn out to a thread."""
    f = Figure()
    hi = 30.0
    earth(f, hi, 140.0)
    crown = UP * (hi + 8.0)
    vine = along([RIGHT * -124.0 + UP * 36.0, RIGHT * -60.0 + UP * 46.0, crown, RIGHT * 66.0 + UP * 47.0, RIGHT * 128.0 + UP * 36.0], 34)
    string(f, vine, [4.0 + 2.4 * (1 - abs(i - 17) / 17) for i in range(35)], 0.95, "vine")
    for at, a, h in ((3, -0.45, 38.0), (11, -0.2, 58.0), (17, 0.08, 78.0), (24, 0.25, 54.0), (32, 0.45, 38.0)):
        d = UP * math.cos(a) + RIGHT * math.sin(a)
        c = vine[at] + d * h + NEAR * 8.0
        string(f, [vine[at], c], [3.4, 3.0], 0.9, "stalk", step=9.0)
        n = W.unit(NEAR + UP * 0.25)
        g = flat(W.unit(UP + RIGHT * (at - 17) * 0.05), n)
        s = np.cross(n, g)
        blade(f, c, g, n, 52.0, lambda q: 60.0 * (1.0 - q) ** 0.72 + 3.0, 6, 8.0)
        for e in (-1.0, 1.0):          # the two lobes that make it a heart
            for i, (x, y, w) in enumerate(((15.0, -5.0, 25.0), (15.0, -12.5, 17.0))):
                f.plate(c + s * e * x + g * y, W.unit(n - s * e * 0.28), g, (w, 2.4, 7.0), "leaf")
    for a, L, r, z in ((-0.98, 122.0, 21.0, 2.0), (-0.12, 138.0, 27.0, 12.0), (0.84, 128.0, 22.0, -4.0)):
        d = -UP * math.cos(a) + RIGHT * math.sin(a)
        s = np.cross(NEAR, d)
        line = along([crown + NEAR * z, crown + d * 18.0 + NEAR * z, crown + d * (18.0 + L * 0.5) + s * 7.0 * (1.0 if a > 0 else -1.0) + NEAR * z, crown + d * (18.0 + L) + NEAR * z], 13)
        for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
            t = (i + 0.5) / 13
            w = 2.0 if t < 0.24 else 2.0 + r * math.sin(math.pi * min(1.0, (t - 0.20) / 0.78)) ** 0.8
            ax = W.unit(q - p)
            if w < 5.0:
                f.plate((p + q) / 2, NEAR, ax, (3.6, 3.6, float(np.linalg.norm(q - p)) * 0.95), "root")
                continue
            e1 = W.unit(np.cross(ax, NEAR)); e2 = np.cross(e1, ax)
            m = 8
            for k in range(m):
                o = e1 * math.cos(TAU * k / m) + e2 * math.sin(TAU * k / m)
                f.plate((p + q) / 2 + o * w, o, ax, (TAU * w / m * 0.97, 3.0, float(np.linalg.norm(q - p)) * 0.98), "tuber")
        string(f, [line[-1], line[-1] + d * 14.0 - s * 6.0, line[-1] + d * 30.0 + s * 4.0], [3.6, 2.4, 1.2], 0.95, "root")
    return f.finish(24.0, heart=ROOM)


def panicle():
    """A panicle hydrangea: a heavy cone of flat four-petalled florets, broad at the foot and coming to a tip, on one stem above two pairs of ribbed leaves."""
    f = Figure()
    string(f, [UP * -146.0 - NEAR * 10.0, UP * -70.0 - NEAR * 14.0, UP * 0.0 - NEAR * 12.0, UP * 60.0, UP * 142.0], [8.0, 7.0, 6.0, 4.4, 2.4], 0.95, "stem", root=True)
    y0, y1 = 40.0, 146.0
    count = 40
    for j in range(count):
        q = ((j + 0.5) / count) ** 1.25          # more at the broad foot
        R = 50.0 * (1.0 - q) ** 0.8 * (0.80 + 0.20 * min(1.0, q * 5.0)) * (1.0 + 0.10 * math.sin(j * 4.1)) + 2.0
        t = j * 2.39996
        o = RIGHT * math.cos(t) + NEAR * math.sin(t)
        c = UP * (y0 + (y1 - y0) * q) + o * R          # each flower stands clear of the next
        n = W.unit(o + UP * (0.2 + 0.5 * q) + NEAR * 0.25)
        g = flat(W.unit(UP + RIGHT * 0.4 * math.sin(j * 2.7)), n)
        s = np.cross(n, g)
        f.plate(UP * (y0 + (y1 - y0) * q - 5.0) + o * R * 0.5, W.unit(np.cross(o, UP)), W.unit(o + UP * 0.2), (1.8, 1.8, R * 0.9), "stalk")
        big = 1.85 - 0.80 * q
        for k in range(4):
            u = g * math.cos(TAU * (k + 0.5) / 4) + s * math.sin(TAU * (k + 0.5) / 4)
            f.plate(c + u * 6.4 * big + n * 1.2, W.unit(n - u * 0.3), u, (5.4 * big, 2.0, 8.6 * big), "flower")
    for e in (-1.0, 1.0):
        for y, a, L, W0 in ((-28.0, 1.75, 84.0, 72.0), (-112.0, 1.62, 72.0, 60.0)):
            b = UP * y - NEAR * 12.0
            d = W.unit(UP * math.cos(a) + RIGHT * e * math.sin(a))
            c = b + d * 32.0 + NEAR * 10.0
            string(f, [b, c], [4.2, 3.6], 0.9, "stalk", step=11.0)
            n = W.unit(NEAR + UP * 0.35)
            g = flat(d, n); s = np.cross(n, g)
            blade(f, c, g, n, L, lambda q: W0 * (1.0 - q) ** 0.72 + 3.0, 7, 10.0)
            for h in (-1.0, 1.0):
                for x, y2, w in ((0.25, -4.6, 0.42), (0.25, -11.4, 0.28)):
                    f.plate(c + s * h * W0 * x + g * y2, W.unit(n - s * h * 0.28), g, (W0 * w, 2.4, 6.4), "leaf")
    return f.finish(24.0, heart=ROOM)


def elder():
    """Elderberries: a flat-topped plate of tiny round berries hanging upside down from one stalk that forks into five and then forks again, under two leaves of five toothed leaflets."""
    f = Figure()
    twig = along([RIGHT * -96.0 + UP * 112.0, RIGHT * -20.0 + UP * 128.0, RIGHT * 60.0 + UP * 122.0, RIGHT * 118.0 + UP * 100.0], 18)
    string(f, twig, [8.0 - 3.0 * i / 18 for i in range(19)], 0.95, "twig", root=True)
    fork = UP * 34.0 - NEAR * 14.0
    string(f, [twig[8], UP * 82.0 - NEAR * 10.0, fork], [5.4, 4.6, 5.0], 0.95, "stalk")
    for k in range(5):
        b = TAU * k / 5 + 0.3
        o = RIGHT * math.cos(b) + NEAR * math.sin(b)
        e = fork + o * (48.0 if k else 48.0) - UP * 44.0
        string(f, [fork, fork + o * 30.0 - UP * 14.0, e], [3.8, 3.2, 3.0], 0.9, "stalk", step=11.0)
        for j in range(5):
            u = TAU * j / 5 + b
            w = RIGHT * math.cos(u) + NEAR * math.sin(u)
            g = e + w * 22.0 - UP * 24.0
            string(f, [e, g], [2.2, 1.8], 0.9, "stalk", step=14.0)
            for h in range(4):
                z = TAU * h / 4 + u
                x = RIGHT * math.cos(z) + NEAR * math.sin(z)
                berry = g + x * 10.0 - UP * (11.0 + 3.0 * math.sin(h * 2.0 + j))
                string(f, [g, berry], [1.3, 1.2], 0.9, "stalk", step=16.0)
                f.plate(berry - UP * 3.0, W.unit(NEAR + x * 0.4), W.unit(UP + x * 0.2), (11.0, 11.0, 11.0), "berry")
    n = W.unit(NEAR + UP * 0.25)
    for at, d0, e in ((2, W.unit(-RIGHT * 0.62 - UP * 0.78), -1.0), (16, W.unit(RIGHT * 0.55 - UP * 0.84), 1.0)):
        d = flat(d0, n); s = np.cross(n, d)
        c0 = twig[at]
        string(f, [c0, c0 + d * 92.0], [3.2, 2.2], 0.9, "stalk", step=11.0)
        for v, h in ((34.0, -1.0), (34.0, 1.0), (68.0, -1.0), (68.0, 1.0), (92.0, 0.0)):
            g = W.unit(d * (0.55 if h else 1.0) + s * h)
            blade(f, c0 + d * v + g * 3.0, g, n, 50.0, lambda q: 3.0 + 19.0 * math.sin(math.pi * (0.12 + 0.82 * q)) ** 0.9, 5, 6.0)
    return f.finish(24.0, heart=ROOM)


def taro():
    """Taro: four tall stalks from one crown, each holding out a huge arrow-headed leaf that hangs point down from a spot inside its own edge, and under the soil line a fat corm ringed like a barrel, with two little ones budding off it."""
    f = Figure()
    hi = -44.0
    earth(f, hi, 118.0)
    crown = UP * (hi + 6.0)
    for a, h, tip, size, z in ((-0.62, 116.0, -0.62, 1.0, 6.0), (-0.16, 168.0, -0.28, 1.05, -10.0), (0.30, 150.0, 0.34, 1.0, 8.0), (0.78, 104.0, 0.70, 0.92, 4.0)):
        d = UP * math.cos(a) + RIGHT * math.sin(a)
        end = crown + d * h + NEAR * z
        string(f, [crown + RIGHT * a * 12.0, crown + d * h * 0.5 + UP * 10.0 + NEAR * z * 0.5, end], [7.0, 5.4, 4.2], 0.95, "stalk")
        n = W.unit(NEAR + UP * 0.45 + RIGHT * a * 0.3)
        g = flat(W.unit(-UP + RIGHT * math.tan(tip) * 0.8), n)
        s = np.cross(n, g)
        c = end + n * 4.0
        L, wide = 72.0 * size, 68.0 * size
        rows = 7
        for i in range(rows):          # from the stalk down to the point
            q = (i + 0.5) / rows
            w = wide * (1.0 - q) ** 0.66 + 2.0
            for e in (-1.0, 1.0):
                f.plate(c + g * L * q + s * e * (w / 4 + 0.8) - n * 8.0 * q * q, W.unit(n - s * e * 0.24), g, (w / 2 * 0.95, 2.4, L / rows * 0.94), "leaf")
        for i in range(4):          # and the two lobes that stand up behind it
            q = (i + 0.5) / 4
            for e in (-1.0, 1.0):
                x = wide * (0.235 + 0.05 * q)
                f.plate(c - g * 30.0 * size * q + s * e * x, W.unit(n - s * e * 0.24), g, (wide * 0.44 * (1.0 - q * q * 0.72), 2.4, 30.0 * size / 4 * 0.94), "leaf")
    def corm(top, d, L, R, m):
        s = W.unit(np.cross(NEAR, d)); rows = max(4, round(L / 9.0))
        for i in range(rows):
            q = (i + 0.5) / rows
            w = R * math.sin(math.pi * (0.16 + 0.76 * q)) ** 0.6
            for k in range(m):
                o = s * math.cos(TAU * k / m) + NEAR * math.sin(TAU * k / m)
                f.plate(top + d * L * q + o * w, W.unit(o + d * 0.35), d, (TAU * w / m * 0.96, 3.0, L / rows * 0.80), "corm")
        return top + d * L
    foot = corm(crown - UP * 12.0, -UP, 82.0, 33.0, 13)
    for e, y in ((-1.0, 40.0), (1.0, 56.0)):
        corm(crown - UP * y + RIGHT * e * 31.0, W.unit(-UP * 0.75 + RIGHT * e * 0.66), 38.0, 14.0, 8)
    for k in range(5):
        x = (k - 2) / 2
        string(f, [foot + RIGHT * x * 10.0 + UP * 3.0, foot + RIGHT * x * 26.0 - UP * (30.0 - 8.0 * abs(x))], [2.0, 1.2], 0.9, "root")
    return f.finish(24.0, heart=ROOM)


SPECIES = {
    "SweetPotato": (sweet_potato, "heart-shaped leaves above the soil line and a hand of swollen tubers among the stones below it",
        "All the leaves are upstairs being charming. The work is down here. Each element is its own plant."),
    "Taro": (taro, "huge arrow-headed leaves hanging point down from tall stalks, over a corm ringed like a barrel",
        "Four umbrellas and somebody underneath, keeping dry. Each element is its own plant."),
    "Elderberry": (elder, "a wide hanging plate of tiny berries on a stalk that forks and forks again, under leaves of five leaflets",
        "Ask before you pick. Somebody old lives in there. Each element is its own plant."),
    "PanicleHydrangea": (panicle, "a heavy cone of flat four-petalled florets above two pairs of ribbed leaves",
        "The round ones got famous. This one kept its point. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
