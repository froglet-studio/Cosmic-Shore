#!/usr/bin/env python3
"""Traits: a hammerhead over the sand, a lionfish with all its fins out, and a tarsier that is mostly eyes."""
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


def hammerhead_sand():
    """A hammerhead shark seen from above over rippled sand: a long body bent in an S as it swims, the wide flat bar of its head with an eye at either end, broad pointed fins, a tall fin on its back and the long upper lobe of its tail; a stingray half buried below."""
    f = Figure()
    foot = -120.0
    d = W.unit(P(0.97, -0.14) + NEAR * 0.10)
    up = W.unit(UP * 0.60 + NEAR * 0.80)
    o = W.unit(up - d * float(up @ d))
    s = W.unit(np.cross(d, o))
    if s @ UP < 0:
        s = -s
    c = P(-10.0, 82.0)
    at = lambda x, y, z=0.0: c + d * x + s * y + o * z
    st = [(-126.0, 20.0, 5.0, 5.0), (-100.0, 8.0, 9.0, 9.0), (-66.0, -5.0, 15.0, 15.0), (-28.0, -9.0, 22.0, 20.0), (10.0, -5.0, 25.0, 22.0), (44.0, 0.0, 22.0, 18.0), (74.0, 3.0, 17.0, 12.0), (92.0, 4.0, 15.0, 8.0)]
    rows = 36
    for i in range(rows):
        q = i / (rows - 1) * (len(st) - 1)
        k = min(int(q), len(st) - 2)
        e = q - k
        x, y, w, t_ = [a * (1 - e) + b * e for a, b in zip(st[k], st[k + 1])]
        v = W.unit(at(*st[k + 1][:2]) - at(*st[k][:2]))
        x2 = W.unit(np.cross(o, v))
        n = max(7, int(round((w + t_) * 0.46)))
        gap = float(np.linalg.norm(at(*st[k + 1][:2]) - at(*st[k][:2]))) * (len(st) - 1) / (rows - 1)
        for j in range(n):
            b = math.tau * (j + 0.5 * (i % 2)) / n
            nn = W.unit(x2 * math.cos(b) / w + o * math.sin(b) / t_)
            f.plate(at(x, y) + x2 * math.cos(b) * w + o * math.sin(b) * t_, nn, v, (math.pi * (w + t_) / n * 0.92, 3.2, gap * 0.94), "shark")
    for i in range(23):                                          # the hammer: a flat bar, swept back a little at its ends
        u = (i - 11) / 11.0
        x0 = 104.0 - 15.0 * u * u + 3.0 * math.cos(u * 9.0)
        deep = 25.0 - 5.0 * abs(u)
        for j in range(3):
            for z in (-3.6, 3.6):
                f.plate(at(x0 + deep * ((j + 0.5) / 3 - 0.5), 4.0 + 66.0 * u, z), o * (1.0 if z > 0 else -1.0), d, (5.7, 3.4, deep / 3 * 0.90), "hammer")
    for g in (-1.0, 1.0):
        shell(f, at(90.0, 4.0 + 72.0 * g), d, o, s, 11.0, 7.0, 6.0, 6, 11, "eye", thick=2.8)

    def fin(root, along, out, a, b, sweep, n, part):
        """a: length along the body, b: reach"""
        nn = W.unit(np.cross(along, out))
        for i in range(n):
            q = (i + 0.5) / n
            w = a * (1.0 - q) ** 0.8 + 3.0
            m = max(1, int(round(w / 11.0)))
            for j in range(m):
                f.plate(root + out * b * q - along * (sweep * q ** 1.3 + w * ((j + 0.5) / m - 0.5)), nn, out, (w / m * 0.92, 3.6, b / n * 0.92), part)
    for g in (-1.0, 1.0):
        fin(at(22.0, -4.0 + 22.0 * g, -6.0), d, W.unit(s * g - o * 0.12), 42.0, 74.0, 34.0, 8, "fin")
        fin(at(-62.0, -5.0 + 14.0 * g, -4.0), d, W.unit(s * g - o * 0.1), 19.0, 24.0, 12.0, 4, "fin")
    fin(at(4.0, -6.0, 20.0), d, W.unit(o + s * 0.35), 36.0, 58.0, 26.0, 7, "fin")
    tv = W.unit(at(-126.0, 20.0) - at(-100.0, 8.0))
    fin(at(-126.0, 20.0), -tv, W.unit(tv * 0.75 + s * 0.72), 24.0, 66.0, 6.0, 7, "fin")
    fin(at(-126.0, 20.0), -tv, W.unit(tv * 0.62 - s * 0.80), 18.0, 34.0, 4.0, 4, "fin")
    for i in range(13):                                          # sand, in ripples
        z0 = -72.0 + 12.0 * i
        n = 13 if i % 2 else 12
        for k in range(n):
            x = -128.0 + 256.0 * (k + 0.5) / n
            if (x / 134.0) ** 2 + (z0 / 80.0) ** 2 > 1.0:
                continue
            z = z0 + 6.0 * math.sin(x * 0.05)
            if math.hypot((x - 6.0) / 42.0, (z - 26.0) / 34.0) < 1.0:
                continue
            f.plate(P(x, foot + 2.6 * (i % 2), z), W.unit(UP + NEAR * 0.35 * (1 if i % 2 else -1)), W.unit(RIGHT + NEAR * 0.3 * math.cos(x * 0.05)), (7.4, 4.0, 256.0 / n * 0.86), "sand")
    for i in range(6):                                           # the ray: a diamond under a little sand
        for j in range(-5, 6):
            u, v = (i - 2.5) / 3.0, j / 5.5
            if abs(u) + abs(v) > 1.04:
                continue
            f.plate(P(6.0 + 34.0 * v, foot + 7.0 + 5.0 * (1.0 - abs(v)), 26.0 + 26.0 * u), W.unit(UP + RIGHT * 0.2 * v), NEAR, (5.6, 3.6, 7.8), "ray")
    string(f, [P(6.0, foot + 8.0, 4.0), P(16.0, foot + 9.0, -20.0), P(40.0, foot + 8.0, -34.0)], [4.6, 3.6, 2.6], 0.95, "ray", step=8.0)
    for k in range(13):                                          # a column of little fish between the two
        q = (k + 0.5) / 13
        a = k * 1.9
        p = P(76.0 + 16.0 * math.sin(a), foot + 12.0 + 148.0 * q, 16.0 * math.cos(a))
        v = W.unit(RIGHT * math.cos(a) - NEAR * math.sin(a))
        f.plate(p, NEAR, v, (5.0, 3.6, 10.0), "fish")
        f.plate(p - v * 8.0, NEAR, v, (6.0, 2.4, 3.6), "fish")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def lionfish_fins():
    """A lionfish side on with everything spread: a striped body with a big mouth and tassels over the eyes, a row of long separate spines standing along its back, and on each side a great fan of a fin made of ribbons, over a lump of coral."""
    f = Figure()
    c = P(-18.0, 72.0)
    st = [(-82.0, 7.0, 5.0), (-62.0, 12.0, 8.0), (-34.0, 25.0, 14.0), (-4.0, 34.0, 19.0), (26.0, 34.0, 20.0), (50.0, 26.0, 17.0), (68.0, 16.0, 12.0)]
    rows = 27
    for i in range(rows):
        if i % 4 >= 3 and i > 2:
            continue                                             # its stripes
        q = i / (rows - 1) * (len(st) - 1)
        k = min(int(q), len(st) - 2)
        e = q - k
        x, h, w = [a * (1 - e) + b * e for a, b in zip(st[k], st[k + 1])]
        n = max(8, int(round((h + w) * 0.48)))
        for j in range(n):
            b = math.tau * (j + 0.5 * (i % 2)) / n
            y, z = math.sin(b) * h, math.cos(b) * w
            if x > 34.0 and math.hypot(x - 46.0, y - 10.0) < 5.6:
                continue
            f.plate(c + P(x, y, z), W.unit(UP * math.sin(b) / h + NEAR * math.cos(b) / w), RIGHT, (math.pi * (h + w) / n * 0.92, 3.2, 5.3), "lionfish")
    for g in (1.0, -1.0):                    # lips, parted
        for k in range(5):
            b = (k - 2) * 0.55
            f.plate(c + P(72.0, -2.0 + 6.0 * g) + NEAR * 11.0 * math.sin(b) + RIGHT * 5.0 * math.cos(b), W.unit(P(0.5, g)), W.unit(NEAR * math.cos(b) - RIGHT * 0.4 * math.sin(b)), (6.0, 4.0, 6.4), "lionfish")
    for g in (-1.0, 1.0):
        string(f, [c + P(48.0, 24.0, 8.0 * g), c + P(56.0, 42.0, 12.0 * g), c + P(66.0, 50.0, 14.0 * g)], [5.4, 4.6, 6.4], 0.95, "tassel", step=7.0)
        for k in range(3):
            string(f, [c + P(62.0 - 9.0 * k, -16.0 - 4.0 * k, 8.0 * g), c + P(66.0 - 10.0 * k, -32.0 - 5.0 * k, 12.0 * g)], [3.6, 2.6], 0.95, "tassel", step=6.0)
    for k in range(12):                                          # spines along the back, each with its rag of skin
        q = k / 11
        x = 36.0 - 82.0 * q
        y = 33.0 - 18.0 * max(0.0, q - 0.35)
        v = W.unit(P(-0.05 - 0.62 * q, 1.0))
        L = 60.0 + 26.0 * math.sin(math.pi * (0.15 + 0.7 * q))
        for i in range(7):
            r = (i + 0.5) / 7
            f.plate(c + P(x, y) + v * L * r, NEAR, v, ((6.8 if i % 2 == 0 else 4.0) * (1.0 - 0.45 * r) + 1.0, 3.2, L / 7 * 0.90), "spine")
    for g in (-1.0, 1.0):                                        # the side fins: ribbons, spread from straight up to straight back and down
        for k in range(9):
            a = math.radians(172.0 + 14.5 * k)
            v = W.unit(P(math.cos(a), math.sin(a)) + NEAR * g * 0.55)
            L = 104.0 - 1.6 * abs(k - 4) ** 2
            root = c + P(24.0, -12.0, 18.0 * g)
            wv = W.unit(np.cross(v, W.unit(NEAR * g - v * float(NEAR @ v) * g)))
            for i in range(9):
                r = (i + 0.5) / 9
                f.plate(root + v * (7.0 + L * r) - UP * 9.0 * r * r, W.unit(np.cross(wv, v)), v, ((3.6 + 7.0 * r) * (0.62 if i % 3 == 2 else 1.0), 3.0, L / 9 * 0.92), "fan")
    for k in range(7):                                           # tail, belly and rear fins
        a = math.radians(180.0 + 16.0 * (k - 3))
        v = P(math.cos(a), math.sin(a))
        for i in range(5):
            f.plate(c + P(-84.0, 0.0) + v * (5.0 + 9.4 * i), NEAR, v, (3.0 + 1.5 * i, 3.0, 8.6), "tail")
    for x0, y0, lean, L in ((-50.0, -14.0, -0.5, 34.0), (-42.0, -18.0, -0.3, 38.0), (-34.0, -22.0, -0.1, 36.0), (16.0, -33.0, -0.4, 44.0), (22.0, -33.0, -0.15, 46.0)):
        v = W.unit(P(lean, -1.0))
        string(f, [c + P(x0, y0), c + P(x0, y0) + v * L], [6.0, 3.6], 0.95, "spine", step=8.0)
    foot = -138.0
    for k in range(44):                                          # sand
        a = k * 2.39996
        r = 15.6 * math.sqrt(k + 0.5)
        f.plate(P(0.0, foot) + RIGHT * math.cos(a) * r * 1.16 + NEAR * math.sin(a) * r * 0.72, UP, W.unit(RIGHT + NEAR * 0.3 * math.sin(k)), (12.0, 4.4, 18.0), "sand")
    for k in range(9):                                           # a branching coral under it
        a = -1.15 + 2.3 * k / 8
        p0 = P(28.0 + 9.0 * math.sin(a), foot + 4.0, 8.0 * math.sin(k * 2.1))
        p1 = p0 + P(34.0 * math.sin(a), 34.0 * math.cos(a) + 8.0, 9.0 * math.sin(k * 1.7))
        string(f, [p0, p1], [11.0, 9.0], 0.95, "coral", step=8.0)
        for e in (-0.45, 0.45):
            v = P(math.sin(a + e), math.cos(a + e) + 0.2, 0.3 * math.sin(k * 3.0 + e))
            string(f, [p1, p1 + W.unit(v) * 27.0], [8.4, 6.4], 0.95, "coral", step=8.0)
    for k in range(10):                                          # bubbles tie the two
        f.plate(P(84.0 + 8.0 * math.sin(k * 1.9), foot + 10.0 + 19.0 * k, 9.0 * math.cos(k * 1.9)), NEAR, UP, (4.6, 4.6, 4.6), "bubble")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def tarsier_night():
    """A tarsier clinging to an upright stem in the dark: a round head that is nearly all eyes, two huge rings looking straight at us, thin bat's ears, long fingers with pads wrapped round the stem, folded frog's legs and a thin tail with a tuft hanging far below."""
    f = Figure()
    sx = -52.0                                                   # the stem
    hose(f, [P(sx - 6.0, -160.0, -8.0), P(sx, -90.0, -8.0), P(sx, 8.0, -8.0), P(sx, 24.0, -8.0)], 9.0, 8.0, 21, "stem", around=8)
    hose(f, [P(sx, 26.0, -8.0), P(sx, 56.0, -8.0), P(sx, 88.0, -8.0)], 3.6, 3.6, 7, "stem", around=5)      # thin behind the head, or it would fill an eye
    hose(f, [P(sx, 92.0, -8.0), P(sx + 2.0, 124.0, -8.0), P(sx - 2.0, 160.0, -8.0)], 8.4, 8.0, 9, "stem", around=8)
    bx = sx - 7.0
    body(f, [P(bx, -78.0, 18.0), P(bx, -62.0, 21.0), P(bx, -30.0, 24.0), P(bx, 2.0, 23.0), P(bx, 22.0, 20.0)], [15.0, 24.0, 25.0, 21.0, 13.0], [13.0, 19.0, 19.0, 17.0, 12.0], 15, 21, "tarsier", thick=3.0)
    h = P(bx, 56.0, 26.0)
    d = W.unit(NEAR + RIGHT * 0.10)
    s = W.unit(np.cross(UP, d))
    s = s if s @ RIGHT > 0 else -s

    def hole(p):
        u, v = float((p - h) @ s), float((p - h) @ UP)
        return any(math.hypot(u - 19.5 * g, v - 3.0) < 18.0 for g in (-1.0, 1.0)) and float((p - h) @ d) > -2.0 or float((p - h) @ d) < -9.0
    shell(f, h, d, UP, s, 26.0, 31.0, 39.0, 18, 40, "head", thick=3.0, skip=hole)
    for g in (-1.0, 1.0):
        e = h + s * 19.5 * g + UP * 3.0 + d * 23.0
        for ring, (R, w) in enumerate(((17.0, 5.4), (4.0, 0.0))):
            if ring == 0:
                for k in range(19):                              # the rim
                    a = math.tau * k / 19
                    v = s * math.cos(a) + UP * math.sin(a)
                    f.plate(e + v * R, d, W.unit(-s * math.sin(a) + UP * math.cos(a)), (w, 5.0, math.tau * R / 19 * 0.94), "eye")
            else:
                f.plate(e + UP * 4.0, d, UP, (7.0, 4.6, 7.0), "eye")          # one bright point in the dark
        r0 = h + s * 31.0 * g + UP * 20.0 - d * 4.0                 # ears: thin upright leaves
        v = W.unit(UP * 0.80 + s * g * 0.75)
        w_ = W.unit(np.cross(d, v))
        for i in range(6):
            q = (i + 0.5) / 6
            wide = 23.0 * math.sin(math.pi * (0.20 + 0.70 * q))
            for u in (-0.5, 0.5):
                f.plate(r0 + v * 36.0 * q + w_ * wide * 0.52 * u, W.unit(d + w_ * 0.5 * u), v, (wide * 0.48, 3.0, 5.6), "ear")
    f.plate(h + d * 30.0 - UP * 11.0, d, UP, (7.0, 4.0, 5.0), "head")
    for k in range(7):
        a = -0.8 + 1.6 * k / 6
        f.plate(h + d * 26.0 + s * 15.0 * math.sin(a) - UP * (24.0 - 4.0 * abs(math.sin(a))), d, s, (3.4, 3.4, 4.6), "head")

    def grip(wrist, g, n):
        """long fingers with round pads, wrapped over the stem"""
        for k in range(n):
            y = 15.0 * (k - (n - 1) / 2)
            p0 = wrist
            p1 = P(sx + 11.0 * g, float(wrist @ UP) + y * 0.8, 12.0)
            p2 = P(sx - 13.0 * g, float(wrist @ UP) + y, 8.0)
            string(f, [p0, p1, p2], [4.6, 4.2, 3.8], 0.95, "hand", step=6.0)
            f.plate(p2 - RIGHT * 2.0 * g, NEAR, UP, (8.0, 4.4, 8.0), "hand")
    for g, yh in ((1.0, 6.0), (-1.0, -6.0)):
        w = P(sx + 34.0 * g, -8.0 + yh, 24.0)
        hose(f, [P(bx + 17.0 * g, 12.0, 25.0), P(bx + 40.0 * g, -12.0 + yh, 34.0), w], 7.4, 5.0, 8, "arm", around=7)
        grip(w, g, 4)
        kn = P(bx + 62.0 * g, -48.0, 30.0)                          # the leg: folded up tight, knee out
        hose(f, [P(bx + 17.0 * g, -70.0, 22.0), kn], 13.0, 8.4, 7, "leg", around=9)
        an = P(bx + 24.0 * g, -100.0, 26.0)
        hose(f, [kn, an], 7.4, 4.6, 8, "leg", around=7)
        grip(an, g, 3)
    hose(f, [P(bx + 4.0, -84.0, 10.0), P(bx + 30.0, -122.0, 12.0), P(bx + 70.0, -148.0, 8.0), P(bx + 104.0, -124.0, 4.0), P(bx + 114.0, -80.0, 2.0), P(bx + 106.0, -48.0, 0.0)], 3.8, 3.4, 26, "tail", around=4)
    for k in range(13):                                          # its tuft
        v = W.unit(P(-0.25 + 0.7 * math.sin(k * 2.4), 1.0, 0.7 * math.cos(k * 2.4)))
        string(f, [P(bx + 106.0, -48.0), P(bx + 106.0, -48.0) + v * 27.0], [3.8, 2.4], 0.95, "tail", step=7.0)
    for y, lean, L in ((132.0, 0.9, 74.0), (112.0, -0.9, 60.0), (150.0, 0.2, 40.0)):       # a few leaves at the top
        p, v = P(sx + 8.0 * (1 if lean > 0 else -1), y, -8.0), W.unit(P(lean, 0.45))
        w_ = W.unit(np.cross(NEAR, v))
        for i in range(7):
            q = (i + 0.5) / 7
            wide = 28.0 * math.sin(math.pi * (0.10 + 0.84 * q))
            for g in (-0.5, 0.5):
                f.plate(p + v * L * q + w_ * wide * 0.52 * g, W.unit(NEAR + w_ * 0.5 * g), v, (wide * 0.48, 3.0, L / 7 * 0.92), "leaf")
    lit(f, clear=26.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "HammerheadSand": (hammerhead_sand, "rippled sand with something flat hidden in it, and over it a long swimmer with a bar for a head and an eye at each end of the bar",
        "It can see everything but its own nose. Each element is its own plant."),
    "LionfishFins": (lionfish_fins, "a branching coral, and over it a striped fish with a row of spines up its back and two great fans of ribbons",
        "Nobody bumps into it twice. Each element is its own plant."),
    "TarsierNight": (tarsier_night, "one upright stem, and holding on to it with long padded fingers a small animal that is mostly eyes",
        "Each eye is bigger than its brain, and it is still thinking. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
