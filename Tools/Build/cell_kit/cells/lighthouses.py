"""Eight lights on a night sea, each with two beams wide enough to fly down.

The sea is one swell, rolling a single way, and its crests break where they climb the skerries. On every skerry a banded tower stands,
its stair winding up the outside to a gallery and a lamp. The beams are staves of light and rings that widen as they go.
"""
import functools
import math

import numpy as np

import land
import detail
import world as W

KEY = "lighthouses"
SEED = 337
NAME = "Eight Lights"
DESCRIPTION = "Banded towers stand on a rolling night sea and throw beams wide enough to fly down. Take the stair round a tower to its lamp, and leave along the light."
ORIGIN = {
    "maker": "colonies of lamp bearers, one on another's shoulders, the oldest at the foot",
    "today": "a colony spreads and never stacks, and light is not mass (ECOSYSTEM 41.3.3)",
    "needs": "a colony that prefers the highest place there is, and motes that settle along a ray",
}
TOWERS = W.fibonacci(8)
HIGH = [800, 700, 860, 740, 820, 690, 850, 760]                  # where each lamp stands
TURN = [0.3, 1.4, 2.3, 0.9, 2.9, 0.1, 1.9, 2.5]


def stand(i):
    d = TOWERS[i]
    u, v = W.tangent_pair(d)
    a = u * math.cos(TURN[i]) + v * math.sin(TURN[i])
    return d, a, np.cross(d, a)


