#!/usr/bin/env python3
"""Old things put out to grass: a bicycle the bindweed has taken, a rowing boat full of flowers and a teapot with a geranium in it (FigureFlora).

    python3 Tools/Build/shed_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from arbor_figures import flower
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, lathe, string, turned
from market_figures import bent
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np
A, B = W.unit(RIGHT * 0.94 + NEAR * 0.34), W.unit(NEAR * 0.94 - RIGHT * 0.34)


def tube(f, pts, r, part, n=5, root=False):
    """A thin pipe with real roundness."""
    P, q = bent(pts, [r] * len(pts), 8.6)
    lathe(f, P, q, n, 2.2, part, root)
    return P


def bicycle():
    """An old bicycle gone to the bindweed: two spoked wheels, a diamond frame, a saddle and dropped-forward handlebars, a basket of flowers in front and one long vine wound along the frame and round the back wheel with trumpets open all over it."""
    f = Figure()
    low = -76.0
    R = 46.0
    back, front = -A * 78.0 + UP * (low + R), A * 78.0 + UP * (low + R)
    for hub in (back, front):
        for i in range(34):          # the tyre and the rim
            g0, g1 = (A * math.cos(a) + UP * math.sin(a) for a in (i * TAU / 34, (i + 1) * TAU / 34))
            bar(f, hub + g0 * R, hub + g1 * R, W.unit(g0 + g1), 6.6, 5.4, "tyre")
        for i in range(12):
            g = A * math.cos(i * TAU / 12) + UP * math.sin(i * TAU / 12)
            string(f, [hub + g * 4.0 + B * (2.0 if i % 2 else -2.0), hub + g * (R - 3.0)], [2.8, 2.4], 1.0, "spoke")
        f.plate(hub, B, A, (8.0, 14.0, 8.0), "hub", root=(hub is back))
    crank = -A * 12.0 + UP * (low + 40.0)
    seat = -A * 32.0 + UP * (low + 104.0)
    neck = A * 52.0 + UP * (low + 104.0)
    neck2 = A * 56.0 + UP * (low + 88.0)
    frame = []
    for pts in ([crank, seat], [seat - (seat - crank) * 0.10, neck], [crank, neck2], [neck + (neck - neck2) * 0.6, neck2]):
        frame.append(tube(f, pts, 3.4, "frame"))
    for e in (-1.0, 1.0):          # the stays and the fork
        tube(f, [crank + B * e * 5.0, back + B * e * 7.5], 2.4, "frame", 4)
        tube(f, [seat - (seat - crank) * 0.12 + B * e * 4.0, back + B * e * 7.5], 2.4, "frame", 4)
        tube(f, [neck2 + B * e * 5.5, A * 66.0 + B * e * 8.0 + UP * (low + 66.0), front + B * e * 7.5], 2.6, "frame", 4)
    post = seat + W.unit(seat - crank) * 15.0
    tube(f, [seat, post], 2.8, "frame", 4)
    for i in range(5):          # the saddle
        w = (21.0, 23.0, 17.0, 11.0, 8.0)[i]
        m = max(1, round(w / 7.6))
        for j in range(m):
            s = ((j + 0.5) / m * 2.0 - 1.0) * w / 2.0
            f.plate(post + A * (-13.0 + 8.0 * i) + B * s + UP * (4.0 - 0.02 * s * s), UP, A, (w / m * 0.94, 5.4, 7.6), "saddle")
    top = neck + (neck - neck2) * 0.7 + UP * 10.0
    tube(f, [neck + (neck - neck2) * 0.5, top], 2.8, "frame", 4)
    for e in (-1.0, 1.0):          # the handlebars
        tube(f, [top, top + B * e * 14.0 + A * 4.0 + UP * 5.0, top + B * e * 29.0 - A * 6.0 + UP * 6.0, top + B * e * 32.0 - A * 28.0 + UP * 2.0], 2.6, "bars", 5)
    for i in range(16):          # chain wheel, cranks, pedals
        g0, g1 = (A * math.cos(a) + UP * math.sin(a) for a in (i * TAU / 16, (i + 1) * TAU / 16))
        bar(f, crank + B * 7.0 + g0 * 13.0, crank + B * 7.0 + g1 * 13.0, W.unit(g0 + g1), 3.4, 4.4, "gear")
    for i in range(5):
        g = A * math.cos(i * TAU / 5) + UP * math.sin(i * TAU / 5)
        bar(f, crank + B * 7.0 + g * 2.0, crank + B * 7.0 + g * 12.0, B, 3.4, 3.0, "gear")
    for e in (-1.0, 1.0):
        d = W.unit(A * 0.7 * e - UP * 0.7 * e)
        string(f, [crank + B * e * 6.0, crank + B * e * 11.0 + d * 24.0], [4.4, 4.0], 0.9, "gear")
        f.plate(crank + B * e * 18.0 + d * 26.0, UP, B, (8.0, 3.6, 13.0), "gear")
    for y in (12.8, -12.8):          # the chain
        string(f, [crank + B * 7.0 + UP * y, back + B * 7.0 + UP * y * 0.4], [2.6, 2.6], 1.0, "gear")
    c = neck + A * 32.0 + UP * 8.0          # the basket
    for j in range(5):
        half, h = 15.0 + 1.6 * j, -13.0 + 7.0 * j
        for o, s in ((A, B), (B, A), (-A, B), (-B, A)):
            for i in range(4):
                if (i + j) % 2 == 0 or j in (0, 4):
                    f.plate(c + o * half + s * ((i + 0.5) / 4 * 2.0 - 1.0) * half + UP * h, o, s, (6.4, 2.6, half / 2 * 0.95), "basket")
    for i in range(16):
        f.plate(c + A * ((i % 4) - 1.5) * 7.6 + B * ((i // 4) - 1.5) * 7.6 - UP * 15.0, UP, A, (7.0, 2.6, 7.0), "basket")
    for k in range(10):
        o = turned(k)
        r = 4.6 * math.sqrt(k + 0.5)
        tip = c + o * r * 1.7 + UP * (32.0 - 0.7 * r + 5.0 * math.sin(k * 2.0))
        string(f, [c + o * r * 0.6 - UP * 10.0, c + o * r + UP * 10.0, tip], [3.0, 2.8, 2.4], 0.9, "stem")
        flower(f, tip + UP * 2.0, W.unit(UP + o * 0.6), 9.0, 7, turn=k)
    vine = []          # the bindweed: up the back wheel, along the frame to the bars
    for i in range(15):
        a = -1.7 - i * 0.27
        g = A * math.cos(a) + UP * math.sin(a)
        vine.append(back + g * (R + 5.0 + 3.0 * math.sin(i * 1.9)) + B * 6.5 * math.cos(i * 1.6))
    s0, s1 = seat - (seat - crank) * 0.10, neck
    for i in range(13):
        t = i / 12
        a = i * 1.25
        vine.append(s0 + (s1 - s0) * t + (UP * math.cos(a) + B * math.sin(a)) * 8.6)
    way = string(f, vine, [4.6] * (len(vine) - 2) + [3.6, 2.6], 0.9, "vine", step=8.0)
    for i in range(1, len(way)):
        o = W.unit(turned(i) + UP * 0.5 + B * 0.4)
        s = W.unit(np.cross(o, UP + A * 0.1))
        for e, d in ((-1.0, 0.45), (1.0, 0.45), (0.0, 1.0)):          # an arrowhead leaf
            g = W.unit(o * d + s * e * 0.8)
            f.plate(way[i] + g * (6.0 if e else 8.0), W.unit(np.cross(s, o)), g, (5.0, 1.6, 9.0 if e else 13.0), "leaf")
        if i % 4 == 1:
            look = W.unit(o + B * 0.9)
            string(f, [way[i], way[i] + look * 8.0], [3.0, 3.0], 0.9, "vine")
            flower(f, way[i] + look * 12.0, look, 11.0, 7, cup=0.8, turn=i)
    return f.finish(13.0, heart=ROOM)


def flower_boat():
    """A rowing boat full of flowers: planks lapped from keel to gunwale, a sharp stem and a flat stern, two thwarts, a pair of oars laid over the side and tall flowers packed in between."""
    f = Figure()
    low = -40.0

    def hull(t, u):          # t stern 0 to stem 1, u keel 0 to gunwale 1
        wide = 40.0 * (1.0 - max(0.0, (t - 0.42) / 0.58) ** 2.2) * (0.74 + 0.26 * min(1.0, t / 0.35))
        sheer = 13.0 * (2.0 * t - 0.9) ** 2
        rise = 14.0 * max(0.0, (t - 0.7) / 0.3) ** 2
        return A * (-104.0 + 208.0 * t + 14.0 * u * t * t), wide * math.sin(math.pi / 2 * min(1.0, u ** 0.72)), low + rise + (46.0 + sheer - rise) * u ** 1.35
    rows, n = 7, 24
    for e in (-1.0, 1.0):
        for j in range(rows):
            for i in range(n):
                (a0, w0, h0), (a1, w1, h1) = hull(i / n, (j + 0.5) / rows), hull((i + 1) / n, (j + 0.5) / rows)
                (_, wa, ha), (_, wb, hb) = hull((i + 0.5) / n, j / rows), hull((i + 0.5) / n, (j + 1) / rows)
                p, q = a0 + B * e * w0 + UP * h0, a1 + B * e * w1 + UP * h1
                tilt = W.unit(B * e * (hb - ha) - UP * (wb - wa) + B * e * 0.01)
                bar(f, p, q, W.unit(tilt - UP * 0.10), math.hypot(wb - wa, hb - ha) * 0.97 + 0.6, 3.0, "plank")
        for i in range(n):          # the gunwale
            (a0, w0, h0), (a1, w1, h1) = hull(i / n, 1.0), hull((i + 1) / n, 1.0)
            bar(f, a0 + B * e * (w0 + 2.0) + UP * (h0 + 2.0), a1 + B * e * (w1 + 2.0) + UP * (h1 + 2.0), UP, 6.6, 5.0, "rail")
    for i in range(26):          # the keel
        t = i / 25
        a, _, h = hull(t, 0.0)
        f.plate(a + UP * (h - 3.4), UP, A, (6.4, 6.0, 8.0), "keel", root=(i == 12))
    for j in range(9):          # the stem and the stern
        a, w, h = hull(1.0, (j + 0.5) / 8)
        f.plate(a + A * 2.0 + UP * h, A, UP, (6.0, 5.6, 7.4), "keel")
        if j < 8:
            a, w, h = hull(0.0, (j + 0.5) / 8)
            m = max(1, round(w / 4.0))
            for i in range(m):
                f.plate(a - A * 1.5 + B * ((i + 0.5) / m * 2.0 - 1.0) * w + UP * h, A, B, (6.4, 3.0, 2.0 * w / m * 0.95), "plank")
    for t in (0.24, 0.60):          # the thwarts
        a, w, h = hull(t, 0.86)
        m = round(w * 2 / 8.6)
        for i in range(m):
            for g in (-4.4, 4.4):
                f.plate(a + A * g + B * ((i + 0.5) / m * 2.0 - 1.0) * w + UP * h, UP, B, (8.0, 3.6, 2.0 * w / m * 0.95), "thwart")
    for e in (-1.0, 1.0):          # the oars
        a, w, h = hull(0.44, 1.0)
        pin = a + B * e * (w + 2.0) + UP * (h + 7.0)
        d = W.unit(B * e * 0.86 - UP * 0.36 - A * 0.40)
        string(f, [pin - d * 30.0, pin, pin + d * 68.0], [5.0, 5.4, 5.0], 1.0, "oar")
        for i in range(4):
            for s in (-1.0, 1.0):
                f.plate(pin + d * (72.0 + 8.4 * i) + W.unit(np.cross(d, UP)) * s * 3.6, W.unit(np.cross(d, np.cross(d, UP))), d, (6.6, 2.4, 8.0), "oar")
    k = 0
    for i in range(11):          # the flowers
        t = 0.07 + 0.80 * (i + 0.5) / 11
        if abs(t - 0.24) < 0.03 or abs(t - 0.60) < 0.03:
            continue
        for e in (-1.0, 0.0, 1.0):
            a, w, h = hull(t, 0.42)
            b = a + B * e * w * 0.62 + UP * (h - (6.0 if e else 13.0))
            tall = 86.0 + 20.0 * math.sin(k * 1.9) - 14.0 * abs(e)
            o = W.unit(B * e * 0.8 + turned(k) * 0.35)
            tip = b + UP * tall + o * 15.0
            way = string(f, [b, b + UP * tall * 0.5 + o * 3.0, tip], [3.4, 3.0, 2.6], 0.9, "stem")
            if k % 4 == 1:          # a spire
                for j in range(6):
                    for s in range(4):
                        g = turned(s, 4, 0.8 * (j % 2))
                        f.plate(tip + UP * (7.4 * j - 20.0) + g * (6.6 - 0.9 * j), g, UP, (8.6 - 1.2 * j, 4.0, 7.2), "spire")
            else:
                flower(f, tip + UP * 2.0, W.unit(UP * 0.6 + o * 0.6 + B * 0.4), 14.0, 8, turn=k)
            for j in range(3):
                g = turned(j, 3, k * 1.3)
                m = way[min(len(way) - 1, 2 + j)]
                f.plate(m + g * 6.0 + UP * 3.0, W.unit(UP - g * 0.5), W.unit(g + UP * 0.6), (5.6, 1.7, 13.0), "leaf")
            k += 1
    return f.finish(13.0, heart=ROOM)


def teapot():
    """A teapot with a plant in it: a round belly on a foot ring, a spout curling up on one side and a looped handle on the other, its lid gone and a geranium in its place."""
    f = Figure()
    low = -84.0
    shape = [(0.0, 50.0), (8.0, 57.0), (18.0, 63.0), (34.0, 68.0), (52.0, 68.0), (66.0, 62.0), (76.0, 54.0), (87.0, 41.0)]
    P, r = bent([UP * (low + h) for h, _ in shape], [q for _, q in shape], 7.0)
    lathe(f, P, r, 32, 3.4, "pot")
    for h, q, w in ((-4.0, 48.0, 8.0), (90.0, 39.0, 5.0)):
        n = round(TAU * q / 7.6)
        for i in range(n):
            bar(f, turned(i, n) * q + UP * (low + h), turned(i + 1, n) * q + UP * (low + h), turned(i + 0.5, n), w, 5.0, "rim", root=(h < 0 and i == 0))
    S, q = bent([A * 60.0 + UP * (low + 30.0), A * 82.0 + UP * (low + 34.0), A * 97.0 + UP * (low + 54.0), A * 106.0 + UP * (low + 80.0), A * 122.0 + UP * (low + 96.0)], [18.0, 14.0, 10.0, 8.4, 8.8], 8.2)
    lathe(f, S, q, 10, 3.0, "spout")
    H = [-A * 56.0 + UP * (low + 74.0), -A * 78.0 + UP * (low + 84.0), -A * 102.0 + UP * (low + 72.0), -A * 106.0 + UP * (low + 48.0), -A * 90.0 + UP * (low + 28.0), -A * 64.0 + UP * (low + 20.0)]
    P, q = bent(H, [7.0, 6.4, 6.4, 6.4, 6.4, 6.4], 8.2)
    lathe(f, P, q, 7, 2.8, "handle")
    top = UP * (low + 82.0)
    for i in range(-4, 5):
        for j in range(-4, 5):
            if i * i + j * j < 17:
                f.plate(top + A * i * 8.6 + B * j * 8.6, UP, A, (8.0, 3.6, 8.0), "earth")
    for k in range(9):          # the geranium: round frilled leaves low, heads of bloom above
        o = turned(k, 9, 0.2)
        tip = top + o * (44.0 + 8.0 * math.sin(k * 2.0)) + UP * (30.0 + 10.0 * math.sin(k * 1.3))
        string(f, [top + o * 9.0, top + o * 25.0 + UP * 24.0, tip], [3.6, 3.2, 2.8], 0.9, "stem")
        nrm = W.unit(UP + o * 0.45)
        u = W.unit(np.cross(nrm, B + A * 0.2))
        v = np.cross(nrm, u)
        for i in range(9):
            g = u * math.cos(i * TAU / 10) + v * math.sin(i * TAU / 10)
            f.plate(tip + g * 8.0 + nrm * 1.0, W.unit(nrm - g * 0.25), g, (6.4, 1.8, 13.0), "leaf")
    for k in range(5):
        o = turned(k, 5, 0.7) if k else UP * 0.0
        tip = top + o * 26.0 + UP * (86.0 if k == 0 else 66.0 + 7.0 * math.sin(k * 2.0))
        string(f, [top + o * 5.0, top + o * 12.0 + UP * 36.0, tip], [4.0, 3.4, 3.0], 0.9, "stem")
        for i in range(17):
            h = 1.0 - 1.5 * (i + 0.5) / 17
            g = turned(i) * math.sqrt(1.0 - h * h) + UP * h
            string(f, [tip, tip + g * 9.0], [2.0, 2.0], 0.9, "stem")
            s = W.unit(np.cross(g, UP + A * 0.1))
            for e in (-1.0, 1.0):
                f.plate(tip + g * 14.0 + s * e * 3.0, W.unit(g + s * e * 0.3), W.unit(np.cross(g, s)), (5.6, 1.8, 9.0), "bloom")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "OldBicycle": (bicycle, "two spoked wheels, a diamond frame, saddle and handlebars, a basket of flowers in front and one long bindweed wound all along it with trumpets open",
        "It has not gone anywhere for years and it has come a long way. Each element is its own plant."),
    "FlowerBoat": (flower_boat, "a rowing boat of lapped planks with a sharp stem and a flat stern, two thwarts, a pair of oars and tall flowers packed in between",
        "It floats better than it ever did. Each element is its own plant."),
    "Teapot": (teapot, "a round-bellied teapot with a curling spout and a looped handle, its lid gone and a geranium growing out of it",
        "The lid is still being looked for. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
