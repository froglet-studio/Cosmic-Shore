#!/usr/bin/env python3
"""Things nobody can see, drawn: a chaotic path, the lines round a magnet, a gravity well and a pulsar (FigureFlora).

    python3 Tools/Build/unseen_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from orbit_figures import globe
from wild_figures import ROOM, UP
import world as W

np = W.np


def butterfly_path():
    """The Lorenz butterfly: one unbroken path that loops round one eye a few times, crosses over, loops round the other, and never once goes the same way, so its turns pile into two broad tilted discs like a pair of spread wings. The crystal sits where the two meet."""
    f = Figure()
    A = W.unit(RIGHT * 0.97 + NEAR * 0.24)
    C = W.unit(np.cross(A, UP))
    if float(C @ NEAR) < 0:
        C = -C
    q = np.array([-7.4, -7.9, 24.0])
    dt, path = 0.002, []
    for i in range(16000):
        def go(v):
            return np.array([10 * (v[1] - v[0]), v[0] * (28 - v[2]) - v[1], v[0] * v[1] - 8 / 3 * v[2]])
        k1 = go(q)
        k2 = go(q + k1 * dt / 2)
        k3 = go(q + k2 * dt / 2)
        k4 = go(q + k3 * dt)
        q = q + (k1 + 2 * k2 + 2 * k3 + k4) * dt / 6
        if i > 600:
            # looked at so that both discs face the viewer: x and y together across, z up
            x = (q[0] + q[1]) / 2 ** 0.5
            y = (q[1] - q[0]) / 2 ** 0.5
            path.append(A * x * 3.15 + UP * (q[2] - 25.0) * 3.5 + C * y * 3.6)
    step, last, pts = 9.2, path[0], [path[0]]
    for p in path[1:]:
        if float(np.linalg.norm(p - last)) >= step:
            pts.append(p)
            last = p
    for i, (p, r) in enumerate(zip(pts, pts[1:])):
        d = W.unit(r - p)
        s = W.unit(C - d * float(C @ d))
        f.plate((p + r) / 2, s, d, (3.6, 3.0, float(np.linalg.norm(r - p)) * 0.94), "path", root=i == 0)
    return f.finish(13.0, heart=ROOM)


def magnet_lines():
    """The lines round a magnet: a short stout bar standing upright with a hole through it for the crystal, and from its top the field springing out in loops, small ones close in and great ones outside, over and down and back in at the foot, on six sides."""
    f = Figure()
    axis = W.unit(UP * 0.97 + RIGHT * 0.22)
    s1 = W.unit(np.cross(axis, NEAR))
    s2 = np.cross(axis, s1)
    n = 6
    for i in range(11):          # the bar, as a square tube, its two halves of different block
        z = (i - 5) * 8.6
        for k in range(8):
            a = (k + 0.5) * TAU / 8
            s = s1 * math.cos(a) + s2 * math.sin(a)
            wide = 11.0 if i < 5 else 8.6
            f.plate(axis * z + s * 14.0, s, axis, (wide * 0.95, 4.4, 8.1), "bar", root=(i == 5 and k == 0))
    for j, (m, over) in enumerate(((36.0, 15.0), (62.0, 34.0), (92.0, 58.0))):
        for k in range(n):
            a = k * TAU / n
            s = s1 * math.cos(a) + s2 * math.sin(a)
            # out of the top face, up and over, down outside the bar, and in at the foot
            pts = [s * (12.0 + m * math.sin(v) ** 1.6) + axis * (50.0 * math.cos(v) + over * math.sin(2 * v)) for v in np.linspace(0.0, math.pi, 500)]
            out = [pts[0]]
            for p in pts[1:]:
                if float(np.linalg.norm(p - out[-1])) >= 9.4:
                    out.append(p)
            side = np.cross(axis, s)
            for p, q in zip(out, out[1:]):
                d = W.unit(q - p)
                f.plate((p + q) / 2, W.unit(np.cross(d, side)), d, (3.6 + 0.7 * j, 3.2, float(np.linalg.norm(q - p)) * 0.94), "line")
    return f.finish(13.0, heart=ROOM)


def gravity_well():
    """A gravity well: a square net stretched flat, sagging in the middle into a deep funnel under the weight of a round heavy world that sits in it with the crystal inside, and one small moon rolling round the slope."""
    f = Figure()
    X = W.unit(RIGHT * 0.94 + NEAR * 0.34)
    Z = W.unit(np.cross(X, UP))
    if float(Z @ NEAR) < 0:
        Z = -Z
    tip = W.unit(UP * 0.88 + Z * 0.47)          # the sheet leans towards the viewer
    Z = W.unit(Z - tip * float(Z @ tip))
    half, lines = 90.0, 11

    def at(x, z):
        r = math.hypot(x, z)
        return X * x + Z * z + tip * (54.0 - 86.0 / (1.0 + (r / 32.0) ** 2) ** 0.9)
    globe(f, tip * 0.0, 22.0, "world", up=tip, root=True)
    step = 2 * half / (lines - 1)
    for i in range(lines):
        for k in range(lines):
            x, z = i * step - half, k * step - half
            p = at(x, z)
            if float(np.linalg.norm(p)) < 27.0 or math.hypot(x, z) < 12.0:          # under the ball
                continue
            dx, dz = W.unit(at(x + 0.5, z) - at(x - 0.5, z)), W.unit(at(x, z + 0.5) - at(x, z - 0.5))
            f.plate(p, W.unit(np.cross(dz, dx)), dx, (5.0, 3.0, 5.0), "tie")
            for way in (0, 1):          # the cord on to the next tie, in as many pieces as the slope needs
                if (i if way == 0 else k) == lines - 1:
                    continue
                fine = [at(x + step * v, z) if way == 0 else at(x, z + step * v) for v in np.linspace(0, 1, 60)]
                run = [0.0]
                for a, b in zip(fine, fine[1:]):
                    run.append(run[-1] + float(np.linalg.norm(b - a)))
                n = max(1, round((run[-1] - 6.0) / 11.0))
                for q in range(n):
                    e0, e1 = (3.0 + (run[-1] - 6.0) * w / n for w in (q, q + 1))
                    a, b = (fine[min(range(60), key=lambda g: abs(run[g] - e))] for e in (e0, e1))
                    d = W.unit(b - a)
                    if float(np.linalg.norm((a + b) / 2)) < 27.0 or float((a + b) / 2 @ tip) < -18.0:
                        continue
                    f.plate((a + b) / 2, W.unit(tip - d * float(tip @ d)), d, (3.8, 2.8, float(np.linalg.norm(b - a)) * 0.95), "net")
    spot = at(45.0, 27.0) + tip * 17.0
    globe(f, spot, 10.0, "moon", up=tip)
    return f.finish(13.0, heart=ROOM)


def lighthouse_star():
    """A pulsar: a small tight ball of a star with a long narrow beam of light widening out of either end of it, and two thin hoops of field standing round its waist."""
    f = Figure()
    axis = W.unit(UP * 0.80 + RIGHT * 0.56 + NEAR * 0.20)
    s1 = W.unit(np.cross(axis, NEAR))
    s2 = np.cross(axis, s1)
    globe(f, axis * 0.0, 23.0, "star", up=axis, root=True)
    for end in (-1, 1):
        z, row = 31.0, 0
        while z < 128.0:
            r = 5.0 + (z - 31.0) * 0.20
            n = max(4, round(TAU * r / 9.0))
            for k in range(n):
                a = (k + 0.5 * (row % 2)) * TAU / n
                s = s1 * math.cos(a) + s2 * math.sin(a)
                f.plate(axis * end * z + s * r, W.unit(s - axis * end * 0.2), W.unit(axis * end + s * 0.2), (TAU * r / n * 0.80, 2.8, 8.4), "beam")
            z += 9.4
            row += 1
    for k in range(6):
        a = k * TAU / 6
        s = s1 * math.cos(a) + s2 * math.sin(a)
        side = np.cross(axis, s)
        fine = [s * (12.0 + 58.0 * math.sin(v) ** 1.5) + axis * (24.0 * math.cos(v) + 20.0 * math.sin(2 * v)) for v in np.linspace(0.0, math.pi, 400)]
        pts = [fine[0]]
        for p in fine[1:]:
            if float(np.linalg.norm(p - pts[-1])) >= 9.4:
                pts.append(p)
        for p, q in zip(pts, pts[1:]):
            d = W.unit(q - p)
            f.plate((p + q) / 2, W.unit(np.cross(d, side)), d, (3.2, 2.8, float(np.linalg.norm(q - p)) * 0.90), "field")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "ButterflyPath": (butterfly_path, "one unbroken path that loops round one eye, crosses over and loops round the other, piling up into two tilted discs like spread wings",
        "It has never been here before and it never will be again. Each element is its own plant."),
    "MagnetLines": (magnet_lines, "a stout upright bar with looping lines springing out of its top, over and down on every side, and back in at its foot",
        "They were always there. Now you can see them. Each element is its own plant."),
    "GravityWell": (gravity_well, "a square net stretched flat and sagging into a deep funnel round a heavy ball, with a small moon rolling round the slope",
        "Everything leans towards it, a little. So do you. Each element is its own plant."),
    "LighthouseStar": (lighthouse_star, "a small tight ball of a star with a beam widening out of either end and hoops of field round its waist",
        "It has kept perfect time since before there was anybody to be late. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
