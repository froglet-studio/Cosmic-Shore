"""Sundews as tall as a wood: paddles of leaf, each a brush of stalks, and every stalk holding up one drop.

The drops are glue. A leaf that has caught something bends its stalks in, the outer ones first, and then folds over it.
One leaf in four here has caught something, so the wood shows the whole of the closing, from an open sun to a shut fist.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "sundews"
SEED = 433
NAME = "Sundews"
DESCRIPTION = "Leaves like suns, every ray tipped with a bright drop. Fly under the open paddles, brush along a wall of drops, and look into the ones that have already closed."
ORIGIN = {
    "maker": "living plants on ground too poor to feed them, so they learned to hold what lands",
    "today": "Flytrap closes on what comes near; nothing in the game holds on slowly",
    "needs": "a plant whose stalks lean toward a trail that lingers, and let go of one that keeps moving",
}
PLANTS = T.spread(9, 89, jitter=0.35)
LEAVES = [(k, i) for k in range(9) for i in range(6)]
SHUT = {(k, i): (0.0, 0.0, 0.35, 0.0, 0.9, 0.15)[(i + k) % 6] for k, i in LEAVES}
DOMS = T.share([1.0 + 0.01 * k for k in range(9)])


def drop(w, c, g, size, dom):
    """Three facets round the tip: a bead with a point."""
    x, y = W.tangent_pair(g)
    for i in range(3):
        a = i * math.tau / 3
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(c + g * size * 0.35 + o * size * 0.30, o + g * 0.25, g, (size * 0.72, size * 0.34, size * 1.05), dom)


def paddle(w, c, up, go, R, shut, dom, k):
    """The blade: a dished disc on its stalk's end, brushed all over with tentacles, longest at the rim."""
    side = np.cross(up, go)
    dew = T.after(dom)
    w.part = "blade"
    curl = lambda rr: up * (0.30 + 0.9 * shut) * rr * rr / R      # the dish deepens as it shuts
    for i, (rr, n) in enumerate(((0.0, 1), (0.42, 6), (0.84, 12))):
        for j in range(n):
            a = (j + 0.5 * (i % 2)) * math.tau / n
            o = go * math.cos(a) + side * math.sin(a)
            slope = 2 * (0.30 + 0.9 * shut) * rr
            w.plate(c + o * rr * R + curl(rr * R), W.unit(up - o * slope), o + up * slope, (R * 0.40, 7, R * 0.38), dom)
    for i, (rr, n, L) in enumerate(((0.0, 1, 34), (0.40, 6, 44), (0.70, 10, 58), (1.02, 18, 96))):
        for j in range(n):
            a = (j + 0.25 * i) * math.tau / n
            o = go * math.cos(a) + side * math.sin(a)
            bend = shut * (1.25 if i == 3 else 0.8)
            g0 = W.unit(up * (1.15 - 0.95 * rr) + o * (1.35 * rr) * (1 - 0.9 * bend))
            p0 = c + o * rr * R + curl(rr * R) + g0 * 4
            pts = [p0 + g0 * L * t + (up * 0.30 - o * 1.0) * bend * L * 0.55 * t * t for t in np.linspace(0, 1, 4)]
            w.part = "stalk"
            for m in range(2 if L > 50 else 1):
                q0, q1 = (pts[0], pts[1]) if m == 0 and L > 50 else (pts[1], pts[3]) if L > 50 else (pts[0], pts[3])
                w.add((q0 + q1) / 2, W.frame(q1 - q0, o), (6.5 - 2 * m, 5.5 - 1.5 * m, np.linalg.norm(q1 - q0) * 0.92), dom)
            w.part = "dew"
            drop(w, pts[3], W.unit(pts[3] - pts[2]), 19 if i == 3 else 14, W.BLUE if (i * 5 + j + k) % 17 == 0 else dew)


