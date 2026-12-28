"""Cabbages, at the size of a caterpillar's whole life.

A cabbage is a bud that never opens: leaf round leaf round leaf, each blistered because it grew faster than its own
veins. The outer ones lie back and hold the rain. Something has been at every one of them, and is still there.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "cabbages"
SEED = 857
NAME = "The Cabbage Patch"
DESCRIPTION = "Cabbages as big as town squares, leaf wrapped round blistered leaf, and holes eaten through most of them. Slide in between two leaves and work round to the heart, with a caterpillar for company."
ORIGIN = {
    "maker": "people and one plain weed, over two thousand years, and caterpillars every summer",
    "today": "a hole in a wall is made by a shot",
    "needs": "creatures that eat their own roads through what grows, and leave them open for others",
}
N = 9


def wrap(w, C, up, a, R, half, top, flare, dom, k, holes, cells):
    """One leaf of the ball: a patch of a bowl round C, `half` its half width in radians, from under the ball up to
    `top`, let go outward by `flare`; blistered between its veins, holes let into it."""
    x, y = W.tangent_pair(up)

    def f(u, v):
        b = a + (2 * u - 1) * half * math.sin(math.pi * (0.24 + 0.56 * v)) ** 0.7
        q = 0.62 + (top - 0.62) * v
        blister = 0.030 * math.sin(3 * math.pi * v + k) * math.sin(4 * math.pi * u)
        edge = 0.075 * max(0, v - 0.75) / 0.25 * math.sin(9 * u + k)
        r = R * (1 + flare * v ** 2.2 + blister + edge + 0.06 * flare * (2 * u - 1) ** 2)
        return C + (x * math.cos(b) + y * math.sin(b)) * r * math.sin(q) - up * r * math.cos(q)
    nu, nv = cells
    w.part = "leaf"
    T.sheet(w, f, np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), dom,
            skip=(lambda i, j: any((i - p) ** 2 + (j - q) ** 2 < 1.6 for p, q in holes)) if holes else None, thick=7, fill=0.94)
    w.part = "rib"
    out = lambda v: W.unit(f(0.5, v) - C)
    w.rod([f(0.5, v) + out(v) * 13 for v in np.linspace(0.02, 0.86, 8)], 16, 11, R * 0.24, dom, normal=lambda p: W.unit(p - C), taper=lambda t: 1.3 - 0.8 * t)


def caterpillar(w, pts, R, dom, band):
    """Rings of six, every other one banded, stub legs, and a round face."""
    p, g, x, y = T.frames(W.resample(pts, R * 0.82))
    for k in range(len(p)):
        hump = 1 - 0.22 * abs(2 * k / (len(p) - 1) - 1) ** 3
        w.part = "caterpillar"
        for i in range(6):
            a = i * math.tau / 6 + 0.3
            u = x[k] * math.cos(a) + y[k] * math.sin(a)
            w.plate(p[k] + u * R * hump * 0.86, u, g[k], (R * 0.86, 8, R * 0.66), band if k % 3 == 0 else dom)
    e, h = p[-1], g[-1]
    for z in range(5):
        u = x[-1] * math.cos(z * math.tau / 5) + y[-1] * math.sin(z * math.tau / 5)
        w.plate(e + h * R * 0.72 + u * R * 0.40, W.unit(h + u * 0.6), u, (R * 0.55, 7, R * 0.55), band)


def build(w):
    feet = T.spread(N, 857, jitter=0.25)
    rng = np.random.default_rng(857)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        up = W.unit(d + T.round_about(d, i * 2.1) * 0.16)
        S = (1.0, 0.82, 1.12, 0.92)[i % 4]
        c = d * (T.FLOOR + 40)
        w.part = "stump"
        T.stem(w, [d * h for h in np.linspace(T.FLOOR + 4, T.FLOOR + 84, 4)], lambda t: 42 * S, 8, 30, dom, thick=9)
        inner = T.after(dom)
        C = c + up * 128 * S
        for j in range(3):                                      # the heart: three leaves shut round a room, one slit left
            wrap(w, C, up, j * math.tau / 3 + i, 104 * S, 1.00, 2.95, 0.0, inner, j, [], (5, 7))
        for j in range(4):                                      # the ones that are thinking about it
            h = [] if j % 2 else [(rng.integers(1, 5), rng.integers(3, 6))]
            wrap(w, C, up, j * math.tau / 4 + i + 0.3, 164 * S, 0.76, 2.25, 0.10, dom, j + 5, h, (6, 8))
        for j in range(5):                                      # and the ones that lie back
            h = [(rng.integers(0, 6), rng.integers(3, 7)) for _ in range((1, 0, 2)[(j + i) % 3])]
            wrap(w, C, up, j * math.tau / 5 + i, 222 * S, 0.60, 1.78, 0.42, dom, j + 20, h, (6, 8))
        x, y = W.tangent_pair(up)
        if i % 2 == 0:                                          # who has been eating
            a0 = i * 1.3
            pts = [c + (x * math.cos(a0 + 0.95 * t) + y * math.sin(a0 + 0.95 * t)) * 196 * S + up * (262 * S + 26 * math.sin(7 * t)) for t in np.linspace(0, 1, 40)]
            caterpillar(w, pts, 27, T.after(dom, 2), inner)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i + j * math.tau / 3), 235, 2)
            w.sow(b, b, W.BED)


D0 = T.spread(N, 857, jitter=0.25)[2]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "cabbage": {"pos": (D0 * 1010 + X0 * 420).tolist(), "target": (D0 * 600).tolist(), "fov": 84},
    "between": {"pos": (D0 * 860 + X0 * 215 - Y0 * 120).tolist(), "target": (D0 * 590 + Y0 * 40).tolist(), "fov": 96},
    "under": {"pos": (D0 * 470 + X0 * 460).tolist(), "target": (D0 * 620).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Chrysalis", "membrane": "Snails", "cytoplasm": ("Butterfly", "even"), "sky": "Andthenthemouse"}
FLORA = [
    {"species": "Clover", "element": "Charge", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.0},
    {"species": "Marram", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Foxglove", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Thistledown", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Charge"), ("Butterfly", "Mass"), ("Ladybird", "Mass"), ("Ladybird", "Time"), ("Hare", "Mass"), ("Rootvole", "Time"), ("Beetle", "Space"))]
HIVES = [("Bee Hive", "Charge")]
