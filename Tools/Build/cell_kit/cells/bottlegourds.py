"""Bottle gourds on a pergola, dried on the vine, some with a round door cut in them for the martins.

People have hung gourds out for purple martins for so long that in the east of the continent the birds nest nowhere else.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "bottlegourds"
SEED = 883
NAME = "Bottle Gourds"
DESCRIPTION = "Gourds as big as houses, hung from a round pergola and left to dry, some like bottles, some like kettles, some like clubs. Somebody has cut a round door in many of them for the martins. The door is your size too, and the room inside goes up into the neck."
ORIGIN = {
    "maker": "a living vine, and people who hung houses for birds",
    "today": "a fruit is a crystal and nothing else",
    "needs": "a fruit that dries to a shell and is then a hive for whoever moves in",
}
N = 22
ROOF = 1120


def bottle(v, S):                                               # crown, neck, waist, belly
    if v < 0.42:
        q = v / 0.42
        return S * (0.10 + 0.34 * math.sin(math.pi * min(1, 0.05 + q * 0.92)) ** 0.8 + 0.06 * q), -S * 0.95 * q
    q = (v - 0.42) / 0.58
    return S * (0.16 + 0.78 * math.sin(math.pi * (0.03 + 0.90 * q)) ** 0.85), -S * (0.95 + 1.45 * (1 - math.cos(math.pi * q)) / 2)


def club(v, S):                                                 # long and slim, a little heavier at the end
    return S * (0.10 + 0.30 * math.sin(math.pi * (0.04 + 0.90 * v ** 1.5)) ** 0.7), -S * 3.1 * v


def kettle(v, S):                                               # a round one with a short neck
    if v < 0.2:
        return S * (0.13 + 0.05 * v / 0.2), -S * 0.35 * v / 0.2
    q = (v - 0.2) / 0.8
    return S * (0.12 + 0.88 * math.sin(math.pi * (0.03 + 0.90 * q)) ** 0.8), -S * (0.35 + 1.55 * (1 - math.cos(math.pi * q)) / 2)


def build(w):
    feet = T.spread(N, 883, jitter=0.4)
    teams = T.share([(1.2, 0.7, 1.0)[i % 3] for i in range(N)])
    for i, d in enumerate(feet):
        dom = teams[i]
        band = T.after(dom)
        kind = (bottle, club, kettle)[i % 3]
        S = (135, 118, 118)[i % 3] * (1.0, 0.82, 1.12, 0.92)[i % 4]
        top = d * (ROOF - 46 - 34 * (i % 3))
        sway = T.round_about(d, i * 1.9)
        up = W.unit(d + sway * 0.10 * math.sin(i))
        n, m = (20, 15) if kind is not club else (12, 17)
        door = (lambda a, b: a in (0, 1, 2, 3, 4) and 9 <= b <= 11 and not (a in (0, 4) and b != 10)) if kind is bottle else \
               (lambda a, b: a in (0, 1, 2, 3, 4) and 6 <= b <= 9 and not (a in (0, 4) and b in (6, 9))) if kind is kettle else None
        open_ = door is not None and i % 4 != 3
        stripe = (lambda a, b: band if a % 4 == 2 and b > 1 else dom) if i % 2 else (lambda a, b: band if b in (5, 6) else dom)
        w.part = "gourd"
        T.turned(w, top, up, lambda v: kind(v, S), n, m, stripe, skip=door if open_ else None, thick=8, k=i * 1.3)
        w.part = "stalk"                                        # the stalk, and the scar of the flower below
        w.rod([top + up * 6, top + up * 26 + sway * 5, d * (ROOF - 8)], 15, 15, 20, T.after(dom, 2))
        r, h = kind(1.0, S)
        w.plate(top + up * (h - 7), up, sway, (18, 8, 18), band)
        if open_:                                               # a rim round the door, and a perch below it
            x, y = W.tangent_pair(up)
            u = i * 1.3 + math.tau * 2.5 / n
            o = x * math.cos(u) + y * math.sin(u)
            r, h = kind((10.5 if kind is bottle else 8) / m, S)
            c = top + up * h + o * (r + 9)
            w.part = "door"
            w.ring(c, o, S * (0.46 if kind is bottle else 0.58), 10, 9, 14, T.after(dom, 2))
            w.rod([c - up * S * 0.72 + o * q for q in (6, 34, 62)], 9, 9, 27, T.after(dom, 2))
    # the pergola: posts, and a net of poles between their heads
    posts = T.spread(N, 883, jitter=0.4)
    near = lambda a, k: sorted(range(N), key=lambda j: -posts[a] @ posts[j])[1:k + 1]
    beams = sorted({tuple(sorted((a, b))) for a in range(N) for b in near(a, 3)})
    w.part = "beam"
    for z, (a, b) in enumerate(beams):
        T.liana(w, posts[a] * ROOF, posts[b] * ROOF, 30, W.TEAMS[z % 3], thick=13, leaves=0.0, wave=16, step=44)
        w.part = "leaf"
        for q in (0.25, 0.5, 0.75):
            p = W.unit(posts[a] * (1 - q) + posts[b] * q)
            o = T.round_about(p, z * 1.7 + q * 9)
            c = p * (ROOF - 34) + o * 20
            for m in range(5):                                  # a leaf of five lobes, held flat to the light
                g = W.unit(o * math.cos((m - 2) * 0.62) + np.cross(p, o) * math.sin((m - 2) * 0.62))
                w.plate(c + g * 34, p, g, (25, 4, 46 - 6 * abs(m - 2)), W.TEAMS[(z + 1) % 3])
        w.part = "beam"
    # seedlings and the ones that fell
    for i, d in enumerate(T.spread(8, 91, jitter=0.4)):
        dom = W.TEAMS[i % 3]
        o = T.round_about(d, i * 2.2)
        c = d * (T.FLOOR + 62) + o * 60
        w.part = "fallen"
        T.turned(w, c, o, lambda v: bottle(v, 78), 14, 11, lambda a, b: T.after(dom) if a % 4 == 0 else dom, skip=(lambda a, b: a < 5 and b > 6) if i % 2 else None, thick=7, k=i)
        for j in range(4):
            b = T.ground(d, T.round_about(d, i + 0.6 + j * math.tau / 4), 165, 2)
            w.sow(b, b, W.BED)


F = T.spread(N, 883, jitter=0.4)
D0 = F[6]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "bottle": {"pos": (D0 * 720 + X0 * 400).tolist(), "target": (D0 * 900).tolist(), "fov": 84},
    "among": {"pos": (F[9] * 660 + W.tangent_pair(F[9])[0] * 300).tolist(), "target": (F[12] * 900).tolist(), "fov": 96},
    "below": {"pos": (F[5] * 520 + W.tangent_pair(F[5])[1] * 120).tolist(), "target": (F[5] * 1000).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Shewonitatthefair", "membrane": "Monkeyvines", "cytoplasm": ("Harvest", "twine"), "sky": "Hearth"}
FLORA = [
    {"species": "Poppy", "element": "Charge", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Allium", "element": "Space", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Time", "count": 9, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "Marram", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Charge"), ("Swallow", "Space"), ("Hare", "Mass"), ("Ladybird", "Time"), ("Butterfly", "Space"), ("WeaverBird", "Mass"))]
HIVES = [("Bee Hive", "Charge")]