def plant(w, d, k, dom):
    s = (1.0, 0.92, 1.06)[k % 3]
    n = 6
    for i in range(n):
        o = T.round_about(d, i * 2.39996 + k)
        high = i / n                                            # old leaves low and out, young ones high and close
        L, rise = (330 - 120 * high) * s, (190 + 370 * high) * s
        path = [d * (T.FLOOR + 6 + rise * (1 - (1 - t) ** 1.7)) + o * (22 + L * t ** 1.25) for t in np.linspace(0, 1, 12)]
        w.part = "petiole"
        w.rod(path, 17 * s, 11 * s, 32, dom, normal=lambda p: W.unit(d + o * 0.2), fill=0.93, taper=lambda t: 1.2 - 0.45 * t)
        for j in range(2, 11, 2):                               # a few short hairs down the stalk
            g = W.unit(path[j] - path[j - 1])
            h = W.unit(np.cross(g, d)) * (1 if j % 4 else -1)
            w.plate(path[j] + h * 20, d, h + g * 0.4, (4.5, 4, 26), dom)
        shut = SHUT[(k, i)]
        R = (74 - 14 * high) * s
        up = W.unit(d * 0.85 - o * 0.55)
        go = W.unit(o - up * np.dot(o, up))
        paddle(w, path[-1] + go * R * 0.95, up, go, R, shut, dom, k + i)
        if i % 2 == 0:
            w.sow(path[-1] + go * R - up * 16, -up, W.LEDGE)
    # the flower stalk, coiled at the top, with its buds along one side
    o = T.round_about(d, k * 1.3 + 0.7)
    base = [d * (T.FLOOR + 4 + 560 * s * t) for t in np.linspace(0, 1, 9)]
    coil = [base[-1] + d * 54 * math.sin(a) * (1 - a / 9) + o * 54 * (1 - math.cos(a) * (1 - a / 9)) for a in np.linspace(0.25, 6.6, 18)]
    w.part = "scape"
    w.rod(base + coil, 11, 10, 27, T.after(dom, 2), normal=np.cross(d, o), taper=lambda t: 1.2 - 0.6 * t)
    for j in range(1, 17, 3):
        q = np.cross(d, o) * (1 if j % 2 else -1)
        w.part = "bud"
        for i in range(3):
            g = W.unit(q + T.round_about(q, i * math.tau / 3) * 0.7)
            w.plate(coil[j] + q * 8 + g * 13, g + q * -0.5, g, (12, 4, 22), T.after(dom, 2))
    w.part = "rosette"                                          # last year's leaves, flat on the ground
    for i in range(9):
        o = T.round_about(d, i * math.tau / 9 + k)
        w.plate(T.ground(d, o, 74, 8), W.unit(d - o * 0.1), o, (27, 6, 92), T.after(dom, 2) if i % 3 == 0 else dom)
    for i in range(5):
        b = T.ground(d, T.round_about(d, i * math.tau / 5 + k), 178, 2)
        w.sow(b, b, W.BED)


def build(w):
    for k, d in enumerate(PLANTS):
        plant(w, d, k, DOMS[k])
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, dew=W.TEAMS[2], bud=W.TEAMS[2], blade=W.TEAMS[0], petiole=W.TEAMS[0], stalk=W.TEAMS[1], rosette=W.TEAMS[1], scape=W.TEAMS[1])


D0 = PLANTS[2]
A0 = 2.39996 * 3 + 2
O0 = T.round_about(D0, A0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "paddle": {"pos": (D0 * 960 + O0 * 60).tolist(), "target": (D0 * 780 + O0 * 330).tolist(), "fov": 88},
    "under": {"pos": (D0 * 560 + O0 * 190).tolist(), "target": (D0 * 860 + O0 * 260).tolist(), "fov": 92},
    "wood": {"pos": (W.unit(D0 + O0 * 0.55) * 800).tolist(), "target": (D0 * 740).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Bigmantis", "membrane": "Riceterraces", "cytoplasm": ("Longstare", "even"), "sky": "Giraffes"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 20, "cap": 28, "sites": W.BED, "scale": 1.0},
    {"species": "CottonGrass", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "Flytrap", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "Cattail", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Horsefly", "Time"), ("Horsefly", "Charge"), ("Firefly", "Time"), ("Firefly", "Mass"), ("TreeFrog", "Space"), ("Butterfly", "Time"), ("Mantid", "Mass"))]
HIVES = [("Bee Hive", "Time")]
