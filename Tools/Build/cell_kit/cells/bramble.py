"""A thicket of brambles: canes as long as streets, every one an arch that has come down and rooted at its own tip.

A bramble walks. A cane goes up, bends under its weight, touches ground and starts the next, so a thicket is hoops
beyond hoops. The thorns point back along the cane and they do hurt; the way through is the middle of the arch.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "bramble"
SEED = 201
NAME = "Bramble"
DESCRIPTION = "Thorny canes leap across the core in arches, each one rooted where the last came down. Thread hoop after hoop through the middle, and keep off the thorns."
ORIGIN = {
    "maker": "one living plant that walked round the core, setting down a cane, rooting at its tip and going on",
    "today": "flora set seed near a parent; Charge plants are all danger prisms; no plant roots at its own tip",
    "needs": "a plant whose long shoot takes root where it touches down and starts the next plant there, still joined",
}
CROWNS = T.spread(26, 71, jitter=0.55)


def blossom(w, c, n, r, dom, a0):
    u, v = W.tangent_pair(n)
    for i in range(5):
        a = a0 + i * math.tau / 5
        g = W.unit(u * math.cos(a) + v * math.sin(a) + n * 0.35)
        w.plate(c + g * r * 0.62, W.unit(n - g * 0.35), g, (r * 0.66, 2.2, r * 0.78), dom)
    w.add(c + n * r * 0.2, W.frame(n, u), (r * 0.30, r * 0.30, r * 0.3), W.BLUE)


def berry(w, c, dom, r):
    for i, d in enumerate(W.fibonacci(9)):
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (r * 0.82, r * 0.5, r * 0.82), dom if i % 6 else W.BLUE)


def cane(w, a, b, k, dom, two):
    """From the crown a up and over to b, thorns all along, leaves in threes, flowers or fruit where it turns down."""
    g = math.acos(float(np.clip(a @ b, -1, 1)))
    side = W.unit(np.cross(a, b))
    peak = min(1110.0, T.FLOOR + 150 + g * 560 + 60 * math.sin(k * 1.9))

    def p(t):
        d = W.unit(a * math.sin(g * (1 - t)) + b * math.sin(g * t)) if g > 1e-3 else a
        s = side * (0.11 * math.sin(math.pi * t) * math.sin(k * 2.3) + 0.012 * math.sin(11 * t + k))
        h = (4 * t * (1 - t)) ** 0.62 * (1 + 0.16 * (0.5 - t))
        return W.unit(d + s) * (T.FLOOR + 12 + (peak - T.FLOOR - 12) * h)
    q = W.resample([p(t) for t in np.linspace(0.02, 0.985, 160)], 40)
    P, tan, x, y = T.frames(q)
    n = len(q) - 1
    w.part = "cane"
    fat = lambda t: 1.35 - 0.75 * t
    for i in range(n):                                             # ridged: two angled strips make a five sided cane
        c = (q[i] + q[i + 1]) / 2
        own = dom if i < n * 0.55 else two
        for m in (-1, 1):
            f = W.unit(x[i] * 0.62 + y[i] * m)
            w.plate(c + f * 5.2 * fat(i / n), f, tan[i], (12.5 * fat(i / n), 5, 36.5), own if (i + m) % 9 else W.BLUE)
    w.part = "thorn"
    for i in range(2, n - 1):
        for j in range(1):
            a0 = i * 2.4 + j * math.pi
            o = x[i] * math.cos(a0) + y[i] * math.sin(a0)
            e = W.unit(o - tan[i] * 0.7)
            w.plate(q[i] + o * 9.5 * fat(i / n) + e * 8, tan[i], e, (4.2, 7.5, 21), dom if i < n * 0.55 else two, W.DANGER)
    w.part = "leaf"
    for i in range(3, n - 1, 3):
        o = W.unit(x[i] * math.cos(i * 1.9) + y[i] * math.sin(i * 1.9) + W.unit(q[i]) * 0.5)
        f = W.unit(o + tan[i] * 0.5)
        c = q[i] + o * 12
        own = dom if i < n * 0.55 else two
        w.plate(c + f * 13, W.unit(q[i]), f, (3, 3, 24), own)
        for j in (-1, 0, 1):
            h = W.unit(f + np.cross(W.unit(q[i]), f) * j * 1.15)
            T.leaf(w, c + f * 27 + h * 2, h, W.unit(q[i]), 44 if j == 0 else 36, 30, own, fold=0.32, rib=W.BLUE if j == 0 else None)
    w.part = "flower" if k % 2 else "fruit"
    for i in range(int(n * 0.42), int(n * 0.72), 3):
        o = W.unit(-W.unit(q[i]) + y[i] * (0.8 if i % 4 else -0.8))
        c = q[i] + o * 40
        w.plate(q[i] + o * 20, y[i], o, (3, 3, 22), W.BLUE)
        if k % 2:
            blossom(w, c, o, 22, two if i < n * 0.55 else dom, i)
        else:
            berry(w, c + o * 5, two if i < n * 0.55 else dom, 13)
    m = q[n // 2]
    if k % 3 == 0:
        w.sow(m + W.unit(m) * 14, W.unit(m), W.LEDGE)


def crown(w, d, k, dom):
    """Where canes root: last year's stumps, a fist of roots, fallen leaves."""
    w.part = "stool"
    for j in range(6):
        o = T.round_about(d, j * math.tau / 6 + k)
        g = W.unit(d + o * 0.55)
        h = 34 + 24 * math.sin(j * 2.1 + k)
        w.rod([d * (T.FLOOR + 12) + o * 24 + g * h * t for t in np.linspace(0, 1, 3)], 9, 9, 20, W.BLUE if j % 3 == 0 else dom)
        w.rod([T.ground(d, W.unit(o + np.cross(d, o) * 0.3 * math.sin(5 * t + j)), 30 + 82 * t, 5 + 12 * (1 - t)) for t in np.linspace(0, 1, 5)], 8, 6, 20, dom, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)
    b = T.ground(d, T.round_about(d, k + 0.5), 92, 2)
    w.sow(b, b, W.BED)


