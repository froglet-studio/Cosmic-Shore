"""Curtains: six folded lights stand in two rings round the poles of the core, and its field lines arch between them.

The curtains are plants (Aurora, Tools/Build/subject_figures.py), each with a gate at its crystal. The world is what
hangs them there: twelve lines of the core's field from one ring over the middle to the other, hoops where they cross,
and a stack of rings over each pole. What lights a curtain winds down those lines in corkscrews. The core is sea ice,
cracked into floes with their edges pushed up, and the green light comes off it.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "curtains"
SEED = 17
NAME = "Curtains"
DESCRIPTION = "Six curtains of light hang round two poles. Ride along a fold, cut through the gate at its foot, and take a field line over the middle to the other ring."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): a runner winds over the ground and every joint of it sends up a ribbon of light",
    "today": "the Aurora species grows the curtains at this cell's PlantScale; the field lines and hoops are laid by the world",
    "needs": "a plant that sways: a wave that runs along the curtain, so its folds travel",
}
Y = np.array([0.0, 1, 0])
LAT = 0.78                      # where the rings of curtains stand


def field_line(w, lon, reach, dom, wide, step=30):
    """One line of the core's field: up from the tops of one ring, out over the middle, and down to the other."""
    e = np.array([math.cos(lon), 0, math.sin(lon)])
    end = 0.52 if reach > 900 else 0.40     # a short line stops before it reaches the curtains' face
    p = W.resample(np.array([(e * math.cos(a) + Y * math.sin(a)) * reach * math.cos(a) ** 2 for a in np.linspace(-end, end, 200)]), step)
    side = np.cross(e, Y)
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]
        near_end = abs(2 * i / (len(p) - 2) - 1)
        w.add((a + b) / 2, W.frame(b - a, np.cross(side, W.unit(b - a))), (wide * (1.3 - 0.7 * near_end), 3.2, np.linalg.norm(b - a) * 0.74), dom)


