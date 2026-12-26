"""It is the biggest thing there is a picture of, and it is mostly gaps.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "mostlygaps"
SEED = 2684
NAME = "It Is Mostly Gaps and We Are on One of the Strings"
DESCRIPTION = "Stand far enough back and all the galaxies there are turn out to be hung on threads. The threads run from knot to knot, and where many meet there is a great bright cluster, and between them are rooms with almost nothing in them for three hundred million years of travelling. Nobody hung it up. Everything only fell a little towards everything else and this is as far as it has got. There is one small pale mark on one of the threads, not near a knot, and that is us."
SUBJECT = "The cosmic web, clusters and threads of galaxies round great empty voids."
ORIGIN = {
    "maker": "everything falling a little towards everything else",
    "today": "as far as it has got",
    "needs": "to stand a very long way back",
}
GALAXY, THREAD, KNOT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def knots():
    rng = np.random.default_rng(11)
    out = []
    for i, d in enumerate(W.fibonacci(34)):
        q = W.unit(d + rng.normal(0, 0.16, 3)) * (1050, 760, 1070)[i % 3]
        if all(np.linalg.norm(q - o) > 250 for o in out):
            out.append(q)
    return out


def threads(ks):
    """Which knots are tied to which: each to its nearest three, if the way there does not go through the middle."""
    pairs = set()
    for i, a in enumerate(ks):
        for j in np.argsort([np.linalg.norm(a - b) for b in ks])[1:4]:
            b = ks[j]
            if min(np.linalg.norm(a + (b - a) * t) for t in np.linspace(0, 1, 21)) > 560:
                pairs.add((min(i, int(j)), max(i, int(j))))
    return sorted(pairs)


def bend(a, b, t, k):
    """Nothing up there is straight."""
    d = b - a
    p, q = W.tangent_pair(W.unit(d))
    return a + d * t + (p * math.sin(k * 1.7) + q * math.cos(k * 2.3)) * math.sin(math.pi * t) * 0.13 * np.linalg.norm(d)


def spiral(w, c, look, s, part, pale=False):
    """One galaxy: a middle and two arms."""
    p, q = W.tangent_pair(look)
    dom = W.BLUE if pale else GALAXY
    w.part = part
    w.plate(c, look, p, (s * 0.62, s * 0.42, s * 0.62), dom)
    for arm in (0, 1):
        for i in range(5):
            f = math.pi * arm + 0.62 * i
            o = p * math.cos(f) + q * math.sin(f)
            w.plate(c + o * s * (0.66 + 0.22 * i), look, np.cross(look, o) + 0.35 * o, (s * 0.24, 9, s * 0.56), dom)


def build(w):
    ks = knots()
    ts = threads(ks)
    ends = [0] * len(ks)
    for k, (i, j) in enumerate(ts):
        ends[i] += 1
        ends[j] += 1
        a, b = ks[i], ks[j]
        p, q = W.tangent_pair(W.unit(b - a))
        for strand in range(3):                                              # three strands to a thread, loose in the middle
            pts = []
            for t in np.linspace(0.10, 0.90, 60):
                g = math.tau * strand / 3 + 5.0 * t
                pts.append(bend(a, b, t, k) + (p * math.cos(g) + q * math.sin(g)) * (13 + 20 * math.sin(math.pi * t)))
            pts = [x for x in pts if fits(x)]
            if len(pts) > 6:
                w.part = "thread"
                w.rod(pts, 15, 11, 52, THREAD if strand else W.BLUE)
        for m, t in enumerate((0.33, 0.66)):                     # galaxies strung along it
            o = W.fibonacci(41)[(k * 5 + m * 9) % 41]
            c = bend(a, b, t, k) + o * 62
            if fits(c, 500, 1090):
                home = k == 4 and m == 1
                spiral(w, c, W.unit(o + W.unit(c) * 0.4), 46 if home else 25 + 9 * ((k * 2 + m) % 3), "us" if home else "galaxy", home)
    for i, c in enumerate(ks):                                               # the knots, bigger the more threads they hold
        s = 24 + 13 * min(5, ends[i])
        for e in range(2):
            for j, o in enumerate(W.fibonacci(13 + 8 * e)):
                at = c + o * s * (0.62 + 0.62 * e)
                if fits(at):
                    w.part = "knot"
                    w.plate(at, o, W.tangent_pair(o)[0], (s * (0.52 - 0.16 * e), 15, s * (0.52 - 0.16 * e)), W.BLUE if e and j % 5 == 0 else KNOT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "us", "knot", "galaxy", "thread")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([240, 1080, -200], [0, 0, 0], 110),
    "along": eye([-960, -240, -330], [0, 0, 0], 108),
    "below": eye([-300, -1040, 300], [0, 0, 0], 110),
    "side": eye([1040, 60, -420], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Constellation", "cytoplasm": ("Dust", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "LatticeCage", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Honesty", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 4), ("SeaSpider", "Mass", 3), ("Siphon", "Space", 2), ("Brittlestar", "Time", 4))]
HIVES = []
