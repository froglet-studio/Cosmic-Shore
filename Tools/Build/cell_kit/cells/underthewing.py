"""The core is an egg in a nest, and two barred wings have closed over it.

Forty long flight feathers hang from the arms of the wings to the rim of the nest, with three ranks of shorter ones
laid over their roots. Every feather is a quill with barbs on both sides. The room between the wings and the egg is lit
by the gaps where two feathers part.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "underthewing"
SEED = 222
NAME = "Under the Wing"
DESCRIPTION = "The core lies in a nest like an egg, and a pair of great barred wings has closed over it. Slip up between two feathers, circle the warm dark inside, and burst out at the breast."
PARTS = {"nucleus": "Windings", "membrane": "Plumage", "cytoplasm": ("Feather", "even"),
         "sky": "Hearth"}
ORIGIN = {
    "maker": "a living bird, large enough to sit on the core and take it for an egg",
    "today": "fliers flock and hunt; none builds a nest, broods or spreads a wing over anything",
    "needs": "a creature that shelters what is under it: it folds over its young, or a pilot, and takes the sting itself",
}
UP = W.unit(np.array([0.18, 0.95, 0.25]))
_F, _S = W.tangent_pair(UP)                                      # the breast faces _F


def at(az, th, r):
    """az round from the breast, th down from the top."""
    return (UP * math.cos(th) + (_F * math.cos(az) + _S * math.sin(az)) * math.sin(th)) * r


def feather(w, line, wide, step, dom, bars, blue=True, split=0.05, rng=None):
    """A quill with a barb each side at every step. bars: how many steps a stripe of colour lasts."""
    P = W.resample(line, step)
    n = len(P) - 1
    for i in range(n):
        c, f = (P[i] + P[i + 1]) / 2, W.unit(P[i + 1] - P[i])
        o = W.unit(c)
        s = W.unit(np.cross(f, o))
        t = (i + 0.5) / n
        half = wide * min(1, 0.35 + 3.2 * t) * (1 - max(0, (t - 0.80) / 0.20) ** 2 * 0.72)
        colour = W.BLUE if i % (bars + 3) == bars + 2 else W.TEAMS[dom % 3]
        for m in (-1, 1):
            if rng is not None and rng.random() < split:         # a barb out of place
                continue
            b = half * (1.0 if m > 0 else 0.62)
            w.plate(c + s * m * (b * 0.5 + 4) + f * b * 0.30 - o * b * 0.10, o + s * m * 0.22, s * m + f * 0.62, (step * 0.80, 3, b * 1.06), colour)
    w.rod(line, 9, 7, step * 1.45, W.BLUE if blue else W.TEAMS[(dom + 2) % 3], normal=lambda p: p, taper=lambda t: 1.35 - 0.95 * t)


def elbow(m, q):
    """The arm of a wing, q from the shoulder at the back to the wrist beside the breast: (az, th, r)."""
    return m * (2.72 - 2.30 * q), 0.46 + 0.22 * math.sin(math.pi * q) + 0.10 * q, 800 + 60 * math.sin(math.pi * q)


def wing(w, m):
    rng = np.random.default_rng(SEED + (m > 0))
    n = 20
    w.part = "flight"
    for k in range(n):
        q = (k + 0.5) / n
        az, th0, r0 = elbow(m, q)
        far = 2.06 + 0.16 * math.sin(math.pi * q) - 0.30 * max(0, q - 0.72) / 0.28
        flare = 1 + 0.9 * max(0, q - 0.75) / 0.25                # the last ones splay apart like fingers
        line = [at(az + m * (0.20 - 0.30 * flare * q) * u ** 1.6, th0 + (far - th0) * u,
                   r0 - 24 + (k % 2) * 13 + 150 * math.sin(math.pi * 0.62 * u) * (0.6 + 0.5 * flare * u) - 60 * u) for u in np.linspace(0, 1, 40)]
        feather(w, line, 74, 37, k % 3, 3, split=0.03, rng=rng)
        if k % 4 == 1:
            p = line[22]
            w.sow(p - W.unit(p) * 14, -p, W.WATER)
    for rank, (cn, run, wide, lift, step) in enumerate(((24, 0.62, 58, 34, 37), (27, 0.40, 50, 58, 35), (27, 0.23, 48, 80, 32))):
        w.part = ("covert", "covert", "scale")[rank]
        for k in range(cn):
            q = (k + 0.5) / cn
            az, th0, r0 = elbow(m, q)
            line = [at(az + m * 0.05 * u, th0 - 0.02 + run * u, r0 + lift + 70 * u * (1 - 0.6 * u)) for u in np.linspace(0, 1, 14)]
            feather(w, line, wide, step, (k + rank) % 3, 3, blue=True, split=0)
            if rank == 1 and k % 7 == 3:
                w.sow(line[8] * 1.02, line[8], W.LEDGE)
    w.part = "arm"                                               # down along the leading edge
    P = [at(*elbow(m, q)) * 1.115 for q in np.linspace(-0.02, 1.02, 34)]
    for i in range(33):
        f = W.unit(P[i + 1] - P[i])
        o = W.unit(P[i])
        s = np.cross(f, o)
        for j in range(4):
            b = -1.0 + 0.72 * j
            e = o * math.cos(b) + s * m * math.sin(b)
            w.plate(P[i] + e * 26 - o * 20, e, f, (20, 5, 47), W.BLUE if j == 3 and i % 2 else W.TEAMS[(i // 3 + j) % 3])


def nest(w):
    """Twigs woven into a bowl, three layers thick, with loose ends sticking out."""
    w.part = "nest"
    rng = np.random.default_rng(SEED)
    for k in range(150):
        lay = k % 3
        a, th = k * W.GOLDEN, 1.72 + 0.98 * ((k * 0.618) % 1)
        r = 500 + 62 * lay + rng.uniform(-10, 10)
        slant = (0.32 if k % 2 else -0.32) + rng.normal() * 0.12
        span = rng.uniform(0.42, 0.62)
        line = [at(a + u * span / math.sin(th) * 0.9, th + slant * u * span * 1.2, r + 26 * math.sin(5 * u + k) + 90 * max(0, u - 0.9) * 5) for u in np.linspace(-0.5, 0.95, 16)]
        w.rod(line, 14, 11, 46, W.BLUE if k % 8 == 0 else W.TEAMS[k // 3 % 3], normal=lambda p: p, taper=lambda t: 1.15 - 0.6 * t)
    for k in range(18):
        p = at(k * W.GOLDEN, 1.72 + 0.03 * k, 660)
        w.sow(p, p, W.LEDGE)


def egg(w):
    """Freckles, thickest round the blunt end, each a few flecks run together."""
    w.part = "freckle"
    rng = np.random.default_rng(SEED + 9)
    for k in range(250):
        z = 1 - 2 * rng.random() ** 1.5
        a = rng.uniform(0, math.tau)
        d = at(a, math.acos(z), 1)
        x, y = W.tangent_pair(d)
        big = rng.uniform(0.5, 1.5)
        for j in range(3 if big > 0.9 else 1):
            b = rng.uniform(0, math.tau)
            e = W.unit(d + (x * math.cos(b) + y * math.sin(b)) * 0.022 * big * (j > 0))
            w.plate(e * 430, e, x * math.cos(b) - y * math.sin(b), (13 * big, 4, 20 * big), W.BLUE if k % 6 == 0 else W.TEAMS[k % 3])
    for k, d in enumerate(W.fibonacci(48)):
        if d @ UP > -0.2:
            w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[k % 3])


def down(w):
    w.part = "down"
    rng = np.random.default_rng(SEED + 5)
    for k in range(46):                                          # loose down, drifting inside and out
        inside = k % 2
        d = at(rng.uniform(0, math.tau), rng.uniform(0.3, 1.6), 1)
        c = d * (rng.uniform(530, 690) if inside else rng.uniform(1040, 1110))
        x, y = W.tangent_pair(W.unit(rng.normal(size=3)))
        line = [c + x * 38 * u + y * 15 * u * u for u in np.linspace(-1, 1, 9)]
        for i in range(8):
            f = W.unit(line[i + 1] - line[i])
            for m in (-1, 1):
                w.plate(line[i] + y * m * 11, np.cross(x, y), y * m + f * 0.8, (4, 2.5, 24 - 2 * abs(i - 3)), W.TEAMS[k % 3] if i % 3 else W.BLUE)


def build(w):
    for m in (-1, 1):
        wing(w, m)
    nest(w)
    egg(w)
    down(w)
    a, b, c = W.TEAMS
    D.paint(w, flight=b, covert=c, scale=a, arm=a, nest=a, down=a)      # long feathers, short feathers, and what they shelter


SHOTS = {
    "whole": {"pos": at(0.75, 1.15, 2250).tolist(), "target": (-UP * 40).tolist(), "fov": 54},
    "breast": {"pos": at(0.0, 1.25, 1350).tolist(), "target": at(0.0, 1.35, 300).tolist(), "fov": 66},
    "inside": {"pos": at(0.7, 1.15, 570).tolist(), "target": at(1.8, 1.05, 690).tolist(), "fov": 92},
    "feathers": {"pos": at(1.5, 1.0, 1300).tolist(), "target": at(1.15, 1.2, 850).tolist(), "fov": 66},
}
FLORA = [
    {"species": "Thistledown", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.9},
    {"species": "GlacierMouse", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.0},
    {"species": "MossCampion", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.9},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "BeardLichen", "element": "Mass", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Tern", "Time"), ("Weaver", "Time"), ("Heron", "Mass"), ("Beetle", "Time"), ("Wisp", "Space"))]
HIVES = []
