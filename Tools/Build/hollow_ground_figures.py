#!/usr/bin/env python3
"""Empty things with something living in them: a geode sawn open, a snail's shell under moss and a stag's skull in flower (FigureFlora).

    python3 Tools/Build/hollow_ground_figures.py [Species ...] [--elements]    # draw them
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


def frame(d):
    u = W.unit(np.cross(d, UP if abs(float(d @ UP)) < 0.9 else RIGHT))
    return u, np.cross(d, u)


def geode():
    """A geode sawn open: a rough round stone with one flat face, rings of agate on the cut one inside another, and in the hollow at the middle a crowd of six-sided crystals, all pointing out at you."""
    f = Figure()
    look = W.unit(NEAR * 0.86 + UP * 0.28 + RIGHT * 0.26)
    u, v = frame(look)
    R, cut = 90.0, 0.26
    n = 740
    for k in range(n):          # the rough outside
        z = 1.0 - 2.0 * (k + 0.5) / n
        o = look * -z + (u * math.cos(k * W.GOLDEN) + v * math.sin(k * W.GOLDEN)) * math.sqrt(1.0 - z * z)
        if float(o @ look) > cut - 0.02:
            continue
        t = W.unit(turned(k * 5) + UP * math.sin(k * 1.1))
        f.plate(o * R * (1.0 + 0.03 * math.sin(k * 2.7)), W.unit(o + t * 0.18), W.unit(np.cross(o, t)), (11.4, 6.0, 11.4), "rind")

    def edge(a, r):          # the rings follow one another's bends
        return r * (1.0 + 0.055 * math.sin(3.0 * a + 0.6) + 0.035 * math.sin(5.0 * a + 2.0)) if r < 80.0 else r
    plane = look * R * cut
    for g, (r, w) in enumerate(((86.0, 8.0), (77.0, 6.4), (69.0, 7.4), (60.5, 5.6), (53.0, 6.4))):          # the cut face
        m = round(TAU * r / 8.6)
        for i in range(m):
            a0, a1 = i * TAU / m, (i + 1) * TAU / m
            p, q = (plane + (u * math.cos(a) + v * math.sin(a)) * edge(a, r) for a in (a0, a1))
            bar(f, p, q, look, w, 5.0, "band", root=(g == 0 and i == 0))
    for j, (r, h) in enumerate(((49.0, -8.0), (47.0, -17.0))):          # the wall of the hollow
        m = round(TAU * r / 9.0)
        for i in range(m):
            a0, a1 = i * TAU / m, (i + 1) * TAU / m
            p, q = (plane + look * h + (u * math.cos(a) + v * math.sin(a)) * edge(a, r) for a in (a0, a1))
            bar(f, p, q, W.unit(p - plane - look * h), 8.4, 3.0, "band")
    for k in range(17):          # the crystals
        rr = 44.0 * math.sqrt((k + 0.55) / 17)
        o = u * math.cos(k * W.GOLDEN) + v * math.sin(k * W.GOLDEN)
        d = W.unit(look + o * (0.55 * rr / 44.0) * (-0.75 if rr > 34.0 else 0.35))
        x, y = frame(d)
        w = 8.6 + 1.8 * math.sin(k * 2.3)
        foot = plane + o * rr - look * 36.0
        long = 22.0 + 9.0 * math.sin(k * 1.9) + (4.0 if rr < 20.0 else 0.0)
        steps = max(2, math.ceil(long / 8.0))
        for i in range(6):
            g = x * math.cos(i * TAU / 6) + y * math.sin(i * TAU / 6)
            for s in range(steps):
                f.plate(foot + d * long * (s + 0.5) / steps + g * w * 0.87, g, d, (w * 0.98, 2.2, long / steps * 0.97), "crystal")
            bar(f, foot + d * long + g * w * 0.84, foot + d * (long + 1.15 * w) + g * 0.8, W.unit(g + d * 0.6), w * 0.60, 2.2, "point")
    for k in range(60):          # what they stand on
        rr = 47.0 * math.sqrt((k + 0.5) / 60)
        o = u * math.cos(k * W.GOLDEN) + v * math.sin(k * W.GOLDEN)
        f.plate(plane + o * rr - look * (37.0 - 13.0 * (rr / 47.0) ** 3), W.unit(look - o * 0.4 * rr / 47.0), o, (10.4, 3.0, 10.4), "floor")
    return f.finish(13.0, heart=ROOM)


def moss_shell():
    """A snail's shell the snail has left: whorls winding out from a small raised eye to a wide open mouth with a rolled lip, growth lines across them, moss lying thick over the top and a few ferns and flowers rooted in it."""
    f = Figure()
    turns, grow = 2.9, 0.150
    face = W.unit(B)
    c0 = -A * 6.0 + UP * 6.0
    X, Y = A, UP
    end = turns * TAU

    def spine(t):
        r = 72.0 * math.exp(grow * (t - end) * 0.92)
        a = -t + end - 0.55
        return c0 + (X * math.cos(a) + Y * math.sin(a)) * r + face * (30.0 - 30.0 * (t / end) ** 1.2) * 0.9, 33.0 * math.exp(grow * (t - end) * 0.92), a
    ts = [0.0]
    while ts[-1] < end:
        _, q, _ = spine(ts[-1])
        r = q * 1.6
        ts.append(ts[-1] + min(0.5, 8.6 / max(12.0, r + q * 0.55)))
    ts = [t for t in ts if spine(t)[1] > 3.0]
    for k in range(len(ts) - 1):          # the whorls
        (p, r0, a0), (q, r1, a1) = spine(ts[k]), spine(ts[k + 1])
        d = W.unit(q - p)
        o0 = W.unit(X * math.cos(a0) + Y * math.sin(a0))
        s = W.unit(np.cross(d, o0))
        n = max(6, round(TAU * r0 / 9.0))
        for i in range(n):
            b = (i + 0.5 * (k % 2)) * TAU / n
            g = o0 * math.cos(b) + s * math.sin(b)
            if math.cos(b) < -0.55 and ts[k] > TAU * 0.6:          # where a whorl lies on the one inside it
                continue
            rib = 1.0 + 0.030 * (1 if k % 4 == 0 else 0)
            bar(f, p + g * r0 * rib, q + g * r1 * rib, g, TAU * (r0 + r1) / 2 / n * 0.93, 3.6 if k % 4 else 5.0, "shell", root=(k == len(ts) - 3 and i == 0))
    p, r, a = spine(ts[-1])          # the lip
    pd = W.unit(p - spine(ts[-2])[0])
    o0 = X * math.cos(a) + Y * math.sin(a)
    s = W.unit(np.cross(pd, o0))
    m = 30
    for i in range(m):
        g0, g1 = (o0 * math.cos(b) + s * math.sin(b) for b in (i * TAU / m, (i + 1) * TAU / m))
        bar(f, p + pd * 3.0 + g0 * (r + 3.0), p + pd * 3.0 + g1 * (r + 3.0), W.unit(g0 + g1), 9.0, 5.0, "lip")
    k = 0
    for t in np.linspace(end - TAU * 0.47, end - TAU * 0.20, 17):          # the moss, over the top of the last whorl
        p, r, a = spine(float(t))
        o = X * math.cos(a) + Y * math.sin(a)
        for b in np.linspace(-1.15, 1.15, 9):
            g = W.unit(o * math.cos(b) + face * math.sin(b))
            if float(g @ UP) < 0.42 + 0.12 * math.sin(k * 1.7):
                k += 1
                continue
            c = p + g * (r + 4.5 + 1.6 * math.sin(k * 2.2))
            t2 = W.unit(np.cross(g, face + UP * 0.1))
            f.plate(c, W.unit(g + turned(k * 3) * 0.35), W.unit(t2 + g * 0.35), (6.4, 3.4, 8.0), "moss")
            if k % 17 == 4:          # a fern
                for e in range(4):
                    w = W.unit(UP + turned(e, 4, k) * 0.75)
                    way = string(f, [c, c + w * 20.0 + UP * 4.0, c + w * 36.0 - UP * 5.0], [2.8, 2.4, 1.6], 0.9, "frond", step=7.0)
                    for q in range(1, len(way)):
                        dq = W.unit(way[q] - way[q - 1])
                        sq = W.unit(np.cross(dq, g + UP * 0.02))
                        for h in (-1.0, 1.0):
                            f.plate(way[q] + sq * h * 5.4, W.unit(np.cross(sq, dq)), W.unit(sq * h + dq * 0.4), (4.4, 1.5, 9.0 - 1.4 * q), "leaf")
            elif k % 13 == 7:
                string(f, [c, c + UP * 15.0 + g * 3.0, c + UP * 34.0 + g * 6.0], [3.0, 2.6, 2.6], 0.9, "stem", step=7.6)
                flower(f, c + UP * 36.0 + g * 6.0, W.unit(UP * 0.6 + B * 0.8), 12.0, 7, turn=k)
            k += 1
    ground = float(min(c[1] for c in f.c))
    for i in range(-10, 11):          # the turf it lies on
        for j in range(-5, 6):
            if (i / 10.4) ** 2 + (j / 5.4) ** 2 < 1.0:
                c = A * (i * 9.0 + 4.0) + B * j * 9.0 + UP * (ground + 2.0 + 2.0 * math.sin(i * 0.9 + j))
                f.plate(c, W.unit(UP + turned(i * 3 + j) * 0.1), A, (8.4, 3.6, 8.4), "turf")
                if (i * 7 + j * 5) % 6 == 0:
                    for e in range(3):
                        g = W.unit(UP + turned(e, 3, i) * 0.5)
                        f.plate(c + g * 8.0, W.unit(np.cross(g, A)), g, (3.0, 1.5, 14.0), "grass")
    return f.finish(13.0, heart=ROOM)


