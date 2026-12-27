#!/usr/bin/env python3
"""Pounces: a tiger looking out of the grass, an owl coming down on a mouse, and a turtle at a jellyfish."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def tiger_grass():
    """A tiger looking out of tall grass, straight at you: a broad face curved like a shield, its stripes cut right through to the dark, small eyes set wide, a pale bulge of a muzzle, round ears, and grass blades before and behind."""
    f = Figure()
    h = P(0.0, -26.0, -56.0)

    def dark(x, y):
        """The markings, for one half of the face (x is never negative): eyes, nose, mouth and stripes."""
        def bar(x0, y0, x1, y1, w0, w1):
            dx, dy = x1 - x0, y1 - y0
            q = ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)
            return 0.0 <= q <= 1.0 and abs((x - x0) * dy - (y - y0) * dx) / math.hypot(dx, dy) < 1.18 * (w0 + (w1 - w0) * q)
        return (math.hypot((x - 29.0) / 11.0, (y - 14.0 - 0.25 * (x - 29.0)) / 7.0) < 1.0                 # eye
                or bar(0.0, 74.0, 0.0, 40.0, 4.4, 2.6) or bar(13.0, 72.0, 5.0, 50.0, 3.6, 2.4)              # the brow
                or bar(31.0, 66.0, 16.0, 40.0, 4.2, 2.6) or bar(50.0, 52.0, 32.0, 34.0, 4.2, 2.6)
                or bar(74.0, 28.0, 50.0, 16.0, 4.6, 2.4) or bar(80.0, 6.0, 48.0, 0.0, 5.0, 2.6)              # the cheeks
                or bar(76.0, -18.0, 46.0, -16.0, 5.0, 2.6) or bar(64.0, -42.0, 42.0, -30.0, 4.6, 2.6)
                or bar(3.0, -24.0, 3.0, -36.0, 2.6, 2.2) or bar(2.0, -37.0, 25.0, -45.0, 2.6, 2.2))              # the mouth

    step, rise = 6.0, 6.0
    for i in range(-14, 15):
        for j in range(-12, 13):
            x, y = step * i, rise * j
            a = abs(x)
            wide = 74.0 * math.sqrt(max(0.0, 1.0 - (y / 70.0) ** 2)) + (6.0 if -40.0 < y < 0.0 else 0.0)
            if a > wide or dark(a, y):
                continue
            muzzle = 20.0 * math.exp(-((a / 26.0) ** 2 + ((y + 26.0) / 19.0) ** 2)) + 8.0 * math.exp(-((a / 10.0) ** 2 + ((y + 4.0) / 24.0) ** 2))
            nose = a < 11.0 and -22.0 < y < -11.0
            z = 40.0 - 0.0060 * (x * x + y * y) + muzzle + (5.0 if nose else 0.0)
            f.plate(h + P(x, y, z), W.unit(NEAR + RIGHT * 0.0104 * x + UP * 0.0104 * y), UP, (5.5, 5.2 if nose else 3.4, 5.6), "nose" if nose else "face")
    for e in (-1.0, 1.0):
        for k in range(9):                                       # the ears, a rim with the dark left in it
            a = -0.5 + 4.1 * k / 8
            v = P(math.cos(a) * e, math.sin(a))
            for g in range(2):
                f.plate(h + P(54.0 * e, 62.0, 16.0) + v * (10.0 + 7.4 * g), W.unit(NEAR + v * 0.2), W.unit(v), (6.0 + 3.4 * g, 4.0, 6.8), "ear")
        for k in range(4):                                       # whiskers
            v = W.unit(P(e, 0.10 - 0.16 * k, 0.35))
            string(f, [h + P(32.0 * e, -24.0 - 4.0 * k, 46.0), h + P(32.0 * e, -24.0 - 4.0 * k, 46.0) + v * 34.0], [2.6, 2.4], 0.95, "whisker", step=11.0)
        paw = P(44.0 * e - 8.0, -106.0, 16.0)                      # the front paws, set down flat
        shell(f, paw, RIGHT, UP, NEAR, 17.0, 12.0, 19.0, 6, 12, "paw", thick=3.0)
        for g in (-1.0, 0.0, 1.0):
            f.plate(paw + P(9.0 * g, -5.0, 21.0), W.unit(NEAR + UP * 0.4), UP, (7.4, 5.0, 11.0), "paw")
    for i in range(10):                                          # the ground
        for j in range(4):
            f.plate(P(-110.0 + 26.0 * i + 12.0 * (j % 2), -122.0, -42.0 + 28.0 * j), UP, RIGHT, (24.0, 5.0, 25.0), "ground")
    for k, (x, z, tall, lean) in enumerate(((-126.0, 6.0, 150.0, -10.0), (-108.0, -30.0, 196.0, -14.0), (-94.0, 38.0, 96.0, -10.0), (-68.0, 48.0, 62.0, -9.0), (-84.0, -40.0, 222.0, 8.0), (-30.0, -44.0, 232.0, -10.0),
                                            (4.0, 50.0, 40.0, 5.0), (22.0, -44.0, 224.0, 12.0), (72.0, 48.0, 78.0, 10.0), (84.0, -38.0, 212.0, 9.0), (100.0, 34.0, 122.0, 12.0), (124.0, -8.0, 172.0, 13.0), (110.0, -34.0, 140.0, -9.0))):
        q0 = None
        n = max(3, int(tall / 12.0))
        for i in range(n + 1):
            q = i / n
            p = P(x + lean * 2.0 * q ** 2, -118.0 + tall * q, z)
            if q0 is not None:
                f.plate((p + q0) / 2, W.unit(NEAR + RIGHT * 0.4 * math.sin(k * 1.7)), p - q0, (9.0 * (1.0 - q) ** 0.6 + 2.6, 3.0, float(np.linalg.norm(p - q0)) * 0.94), "grass")
            q0 = p
    lit(f)
    return f.finish(38.0, heart=ROOM)


def owl_pounce():
    """An owl coming down on a mouse: wings thrown wide and up, seen from in front, the round double dish of a face with two great dark eyes, legs swung forward with every talon spread, and a mouse running below."""
    f = Figure()
    h = P(0.0, 66.0, 8.0)

    def eyes(p):
        x, y = float((p - h) @ RIGHT), float((p - h) @ UP)
        return min(math.hypot(x - 14.0, y - 1.0), math.hypot(x + 14.0, y - 1.0)) < 8.4
    for i in range(-7, 8):                                       # the face, a flat heart of tiles with the eyes open to the sky
        for j in range(-6, 7):
            x, y = 5.6 * i + 2.8 * (j % 2), 6.0 * j
            u = abs(x) - 13.0
            if (math.hypot(u, y) < 21.0 or (abs(x) < 13.0 and -21.0 < y < 13.0)) and not eyes(h + P(x, y)) and not (abs(x) < 4.6 and -14.0 < y < 4.0):
                f.plate(h + P(x, y, 0.010 * -(x * x + y * y)), W.unit(NEAR + RIGHT * 0.012 * x), UP, (5.0, 3.4, 5.4), "face")
    for e in (-1.0, 1.0):
        for k in range(15):                                      # its rim
            a = -1.75 + 3.9 * k / 14
            v = P(math.cos(a) * e, math.sin(a))
            f.plate(h + P(13.0 * e, 0.0, -5.0) + v * 26.0, W.unit(NEAR + v * 0.5), W.unit(np.cross(NEAR, v)), (6.0, 5.0, 6.6), "rim")
    for i in range(3):
        f.plate(h + P(0.0, -1.0 - 6.6 * i, 7.0 + 1.6 * i), W.unit(NEAR + UP * 0.3), UP, (6.4 - 1.8 * i, 5.0, 6.2), "beak")
    body(f, [P(0.0, 38.0, -4.0), P(0.0, 20.0, -4.0), P(0.0, -4.0, -8.0), P(0.0, -30.0, -16.0), P(0.0, -46.0, -24.0)], [20.0, 25.0, 26.0, 18.0, 8.0], [24.0, 31.0, 30.0, 20.0, 9.0], 13, 18, "body")
    for k in range(7):                                           # the tail fanned behind and below
        a = 0.27 * (k - 3)
        v = P(math.sin(a), -math.cos(a), -0.35)
        for g in range(4):
            f.plate(P(0.0, -40.0, -30.0) + W.unit(v) * (10.0 + 10.6 * g), NEAR, W.unit(v), (9.0 + 1.4 * g, 3.0, 9.8), "tail")
    for e in (-1.0, 1.0):                                        # the wings: a bent arm with ten long fingers off it
        arm = [P(24.0 * e, 24.0, -10.0), P(58.0 * e, 52.0, -14.0), P(98.0 * e, 58.0, -16.0)]
        for s in range(13):
            q = (s + 0.5) / 13
            u = q * 2
            j = min(1, int(u))
            p = arm[j] + (arm[j + 1] - arm[j]) * (u - j)
            a = -1.42 + 2.05 * q ** 1.5
            v = W.unit(P(math.cos(a) * e, math.sin(a), -0.10))
            L = 50.0 + 24.0 * q
            n = 6
            for g in range(n):
                f.plate(p + v * (4.0 + L * (g + 0.5) / n), W.unit(NEAR + RIGHT * 0.18 * e), v, (7.4 + 1.6 * math.sin(math.pi * g / n), 3.0, L / n * 0.92), "wing")
        leg = [P(13.0 * e, -26.0, 6.0), P(19.0 * e, -44.0, 16.0), P(18.0 * e, -62.0, 24.0)]
        string(f, leg, [16.0, 12.0, 8.0], 0.95, "leg", step=7.4)
        for a in (-0.95, -0.32, 0.32, 0.95):                     # the talons, spread and hooked
            v = W.unit(P(math.sin(a), -0.55, math.cos(a) * 0.8))
            f.plate(leg[-1] + v * 10.0, W.unit(np.cross(v, np.cross(UP, v))), v, (5.4, 5.0, 11.0), "talon")
            f.plate(leg[-1] + v * 19.0 - UP * 5.0, W.unit(np.cross(W.unit(v - UP), RIGHT)), W.unit(v * 0.5 - UP), (3.6, 3.6, 9.0), "talon")
    c = P(-6.0, -124.0, 28.0)                                     # the mouse, running to the left
    shell(f, c, RIGHT, UP, NEAR, 23.0, 14.0, 14.0, 6, 12, "mouse", thick=2.8)
    hm = c + P(-27.0, 1.0)
    shell(f, hm, RIGHT, UP, NEAR, 11.0, 8.6, 8.0, 5, 10, "mouse", thick=2.4)
    f.plate(hm + P(-12.0, -2.0), RIGHT, UP, (4.0, 4.0, 4.0), "mouse")
    for e in (-1.0, 1.0):
        f.plate(hm + P(6.0, 11.0, 6.0 * e), W.unit(NEAR + RIGHT * 0.3 * e), UP, (10.0, 3.0, 10.0), "mouse")
        for x in (-12.0, 11.0):
            f.plate(c + P(x - 3.0 * e, -12.0, 7.0 * e), NEAR, W.unit(P(-0.5 * e, -1.0)), (4.0, 4.0, 8.0), "mouse")
    string(f, [c + P(20.0, 0.0), c + P(42.0, 6.0), c + P(66.0, -4.0)], [4.0, 3.4, 2.8], 0.95, "mouse", step=7.0)
    for k in range(34):                                          # the ground
        a = k * 2.39996
        d = 13.6 * math.sqrt(k + 0.5)
        if math.hypot(d * math.cos(a) * 1.15 + 8.0, 1.4 * d * math.sin(a) * 0.7 - 20.0) < 30.0:            # bare earth under the mouse, so it shows
            continue
        f.plate(P(0.0, -147.0, 10.0) + RIGHT * math.cos(a) * d * 1.15 + NEAR * math.sin(a) * d * 0.7, UP, RIGHT, (19.0, 5.0, 17.0), "ground")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def turtle_jelly():
    """A sea turtle about to bite a jellyfish: the turtle side on and a little from above, shell in great scutes, one long flipper down and one up, neck out, and the jellyfish a scalloped bell with long trailing arms."""
    f = Figure()
    fwd = W.unit(P(-0.95, 0.30))
    top = W.unit(P(0.27, 0.86, 0.44))
    side = W.unit(np.cross(fwd, top))
    side = side if side @ NEAR > 0 else -side
    c = P(52.0, 14.0)
    for i in range(12):                                          # the shell: a domed oval, its seams left open
        for k in range(-5, 6):
            u, v = (i - 5.5) / 6.0, k / 5.4
            w = 1.0 - 0.10 * u - 0.12 * u * u
            r = math.hypot(u, v / w)
            if r > 1.0:
                continue
            seam = (i in (2, 5, 8) and abs(k) < 4) or (abs(k) == 2 and 0 < i < 11)
            if seam:
                continue
            p = c - fwd * 58.0 * u + side * 44.0 * v + top * 24.0 * math.sqrt(max(0.0, 1.0 - r * r * 0.92))
            f.plate(p, W.unit(top - fwd * 0.75 * u * 0.6 + side * 0.75 * v * 0.8), fwd, (7.4, 4.6, 8.8), "shell")
    for k in range(26):                                          # the rim, and the pale belly under it
        a = TAU * k / 26
        p = c - fwd * 61.0 * math.cos(a) + side * 46.0 * math.sin(a)
        f.plate(p - top * 2.0, W.unit(-fwd * math.cos(a) + side * math.sin(a) + top * 0.6), W.unit(fwd * math.sin(a) + side * math.cos(a)), (9.0, 5.0, 11.4), "rim")
    for i in range(6):
        for k in range(-2, 3):
            u, v = (i - 2.5) / 3.2, k / 2.7
            if math.hypot(u, v) < 1.0:
                f.plate(c - fwd * 52.0 * u + side * 38.0 * v - top * 14.0, top, fwd, (13.0, 3.6, 15.0), "belly")
    neck = c + fwd * 60.0
    body(f, [neck - fwd * 4.0, neck + fwd * 6.0 + top * 2.0, neck + fwd * 13.0 + top * 4.0], [15.0, 14.0, 13.0], [14.0, 13.0, 12.0], 3, 12, "neck", thick=3.0)
    h = neck + fwd * 32.0 + top * 6.0
    o = W.unit(np.cross(NEAR, fwd))
    o = o if o @ UP > 0 else -o
    shell(f, h, fwd, o, NEAR, 21.0, 16.0, 14.0, 8, 14, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ fwd) - 5.0, float((p - h) @ o) - 4.0) < 4.6)
    for g in (1.0, -1.0):                                        # an open beak
        for i in range(2):
            f.plate(h + fwd * (20.0 + 6.0 * i) + o * g * (6.0 - 1.4 * i), W.unit(o * g + fwd * 0.5), W.unit(fwd - o * g * 0.3), (11.0 - 4.0 * i, 4.0, 6.4), "head")

    def flipper(root, tip, wide, bend, n, part="flipper"):
        d = tip - root
        L = float(np.linalg.norm(d))
        d = d / L
        across = W.unit(np.cross(NEAR, d))
        for i in range(n):
            q = (i + 0.5) / n
            w = wide * math.sin(math.pi * (0.20 + 0.72 * q)) ** 0.7
            for e in (-0.5, 0.5):
                f.plate(root + d * L * q + across * (bend * math.sin(math.pi * q) + e * w * 1.02), W.unit(NEAR + across * 0.2 * e), d, (w * 0.96, 3.6, L / n * 0.93), part)
    flipper(c + fwd * 40.0 + side * 30.0 - top * 6.0, P(38.0, -112.0, 44.0), 25.0, 15.0, 11)
    flipper(c + fwd * 40.0 - side * 34.0, P(40.0, 116.0, -44.0), 21.0, 13.0, 10)
    flipper(c - fwd * 50.0 + side * 24.0 - top * 4.0, P(128.0, -36.0, 32.0), 17.0, 5.0, 5)
    flipper(c - fwd * 52.0 - side * 22.0 - top * 2.0, P(136.0, 14.0, -26.0), 15.0, -4.0, 5)
    b = P(-97.0, 24.0)                                          # the jellyfish
    for i in range(6):
        t = math.pi * 0.5 * (i + 0.6) / 6
        r = 31.0 * math.sin(t)
        m = max(5, int(TAU * r / 10.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a)
            f.plate(b + v * r + UP * 29.0 * math.cos(t), W.unit(v * math.sin(t) + UP * math.cos(t)), W.unit(v * math.cos(t) - UP * math.sin(t)), (TAU * r / m * 0.88, 3.0, 7.6), "bell")
    for k in range(9):                                           # trailing threads and four frilled arms
        a = TAU * k / 9
        v = RIGHT * math.cos(a) + NEAR * math.sin(a)
        z = b + v * 27.0
        L = 82.0 + 24.0 * math.sin(k * 2.3)
        string(f, [z - UP * 8.0, z - UP * L * 0.5 + RIGHT * 7.0 * math.sin(k), z - UP * L - RIGHT * 8.0 * math.sin(k * 1.3)], [3.8, 3.2, 2.6], 0.95, "thread", step=10.4)
    for k in range(4):
        a = TAU * (k + 0.4) / 4
        for i in range(7):
            z = b + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * 9.0 - UP * (4.0 + 9.4 * i) + RIGHT * 4.0 * math.sin(i * 1.1 + k)
            f.plate(z, W.unit(RIGHT * math.cos(a + 0.8 * i) + NEAR * math.sin(a + 0.8 * i)), UP, (9.0 - 0.7 * i, 3.0, 8.6), "arm")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "TigerGrass": (tiger_grass, "tall thin grass, and between the blades a broad striped face with small eyes, looking straight at you",
        "It was looking first. Each element is its own plant."),
    "OwlPounce": (owl_pounce, "a broad-winged bird with a flat round face and dark eyes, talons spread, over a small runner on the ground",
        "You would not have heard it either. Each element is its own plant."),
    "TurtleJelly": (turtle_jelly, "a scuted shell on long flippers with its beak open, and just ahead of it a bell trailing threads",
        "Lunch, if it holds still. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
