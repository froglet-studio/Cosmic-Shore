"""Inside the green grain of a leaf, where light is made into sugar. Stacks of flat round sacks stand all round the core, each stack open down the
middle, and the middle is lined with what catches the light. Two ramps wind up every stack and reach over to the next, so the whole works is one
sheet, folded. Light falls in from one side in straight lines and stops where it is caught.
"""
import math

import numpy as np

import bodies as B
import detail as D
import ground as G
import world as W

KEY = "lightworks"
SEED = 1779
NAME = "The Light Works"
DESCRIPTION = "You are inside a leaf, where light is made into sugar, and the core is the sugar. Drop down the gold shaft of a stack, slip out between two discs, wind up the ramp and cross the bridge to the next. The light comes from one side."
PARTS = {"nucleus": "Dandelionclock", "membrane": "Crewoftwelve", "cytoplasm": ("Filament", "streams"), "sky": "Cupcakes"}
ORIGIN = {
    "maker": "the leaf, one sheet of skin folded on itself until it holds as much light as it can",
    "today": "the world lays the stacks; the plants on them grow and are eaten like any others",
    "needs": "light that falls from one side, so that what stands in it grows faster than what stands in shade",
}
SACK, RAMP, LIGHT = W.TEAMS
SUN = W.unit([0.62, 0.50, 0.60])
FLOORS = 6


def places():
    """Thirteen stacks, well apart, none square to the light so that every one is lit from the side."""
    rng = np.random.default_rng(SEED)
    best = None
    for _ in range(40):
        spots = D.scatter(rng, 13, 0.84)
        if best is None or len(spots) > len(best):
            best = spots
    return [W.unit(d) for d in best]


STACKS = places()


def seat(i):
    d = STACKS[i]
    x, y = W.tangent_pair(d)
    lean = 0.05 * (x * math.cos(2.4 * i) + y * math.sin(2.4 * i))
    axis = W.unit(d + lean)
    x, y = W.tangent_pair(axis)
    return axis, x, y


def height(i, k):
    """How far out disc `k` of stack `i` lies."""
    return 505 + 12 * math.sin(1.9 * i) + 100 * k


def wide(i, k):
    """Half the width of a disc: small at the foot, full in the middle, a little less at the head."""
    return (118 + 46 * math.sin(math.pi * (0.16 + 0.68 * k / (FLOORS - 1)))) * (1 + 0.10 * math.sin(2.7 * i))


def point(i, a, r, h):
    axis, x, y = seat(i)
    return axis * h + (x * math.cos(a) + y * math.sin(a)) * r


def stack(w, i):
    axis, x, y = seat(i)
    for k in range(FLOORS):
        h, R = height(i, k), wide(i, k)
        turn = 0.35 * k + i
        w.part = "eye"                                             # the light catchers: a gold collar round the shaft, standing proud of the disc
        n = 11
        for j in range(n):
            a = turn + j * math.tau / n
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(axis * h + o * 58, axis, o, (27, 20, 24), LIGHT)
        w.part = "sack"
        bands = 2
        for b in range(bands):
            r = 76 + (R - 76) * (b + 0.5) / bands
            across = (R - 76) / bands * 0.88
            n = max(10, round(math.tau * r / 37))
            for j in range(n):
                a = turn + (j + 0.5 * b) * math.tau / n
                o = x * math.cos(a) + y * math.sin(a)
                w.plate(axis * h + o * r, axis, o, (math.tau * r / n * 0.90, 8, across), SACK)
        w.part = "rim"                                             # the fold where the upper skin becomes the lower
        n = max(12, round(math.tau * (R + 8) / 40))
        w.ring(axis * h, axis, R + 8, 24, 10, n, W.BLUE, face="out")
        if k == FLOORS - 1:
            w.sow(axis * (h + 12) + x * (R * 0.7), axis, W.BED)
            w.sow(axis * (h + 12) - x * (R * 0.7), axis, W.CLIMB)
        else:
            a = 1.7 * k + i
            o = x * math.cos(a) + y * math.sin(a)
            w.sow(axis * (h + 12) + o * (R + 4), W.unit(o + 0.4 * axis), W.LEDGE)
            if k % 2:
                w.sow(axis * (h - 12) - o * (R * 0.75), -axis, W.WATER)


