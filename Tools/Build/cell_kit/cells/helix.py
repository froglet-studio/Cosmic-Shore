"""Double Helix: seven great twists climb off the core and lean over to ride its curve, all turning the same way.

The twists are plants (TwinHelix, Tools/Build/subject_figures.py). The world is how such thread is kept: nine drums on
an outer necklace, the thread wound nearly twice round each and hanging slack to the next. The drums are open tubes.
"""
import math

import numpy as np

import world as W

KEY = "helix"
SEED = 17
NAME = "Double Helix"
DESCRIPTION = "Seven great twists lean over the core and turn with it. Take either strand, change over by the rungs, or shoot the open drums that the long thread is wound on."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): two strands climb round one line, and half of each rung grows from either",
    "today": "the TwinHelix species grows the twists at this cell's PlantScale; the drums and their thread are laid by the world",
    "needs": "a plant that copies itself: a finished twist that opens down the middle and grows each half whole again",
}
# where the twists stand: the seven of many tries that leave the most room between them (300 u) when each leans east
FEET = [W.unit(np.array(d)) for d in ((-0.610, 0.788, 0.086), (0.798, 0.174, -0.577), (0.027, -0.657, -0.754), (-0.090, -0.863, 0.497),
                                      (0.174, 0.754, 0.633), (-0.620, 0.461, -0.634), (-0.435, -0.877, -0.206))]


def drum(w, c, axis, dom, other, R=74.0, H=112.0):
    """Eight staves round an open middle, a collar at each end, and a thread wound on it one and three quarter times."""
    z = W.unit(axis)
    u, v = W.tangent_pair(z)
    out = lambda a: u * math.cos(a) + v * math.sin(a)
    w.part = "drum"
    for k in range(8):
        a = k * math.tau / 8
        for h in (-1, 1):
            w.add(c + out(a) * R + z * h * 0.26 * H, W.frame(z, out(a)), (38, 5, H * 0.44), dom if (k % 2) == (h > 0) else other)
            b = a + math.tau / 16
            w.add(c + out(b) * (R + 9) + z * h * (H / 2 + 7), W.frame(np.cross(z, out(b)), z), (26, 4, 48), W.BLUE)
    w.part = "thread"
    p = [c + out(a) * (R + 16) + z * H * (0.64 * a / (1.75 * math.tau) - 0.32) for a in np.linspace(0, 1.75 * math.tau, 46)]
    w.rod(p, 12, 7, 19, W.BLUE, normal=lambda q: q - c)
    w.sow(c + W.unit(c) * (R + 22), W.unit(c), W.LEDGE)
    return p[0], p[-1]


def build(w):
    n, spots = 9, []
    for i in range(n):
        a = i * math.tau / n
        lat = 0.72 * math.sin(2 * a + 0.4)
        spots.append(np.array([math.cos(lat) * math.cos(a), math.sin(lat), math.cos(lat) * math.sin(a)]) * (1010 + 35 * math.sin(3 * a)))
    ends = []
    for i in range(n):
        on = W.unit(spots[(i + 1) % n] - spots[i - 1])
        ends.append(drum(w, spots[i], W.unit(np.cross(spots[i], on)) + 0.4 * on, W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]))
    w.part = "link"
    for i in range(n):                          # the slack thread sags in toward the twists
        a, b = ends[i][1], ends[(i + 1) % n][0]
        ra, rb = np.linalg.norm(a), np.linalg.norm(b)
        w.rod([W.unit(a * (1 - t) + b * t) * (ra * (1 - t) + rb * t - 70 * math.sin(math.pi * t) + 26 * math.sin(3 * math.tau * t))
               for t in np.linspace(0.04, 0.96, 40)], 8, 6, 22, W.BLUE, normal=lambda q: q)
    for d in FEET:
        w.sow(d * 424, d, W.WATER)
    k = 0
    for d in W.fibonacci(60):                   # the ground clear of their feet
        if max(d @ f for f in FEET) < 0.93:
            w.sow(d * 420, d, W.BED if k % 2 else W.CLIMB)
            k += 1


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 18, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "strand": {"pos": [860, 640, 60], "target": [120, 560, 330], "fov": 72},
    "drum": {"pos": [720, 120, 420], "target": [0, 260, 560], "fov": 78},
    "over": {"azimuth": 70, "elevation": 60, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
}
FLORA = [
    {"species": "TwinHelix", "element": "Time", "count": 7, "cap": 7, "sites": W.WATER, "scale": 5.0},
    {"species": "Fiddlehead", "element": "Space", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 1.8},
    {"species": "Fiddlehead", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.5},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.6},
    {"species": "Haircap", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.8},
    {"species": "GlacierMouse", "element": "Mass", "count": 6, "cap": 10, "sites": W.CLIMB, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tadpole", "Time"), ("Tadpole", "Space"), ("Spore", "Time"), ("Spore", "Charge"), ("Plume", "Time"), ("Copepod", "Mass"))]
HIVES = []
