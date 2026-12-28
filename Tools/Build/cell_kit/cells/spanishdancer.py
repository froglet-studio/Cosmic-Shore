"""A Spanish dancer, the sea slug that swims by throwing its whole skirt, caught in a turn round the core.

One sheet does everything: it goes most of the way round, wide as a road, and its two edges ruffle more and more the further they are
from the back. The gills stand on it like a small tree and the two horns lead.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "spanishdancer"
SEED = 257
NAME = "The Skirt"
DESCRIPTION = "A sea slug swims by dancing. Its skirt sweeps nearly the whole way round the core in ruffles, and you can ride the folds like waves, dive under the hem, and cut through the feathers of its gills."
PARTS = {"nucleus": "Castanets", "membrane": "Hundredstrokes", "cytoplasm": ("Ballgown", "streams"), "sky": "Timeofitslife"}
ORIGIN = {
    "maker": "a living sea slug, startled off a living reef in the middle of the night",
    "today": "swimmers push with a tail or a fin and the rest of them keeps still",
    "needs": "a body that is all wave: a swimmer whose every edge moves, and carries a vessel that rides it",
}
Y = W.unit(np.array([0.34, 0.90, 0.26]))
Z = W.unit(np.array([0.10, 0.0, -0.99]) - Y * (np.array([0.10, 0.0, -0.99]) @ Y))
X = np.cross(Y, Z)
BACK, HEM, GILL = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
SPAN = 5.35                                              # how far round, in radians


def spine(u):
    """The line of the back: round the core, rising from tail to head."""
    a = -0.5 + SPAN * u
    y = -250 + 560 * u + 60 * math.sin(2 * a)
    r = 800 + 24 * math.sin(3 * a)
    h = math.sqrt(max(300.0 ** 2, r * r - y * y))
    return (Z * math.cos(a) + X * math.sin(a)) * h + Y * y


def half(u):
    return 445 * math.sin(math.pi * (0.05 + 0.90 * u)) ** 0.55


def sheet(u, v, lift=0.0):
    """v -1..1 across the skirt."""
    c = spine(u)
    z = W.unit(spine(min(1, u + 0.004)) - spine(max(0, u - 0.004)))
    o = W.unit(c - z * (c @ z))
    s0 = np.cross(z, o)
    s0 = s0 if s0 @ Y < 0 else -s0                        # outward is downward, like a skirt in a turn
    s = s0 * 0.60 + o * 0.80
    o = o * 0.60 - s0 * 0.80
    e = abs(v) ** 1.9
    side = 1 if v > 0 else -1
    phase = SPAN * 11.0 * u + side * 0.8
    ruffle = 150 * e * math.sin(phase) + 34 * abs(v) ** 4 * math.sin(3.1 * phase + 1)
    curl = 40 * abs(v) ** 2 + 40 * math.sin(phase * 0.5 + 1.2) * abs(v) ** 1.4
    p = c + s * v * half(u) * (1 - 0.16 * e * math.cos(phase)) + o * (ruffle + curl + lift) + z * 60 * e * math.cos(phase)
    r = np.linalg.norm(p)
    return p * (min(1118.0, max(492.0, r)) / r)


def skirt(w):
    U, V = 138, 19
    for i in range(U):
        u = (i + 0.5) / U
        for j in range(V):
            v = -1 + 2 * (j + 0.5) / V
            p = sheet(u, v)
            x = sheet(u, v + 1.0 / V) - sheet(u, v - 1.0 / V)
            y = sheet(min(1, u + 0.5 / U), v) - sheet(max(0, u - 0.5 / U), v)
            q = abs(v)
            if q > 0.94:
                dom = W.BLUE
            elif q > 0.66:
                dom = HEM
            elif (i % 8 in (0, 1)) and (j - 9) % 4 == 0 and q < 0.6:
                dom = GILL                               # spots down the back
            else:
                dom = BACK
            w.part = "skirt"
            w.plate(p, np.cross(x, y), y, (np.linalg.norm(x) * 0.88, 13, np.linalg.norm(y) * 0.88), dom)
    w.part = "vein"
    for i in range(3, 52, 2):                            # the folds are held out by fine ribs
        u = i / 53
        for m in (-1, 1):
            w.rod([sheet(u, m * v, 15) for v in np.linspace(0.16, 0.90, 12)], 13, 11, 40, W.BLUE, normal=W.unit, taper=lambda t: 1.2 - 0.7 * t)


def ends(w):
    c, h = sheet(0.16, 0), 0.16                          # the gills: six feathered plumes in a ring
    o = W.unit(c)
    z = W.unit(spine(h + 0.01) - spine(h))
    z = W.unit(z - o * (z @ o))
    s = np.cross(z, o)
    for k in range(7):
        a = k * math.tau / 7
        g = z * math.cos(a) + s * math.sin(a)
        P = [hold(c + o * (290 * math.sin(1.5 * t)) + g * (40 + 190 * t * t)) for t in np.linspace(0, 1, 12)]
        w.part = "gill"
        w.rod(P, 26, 18, 40, GILL, normal=g, taper=lambda t: 1.3 - 0.8 * t)
        for i in range(2, 12):
            zz = W.unit(P[i] - P[i - 1])
            ss = W.unit(np.cross(zz, g))
            L = 74 * math.sin(math.pi * (0.12 + 0.80 * i / 12))
            for m in (-1, 1):
                q = W.unit(ss * m + zz * 0.6)
                w.plate(P[i] + q * L * 0.56, W.unit(np.cross(q, zz)), q, (20, 9, L), GILL)
                w.plate(P[i] + q * L * 1.10 + zz * 8, W.unit(np.cross(q, zz)), W.unit(q + zz * 0.6), (13, 7, L * 0.5), HEM)
    for m in (-1, 1):                                    # the two horns, ringed
        c = sheet(0.93, m * 0.24)
        o = W.unit(c)
        z = W.unit(spine(1.0) - spine(0.97))
        g = W.unit(o * 0.8 + z * 0.7 + np.cross(z, o) * m * 0.3)
        w.part = "horn"
        B.Body(lambda t: hold(c + g * 250 * t), [(0, 42), (0.35, 34), (0.6, 46), (1, 12)]).lay(w, 11, 26, lambda t, f, i, k: HEM if i % 2 and t > 0.4 else GILL, thick=13, stagger=0.5)


def hold(p, lo=480.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def reef(w):
    """The reef it left: vase sponges and plates of coral on the wall, below and behind."""
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 500, 0.17):
        if n >= 34 or d @ Y > 0.05 or d @ Y < -0.92 or (d @ Z > 0.55 and d @ Y > -0.5):
            continue
        L = rng.uniform(150, 250)
        if not all(rm.free(d * q, 82, 14) for q in (1100, 1100 - L * 0.6, 1130 - L)):
            continue
        u, v = W.tangent_pair(d)
        lean = (u * math.cos(n) + v * math.sin(n)) * 0.25
        if n % 3 == 2:                                   # a stack of coral plates
            w.part = "coral"
            for q in range(3):
                c = d * (1120 - 62 * q) + (u * math.cos(n + 2 * q) + v * math.sin(n + 2 * q)) * 26
                R = 100 - 18 * q
                w.ring(c, W.unit(-d + lean), R * 0.36, R * 0.62, 13, 8, GILL, face="axis")
                w.ring(c - d * 6, W.unit(-d + lean), R * 0.92, R * 0.52, 13, 15, W.BLUE if q == 1 else HEM, face="axis")
        else:
            w.part = "sponge"
            f = lambda s: d * (1140 - L * s) + lean * L * s * s
            B.Body(f, [(0, 34), (0.4, 62), (0.85, 74), (1, 86)], back=u).lay(w, 6, 34, GILL if n % 2 else BACK, thick=13, stagger=0.5)
            if n % 4 == 0:
                w.sow(f(1.0) - d * 20, -d, W.LEDGE)
        rm.see()
        n += 1


def build(w):
    skirt(w)
    ends(w)
    reef(w)
    B.first(w, "horn", "gill")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.WATER, 9, air=(560, 1080))
    B.plots(w, W.LEDGE, 6, air=(600, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Y * 1090 + Z * 330).tolist(), "target": (0, 0, 0), "fov": 106},
    "side": {"pos": (Z * 760 - X * 560 + Y * 640).tolist(), "target": (0, 0, 0), "fov": 106},
    "gills": {"pos": (W.unit(spine(0.16)) * 1130 + Y * 260 + Z * 200).tolist(), "target": (spine(0.16) * 0.9).tolist(), "fov": 96},
    "under": {"pos": (X * 120 - Y * 1080).tolist(), "target": (Y * 120).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaFan", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": "SpanishDancer", "element": e, "count": 4, "spec": "spanish_dancer"} for e in ("Time", "Charge")] + [
    {"species": s, "element": e, "count": 4} for s, e in (("Seahorse", "Time"), ("Krill", "Mass"), ("Copepod", "Space"))]
HIVES = []
