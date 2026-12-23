"""Three crests of living feathers, each one row standing on a scaled ridge from pole to pole, every feather bowing north.

The feathers are plants (Quill, Tools/Build/author_drawn_flora_assets.py). A tall one stands on the ridge and a shorter
one leans out either side of it, so each crest opens like a cockatoo's. The world is the skin they grow from.
"""
import math

import numpy as np

import world as W

KEY = "plumes"
SEED = 13
NAME = "Plumes"
DESCRIPTION = "Three crests of living feathers bow round the core. Surf a vane from quill to tip, or slalom the row from one feather to the next. The smallest feathers sting."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): each feather is one shoot, its barbs opening in pairs as it climbs",
    "today": "the Quill species grows the feathers at this cell's PlantScale; the scaled ridges are laid by the world",
    "needs": "plants that seed along a line, each beside its parent, so one feather becomes a crest (births now scatter)",
}
RISE = 440.0


def seat(turn, lat):
    """Out from the core, north along the ridge, and across it."""
    d = np.array([math.cos(lat) * math.cos(turn), math.sin(lat), math.cos(lat) * math.sin(turn)])
    north = np.array([-math.sin(lat) * math.cos(turn), math.cos(lat), -math.sin(lat) * math.sin(turn)])
    return d, north, np.cross(north, d)


def ridge(w, turn, dom, accent):
    """A long lens of overlapping scales, five rows wide in its middle, raised along its spine."""
    n = 54
    for k in range(n):
        t = k / (n - 1)
        lat = -1.18 + 2.36 * t
        d, north, side = seat(turn, lat)
        swell = math.sin(math.pi * t) ** 0.6
        w.part = "spine"
        if k % 6 != 3:                  # a gap in the spine where each tall feather stands
            w.plate(d * (RISE - 4 + 10 * swell), W.unit(d - north * 0.35), W.unit(north + d * 0.35), (13, 4, 17), W.BLUE)
        w.part = "scale"
        for row in (1, 2, 3):
            if row * 27 > 112 * swell:
                continue
            for s in (-1, 1):
                lift = RISE - 7 * row * swell
                at = W.unit(d * RISE + side * s * row * 27 * (0.5 + 0.5 * swell) + north * (row % 2) * 9) * lift
                up = W.unit(at)
                w.plate(at, W.unit(up - north * 0.42), W.unit(north + up * 0.42 + side * s * 0.25), (20, 3, 22),
                        accent if (k + row) % 9 == 0 else dom)
    w.part = "tail"                     # each ridge ends in three bare quills laid along the ground
    for end in (-1, 1):
        for q in (-1, 0, 1):
            pts = []
            for t in np.linspace(0, 1, 9):
                d, _n, side = seat(turn, end * (1.20 + 0.20 * t))
                pts.append(W.unit(d + side * q * 0.10 * t) * (RISE + 40 * t * t))
            w.rod(pts, 5, 5, 15, W.BLUE if q else accent, taper=lambda t: 1.3 - 0.9 * t)


def build(w):
    for i in range(3):
        turn = i * math.tau / 3 + 0.3
        ridge(w, turn, W.TEAMS[i], W.TEAMS[(i + 1) % 3])
        for k in range(9):
            lat = -1.18 + 2.36 * (3 + 6 * k) / 53
            d, north, side = seat(turn, lat)
            tall = 2 <= k <= 6
            w.sow(d * (RISE + 4), W.unit(d - north * 0.28), W.WATER if tall else W.BASKET)
            for s in (-1, 1):
                if k % 2 == 1:
                    w.sow(d * (RISE - 4) + side * s * 44, W.unit(d + side * s * 0.75 - north * 0.2), W.BASKET)
                elif 0 < k < 8:
                    w.sow(d * (RISE - 4) + side * s * 50, W.unit(d + side * s * 1.3 - north * 0.2), W.CLIMB)
                w.sow(W.unit(d * RISE + side * s * 92 + north * 20) * (RISE - 2), d, W.BED)


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 16, "radius": 1010, "distance": 0.72, "centreOrigin": True, "fov": 48},
    "crest": {"pos": [980, 120, 760], "target": [420, 180, 130], "fov": 62},
    "row": {"pos": [560, -420, 250], "target": [560, 260, 170], "fov": 78},
    "vane": {"pos": [690, 330, 60], "target": [520, 520, 170], "fov": 80},
}
FLORA = [
    {"species": "Quill", "element": "Space", "count": 15, "cap": 15, "sites": W.WATER, "scale": 4.3},
    {"species": "Quill", "element": "Time", "count": 36, "cap": 36, "sites": W.BASKET, "scale": 3.4},
    {"species": "Quill", "element": "Charge", "count": 18, "cap": 18, "sites": W.CLIMB, "scale": 2.0},
    {"species": "Haircap", "element": "Time", "count": 16, "cap": 22, "sites": W.BED, "scale": 1.4},
    {"species": "Saxifrage", "element": "Space", "count": 12, "cap": 16, "sites": W.BED, "scale": 2.4},
    {"species": "Rosette", "element": "Mass", "count": 6, "cap": 10, "sites": W.BED, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Swift", "Space"), ("Tern", "Time"), ("Heron", "Space"), ("Wisp", "Time"), ("Plume", "Mass"))]
HIVES = []
