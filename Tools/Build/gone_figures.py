#!/usr/bin/env python3
"""Long gone: a dodo, a trilobite over the mud it ploughed, and a pterosaur walking on its folded wings."""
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


def dodo_nut():
    """A dodo looking at a fallen fruit: a fat round bird on two stout yellow legs, a bare face with a great swollen bill hooked at the end, tiny wings, and a silly plume of curls for a tail."""
    f = Figure()
    foot = -124.0
    c = P(-30.0, -36.0)
    d = W.unit(P(0.95, 0.28))
    o = W.unit(P(-0.28, 0.95))
    rows = 17
    for i in range(rows):                                        # a round body of soft overlapping feathers
        a = math.pi * (i + 0.5) / rows
        r = math.sin(a) ** 0.85
        n = max(5, int(round(29 * r)))
        for k in range(n):
            b = math.tau * (k + 0.5 * (i % 2)) / n
            u = o * math.cos(b) * 53.0 + NEAR * math.sin(b) * 47.0
            p = c + d * math.cos(a) * 66.0 + u * r
            nn = W.unit(d * math.cos(a) / 66.0 + o * math.cos(b) * r / 53.0 + NEAR * math.sin(b) * r / 47.0)
            back = -d - nn * float(-d @ nn)
            back = W.unit(back) if np.linalg.norm(back) > 0.15 else o
            f.plate(p, W.unit(nn - back * 0.18), back, (10.6, 3.4, 13.0), "dodo")
    hose(f, [P(12.0, -2.0), P(32.0, 24.0), P(38.0, 50.0), P(46.0, 66.0)], 24.0, 14.0, 11, "neck", around=15)
    h = P(54.0, 78.0)
    hd = W.unit(P(0.97, -0.24))
    ho = W.unit(P(0.24, 0.97))
    shell(f, h, hd, ho, NEAR, 23.0, 21.0, 18.0, 11, 19, "head", thick=3.0, skip=lambda p: math.hypot(float((p - h) @ hd) - 7.0, float((p - h) @ ho) - 6.0) < 4.4)
    st = [h + hd * 14.0, h + hd * 34.0 - ho * 2.0, h + hd * 56.0 - ho * 2.0, h + hd * 72.0 - ho * 6.0, h + hd * 80.0 - ho * 20.0, h + hd * 75.0 - ho * 32.0]
    rad = [14.0, 10.4, 12.4, 13.4, 9.0, 3.0]                      # the bill: narrow in the middle, swollen, then hooked
    for i in range(20):
        q = (i + 0.5) / 20 * 5
        k0 = min(int(q), 4)
        p = st[k0] * (1 - q + k0) + st[k0 + 1] * (q - k0)
        r = rad[k0] * (1 - q + k0) + rad[k0 + 1] * (q - k0)
        v = W.unit(st[k0 + 1] - st[k0])
        w = W.unit(np.cross(NEAR, v))
        n = max(6, int(round(r * 0.85)))
        for k in range(n):
            a = math.tau * (k + 0.5 * (i % 2)) / n
            f.plate(p + w * r * math.cos(a) + NEAR * r * 0.66 * math.sin(a), W.unit(w * math.cos(a) * 0.66 + NEAR * math.sin(a)), v, (math.tau * r * 0.84 / n * 0.92, 3.2, 5.0), "bill")
    string(f, [h + hd * 20.0 - ho * 15.0, h + hd * 44.0 - ho * 19.0, h + hd * 64.0 - ho * 24.0], [11.0, 9.0, 5.0], 0.9, "bill", step=6.0)
    for g in (-1.0, 1.0):                                        # a wing no use to anyone
        for k in range(5):
            r0 = c + d * 14.0 + NEAR * 50.0 * g + o * (10.0 - 4.0 * k)
            v = W.unit(P(-0.92, -0.18 - 0.17 * k))
            for i in range(4 - (k > 3)):
                f.plate(r0 + v * (6.0 + 9.4 * i) + NEAR * 2.0 * g, W.unit(NEAR * g), v, (7.4, 3.4, 8.6), "wing")
        x = -14.0 if g > 0 else -40.0
        hose(f, [P(x, -74.0, 19.0 * g), P(x - 3.0, -98.0, 19.0 * g), P(x + 3.0, foot + 6.0, 19.0 * g)], 15.0, 9.0, 6, "leg", around=10)
        for a, L in ((-0.6, 26.0), (0.0, 32.0), (0.6, 26.0), (math.pi, 16.0)):
            e = P(x + 3.0, foot + 5.0, 19.0 * g)
            u = RIGHT * math.cos(a) + NEAR * math.sin(a)
            string(f, [e, e + u * L * 0.7, e + u * L - UP * 3.0], [9.0, 8.0, 4.0], 0.9, "leg", step=7.0)
    for k in range(6):                                           # the plume: curls that go up and over
        z = 7.0 * (k - 2.5)
        r0 = c - d * 60.0 + o * 12.0 + NEAR * z
        lift = 34.0 - 4.0 * abs(k - 2.5)
        string(f, [r0, r0 - d * 16.0 + o * lift * 0.7, r0 - d * 36.0 + o * lift, r0 - d * 48.0 + o * lift * 0.55, r0 - d * 40.0 + o * lift * 0.20], [7.0, 7.4, 7.0, 6.0, 4.0], 0.5, "plume", step=8.0)
    shell(f, P(122.0, foot + 9.0, 22.0), UP, RIGHT, NEAR, 13.0, 14.0, 14.0, 8, 13, "fruit", thick=3.0)
    for k in range(84):
        a = k * 2.39996
        r = 15.4 * math.sqrt(k + 0.5)
        f.plate(P(6.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.14 + NEAR * math.sin(a) * r * 0.68, UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.0, 16.0), "ground")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def trilobite_track():
    """A trilobite seen from above on the mud: a half-moon head shield with a raised middle and two crescent eyes, long cheek spines swept back, a body of many ribs in three lobes, a small tail shield, and behind it the braided track it has just made."""
    f = Figure()
    c = P(16.0, 22.0)
    ang = math.radians(66.0)
    v = P(math.cos(ang), math.sin(ang))
    w = W.unit(np.cross(NEAR, v))
    at = lambda a, b, z: c + v * a + w * b + NEAR * (16.0 + z)
    for i in range(8):                                           # head shield, in rows across
        a = 38.0 + 9.4 * i
        half = 74.0 * math.sqrt(max(0.0, 1.0 - ((a - 34.0) / 78.0) ** 2))
        n = max(3, int(round(2 * half / 10.4)))
        for k in range(n):
            b = half * (2 * (k + 0.5) / n - 1)
            mid = abs(b) < 21.0 - 0.10 * (a - 38.0)
            if not mid and abs(b) < 25.0:
                continue                                         # the furrow round the raised middle
            if 28.0 < abs(b) < 42.0 and 52.0 < a < 60.0:
                continue
            z = (22.0 if mid else 9.0) - 12.0 * (b / 74.0) ** 2 - 8.0 * ((a - 38.0) / 72.0) ** 2
            f.plate(at(a, b, z), W.unit(NEAR + w * b / 90.0 + v * (a - 38.0) / 130.0), v, (2 * half / n * 0.92, 4.0, 8.6), "shield")
    for g in (-1.0, 1.0):
        for k in range(6):                                       # crescent eyes
            t_ = -1.1 + 2.2 * k / 5
            f.plate(at(56.0 + 12.0 * math.sin(t_), (33.0 + 7.0 * math.cos(t_)) * g, 16.0), W.unit(NEAR + w * g * 0.8), W.unit(v * math.cos(t_) - w * g * math.sin(t_)), (6.0, 6.0, 5.6), "eye")
        string(f, [at(40.0, 71.0 * g, 2.0), at(12.0, 76.0 * g, 0.0), at(-26.0, 71.0 * g, -2.0), at(-58.0, 60.0 * g, -4.0)], [10.0, 8.0, 6.0, 3.0], 0.8, "spine", step=8.0)
    for i in range(13):                                          # ribs: a middle lobe and two sides, each side ending in a point
        a = 28.0 - 9.6 * i
        half = 60.0 - 2.7 * i
        ax = 17.0 - 0.75 * i
        for k in (-1, 0, 1):
            f.plate(at(a, k * ax * 0.66, 17.0 - 5.0 * abs(k)), W.unit(NEAR + w * 0.55 * k), v, (ax * 0.62, 4.4, 7.0), "rib")
        for g in (-1.0, 1.0):
            m = 4 if half > 38 else 3
            for k in range(m):
                q = (k + 0.5) / m
                b = ax * 1.18 + (half - ax * 1.18) * q
                f.plate(at(a - 9.0 * q * q, b * g, 12.0 - 12.0 * q * q), W.unit(NEAR + w * g * (0.2 + 0.8 * q)), W.unit(v + w * g * 0.35 * q), ((half - ax * 1.18) / m * 0.92, 4.0, 6.8), "rib")
            f.plate(at(a - 15.0, (half + 3.0) * g, -3.0), W.unit(NEAR + w * g), W.unit(-v + w * g * 0.4), (4.0, 3.4, 9.0), "rib")
    for i in range(3):                                           # tail shield
        a = -100.0 - 8.4 * i
        half = 24.0 - 6.0 * i
        n = 5 - i
        for k in range(n):
            b = half * (2 * (k + 0.5) / n - 1)
            f.plate(at(a, b, 6.0 - 5.0 * (b / 24.0) ** 2), W.unit(NEAR + w * b / 40.0), v, (2 * half / n * 0.92, 4.0, 7.6), "tail")
    for g in (-1.0, 1.0):
        string(f, [at(104.0, 14.0 * g, 2.0), at(128.0, 27.0 * g, 2.0), at(146.0, 50.0 * g, -4.0)], [4.0, 3.4, 2.4], 0.95, "feeler", step=8.0)
    for i in range(17):                                          # mud; behind the animal it is ploughed into chevrons
        for j in range(17):
            x, y = -152.0 + 19.0 * i + 9.5 * (j % 2), -152.0 + 19.0 * j
            if math.hypot(x, y) > 158.0:
                continue
            q = P(x, y) - c
            a, b = float(q @ v), float(q @ w)
            if a < -96.0 and abs(b) < 34.0:
                continue
            f.plate(P(x, y, -8.0 + 3.0 * math.sin(x * 0.05 + y * 0.03)), NEAR, UP, (6.4, 3.0, 6.4), "mud")
    for i in range(7):
        a = -128.0 - 9.0 * i
        for g in (-1.0, 1.0):
            p = c + v * a + NEAR * -8.0
            if float(np.linalg.norm(p)) > 172.0:
                continue
            f.plate(p + w * 15.0 * g - v * 5.0, NEAR, W.unit(w * g - v * 0.6), (4.6, 3.4, 22.0), "track")
    lit(f, clear=20.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def pterosaur_walk():
    """A giant pterosaur walking: a giraffe-tall neck with a head like a spear and a crest over the eye, a small furry body, and it goes on all fours, on small hind feet and on the knuckles of its arms with the long wing finger folded up past its back."""
    f = Figure()
    foot = -146.0
    way = [P(-86.0, -34.0), P(-72.0, -26.0), P(-44.0, -14.0), P(-14.0, 2.0), P(6.0, 14.0)]
    body(f, way, [7.0, 17.0, 23.0, 25.0, 17.0], [6.0, 14.0, 19.0, 21.0, 14.0], 13, 19, "fur", thick=3.4)
    hose(f, [P(2.0, 12.0), P(22.0, 40.0), P(34.0, 78.0), P(42.0, 112.0)], 13.0, 8.4, 17, "neck", around=10)
    h = P(54.0, 122.0)
    d = W.unit(P(0.95, -0.31))
    o = W.unit(P(0.31, 0.95))
    n = 21
    for i in range(n):                                           # the head: deep at the back, drawn out to a point
        q = (i + 0.5) / n
        r = 15.0 * (1.0 - q) ** 0.72 + 1.8
        m = max(5, int(round(r * 0.9)))
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m
            p = h + d * (116.0 * q - 16.0) + o * r * math.cos(a) + NEAR * r * 0.55 * math.sin(a)
            if i in (3, 4) and 0.0 < math.cos(a) < 0.75:
                continue                                         # eye
            if 7 <= i <= 10 and -0.2 < math.cos(a) < 0.5:
                continue                                         # the great window before the eye
            f.plate(p, W.unit(o * math.cos(a) * 0.55 + NEAR * math.sin(a)), d, (math.tau * r * 0.8 / m * 0.92, 3.0, 5.2), "head")
    string(f, [h + d * 4.0 - o * 14.0, h + d * 50.0 - o * 21.0, h + d * 88.0 - o * 22.0], [7.0, 6.0, 3.0], 0.8, "jaw", step=7.0)
    for i in range(6):                                           # crest
        q = (i + 0.5) / 6
        f.plate(h + d * (-10.0 + 30.0 * q) + o * (17.0 + 10.0 * math.sin(math.pi * q)), NEAR, o, (5.0, 3.4, 8.0 + 18.0 * math.sin(math.pi * q)), "crest")
    for g, x1, lean in ((1.0, 62.0, 10.0), (-1.0, 6.0, -8.0)):
        sh, el = P(-4.0, 8.0, 19.0 * g), P(-24.0, -46.0, 36.0 * g)
        wr = P(x1, -72.0, 32.0 * g) if g > 0 else P(-2.0, -78.0, -34.0)
        kn = P(x1 + lean * 0.4, foot + 5.0, 32.0 * g)
        hose(f, [sh, el], 11.0, 8.0, 6, "arm", around=8)
        hose(f, [el, wr], 8.4, 7.0, 9, "arm", around=8)
        hose(f, [wr, kn], 7.0, 6.0, 7, "arm", around=8)
        for a in (-0.7, 0.0, 0.7):                               # three small fingers on the ground
            string(f, [kn, kn + RIGHT * 13.0 * math.cos(a) + NEAR * 13.0 * math.sin(a) - UP * 2.0], [4.6, 3.0], 0.95, "arm", step=6.0)
        tip = P(-118.0, 74.0, 46.0 * g)                            # the wing finger, folded up and back, and the skin hanging from it
        mid = P(-34.0, 14.0, 44.0 * g)
        base = kn + UP * 10.0
        a0 = [base + (mid - base) * q for q in np.linspace(0.15, 1.0, 8)] + [mid + (tip - mid) * q for q in np.linspace(0.12, 1.0, 9)]
        string(f, a0, [7.0 - 0.28 * k for k in range(len(a0))], 0.95, "finger", step=9.0)
        for k in range(9):
            q = k / 8
            p = mid + (tip - mid) * q
            L = 40.0 * (1.0 - q) + 8.0
            u = W.unit(P(-0.35, -1.0))
            m = max(1, int(L / 10.0))
            for i in range(m):
                f.plate(p + u * (7.0 + L * (i + 0.5) / m), W.unit(NEAR * g + RIGHT * 0.15), u, (10.4, 2.8, L / m * 0.90), "skin")
        x = -66.0 if g > 0 else -92.0
        hip = P(-68.0, -30.0, 13.0 * g)
        hose(f, [hip, P(x + 26.0, -76.0, 17.0 * g), P(x, foot + 6.0, 16.0 * g)], 9.4, 5.4, 13, "leg", around=8)
        for a in (-0.5, 0.0, 0.5):
            e = P(x, foot + 4.0, 16.0 * g)
            string(f, [e, e + RIGHT * 23.0 * math.cos(a) + NEAR * 23.0 * math.sin(a)], [5.4, 3.4], 0.95, "leg", step=7.0)
    for k in range(80):
        a = k * 2.39996
        r = 15.0 * math.sqrt(k + 0.5)
        f.plate(P(0.0, foot - 4.0) + RIGHT * math.cos(a) * r * 1.02 + NEAR * math.sin(a) * r * 0.66, UP, W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.0, 15.0), "ground")
    lit(f, clear=16.0, far=190.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "DodoFruit": (dodo_nut, "bare ground with one round fruit on it, and a fat round bird with a swollen hooked bill looking it over",
        "It had never met anyone it needed to run from. Each element is its own plant."),
    "TrilobiteTrack": (trilobite_track, "mud with a braided track across it, and at the end of the track a ribbed oval thing with a half-moon head",
        "Three hundred million years, and it left footprints. Each element is its own plant."),
    "PterosaurWalk": (pterosaur_walk, "bare ground, and over it something tall with a spear for a head, walking on its feet and its folded wings",
        "As high as a giraffe, and then it takes off. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
