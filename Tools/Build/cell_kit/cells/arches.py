"""Fins of stone round the core, worn through by wind into arches, with balanced rocks between them.

The rock is one solid drawn as courses, each a level line of the stone. A course is one height above the core, and its
colour and its hardness belong to that height, so a band can be followed by eye from one arch to the next across open
air, as it can in a canyon. Hard courses stand proud and soft ones are cut back.
"""
import functools
import math

import numpy as np

import land
import world as W

KEY = "arches"
SEED = 113
NAME = "Arches"
DESCRIPTION = "Fins of banded stone, worn through by the wind. Thread the arches one after another, slip between a fin and the balanced rocks beside it, and follow one band of colour right round the core."
ORIGIN = {
    "maker": "one bed of rock laid down course by course, then eaten through by grazers that took the soft courses first",
    "today": "grazers eat standing mass and leave shielded mass alone (ECOSYSTEM 16.2), so what is hard to eat is what stays",
    "needs": "mass that is slower to eat the longer it has stood, so old beds outlast new ones and a wall is worn into arches",
}
LOW, COURSE, HIGH = 440.0, 25.0, 1120.0
J, R, G, N = W.JADE, W.RUBY, W.GOLD, W.BLUE
# the beds, from the core up: (team, how far the wind has left it proud of its neighbours)
BEDS = ((J, 0), (J, -4), (N, 9), (R, 1), (R, -5), (R, -2), (G, 3), (N, 11), (G, -3), (J, 0), (J, -6), (R, 2), (N, 9), (G, 0), (G, -5),
        (G, -2), (J, 3), (N, 11), (R, -1), (R, -5), (G, 1), (N, 9), (J, -2), (J, -5), (R, 1), (N, 10), (G, -2), (G, 0))


class Fin:
    """A wall of rock along an arc through `mid`, `long` units to each side. holes: (place along it, height, half width, half height)."""

    def __init__(self, mid, along, long, top, thick, holes, k):
        self.m = W.unit(mid)
        self.a = W.unit(np.asarray(along, float) - self.m * (self.m @ np.asarray(along, float)))
        self.c = np.cross(self.m, self.a)
        self.long, self.top, self.thick, self.holes, self.k = long, top, thick, holes, k

    def ground(self, D):
        """(units along, units across) of directions, measured at 600 out."""
        up = D @ self.m
        x = np.arctan2(D @ self.a, up) * 600
        y = np.arcsin(np.clip(D @ self.c, -1, 1)) * 600 - 46 * np.sin(x / 190 + self.k)
        return x, np.where(up > 0.05, y, 1e4)

    def depth(self, D, r):
        x, y = self.ground(D)
        q = np.abs(x) / self.long
        crest = self.top - 210 * q ** 3 - 26 * np.sin(x / 47 + 2 * self.k) - 34 * np.sin(x / 103 + self.k)
        thick = self.thick * (1 - 0.32 * (r - LOW) / (HIGH - LOW)) + 58 * math.exp(-(r - LOW) / 45)
        s = np.minimum(np.minimum(thick - np.abs(y) * r / 600, crest - r), (self.long - np.abs(x)) * r / 600)
        for x0, h, wide, tall in self.holes:
            u, v = (x - x0) * r / 600 / wide, (r - h) / tall
            s = np.minimum(s, (np.sqrt(u * u + v * v) - 1) * min(wide, tall))
        return s


FINS = [Fin((1, 0.15, 0.35), (0.1, 1, 0.1), 520, 1030, 40, ((-60, 640, 165, 235), (300, 590, 105, 130)), 0),
        Fin((-0.2, 0.25, 1), (1, 0.5, 0), 470, 960, 38, ((40, 610, 175, 220),), 1),
        Fin((-0.75, 0.8, 0.0), (0.2, 0.2, 1), 540, 1040, 42, ((-190, 600, 120, 160), (140, 660, 170, 240)), 2),
        Fin((-0.75, -0.65, 0.45), (0.5, -0.5, 0.3), 450, 980, 38, ((0, 630, 170, 225),), 3),
        Fin((0.15, -1, -0.25), (1, 0.1, -0.6), 520, 1010, 40, ((-250, 580, 105, 135), (90, 640, 170, 230)), 4),
        Fin((0.1, 0.35, -1), (1, 0.8, 0.2), 500, 1020, 40, ((-40, 650, 180, 240), (315, 580, 95, 120)), 5)]


SWELL = land.noise(SEED + 1, 5.0)


@functools.lru_cache(1)
def pillars():
    """[(direction, top of the shaft, waist, reach of the capstone)] of the balanced rocks, wherever no fin stands."""
    out = []
    D = W.fibonacci(420)
    room = np.min([np.maximum(np.abs(f.ground(D)[1]) - 40, np.abs(f.ground(D)[0]) - f.long) for f in FINS], axis=0)
    for i in np.argsort(-room):
        if room[i] > 95 and all(math.acos(float(np.clip(D[i] @ p[0], -1, 1))) * 600 > 185 for p in out):
            k = len(out)
            out.append((D[i], 640 + 150 * abs(math.sin(k * 1.7)), 22 + 8 * abs(math.sin(k * 2.9)), 46 + 16 * abs(math.sin(k * 4.1))))
    return out[:22]


