"""A bird's lung, with the core in the middle of it: a bundle of straight pipes that the air goes through one way only, with a thin bag at each end.

We breathe in and out of the same place, so old air is always in the way of new. A bird does not. The bags do the pumping and the lung never stops.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onlyoneway"
SEED = 1877
NAME = "Over the Top of Everest"
DESCRIPTION = "You breathe in, and then you have to breathe it all out again by the same door, and there is always some left behind. A goose thinks that this is very funny. A goose has bags for the breathing and pipes for the using, and the air goes in at the back and along and out at the front, and it is always new. That is how they get over the mountains at night, talking. The core is in the middle of the pipes. Go in through a bag, choose a pipe and go with the wind. All along the sides are small rooms where it is let into the blood. You cannot turn round. Nobody has ever needed to."
ORIGIN = {
    "maker": "a goose, and a hundred and fifty million years of geese and nearly geese",
    "today": "she is at eight thousand metres and is telling the others about it",
    "needs": "a road with many lanes that all go the same way",
}
PIPE, BLOOD, BAG = W.TEAMS
AX = W.unit([0.97, 0.16, 0.12])
UP0 = np.array([0.0, 1.0, 0.0])
S = W.unit(UP0 - AX * float(UP0 @ AX))
T = np.cross(AX, S)
UP = UP0


def ok(p, lo=448, hi=1130):
    return lo < np.linalg.norm(p) < hi


def way(a, r):
    """One pipe: straight at both ends and bowed out round the core in between."""
    P = []
    for x in np.linspace(-700, 700, 60):
        b = math.cos(math.pi * x / 1400) ** 2
        q = r * (0.62 + 0.0) + (560 + 0.58 * r - 0.62 * r) * b
        P.append(AX * x + (S * math.cos(a) + T * math.sin(a)) * q)
    return np.array(P)


def pipes(w):
    """The pipes: hoops of six plates with a gap at every other hoop where the small rooms open, and blood wound round the outside."""
    lanes = [(math.tau * k / 13 + 0.1, 560) for k in range(13)]
    for k, (a, r) in enumerate(lanes):
        o = S * math.cos(a) + T * math.sin(a)
        if float(o @ np.array([0.0, 0.25, 1.0])) > 0.62:                      # a window in the bundle towards the first view
            continue
        P = way(a, r)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        n = int(s[-1] / 50)
        R = 76
        last = None
        for i in range(n * 2):
            q = (i + 0.5) / (n * 2) * s[-1]
            j = min(len(P) - 2, max(1, int(np.searchsorted(s, q))))
            g = W.unit(P[j + 1] - P[j - 1])
            c = P[j - 1] + (P[j] - P[j - 1]) * ((q - s[j - 1]) / max(1e-6, s[j] - s[j - 1]))
            u = W.unit(o - g * float(o @ g))
            v = np.cross(g, u)
            if i % 2 == 0:
                for e in range(7):
                    f = math.tau * (e + 0.5 * (i // 2 % 2)) / 7
                    d = u * math.cos(f) + v * math.sin(f)
                    if (i // 2) % 3 == 2 and e % 2 == 0:
                        continue
                    if ok(c + d * R):
                        w.part = "pipe"
                        w.plate(c + d * R, d, g, (math.tau * R / 7 * 0.88, 7, 45), W.BLUE if k % 2 else PIPE)
            f = q / 74 + k
            b = c + (u * math.cos(f) + v * math.sin(f)) * (R + 25)
            if last is not None:
                p, d = (b + last) / 2, b - last
                if ok(p) and (k + i // 26) % 2 == 0:
                    gg = W.unit(d)
                    nn = W.unit(p - c)
                    w.part = "blood"
                    w.plate(p, W.unit(nn - gg * float(nn @ gg)), gg, (40, 13, np.linalg.norm(d) * 0.94), BLOOD)
            last = b


def bags(w):
    """The bags: thin skins in long patches with fine seams, five at the back and four in front, each open towards the pipes."""
    rng = np.random.default_rng(SEED)
    for s, count in ((-1, 5), (1, 4)):
        for k in range(count):
            a = math.tau * k / count + (0.3 if s > 0 else 0.0)
            o = S * math.cos(a) + T * math.sin(a)
            c = AX * s * 800 + o * 330
            R = 225 if s < 0 else 205
            for i in range(9):
                th = math.pi * (i + 0.5) / 9
                m = max(5, int(math.tau * R * math.sin(th) / 76))
                for j in range(m):
                    f = math.tau * (j + 0.5 * (i % 2)) / m
                    d = AX * s * math.cos(th) + (S * math.cos(f) + T * math.sin(f)) * math.sin(th)
                    if math.cos(th) < -0.55 or float(d @ np.array([0.0, 0.2, 1.0])) > 0.60 and o[2] > 0.2:
                        continue
                    wob = R * (1 + 0.06 * math.sin(3 * f + k) * math.sin(th))
                    p = c + d * wob
                    if ok(p):
                        w.part = "bag"
                        w.plate(p, d, AX * -math.sin(th) * s + (S * math.cos(f) + T * math.sin(f)) * math.cos(th), (math.tau * R * math.sin(th) / m * 0.93, 7, 72), W.BLUE if j % 5 == 0 else BAG)
    for k in range(190):                                                     # new air, long and thin, all pointing the same way
        a, r = rng.uniform(0, math.tau), rng.uniform(80, 960)
        x = rng.uniform(-1050, 1050)
        p = AX * x + (S * math.cos(a) + T * math.sin(a)) * r
        if ok(p, 520, 1100) and p[2] < 420:
            z = rng.uniform(34, 74)
            w.part = "air"
            w.plate(p, S * math.cos(a) + T * math.sin(a), AX, (9, 6, z), W.BLUE if k % 3 else BLOOD)


def build(w):
    pipes(w)
    bags(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "blood", "pipe", "bag", "air")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 180, 1130], [0, 0, 0], 118),
    "pipes": eye([-620, 380, 820], [120, 160, 0], 104),
    "bag": eye(AX * -1000 + np.array([0.0, 120.0, 620.0]), AX * -300, 104),
    "above": eye([200, 1100, 160], [0, 0, 0], 112, [0, 0, -1]),
}
PARTS = {"nucleus": "Oilrig", "membrane": "Churchorgan", "cytoplasm": ("Bloodstream", "streams"), "sky": "Divers"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crane", "Space", 3), ("Albatross", "Mass", 1), ("Swift", "Time", 5), ("Tern", "Charge", 4))]
HIVES = []
