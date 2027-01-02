#!/usr/bin/env python3
"""Bearing: a manta turning over a reef, a gecko spread flat on nothing, and a sabre-toothed cat on its rock."""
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


def manta_turn():
    """A manta ray seen from above as it banks over a reef: one great diamond with its wing tips curling up, two horns rolled forward either side of a wide mouth, a pale chevron across the shoulders, and a tail as thin as a whip."""
    f = Figure()
    foot = -128.0
    d = W.unit(P(0.86, 0.26) + NEAR * 0.30)                       # it flies right and a little toward us, back tipped to the viewer
    up = W.unit(UP * 0.62 + NEAR * 0.78)
    o = W.unit(up - d * float(up @ d))
    s = W.unit(np.cross(d, o))
    if s @ UP < 0:
        s = -s
    c = P(-14.0, 84.0)
    m = 25
    for i in range(m):                                           # spanwise strips, tip to tip
        u = (i - (m - 1) / 2) / ((m - 1) / 2)
        a = abs(u)
        y = 104.0 * u
        lead = 40.0 - 46.0 * a ** 1.6                               # leading and trailing edge along the body
        tail_ = -44.0 + 20.0 * a - 22.0 * max(0.0, a - 0.5)
        if a > 0.94:
            lead, tail_ = -16.0, -36.0
        lift = 34.0 * a ** 2.4 * (1.0 if u > 0 else 0.55)
        chord = max(9.0, lead - tail_)
        n = max(1, int(round(chord / 10.5)))
        thick = 11.0 * (1.0 - a) ** 1.3 + 2.0
        for j in range(n):
            x = tail_ + chord * (j + 0.5) / n
            if 0.10 < a < 0.62 and abs(x - (22.0 - 30.0 * a)) < 5.0:
                continue                                         # the chevron
            slope = 34.0 * 2.4 * a ** 1.4 / 104.0 * (1.0 if u > 0 else -0.55)
            nn = W.unit(o - s * slope)
            for e in ((1.0, -1.0) if thick > 5.0 else (1.0,)):
                f.plate(c + d * x + s * y + o * (lift + e * (thick if thick > 5.0 else 0.0)), nn * e, d, (7.7, 3.4, chord / n * 0.92), "manta")
    for g in (-1.0, 1.0):                                        # horns and eyes
        r0 = c + d * 42.0 + s * 21.0 * g
        string(f, [r0, r0 + d * 16.0 + s * 3.0 * g, r0 + d * 32.0 - s * 3.0 * g - o * 3.0], [10.0, 8.4, 5.0], 0.7, "horn", step=7.0)
        shell(f, c + d * 33.0 + s * 27.0 * g + o * 3.0, d, o, s, 6.0, 5.4, 4.6, 5, 9, "eye", thick=2.4)
    for k in range(7):                                           # the mouth's lip
        f.plate(c + d * 43.0 + s * (k - 3) * 5.6, d, s, (6.0, 4.0, 5.0), "manta")
    string(f, [c - d * 44.0, c - d * 84.0 + s * 3.0, c - d * 124.0 - s * 6.0, c - d * 158.0 + s * 4.0], [5.4, 4.0, 3.0, 2.2], 0.95, "tail", step=9.0)
    f.plate(c - d * 48.0 + o * 7.0, s, W.unit(o - d), (8.0, 3.0, 11.0), "manta")
    for k in range(3):                                           # little fish that keep it company, underneath
        p = c + d * (6.0 - 26.0 * k) - o * 27.0 + s * (-14.0 + 12.0 * k)
        f.plate(p, s, d, (6.0, 4.0, 13.0), "fish")
        f.plate(p - d * 10.0, s, d, (7.4, 2.6, 4.0), "fish")
    for k in range(64):                                          # the reef: a floor
        a = k * 2.39996
        r = 15.8 * math.sqrt(k + 0.5)
        big = 10.0 + 6.0 * ((k * 0.618) % 1.0)
        f.plate(P(0.0, foot) + RIGHT * math.cos(a) * r * 1.16 + NEAR * math.sin(a) * r * 0.68, W.unit(UP + RIGHT * 0.2 * math.sin(k * 1.3)), W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (big, 6.0, big * 1.2), "stone")
    shell(f, P(-96.0, foot + 17.0, 8.0), UP, RIGHT, NEAR, 21.0, 27.0, 25.0, 9, 19, "coral", thick=4.0, lo=0.0)       # a brain coral, a table, a stand of tubes
    hose(f, [P(98.0, foot + 2.0, -8.0), P(96.0, foot + 24.0, -8.0)], 7.0, 6.0, 3, "coral", around=8)
    for k in range(20):
        a = k * 2.39996
        r = 34.0 * math.sqrt((k + 0.5) / 20)
        f.plate(P(96.0, foot + 31.0, -8.0) + RIGHT * math.cos(a) * r + NEAR * math.sin(a) * r, UP, W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (11.0, 4.6, 12.0), "coral")
    for k, (x, z, L) in enumerate(((-46.0, 26.0, 44.0), (-34.0, 14.0, 58.0), (-52.0, 10.0, 34.0))):
        hose(f, [P(x, foot + 3.0, z), P(x + 3.0, foot + L * 0.5, z), P(x - 2.0, foot + L, z)], 6.0, 8.0, max(4, int(L / 9)), "coral", around=8)
    for k in range(9):                                           # bubbles
        f.plate(P(62.0 + 8.0 * math.sin(k * 1.9), foot + 12.0 + 19.0 * k, 9.0 * math.cos(k * 1.9)), NEAR, UP, (4.4, 4.4, 4.4), "bubble")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def gecko_pane():
    """A gecko on a pane that is not there, seen from above, head down: a flat wide head with big eyes at its corners, a bent body, four legs splayed out with five round-padded toes on each, and a plump tail curled at its end."""
    f = Figure()
    # the body, round the window: nose at the lower right, tail at the upper left
    way = [P(-30.0, 150.0), P(-66.0, 142.0), P(-86.0, 112.0), P(-84.0, 72.0), P(-70.0, 38.0), P(-62.0, 0.0), P(-58.0, -38.0), P(-42.0, -72.0), P(-24.0, -94.0), P(-4.0, -112.0), P(8.0, -123.0)]
    way = [p + NEAR * 16.0 for p in way]
    wide = [3.0, 7.0, 10.0, 13.0, 15.0, 21.0, 21.0, 17.0, 28.0, 21.0, 9.0]
    high = [3.0, 6.0, 8.0, 10.0, 11.0, 14.0, 14.0, 11.0, 14.0, 9.0, 5.0]
    rows = 47
    for i in range(rows):
        q = i / (rows - 1) * (len(way) - 1)
        k = min(int(q), len(way) - 2)
        e = q - k
        a_ = way[max(k - 1, 0)]
        b_ = way[min(k + 2, len(way) - 1)]
        p0, p1 = way[k], way[k + 1]
        m0, m1 = (p1 - a_) * 0.5, (b_ - p0) * 0.5
        p = p0 * (2 * e ** 3 - 3 * e * e + 1) + m0 * (e ** 3 - 2 * e * e + e) + p1 * (3 * e * e - 2 * e ** 3) + m1 * (e ** 3 - e * e)
        v = W.unit(p0 * (6 * e * e - 6 * e) + m0 * (3 * e * e - 4 * e + 1) + p1 * (6 * e - 6 * e * e) + m1 * (3 * e * e - 2 * e))
        w = wide[k] * (1 - e) + wide[k + 1] * e
        t_ = high[k] * (1 - e) + high[k + 1] * e
        x2 = W.unit(np.cross(NEAR, v))
        n = max(6, int(round((w + t_) * 0.50)))
        for j in range(n):
            b = math.tau * (j + 0.5 * (i % 2)) / n
            nn = W.unit(x2 * math.cos(b) / w + NEAR * math.sin(b) / t_)
            f.plate(p + x2 * math.cos(b) * w + NEAR * math.sin(b) * t_, nn, v, (math.pi * (w + t_) / n * 0.90, 3.0, 8.4), "gecko")
    hv = W.unit(way[-1] - way[-3])
    hx = W.unit(np.cross(NEAR, hv))
    for g in (-1.0, 1.0):
        e = way[-3] + hx * 27.0 * g + hv * 5.0 + NEAR * 12.0
        for k in range(10):                                      # eye: a ring with a slit
            a = math.tau * k / 10
            f.plate(e + hv * 8.4 * math.cos(a) + hx * 8.4 * math.sin(a), NEAR, W.unit(-hv * math.sin(a) + hx * math.cos(a)), (3.6, 5.0, 5.0), "eye")
        f.plate(e, NEAR, hv, (2.6, 4.0, 9.0), "eye")
    legs = ((P(-52.0, -50.0), P(-6.0, -58.0), P(30.0, -72.0), W.unit(P(0.95, 0.10))),
            (P(-70.0, -52.0), P(-104.0, -72.0), P(-116.0, -104.0), W.unit(P(-0.45, -0.90))),
            (P(-60.0, 22.0), P(-22.0, 56.0), P(22.0, 58.0), W.unit(P(0.90, 0.35))),
            (P(-84.0, 26.0), P(-120.0, 16.0), P(-132.0, -20.0), W.unit(P(-0.40, -0.92))))
    for a, b_, e_, v in legs:
        z = NEAR * 13.0
        hose(f, [a + z, b_ + z + NEAR * 5.0, e_ + z - NEAR * 3.0], 8.4, 6.0, 11, "leg", around=7)
        w = W.unit(np.cross(NEAR, v))
        for k in range(5):
            aa = -1.15 + 2.3 * k / 4
            t_ = W.unit(v * math.cos(aa) + w * math.sin(aa))
            r = e_ + NEAR * 10.0
            string(f, [r + t_ * 3.0, r + t_ * 24.0], [5.0, 5.0], 0.95, "toe", step=7.0)
            for u in (-1.0, 1.0):                                # the pad
                f.plate(r + t_ * 31.0 + W.unit(np.cross(NEAR, t_)) * 3.6 * u, NEAR, t_, (6.6, 3.4, 11.0), "toe")
    lit(f, clear=24.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def sabre_rock():
    """A sabre-toothed cat on a rock, jaws wide open: a heavy fore-end and sloping back, a bobbed tail, thick forelegs set apart, small round ears laid back, and two long curved blades of teeth hanging from its open mouth."""
    f = Figure()
    foot = -92.0
    for i in range(6):                                           # the rock: a ledge, layer on layer
        q = (i + 0.5) / 6
        R = 88.0 + 8.0 * q
        n = int(math.tau * R * 0.84 / 25.0)
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            v = RIGHT * math.cos(a) * 1.10 + NEAR * math.sin(a) * 0.52
            f.plate(P(-26.0, foot - 8.0 - 60.0 * q) + v * R * (1.0 + 0.05 * math.sin(j * 2.7 + i)), W.unit(v), UP, (21.0, 6.0, 9.6), "rock")
    for k in range(40):
        a = k * 2.39996
        r = 90.0 * math.sqrt((k + 0.5) / 40)
        f.plate(P(-26.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.10 + NEAR * math.sin(a) * r * 0.52, UP, W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (15.0, 5.0, 17.0), "rock")
    way = [P(-128.0, -8.0), P(-112.0, -4.0), P(-82.0, 4.0), P(-50.0, 14.0), P(-24.0, 30.0), P(-4.0, 54.0), P(8.0, 70.0)]
    way = [p + P(2.0, 6.0) for p in way]
    body(f, way, [11.0, 22.0, 25.0, 28.0, 31.0, 25.0, 19.0], [10.0, 19.0, 21.0, 24.0, 26.0, 22.0, 18.0], 25, 27, "cat", thick=3.2)
    h = P(20.0, 84.0, 4.0)
    d = W.unit(RIGHT * 0.62 + NEAR * 0.76 + UP * 0.10)               # upper head tipped back
    o = W.unit(UP - d * float(UP @ d))
    s = W.unit(np.cross(d, o))
    shell(f, h, d, o, s, 33.0, 25.0, 26.0, 15, 26, "head", thick=3.0, skip=lambda p: any(math.hypot(float((p - h) @ s) - 13.0 * g, float((p - h) @ o) - 9.0) < 4.6 for g in (-1.0, 1.0)))
    shell(f, h + d * 31.0 + o * 1.0, d, o, s, 22.0, 13.0, 17.0, 10, 19, "head", thick=3.0)
    f.plate(h + d * 53.0 + o * 6.0, d, o, (9.0, 4.4, 7.0), "head")
    for g in (-1.0, 1.0):
        for k in range(6):                                       # ears
            a = math.pi * (k + 0.5) / 6
            v = W.unit(o * math.sin(a) + s * math.cos(a) * 0.9 - d * 0.35)
            f.plate(h - d * 11.0 + o * 20.0 + s * 18.0 * g + v * 8.0, W.unit(d + v * 0.4), v, (5.6, 3.6, 8.6), "ear")
        t0 = h + d * 41.0 - o * 9.0 + s * 15.0 * g                   # the sabres
        string(f, [t0, t0 - UP * 26.0 + d * 3.0, t0 - UP * 46.0 - d * 1.0 + s * 1.0 * g, t0 - UP * 64.0 - d * 11.0 + s * 3.0 * g], [13.0, 11.0, 8.0, 3.6], 0.62, "sabre", step=6.0)
        for k in range(3):
            q = h + d * (24.0 - 9.0 * k) - o * 13.0 + s * 10.0 * g
            f.plate(q, s, UP, (4.0, 3.0, 6.0), "sabre")
    jd = W.unit(P(0.12, -0.96) + NEAR * 0.24)                       # lower jaw, dropped nearly straight down
    jo = W.unit(W.unit(d) - jd * float(d @ jd))
    j0 = h - o * 18.0 + d * 0.0
    for i in range(7):
        q = (i + 0.5) / 7
        half = 17.0 - 6.0 * q
        for u in (-0.75, -0.25, 0.25, 0.75):
            f.plate(j0 + jd * 54.0 * q + s * half * u, -jo, jd, (half * 0.48, 5.0, 6.4), "head")
        for g in (-1.0, 1.0):
            f.plate(j0 + jd * 54.0 * q + s * half * g + jo * 4.0, s * g, jd, (7.0, 3.0, 6.4), "head")
    for g in (-1.0, 1.0):
        string(f, [j0 + jd * 52.0 + s * 6.0 * g + jo * 4.0, j0 + jd * 53.0 + s * 6.0 * g + jo * 14.0], [4.4, 2.6], 0.95, "sabre", step=5.0)
    for x, z, w in ((-20.0, 21.0, 15.0), (-46.0, -21.0, 15.0)):     # forelegs, like posts
        hose(f, [P(x, 14.0, z), P(x + 4.0, -34.0, z * 1.1), P(x + 2.0, foot + 9.0, z * 1.1)], w, 9.4, 11, "leg", around=9)
        shell(f, P(x + 11.0, foot + 7.0, z * 1.1), RIGHT, UP, NEAR, 17.0, 7.4, 11.0, 7, 12, "leg", thick=3.0)
    for x, z in ((-106.0, 18.0), (-128.0, -18.0)):
        hose(f, [P(x, 0.0, z), P(x + 13.0, -30.0, z * 1.1), P(x - 9.0, -56.0, z * 1.1), P(x + 2.0, foot + 8.0, z * 1.1)], 17.0, 7.4, 11, "leg", around=9)
        shell(f, P(x + 10.0, foot + 6.0, z * 1.1), RIGHT, UP, NEAR, 15.0, 6.4, 9.4, 6, 11, "leg", thick=3.0)
    hose(f, [P(-140.0, 2.0), P(-154.0, -4.0), P(-160.0, -20.0)], 7.4, 5.4, 4, "tail", around=7)
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "MantaTurn": (manta_turn, "a reef of round and flat corals, and over it one wide diamond with curled tips, two horns and a whip for a tail",
        "It came back twice to look at you. Each element is its own plant."),
    "GeckoPane": (gecko_pane, "nothing at all, and spread flat against it something with round pads on all its toes, an eye at each corner of its head and a curl in its tail",
        "It is holding on to the sky. Each element is its own plant."),
    "SabreRock": (sabre_rock, "a ledge of rock, and on it a heavy short-tailed cat with its mouth open much too far and two blades hanging from it",
        "It has to open that wide just to eat. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