def helix(i, s, t):
    """Ramp `s` of stack `i`, `t` from its foot to its head."""
    h = height(i, 0) - 30 + (100 * (FLOORS - 1) + 40) * t
    k = np.clip((h - height(i, 0)) / 100, 0, FLOORS - 1)
    return point(i, i + s * math.pi + math.tau * 1.6 * t, wide(i, float(k)) + 52, h)


def ramps(w):
    for i in range(len(STACKS)):
        axis, *_ = seat(i)
        for s in (0, 1):
            line = [helix(i, s, t) for t in np.linspace(0, 1, 120)]
            w.part = "ramp"
            w.rod(line, 40, 8, 38, lambda j, n: W.BLUE if j % 7 == 6 else RAMP, normal=lambda c, a=axis: a)
            w.part = "turbine"                                     # small mills that stand on the ramp and wind up what the light let loose
            for t in (0.2, 0.5, 0.8):
                p, go = helix(i, s, t), W.unit(helix(i, s, t + 0.01) - helix(i, s, t - 0.01))
                w.plate(p + axis * 18, go, axis, (7, 7, 20), W.BLUE)
                w.ring(p + axis * 38, axis, 11, 15, 8, 6, RAMP, face="out")


def bridges(w):
    """From the ramp of one stack to the ramp of the next, a slatted deck that rises and twists as it goes."""
    done = 0
    for i, d in enumerate(STACKS):
        near = sorted((j for j in range(len(STACKS)) if j != i), key=lambda j: -float(STACKS[j] @ d))[:4]
        for j in near:
            if j < i and i in sorted((q for q in range(len(STACKS)) if q != j), key=lambda q: -float(STACKS[q] @ STACKS[j]))[:4]:
                continue
            best = min(((np.linalg.norm(helix(i, s, a) - helix(j, q, b)) + 260 * abs(a - (0.25, 0.55, 0.85)[done % 3]), s, a, q, b)
                        for s in (0, 1) for q in (0, 1) for a in np.linspace(0.1, 0.95, 18) for b in np.linspace(0.1, 0.95, 18)))
            _, s, a, q, b = best
            p, e = helix(i, s, a), helix(j, q, b)
            mid = (p + e) / 2
            up = W.unit(mid)
            line = B.bezier([p, mid + up * (40 if done % 2 else -30), e], 40)
            keep = [c for c in line if min(np.linalg.norm(c - p), np.linalg.norm(c - e)) > 34]
            if len(keep) < 6:
                continue
            side = W.unit(np.cross(e - p, up))
            w.part = "bridge"
            for lane in (-1, 0, 1):
                w.rod([c + side * lane * 30 for c in keep], 24, 8, 36, W.BLUE if lane == 0 else RAMP, normal=up)
            done += 1
            if done % 2:
                w.sow(mid - up * 40, -up, W.BASKET)


def light(w):
    """Straight lines from one side, each a row of dashes that ends at the first disc or the core."""
    w.part = "light"
    x, y = W.tangent_pair(SUN)
    discs = [(seat(i)[0], height(i, k), wide(i, k)) for i in range(len(STACKS)) for k in range(FLOORS)]
    n = 50
    for i in range(n):
        r, a = 1060 * math.sqrt((i + 0.5) / n), i * 2.39996
        foot = x * r * math.cos(a) + y * r * math.sin(a)
        go = math.sqrt(1150 ** 2 - r * r)
        while go > -math.sqrt(1150 ** 2 - r * r):
            c = foot + SUN * go
            if np.linalg.norm(c) < 455:
                break
            hit = False
            for axis, h, R in discs:
                q = c - axis * h
                if abs(q @ axis) < 34 and np.linalg.norm(q - axis * (q @ axis)) < R + 24:
                    hit = True
                    break
            if hit:
                break
            w.plate(c, x, SUN, (7, 7, 50), LIGHT)
            go -= 96


def build(w):
    for i in range(len(STACKS)):
        stack(w, i)
    ramps(w)
    bridges(w)
    light(w)


SHOTS = {
    "whole": {"pos": [238, 1034, 489], "target": [158, 315, 177], "fov": 104},          # from the widest opening on the lit side
    "shaft": {"pos": [135, 84, 1078], "target": [62, 39, 495], "fov": 92},
    "between": {"pos": [209, 365, 701], "target": [92, 57, 734], "fov": 88},
    "bridge": {"pos": [279, -75, -709], "target": [-146, 169, -491], "fov": 92},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "Anemone", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Phage", "Mass"), ("Spore", "Space"), ("Wisp", "Space"), ("Copepod", "Time"), ("Salp", "Time"))]
HIVES = []