def depth(D, r):
    """How deep in the stone each direction is at height r, in units; above nought is inside."""
    s = np.max([f.depth(D, r) for f in FINS], axis=0)
    if r < 540:
        s = np.maximum(s, 446 + 52 * SWELL(D) - r)              # the floor itself rises in low broad steps
    for d, top, waist, cap in pillars():
        far = np.arccos(np.clip(D @ d, -1, 1)) * r
        if r < top:
            wide = waist + 8 * math.sin(r / 31 + top) + 44 * math.exp(-(r - LOW) / 40)
        else:
            q = (r - top) / (1.5 * cap)
            wide = cap * math.sqrt(max(0.0, 1 - (2 * q - 0.75) ** 2 / 1.6)) if q < 1 else -99
        s = np.maximum(s, wide - far)
    return s


def build(w):
    rubble(w)
    V, _F = land.ball()
    grit = land.noise(SEED, 15.0)
    grain = grit(V)
    heights = np.arange(LOW, HIGH, COURSE)
    for i, r in enumerate(heights):
        dom, proud = BEDS[i % len(BEDS)]
        w.part = "course"
        for run in land.lines(depth(V, r) + proud + 5 * grain, 0.0):
            if land.span(run) * r < 60:
                continue
            n = max(4, round(land.span(run) * r / 40))
            mid, go, L = land.even(run, n)
            for k in range(n):
                w.plate(mid[k] * r, np.cross(go[k], mid[k]), go[k], (COURSE * 0.82, 8 if proud > 5 else 5, L[k] * r * 0.88), dom)
        w.part = "tread"                                   # the tops of ledges and the undersides of arches
        D = W.fibonacci(round(4 * math.pi * r * r / 38 ** 2))
        here = depth(D, r) + proud
        for step, shut in ((COURSE, "top"), (-COURSE, "roof")):
            if r + step < LOW:
                continue
            over = depth(D, r + step) + BEDS[(i + (1 if step > 0 else -1)) % len(BEDS)][1]
            bare = (here > 9) & (over < -4)
            for d, room in zip(D[bare], np.minimum(here, -over)[bare]):
                side = min(28.0, 14 + 1.1 * room)
                w.plate(d * (r + step * 0.36), d, W.tangent_pair(d)[0], (side, 4, side), W.BLUE if step > 0 else dom)
                if w.rng.random() < 0.16:
                    w.sow(d * (r + step * 0.44) + d * math.copysign(5, step), d * math.copysign(1, step),
                          W.WATER if step < 0 else W.CLIMB if r > 800 else W.LEDGE)
    w.part = "cap"
    for d, _top, _waist, _cap in pillars():
        r = max(r for r in heights if depth(d[None], r)[0] > 6)
        w.plate(d * (r + COURSE * 0.55), d, W.tangent_pair(d)[0], (30, 5, 30), W.BLUE)


def rubble(w):
    """Blocks that fell out of the arches, lying under each where they broke."""
    w.part = "rubble"
    for f in FINS:
        for x0, h, wide, tall in f.holes:
            for _ in range(16):
                x, y = x0 + w.rng.normal() * 0.5 * wide, 62 + 75 * abs(w.rng.normal())
                y = y if w.rng.random() < 0.5 else -y
                d = spot(f, x, y, 1.0)
                side = 9 + 17 * w.rng.random() ** 2
                w.add(d * (max(446 + 52 * float(SWELL(d)), 436) + 14 + side * 0.6), W.frame(w.rng.normal(size=3), w.rng.normal(size=3)), (side, side * 0.8, side * 1.3),
                      W.BLUE if w.rng.random() < 0.3 else W.TEAMS[int(w.rng.integers(3))])


def spot(f, x, y, h):
    """A place by a fin: x along it, y across it (both as at 600 out), h from the centre."""
    y = y + 46 * math.sin(x / 190 + f.k)
    b = y / 600
    return ((f.m * math.cos(x / 600) + f.a * math.sin(x / 600)) * math.cos(b) + f.c * math.sin(b)) * h


def view(k, x, y, h, x2, y2, h2, fov=78):
    a = spot(FINS[k], x, y, h)
    return {"pos": a.tolist(), "target": spot(FINS[k], x2, y2, h2).tolist(), "fov": fov, "up": W.unit(a).tolist()}


SHOTS = {
    "whole": {"azimuth": 0, "elevation": -25, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "arch": view(0, -330, 330, 640, 0, 0, 660, 80),
    "window": view(2, 150, -230, 640, 130, 60, 680, 84),
    "rocks": view(4, 330, -250, 760, -100, 90, 640, 80),
}
PARTS = {"nucleus": "Cactus", "membrane": "Deeptime", "cytoplasm": ("Drought", "streams"), "sky": "Moonrise"}
FLORA = [
    {"species": "Ocotillo", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Coral", "element": "Time", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 1.3},
    {"species": "RockJasmine", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 2.6},
    {"species": "Llareta", "element": "Time", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.4},
    {"species": "DragonTree", "element": "Space", "count": 5, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "MapLichen", "element": "Mass", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Tendril", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.6},
    {"species": "BeardLichen", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Space"), ("Tern", "Time"), ("Glasscud", "Mass"), ("FrilledLizard", "Time"), ("Deathstalker", "Charge"), ("Silkmoth", "Time"))]
HIVES = []
