#!/usr/bin/env python3
"""Three shapes against a full moon: an owl on a bough, a wolf on a hill and a cat on a wall (FigureFlora).

    python3 Tools/Build/moonlit_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from found_stone_figures import facing, inside
from primer_figures import smooth
from wild_figures import ROOM
import world as W

np = W.np


def mirrored(half):
    """Close a shape drawn from its top middle down its right side to its bottom middle."""
    return half + [(-a, b) for a, b in half[-2:0:-1]]


def moon(f, shapes, middle, big=104.0, islands=(), step=7.6, gone=lambda p: False):
    """A round moon, a little domed, with `shapes` cut right through it. An island is a round piece left standing in a cut, and `gone(p)` leaves out more of its face without a wall."""
    n, u, v = facing(0.10)
    middle = np.array(middle, float)
    dome = lambda p: 26.0 * math.sqrt(max(0.0, 1.0 - float((p - middle) @ (p - middle)) / (big * 1.02) ** 2)) - 22.0
    at = lambda p, h=0.0: u * p[0] + v * p[1] + n * (dome(p) + h)
    away = lambda s, p: float(np.hypot(s[:, 0] - p[0], s[:, 1] - p[1]).min())
    open_at = lambda p: any(inside(s, p) for s in shapes)
    k = int(big / step) + 1
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            p = middle + np.array([i, j]) * step
            w = p - middle
            if np.hypot(*w) > big - 3.0 or gone(p) or open_at(p) or min(away(s, p) for s in shapes) < 2.4:
                continue
            f.plate(at(p), W.unit(n + (u * w[0] + v * w[1]) * 0.26 / big * 1.0), v, (step * 0.95, 3.4, step * 0.95), "moon")
    m = round(TAU * big / 9.4)
    for i in range(m):          # the limb of the moon
        a = i * TAU / m
        p = middle + np.array([math.cos(a), math.sin(a)]) * big
        o = u * math.cos(a) + v * math.sin(a)
        for h in (-3.0, -12.0):
            f.plate(at(p, h), o, n, (9.6, 4.0, 9.2), "limb")
    best = None
    walls = []
    for s in shapes:          # the walls of the cuts
        run = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(s, axis=0).T))])
        m = round(run[-1] / 8.0)
        go = lambda q: np.array([np.interp(q, run, s[:, 0]), np.interp(q, run, s[:, 1])])
        for i in range(m):
            a, c, b = (go(run[-1] * (i + q) / m) for q in (0.03, 0.5, 0.97))
            if np.hypot(*(c - middle)) > big + 2.0 or gone(c) or any(inside(o, c) for o in shapes if o is not s):
                continue
            d = W.unit(u * (b - a)[0] + v * (b - a)[1])
            for h in (1.0, -8.0):
                walls.append((at(c, h), np.cross(d, n), d, (9.2, 3.0, float(np.hypot(*(b - a))) * 1.05)))
    near = min(range(len(walls)), key=lambda i: float(np.linalg.norm(walls[i][0])))
    for i, w in enumerate(walls):
        f.plate(*w, "cut", root=i == near)
    for x, y, r in islands:
        m = max(5, round(TAU * r / 6.6))
        for i in range(m):
            a = i * TAU / m
            p = np.array([x + r * math.cos(a), y + r * math.sin(a)])
            f.plate(at(p), n, W.unit(-u * math.sin(a) + v * math.cos(a)), (5.6, 5.0, TAU * r / m * 0.98), "eye")
    return f.finish(13.0, heart=ROOM)


def who_goes_there():
    """An owl on a bough against a full moon: the moon is a round domed shield, and the owl is cut clean out of it, two ear tufts, two round eyes left bright, broad shoulders and a short tail hanging below the bough it sits on. The crystal is in its breast."""
    owl = smooth(mirrored([(0.0, 50.0), (10.0, 53.0), (26.0, 72.0), (28.0, 50.0), (29.0, 34.0), (23.0, 20.0), (30.0, 4.0), (31.0, -20.0), (24.0, -40.0), (12.0, -46.0), (10.0, -70.0), (0.0, -72.0)]), passes=1)
    bough = smooth([(118.0, -26.0), (70.0, -38.0), (30.0, -40.0), (-30.0, -46.0), (-58.0, -40.0), (-78.0, -26.0), (-74.0, -40.0), (-62.0, -52.0), (-30.0, -58.0), (34.0, -53.0), (72.0, -54.0), (120.0, -46.0)], passes=1)
    twig = smooth([(54.0, -40.0), (66.0, -22.0), (84.0, -8.0), (72.0, -26.0), (66.0, -42.0)], passes=1)
    return moon(Figure(), [owl, bough, twig], (4.0, 4.0), islands=((-13.0, 38.0, 8.0), (13.0, 38.0, 8.0)))


def the_long_note():
    """A wolf on a hill, howling at the moon it stands against: the hill and the wolf are cut out of the moon in one piece, the wolf sitting upright with its throat stretched, its muzzle straight up and a little open, its ears flat back and its tail along the ground. The crystal is in its chest."""
    wolf = smooth([(-46.0, 92.0), (-24.0, 78.0), (-9.0, 67.0), (20.0, 70.0), (10.0, 50.0), (13.0, 32.0), (30.0, 8.0), (42.0, -20.0), (45.0, -44.0), (64.0, -48.0), (82.0, -34.0), (90.0, -42.0), (76.0, -66.0), (-22.0, -66.0), (-26.0, -50.0), (-15.0, -44.0), (-16.0, -14.0), (-26.0, 10.0), (-20.0, 36.0), (-30.0, 54.0), (-56.0, 70.0), (-34.0, 73.0)], passes=1)
    hill = smooth([(-130.0, -86.0), (-70.0, -66.0), (-20.0, -52.0), (30.0, -50.0), (80.0, -60.0), (130.0, -84.0), (130.0, -140.0), (-130.0, -140.0)], passes=2)
    return moon(Figure(), [wolf, hill], (0.0, 6.0))


def nobodys_cat():
    """A cat sitting on a wall with its back to you, looking at the full moon: cut clean out of the moon, two pointed ears, round shoulders, wide haunches, the top of the wall under it and its tail hanging down over the stones with a curl at the end. The crystal is between its shoulders."""
    cat = smooth(mirrored([(0.0, 58.0), (10.0, 60.0), (25.0, 80.0), (27.0, 54.0), (28.0, 38.0), (18.0, 24.0), (28.0, 2.0), (38.0, -24.0), (38.0, -52.0), (0.0, -52.0)]), passes=1)
    wall = np.array([(-130.0, -46.0), (130.0, -46.0), (130.0, -62.0), (-130.0, -62.0), (-130.0, -46.0)])
    line = smooth([(20.0, -48.0), (24.0, -66.0), (22.0, -84.0), (8.0, -92.0), (-6.0, -84.0), (-4.0, -72.0)], closed=False, passes=2)
    side = np.gradient(line, axis=0)
    side = np.stack([-side[:, 1], side[:, 0]], 1) / np.hypot(side[:, 0], side[:, 1])[:, None]
    tail = np.concatenate([line + side * 6.0, (line - side * 6.0)[::-1], (line + side * 6.0)[:1]])
    return moon(Figure(), [cat, wall, tail], (0.0, 4.0), big=108.0)


SPECIES = {
    "WhoGoesThere": (who_goes_there, "a round domed moon with an owl on a bough cut clean out of it, two ear tufts and two bright round eyes",
        "It heard you long before you saw it. Each element is its own plant."),
    "TheLongNote": (the_long_note, "a round domed moon with a hill and a sitting wolf cut out of it, muzzle straight up",
        "It is not sad. It is asking who else is out here. Each element is its own plant."),
    "NobodysCat": (nobodys_cat, "a round domed moon with a cat seen from behind cut clean out of it, sitting on a wall with its tail hanging down",
        "It lets several people think it is theirs. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
