"""Twelve great funnels open away from the core, and streams of mist run down into one and up out of the next.

The funnels are plants (Trumpet, Tools/Build/fungi_figures.py), solid Time ones and airy Space ones, each with its
crystal low in the throat. The world laid here is the mist: ribbons that spiral into a mouth, and the arcs that carry
them over to the next, which together are one closed line to fly.
On the core lie the spore prints: what falls between the ridges under a cap and keeps their pattern, blown a little one way.
Spores hang in the air as they are born, in fours.
"""
import math

import numpy as np

import detail as D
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


def spore_print(w, d, wind, size, dom, turn):
    """Fine rays round a bare eye, each ray forking once on its way out, all swept the way the wind blew."""
    u, v = W.tangent_pair(d)
    w.part = "print"
    n = max(9, int(size / 4.2))
    for k in range(n):
        a = turn + k * math.tau / n
        for g0, g1, b0, b1, dye in ((0.26, 0.58, 0.0, 0.10, W.BLUE), (0.62, 1.0, 0.16, 0.30, dom), (0.62, 0.92, 0.16, 0.02, dom)):
            p, q = (d * 430 + ((u * math.cos(a + b) + v * math.sin(a + b)) * g + wind * 0.22 * g * g) * size for g, b in ((g0, b0), (g1, b1)))
            p, q = W.unit(p) * 431, W.unit(q) * 431
            w.plate((p + q) / 2, W.unit(p + q), W.unit(q - p), (3.6 + size * 0.035, 3, float(np.linalg.norm(q - p)) * 0.9), dye)


def tetrad(w, at, rng, size, dom):
    """Four spores still joined as they were born, each with a warty cap turned outward."""
    axis = W.unit(rng.normal(size=3))
    u, v = W.tangent_pair(axis)
    w.part = "spore"
    for k in range(4):
        a = k * math.tau / 3
        o = axis if k == 3 else W.unit((u * math.cos(a) + v * math.sin(a)) * 0.943 - axis * 0.333)
        s, t = W.tangent_pair(o)
        w.plate(at + o * size * 0.62, o, s, (size * 0.62, size * 0.5, size * 0.62), W.BLUE)
        for j in range(3):
            q = s * math.cos(j * math.tau / 3) + t * math.sin(j * math.tau / 3)
            w.plate(at + o * size * 1.08 + q * size * 0.36, W.unit(o + q * 0.8), W.unit(q - o * 0.8), (size * 0.4, 2, size * 0.42), dom)


def fallen(w, rng):
    room = D.Room(w)
    blow = D.wander(37, 1.2)
    for k, d in enumerate(D.scatter(rng, 260, 0.13)):
        for size in (66 * (0.75 + 0.35 * rng.random()), 34 * (0.8 + 0.4 * rng.random()), 21):
            if all(room.free(W.unit(d + o * size / 430) * 431, 4, 16) for o in (0 * d, *(s * t for t in W.tangent_pair(d) for s in (-1, 1)))) and room.free(d * 431, size * 0.7, 18):
                spore_print(w, d, blow(d), size, W.TEAMS[k % 3], k * 0.7)
                room.see()
                break
    n = 0
    for _ in range(2000):
        at = W.unit(rng.normal(size=3)) * rng.uniform(480, 1090)
        size = rng.uniform(9, 17)
        if n < 96 and room.free(at, size * 1.8, 30):
            tetrad(w, at, rng, size, W.TEAMS[n % 3])
            n += 1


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
    fallen(w, np.random.default_rng(SEED))


M0 = MOUTHS[6]
U0, V0 = W.tangent_pair(M0)
SHOTS = {
    "whole": {"azimuth": 28, "elevation": 20, "radius": 1040, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "dive": {"pos": (M0 * (LIP + 210) + U0 * 95).tolist(), "target": (M0 * LIGHT).tolist(), "fov": 78},
    "between": {"pos": (M0 * 640 + U0 * 260 + V0 * 130).tolist(), "target": (M0 * 760 - U0 * 60).tolist(), "fov": 82},
    "floor": {"pos": (M0 * 505 + V0 * 230).tolist(), "target": (M0 * 560 - V0 * 200 - U0 * 60).tolist(), "fov": 86},
}
PARTS = {"nucleus": "Ballelephant", "membrane": "Pagodatower", "cytoplasm": ("Hoverby", "streams"), "sky": "Rifling"}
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