def ice(w, rng):
    """Floes: each has a rim of upended slabs along its cracks, and some a skin of plates inside."""
    from scipy.spatial import SphericalVoronoi
    room = D.Room(w)
    seeds = D.scatter(rng, 150, 0.24, tries=9000)
    cells = SphericalVoronoi(seeds, 1.0)
    cells.sort_vertices_of_regions()
    for n, (c, region) in enumerate(zip(seeds, cells.regions)):
        dom = W.BLUE if n % 2 else W.TEAMS[n // 2 % 3]
        corners = [W.unit(cells.vertices[i]) for i in region]
        for i, a in enumerate(corners):
            b = corners[(i + 1) % len(corners)]
            long = 432 * math.acos(min(1.0, float(a @ b)))
            m = max(1, int(long / 23))
            for j in range(m):
                e = W.unit(a + (b - a) * (j + 0.5) / m)
                inward = W.unit(c - e * float(c @ e))
                at = W.unit(e * 432 + inward * 8)
                if not room.free(at * 440, 6, 30):
                    continue
                tall = 9 + 24 * rng.random() ** 2.5
                w.part = "ridge"
                w.plate(at * (430 + tall * 0.42), W.unit(inward + at * rng.uniform(0.2, 0.9)), W.unit(b - a), (tall, 3.6, long / m * 0.80), dom)
        if n % 3 == 0:
            w.part = "floe"
            for j, e in enumerate(corners):
                at = W.unit(c * 0.52 + e * 0.48)
                if room.free(at * 436, 8, 30):
                    u = W.unit(e - at * float(e @ at))
                    w.plate(at * 432, W.unit(at + 0.12 * u * math.sin(j * 2.0)), u, (24, 3, 30), W.BLUE)


def corkscrew(w, lon, reach, start, long, dom, r):
    """One charged grain's path: a helix wound tight about a field line, tighter where the line nears the pole."""
    e = np.array([math.cos(lon), 0, math.sin(lon)])
    line = lambda a: (e * math.cos(a) + Y * math.sin(a)) * reach * math.cos(a) ** 2
    side = np.cross(e, Y)
    pts, turn = [], 0.0
    for s in np.linspace(start, start + long, 130):
        p, t = line(s), W.unit(line(s + 0.004) - line(s))
        out = np.cross(side, t)
        turn += (0.20 + 0.45 * abs(s)) * long / 0.42
        rr = r * (1 - 0.55 * abs(s) / 0.7)
        pts.append(p + (side * math.cos(turn) + out * math.sin(turn)) * rr)
    w.part = "corkscrew"
    w.rod(pts, 6, 3, 15, dom, taper=lambda t: 0.35 + 1.0 * math.sin(math.pi * t))


def glints(w, rng):
    """Splinters of ice hanging in the light, each three crossed needles, all upright to the core."""
    room = D.Room(w)
    n = 0
    for _ in range(1200):
        d = W.unit(rng.normal(size=3))
        size = 16 + 34 * rng.random() ** 2
        p = d * rng.uniform(520, 1130)
        if n < 330 and room.free(p, size * 0.6 + 14):
            u, v = W.tangent_pair(d)
            w.part = "glint"
            w.rod([p - d * size, p + d * size], 4, 4, size * 0.95, W.BLUE)
            for k in range(2):
                a = n + k * math.pi / 2
                o = u * math.cos(a) + v * math.sin(a)
                w.add(p + np.cross(d, o) * (7 if k else -7), W.frame(W.unit(o + d * 0.3), d), (3, 7, size * 0.9), W.TEAMS[n % 3])
            room.see()
            n += 1


def build(w):
    w.part = "field"
    for k in range(12):
        lon = k * math.tau / 12 + 0.12
        field_line(w, lon, (1120, 850, 980)[k % 3], W.TEAMS[(k + k // 3) % 3], (15, 11, 13)[k % 3])
        if k % 3 == 0:
            field_line(w, lon + 0.13, 1120, W.BLUE, 5, 24)
    for k in range(6):                          # a double hoop inside every second line, level with the middle
        lon = k * math.tau / 6 + 0.12 + math.tau / 24
        at = np.array([math.cos(lon), 0, math.sin(lon)]) * (900, 700)[k % 2]
        w.part = "hoop"
        w.ring(at - Y * 14, Y, 66, 10, 5, 16, W.TEAMS[(k + 1) % 3])
        w.ring(at + Y * 14, Y, 54, 6, 4, 14, W.BLUE)
        for j in range(3):
            a = j * math.tau / 3 + k
            o = np.array([math.cos(a), 0, math.sin(a)])
            w.sow(at + o * 74, o, W.LEDGE)
    for s in (-1.0, 1.0):
        w.part = "pole"
        for r, h, d in ((60, 470, W.BLUE), (92, 520, W.TEAMS[0]), (128, 590, W.TEAMS[1]), (170, 680, W.TEAMS[2])):
            w.ring(Y * s * h, Y * s, r, 11, 4, max(10, int(r / 6)), d)
            for j in range(4):
                a = j * math.tau / 4 + h
                o = np.array([math.cos(a), 0, math.sin(a)])
                if r < 100:
                    w.sow(Y * s * (h + 4) + o * (r + 12), W.unit(o + Y * s), W.BED)
        for k in range(3):
            lon = k * math.tau / 3 + (0 if s > 0 else math.tau / 6)
            d = np.array([math.cos(LAT) * math.cos(lon), math.sin(LAT) * s, math.cos(LAT) * math.sin(lon)])
            w.sow(d * 428, d, W.WATER)
    for k in range(14):                         # the bare ground between the rings
        lon, lat = k * math.tau / 14, 0.13 * math.sin(k * 2.4)
        d = np.array([math.cos(lat) * math.cos(lon), math.sin(lat), math.cos(lat) * math.sin(lon)])
        w.sow(d * 420, d, W.CLIMB)
    rng = np.random.default_rng(SEED)
    for k in range(24):
        lon = k * math.tau / 24 + 0.20
        corkscrew(w, lon, (1090, 900, 1010, 800)[k % 4], (-0.46, -0.10, -0.30, 0.04)[k % 4], 0.42, W.TEAMS[(k + k // 3) % 3], 30 + 9 * (k % 3))
    ice(w, rng)
    glints(w, rng)


SHOTS = {
    "whole": {"azimuth": 41, "elevation": 17, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "folds": {"pos": [820, 560, 420], "target": [250, 560, -80], "fov": 72},
    "ring": {"azimuth": 60, "elevation": 62, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "ice": {"pos": [520, 60, 120], "target": [330, 60, -420], "fov": 84},
    "line": {"pos": [900, 60, -420], "target": [500, 420, 200], "fov": 76},
}
PARTS = {"nucleus": "Washingline", "membrane": "Theatre", "cytoplasm": ("Bee", "arches"), "sky": "Overhang"}
FLORA = [
    {"species": "Aurora", "element": "Time", "count": 6, "cap": 6, "sites": W.WATER, "scale": 5.0},
    {"species": "Frond", "element": "Space", "count": 7, "cap": 11, "sites": W.CLIMB, "scale": 1.6},
    {"species": "GhostBells", "element": "Time", "count": 7, "cap": 11, "sites": W.CLIMB, "scale": 2.0},
    {"species": "BeardLichen", "element": "Time", "count": 9, "cap": 14, "sites": W.LEDGE, "scale": 1.6},
    {"species": "BeardLichen", "element": "Charge", "count": 6, "cap": 10, "sites": W.BED, "scale": 1.4},
    {"species": "StarMoss", "element": "Mass", "count": 6, "cap": 10, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ray", "Time"), ("Ray", "Space"), ("Salp", "Space"), ("Swift", "Time"), ("Wisp", "Charge"), ("Glasscud", "Mass"))]
HIVES = []
