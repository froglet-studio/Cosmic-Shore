#!/usr/bin/env python3
"""Out on the plains: a kangaroo with a joey in its pouch, a lion on its rock, a camel at an oasis (FigureFlora).

    python3 Tools/Build/plains_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from nursery_figures import lit, shell
from waterside_figures import P
from wild_figures import ROOM, UP
import world as W

np = W.np


def hose(f, way, r0, r1, m, part, around=8, squash=1.0, bulge=0.0):
    """A closed tube along a smooth line through `way`, r0 thick at its start and r1 at its end."""
    pts = []
    for i in range(m + 1):
        s = i / m * (len(way) - 1)
        j = min(len(way) - 2, int(s))
        u = s - j
        g = [way[max(0, j - 1)], way[j], way[j + 1], way[min(len(way) - 1, j + 2)]]
        pts.append(0.5 * (2 * g[1] + (g[2] - g[0]) * u + (2 * g[0] - 5 * g[1] + 4 * g[2] - g[3]) * u * u + (3 * g[1] - g[0] - 3 * g[2] + g[3]) * u ** 3))
    for i in range(m):
        d = pts[i + 1] - pts[i]
        L = float(np.linalg.norm(d))
        d = d / L
        o = W.unit(np.cross(NEAR, d))
        n = np.cross(d, o)
        q = (i + 0.5) / m
        r = r0 + (r1 - r0) * q + bulge * math.sin(math.pi * q)
        for k in range(around):
            a = TAU * (k + 0.5 * (i % 2)) / around
            s = o * math.cos(a) + n * math.sin(a) * squash
            f.plate((pts[i] + pts[i + 1]) / 2 + s * r, W.unit(s), d, (TAU * r / around * 0.92, 3.0, L * 0.95), part)


def kangaroo_joey():
    """A kangaroo with a joey in its pouch: sat up on long folded hind legs and a thick tail laid along the ground, small hands held to its chest, long ears up, and a small long-eared head looking out of the pouch."""
    f = Figure()
    hose(f, [P(30.0, -104.0), P(16.0, -62.0), P(-10.0, -12.0), P(-26.0, 34.0), P(-34.0, 62.0)], 40.0, 14.0, 17, "body", around=15, squash=0.80, bulge=3.0)
    hose(f, [P(46.0, -108.0), P(86.0, -130.0), P(128.0, -142.0), P(176.0, -140.0)], 22.0, 6.0, 13, "tail", around=8)
    h = P(-44.0, 82.0)
    x = W.unit(-RIGHT - UP * 0.18)
    y = W.unit(np.cross(x, NEAR))
    y = y if y @ UP > 0 else -y
    shell(f, h, x, y, NEAR, 22.0, 17.0, 15.0, 8, 14, "head", thick=2.6,
          skip=lambda p: math.hypot(float((p - h) @ x) - 3.0, float((p - h) @ y) - 5.0) < 4.2)
    hose(f, [h + x * 14.0 - y * 2.0, h + x * 33.0 - y * 5.0], 13.0, 9.0, 3, "muzzle", around=8)
    f.plate(h + x * 36.0 - y * 3.0, x, y, (12.0, 4.0, 10.0), "nose")
    for z, lean in ((8.0, 0.05), (-8.0, 0.55)):                    # long ears
        v = W.unit(UP + RIGHT * lean)
        for i in range(5):
            f.plate(h - x * 9.0 + y * 13.0 + NEAR * z + v * (6.0 + 9.0 * i), W.unit(NEAR + RIGHT * 0.1), v, ((9.0, 13.0, 13.0, 10.0, 5.0)[i], 3.2, 8.6), "ear")
    for z in (20.0, -16.0):                                      # small arms
        string(f, [P(-28.0, 34.0, z), P(-46.0, 8.0, z * 1.1), P(-70.0, 18.0, z * 0.8)], [14.0, 10.0, 7.0], 0.95, "arm", step=8.0)
        for t in (-0.4, 0.0, 0.4):
            f.plate(P(-77.0, 18.0 + 5.0 * t, z * 0.8 + 6.0 * t), NEAR, W.unit(-RIGHT + UP * t), (3.4, 3.0, 9.0), "hand")
    for z in (32.0, -28.0):                                      # the folded hind legs
        hose(f, [P(40.0, -82.0, z * 0.9), P(10.0, -72.0, z), P(-20.0, -82.0, z)], 28.0, 17.0, 7, "thigh", around=10, squash=0.62)
        string(f, [P(-18.0, -88.0, z), P(14.0, -118.0, z), P(26.0, -138.0, z)], [15.0, 12.0, 11.0], 0.95, "shin", step=8.6)
        string(f, [P(26.0, -142.0, z), P(-20.0, -147.0, z), P(-64.0, -147.0, z)], [14.0, 15.0, 10.0], 0.6, "foot", step=9.0)
    j = P(-42.0, -36.0, 6.0)                                        # the joey, looking out
    for i in range(3):
        for k in range(9):                                       # the lip of the pouch
            a = TAU * k / 9
            f.plate(P(-34.0, -58.0 - 6.0 * i, 2.0) + RIGHT * math.cos(a) * (20.0 - i) + NEAR * math.sin(a) * (20.0 - i) + UP * 3.0 * math.cos(a), W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a)), W.unit(RIGHT * -math.sin(a) + NEAR * math.cos(a)), (6.0, 3.4, 13.0), "pouch")
    shell(f, j, RIGHT, UP, NEAR, 14.0, 12.0, 12.0, 6, 11, "joey", thick=2.6)
    hose(f, [j - RIGHT * 9.0 - UP * 2.0, j - RIGHT * 24.0 - UP * 4.0], 8.0, 5.6, 2, "joey", around=7)
    for z, lean in ((6.0, 0.0), (-6.0, 0.5)):
        v = W.unit(UP + RIGHT * lean)
        for i in range(3):
            f.plate(j + P(2.0, 11.0, z) + v * (3.0 + 7.4 * i), NEAR, v, ((7.0, 9.0, 6.0)[i], 3.0, 7.2), "joey")
    for i in range(14):                                          # dry grass
        x0 = -110.0 + 21.0 * i
        for t in (-0.35, 0.0, 0.4):
            v = W.unit(UP + RIGHT * t + NEAR * 0.2 * math.sin(i * 2.0))
            z = 46.0 if i % 2 else -44.0
            for g in range(2):
                f.plate(P(x0, -148.0, z) + v * (7.0 + 13.0 * g), NEAR, v, (4.0 - g, 2.6, 12.4), "grass")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def lion_rock():
    """A lion on its rock: a great slab leaning out over the plain, and on it a lion lying with its paws over the edge, its head up in a full round mane, and its tufted tail hanging down the side."""
    f = Figure()
    for i in range(13):                                          # the slab, thick at the root and thin at the lip
        q = (i + 0.5) / 13
        x = -124.0 + 262.0 * q
        top = -84.0 + 10.0 * math.sin(q * 3.0)
        deep = 10.0 + 68.0 * q ** 1.6
        for j in range(4):
            z = -48.0 + 32.0 * j
            f.plate(P(x, top + 1.5 * math.sin(i * 2.0 + j), z), W.unit(UP + RIGHT * 0.06 * math.sin(i + j)), RIGHT, (30.0, 6.0, 19.4), "rock")
        for z in (-64.0, 64.0):
            m = max(1, int(round(deep / 17.0)))
            for g in range(m):
                f.plate(P(x + (4.0 if g % 2 else 0.0), top - deep * (g + 0.5) / m - 2.0, z - 0.10 * z * (g / 4)), NEAR, UP, (19.4, 6.0, deep / m * 0.94), "rock")
    b = P(34.0, -42.0)                                             # the body, lying
    hose(f, [P(86.0, -48.0), P(48.0, -44.0), P(4.0, -40.0), P(-22.0, -32.0)], 30.0, 30.0, 13, "body", around=13, squash=0.95, bulge=3.0)
    for z in (27.0, -25.0):
        shell(f, P(78.0, -54.0, z), RIGHT, UP, NEAR, 29.0, 23.0, 11.0, 6, 11, "haunch", thick=2.8)
        string(f, [P(80.0, -72.0, z * 1.3), P(42.0, -72.0, z * 1.35)], [14.0, 15.0], 0.8, "paw", step=9.0)
        string(f, [P(-20.0, -48.0, z * 0.9), P(-40.0, -64.0, z * 0.9), P(-104.0, -65.0, z * 0.85), P(-126.0, -66.0, z * 0.85)], [21.0, 19.0, 18.0, 22.0], 0.90, "paw", step=9.0)
    h = P(-54.0, 10.0, 16.0)                                         # the head, turned to look at us
    n = W.unit(NEAR + RIGHT * 0.06)
    r = W.unit(np.cross(UP, n))

    def face(p):
        x, y = float((p - h) @ r), float((p - h) @ UP)
        return math.hypot(abs(x) - 12.4, y - 6.0) < 5.6 or (abs(x) < 9.6 and -9.0 < y < 1.0) or (abs(abs(x) * -0.5 + y + 16.0) < 2.8 and abs(x) < 13.0)
    shell(f, h, r, UP, n, 28.0, 30.0, 23.0, 16, 30, "head", thick=2.6, skip=face)
    f.plate(h + n * 26.0 - UP * 3.6, n, UP, (12.0, 6.0, 7.0), "nose")
    for ring, (rr, m, L) in enumerate(((35.0, 17, 19.0), (46.0, 21, 26.0), (58.0, 26, 27.0))):   # the mane, three rounds of it
        for k in range(m):
            a = TAU * (k + 0.5 * (ring % 2)) / m
            o = r * math.cos(a) + UP * math.sin(a)
            v = W.unit(o - n * 0.42 - UP * 0.42 + r * 0.16 * math.sin(k * 1.7))
            f.plate(h + o * rr - n * (5.0 + 8.0 * ring), W.unit(n + o * 0.4), v, (TAU * rr / m * 0.98, 3.2, L * (1.0 + 0.16 * math.sin(k * 2.4 + ring))), "mane")
    for e in (-1.0, 1.0):
        f.plate(h + r * 27.0 * e + UP * 29.0 + n * 2.0, n, W.unit(UP + r * e * 0.8), (13.0, 3.4, 11.0), "ear")
    hose(f, [P(106.0, -48.0, 10.0), P(126.0, -60.0, 34.0), P(126.0, -92.0, 72.0), P(120.0, -136.0, 74.0)], 5.4, 4.0, 11, "tail", around=5)
    for k in range(5):
        a = TAU * k / 5
        f.plate(P(120.0, -148.0, 74.0) + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * 5.0, W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a)), UP, (7.0, 3.4, 17.0), "tail")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def camel_oasis():
    """A camel at an oasis: one tall hump and a long curved neck, standing at the edge of a small round pool under two leaning date palms, with a dune's edge behind."""
    f = Figure()
    b = P(-68.0, -56.0)
    shell(f, b, RIGHT, UP, NEAR, 50.0, 29.0, 25.0, 10, 17, "body", thick=3.0)
    for i in range(7):                                           # the hump, closed at the top
        q = (i + 0.5) / 7
        rr = 31.0 * math.sqrt(1.0 - q ** 1.7) + 1.0
        m = max(4, int(TAU * rr / 12.0))
        for g in range(m):
            a = TAU * (g + 0.5 * (i % 2)) / m
            o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.66
            f.plate(b + P(2.0, 17.0 + 42.0 * q) + o * rr, W.unit(o * (1.1 - q) + UP * (0.3 + q)), W.unit(np.cross(UP, o)), (9.6, 3.0, TAU * rr / m * 0.90), "hump")
    for x, z, dx in ((-36.0, 12.0, -4.0), (-26.0, -12.0, 4.0), (28.0, 12.0, -2.0), (38.0, -12.0, 7.0)):
        string(f, [b + P(x, -20.0, z), b + P(x + dx, -54.0, z), b + P(x + dx * 1.4, -88.0, z)], [17.0, 10.0, 9.0], 0.95, "leg", step=9.0)
        f.plate(b + P(x + dx * 1.4 - 3.0, -92.0, z), UP, RIGHT, (13.0, 5.0, 17.0), "foot")
    hose(f, [b + P(-42.0, 4.0), b + P(-70.0, -8.0), b + P(-84.0, 22.0), b + P(-82.0, 56.0)], 15.0, 9.0, 12, "neck", around=8)
    h = b + P(-90.0, 64.0)
    shell(f, h, W.unit(RIGHT + UP * 0.10), UP, NEAR, 17.0, 12.0, 11.0, 6, 11, "head", thick=2.6)
    hose(f, [h - RIGHT * 11.0 - UP * 2.0, h - RIGHT * 32.0 - UP * 6.0], 9.6, 8.0, 3, "muzzle", around=7)
    for z in (-8.0, 8.0):
        f.plate(h + P(8.0, 13.0, z), NEAR, UP, (6.0, 3.0, 8.0), "ear")
    string(f, [b + P(49.0, 6.0), b + P(57.0, -18.0), b + P(55.0, -36.0)], [5.0, 4.6, 6.6], 0.95, "tail", step=8.0)

    def palm(way, s):
        """A leaning ringed trunk and a head of arched fronds with a bunch of dates under it."""
        hose(f, way, 11.0, 7.0, 16, "trunk", around=6)
        t = way[-1]
        for k in range(9):
            a = TAU * k / 9 + 0.2
            o = W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.8)
            for i in range(7):
                q = (i + 0.5) / 7
                p = t + o * 78.0 * s * q + UP * s * (30.0 * q - 66.0 * q * q)
                v = W.unit(o * 78.0 + UP * (30.0 - 132.0 * q))
                side = W.unit(np.cross(v, UP))
                w = 17.0 * math.sin(math.pi * (0.18 + 0.74 * q)) * s
                for e in (-1.0, 1.0):
                    f.plate(p + side * e * w * 0.5 - UP * w * 0.22, W.unit(np.cross(side, v) + side * e * 0.5), W.unit(v + side * e * 0.35), (w * 0.92, 2.8, 78.0 * s / 7 * 0.92), "frond")
        for k in range(6):
            a = TAU * k / 6
            f.plate(t + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * 11.0 - UP * (11.0 + 5.0 * (k % 2)), NEAR, UP, (7.0, 7.0, 9.0), "date")
    palm([P(74.0, -146.0, -20.0), P(60.0, -84.0, -20.0), P(58.0, -10.0, -18.0), P(78.0, 76.0, -14.0)], 1.0)
    palm([P(100.0, -146.0, -10.0), P(118.0, -100.0, -8.0), P(128.0, -50.0, -6.0), P(130.0, 8.0, -4.0)], 0.76)
    for r in range(3):                                           # the pool
        rr = 14.0 + 17.0 * r
        m = int(TAU * rr / 17.0)
        for k in range(m):
            a = TAU * k / m
            o = RIGHT * math.cos(a) * 1.35 + NEAR * math.sin(a)
            f.plate(P(24.0, -148.0, 26.0) + o * rr, UP, W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a)), (15.0, 3.0, 15.6), "water")
    for i in range(12):                                          # the sand round it
        for z in (-46.0, 74.0):
            x = -150.0 + 27.0 * i
            f.plate(P(x, -150.0 + 7.0 * math.sin(i * 0.9 + z), z), W.unit(UP + RIGHT * 0.2 * math.cos(i * 0.9)), RIGHT, (30.0, 4.4, 25.6), "sand")
        if i < 6:
            f.plate(P(-150.0 + 27.0 * i, -151.0, -16.0), UP, RIGHT, (27.0, 4.4, 25.6), "sand")
            f.plate(P(-150.0 + 27.0 * i, -151.0, 14.0), UP, RIGHT, (27.0, 4.4, 25.6), "sand")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "KangarooJoey": (kangaroo_joey, "a kangaroo sat up on its tail and long feet, with a small long-eared head looking out of its pouch",
        "Room for one, standing. Each element is its own plant."),
    "LionRock": (lion_rock, "a slab of rock leaning out, and a lion lying on it with its paws over the edge and its tail hanging down",
        "Everything the light touches needs a nap. Each element is its own plant."),
    "CamelOasis": (camel_oasis, "a one-humped camel at a small round pool, under two leaning date palms",
        "It is not thirsty. It is only being polite. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
