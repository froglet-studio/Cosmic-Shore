"""Six rings of mushrooms, each round a tiered tower, on the web of threads that raised them.

Every mushroom is a plant (Tools/Build/fungi_figures.py): two rings of Lantern Caps, two of Ghost Bells, two of Morels,
and a Pagoda in the middle of each. The world laid here is the web itself, which forks outward from every tower and
ends in the ring, as a real one does, and the ropes of thread that run from one tower's light to the next.
Clover has grown up through it, and midges dance in columns over the open ground.
"""
import math

import numpy as np

import detail as D
import world as W
from ground import FLOOR, arc

KEY = "fairyrings"
SEED = 4
NAME = "Fairy Rings"
DESCRIPTION = "Six rings of mushrooms, each with a tiered tower in the middle. Lap a ring, climb the tower's eaves to the light on its spire, and follow the ropes of thread to the next."
ORIGIN = {
    "maker": "living plants: one web of threads grew outward from the tower, and it fruits only where it is still growing, which is a ring",
    "today": "Lantern Cap, Ghost Bells, Morel and Pagoda grow at this cell's PlantScale; the web and its ropes are laid by the world",
    "needs": "plants that seed at the edge of their own patch, so a stand spreads as a ring and dies back in the middle",
}
AXES = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
RING = 0.60                       # the ring's angle from its tower, seen from the middle of the cell
COUNT = 15
TOWER = 4.1
SPIRE = FLOOR + 59.0 * TOWER       # where a Pagoda of that size carries its crystal
KINDS = (W.WATER, W.CLIMB, W.LEDGE)


def on(d, u, v, g, a, r=FLOOR + 6):
    """A point `g` from `d` over the ball, in the direction `a` round it."""
    return (d * math.cos(g) + (u * math.cos(a) + v * math.sin(a)) * math.sin(g)) * r


def web(w, d, u, v, dom, turn):
    """Threads from the tower's foot that fork twice on their way out, tied by three slack rounds."""
    w.part = "web"
    arms = 9
    for k in range(arms):
        a0 = turn + k * math.tau / arms
        limbs = [(0.13, 0.27, a0, a0 + 0.10)]
        for m in (-1, 1):
            limbs.append((0.285, 0.43, a0 + 0.11 + m * 0.03, a0 + 0.11 + m * 0.18))
            for q in (-1, 1):
                limbs.append((0.44, RING - 0.02, a0 + 0.11 + m * 0.185 + q * 0.015, a0 + 0.11 + m * 0.185 + q * 0.075))
        for g0, g1, b0, b1 in limbs:
            pts = [on(d, u, v, g0 + (g1 - g0) * t, b0 + (b1 - b0) * t * t) for t in np.linspace(0, 1, 9)]
            f = 1.35 - g0 * 1.6
            w.rod(pts, 9 * f, 6 * f, 16, dom if g0 < 0.43 else W.BLUE, normal=W.unit)
    for g, n in ((0.20, 27), (0.36, 45)):
        for k in range(n):
            a = turn + (k + 0.5) * math.tau / n
            at = on(d, u, v, g + 0.012 * math.cos(k * math.tau / n * 9), a, FLOOR + 13)
            along = W.unit(on(d, u, v, g, a + 0.01) - on(d, u, v, g, a))
            w.plate(at, W.unit(at), along, (5, 3, math.tau * FLOOR * math.sin(g) / n * 0.62), W.BLUE)
    w.part = "rim"                                        # the growing edge: tufts just outside the mushrooms
    for k in range(72):
        a = turn + k * math.tau / 72
        g = RING + 0.06 + 0.015 * (k % 3)
        at, out = on(d, u, v, g, a), W.unit(on(d, u, v, g + 0.02, a) - on(d, u, v, g, a))
        w.plate(at + W.unit(at) * 5, W.unit(np.cross(out, at)), W.unit(out + W.unit(at) * 0.5), (5, 3, 20), dom)


def rope(w, a, b, dom, k):
    """Three threads twined from one tower's light to the next, sagging between them."""
    w.part = "rope"
    side = W.unit(np.cross(a, b))
    for m in range(3):
        def path(t, m=m):
            turn = 9 * t + m * math.tau / 3 + k
            wide = 15 + 16 * math.sin(math.pi * t)
            return arc(a, b, 0.075 + 0.85 * t) * (SPIRE + 40 - 70 * math.sin(math.pi * t) + wide * math.cos(turn)) + side * wide * math.sin(turn)
        w.rod([path(t) for t in np.linspace(0, 1, 60)], 6, 4.5, 19, W.BLUE if m == 0 else dom, normal=side,
              taper=lambda t: 1.3 - 0.5 * math.sin(math.pi * t))


