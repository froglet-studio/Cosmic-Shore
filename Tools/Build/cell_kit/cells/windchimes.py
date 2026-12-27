"""Nine lengths of bamboo on strings, and one round thing in the middle for the wind to push.

Hung up in a bamboo wood, so the bamboo can hear what it might have been.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "windchimes"
SEED = 1447
NAME = "Wind Chimes"
DESCRIPTION = "Somebody cut nine canes from the grove and hung them up in the middle of it, and the core is what the wind knocks them with. Every cane is a pipe open at both ends. Pick one and go down it, come out under the core, loop round the sail, and go up another. The note you hear depends on which."
ORIGIN = {
    "maker": "a neighbour, and the other neighbours have forgiven them",
    "today": "a wind in the HyperSea carries seeds, and says nothing",
    "needs": "a dead flora hollow enough to have a voice, hung where something living will knock against it",
}
U = W.unit(np.array([0.05, 0.99, -0.1]))
G = W.unit(np.array([0.8, 0.0, 0.6]) - U * (np.array([0.8, 0.0, 0.6]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



CORD = (300, 470, 190, 560, 250, 420, 130, 510, 360)            # how far down each cane reaches below the middle


def cane(w, a, b, r, dom, band, step=52, n=11, cut=False, skip=None):
    """A bamboo pipe from a to b with its joints; `cut` slants the last end."""
    pts = W.resample([a, b], step)
    m = len(pts) - 1
    T.stem(w, pts, lambda t: r, n, step, lambda k, i: dom, thick=12, fill=0.95, skip=lambda t, q, k, i: (cut and k >= m - 2 and math.cos(q) > (0.55 if k == m - 2 else -0.15)) or (skip and skip(k, i)))
    d = W.unit(b - a)
    for k in range(4, m - 1, 5):
        w.ring(pts[k], d, r + 15, 20, 18, n + 3, band, face="axis")


def build(w):
    leafy, wood, reed = W.TEAMS
    w.part = "cane"
    tops = []
    for k in range(9):
        th = k * math.tau / 9 + 0.17
        o = P(math.cos(th), 0, math.sin(th))
        swing = 0.10 + 0.09 * math.sin(k * 2.1)                 # each at its own moment of the same knock
        a = o * 640 + U * 400
        d = W.unit(-U + o * swing + np.cross(U, o) * 0.07 * math.sin(k * 1.3))
        b = a + d * (400 + CORD[k])
        cane(w, a, b, 104, reed, wood, cut=True, skip=lambda q, i: q == 2 and i in (3, 8))
        tops.append((a, o, d))
    # the hoop they hang from: a slice of a trunk, ringed, with a hole the core could rise through
    w.part = "disc"
    for r in range(5, 13):
        n = int(math.tau * r * 54 / 66)
        w.ring(U * (662 + 5 * (r % 2)), U, 54 * r, 50, 26, n, wood if r % 3 else reed, face="axis", fill=0.95)
    w.ring(U * 664, U, 54 * 12.7, 38, 40, 66, leafy, face="out")
    w.part = "string"
    for a, o, d in tops:
        for z in (-1, 1):
            x = np.cross(U, o) * z
            w.rod([a + x * 92 + (o * 610 + U * 640 - a - x * 92) * t for t in np.linspace(0, 1, 6)], 13, 13, 44, wood)
    for k in range(3):
        th = k * math.tau / 3 + 0.4
        p = P(430 * math.cos(th), 685, 430 * math.sin(th))
        w.rod([p + (U * 1090 - p) * t for t in np.linspace(0, 0.95, 12)], 17, 17, 46, wood)
    w.ring(U * 1085, G, 40, 20, 18, 11, reed, face="axis")
    # under the core: its cord, a knot, and the sail that the wind takes
    w.part = "sail"
    w.rod([P(0, v, 0) + S * 0.0010 * (v + 430) ** 2 * 0.6 for v in np.linspace(-440, -680, 6)], 17, 17, 46, wood)
    T.turned(w, P(30, -700, 0), U, lambda v: (44 * math.sin(math.pi * (0.1 + 0.8 * v)), 70 * v), 9, 4, wood, thick=10)
    f = lambda q, t: P(60 + 210 * q * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.7 + 60 * t, -730 - 360 * t, 60 * q * q + 40 * math.sin(3 * t))
    T.sheet(w, f, np.linspace(-1, 1, 10), np.linspace(0, 1, 9), lambda i, j: leafy if i in (0, 8) or j in (0, 7) else wood, thick=14, skip=lambda i, j: math.hypot(i - 4, (j - 4)) < 1.2)
    # the notes: rings leaving the canes that have just been struck
    w.part = "note"
    for k in (1, 4, 7):
        a, o, d = tops[k]
        c = a + d * 330
        for q, r in enumerate((150, 196, 246)):
            w.ring(c + o * (60 + 62 * q), W.unit(o + U * 0.2), r, 12, 10, int(r / 7), leafy, face="axis", fill=0.6)
    # the grove it hangs in, all leaning to one wind, close on every side
    w.part = "grove"
    placed = []
    k = m = 0
    while m < 26 and k < 500:
        th = k * W.GOLDEN
        r = 930 + 110 * ((k * 0.7549) % 1)
        k += 1
        p = P(r * math.cos(th), 0, r * math.sin(th))
        if any(np.linalg.norm(p - q) < 150 for q in placed) or any(np.linalg.norm(p - np.array(s["pos"]) + U * (np.array(s["pos"]) @ U)) < 250 for s in SHOTS.values()) or p @ S > 480 and p @ G > 330:
            continue
        placed.append(p)
        m += 1
        half = math.sqrt(1120 ** 2 - (r + 30) ** 2)
        lean = np.cross(U, W.unit(p))
        pts = [p + U * v + lean * 100 * ((v + half) / (2 * half)) ** 2 for v in np.linspace(-half, half, 20)]
        pts = [q for q in pts if np.linalg.norm(q) < 1130]
        if len(pts) < 5:
            continue
        pts = W.resample(pts, 58)
        w.rod(pts, 34, 34, 58, leafy, fill=0.92)
        for q in range(1, len(pts) - 1, 2):
            w.ring(pts[q], U, 26, 9, 11, 7, reed, face="axis")
        for q in range(2, len(pts) - 1):
            for z in range(4):
                h = W.unit(lean * 0.9 + T.round_about(U, z * 1.57 + q) * 0.8 - U * 0.35)
                w.plate(pts[q] + h * 74 + U * 9 * z, W.unit(np.cross(h, np.cross(U, h))), h, (18, 9, 92), leafy)
        if m % 4 == 0:
            w.sow(pts[0] * 0.95, U, W.BED)
    w.part = "drift"                                            # leaves on that wind, going round between the canes and the grove
    for k in range(150):
        th = k * W.GOLDEN
        v = -760 + 1500 * ((k * 0.7549) % 1)
        r = min(796 + 16 * math.sin(k * 1.7), math.sqrt(1120 ** 2 - v * v))
        p = P(r * math.cos(th), v, r * math.sin(th))
        if any(np.linalg.norm(p - np.array(s["pos"])) < 180 for s in SHOTS.values()):
            continue
        t = W.unit(np.cross(U, p))
        h = W.unit(t + U * 0.35 * math.sin(k * 2.2) + W.unit(p) * 0.3 * math.sin(k * 1.3))
        w.plate(p, T.round_about(h, k), h, (20, 9, 84), leafy if k % 4 else reed)
    w.part = "bird"
    for k, (th, r) in enumerate(((0.9, 520), (3.6, 560), (5.0, 420))):
        c = P(r * math.cos(th), 760, r * math.sin(th))
        bird(w, c, W.unit(np.cross(U, c) * (-1) ** k), U, 128, wood, reed, -0.5)
    for d in T.spread(14, 127, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(900, 60, 700).tolist(), "target": P(0, -30, 0).tolist(), "fov": 116},
    "below": {"pos": P(560, -870, 330).tolist(), "target": P(0, -60, 0).tolist(), "fov": 108},
    "above": {"pos": P(430, 990, 330).tolist(), "target": P(-30, 330, 0).tolist(), "fov": 108},
    "between": {"pos": P(-560, -330, -760).tolist(), "target": P(0, 30, 0).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Windcups", "membrane": "Weatherworks", "cytoplasm": ("Blowyday", "layers"), "sky": "Recitals"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FallFern", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Space"), ("Hummingbird", "Charge"), ("Gecko", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
