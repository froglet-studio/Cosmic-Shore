"""Five hundred ants holding on to one another: a cage of living bridges right round the core.

Twelve knots of soldiers float clear of the core. Chains of workers sag from each to its five neighbours, foot to foot,
and a doubled rope comes down from every knot to the ground, where the rest carry cut leaves home in files.
"""
import math

import numpy as np

import world as W

KEY = "antbridge"
SEED = 700
NAME = "Ant Bridge"
DESCRIPTION = "Hundreds of ants have linked legs into bridges and closed them into a cage round the core. Thread the triangles, run beneath a sagging chain, and watch for the soldiers' jaws at the knots."
PARTS = {"nucleus": "Allofyouacross", "membrane": "Itpicksupeverything", "cytoplasm": ("Foragers", "arches"), "sky": "Itwilltakethetuba"}
ORIGIN = {
    "maker": "a living nest of ants on the march, making a shelter out of their own bodies for the night",
    "today": "builders carry and lay prisms (BUILDERS_AND_THIEVES); no creature holds on to another to make a structure",
    "needs": "small creatures that link up: a chain that heals when one is shot out, because the next one reaches across",
}
_phi = (1 + 5 ** 0.5) / 2
_turn = W.frame(W.unit(np.array([0.4, 0.8, 0.45])), W.unit(np.array([0.9, -0.2, 0.3])))
KNOTS = [_turn @ W.unit(np.array(v, float)) for v in ((0, 1, _phi), (0, -1, _phi), (0, 1, -_phi), (0, -1, -_phi), (1, _phi, 0), (-1, _phi, 0), (1, -_phi, 0), (-1, -_phi, 0), (_phi, 0, 1), (-_phi, 0, 1), (_phi, 0, -1), (-_phi, 0, -1))]
FAR = 985.0


def ant(w, c, go, up, size, own, k, soldier=False, reach=1.0):
    """One ant: a two-part belly, a waist, a chest, a head with feelers, and six legs in two joints, front and back ones reaching."""
    go = W.unit(go)
    up = W.unit(up - go * float(up @ go))
    s = np.cross(go, up)
    p = lambda x, y=0.0, z=0.0: c + (go * x + up * y + s * z) * size
    dom = two = W.TEAMS[own % 3]                                 # an ant is one colour, and so is a bridge of them
    w.part = "soldier" if soldier else "ant"
    big = 1.35 if soldier else 1.0
    w.plate(p(-29, 4), up, go - up * 0.15, (18 * size, 15 * size, 17 * size), dom)
    w.plate(p(-44, 2), up, go - up * 0.3, (13 * size, 11 * size, 13 * size), W.BLUE)
    w.plate(p(-16, 3), up, go, (5 * size, 8 * size, 7 * size), two)
    w.plate(p(-1, 3), up, go, (11 * size, 11 * size, 22 * size), dom)
    w.plate(p(20, 4), up, go - up * 0.2, (17 * size * big, 11 * size * big, 15 * size * big), two if soldier else dom)
    for m in (-1, 1):
        if soldier:
            w.rod([p(29, 2, 8 * m), p(42, 1, 14 * m), p(54, 0, 9 * m), p(60, 0, 2 * m)], 5 * size, 4 * size, 14 * size, W.TEAMS[2], W.DANGER, normal=up, taper=lambda t: 1.2 - 0.6 * t)
        else:
            w.plate(p(33, 7, 8 * m), up, go + s * m * 0.6 + up * 0.3, (2.5 * size, 2.5 * size, 17 * size), W.BLUE)
        for j, (x, out, aim) in enumerate(((7, 0.9, 1.0), (0, 1.5, 0.05), (-7, 0.9, -1.0))):
            hip, knee = p(x, 0, 6 * m), p(x + aim * 13, 9, (6 + 15 * out) * m)
            foot = p(x + aim * 34 * reach, -6, (6 + 17 * out) * m) if j != 1 else p(x + 2 * math.sin(k), -13, 32 * m)
            if j == 1:
                w.plate((hip + foot) / 2, up, foot - hip, (3.4 * size, 3.4 * size, np.linalg.norm(foot - hip) * 0.88), two)
                continue
            w.plate((hip + knee) / 2, up, knee - hip, (3.6 * size, 3.6 * size, np.linalg.norm(knee - hip) * 0.88), two)
            w.plate((knee + foot) / 2, up, foot - knee, (3 * size, 3 * size, np.linalg.norm(foot - knee) * 0.9), dom)


def chain(w, a, b, sag, size, own, twist=0.0, lane=0.0):
    """Ants from a to b, each upside down or not as it likes, hanging in a curve that dips toward the core."""
    pts = np.array([a + (b - a) * q for q in np.linspace(0, 1, 60)])
    mid = W.unit(a + b)
    pts = pts - mid * (sag * np.sin(np.pi * np.linspace(0, 1, 60)))[:, None]
    P = W.resample(pts, 78 * size)
    for i in range(len(P) - 1):
        c, f = (P[i] + P[i + 1]) / 2, P[i + 1] - P[i]
        o = W.unit(c)
        side = W.unit(np.cross(f, o)) if abs(W.unit(f) @ o) < 0.9 else W.tangent_pair(W.unit(f))[0]
        o = np.cross(side, W.unit(f))
        t = twist * i + lane * math.pi
        up = o * math.cos(t) + side * math.sin(t)
        ant(w, c + up * 15 * abs(lane) * 2 * size + side * 4 * math.sin(i * 2.2), f if (i + own) % 4 else -f, up, size, own, i)
    return P