def clover(w, d, turn, size, tall, dom, bloom):
    """Three leaves on a stem, each folded along its middle with a pale chevron; or a round flower head."""
    u, v = W.tangent_pair(d)
    top = d * (430 + tall)
    if bloom:
        w.part = "bloom"
        w.rod([d * 430, top], 3, 3, tall / 2, W.BLUE)
        for row, (y, n) in enumerate(((0.0, 6), (0.42, 5))):
            for k in range(n):
                a = turn + (k + 0.5 * row) * math.tau / n
                o = u * math.cos(a) + v * math.sin(a)
                w.plate(top + d * size * (0.2 + y) + o * size * (0.46 - 0.18 * row), W.unit(o + d * 0.4 * row), W.unit(d + o * (0.5 - 0.7 * row)), (size * 0.26, 3, size * 0.52), W.BLUE if row else dom)
        return
    w.part = "clover"
    for k in range(3):
        a = turn + k * math.tau / 3
        o = W.unit(u * math.cos(a) + v * math.sin(a) + d * 0.22)
        s = np.cross(d, o)
        for m in (-1, 1):
            w.plate(top + o * size * 0.52 + s * m * size * 0.23, W.unit(d - s * m * 0.35), W.unit(o + s * m * 0.16), (size * 0.40, 2.6, size * 0.78), dom)


def midges(w, room, d, rng, dom):
    """A dance of midges: a column of specks, each on its own turn of a loose spiral."""
    u, v = W.tangent_pair(d)
    w.part = "midge"
    low = rng.uniform(500, 620)
    for k in range(54):
        a, h = k * W.GOLDEN, low + k * 7.2
        r = 20 + 42 * math.sin(math.pi * k / 53) * (0.55 + 0.45 * math.sin(k * 1.7))
        o = u * math.cos(a) + v * math.sin(a)
        p = d * h + o * r
        if room.free(p, 8):
            t = np.cross(d, o)
            for m in (-1, 1):
                w.plate(p + d * m * 3.4, W.unit(d + o * 0.4 * m), W.unit(t + o * m * 0.6), (4, 2, 11), W.BLUE if k % 3 else dom)


def lawn(w, rng):
    room = D.Room(w)
    patch = D.wander(29, 2.0)
    for k, d in enumerate(D.scatter(rng, 460, 0.078, tries=12000)):
        size, tall = 17 + 13 * rng.random(), 14 + 26 * rng.random() ** 1.6
        if room.free(d * (430 + tall), size * 0.55, 20):
            clover(w, d, k * 1.3, size, tall, W.TEAMS[int(3 * (0.5 + 0.499 * patch(d)[2]))], k % 9 == 4)
    room.see()
    n = 0
    for d in D.scatter(rng, 40, 0.5, ok=lambda d: max(d @ a for a in AXES) < 0.86):
        if n < 15:
            midges(w, room, d, rng, W.TEAMS[n % 3])
            n += 1


def build(w):
    for i, d in enumerate(AXES):
        u, v = W.tangent_pair(d)
        web(w, d, u, v, W.TEAMS[i % 3], i * 0.5)
        w.sow(d * (FLOOR + 2), d, W.BASKET)
        for k in range(COUNT):
            at = on(d, u, v, RING + 0.02, i * 0.5 + k * math.tau / COUNT)
            w.sow(at, W.unit(W.unit(at) + 0.10 * d), KINDS[i % 3])
        for k in range(7):                                # small things inside the ring
            at = on(d, u, v, 0.30 + 0.14 * (k % 2), i + k * W.GOLDEN)
            w.sow(at, W.unit(at), W.BED)
    k = 0
    for i in range(6):
        for j in range(i + 1, 6):
            if abs(np.dot(AXES[i], AXES[j])) < 0.1:
                rope(w, AXES[i], AXES[j], W.TEAMS[k % 3], k)
                k += 1
    lawn(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 20, "elevation": 14, "radius": 900, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "ring": {"pos": [980, 170, 200], "target": [430, 0, 0], "fov": 62},
    "tower": {"pos": [470, 215, 120], "target": [560, -60, -60], "fov": 88},
    "lap": {"pos": [170, 505, 190], "target": [-120, 520, 60], "fov": 88},
}
PARTS = {"nucleus": "Gyroid", "membrane": "Roots", "cytoplasm": ("Spore", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "Pagoda", "element": "Time", "count": 6, "cap": 6, "sites": W.BASKET, "scale": TOWER},
    {"species": "LanternCap", "element": "Time", "count": 30, "cap": 30, "sites": W.WATER, "scale": 2.2},
    {"species": "GhostBells", "element": "Time", "count": 30, "cap": 30, "sites": W.CLIMB, "scale": 1.9},
    {"species": "Morel", "element": "Time", "count": 30, "cap": 30, "sites": W.LEDGE, "scale": 2.2},
    {"species": "Earthstar", "element": "Charge", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.1},
    {"species": "PixieCup", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.3},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Beetle", "Space"), ("Rootvole", "Time"), ("Copepod", "Time"), ("Heron", "Space"), ("Spore", "Time"))]
HIVES = []
