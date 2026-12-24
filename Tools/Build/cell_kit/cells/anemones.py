"""Eight anemones on fluted columns, their living crowns open over the mouths, joined by a reef of ridges to skim.

The tentacles are plants (Anemone, Tools/Build/author_drawn_flora_assets.py), a wide pale crown and a short stinging one
at each mouth. The world is what does not sway: columns, mouths and the ridges between their feet.
"""
import math

import numpy as np

import world as W

KEY = "anemones"
SEED = 8
NAME = "Anemones"
DESCRIPTION = "Eight anemones hold their crowns open. Ring the tentacles, drop between them onto the mouth, and climb out before the short ones sting."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): each tentacle is a shoot that grew from the crystal in the mouth",
    "today": "the Anemone species grows the crowns at this cell's PlantScale; columns and ridges are laid by the world",
    "needs": "a plant whose foot thickens as its crown grows, so the column is grown too",
}
CORNERS = [W.unit(np.array([a, b, c], float)) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
TOP = 640.0


def column(w, d, dom, accent, turn):
    u, v = W.tangent_pair(d)
    pole = lambda a: u * math.cos(a) + v * math.sin(a)
    # a waisted column: a spread foot, a narrow middle, a wide lip
    radius = lambda t: 62 + 62 * (1 - t) ** 3 + 40 * t ** 4
    w.part = "column"
    n = 18
    for k in range(n):
        a = turn + k * math.tau / n + 0.0
        flute = 1.0 if k % 2 else 0.88
        pts = [d * (426 + (TOP - 426) * t) + pole(a + 0.35 * t) * radius(t) * flute for t in np.linspace(0, 1, 16)]
        w.rod(pts, 15, 5, 19, accent if k % 6 == 0 else dom, normal=lambda p, d=d: W.unit(p - d * float(np.dot(p, d))),
              taper=lambda t: 0.95 + 0.35 * abs(2 * t - 1) ** 2)
        if k % 6 == 3:
            w.sow(pts[-3] + pole(a + 0.3) * 12, W.unit(pole(a + 0.3) + d * 0.4), W.CLIMB)
    w.part = "lip"
    w.ring(d * (TOP + 9), d, 107, 13, 6, 34, W.BLUE, face="axis")
    w.part = "mouth"                    # a dished disc of radial panes, open in the middle
    for ring, (r, m) in enumerate(((86, 26), (66, 20), (48, 14))):
        for k in range(m):
            o = pole(turn + (k + ring * 0.5) * math.tau / m)
            w.plate(d * (TOP + 2 - ring * 9) + o * r, W.unit(d - o * 0.45), W.unit(o + d * 0.45), (math.tau * r / m * 0.66, 3, 15),
                    accent if ring == 1 else dom)


def ridge(w, a, b, dom):
    """A low wall of overlapping scales on the great circle between two feet."""
    side = W.unit(np.cross(a, b))
    span = math.acos(float(np.dot(a, b)))
    w.part = "ridge"
    n = 34
    for k in range(n):
        t = 0.21 + 0.58 * k / (n - 1)
        g = span * t
        d = W.unit((a * math.sin(span - g) + b * math.sin(g)) / math.sin(span))
        along = W.unit(np.cross(side, d))
        swell = math.sin(math.pi * k / (n - 1))
        wave = 20 * math.sin(k * 0.55)
        for row in (-1, 0, 1):
            tall = 13 + (26 if row == 0 else 12) * swell
            at = d * (430 + tall / 2) + side * (wave + row * 17)
            w.plate(at, W.unit(along + side * 0.5 * row), W.unit(d + side * row * 0.4), (13, 3, tall), W.BLUE if row == 0 else dom)
        if k % 6 == 3:
            s = 1 if k % 12 == 3 else -1
            w.sow(d * 436 + side * (wave + s * 46), d, W.BED)


def build(w):
    for i, d in enumerate(CORNERS):
        # two anemones to a team, and the pair on one long diagonal neutral, so the teams hold the same
        team = (W.BLUE, 0, 1, 2, 0, 1, 2, W.BLUE)[i]
        body = W.BLUE if i in (0, 7) else W.TEAMS[team]
        column(w, d, body, W.BLUE if body != W.BLUE else W.GOLD if i else W.RUBY, i * 0.7)
        w.sow(d * (TOP - 6), d, W.WATER)
        w.sow(d * (TOP + 10), d, W.BASKET)
    k = 0
    for i in range(8):
        for j in range(i + 1, 8):
            if np.dot(CORNERS[i], CORNERS[j]) > 0.3:
                ridge(w, CORNERS[i], CORNERS[j], W.TEAMS[k % 3])
                k += 1


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 20, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "crown": {"pos": [900, 640, 150], "target": [420, 420, 420], "fov": 64},
    "mouth": {"pos": [640, 700, 560], "target": [350, 350, 350], "fov": 74},
    "reef": {"pos": [120, 330, 720], "target": [430, 250, 330], "fov": 80},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 8, "cap": 8, "sites": W.WATER, "scale": 6.0},
    {"species": "Anemone", "element": "Charge", "count": 8, "cap": 8, "sites": W.BASKET, "scale": 3.6},
    {"species": "Coral", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.1},
    {"species": "Rosette", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.2},
    {"species": "VeilLantern", "element": "Time", "count": 12, "cap": 18, "sites": W.CLIMB, "scale": 3.6},
    {"species": "GiantKelp", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 3.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plume", "Time"), ("Salp", "Time"), ("Copepod", "Space"), ("Glasscud", "Time"),
    ("Nettle", "Space"), ("Ray", "Time"))]
HIVES = []
