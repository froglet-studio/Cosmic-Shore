#!/usr/bin/env python3
"""Regalia: a pangolin with its pup aboard, a ring-tailed lemur in the sun, and a scorpion carrying its young."""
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


def pangolin_pup():
    """A pangolin with its pup riding: a low long-nosed animal in overlapping pointed scales like a pine cone, back arched, a very heavy long tail, and on the root of the tail a small copy of itself holding on."""
    f = Figure()
    foot = -146.0

    def pangolin(spine, wide):
        """spine: (point, half thickness) from the snout's end of the neck to the tail's tip"""
        pts = [np.asarray(p, float) for p, _ in spine]
        rad = [r for _, r in spine]
        seg = [float(np.linalg.norm(b - a)) for a, b in zip(pts, pts[1:])]
        total = sum(seg)
        step = 11.4 * wide
        rows = int(total / step)
        for i in range(rows):
            u = (i + 0.5) / rows * total
            k = 0
            while k < len(seg) - 1 and u > seg[k]:
                u -= seg[k]
                k += 1
            e = min(1.0, u / seg[k])
            c = pts[k] * (1 - e) + pts[k + 1] * e
            r = rad[k] * (1 - e) + rad[k + 1] * e
            v = W.unit(pts[k + 1] - pts[k])                        # toward the tail: scales point that way
            o = W.unit(np.cross(v, NEAR))
            if o @ UP < 0 and v @ RIGHT < 0:
                o = -o
            elif v @ RIGHT >= 0 and o @ UP < 0:
                o = -o
            n = max(6, int(round(math.tau * r / (13.6 * wide))))
            for j in range(n):
                a = math.tau * (j + 0.5 * (i % 2)) / n
                w = o * math.cos(a) + NEAR * math.sin(a)
                al = W.unit(v + w * 0.46)                          # each lifts at its tip
                f.plate(c + w * (r + 1.5) + v * 2.0, W.unit(w - al * float(w @ al)), al, (min(11.4 * wide, math.tau * r / n * 0.90), 3.0 * wide ** 0.5, 16.0 * wide), "scale")
    big = [(P(112.0, -92.0), 12.0), (P(96.0, -88.0), 18.0), (P(68.0, -82.0), 26.0), (P(34.0, -80.0), 31.0), (P(0.0, -84.0), 28.0), (P(-28.0, -92.0), 22.0), (P(-62.0, -106.0), 18.0), (P(-100.0, -118.0), 14.0), (P(-140.0, -116.0), 7.0)]
    pangolin(big, 1.0)
    d = W.unit(P(0.90, -0.42))
    o = W.unit(P(0.42, 0.90))
    h = P(126.0, -100.0)
    shell(f, h, d, o, NEAR, 20.0, 11.0, 10.5, 11, 13, "head", thick=2.6, skip=lambda p: math.hypot(float((p - h) @ d) + 2.0, float((p - h) @ o) - 2.0) < 3.2)
    string(f, [h + d * 18.0, h + d * 32.0], [9.0, 6.0], 0.95, "head", step=7.0)
    string(f, [h + d * 34.0, h + d * 48.0 - UP * 2.0, h + d * 58.0 + UP * 5.0], [2.8, 2.4, 2.0], 0.95, "tongue", step=8.0)
    for g in (-1.0, 1.0):
        for x, w in ((82.0, 11.0), (2.0, 14.0)):
            hose(f, [P(x, -100.0, 18.0 * g), P(x + 5.0, -122.0, 21.0 * g), P(x + 2.0, foot + 6.0, 20.0 * g)], w, w * 0.8, 6, "leg", around=9)
            for k in range(3):
                q = P(x + 8.0, foot + 7.0, (15.0 + 6.0 * k) * g)
                string(f, [q, q + P(12.0, 1.0), q + P(20.0, -5.0)], [5.4, 4.6, 3.0], 0.95, "claw", step=6.0)
    # the pup, small and whole, along the root of the tail
    pup = [(P(-18.0, -46.0), 7.0), (P(-32.0, -40.0), 13.0), (P(-58.0, -46.0), 17.0), (P(-82.0, -66.0), 13.0), (P(-102.0, -86.0), 8.0), (P(-122.0, -92.0), 4.0)]
    pangolin(pup, 0.62)
    hd = W.unit(P(0.95, -0.30))
    hp = P(-8.0, -49.0)
    shell(f, hp, hd, W.unit(np.cross(NEAR, hd)), NEAR, 13.0, 8.0, 7.6, 8, 10, "head", thick=2.4)
    string(f, [hp + hd * 11.0, hp + hd * 21.0], [6.0, 4.0], 0.95, "head", step=6.0)
    for g in (-1.0, 1.0):
        for x in (-36.0, -68.0):
            string(f, [P(x, -58.0 + 0.5 * (x + 36.0), 12.0 * g), P(x + 2.0, -74.0 + 0.5 * (x + 36.0), 22.0 * g), P(x + 6.0, -88.0 + 0.5 * (x + 36.0), 23.0 * g)], [5.4, 4.6, 3.4], 0.95, "claw", step=6.0)
    for k in range(84):                                          # leaf litter
        a = k * 2.39996
        r = 15.0 * math.sqrt(k + 0.5)
        f.plate(P(-14.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.24 + NEAR * math.sin(a) * r * 0.58, W.unit(UP + RIGHT * 0.2 * math.sin(k * 1.7)), W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.4, 17.0), "ground")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def lemur_sun():
    """A ring-tailed lemur sunning itself: sat upright with its knees apart, arms held out and resting on them, pale belly to the light, a fox's face with dark rings round the eyes, and a very long tail standing up in a hook behind, ringed from end to end."""
    f = Figure()
    foot = -140.0
    dx = -58.0                                                   # it sits left of the crystal's room, the tail goes up on the right
    body(f, [P(dx, -120.0, -4.0), P(dx, -100.0, -4.0), P(dx, -66.0, -6.0), P(dx, -30.0, -6.0), P(dx, -2.0, -4.0), P(dx, 12.0, -2.0)], [18.0, 27.0, 27.0, 24.0, 17.0, 11.0], [16.0, 24.0, 23.0, 20.0, 15.0, 11.0], 21, 24, "lemur", thick=3.0)
    h = P(dx, 34.0, 6.0)
    d = W.unit(NEAR + RIGHT * 0.28 - UP * 0.10)
    o = W.unit(UP - d * float(UP @ d))
    s = W.unit(np.cross(d, o))

    def face(p):
        u, v = float((p - h) @ s), float((p - h) @ o)
        return any(3.6 < math.hypot(u - 9.4 * g, v - 2.0) < 9.0 for g in (-1.0, 1.0))
    shell(f, h, d, o, s, 20.0, 21.0, 24.0, 14, 27, "head", thick=2.6, skip=face)
    shell(f, h + d * 22.0 - o * 7.0, d, o, s, 20.0, 8.4, 9.0, 9, 12, "head", thick=2.6)
    f.plate(h + d * 42.0 - o * 5.0, d, o, (6.0, 3.4, 5.0), "head")
    for g in (-1.0, 1.0):
        e = h + o * 16.0 + s * 17.0 * g - d * 2.0
        for i in range(4):                                       # tufted ears
            q = (i + 0.5) / 4
            v = W.unit(o + s * 0.62 * g)
            w = W.unit(np.cross(d, v))
            f.plate(e + v * 21.0 * q, d, v, (16.0 * math.sin(math.pi * (0.30 + 0.62 * q)), 3.6, 5.4), "ear")
        knee = P(dx + 47.0 * g, -84.0, 24.0)
        hose(f, [P(dx + 17.0 * g, -110.0, 6.0), knee], 15.0, 10.0, 6, "leg", around=9)
        hose(f, [knee, P(dx + 42.0 * g, -112.0, 30.0), P(dx + 36.0 * g, foot + 5.0, 34.0)], 10.0, 6.4, 7, "leg", around=8)
        shell(f, P(dx + 38.0 * g, foot + 5.0, 42.0), NEAR, UP, RIGHT, 15.0, 5.0, 7.4, 6, 10, "leg", thick=2.6)
        hand = P(dx + 60.0 * g, -66.0, 36.0)
        hose(f, [P(dx + 16.0 * g, -8.0, 0.0), P(dx + 46.0 * g, -30.0, 10.0), hand], 9.4, 6.0, 9, "arm", around=8)
        for k in range(4):
            v = W.unit(P(0.55 * g + 0.28 * (k - 1.5), -0.35) + NEAR * 0.8)
            string(f, [hand, hand + v * 16.0], [3.8, 2.8], 0.95, "arm", step=6.0)
    tail = [P(dx + 14.0, -122.0, -22.0), P(-8.0, -126.0, -30.0), P(44.0, -112.0, -26.0), P(80.0, -66.0, -16.0), P(86.0, 0.0, -10.0), P(78.0, 64.0, -8.0), P(94.0, 116.0, -6.0), P(134.0, 126.0, -4.0), P(150.0, 96.0, -4.0)]
    seg = [float(np.linalg.norm(b - a)) for a, b in zip(tail, tail[1:])]
    T = sum(seg)
    n = 52
    for i in range(n):                                           # ringed: three rows lit and wide, two rows thin
        u = (i + 0.5) / n * T
        k = 0
        while k < len(seg) - 1 and u > seg[k]:
            u -= seg[k]
            k += 1
        e = u / seg[k]
        a_ = tail[k - 1] if k else tail[k]
        b_ = tail[k + 2] if k + 2 < len(tail) else tail[k + 1]
        p0, p1 = tail[k], tail[k + 1]
        m0, m1 = (p1 - a_) * 0.5, (b_ - p0) * 0.5
        e2, e3 = e * e, e ** 3
        p = p0 * (2 * e3 - 3 * e2 + 1) + m0 * (e3 - 2 * e2 + e) + p1 * (3 * e2 - 2 * e3) + m1 * (e3 - e2)
        v = W.unit(p0 * (6 * e2 - 6 * e) + m0 * (3 * e2 - 4 * e + 1) + p1 * (6 * e - 6 * e2) + m1 * (3 * e2 - 2 * e))
        x = W.unit(np.cross(v, NEAR))
        thin = i % 4 == 3
        R = 5.0 if thin else 14.0
        m = 4 if thin else 10
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            w = x * math.cos(a) + NEAR * math.sin(a)
            f.plate(p + w * R, w, v, (math.tau * R / m * 0.90, 3.0, T / n * 0.88), "tail")
    for k in range(70):                                          # warm ground
        a = k * 2.39996
        r = 14.8 * math.sqrt(k + 0.5)
        f.plate(P(8.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.16 + NEAR * math.sin(a) * r * 0.70, UP, W.unit(RIGHT * math.cos(k * 0.8) + NEAR * math.sin(k * 0.8)), (15.0, 4.6, 18.0), "ground")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def scorpion_brood():
    """A scorpion carrying its young: a flat ringed body low on eight splayed legs, two great pincers held out in front and open, a tail of round beads arched right over its back to a hooked sting, and a crowd of small ones packed along its back."""
    f = Figure()
    foot = -124.0
    d = W.unit(RIGHT * 0.94 + NEAR * 0.34)
    s = W.unit(np.cross(UP, d))
    if s @ NEAR < 0:
        s = -s
    c = P(-16.0, -88.0)
    for i in range(9):                                           # body, plate by plate
        q = i / 8
        x = 58.0 - 116.0 * q
        w = 30.0 * math.sin(math.pi * (0.22 + 0.62 * q)) + 4.0
        t_ = 13.0
        n = 15
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            nn = W.unit(s * math.cos(a) / w + UP * math.sin(a) / t_)
            f.plate(c + d * x + s * math.cos(a) * w + UP * (math.sin(a) * t_ + 3.0 * math.sin(math.pi * q)), nn, d, (math.pi * (w + t_) / n * 0.92, 3.6, 12.6), "scorpion")
    for g in (-1.0, 1.0):
        f.plate(c + d * 58.0 + s * 5.0 * g + UP * 13.0, UP, d, (4.6, 5.0, 4.6), "eye")
        arm = [c + d * 58.0 + s * 18.0 * g, c + d * 80.0 + s * 44.0 * g + UP * 5.0, c + d * 108.0 + s * 46.0 * g + UP * 16.0]
        hose(f, arm, 7.4, 7.4, 9, "arm", around=8)
        v = W.unit(d - s * 0.16 * g + UP * 0.16)
        w = W.unit(s * g - v * float(s @ v) * g)
        palm = arm[2] + v * 17.0
        shell(f, palm, v, w, W.unit(np.cross(v, w)), 22.0, 16.0, 12.0, 9, 15, "claw", thick=3.0)
        for side in (-1.0, 1.0):                                 # two fingers, open
            r0 = palm + v * 17.0 + w * 7.0 * side
            string(f, [r0, r0 + v * 17.0 + w * 13.0 * side, r0 + v * 37.0 + w * 8.0 * side, r0 + v * 48.0 - w * 1.0 * side], [10.0, 8.4, 6.4, 3.4], 0.95, "claw", step=7.0)
        for k in range(4):                                       # legs
            r0 = c + d * (40.0 - 24.0 * k) + s * 24.0 * g
            fan = W.unit(s * g + d * (0.55 - 0.42 * k))
            kn = r0 + fan * 34.0 + UP * 17.0
            an = r0 + fan * 62.0 - UP * 10.0
            string(f, [r0, kn, an, r0 + fan * 78.0 - UP * (float(r0 @ UP) - foot - 3.0)], [8.0, 7.4, 6.0, 4.0], 0.95, "leg", step=8.0)
    tail = [(-62.0, 6.0, 12.0), (-88.0, 24.0, 13.0), (-106.0, 54.0, 13.0), (-110.0, 90.0, 13.0), (-98.0, 126.0, 13.0), (-70.0, 154.0, 13.0), (-34.0, 170.0, 14.0)]
    ps = [c + d * x + UP * y for x, y, _ in tail]
    for k in range(len(ps)):                                     # the tail: beads
        v = W.unit((ps[k + 1] if k + 1 < len(ps) else ps[k] + (ps[k] - ps[k - 1])) - ps[max(k - 1, 0)])
        x = W.unit(np.cross(v, s))
        shell(f, ps[k], v, x, s, 18.6, 13.0, 13.0, 8, 14, "tail", thick=2.8)
    e = ps[-1]
    shell(f, e + d * 28.0 + UP * 0.0, W.unit(d - UP * 0.3), W.unit(UP + d * 0.3), s, 17.0, 14.0, 13.0, 8, 14, "sting", thick=2.8)
    string(f, [e + d * 42.0 - UP * 5.0, e + d * 57.0 - UP * 14.0, e + d * 60.0 - UP * 33.0], [9.0, 7.0, 3.0], 0.95, "sting", step=6.0)
    for k in range(11):                                          # the young: each a little one of the same
        q = (k + 0.5) / 11
        x = 36.0 - 82.0 * q
        z = 17.0 * (((k * 0.618) % 1.0) * 2 - 1)
        p = c + d * x + s * z + UP * (20.0 + 3.0 * math.sin(math.pi * q))
        dd = W.unit(d + s * 0.9 * math.sin(k * 2.3))
        f.plate(p, UP, dd, (9.0, 6.4, 14.0), "young")
        string(f, [p - dd * 9.0, p - dd * 15.0 + UP * 9.0, p - dd * 12.0 + UP * 18.0, p - dd * 4.0 + UP * 20.0], [4.4, 4.0, 3.4, 2.6], 0.95, "young", step=5.0)
        for g in (-1.0, 1.0):
            string(f, [p + dd * 8.0 + s * 3.0 * g, p + dd * 17.0 + s * 7.0 * g + UP * 3.0], [3.8, 4.6], 0.95, "young", step=5.0)
    for k in range(84):                                          # sand
        a = k * 2.39996
        r = 15.2 * math.sqrt(k + 0.5)
        f.plate(P(8.0, foot - 5.0 + 2.0 * math.sin(k * 0.6)) + RIGHT * math.cos(a) * r * 1.16 + NEAR * math.sin(a) * r * 0.74, UP, W.unit(RIGHT + NEAR * 0.3 * math.sin(k)), (11.0, 4.0, 17.0), "sand")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "PangolinPup": (pangolin_pup, "leaf litter, and a long low animal all in pointed scales with a small one the same riding on its tail",
        "Two pine cones, out late. Each element is its own plant."),
    "LemurSun": (lemur_sun, "warm ground, and a fox-faced animal sat bolt upright with its arms on its knees and a very long ringed tail in the air",
        "It is not praying. It is just cold. Each element is its own plant."),
    "ScorpionBrood": (scorpion_brood, "sand, and a flat eight-legged thing with open pincers and its tail over its back, which is covered in small ones the same",
        "Thirty of them, and nobody has let go yet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
