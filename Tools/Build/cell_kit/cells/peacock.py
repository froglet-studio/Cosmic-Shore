"""Four living fans stand round the core, each a tail of eyed feathers, over a floor of the feathers they have shed.

Nothing here draws a fan. The fans are plants (Peacock, Tools/Build/author_drawn_flora_assets.py): a tall one, a middle
one and a short stinging one share each seat, one behind the other, and the game grows them feather by feather from
their crystals. The world laid here is only what lies under them: six shed feathers, long enough to skim.
"""
import math

import numpy as np

import world as W

KEY = "peacock"
SEED = 24
NAME = "Peacock"
DESCRIPTION = "Four living fans open their eyes round the core. Slalom the stalks, thread the gaps between the eyes, and skim the great feathers they have shed. The shortest fan stings."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): each feather is a shoot that grows out from the crystal and flowers as an eye",
    "today": "the Peacock species grows exactly this, at this cell's PlantScale; the shed feathers are laid by the world",
    "needs": "a plant that sheds: a feather grazed through at its stalk would drop whole and lie where it falls",
}
SEATS = [W.unit(v) for v in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]
RISE = 452.0


def feather(w, a, b, dom, eye):
    """One shed feather on the great circle between two seats: a neutral quill, barbs curling up on both sides, an eye."""
    side = W.unit(np.cross(a, b))
    span = math.acos(float(np.dot(a, b)))
    lift = lambda y: RISE + 0.0034 * y * y

    def at(t, y):
        """t along the feather in 0..1, y units across it."""
        g = span * (0.20 + 0.60 * t)
        d = (a * math.sin(span - g) + b * math.sin(g)) / math.sin(span)
        return W.unit(d + side * y / RISE) * lift(y), W.unit(d)

    w.part = "quill"
    w.rod([at(t, 0)[0] for t in np.linspace(-0.10, 1.0, 40)], 7, 7, 15, W.BLUE, taper=lambda t: 1.25 - 0.8 * t)
    centre = 0.74
    w.part = "eye"
    along = 0.60 * span * RISE
    for r, n, d in ((14, 7, W.BLUE), (31, 14, eye), (49, 22, W.BLUE)):
        for k in range(n):
            q = (k + 0.5) * math.tau / n
            p, up = at(centre + r * 1.25 * math.cos(q) / along, r * math.sin(q))
            nxt, _ = at(centre + r * 1.25 * math.cos(q + 0.1) / along, r * math.sin(q + 0.1))
            if abs(r * math.sin(q)) > 7:
                w.plate(p, up, nxt - p, (9, 3, math.tau * r * 1.1 / n * 0.8), d)
    w.part = "barb"
    steps = 46
    for k in range(steps):
        t = 0.05 + 0.95 * k / (steps - 1)
        reach = 118 * math.sin(math.pi * min(1, 0.12 + 0.88 * t) ** 0.8) ** 0.7 if t < 0.999 else 26
        for s in (-1, 1):
            line = []
            for y in np.linspace(9, max(24, reach), 8):
                line.append(at(t + y * 0.62 / along, s * y))
            inside = [((((t + y * 0.62 / along) - centre) * along / 1.25) ** 2 + y * y) ** 0.5 for y in np.linspace(9, max(24, reach), 8)]
            pts = [p for (p, _u), q in zip(line, inside) if q > 58]
            if len(pts) > 1 and np.linalg.norm(pts[-1] - pts[0]) > 14:
                w.rod(pts, 7.5, 3, 17, dom, normal=line[0][1], taper=lambda u: 1.0 - 0.45 * u)
            if k % 9 == 4 and len(pts) > 2:
                w.sow(pts[-1] + line[0][1] * 8, line[0][1], W.LEDGE)
        if k % 5 == 2 and abs(t - centre) * along > 70:
            p, up = at(t, 0)
            w.sow(p + up * 9, up, W.BED)


def build(w):
    k = 0
    for i in range(4):
        for j in range(i + 1, 4):
            team = (0, 1, 2, 2, 1, 0)[k]           # facing pairs of feathers wear one colour
            a, b = (SEATS[i], SEATS[j]) if k % 2 else (SEATS[j], SEATS[i])
            feather(w, a, b, W.TEAMS[team], W.TEAMS[(team + 1) % 3])
            k += 1
    for d in SEATS:
        faces = W.unit(np.cross(d, [0, 1, 0]))      # the way a fan turns itself (PhyllotacticFlora.AcrossAxis)
        for off, kind in ((-34, W.WATER), (0, W.BASKET), (34, W.CLIMB)):
            w.sow(d * RISE + faces * off, d, kind)


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 14, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 48},
    "fan": {"pos": [1010, 330, -420], "target": [330, 420, 330], "fov": 66},
    "eyes": {"pos": [640, 900, 260], "target": [330, 420, 420], "fov": 74},
    "skim": {"pos": [640, -60, 330], "target": [150, 120, 560], "fov": 76},
}
FLORA = [
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 4, "sites": W.WATER, "scale": 6.6},
    {"species": "Peacock", "element": "Time", "count": 4, "cap": 4, "sites": W.BASKET, "scale": 6.4},
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 4, "sites": W.CLIMB, "scale": 4.4},
    {"species": "Rosette", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.3},
    {"species": "RockJasmine", "element": "Space", "count": 10, "cap": 16, "sites": W.BED, "scale": 3.0},
    {"species": "StarMoss", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.1},
    {"species": "PixieCup", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plume", "Time"), ("Plume", "Space"), ("Ray", "Time"), ("Wisp", "Space"), ("Glasscud", "Time"), ("Weaver", "Mass"))]
HIVES = []