def leaf(w, c, go, up, k):
    s = np.cross(go, up)
    w.part = "leaf"
    for j in range(4):
        x = (j - 1.5) * 15
        half = (22, 31, 27, 13)[j]
        w.plate(c + go * x, s, go, (4, 5, 13), W.BLUE)
        for m in (-1, 1):
            w.plate(c + go * x + up * m * (half * 0.5 + 2), s + up * 0.2 * m, up * m + go * 0.3, (13, 3, half), W.TEAMS[k % 3])


def build(w):
    done = 0
    for i in range(12):
        for j in range(i):
            if KNOTS[i] @ KNOTS[j] > 0.4:
                a, b = KNOTS[i] * FAR, KNOTS[j] * FAR
                f = W.unit(b - a)
                P = chain(w, a + f * 105, b - f * 105, 40 + 120 * ((done * 7) % 5) / 4, 2.1, done, 0.25 * (done % 3 - 1))
                if done % 3 == 0:                                # some bridges are two ants wide
                    side = W.unit(np.cross(f, KNOTS[i] + KNOTS[j]))
                    chain(w, a + f * 135 + side * 88, b - f * 135 + side * 88, 40 + 120 * ((done * 7) % 5) / 4, 1.9, done)
                m = P[len(P) // 2]
                w.sow(m - W.unit(m) * 34, -m, W.WATER)
                done += 1
    for i, d in enumerate(KNOTS):
        x, y = W.tangent_pair(d)
        for lane in (0.0, 1.0):                                  # a doubled rope down to the ground, one ant's back to the other's
            off = (x if lane else -x) * 40
            chain(w, d * 470 + off, d * (FAR - 70) + off, 0, 1.8, i, 0.42, lane)
        for q in range(5):                                       # soldiers ring the knot, jaws outward
            a = q * math.tau / 5 + i
            o = x * math.cos(a) + y * math.sin(a)
            ant(w, d * (FAR + 34) + o * 66, o + d * 0.35, d, 1.85, i, q, soldier=True)
        w.part = "brood"
        for o in W.fibonacci(18):                                # and the brood is kept safe in the middle of it
            c = d * (FAR - 8) + o * np.array([1, 1, 1]) * 40
            w.plate(c, o, W.tangent_pair(o)[1], (15, 13, 27), W.BLUE if o @ d > 0.3 else W.TEAMS[i % 3])
        w.sow(d * (FAR + 70), d, W.LEDGE)
    for ring in range(3):                                        # three files of leaf carriers round the core
        ax = _turn @ np.eye(3)[ring]
        u, v = W.tangent_pair(ax)
        n = 23
        for k in range(n):
            a = k * math.tau / n
            tilt = 0.22 * math.sin(3 * a + ring)
            d = W.unit((u * math.cos(a) + v * math.sin(a)) * math.cos(tilt) + ax * math.sin(tilt))
            e = W.unit((u * math.cos(a + .05) + v * math.sin(a + .05)) * math.cos(0.22 * math.sin(3 * (a + .05) + ring)) + ax * math.sin(0.22 * math.sin(3 * (a + .05) + ring)))
            if max(float(d @ q) for q in KNOTS) > 0.975:
                continue
            ant(w, d * 450, e - d, d, 1.2, ring, k)
            if k % 2:
                leaf(w, d * 516 + (e - d) * 0.2, W.unit(e - d), d, ring + k)
    w.part = "crumb"
    for k, d in enumerate(W.fibonacci(420)):                     # the trodden ground, swept clear along the files
        near = min(abs(abs(float(d @ (_turn @ np.eye(3)[r]))) - 0.0) for r in range(3))
        if near < 0.16:
            continue
        x, y = W.tangent_pair(d)
        w.plate(d * (434 + 5 * (k % 2)), d + x * 0.2, x * math.cos(k) + y * math.sin(k), (17, 6, 24), W.TEAMS[int(5 + 2.4 * math.sin(4 * d[0]) + 2.4 * math.cos(4 * d[1])) % 3] if k % 7 else W.BLUE)
        if k % 6 == 0:
            e = W.unit(d + y * 0.05)
            w.sow(e * 424, e, (W.BED, W.CLIMB, W.BASKET)[k // 6 % 3])


_a, _b = KNOTS[0] * FAR, KNOTS[1] * FAR
SHOTS = {
    "whole": {"azimuth": 28, "elevation": 18, "radius": 1000, "distance": 0.94, "centreOrigin": True, "fov": 48},
    "chain": {"pos": (_a * 0.66 + KNOTS[8] * 60).tolist(), "target": ((_a + _b) * 0.46).tolist(), "fov": 74},
    "knot": {"pos": (KNOTS[0] * 1330 + KNOTS[1] * 240).tolist(), "target": (KNOTS[0] * 960).tolist(), "fov": 60},
    "ground": {"pos": (W.unit(KNOTS[0] + KNOTS[1] * 0.3) * 600).tolist(), "target": (W.unit(KNOTS[1] + KNOTS[8] * 0.5) * 540).tolist(), "fov": 88},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Morel", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.0},
    {"species": "LanternCap", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 1.0},
    {"species": "MossCampion", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Rosette", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.9},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "BeardLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Charge"), ("Weaver", "Mass"), ("Spore", "Time"), ("Rootvole", "Time"), ("Dragonfly", "Space"))]
HIVES = []
