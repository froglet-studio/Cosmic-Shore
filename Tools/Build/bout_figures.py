#!/usr/bin/env python3
"""Contests: two hares boxing, two stags with their antlers locked, and a bat after a moth."""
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


def boxing_hares():
    """Two hares boxing in March: both bolt upright on long hind legs, face to face with their forepaws going, ears laid back like oars, scuts down behind them, and tufts of fur in the air."""
    f = Figure()
    foot = -112.0
    for e in (-1.0, 1.0):                                        # e = the side it stands on; it faces the other way
        def Q(x, y, z=0.0):
            return P(e * x, y, z)
        z0 = 7.0 * e
        body(f, [Q(98.0, -74.0, z0), Q(94.0, -58.0, z0), Q(84.0, -26.0, z0), Q(72.0, 8.0, z0), Q(62.0, 34.0, z0), Q(56.0, 50.0, z0)], [14.0, 26.0, 26.0, 22.0, 16.0, 10.0], [14.0, 25.0, 24.0, 20.0, 15.0, 10.0], 17, 18, "hare", thick=3.2)
        d = W.unit(Q(-0.97, 0.24))
        o = W.unit(Q(0.24, 0.97))
        h = Q(47.0, 65.0, z0)
        e0 = h + d * 4.0 + o * 4.0
        shell(f, h, d, o, NEAR, 21.0, 15.0, 13.0, 10, 15, "head", thick=2.8, skip=lambda p, d=d, o=o, e0=e0: math.hypot(float((p - e0) @ d), float((p - e0) @ o)) < 5.0)
        shell(f, h + d * 19.0 - o * 4.0, d, o, NEAR, 9.0, 7.4, 7.4, 5, 10, "head", thick=2.6)
        for z in (-1.0, 1.0):
            shell(f, e0 + NEAR * 9.4 * z, d, o, NEAR, 3.4, 3.4, 3.0, 3, 6, "eye", thick=2.2)
            root = h - d * 9.0 + o * 12.0 + NEAR * 6.4 * z          # long ears, laid back
            v = W.unit(-d * (0.62 + 0.16 * z) + o * 0.80 + NEAR * 0.20 * z)
            w = W.unit(np.cross(NEAR, v))
            for i in range(7):
                q = (i + 0.5) / 7
                wide = 13.0 * math.sin(math.pi * (0.16 + 0.76 * q))
                for g in (-0.5, 0.5):
                    f.plate(root + v * (2.0 + 56.0 * q) + w * wide * 0.5 * g * 1.04, W.unit(NEAR * z + w * 0.5 * g), v, (wide * 0.48, 3.0, 7.6), "ear")
        # forelegs: one up and over, one jabbing
        a, b = (Q(54.0, 26.0, z0 + 13.0), Q(26.0, 38.0, z0 + 15.0)), (Q(56.0, 22.0, z0 - 13.0), Q(32.0, 4.0, z0 - 15.0))
        string(f, [a[0], a[1], Q(9.0, 62.0 if e > 0 else 50.0, 16.0 + z0)], [9.4, 8.0, 7.0], 0.95, "paw", step=7.0)
        string(f, [b[0], b[1], Q(12.0, 22.0 if e > 0 else 8.0, -12.0 + z0)], [9.4, 8.0, 7.0], 0.95, "paw", step=7.0)
        for z in (-1.0, 1.0):                                    # haunch, shank and long foot
            shell(f, Q(80.0, -64.0, z0 + 25.0 * z), W.unit(Q(-0.5, 0.86)), W.unit(Q(0.86, 0.5)), NEAR, 31.0, 23.0, 11.0, 8, 14, "haunch", thick=3.4)
            string(f, [Q(76.0, -82.0, z0 + 23.0 * z), Q(94.0, -98.0, z0 + 23.0 * z), Q(92.0, foot + 5.0, z0 + 23.0 * z)], [9.4, 7.4, 7.0], 0.95, "leg", step=7.0)
            for i in range(4):
                f.plate(Q(90.0 - 10.4 * i, foot + 3.0, z0 + 23.0 * z), UP, RIGHT, (9.4 - 0.8 * i, 6.0, 9.6), "leg")
        for k in range(8):                                       # the scut
            u = 1.0 - 2.0 * (k + 0.5) / 8
            a = k * 2.39996
            v = W.unit(Q(1.0, 0.1) * u + UP * math.sin(a) * math.sqrt(1 - u * u) + NEAR * math.cos(a) * math.sqrt(1 - u * u))
            f.plate(Q(122.0, -66.0, z0) + v * 7.4, v, W.unit(np.cross(v, NEAR + 0.1 * UP)), (5.4, 4.4, 5.4), "scut")
    for k in range(9):                                           # fur flying
        a = k * 2.39996
        f.plate(P(30.0 * math.cos(a), 92.0 + 22.0 * math.sin(k * 1.9), 18.0 * math.sin(a)), W.unit(RIGHT * math.cos(a) + UP * math.sin(a)), W.unit(RIGHT * math.sin(a) + NEAR), (3.4, 2.8, 8.4), "fur")
    for k in range(54):                                          # turf, longer than wide
        a = k * 2.39996
        dd = 13.6 * math.sqrt(k + 0.5)
        f.plate(P(0.0, foot - 5.0) + RIGHT * math.cos(a) * dd * 1.36 + NEAR * math.sin(a) * dd * 0.62, UP, W.unit(RIGHT * math.cos(k * 0.7) + NEAR * math.sin(k * 0.7)), (16.0, 5.0, 18.0), "turf")
    lit(f, clear=24.0, far=140.0)
    return f.finish(38.0, heart=ROOM)


