"""A germ, the second time it comes.

The first time, nobody knew it. A great many cells each held up a different shape, and one of them happened to fit. That one was copied, and one copy was
kept for years with nothing to do. Now the same spikes have turned up again, and the answer is already made: a thing like a Y, with two hands alike and a
tail that says to anyone passing, this one. They tie it down and tie it to its friends, and something large is coming up underneath with its mouth open.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "metbefore"
SEED = 1049
NAME = "We Have Met Before"
DESCRIPTION = "A germ came back, and it has been recognised. The core is inside it, and it stands all over in spikes. Each great Y has two hands, and has shut both of them on spikes made to fit. Fly under the arms, spike to spike. The thing coming up from below with its mouth open is on your side."
ORIGIN = {
    "maker": "a body that kept one copy of the right answer for years, in case",
    "today": "a creature meets every danger for the first time",
    "needs": "a cell that remembers what has harmed it, and makes the shape that fits",
}
HAND, EATER, SPIKE = W.TEAMS
SPIKES = 15
DOWN = np.array([0.0, 0.0, -1.0])


def tube(w, line, girth, step, flat, up, dom):
    """A smooth limb: rings of plates along a line. girth(s) is how thick it is there, flat how much thinner it is one way."""
    P = W.resample(np.array(line), step)
    n = len(P)
    for m in range(n):
        s = m / max(n - 1, 1)
        ax = W.unit(P[min(m + 1, n - 1)] - P[max(m - 1, 0)])
        x = W.unit(np.cross(up, ax))
        y = np.cross(ax, x)
        r = girth(s)
        k = 10
        for i in range(k):
            q = math.tau * (i + 0.5 * (m % 2)) / k
            o = x * math.cos(q) * r + y * math.sin(q) * r * flat
            nrm = W.unit(x * math.cos(q) * flat + y * math.sin(q))
            w.plate(P[m] + o, nrm, ax, (math.tau * r * (1 + flat) / 2 / k * 0.95, 13, step * 0.92), dom(s))


def spike(w, c, d, stalk, size, turn):
    """A stalk of three strands and one head with three lobes, like a bud."""
    x, y = W.tangent_pair(d)
    w.part = "stalk"
    for k in range(3):
        P = [c + d * stalk * s + (x * math.cos(turn + math.tau * k / 3 + 2.6 * s) + y * math.sin(turn + math.tau * k / 3 + 2.6 * s)) * size * (0.30 + 0.16 * s) for s in np.linspace(0, 1, 5)]
        w.rod(np.array(P), size * 0.30, size * 0.30, size * 0.75, W.BLUE, fill=0.95)
    w.part = "head"
    rows = 5
    for m in range(rows):
        t = (m + 0.5) / rows
        r = size * 1.42 * math.sin(math.pi * (0.13 + 0.77 * t)) ** 0.8
        n = max(int(math.tau * r / (size * 0.56)), 6)
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            lobe = 1 + 0.17 * math.cos(3 * (q - turn))
            o = x * math.cos(q) + y * math.sin(q)
            slope = math.cos(math.pi * (0.13 + 0.77 * t))
            nrm = W.unit(o + np.cross(d, o) * 0.45 * math.sin(3 * (q - turn)) - d * slope * 0.9)
            w.plate(c + d * (stalk + size * 2.1 * t) + o * r * lobe, nrm, W.unit(d + o * slope), (size * 0.50, size * 0.17, size * 0.46), SPIKE)
    w.plate(c + d * (stalk + size * 2.16), d, x, (size * 0.62, size * 0.17, size * 0.62), SPIKE)


def why(w, hinge, tail, hands, scale=1.0):
    """One Y: a tail, a hinge, and an arm to each hand. Each limb has a waist, because it is two folds end to end."""
    plane = W.unit(np.cross(hands[0] - hinge, hands[1] - hinge))

    def girth(s):
        return 47 * scale * (0.74 + 0.26 * abs(math.sin(math.tau * s)))

    def dom(s):
        return W.BLUE if 0.44 < s < 0.56 else HAND
    for h in hands:
        w.part = "arm"
        u = W.unit(h - hinge)
        tube(w, [hinge + u * 40 * scale, h - u * 34 * scale], girth, 40 * scale, 0.72, plane, dom)
        w.part = "hand"                                                   # two fingers, closed on it
        across = np.cross(plane, u)
        for e in (-1, 1):
            w.rod(np.array([h - u * 40 * scale + across * e * 34 * scale, h + across * e * 74 * scale, h + u * 62 * scale + across * e * 76 * scale]), 28 * scale, 40 * scale, 34 * scale, W.BLUE, normal=plane, fill=0.95)
    w.part = "tail"
    u = W.unit(tail)
    tube(w, [hinge + u * 34 * scale, hinge + tail], lambda s: girth(s) * 1.12, 40 * scale, 0.72, plane, dom)
    w.part = "hinge"
    for e in (-1, 1):
        w.plate(hinge + plane * e * 26 * scale, plane, u, (66 * scale, 18, 66 * scale), W.BLUE)


def build(w):
    rng = w.rng
    seats = [d for d in W.fibonacci(SPIKES)]
    w.part = "coat"                                                       # the germ's own skin, stolen from the last cell it was in: small tiles, in patches
    for i, d in enumerate(W.fibonacci(760)):
        near = max(float(d @ e) for e in seats)
        if near > math.cos(0.12) or math.sin(4 * d[0] + 2) + math.sin(4 * d[1] + 1) + math.sin(3 * d[2]) > 0.9:
            continue
        w.plate(d * 452, d, W.tangent_pair(d)[0], (42, 20, 42), W.BLUE)
    tips = []
    for n, d in enumerate(seats):
        spike(w, d * 446, d, 112, 70, 1.3 * n)
        tips.append(d * 690)
    # the smaller germs that came with it
    others = []
    for n, d in enumerate((W.unit(np.array(v, float)) for v in ((0.9, -0.55, 0.30), (-0.75, 0.75, 0.40), (-0.95, -0.55, 0.05), (0.35, 0.5, 0.95)))):
        c = d * 985
        others.append(c)
        w.part = "other"
        for i, e in enumerate(W.fibonacci(46)):
            w.plate(c + e * 88, e, W.tangent_pair(e)[0], (40, 12, 40), W.BLUE)
        for i, e in enumerate(W.fibonacci(11)):
            if np.linalg.norm(c + e * 190) < 1140:
                spike(w, c + e * 90, e, 30, 27, i)
    def clear(p, r):
        return all(np.linalg.norm(p - c) > r + 190 for c in others)
    # the Ys that hold two spikes of the one germ: a gate each
    used = set()
    pairs = sorted((math.acos(min(1.0, float(a @ b))), i, j) for i, a in enumerate(seats) for j, b in enumerate(seats) if i < j)
    for ang, i, j in pairs:
        if ang > 1.12 or i in used or j in used:
            continue
        m = W.unit(seats[i] + seats[j])
        if not clear(m * 960, 40):
            continue
        t = W.unit(np.cross(m, tips[i] - tips[j]))                        # it lies over on one side, so that from outside it is a whole Y
        t = max((t, -t), key=lambda v: min(np.linalg.norm(W.unit(m * 870 + v * 420) * 900 - c) for c in tips + others))
        why(w, W.unit(m * 880 + t * 210) * 900, W.unit(m * 860 + t * 560) * 985 - W.unit(m * 880 + t * 210) * 900, (tips[i] + m * 62 + t * 40, tips[j] + m * 62 + t * 40), 1.15)
        used |= {i, j}
    # and the ones that tie a small germ to the great one
    for c in others:
        i = min((k for k in range(SPIKES) if k not in used), key=lambda k: np.linalg.norm(tips[k] - c), default=None)
        if i is None or np.linalg.norm(tips[i] - c) > 620:
            continue
        a, b = tips[i] + seats[i] * 46, c + W.unit(tips[i] - c) * 190
        side = W.unit(np.cross(a - b, seats[i]) + 0.01)
        h = (a + b) / 2 + W.unit(np.cross(side, a - b)) * 120
        if np.linalg.norm(h) < np.linalg.norm((a + b) / 2):
            h = (a + b) - h
        h = h * min(1, 940 / np.linalg.norm(h))
        why(w, h, W.unit(h - (a + b) / 2 + h * 0.2) * 180, (a, b), 0.9)
        used.add(i)
    # the eater: a ruffled cup coming up from below
    w.part = "eater"
    rows = 15
    for m in range(rows):
        s = m / (rows - 1)
        a = 0.10 + 1.30 * s
        n = max(int(math.tau * 1120 * math.sin(a) / 92), 6)
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            ruffle = math.sin(9 * q + 2.2 * s) * 62 * s ** 1.6
            lift = 0.17 * math.sin(3 * q + 0.7) * s ** 2
            aa = a + lift
            u = np.array([math.sin(aa) * math.cos(q), math.sin(aa) * math.sin(q), -math.cos(aa)])
            t = np.array([-math.sin(q), math.cos(q), 0.0])
            slope = math.cos(9 * q + 2.2 * s) * 9 * 62 * s ** 1.6 / (1120 * math.sin(aa))
            r = 1092 - 62 * s ** 1.6 + ruffle
            w.plate(u * r, W.unit(u - t * slope), W.unit(np.cross(u, t)), (84 * math.sqrt(1 + slope * slope), 9, 82), W.BLUE if m % 4 == 2 else EATER)
    w.part = "feeler"                                                     # and the small hands on it that know the tail of a Y when they feel one
    for i, d in enumerate(W.fibonacci(110)):
        if d[2] > -0.42:
            continue
        x, y = W.tangent_pair(d)
        q = 2.4 * i
        P = np.array([d * (1040 - 92 * s) + (x * math.cos(q) + y * math.sin(q)) * 34 * s * s for s in np.linspace(0, 1, 4)])
        w.rod(P, 20, 20, 32, EATER, fill=0.94)
        w.plate(P[-1] - d * 14, d, x, (44, 13, 44), W.BLUE)
    k = 0
    for d in W.fibonacci(90):
        if d[2] > -0.30:
            continue
        w.sow(d * 1030, -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        k += 1
        if k == 24:
            break
    land.first(w, "head", "hinge", "arm", "tail", "hand")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": list(up)}


SHOTS = {
    "whole": eye((420, 1010, 120), (-20, 0, -30), 106),
    "mouth": eye((640, -880, 80), (0, 0, -20), 106),
    "under": eye((-760, 380, -160), (260, -120, -880), 104),
    "side": eye((960, 430, 330), (0, 0, 20), 108),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Veins", "cytoplasm": ("Drop", "streams"), "sky": "Tissue"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Wisp", "Space"), ("Glasscud", "Charge"), ("Isopod", "Mass"), ("Plume", "Space"))]
HIVES = []
