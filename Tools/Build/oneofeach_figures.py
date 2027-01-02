#!/usr/bin/env python3
"""Lessons on a wall: graphite or diamond, hummingbird or hawkmoth, toucan or hornbill."""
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
    return RIGHT * x + UP * y + NEAR * z


def stick(f, a, b, part, w=2.6, clear=5.4):
    """A rod from ball to ball, stopping short of both."""
    d = W.unit(b - a)
    L = float(np.linalg.norm(b - a)) - 2.0 * clear
    n = max(1, round(L / 8.0))
    for i in range(n):
        f.plate(a + d * (clear + L * (i + 0.5) / n), W.unit(np.cross(d, NEAR + UP * 0.31)), d, (w, w, L / n * 0.94), part)


def soft_or_hard():
    """Graphite and diamond side by side, both nothing but carbon: the graphite three flat sheets of hexagons lying one over another with only empty air between, the diamond one stiff frame in which every ball holds on to four others."""
    f = Figure()
    lean = math.radians(17.0)

    def tip(p, o, lean=lean):
        """Turned a little and tipped to be looked into."""
        x, y, z = p
        y, z = y * math.cos(lean) - z * math.sin(lean), y * math.sin(lean) + z * math.cos(lean)
        return o + at(x, y, z)

    def ball(c, r=5.0):
        shell(f, c, UP, RIGHT, NEAR, r, r, r, 4, 8, "atom", thick=2.4)
    # sheets
    o = at(-54.0, 0.0)
    B = 21.0
    for s, y in enumerate((37.0, 0.0, -37.0)):
        pts = {}
        for i in range(-3, 4):
            for j in range(-3, 4):
                for sub in (0, 1):
                    x = B * math.sqrt(3.0) * (i + j * 0.5 + 0.5 * sub)
                    z = B * (1.5 * j + 0.5 * sub)
                    if (x / 46.0) ** 2 + (z / 36.0) ** 2 < 1.0:
                        pts[(i, j, sub)] = np.array([x + (B * 0.4 if s % 2 else 0.0), y, z])
        ks = sorted(pts)
        for q, a in enumerate(ks):
            ball(tip(pts[a], o))
            for b in ks[q + 1:]:
                if abs(np.linalg.norm(pts[a] - pts[b]) - B) < 1.0:
                    stick(f, tip(pts[a], o), tip(pts[b], o), "bond", 3.4)
    # a frame
    o = at(56.0, 0.0)
    A = 84.0                                                     # one cube's side
    turn = math.radians(-16.0)
    pts = []
    for i in range(2):
        for j in range(2):
            for k in range(2):
                pts.append((i, j, k))
    pts += [(0.5, 0.5, 0), (0.5, 0.5, 1), (0.5, 0, 0.5), (0.5, 1, 0.5), (0, 0.5, 0.5), (1, 0.5, 0.5)]
    pts += [(0.25, 0.25, 0.25), (0.75, 0.75, 0.25), (0.75, 0.25, 0.75), (0.25, 0.75, 0.75)]
    pts = [A * (np.array(p, float) - 0.5) for p in pts]
    pts = [np.array([p[0] * math.cos(turn) + p[2] * math.sin(turn), p[1], -p[0] * math.sin(turn) + p[2] * math.cos(turn)]) for p in pts]
    D = A * math.sqrt(3.0) / 4.0
    keep = [p for p in pts if sum(abs(np.linalg.norm(p - q) - D) < 1.0 for q in pts) > 0]
    for i, a in enumerate(keep):
        ball(tip(a, o, 0.16), 6.4)
        for b in keep[i + 1:]:
            if abs(np.linalg.norm(a - b) - D) < 1.0:
                stick(f, tip(a, o, 0.16), tip(b, o, 0.16), "bond", 4.6, 6.6)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def beak_or_tongue():
    """A hummingbird and a hummingbird hawkmoth hanging in the air on either side of one flower stem, each drinking: the bird with a needle of a bill, a feathered body, feet tucked up and a forked tail, the moth with a long bent tongue, two feelers, six legs' worth of fur, two pairs of wings and a tail like a shaving brush."""
    f = Figure()
    hose(f, [at(4.0, -112.0), at(-2.0, -60.0), at(3.0, 0.0), at(0.0, 62.0), at(4.0, 104.0)], 3.4, 2.2, 28, "stem", around=6)
    for y, a, big in ((50.0, math.pi - 0.25, 1.0), (-34.0, 0.25, 1.0), (92.0, 0.6, 0.6), (-74.0, math.pi + 0.3, 0.6), (4.0, math.pi - 0.7, 0.6)):
        d = at(math.cos(a), math.sin(a), 0.25)                   # trumpets
        d = W.unit(d)
        e = W.unit(np.cross(d, NEAR))
        g = np.cross(d, e)
        for i in range(6):
            q = (i + 0.5) / 6
            r = (2.6 + 9.0 * q ** 3) * big
            m = max(5, round(TAU * r / 5.6))
            for k in range(m):
                b = TAU * (k + 0.5 * (i % 2)) / m
                u = e * math.cos(b) + g * math.sin(b)
                f.plate(at(1.0, y) + d * (5.0 + 30.0 * q) * big + u * r, W.unit(u - d * 0.5 * q), d, (TAU * r / m * 0.86, 2.6, 5.0 * big), "flower")
    for y, a in ((-94.0, 0.5), (-54.0, 2.5), (24.0, 0.45), (72.0, 2.7)):
        d, e = W.unit(at(math.cos(a), math.sin(a), 0.2)), W.unit(at(-math.sin(a), math.cos(a), 0.0))
        for i in range(6):
            q = (i + 0.5) / 6
            w = 12.0 * math.sin(math.pi * (0.1 + 0.85 * q))
            for g in (-1.0, 1.0):
                f.plate(at(1.0, y) + d * (5.0 + 30.0 * q) + e * g * w * 0.26, W.unit(NEAR + e * g * 0.3), d, (w * 0.46, 2.6, 4.7), "leaf")

    def wing(root, out, back, L, w0, w1, part, n=9):
        """Feather by feather from the shoulder."""
        nrm = W.unit(np.cross(out, back))
        for i in range(n):
            q = (i + 0.5) / n
            w = (w0 + (w1 - w0) * q) * math.sin(math.pi * min(1.0, 0.22 + 0.80 * q)) ** 0.5
            m = max(1, round(w / 7.0))
            for j in range(m):
                f.plate(root + out * L * q + back * w * ((j + 0.5) / m), nrm, out, (w / m * 0.92, 2.8, L / n * 0.93), part)
    # the bird, on the left, looking right
    h = at(-73.0, 58.0)
    s = 1.0
    e0 = h + at(3.0, 2.0)
    shell(f, h, UP, RIGHT, NEAR, 11.0, 12.6, 10.4, 7, 14, "bird", thick=2.6, skip=lambda p: math.hypot(float((p - e0) @ RIGHT), float((p - e0) @ UP)) < 3.8)
    string(f, [h + at(14.0, -0.5), h + at(28.0, -1.6), h + at(41.0, -3.0)], [4.4, 3.2, 2.2], 0.9, "bill", step=6.4)
    body(f, [h + at(-7.0, -8.0), h + at(-13.0, -24.0), h + at(-17.0, -44.0), h + at(-17.0, -60.0)], [9.0, 14.0, 12.0, 5.0], [8.4, 12.6, 11.0, 5.0], 9, 13, "bird", thick=2.8)
    b = h + at(-17.0, -60.0)
    for k in range(-3, 4):                                       # a forked tail
        d = W.unit(at(0.10 * k - 0.05, -1.0, 0.22 * k))
        string(f, [b, b + d * 14.0, b + d * (24.0 + 4.4 * abs(k))], [4.4, 5.4, 3.0], 0.5, "tail", step=7.0)
    for g in (-1.0, 1.0):
        wing(h + at(-14.0, -14.0, 10.0 * g), W.unit(at(-0.62, 0.72, 0.62 * g)), W.unit(at(-0.55, -0.70, 0.10 * g)), 64.0, 15.0, 13.0, "wing", 9)
        string(f, [h + at(-9.0, -46.0, 5.0 * g), h + at(-2.0, -52.0, 6.0 * g)], [2.8, 2.4], 0.9, "foot", step=5.0)
    # the moth, on the right, looking left
    h = at(74.0, -26.0)
    e1 = h + at(-3.4, 1.0)
    shell(f, h, UP, RIGHT, NEAR, 8.4, 9.0, 8.6, 6, 12, "moth", thick=2.6, skip=lambda p: math.hypot(float((p - e1) @ RIGHT), float((p - e1) @ UP)) < 3.6)
    string(f, [h + at(-10.0, -3.0), h + at(-20.0, -9.0), h + at(-31.0, -8.0), h + at(-40.0, -1.0)], [2.4, 2.0, 2.0, 1.8], 1.0, "tongue", step=5.0)
    body(f, [h + at(9.0, -1.0), h + at(24.0, -3.0), h + at(42.0, -9.0), h + at(58.0, -17.0), h + at(66.0, -21.0)], [9.6, 14.6, 12.6, 9.0, 6.0], [9.4, 14.0, 12.0, 8.4, 6.0], 12, 13, "moth", thick=2.8, skip=None)
    b = h + at(67.0, -22.0)
    for k in range(9):                                           # a shaving brush
        a = (k - 4.0) * 0.20
        d = W.unit(at(0.90, -0.42 + a, 0.5 * math.sin(2.4 * k)))
        string(f, [b, b + d * 11.0, b + d * 21.0], [4.0, 4.6, 3.4], 0.6, "brush", step=6.0)
    for g in (-1.0, 1.0):
        string(f, [h + at(-4.0, 8.0, 4.0 * g), h + at(-12.0, 21.0, 9.0 * g), h + at(-16.0, 36.0, 13.0 * g)], [2.2, 2.8, 4.0], 0.9, "feeler", step=5.6)
        wing(h + at(20.0, 8.0, 10.0 * g), W.unit(at(0.10, 0.90, 0.62 * g)), W.unit(at(0.95, -0.12, 0.05 * g)), 58.0, 20.0, 27.0, "wing", 8)
        wing(h + at(34.0, 5.0, 10.0 * g), W.unit(at(0.66, 0.56, 0.66 * g)), W.unit(at(0.62, -0.70, 0.05 * g)), 34.0, 15.0, 20.0, "wing", 5)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def banana_or_helmet():
    """A toucan and a hornbill on one bough, bill to bill: the toucan with one great smooth banded bill and a short square tail, the hornbill bigger, its bill bent down with a second horn curling up off the top of it, lashes over the eye and a long tail."""
    f = Figure()
    hose(f, [at(-116.0, -50.0), at(-60.0, -44.0), at(0.0, -46.0), at(62.0, -52.0), at(118.0, -46.0)], 6.0, 5.0, 29, "bough", around=7)
    for x, a in ((-30.0, 4.0), (36.0, -0.9)):
        d, e = W.unit(at(math.cos(a), math.sin(a), 0.2)), W.unit(at(-math.sin(a), math.cos(a), 0.0))
        for i in range(6):
            q = (i + 0.5) / 6
            w = 16.0 * math.sin(math.pi * (0.1 + 0.85 * q))
            for g in (-1.0, 1.0):
                f.plate(at(x, -48.0) + d * (6.0 + 32.0 * q) + e * g * w * 0.26, W.unit(NEAR + e * g * 0.3), d, (w * 0.46, 2.6, 5.0), "leaf")

    def bird(x, s, K, horn):
        P = lambda a, b, z=0.0: at(x + s * K * a, -42.0 + K * b, z)
        body(f, [P(-16.0, 4.0), P(-9.0, 20.0), P(-2.0, 40.0), P(3.0, 58.0), P(7.0, 70.0)], [9.0 * K, 17.0 * K, 18.0 * K, 14.0 * K, 11.0 * K], [8.0 * K, 15.0 * K, 16.0 * K, 13.0 * K, 10.0 * K], 12, 15, "body", thick=3.0)
        h = P(11.0, 81.0)
        e = h + at(s * 4.0 * K, 3.0 * K)
        shell(f, h, UP, RIGHT, NEAR, 14.0 * K, 15.0 * K, 12.6 * K, 8, 15, "head", thick=2.8, skip=lambda p: math.hypot(float((p - e) @ RIGHT), float((p - e) @ UP)) < 4.4)
        n = 11
        L = 58.0 * K if not horn else 56.0 * K
        for i in range(n):                                       # the bill in slices
            q = (i + 0.5) / n
            drop = (13.0 if not horn else 27.0) * K * q * q
            c = h + at(s * (15.0 * K + L * q), -1.0 * K - drop)
            tall = (22.0 if not horn else 15.0) * K * (1.0 - q ** 2.4) + 3.0
            half = 6.0 * K * (1.0 - 0.8 * q) + 1.0
            if not horn and i in (3, 7):                         # bands
                continue
            m = max(1, round(tall / 6.4))
            for k in range(m):
                for g in (-1.0, 1.0):
                    f.plate(c + UP * tall * ((k + 0.5) / m - 0.5) + NEAR * g * half, W.unit(NEAR * g + RIGHT * s * 0.12), UP, (L / n * 0.92, 2.8, tall / m * 0.93), "bill")
            for y in (0.5, -0.5):
                f.plate(c + UP * (tall * y + 2.0 * (1.0 if y > 0 else -1.0)), UP, RIGHT, (max(3.6, 2.0 * half - 2.0), 2.6, L / n * 0.90), "bill")
        if horn:                                                 # the helmet
            way = [h + at(s * 8.0 * K, 13.0 * K), h + at(s * 24.0 * K, 15.0 * K), h + at(s * 42.0 * K, 19.0 * K), h + at(s * 52.0 * K, 31.0 * K), h + at(s * 47.0 * K, 42.0 * K)]
            hose(f, way, 7.0 * K, 3.0 * K, 11, "helmet", around=8)
            for g in (-1.0, 1.0):
                for j in range(4):
                    d = W.unit(at(s * (0.6 - 0.4 * j), 1.0, 0.5 * g))
                    f.plate(e + NEAR * g * 12.0 * K + d * 8.0, NEAR, d, (1.6, 1.6, 7.0), "lash")
        for g in (-1.0, 1.0):                                    # wing, folded
            for i in range(6):
                b = P(-1.0 - 2.2 * i, 52.0 - 5.6 * i, 15.0 * g)
                string(f, [b, b + at(-s * 6.0 * K, -13.0 * K, 2.0 * g), b + at(-s * 13.0 * K, -27.0 * K, -2.0 * g)], [6.4, 7.0, 3.4], 0.5, "wing", step=6.6)
            for w in (-1.0, 0.0, 1.0):
                string(f, [P(-3.0, 1.0, 6.0 * g + 3.0 * w), P(4.0, 2.0, 6.0 * g + 4.0 * w), P(8.0, -5.0, 6.0 * g + 4.0 * w)], [3.0, 3.0, 2.0], 0.9, "claw", step=5.0)
        T = (46.0 if not horn else 68.0) * K
        for w in (-1.0, 0.0, 1.0):
            b = P(-18.0, 0.0, 5.0 * w)
            for i in range(7):
                q = (i + 0.5) / 7
                if horn and i == 4:
                    continue
                f.plate(b + at(-s * 0.34 * T * q, -T * q, 2.0 * w * q), W.unit(at(-s * 1.0, 0.34)), W.unit(at(-s * 0.34, -1.0)), (5.6, 3.0, T / 7 * 0.93), "tail")
    bird(-78.0, 1.0, 0.86, False)
    bird(84.0, -1.0, 1.0, True)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SoftOrHard": (soft_or_hard, "Graphite beside diamond, atom by atom: three loose sheets of hexagons, and one stiff frame where each ball holds four", "It is the same stuff. All that changed is how they hold hands. Each element is its own plant."),
    "BeakOrTongue": (beak_or_tongue, "A hummingbird and a hawkmoth at one stem of trumpets: a needle bill and a forked tail, a bent tongue, feelers and a brush", "Two strangers who had the same good idea. Each element is its own plant."),
    "BananaOrHelmet": (banana_or_helmet, "A toucan and a hornbill bill to bill on a bough: one great banded bill, and one with a second horn curling up off it", "They live an ocean apart and each thinks the other is showing off. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
