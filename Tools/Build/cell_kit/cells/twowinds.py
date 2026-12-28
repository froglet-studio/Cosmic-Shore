"""Two winds go by each other, one inside and one outside, and the seam between them cannot stay straight.

It ripples, the ripples lean, and every one rolls up into a scroll with a leaf of each wind wound round the other. Six scrolls stand round the core
in a ring, and the seam runs on from each to the next. On a rare day clouds do this, and it is gone in a minute. Here it has stopped.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "twowinds"
SEED = 827
NAME = "Two Winds"
DESCRIPTION = "Two winds slid past each other and the seam between them curled into six great scrolls. Follow the gold wind in round a scroll, turn at the eye, and come out again on the blue. Or shoot straight up the eye."
ORIGIN = {
    "maker": "two streams that would not go at one speed, and the sheet of dust that was caught between them",
    "today": "the world lays the scrolls and nothing here is blown anywhere",
    "needs": "a wind that carries a pilot round a scroll, faster near the eye",
}
N = 6
R = 800.0
TURNS = 1.12
HALF = 290.0


def go(p):
    return np.asarray(p, float)


UP = W.unit(np.array([0.30, 0.18, 0.94]))
EX, EY = W.tangent_pair(UP)


def ring(a, r, h):
    return (EX * math.cos(a) + EY * math.sin(a)) * r + UP * h


def scroll(a0, s, h, side):
    """Along one leaf: s 0 at the eye, 1 where it lets go into the seam. side +1 the outer wind, -1 the inner."""
    pitch = math.pi / N * R * 0.985
    size = 1 - 0.30 * (h / HALF) ** 2                                  # barrel ends, narrower at top and bottom
    rad = (62 + (pitch - 62) * s ** 1.15) * size
    ph = (0 if side > 0 else math.pi) + math.tau * TURNS * (1 - s) + 0.35 * h / HALF
    along, out = rad * math.cos(ph), rad * math.sin(ph) * 0.72          # an eye is wider than it is tall
    return ring(a0 + along / R, R + out, h)


def eddies(w):
    """Above and below the seam the same two winds fall into smaller and smaller whirls."""
    e = setting.Empty(w, UP * 1130 + EX * 160, 400)
    for k, p in enumerate(e.places(64, 92, 205)):
        size = min(150, 0.86 * float(e.clear(p)[0])) * (0.72 + 0.28 * ((k * 0.618) % 1))
        setting.eddy(w, p, W.unit(UP * 0.6 + W.unit(p) + 0.4 * W.tangent_pair(p)[k % 2]), size, W.TEAMS[2], W.TEAMS[0], 0.62 * size, 2.4 * k)
    e.see()
    for k, L in enumerate(e.lines(44, lambda p: np.cross(UP, p) + UP * 200 * math.sin(p @ EX / 180), 800, 48, 170)):
        w.part = "drift"
        w.rod(L, 24, 6, 34, W.BLUE, normal=W.unit, taper=lambda t: 0.3 + 0.8 * math.sin(math.pi * t), fill=0.92)


def build(w):
    rows = 9
    for k in range(N):
        a0 = math.tau * k / N
        for side, team in ((1, W.TEAMS[2]), (-1, W.TEAMS[0])):
            for q in range(rows):
                h = HALF * (2 * (q + 0.5) / rows - 1)
                P = W.resample(np.array([scroll(a0, s, h, side) for s in np.linspace(0, 1, 260)]), 42)
                for i in range(len(P) - 1):
                    if (i * 5 + q * 3 + k) % 17 == 0:
                        continue
                    t = W.unit(P[i + 1] - P[i])
                    up = W.unit(scroll(a0, i / (len(P) - 1), h + 5, side) - scroll(a0, i / (len(P) - 1), h - 5, side))
                    n = W.unit(np.cross(up, t))
                    w.part = "outer" if side > 0 else "inner"
                    w.plate(go((P[i] + P[i + 1]) / 2), go(n), go(t), (HALF * 2 / rows * 0.92, 11, np.linalg.norm(P[i + 1] - P[i]) * 0.92), W.BLUE if i >= len(P) - 3 else team)
        # the eye: a pale coil with a hole up the middle
        for j in range(26):
            f = j / 25
            h = (2 * f - 1) * (HALF + 90)
            e = math.tau * 3.2 * f
            c = ring(a0, R, h)
            o = W.unit(ring(a0, 1, 0))
            x = np.cross(UP, o)
            n = o * math.cos(e) + x * math.sin(e)
            w.part = "eye"
            w.plate(go(c + n * 44), go(n), go(np.cross(UP, n) + UP * 0.35), (24, 10, 46), W.TEAMS[1])
        for j in range(4):                                             # where plants root, on the rims of the scroll
            h = (HALF + 60) * (1 if j < 2 else -1)
            p = ring(a0 + (0.13 if j % 2 else -0.13), R + 40, h)
            w.sow(go(p), go(UP * math.copysign(1, h)), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[(j + k) % 4])
    streams(w)
    eddies(w)
    land.first(w, "eye", "outer", "inner", "outside", "inside")
    room.open_starts(w)


def streams(w):
    """The winds themselves, still smooth: they swell round each scroll and dip in between, and go opposite ways."""
    for side, part in ((1, "outside"), (-1, "inside")):
        for q in range(5):
            h = (q - 2) * 92
            m = 6
            for k in range(m):
                a = math.tau * (k + 0.5 * (q % 2)) / m
                pts = []
                for f in np.linspace(0, 1, 26):
                    e = a + side * math.tau / m * 0.80 * f
                    crest = 0.5 + 0.5 * math.cos(N * e)
                    pts.append(ring(e, R + side * (182 + 172 * crest), h * (1 + 0.12 * crest)))
                w.part = part
                w.rod([go(p) for p in pts], 40, 13, 46, W.TEAMS[1], normal=lambda p: W.unit(p - UP * (p @ UP)), taper=lambda s: 0.3 + 0.9 * s)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye(UP * 1130 + EX * 160, UP * 100 + EX * 40, 104, EY),
    "scroll": eye(ring(0.0, R, 830), ring(0.02, R, 0), 82, EY),
    "in": eye(ring(0.36, R + 92, 60), ring(0.10, R + 150, 10), 104),
    "eye": eye(ring(0.0, R, 380), ring(0.0, R, -300), 100, EX),
    "core": eye(ring(3.3, 470, 120), ring(2.3, R, -60), 104),
}
PARTS = {"nucleus": "Weathervane", "membrane": "Cloudrepairs", "cytoplasm": ("Millers", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Samara", "Time"), ("Swift", "Charge"), ("Albatross", "Mass"), ("Kestrel", "Space"))]
HIVES = []