def tower(w, i):
    d, a, b = stand(i)
    top = HIGH[i]
    team, second = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
    foot = 474
    rows = round((top - 40 - foot) / 25)

    def girth(t):
        return 31 + 33 * (1 - t) ** 2.2
    w.part = "tower"
    for r in range(rows):
        t = (r + 0.5) / rows
        h, R = foot + (top - 40 - foot) * t, girth(t)
        m = 10
        for k in range(m):
            g = math.tau * (k + 0.5 * (r % 2)) / m
            o = a * math.cos(g) + b * math.sin(g)
            own = (r // 3) % 2 == 0 if i % 2 else (k * 2 - r) % 10 < 5    # half the towers in hoops, half in a winding stripe
            w.plate(d * h + o * R, o, d, (2 * math.pi * R / m * 0.90, 8, 23), team if own else second)
    w.part = "stair"
    steps = rows * 4
    for s in range(steps):
        t = (s + 0.5) / steps
        g = s * 0.34
        o = a * math.cos(g) + b * math.sin(g)
        w.plate(d * (foot + (top - 46 - foot) * t) + o * (girth(t) + 19), d, o, (13, 4, 20), W.BLUE)
    w.part = "lamp"
    for k in range(16):                                          # gallery and rail
        g = math.tau * k / 16
        o, q = a * math.cos(g) + b * math.sin(g), b * math.cos(g) - a * math.sin(g)
        w.plate(d * (top - 34) + o * 48, d, q, (24, 6, 17), second)
        w.plate(d * (top - 14) + o * 60, o, q, (5, 4, 21), W.BLUE)
    for k in range(8):                                           # glazing bars and a pointed cap
        g = math.tau * (k + 0.5) / 8
        o, q = a * math.cos(g) + b * math.sin(g), b * math.cos(g) - a * math.sin(g)
        w.rod([d * (top - 28) + o * 33, d * (top + 30) + o * 33], 5, 5, 60, W.BLUE)
        w.plate(d * (top + 45) + o * 25, W.unit(o * 0.75 + d), W.unit(d * 0.75 - o), (22, 6, 40), team)
        w.plate(d * (top + 71) + o * 6, o, d, (6, 5, 18), team)
    w.sow(d * (top - 26) + a * 50, d, W.BASKET)


def beams(w, i):
    d, a, b = stand(i)
    top = HIGH[i] + 2
    w.part = "beam"
    far = 0.86 * math.sqrt(1110 ** 2 - top ** 2)
    team = W.TEAMS[(i + 2) % 3]
    for s in (1, -1):
        def ray(x, g, wide=1.0):
            R = (20 + 0.155 * x) * wide
            return d * top + a * s * x + (b * math.cos(g) + d * math.sin(g)) * R
        for k in range(10):
            g = math.tau * k / 10
            start = 66 if k % 2 else 130
            n = round((far - start) / 74)
            for j in range(n):
                x0, x1 = start + (far - start) * j / n, start + (far - start) * (j + 0.90) / n
                p, q = ray(x0, g), ray(x1, g)
                m = (p + q) / 2
                w.plate(m, W.unit(m - d * top - a * s * (x0 + x1) / 2), q - p, (6 + 0.018 * x0, 4, np.linalg.norm(q - p)), team if k % 2 else W.BLUE)
        for x in np.arange(120, far, 118):
            m = 14
            for k in range(m):
                g = math.tau * (k + 0.5) / m
                p = ray(x, g, 1.16)
                w.plate(p, W.unit(p - d * top - a * s * x), d * math.cos(g) - b * math.sin(g), (12 + x * 0.02, 5, math.tau * (20 + 0.155 * x) * 1.16 / m * 0.80), team)


def sea(w):
    V, _F = land.ball()
    axis = W.unit(np.array([0.2, 0.5, 0.84]))
    wobble = land.noise(SEED, 3.2)(V) * 0.16 + land.noise(SEED + 1, 8.0)(V) * 0.045
    phase = np.arccos(np.clip(V @ axis, -1, 1)) + wobble
    near = np.arccos(np.clip(V @ TOWERS.T, -1, 1)).min(1)
    gap = 0.118
    count = int(math.pi / gap)
    for j in range(1, count + 1):
        for part, off, wide, lift, tilt in (("crest", 0.0, 19, 40, 0.85), ("back", 0.034, 21, 20, 0.55), ("trough", 0.064, 24, 4, 0.0)):
            field = phase - j * gap - off
            w.part = part
            for run in land.lines(field, 0.0, where=near > 0.34):
                if land.span(run) < 0.16:
                    continue
                C, G, L = land.even(run, max(3, round(land.span(run) * 450 / 45)))
                for k, (c, g, l) in enumerate(zip(C, G, L)):
                    roll = W.unit(axis - c * (axis @ c)) if abs(axis @ c) < 0.999 else W.tangent_pair(c)[0]
                    h = 447 + lift * (0.72 + 0.28 * math.sin(0.55 * k + j))
                    w.plate(c * h, W.unit(c + tilt * roll * (1 if part == "crest" else -1)), g, (wide, 5, l * h * 0.93), W.TEAMS[1] if part == "crest" else W.BLUE if part == "back" else W.TEAMS[0])
                    if part == "trough" and (k + 5 * j) % 23 == 0:
                        w.sow(c * 458, c, W.WATER)
    w.part = "skerry"
    rng = np.random.default_rng(SEED)
    for i in range(8):
        d, a, b = stand(i)
        for ring, (R, h, m) in enumerate(((112, 478, 9), (86, 496, 8), (140, 462, 13))):
            for k in range(m):
                g = math.tau * (k + 0.5 * ring) / m + 0.1 * rng.normal()
                o = a * math.cos(g) + b * math.sin(g)
                p = d * h + o * R
                w.plate(p, W.unit(d + 0.75 * o + 0.18 * rng.normal(size=3)), o, (math.tau * R / m * 0.62, 15, 30), W.TEAMS[2])
                if ring == 2 and k % 3 == 0:
                    w.sow(p + d * 9, W.unit(d + 0.5 * o), (W.LEDGE, W.BED, W.CLIMB)[(k // 3) % 3])


@functools.lru_cache(1)
def moorings():
    rng = np.random.default_rng(SEED + 5)
    out = []
    while len(out) < 11:
        d = W.unit(rng.normal(size=3))
        if (TOWERS @ d).max() < math.cos(0.30) and all(d @ q < math.cos(0.42) for q in out):
            out.append(d)
    return out


def boats(w):
    """Small boats running before the swell, two sails each."""
    axis = W.unit(np.array([0.2, 0.5, 0.84]))
    for i, d in enumerate(moorings()):
        a = W.unit(axis - d * (axis @ d))
        b = np.cross(d, a)
        c = d * 498
        team = W.TEAMS[i % 3]
        w.part = "hull"
        for s in (-1, 1):
            for k in range(4):
                x = (k - 1.5) * 21
                y = 15 * math.cos((k - 1.2) * 0.62)
                w.plate(c + a * x + b * s * y, W.unit(b * s - 0.5 * d), a - b * s * 0.35 * (k - 1.2) / 1.5, (17, 5, 20), team)
        w.part = "sail"
        w.rod([c, c + d * 122], 5, 5, 62, W.BLUE)
        for r in range(6):
            wide = 50 * (1 - r / 6.4)
            w.plate(c + d * (24 + 17 * r) - a * (wide / 2 + 5), W.unit(b + 0.25 * a), d, (wide, 4, 15.5), W.TEAMS[(i + 1) % 3])
            if r < 5:
                wide = 38 * (1 - r / 5.4)
                w.plate(c + d * (22 + 17 * r) + a * (wide / 2 + 6), W.unit(b - 0.25 * a), d, (wide, 4, 15.5), team)


def build(w):
    for i in range(8):
        tower(w, i)
        beams(w, i)
    boats(w)
    sea(w)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, beam=W.TEAMS[2], lamp=W.TEAMS[2], tower=W.TEAMS[1], skerry=W.TEAMS[1], hull=W.TEAMS[1], sail=W.TEAMS[1], trough=W.TEAMS[0], crest=W.TEAMS[0])


def at(i, x, y, z, tx, ty, tz, fov=84):
    d, a, b = stand(i)
    o = d * HIGH[i]
    return {"pos": (o + a * x + b * y + d * z).tolist(), "target": (o + a * tx + b * ty + d * tz).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "tower": at(0, 130, 250, -120, 0, 0, -90),
    "beam": at(2, 480, 0, 0, 0, 0, 0, 88),
    "lamp": at(4, -90, 170, 90, 60, 0, 0),
    "sea": at(6, 210, 260, -300, -40, -60, -180),
}
PARTS = {"nucleus": "Anchors", "membrane": "Rocklight", "cytoplasm": ("Gull", "streams"), "sky": "Tallships"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Coral", "element": "Time", "count": 10, "cap": 14, "sites": W.WATER, "scale": 1.2},
    {"species": "RockJasmine", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.6},
    {"species": "Anemone", "element": "Charge", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tern", "Time", 6), ("Koi", "Time", 4), ("Ray", "Mass", 3), ("Swift", "Charge", 4), ("Copepod", "Space", 5), ("Silkmoth", "Time", 3))]
HIVES = []
