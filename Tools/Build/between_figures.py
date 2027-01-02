#!/usr/bin/env python3
"""In between: an archaeopteryx on a limb, a cuttlefish over small fry, and a mudskipper out of the water."""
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


def archaeopteryx_limb():
    """An archaeopteryx on a branch: a small dinosaur's head with teeth, both wings thrown open with three claws at the bend of each, feathered legs, and a long bony tail with a feather to either side of every joint."""
    f = Figure()
    hose(f, [P(-150.0, -84.0, -6.0), P(-60.0, -70.0, -4.0), P(40.0, -78.0, -4.0), P(150.0, -64.0, -6.0)], 9.0, 6.4, 32, "bark", around=8)
    way = [P(-34.0, -40.0), P(-26.0, -26.0), P(-6.0, -4.0), P(14.0, 18.0), P(24.0, 30.0)]
    body(f, way, [8.0, 15.0, 20.0, 17.0, 11.0], [8.0, 13.0, 17.0, 15.0, 10.0], 12, 17, "bird", thick=3.1)
    hose(f, [P(24.0, 30.0), P(38.0, 50.0), P(40.0, 72.0), P(52.0, 86.0)], 10.0, 7.4, 9, "neck", around=9)
    h = P(64.0, 90.0)
    d = W.unit(P(0.97, -0.22))
    o = W.unit(P(0.22, 0.97))
    shell(f, h, d, o, NEAR, 17.0, 11.4, 10.0, 9, 13, "head", thick=2.7, skip=lambda p: math.hypot(float((p - h) @ d) - 2.0, float((p - h) @ o) - 3.0) < 3.8)
    for g, spread in ((1.0, 0.06), (-1.0, -0.30)):               # jaws a little open, teeth in both
        v = W.unit(d + o * spread)
        r0 = h + d * 12.0 + o * (2.0 * g - 1.0)
        string(f, [r0, r0 + v * 16.0, r0 + v * 31.0], [8.0, 6.4, 3.6], 0.95, "jaw", step=5.4)
        for k in range(5):
            f.plate(r0 + v * (6.0 + 5.4 * k) - o * g * 5.0, NEAR, o, (2.4, 2.4, 4.4), "tooth")

    def wing(sh, el, wr, tip, z, m):
        string(f, [sh, el, wr], [9.0, 8.0, 7.4], 0.95, "wing", step=7.0)
        string(f, [wr, tip], [6.4, 3.6], 0.95, "wing", step=7.0)
        fwd = W.unit(tip - wr)
        for k in range(3):                                       # three free claws at the bend
            a = 0.35 + 0.42 * k
            u = W.unit(fwd * math.cos(a) + (UP * 0.9 + RIGHT * 0.45) * math.sin(a))
            string(f, [wr, wr + u * 15.0, wr + u * 23.0 - UP * 5.0], [4.6, 4.0, 2.4], 0.95, "claw", step=6.0)
        line = [sh, el, wr, tip]
        acc = [0.0]
        for a, b in zip(line, line[1:]):
            acc.append(acc[-1] + float(np.linalg.norm(b - a)))
        for k in range(m):                                       # quills, turning from down to out along the arm
            q = (k + 0.4) / m
            s = q * acc[-1]
            i = min(int(np.searchsorted(acc, s, side="right")) - 1, 2)
            p = line[i] + (line[i + 1] - line[i]) * ((s - acc[i]) / (acc[i + 1] - acc[i]))
            ang = q ** 1.3
            v = W.unit((-UP * 0.9 - RIGHT * 0.25) * (1.0 - ang) + (fwd * 1.0 - RIGHT * 0.10) * ang)
            L = 40.0 + 34.0 * math.sin(math.pi * min(1.0, 0.25 + 0.55 * q))
            n = max(4, int(L / 11.0))
            for e in range(n):
                f.plate(p + v * (6.0 + L * (e + 0.5) / n), W.unit(NEAR + RIGHT * (0.12 if k % 2 else -0.12)), v, (9.4 - 2.4 * (e / n), 3.0, L / n * 0.92), "quill")
    wing(P(10.0, 20.0, 13.0), P(-26.0, 48.0, 28.0), P(-52.0, 92.0, 36.0), P(-104.0, 128.0, 38.0), 1.0, 13)
    wing(P(16.0, 22.0, -13.0), P(50.0, 14.0, -34.0), P(94.0, 14.0, -44.0), P(148.0, 34.0, -46.0), -1.0, 12)
    tail = [P(-34.0, -42.0), P(-62.0, -58.0, 14.0), P(-98.0, -98.0, 20.0), P(-126.0, -140.0, 22.0)]
    ts = np.linspace(0.0, 1.0, 15)
    for k, q in enumerate(ts):                                   # the bony tail, feathers in pairs
        s = q * 3
        i = min(int(s), 2)
        p = tail[i] * (1 - s + i) + tail[i + 1] * (s - i)
        v = W.unit(tail[i + 1] - tail[i])
        w = W.unit(np.cross(NEAR, v))
        f.plate(p, NEAR, v, (7.0 - 3.0 * q, 6.0 - 2.0 * q, 9.0), "tail")
        if k > 1:
            for g in (-1.0, 1.0):
                u = W.unit(v * 0.72 + w * g * 0.70)
                L = 22.0 + 12.0 * math.sin(math.pi * min(1.0, q + 0.1))
                for e in range(3):
                    f.plate(p + u * (6.0 + L * (e + 0.5) / 3), W.unit(NEAR + w * g * 0.2), u, (7.4, 3.0, L / 3 * 0.92), "tail")
    for g, x in ((1.0, 2.0), (-1.0, 22.0)):                      # legs: thigh feathers, bare shin, a hand of toes on the bark
        kn = P(x + 8.0, -34.0, 12.0 * g)
        ft = P(x - 4.0, -65.0, 5.0 * g - 2.0)
        hose(f, [P(-8.0, -14.0, 11.0 * g), kn], 12.0, 7.0, 4, "bird", around=9)
        string(f, [kn, ft], [6.0, 5.0], 0.95, "leg", step=7.0)
        for a in (-0.5, 0.3, 2.9):
            u = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.6
            string(f, [ft, ft + u * 12.0, ft + u * 17.0 - UP * 7.0], [5.0, 4.4, 2.6], 0.95, "leg", step=6.0)
    for x, up in ((110.0, 1.0), (134.0, -1.0), (-128.0, 1.0)):    # ginkgo leaves on the limb
        b = P(x, -70.0 + (x + 40.0) * 0.02)
        st = b + P(5.0, 26.0 * up)
        string(f, [b, st], [3.6, 3.0], 0.95, "leaf", step=7.0)
        for k in range(7):
            a = math.pi / 2 * up + math.radians(-54.0 + 18.0 * k)
            v = P(math.cos(a), math.sin(a))
            for i in range(2):
                f.plate(st + v * (8.0 + 10.0 * i), NEAR, v, (3.6 + 2.6 * i, 3.0, 9.0), "leaf")
    lit(f, clear=24.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


def cuttlefish_hover():
    """A cuttlefish hanging in open water over a few small fry: a broad flat oval of a body banded like a zebra, one long frilled fin running right round it in ripples, a big head with an eye whose pupil is a W, and a bundle of arms held together like a trunk."""
    f = Figure()
    d = W.unit(P(0.97, -0.14) + NEAR * 0.22)
    o = W.unit(UP * 0.74 + NEAR * 0.67)
    o = W.unit(o - d * float(o @ d))
    w = W.unit(np.cross(o, d))
    c = P(-40.0, 34.0)
    at = lambda a, b, z=0.0: c + d * a + w * b + o * z
    half = lambda a: 41.0 * math.sqrt(max(0.0, 1.0 - ((a + 8.0) / 80.0) ** 2)) ** 0.9 + 2.0 if a < -8.0 else 43.0 - 0.0016 * (a + 8.0) ** 2
    rows = 24
    for i in range(rows):
        a = -84.0 + 148.0 * (i + 0.5) / rows
        wd = half(a)
        hh = wd * 0.50
        n = max(8, int(round(wd * 0.62)))
        for k in range(n):
            b = math.tau * (k + 0.5 * (i % 2)) / n
            if -0.95 < math.cos(b) < -0.30:
                continue                                         # open under the edge, or the far side fills the bands
            if (a + 5.0 * math.sin(3.0 * b) + 300.0) % 25.0 < 7.0 and math.cos(b) > -0.9:
                continue                                         # the bands
            f.plate(at(a, wd * math.sin(b), hh * math.cos(b)), W.unit(w * math.sin(b) / wd + o * math.cos(b) / hh), d, (math.pi * (wd + hh) / n * 0.92, 3.2, 148.0 / rows * 0.94), "cuttle")
    for g in (-1.0, 1.0):                                        # the fin, rippling
        m = 27
        for k in range(m):
            a = -88.0 + 144.0 * (k + 0.5) / m
            b0 = half(a) + 2.0
            rip = math.sin(k * 0.95)
            for i in range(2):
                f.plate(at(a, g * (b0 + 7.0 + 8.4 * i), rip * (2.6 + 4.6 * i)), W.unit(o - d * 0.55 * math.cos(k * 0.95)), W.unit(w * g + o * rip * 0.45), (5.0, 3.0, 8.0), "fin")
    h = at(86.0, 0.0, 0.0)
    shell(f, h, d, w, o, 27.0, 29.0, 22.0, 12, 21, "head", thick=3.0, skip=lambda p: any(float(W.unit(p - h) @ W.unit(w * g * 0.62 + o * 0.78)) > 0.86 for g in (-1.0, 1.0)))
    for g in (-1.0, 1.0):                                        # the eye, with its W
        out = W.unit(w * g * 0.62 + o * 0.78)
        q = W.unit(np.cross(d, out))
        e = h + out * 23.0
        for k in range(15):
            a = math.tau * k / 15
            f.plate(e + (d * math.cos(a) + q * math.sin(a)) * 13.4, W.unit(out + (d * math.cos(a) + q * math.sin(a)) * 0.4), W.unit(-d * math.sin(a) + q * math.cos(a)), (4.0, 4.0, 5.6), "eye")
        z = [(-9.0, 3.4), (-4.6, -3.4), (0.0, 2.4), (4.6, -3.4), (9.0, 3.4)]
        string(f, [e + d * a + q * b for a, b in z], [3.6] * 5, 0.9, "eye", step=4.6)
    for k in range(8):                                           # arms, together, drooping at the tips
        a = math.tau * k / 8 + 0.2
        u = w * math.cos(a) + o * math.sin(a)
        r0 = h + d * 22.0 + u * 13.0
        string(f, [r0, r0 + d * 24.0 - u * 1.0, r0 + d * 44.0 + u * 1.0, r0 + d * 60.0 + u * (5.0 + 3.0 * (k % 2))], [11.0, 10.0, 7.4, 3.4], 0.8, "arm", step=8.0)
    for x, y, a in ((-84.0, -34.0, 0.25), (-44.0, -44.0, 0.05), (0.0, -40.0, -0.10), (44.0, -44.0, 0.15), (-24.0, -70.0, 0.10), (22.0, -72.0, 0.0)):       # small fry under it, all going the other way
        v, p = P(-math.cos(a), math.sin(a)), P(x, y, 12.0)
        q = P(math.sin(a), math.cos(a))
        for i, wd in enumerate((4.6, 8.4, 9.0, 6.0)):
            f.plate(p + v * (10.0 - 6.6 * i), NEAR, v, (wd, 5.0, 6.2), "fry")
        for g in (-1.0, 1.0):
            f.plate(p - v * 18.0 + q * 4.0 * g, NEAR, W.unit(-v + q * g * 0.7), (3.6, 3.0, 8.0), "fry")
    lit(f, clear=20.0, far=140.0)
    return f.finish(38.0, heart=ROOM)


def mudskipper_flag():
    """A mudskipper on the mud: a stout little fish propped on two arms of fins, a blunt frog's head with both eyes on top, a wide mouth, the first back fin thrown up like a sail and a second behind it, its tail in the water it came from."""
    f = Figure()
    foot = -82.0
    way = [P(-126.0, -66.0), P(-96.0, -62.0), P(-52.0, -50.0), P(-6.0, -30.0), P(34.0, -8.0), P(66.0, 6.0)]
    body(f, way, [7.0, 12.0, 18.0, 24.0, 28.0, 24.0], [5.0, 9.0, 14.0, 20.0, 25.0, 24.0], 27, 22, "skipper", thick=3.1)
    h = P(80.0, 9.0)
    d = W.unit(P(0.97, 0.10) + NEAR * 0.22)
    o = W.unit(P(-0.10, 0.99))
    w = W.unit(np.cross(d, o))
    shell(f, h, d, o, w, 30.0, 25.0, 27.0, 14, 25, "head", thick=3.1, skip=lambda p: float((p - h) @ d) > 6.0 and abs(float((p - h) @ o) + 7.0 - 0.0011 * float((p - h) @ w) ** 2) < 2.8)
    for g in (-1.0, 1.0):                                        # eyes up on top, close together
        e = h + o * 28.0 + w * 10.0 * g + d * 1.0
        shell(f, e, o, d, w, 11.0, 10.0, 9.0, 7, 13, "eye", thick=2.8, skip=lambda p: float((p - e) @ (d * 0.6 + w * g * 0.8)) > 7.0)
        f.plate(e + (d * 0.6 + w * g * 0.8) * 8.0, d * 0.6 + w * g * 0.8, o, (4.4, 3.0, 4.4), "eye")
        # arm fins: an upper arm, an elbow, then a fan spread on the mud
        sh, el = P(44.0, -14.0, 22.0 * g), P(36.0, -50.0, 40.0 * g)
        hand = P(54.0, foot + 6.0, 46.0 * g)
        hose(f, [sh, el], 12.0, 9.4, 5, "arm", around=9)
        hose(f, [el, hand], 9.4, 7.4, 4, "arm", around=8)
        for k in range(7):
            a = -0.95 + 0.32 * k
            u = W.unit(RIGHT * math.cos(a) + NEAR * g * math.sin(a + 0.35))
            for i in range(3):
                f.plate(hand + u * (7.0 + 9.4 * i) - UP * 2.0, W.unit(UP + u * 0.1), u, (4.0 + 2.4 * i, 3.2, 8.6), "fan")
        string(f, [P(58.0, -20.0, 10.0 * g), P(66.0, -48.0, 12.0 * g), P(80.0, foot + 6.0, 13.0 * g)], [8.0, 7.0, 6.0], 0.8, "arm", step=8.0)
    ridge = lambda x: float(np.interp(x, [-126, -96, -52, -6, 34, 66], [-59, -50, -32, -6, 20, 30]))
    for k in range(11):                                          # the sail
        x0 = 30.0 - 4.0 * k
        a = math.radians(74.0 + 7.4 * k)
        L = 84.0 - 3.4 * k - 26.0 * (k > 8)
        v = P(math.cos(a), math.sin(a))
        b = P(x0, ridge(x0))
        n = max(4, int(L / 11.0))
        for i in range(n):
            if i == n - 2:
                continue                                         # a dark band under the rim
            f.plate(b + v * (4.0 + L * (i + 0.5) / n) + NEAR * (1.4 if k % 2 else -1.4), NEAR, v, (3.8 + 6.6 * i / n, 3.2, L / n * 0.90), "sail")
    for k in range(9):                                           # the second fin
        x0 = -30.0 - 7.4 * k
        L = 32.0 - 1.4 * k
        v = P(-0.40, 0.92)
        for i in range(3):
            f.plate(P(x0, ridge(x0)) + v * (4.0 + L * (i + 0.5) / 3), NEAR, v, (6.0, 3.2, L / 3 * 0.90), "sail")
    for k in range(7):                                           # tail fan
        a = math.radians(140.0 + 14.0 * k)
        v = P(math.cos(a), math.sin(a))
        for i in range(3):
            f.plate(P(-128.0, -66.0) + v * (5.0 + 9.0 * i), NEAR, v, (4.0 + 2.2 * i, 3.2, 8.2), "tail")
    for k in range(92):                                          # wet mud, with the drag of its tail and its hands
        a = k * 2.39996
        r = 15.4 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r * 1.14, math.sin(a) * r * 0.64
        if x < -84.0 and abs(z) < 60.0:
            continue
        f.plate(P(x, foot - 4.0, z), UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (13.0, 4.0, 15.0), "mud")
    for r in (20.0, 40.0):
        m = int(math.tau * r / 12.0)
        for k in range(m):
            a = math.tau * k / m
            f.plate(P(-124.0, foot - 5.0) + RIGHT * r * math.cos(a) * 0.9 + NEAR * r * math.sin(a), UP, W.unit(-RIGHT * math.sin(a) + NEAR * math.cos(a)), (4.6, 3.0, 9.4), "water")
    lit(f, clear=22.0, far=140.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "ArchaeopteryxLimb": (archaeopteryx_limb, "a branch with fan-shaped leaves, and on it something with a lizard's jaw, open wings with claws on them and a feathered bony tail",
        "One of these was in the stone, with every feather. Each element is its own plant."),
    "CuttlefishHover": (cuttlefish_hover, "small fry going by, and hanging over them a banded oval with a frill all the way round and a W in its eye",
        "Three hearts, and none of them in a hurry. Each element is its own plant."),
    "MudskipperFlag": (mudskipper_flag, "wet mud with a pool at one end, and coming out of the pool a stout fish up on its arms with a sail raised",
        "The water will still be there. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
