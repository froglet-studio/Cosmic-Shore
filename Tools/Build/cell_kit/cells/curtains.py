"""Curtains: six folded lights stand in two rings round the poles of the core, and its field lines arch between them.

The curtains are plants (Aurora, Tools/Build/subject_figures.py), each with a gate at its crystal. The world is what
hangs them there: twelve lines of the core's field from one ring over the middle to the other, hoops where they cross,
and a stack of rings over each pole.
"""
import math

import numpy as np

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


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 14, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "folds": {"pos": [820, 560, 420], "target": [250, 560, -80], "fov": 72},
    "ring": {"azimuth": 60, "elevation": 62, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "line": {"pos": [900, 60, -420], "target": [500, 420, 200], "fov": 76},
}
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