def locked_stags():
    """Two stags with their antlers locked: heads down nose to nose, necks thick and maned, the branched beams of the one meshed with those of the other in a basket between them, haunches driving and the turf torn up."""
    f = Figure()
    foot = -108.0
    for e in (-1.0, 1.0):
        def Q(x, y, z=0.0):
            return P(e * x, y, z)
        body(f, [Q(154.0, -14.0), Q(146.0, -8.0), Q(124.0, -6.0), Q(98.0, -16.0), Q(76.0, -30.0), Q(58.0, -48.0)], [11.0, 21.0, 24.0, 27.0, 26.0, 17.0], [10.0, 19.0, 21.0, 23.0, 21.0, 14.0], 18, 18, "stag", thick=3.4)
        d = W.unit(Q(-0.62, -0.78))
        o = W.unit(Q(-0.78, 0.62))
        h = Q(48.0, -62.0)
        e0 = h - d * 1.0 + o * 4.0
        shell(f, h, d, o, NEAR, 23.0, 12.0, 11.0, 11, 13, "head", thick=2.8, skip=lambda p, d=d, o=o, e0=e0: math.hypot(float((p - e0) @ d), float((p - e0) @ o)) < 3.8)
        for z in (-1.0, 1.0):
            v = W.unit(-d * 0.75 + NEAR * 0.9 * z - o * 0.2)
            for i in range(3):
                f.plate(h - d * 16.0 + NEAR * 9.0 * z + v * (3.0 + 6.0 * i), W.unit(np.cross(v, UP)), v, (5.0 + 3.0 * math.sin(math.pi * (i + 0.5) / 3), 3.0, 5.6), "ear")
            r0 = h - d * 14.0 + o * 9.0 + NEAR * 5.0 * z           # a beam: forward and up in a bow, four tines off it
            beam = [r0, Q(42.0, -22.0, 22.0 * z), Q(34.0, 6.0, 38.0 * z), Q(20.0, 36.0, 42.0 * z + 5.0 * e), Q(-2.0, 60.0, 34.0 * z + 5.0 * e)]
            string(f, beam, [7.4, 6.8, 6.0, 5.0, 3.6], 0.95, "antler", step=8.0)
            for at_, to in ((0.35, Q(16.0, -36.0, 13.0 * z)), (1.2, Q(6.0, -8.0, 27.0 * z)), (2.2, Q(-6.0, 20.0, 30.0 * z)), (3.0, Q(36.0, 62.0, 46.0 * z))):
                j = int(at_)
                p0 = beam[j] + (beam[j + 1] - beam[j]) * (at_ - j)
                string(f, [p0, p0 * 0.5 + to * 0.5 - UP * 3.0, to], [5.0, 4.4, 3.0], 0.95, "antler", step=7.0)
        for x, z, k1, k2 in ((92.0, 14.0, 84.0, 104.0), (84.0, -14.0, 70.0, 92.0), (146.0, 13.0, 160.0, 166.0), (138.0, -13.0, 150.0, 158.0)):
            hose(f, [Q(x, -20.0, z), Q((x + k1) / 2, -44.0, z * 1.1)], 13.0 if x > 120 else 11.0, 7.0, 5, "leg", around=8)
            string(f, [Q((x + k1) / 2, -44.0, z * 1.1), Q(k1, -68.0, z * 1.1), Q(k2, foot + 4.0, z * 1.1)], [8.4, 6.4, 5.4], 0.95, "leg", step=8.0)
            f.plate(Q(k2 - 3.0, foot + 2.0, z * 1.1), UP, RIGHT, (6.4, 6.0, 10.0), "leg")
        for k in range(20):                                      # the mane of the neck, hanging
            q = (k % 10 + 0.5) / 10
            z = 1.0 if k < 10 else -1.0
            f.plate(Q(98.0 - 40.0 * q, -44.0 - 20.0 * q, (15.0 - 5.0 * q) * z), W.unit(NEAR * z - UP * 0.4), W.unit(Q(0.3, -1.0)), (4.4, 3.4, 14.0), "mane")
        f.plate(Q(162.0, -20.0), W.unit(Q(1.0, 0.2)), UP, (8.0, 4.0, 15.0), "stag")
    for k in range(58):                                          # torn turf
        a = k * 2.39996
        dd = 13.8 * math.sqrt(k + 0.5)
        f.plate(P(0.0, foot - 5.0 + 2.6 * math.sin(k * 1.9)) + RIGHT * math.cos(a) * dd * 1.62 + NEAR * math.sin(a) * dd * 0.56, W.unit(UP + P(0.22 * math.sin(k), 0.0, 0.2 * math.cos(k * 1.4))), W.unit(RIGHT * math.cos(k * 0.7) + NEAR * math.sin(k * 0.7)), (15.0, 5.0, 19.0), "turf")
    lit(f, clear=24.0, far=170.0)
    return f.finish(38.0, heart=ROOM)