def stag_skull():
    """A stag's skull in flower: a long tapering face with the light in its brow, two deep round sockets, a split nose, a row of teeth, branching antlers sweeping up and out, flowers along the brow and ivy wound up the tines."""
    f = Figure()
    F = W.unit(B * 0.93 - UP * 0.36)          # the way the muzzle points
    T = W.unit(UP * 0.93 + B * 0.36)          # out of the top of the head
    S = W.unit(np.cross(T, F))
    c0 = UP * -8.0 - F * 4.0
    rows = [(-46.0, 24.0, 22.0), (-38.0, 33.0, 28.0), (-28.0, 37.0, 31.0), (-18.0, 38.0, 32.0), (-8.0, 37.0, 31.0), (2.0, 35.0, 29.0), (12.0, 32.0, 26.0), (22.0, 28.0, 23.0), (32.0, 24.0, 20.5), (42.0, 21.0, 18.5), (52.0, 18.5, 16.5), (62.0, 16.5, 14.5), (72.0, 15.0, 12.5), (82.0, 14.0, 10.0), (90.0, 11.0, 7.0)]
    eyes = [c0 + F * 8.0 + T * 17.0 + S * e * 27.0 for e in (-1.0, 1.0)]
    for k, ((h0, w0, t0), (h1, w1, t1)) in enumerate(zip(rows, rows[1:])):
        n = max(12, round(TAU * (w0 + t0) / 2 / 8.6))
        for i in range(n):
            a = (i + 0.5 * (k % 2)) * TAU / n
            p = c0 + F * h0 + S * math.cos(a) * w0 + T * (math.sin(a) * t0)
            q = c0 + F * h1 + S * math.cos(a) * w1 + T * (math.sin(a) * t1)
            m = (p + q) / 2
            if any(float(np.linalg.norm(m - e)) < 17.0 for e in eyes):
                continue
            if h0 > 50.0 and math.sin(a) > 0.30 and abs(math.cos(a)) < 0.80:          # the nose
                continue
            if h0 < 26.0 and math.sin(a) < -0.72:          # open underneath, behind the teeth
                continue
            o = W.unit(S * math.cos(a) / w0 + T * math.sin(a) / t0)
            bar(f, p, q, o, TAU * (w0 + t0) / 2 / n * 0.93, 3.4, "bone", root=(k == 9 and i == 0))
    for i in range(16):          # the back of the head
        for j in range(3):
            a = i * TAU / 16
            r = (0.25, 0.55, 0.85)[j]
            if j == 0 and i % 3 or j == 1 and i % 2:
                continue
            f.plate(c0 - F * (49.0 - 4.0 * r) + S * math.cos(a) * 25.0 * r + T * math.sin(a) * 23.0 * r, -F, S, (8.0, 3.2, 8.0), "bone")
    for e, eye in zip((-1.0, 1.0), eyes):          # the rims of the sockets
        o = W.unit(S * e * 0.62 + T * 0.62 + F * 0.40)
        x, y = frame(o)
        for i in range(12):
            g0, g1 = (x * math.cos(b) + y * math.sin(b) for b in (i * TAU / 12, (i + 1) * TAU / 12))
            bar(f, eye + o * 1.0 + g0 * 16.5, eye + o * 1.0 + g1 * 16.5, W.unit(g0 + g1), 7.0, 4.6, "socket")
        for i in range(7):          # teeth
            h = 24.0 + 7.4 * i
            w = 23.0 - 1.1 * i
            f.plate(c0 + F * h + S * e * w * 0.72 - T * (22.0 - 1.1 * i), S * e, T, (6.4, 4.6, 9.0), "tooth")
        base = c0 - F * 26.0 + T * 27.0 + S * e * 17.0          # the antlers
        beam = [base, base + T * 24.0 + S * e * 22.0 - F * 12.0, base + T * 58.0 + S * e * 50.0 - F * 18.0, base + T * 96.0 + S * e * 60.0 - F * 6.0, base + T * 132.0 + S * e * 48.0 + F * 14.0]
        P, r = bent(beam, [8.4, 7.4, 6.8, 5.6, 3.0], 8.4)
        lathe(f, P, r, 7, 2.8, "antler")
        for i in range(9):          # the burr at the root
            b = i * TAU / 9
            x, y = frame(W.unit(beam[1] - beam[0]))
            f.plate(base + (x * math.cos(b) + y * math.sin(b)) * 9.6 + W.unit(beam[1] - beam[0]) * 3.0, W.unit(beam[1] - beam[0]), x * math.cos(b) + y * math.sin(b), (6.4, 6.0, 5.0), "antler")
        for q, long, lean in ((0.14, 44.0, 1.0), (0.42, 46.0, 0.8), (0.66, 42.0, 0.55), (0.84, 32.0, 0.2)):
            b = P[int(q * (len(P) - 1))]
            d = W.unit(F * lean * 0.35 + T * 0.80 - S * e * (0.62 if q < 0.8 else 0.9))
            string(f, [b, b + d * long * 0.5 + F * 2.0, b + d * long + T * 7.0], [8.0, 6.4, 3.0], 0.95, "antler", step=8.0)
        way = [c0 - F * 40.0 - T * 20.0 + S * e * 30.0, c0 - F * 40.0 + T * 6.0 + S * e * 36.0, c0 - F * 32.0 + T * 24.0 + S * e * 30.0]          # ivy, from behind the jaw and up the beam
        for i in range(1, 15):
            j = int(i / 14 * 0.86 * (len(P) - 1))
            x, y = frame(W.unit(P[min(j + 1, len(P) - 1)] - P[max(0, j - 1)]))
            way.append(P[j] + (x * math.cos(i * 1.2) + y * math.sin(i * 1.2)) * (r[j] + 4.4))
        vine = string(f, way, [4.6] * (len(way) - 2) + [3.4, 2.4], 0.9, "vine", step=8.0)
        for i in range(1, len(vine)):
            g = W.unit(turned(i) + T * 0.4 + F * 0.3)
            s = W.unit(np.cross(g, T + F * 0.1))
            for h in (-1.0, 1.0):
                w = W.unit(g + s * h * 0.8)
                f.plate(vine[i] + w * 6.6, W.unit(np.cross(s, g)), w, (5.6, 1.6, 10.4), "leaf")
    for i, (h, x) in enumerate(((-30.0, 0.0), (-20.0, 13.0), (-20.0, -13.0), (-9.0, 3.0))):          # and along the brow
        b = c0 + F * h + S * x + T * 31.0
        g = W.unit(T + S * x * 0.03 + F * 0.25)
        string(f, [b, b + g * (12.0 + 4.0 * (i % 2))], [3.0, 2.8], 0.9, "stem", step=7.0)
        flower(f, b + g * (15.0 + 4.0 * (i % 2)), g, 13.0, 8, turn=i)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "Geode": (geode, "a rough round stone sawn open, rings of agate on the cut face and a crowd of six-sided crystals in the hollow at the middle",
        "It was plain for a very long time and it did not mind. Each element is its own plant."),
    "MossShell": (moss_shell, "an empty snail shell, whorls winding out to a wide open mouth with a rolled lip, moss thick over the top with ferns and flowers rooted in it",
        "The snail moved out. The garden did not. Each element is its own plant."),
    "StagSkull": (stag_skull, "a stag's skull with branching antlers, flowers along the brow and ivy wound up the tines",
        "It is spring in there. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
