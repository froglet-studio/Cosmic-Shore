"""A feather star swimming, with the core for the place where its arms meet.

For a hundred million years everything like it was a flower on a stalk. This kind had another idea.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "featherstar"
SEED = 751
NAME = "It Got Up and Left"
DESCRIPTION = "A feather star has let go of the reef and is swimming, five arms up and five arms down and then the other way about. The core is in the middle of it. Fly out along an arm with the feathers closing on both sides of you, round the curl at the tip, and back in down the next. It has only ever been mistaken for a flower."
PARTS = {"nucleus": "Thisisnottheallotment", "membrane": "Reefwall", "cytoplasm": ("Eelgrass", "streams"), "sky": "Shehasbeenreadysincesix"}
ORIGIN = {
    "maker": "a living feather star and a current that had started bringing the wrong things",
    "today": "a plant is planted and stays there",
    "needs": "a plant that leaves: it holds on and feeds like a flower for as long as the place is good, then lets go, swims somewhere better and takes hold again",
}
Y = W.unit(np.array([0.10, 0.93, 0.34]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RISE, FALL, ARM = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def arm(w, f, lift):
    """One arm with its barbs. `lift` 1 is on the way up, -1 on the way down."""
    d = X * math.sin(f) + Z * math.cos(f)
    t = np.cross(Y, d)
    if lift > 0:
        P = [d * 130 - Y * 560, d * 520 - Y * 480, d * 780 - Y * 60, d * 660 + Y * 480, d * 640 + Y * 800, d * 860 + Y * 690, d * 880 + Y * 560]
    else:
        P = [d * 130 - Y * 560, d * 480 - Y * 560, d * 860 - Y * 420, d * 1040 - Y * 120, d * 960 - Y * 640, d * 780 - Y * 860, d * 620 - Y * 830]
    path = B.path([hold(p, 540, 1060) for p in B.bezier(P, 60)], 50)
    S = [path(s) for s in np.linspace(0, 1, 240)]
    L = sum(np.linalg.norm(S[i + 1] - S[i]) for i in range(239))
    n = int(L / 38)
    dom = RISE if lift > 0 else FALL
    for i in range(n):
        s = (i + 0.5) / n
        p, g = path(s), W.unit(path(min(1, s + 0.01)) - path(max(0, s - 0.01)))
        o = W.unit(np.cross(g, t))
        w.part = "arm"
        r = 50 * (1.05 - 0.75 * s)
        w.plate(p, o, g, (r, r * 0.8, 34), W.BLUE if i % 7 == 6 else ARM)
        long = 176 * math.sin(math.pi * min(1, 0.16 + 0.84 * s)) ** 0.7
        for m in (-1, 1):
            q = W.unit(t * m + g * 0.62 + o * 0.22 * (1 if i % 2 else -1))
            a = p + t * m * (r / 2 + 5)
            k = max(1, int(long / 52))
            pts = [hold(a + q * long * e - o * 0.0009 * (long * e) ** 2, 476, 1130) for e in np.linspace(0.04, 1, k + 1)]
            w.part = "barb"
            w.rod(pts, 15, 12, long / k, W.BLUE if i % 9 == 4 else dom, normal=o, taper=lambda v: 1.2 - 0.6 * v)


def middle(w):
    w.part = "cup"
    ball(w, -Y * 566, (X, Z, Y), (170, 170, 66), 120, (38, 17, 38), lambda q, d: W.BLUE if q % 6 == 0 else ARM)
    for k in range(14):                                                    # the little hooks it was holding on by
        f = math.tau * k / 14 + 0.1
        d = X * math.sin(f) + Z * math.cos(f)
        r = 60 + 60 * (k % 2)
        P = B.bezier([-Y * 640 + d * r, -Y * 760 + d * (r + 90), -Y * (890 + 30 * (k % 3)) + d * (r + 110), -Y * 930 + d * (r + 10)], 16)
        w.part = "hook"
        w.rod(W.resample(np.array(P), 34), 25, 22, 33, FALL if k % 2 else RISE, normal=np.cross(Y, d), taper=lambda v: 1.2 - 0.6 * v)


def reef(w):
    """What it was sitting on, going away underneath."""
    for q, d in enumerate(W.fibonacci(900)):
        if d[1] > -0.80:
            continue
        r = 1060 + 38 * math.sin(7 * d[0] + 2) * math.sin(8 * d[2])
        out = W.unit(-(X * d[0] + Y * d[1] + Z * d[2]))
        w.part = "reef"
        w.plate(-out * r, out, W.unit(X + out * 0.01), (66, 30, 66), W.BLUE if q % 4 else ARM)


def build(w):
    for k in range(12):
        arm(w, math.tau * k / 12 + 0.13, 1 if k % 2 else -1)
    middle(w)
    reef(w)
    B.first(w, "arm", "cup", "hook", "barb", "reef")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(60, 830, 810).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
    "side": {"pos": at(0, 60, 1160).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
    "arm": {"pos": at(420, 40, 940).tolist(), "target": at(560, -200, 0).tolist(), "fov": 96},
    "below": {"pos": at(-420, -760, 760).tolist(), "target": at(0, -520, 0).tolist(), "fov": 104},
}
FLORA = [
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("FeatherStar", "Mass"), ("FeatherStar", "Time"), ("Angelfish", "Space"), ("Brittlestar", "Charge"))]
HIVES = []
