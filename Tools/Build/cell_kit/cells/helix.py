"""Double Helix: seven great twists climb off the core and lean over to ride its curve, all turning the same way.

The twists are plants (TwinHelix, Tools/Build/subject_figures.py). The world is how such thread is kept: nine drums on
an outer necklace, the thread wound nearly twice round each and hanging slack to the next. The drums are open tubes.
Under them the core is wrapped in the same thread packed for the night, bead after bead, and between the twists drift
short lengths that broke off and still turn.
"""
import math

import numpy as np

import detail as D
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


def bead(w, d, go, dom, other, r=18.0):
    """The drum again, a tenth the size: six staves lying on the ground, and one turn and a half of thread."""
    side = np.cross(d, go)
    c = d * (434 + r)
    w.part = "bead"
    for k in range(6):
        o = d * math.cos(k * math.tau / 6) + go * math.sin(k * math.tau / 6)
        w.add(c + o * r * 0.62, W.frame(side, o), (r * 0.66, 3.4, r * 1.5), dom if k % 2 else other)
    w.part = "wrap"
    w.rod([c + (d * math.cos(a) + go * math.sin(a)) * (r + 4) + side * r * (a / 9.4 - 0.5) for a in np.linspace(0, 9.4, 16)], 5.5, 3, 19, W.BLUE,
          normal=lambda q, c=c: q - c)


def rung(w, at, axis, along, size, a, b):
    """A loose rung: two plates that fit each other, each with its bit of rail."""
    w.part = "rung"
    for m, dom in ((-1, a), (1, b)):
        w.plate(at + along * m * size * 0.30, axis, along, (size * 0.34, 2.8, size * 0.46), dom)
        w.add(at + along * m * size * 0.66, W.frame(W.unit(np.cross(axis, along) + axis * 0.5 * m), along), (4, 4, size * 0.62), W.BLUE)


def packed(w, rng):
    room = D.Room(w)
    lines = D.streams(D.wander(21, 1.5), 0.168, step=0.029, longest=64, shortest=12, seed=6)
    for i, line in enumerate(lines):
        w.part = "string"
        hold = 0
        for k in range(len(line) - 1):
            d = line[k]
            if not room.free(d * 446, 12, 26):
                continue
            go = W.unit(line[k + 1] - d)
            if k % 4 == 1:
                bead(w, d, go, W.TEAMS[(i + hold) % 3], W.TEAMS[(i + hold) % 3] if k % 8 == 1 else W.BLUE)
                hold += 1
            elif k % 4 == 3:
                w.part = "string"
                w.rod([line[k - 1] * 441, line[k] * 436, line[k + 1] * 441], 5, 4, 12, W.BLUE, normal=d)
    room.see()
    strings = 0
    for _ in range(1500):                       # lengths that broke off and still turn: rung after rung round one bent line
        d = W.unit(rng.normal(size=3))
        many = int(rng.integers(6, 12))
        size = rng.uniform(30, 52)
        go = W.unit(rng.normal(size=3))
        go = W.unit(go - d * (go @ d) * 0.7)
        bend = W.unit(np.cross(go, rng.normal(size=3)))
        start = d * rng.uniform(600, 1040)
        at = [start + go * size * 0.62 * k + bend * 0.045 * size * (k - many / 2) ** 2 for k in range(many)]
        if strings == 16 or not all(560 < np.linalg.norm(p) < 1110 and room.free(p, size + 30) for p in at):
            continue
        u, v = W.tangent_pair(go)
        for k, p in enumerate(at):
            a = 0.60 * k
            rung(w, p, go, u * math.cos(a) + v * math.sin(a), size, W.TEAMS[strings % 3], W.TEAMS[(strings + 1) % 3])
        room.see()
        strings += 1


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
    packed(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 18, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "strand": {"pos": [860, 640, 60], "target": [120, 560, 330], "fov": 72},
    "ground": {"pos": [300, 80, 480], "target": [-120, -40, 440], "fov": 84},
    "drum": {"pos": [720, 120, 420], "target": [0, 260, 560], "fov": 78},
    "over": {"azimuth": 70, "elevation": 60, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
}
PARTS = {"nucleus": "Armillary", "membrane": "Veins", "cytoplasm": ("Helix", "streams"), "sky": "Starfield"}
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
