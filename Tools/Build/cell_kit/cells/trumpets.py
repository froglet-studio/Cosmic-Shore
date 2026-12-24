"""Twelve great funnels open away from the core, and streams of mist run down into one and up out of the next.

The funnels are plants (Trumpet, Tools/Build/fungi_figures.py), solid Time ones and airy Space ones, each with its
crystal low in the throat. The world laid here is the mist: ribbons that spiral into a mouth, and the arcs that carry
them over to the next, which together are one closed line to fly.
"""
import math

import numpy as np

import world as W
from ground import FLOOR, arc, cord, husk, neighbours, tour

KEY = "trumpets"
SEED = 12
NAME = "Trumpets"
DESCRIPTION = "Twelve ruffled funnels gape at the sky. Ride a ribbon of mist down into a throat, turn round the light at the bottom, and climb out over the lip to the next."
ORIGIN = {
    "maker": "living plants: each funnel grew up and outward from the crystal in its throat",
    "today": "Trumpet grows at this cell's PlantScale; the mist, the cords and the husks are laid by the world",
    "needs": "a plant that breathes: spores drawn along a line from one open mouth to another of its kind",
}
MOUTHS = W.fibonacci(12)
THROAT = 33.4                     # how high a Trumpet's crystal stands at scale 1
BIG, AIRY = 6.6, 3.4
LIGHT = FLOOR + THROAT * BIG
LIP = LIGHT + 17 * BIG


def ribbon(w, d, dom, turn):
    """Three streamers winding down into one mouth, close to its wall, leaving the middle open."""
    u, v = W.tangent_pair(d)
    w.part = "ribbon"
    for m in range(3):
        def path(t, m=m):
            a = turn + m * math.tau / 3 + 5.2 * t
            r = 128 - 74 * t ** 0.7
            return d * (LIP + 75 - 150 * t) + (u * math.cos(a) + v * math.sin(a)) * r
        w.rod([path(t) for t in np.linspace(0, 1, 50)], 9, 3, 15, W.BLUE if m == 0 else dom, normal=d,
              fill=0.72, taper=lambda t: 0.55 + 0.9 * math.sin(math.pi * min(1, t + 0.12)))


def drift(w, a, b, dom, k):
    """The mist between two mouths: a tunnel of loose streamers, sagging a little."""
    side = W.unit(np.cross(a, b))
    w.part = "drift"
    for m in range(6):
        def path(t, m=m):
            q = m * math.tau / 6 + 2.6 * t + k
            r = 58 - 20 * math.sin(math.pi * t)
            p = arc(a, b, 0.13 + 0.74 * t)
            return p * (LIP + 105 - 60 * math.sin(math.pi * t) + r * math.cos(q)) + side * r * math.sin(q)
        w.rod([path(t) for t in np.linspace(0, 1, 40)], 8, 2.6, 22, W.BLUE if m % 3 == 0 else dom, normal=side,
              fill=0.6, taper=lambda t: 0.6 + 0.8 * abs(math.sin(5 * t + m)))


def build(w):
    for i, d in enumerate(MOUTHS):
        husk(w, d, W.TEAMS[i % 3], i * 1.1, 0.95)
        ribbon(w, d, W.TEAMS[(i + 1) % 3], i * 0.8)
        w.sow(d * FLOOR, d, W.BASKET if i % 3 == 0 else W.WATER)
    order = tour(MOUTHS)
    for k in range(12):
        drift(w, MOUTHS[order[k]], MOUTHS[order[(k + 1) % 12]], W.TEAMS[k % 3], k)
    for k, (i, j) in enumerate(neighbours(MOUTHS, 3)):
        cord(w, MOUTHS[i], MOUTHS[j], W.TEAMS[k % 3], k, clear=100.0)


M0 = MOUTHS[6]
U0, V0 = W.tangent_pair(M0)
SHOTS = {
    "whole": {"azimuth": 28, "elevation": 20, "radius": 1040, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "dive": {"pos": (M0 * (LIP + 210) + U0 * 95).tolist(), "target": (M0 * LIGHT).tolist(), "fov": 78},
    "between": {"pos": (M0 * 640 + U0 * 260 + V0 * 130).tolist(), "target": (M0 * 760 - U0 * 60).tolist(), "fov": 82},
    "floor": {"pos": (M0 * 505 + V0 * 230).tolist(), "target": (M0 * 560 - V0 * 200 - U0 * 60).tolist(), "fov": 86},
}
FLORA = [
    {"species": "Trumpet", "element": "Time", "count": 8, "cap": 8, "sites": W.WATER, "scale": BIG},
    {"species": "Trumpet", "element": "Space", "count": 4, "cap": 4, "sites": W.BASKET, "scale": AIRY},
    {"species": "GhostBells", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.9},
    {"species": "Earthstar", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.6},
    {"species": "Trumpet", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.7},
    {"species": "PixieCup", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.6},
    {"species": "BeardLichen", "element": "Mass", "count": 6, "cap": 10, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plume", "Time"), ("Wisp", "Space"), ("Heron", "Time"), ("Copepod", "Space"), ("Glasscud", "Time"), ("Salp", "Mass"))]
HIVES = []