def bat_moth():
    """A bat about to take a moth out of the air: the bat from in front, wings wide on their long finger bones with the skin in panels between, great ears, an open mouth, feet trailing; and below it a fat feather-horned moth spread and dropping."""
    f = Figure()
    b = P(20.0, 62.0)
    fw = W.unit(P(-0.30, -0.30) + NEAR * 0.90)
    x = W.unit(np.cross(UP, fw))
    x = x if x @ RIGHT > 0 else -x
    y = W.unit(np.cross(fw, x))
    y = y if y @ UP > 0 else -y

    def B(u, v, w=0.0):
        return b + x * u + y * v + fw * w
    shell(f, B(0.0, -8.0, -7.0), y, x, fw, 27.0, 17.0, 16.0, 11, 14, "bat", thick=3.0)
    h = B(0.0, 23.0, 6.0)
    mo = h + fw * 13.0 - y * 5.0

    def face(p):
        if math.hypot(float((p - mo) @ x) / 1.25, float((p - mo) @ y)) < 5.4 and float((p - h) @ fw) > 0.0:
            return True
        return any(math.hypot(float((p - h) @ x) - 8.6 * g, float((p - h) @ y) - 6.0) < 3.0 and float((p - h) @ fw) > 0.0 for g in (-1.0, 1.0))
    shell(f, h, y, x, fw, 15.0, 16.0, 15.0, 9, 15, "head", thick=2.8, skip=face)
    for g in (-1.0, 1.0):
        for i in range(4):                                       # ears
            q = (i + 0.5) / 4
            v = W.unit(y + x * 0.42 * g)
            w = W.unit(np.cross(fw, v))
            wide = 17.0 * math.sin(math.pi * (0.26 + 0.62 * q))
            for s in (-0.5, 0.5):
                f.plate(h + v * (14.0 + 28.0 * q) + w * wide * s * 0.52, W.unit(fw + w * 0.7 * s), v, (wide * 0.48, 3.0, 6.6), "ear")
        sh, el, wr = B(14.0 * g, 12.0), B(44.0 * g, -8.0, -5.0), B(66.0 * g, 36.0, 2.0)
        string(f, [sh, el, wr], [8.0, 7.0, 6.0], 0.95, "arm", step=8.0)
        string(f, [wr, wr + y * 9.0 - x * 5.0 * g], [4.4, 3.4], 0.95, "arm", step=5.0)
        tips = [B(142.0 * g, 24.0, -3.0), B(118.0 * g, -34.0, -8.0), B(76.0 * g, -58.0, -10.0), B(30.0 * g, -52.0, -9.0)]
        roots = [wr, wr, wr, el]
        rays = []
        for k, (r0, tp) in enumerate(zip(roots, tips)):          # finger bones
            mid = (r0 + tp) * 0.5 + (y * 9.0 + x * 5.0 * g if k < 2 else x * 6.0 * g if k == 2 else x * 0.0)
            string(f, [r0, mid, tp], [4.4, 3.8, 3.0], 0.95, "finger", step=9.0)
            rays.append((r0, mid, tp))
        rays.append((B(14.0 * g, 2.0, -4.0), B(12.0 * g, -14.0, -6.0), B(10.0 * g, -34.0, -8.0)))
        for k in range(4):                                       # the skin, in panels, scalloped at the edge
            for i in range(6):
                q = 0.22 + 0.13 * i

                def on(r, q):
                    return r[0] + (r[1] - r[0]) * 2 * q if q < 0.5 else r[1] + (r[2] - r[1]) * (2 * q - 1.0)
                p0, p1 = on(rays[k], q), on(rays[k + 1], q)
                u = p1 - p0
                L = float(np.linalg.norm(u))
                if L < 11.0:
                    continue
                m = max(1, int((L - 5.0) / 13.0 + 0.5))
                along = W.unit((on(rays[k], min(1.0, q + 0.1)) + on(rays[k + 1], min(1.0, q + 0.1))) - (p0 + p1))
                step = float(np.linalg.norm(on(rays[k], q + 0.065) + on(rays[k + 1], q + 0.065) - on(rays[k], q - 0.065) - on(rays[k + 1], q - 0.065))) / 2
                for s in range(m):
                    t = (2.5 + (L - 5.0) * (s + 0.5) / m) / L
                    sag = math.sin(math.pi * t)
                    f.plate(p0 + u * t - fw * 7.0 * sag, W.unit(np.cross(u, along)), along, ((L - 5.0) / m * 0.90, 2.8, step * 0.88), "skin")
        string(f, [B(8.0 * g, -32.0, -8.0), B(12.0 * g, -48.0, -14.0), B(10.0 * g, -60.0, -10.0)], [5.0, 4.0, 3.4], 0.95, "foot", step=6.0)
    m0 = P(-40.0, -80.0, 24.0)                                     # the moth
    mf = W.unit(P(-0.60, 0.66) + NEAR * 0.20)
    ms = W.unit(np.cross(mf, NEAR))
    ms = ms if ms @ RIGHT > 0 else -ms
    mu = W.unit(np.cross(ms, mf))
    mu = mu if mu @ NEAR > 0 else -mu
    shell(f, m0, mf, mu, ms, 25.0, 9.0, 9.4, 11, 11, "moth", thick=2.8)
    shell(f, m0 + mf * 27.0, mf, mu, ms, 7.0, 6.4, 7.0, 4, 9, "moth", thick=2.4)
    for g in (-1.0, 1.0):
        v = W.unit(mf * 0.75 + ms * 0.80 * g + mu * 0.35)
        w = W.unit(np.cross(v, mu))
        for i in range(6):                                       # feathered horns
            p = m0 + mf * 31.0 + ms * 3.0 * g + v * (4.0 + 5.4 * i)
            f.plate(p, mu, v, (2.8, 2.8, 4.8), "horn")
            L = 9.0 * math.sin(math.pi * (0.25 + 0.62 * (i + 0.5) / 6))
            for s in (-1.0, 1.0):
                f.plate(p + w * s * (2.4 + L * 0.5), mu, W.unit(w * s + v * 0.5), (2.6, 2.4, L), "horn")
        for front, root, L, W0 in ((True, 13.0, 66.0, 40.0), (False, -6.0, 46.0, 36.0)):       # wings, half shut
            v = W.unit(ms * g * 0.88 + mu * 0.34 + mf * (0.20 if front else -0.72))
            w = W.unit(-mf - v * float(-mf @ v))
            nn = W.unit(np.cross(v, w))
            for i in range(5):
                q = (i + 0.5) / 5
                wide = W0 * (0.34 + 0.66 * q)
                n = max(1, int(wide / 11.0 + 0.5))
                for s in range(n):
                    if front and i == 3 and n > 2 and s == n // 2:
                        continue                                 # the eye spot
                    f.plate(m0 + mf * root + ms * 8.0 * g + v * (3.0 + L * q) + w * wide * ((s + 0.5) / n - 0.35), nn, v, (wide / n * 0.90, 3.0, L / 5 * 0.90), "mothwing")
    for k in range(9):                                           # dust off its wings, all the way it fell
        q = (k + 0.5) / 9
        c = P(-52.0, 44.0) * (1.0 - q) + P(-46.0, -44.0, 16.0) * q
        f.plate(c + P(7.0 * math.sin(k * 2.4), 0.0, 7.0 * math.cos(k * 2.4)), W.unit(NEAR + RIGHT * math.sin(k)), W.unit(UP + RIGHT * 0.5 * math.cos(k * 1.7)), (3.4, 2.6, 4.8), "dust")
    lit(f, far=130.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "BoxingHares": (boxing_hares, "spring turf, and two long-eared fighters up on their hind legs, face to face, with their forepaws going and fur in the air",
        "She has said no. Each element is its own plant."),
    "LockedStags": (locked_stags, "torn turf, and two heavy necks heads down, with a basket of branches between them that neither can get out of",
        "Nobody ever wins twice. Each element is its own plant."),
    "BatMoth": (bat_moth, "wide skin wings on long finger bones and a pair of great ears, and just under them something fat and feather-horned that has stopped flying on purpose",
        "It heard that. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