def build(w):
    done = set()
    k = 0
    for i, a in enumerate(CROWNS):                                    # short hops to near crowns, one long leap each
        order = np.argsort(-(CROWNS @ a))
        for j in (order[1], order[3], order[8 + i % 3]) if i % 2 else (order[1], order[2], order[6]):
            pair = tuple(sorted((i, int(j))))
            if pair in done:
                continue
            done.add(pair)
            cane(w, a, CROWNS[j], k, W.TEAMS[i % 3], W.TEAMS[int(j) % 3])
            k += 1
    for i, d in enumerate(CROWNS):
        crown(w, d, i, W.TEAMS[i % 3])
    w.part = "litter"
    for i, d in enumerate(T.spread(150, 72, jitter=0.9)):             # red leaves of last year, face down
        if (CROWNS @ d).max() < 0.985:
            f = T.round_about(d, i * 2.4)
            T.leaf(w, d * (T.FLOOR + 10) - f * 18, f, W.unit(d + T.round_about(d, i) * 0.3), 40, 30, W.TEAMS[i % 3], fold=-0.3, rib=W.BLUE if i % 3 == 0 else None)
        if i % 7 == 0:
            w.sow(d * (T.FLOOR + 4), d, W.BED)


A = CROWNS[3]
UA, VA = W.tangent_pair(A)
B = CROWNS[int(np.argsort(-(CROWNS @ A))[1])]
M = W.unit(A + B)
S = W.unit(np.cross(A, B))
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "hoops": {"pos": (W.unit(M + S * .55) * 560).tolist(), "target": (M * 560).tolist(), "fov": 90, "up": M.tolist()},
    "cane": {"pos": (W.unit(A + UA * .35) * 860).tolist(), "target": (W.unit(A - VA * .25) * 760).tolist(), "fov": 80},
    "crown": {"pos": (W.unit(A + VA * .5) * 540).tolist(), "target": (A * 520).tolist(), "fov": 86, "up": A.tolist()},
}
PARTS = {"nucleus": "Knot", "membrane": "Roots", "cytoplasm": ("Burr", "streams"), "sky": "Tissue"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.4},
    {"species": "StarMoss", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.6},
    {"species": "Thistledown", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.2},
    {"species": "Saxifrage", "element": "Charge", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.3},
    {"species": "LanternCap", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hornet", "Charge"), ("Beetle", "Time"), ("Beetle", "Mass"), ("Silkmoth", "Time"), ("Weaver", "Space"), ("Rootvole", "Charge"))]
HIVES = [("Bee Hive", "Time")]
