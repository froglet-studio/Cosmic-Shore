#!/usr/bin/env python3
"""A barrel-shaped protein with a light inside, a town of ants cut open and the lattice of ice (FigureFlora).

    python3 Tools/Build/thread_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from anatomy_figures import bar
from flora_figure import TAU, Figure
from orbit_figures import globe
from primer_figures import F, X, Y, ribbon, smooth, spot
from small_figures import cord
from wild_figures import ROOM
import world as W

np = W.np


def rounded(points, passes=3):
    """A smooth line through space, by cutting corners."""
    p = np.array(points, float)
    for _ in range(passes):
        a, b = p[:-1], p[1:]
        mid = np.empty((2 * len(a), 3))
        mid[0::2], mid[1::2] = a * 0.75 + b * 0.25, a * 0.25 + b * 0.75
        p = np.concatenate([p[:1], mid, p[-1:]])
    return p


def glow_in_a_can():
    """The protein that makes a jellyfish glow, as it is drawn on every poster: eleven flat arrows standing in a ring to make a can, each a little slanted and joined to the next by a loop at the top or the bottom, and one coil down the middle that carries the light. The crystal is where the light is."""
    f = Figure()
    n, r, high = 11, 40.0, 49.0
    up = W.unit(Y + F * 0.22)
    e1 = X
    e2 = np.cross(up, e1)

    def at(a, h, q=r):
        return (e1 * math.cos(a) + e2 * math.sin(a)) * q + up * h
    slant = 0.62
    for k in range(n):
        a0 = TAU * k / n + 0.15
        s = 1.0 if k % 2 == 0 else -1.0          # one up, the next down
        m = 9
        for i in range(m):
            h = s * (-high + 2 * high * (i + 0.5) / m)
            a = a0 + slant * h / (2 * high)
            d = W.unit(at(a + slant * s * 0.05, h + s * high * 0.1) - at(a, h))
            o = e1 * math.cos(a) + e2 * math.sin(a)
            wide = 11.0 if i < m - 2 else (17.0 if i == m - 2 else 8.0)          # the last two make the arrowhead
            f.plate(at(a, h), W.unit(o - d * float(o @ d)), d, (wide, 3.2, 2 * high / m * 0.98), "strand", root=(i == m // 2 and k % 3 == 0))
        b0 = TAU * (k + 1) / n + 0.15
        if k < n - 1:          # the loop over to the next
            a, b = a0 + slant * s / 2, b0 + slant * s / 2
            cord(f, rounded([at(a, s * (high + 0.5)), at(a, s * (high + 14.0), r + 2.0), at(b, s * (high + 14.0), r + 2.0), at(b, s * (high - 1.0))]), 3.4, 3.4, "loop", step=6.0, toward=lambda p: W.unit(p - up * float(p @ up)))
    coil = []          # the coil up the middle, broken where the light is
    for t in np.linspace(-1.0, 1.0, 400):
        h = 47.0 * t
        coil.append(at(h * TAU / 19.0, h, 14.5))
    cord(f, np.array(coil), 8.6, 2.8, "coil", step=7.6, toward=lambda p: W.unit(p - up * float(p @ up)), root=True)
    for e in (-1.0, 1.0):          # and tied to the wall at each end
        end = coil[0] if e < 0 else coil[-1]
        o = W.unit(end - up * float(end @ up))
        cord(f, rounded([end + up * e * 4.0, end + up * e * 12.0 + o * 8.0, end + o * 24.0 + up * e * 6.0]), 3.4, 3.4, "loop", step=6.0, toward=lambda p: up)
    return f.finish(13.0, heart=ROOM)


def town_below():
    """A town of ants, cut open like the drawings in a child's encyclopedia: a little hill with a hole in its top, a line of ground with a tuft of grass and an ant on either side, one crooked shaft going down, and side passages that each end in a round-roofed, flat-floored room, some with eggs in rows, some with crumbs. The crystal is in the deepest and largest room, the queen's."""
    f = Figure()
    deep = (-9.0, 0.0, 9.0)

    def room(u, v, half, tall, gap, root=False):
        line = []
        for q in np.linspace(0, TAU, 160, endpoint=True):
            x, y = math.cos(q), math.sin(q)
            line.append((u + half * x, v + (tall if y > 0 else tall * 0.55) * math.copysign(abs(y) ** (1.0 if y > 0 else 0.6), y)))
        line = np.array(line)
        first = root
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        n = round(run[-1] / 7.8)
        for i in range(n):
            a, m, b = (np.array([np.interp(run[-1] * (i + q) / n, run, line[:, c]) for c in (0, 1)]) for q in (0.04, 0.5, 0.96))
            if any(math.hypot(m[0] - g[0], m[1] - g[1]) < 7.2 for g in gap):          # the way in
                continue
            d = X * (b - a)[0] + Y * (b - a)[1]
            for z in deep:
                f.plate(spot(m[0], m[1], z), np.cross(W.unit(d), F), W.unit(d), (8.4, 3.6, float(np.linalg.norm(d)) * 1.04), "room", root=first)
                first = False

    def passage(points, half=6.4, cut=()):
        line = smooth(points, closed=False, passes=3)
        d = np.gradient(line, axis=0)
        d = d / np.linalg.norm(d, axis=1)[:, None]
        for s in (-1.0, 1.0):
            side = line + np.stack([-d[:, 1], d[:, 0]], axis=1) * half * s
            run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(side, axis=0), axis=1))])
            n = max(1, round(run[-1] / 7.8))
            for i in range(n):
                a, m, b = (np.array([np.interp(run[-1] * (i + q) / n, run, side[:, c]) for c in (0, 1)]) for q in (0.04, 0.5, 0.96))
                if any(math.hypot(m[0] - g[0], m[1] - g[1]) < 6.6 for g in cut):
                    continue
                e = X * (b - a)[0] + Y * (b - a)[1]
                for z in deep[::2]:
                    f.plate(spot(m[0], m[1], z * 0.55), np.cross(W.unit(e), F), W.unit(e), (9.4, 3.0, float(np.linalg.norm(e)) * 1.04), "passage")
    # the queen's room, with the crystal; the rest hang above it
    room(0.0, -4.0, 36.0, 24.0, [(12.0, 18.0)], root=True)
    shaft = [(12.0, 22.0), (18.0, 44.0), (4.0, 66.0), (10.0, 92.0), (2.0, 118.0)]
    west, east, high = (4.5, 62.0), (17.0, 47.0), (9.0, 90.0)
    passage(shaft, cut=[(-2.0, 66.0), (23.0, 43.0), (15.0, 91.0)])
    passage([(-4.0, 65.0), (-18.0, 58.0), (-26.0, 50.0)])
    room(-54.0, 42.0, 27.0, 15.0, [(-29.0, 49.0)])
    passage([(24.0, 43.0), (34.0, 40.0), (42.0, 36.0)])
    room(69.0, 28.0, 26.0, 15.0, [(45.0, 34.0)])
    passage([(17.0, 90.0), (30.0, 84.0), (38.0, 82.0)])
    room(62.0, 76.0, 23.0, 13.0, [(40.5, 81.0)])
    for u in (-70.0, -61.0, -52.0, -43.0):          # eggs in rows
        for z in (-4.0, 5.0):
            f.plate(spot(u, 38.6, z), Y, X, (5.0, 6.4, 6.6), "egg")
    for u, y in ((54.0, 72.4), (63.0, 72.4), (72.0, 72.4), (58.0, 79.0), (67.0, 79.0)):          # crumbs
        f.plate(spot(u, y, 1.0), F, W.unit(X + Y * 0.3), (5.6, 6.0, 5.6), "crumb")
    for u in (56.0, 66.0, 76.0):
        f.plate(spot(u, 24.6, 0.0), Y, F, (6.0, 6.6, 14.0), "grub")
    for s in (-1, 1):          # the hill and the ground
        ribbon(f, smooth([(2.0 + s * 8.0, 121.0), (2.0 + s * 16.0, 119.0), (2.0 + s * 30.0, 104.0), (2.0 + s * 44.0, 99.0), (2.0 + s * 100.0, 99.0)], closed=False, passes=2), deep, 8.4, 4.4, "ground", step=8.6)
        for i, u in enumerate((86.0, 91.0, 96.0)):          # a tuft of grass at each end
            for j in range(4):
                lean = 0.16 * (i - 1) * (1 + 0.6 * j)
                f.plate(spot(2.0 + s * u + (i - 1) * 0.9 * j * j, 105.4 + 7.2 * j, 5.0 * (i - 1)), F, W.unit(Y + X * lean), (3.2 - 0.6 * j, 2.2, 7.0), "grass")
    # two ants out of doors: three beads, six bent legs and two feelers each
    def ant(u, v, along, foot, z=0.0):
        d = W.unit(spot(*along))
        n = W.unit(Y * abs(along[0]) + X * (-along[1]) * math.copysign(1.0, along[0]))
        c = spot(u, v, z) + n * foot
        for q, (at, long, tall) in enumerate(((-12.0, 12.6, 8.6), (0.0, 8.0, 5.4), (9.6, 8.4, 7.4))):
            for w in (-1.0, 1.0):
                f.plate(c + d * at + F * w * tall * 0.27, F, d, (tall, tall * 0.5, long * 0.94), "ant")
            f.plate(c + d * at + n * (tall * 0.5 + 0.9), n, d, (tall * 0.6, 1.6, long * 0.66), "ant")
        for k, reach in enumerate((-9.0, 0.0, 8.0)):
            for w in (-1.0, 1.0):
                knee = c + d * reach * 0.75 + F * w * 9.0 + n * 3.0
                f.plate((c + d * reach * 0.2 + F * w * 3.6 + knee) / 2, n, W.unit(knee - c - d * reach * 0.2 - F * w * 3.6), (1.6, 1.6, 6.4), "ant leg")
                toe = c + d * reach * 1.25 + F * w * 12.0 - n * foot * 0.8
                f.plate((knee + toe) / 2, W.unit(F * w + n * 0.2), W.unit(toe - knee), (1.6, 1.6, float(np.linalg.norm(toe - knee)) * 0.9), "ant leg")
        for w in (-1.0, 1.0):
            f.plate(c + d * 17.0 + n * 4.6 + F * w * 3.4, n, W.unit(d + n * 0.7 + F * w * 0.3), (1.4, 1.4, 7.6), "feeler")
    ant(-62.0, 101.5, (1.0, 0.0), 8.0)
    ant(66.0, 101.5, (-1.0, 0.0), 8.0)
    return f.finish(13.0, heart=ROOM)


def six_by_six():
    """Ice, as it is inside: every ball holds on to four others, and together they make six-sided tunnels, one beside another like a honeycomb, two storeys deep. That is why a snowflake has six arms. You can fly down any of the tunnels; the crystal is in the middle one."""
    f = Figure()
    bond = 33.0
    ahead = W.unit(F * 0.98 + X * 0.10 - Y * 0.16)          # a little off the line of sight, so that the depth shows
    right = W.unit(X - ahead * float(X @ ahead))
    up = np.cross(ahead, right)
    if float(up @ Y) < 0:
        up = -up
    flat, rise = bond * 0.943, bond / 3
    centres = [(0.0, 0.0)] + [(math.sqrt(3) * flat * math.cos(k * TAU / 6), math.sqrt(3) * flat * math.sin(k * TAU / 6)) for k in range(6)]
    atoms = {}
    for cu, cv in centres:
        for k in range(6):
            a = TAU * (k + 0.5) / 6
            u, v = cu + flat * math.cos(a), cv + flat * math.sin(a)
            hit = [q for q in atoms if math.hypot(q[0] - u, q[1] - v) < 1.0]
            if not hit:
                atoms[(u, v)] = k % 2
    balls = {}
    storey = rise + bond
    for (u, v), odd in atoms.items():
        for z in (0, 1):          # the second storey is the mirror of the first
            h = (storey / 2) * (1 if z else -1) + (rise / 2) * (1 if odd else -1) * (1 if z else -1)
            balls[(u, v, z)] = right * u + up * v + ahead * h
    for q, (key, c) in enumerate(sorted(balls.items(), key=lambda e: float(np.linalg.norm(e[1])))):
        globe(f, c, 5.8, "ball", up=up, root=(q < 6))
    keys = list(balls)
    for i, p in enumerate(keys):
        for q in keys[i + 1:]:
            d = balls[q] - balls[p]
            if float(np.linalg.norm(d)) < bond * 1.12:
                e = W.unit(d)
                bar(f, balls[p] + e * 7.8, balls[q] - e * 7.8, 3.8, 3.8, "bond", step=9.0)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "GlowInACan": (glow_in_a_can, "eleven flat arrows standing in a ring like the staves of a barrel, loops joining them top and bottom, and one coil down the middle",
        "Take away the can and the light goes out. Each element is its own plant."),
    "TownBelow": (town_below, "a little hill with a hole in it, a crooked shaft beneath, and side passages to round-roofed rooms with eggs and crumbs",
        "Nobody drew the plans. Nobody has ever got lost. Each element is its own plant."),
    "SixBySix": (six_by_six, "small balls joined by short rods into six-sided tunnels side by side, two storeys deep",
        "The reason a snowflake never has five arms. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
