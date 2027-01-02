"""Inside the ice of a frozen lake. The mud breathes out all winter, and each night's ice catches that day's breath, one flat bubble above another.

A bubble that meets the underside of the ice spreads out until the next night freezes it in. So a stack is a diary: a wide disc for a mild day,
a small one for a hard frost, and the stack leans where the water moved.
"""
import math

import numpy as np

import land
import world as W

KEY = "icebubbles"
SEED = 937
NAME = "A Winter of Breaths"
DESCRIPTION = "The mud under a lake breathes all winter, and the ice keeps every breath. Climb between stacks of frozen bubbles, one for each day, and follow the great cracks across the roof."
ORIGIN = {
    "maker": "small lives in the mud, breathing out through a roof that is still growing down",
    "today": "crystals leave the core and nothing keeps count of them (ECOSYSTEM 12)",
    "needs": "a cell that keeps its days",
}
H = W.frame([0.52, 0.33, 0.79], [0.8, -0.5, 0.0])
G0, TOP = 456.0, 1092.0
VENTS = [W.unit(H @ W.unit(d + 0.13 * np.array([math.sin(4 * i), math.cos(5 * i), math.sin(3 * i + 2)]))) for i, d in enumerate(W.fibonacci(34))]
DRIFT = land.noise(61, 1.6)
MILD = [0.5 + 0.5 * math.sin(1.9 * j) * math.cos(0.7 * j + 1) for j in range(14)]


def disc(w, c, up, r, team, trim, tall):
    """One breath: a lens of air, flat on top where it met the ice, rounded under, open in the middle when it is wide."""
    a, b = W.tangent_pair(up)
    n = max(6, round(math.tau * r / 38))
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        o = a * math.cos(e) + b * math.sin(e)
        t = np.cross(up, o)
        w.part = "rim"
        w.plate(c + o * r * 0.93 - up * tall * 0.30, o * 0.8 - up * 0.6, t, (tall * 0.75, 7, math.tau * r * 0.93 / n * 0.92), trim)
        w.part = "disc"
        w.plate(c + o * r * 0.66, up, o, (math.tau * r * 0.66 / n * 0.90, 6, r * 0.44), team)


def stack(w, k):
    d = VENTS[k]
    a, b = W.tangent_pair(d)
    team = W.TEAMS[k % 3]
    size = (1.25, 0.8, 1.0, 0.62)[k % 4]
    low = 540 + 60 * ((k * 0.618) % 1)
    r = low
    j = k % 5
    drift = np.zeros(3)
    while r < TOP - 20:
        q = (r - low) / (TOP - low)
        mild = MILD[j % 14]
        R = (26 + 58 * mild) * size * (0.75 + 0.45 * q)
        p = W.unit(d + drift) * r
        tall = 15 + 10 * mild
        disc(w, p, W.unit(p), R, team if j % 4 else W.BLUE, W.BLUE if j % 4 else team, tall)
        drift = drift + (a * DRIFT(W.unit(p)[None])[0] + b * DRIFT(-W.unit(p)[None])[0]) * 0.012
        r += tall + 24 + 16 * (1 - mild)
        j += 1
    w.part = "vent"                                              # the hole in the mud it all came from, and the last few beads
    for i in range(9):
        e = math.tau * i / 9
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(d * (G0 + 14) + o * 40, o * 0.7 + d, np.cross(d, o), (30, 8, 25), team)
    for i, h in enumerate(np.arange(G0 + 40, low - 26, 21)):
        o = W.unit(a * math.sin(2.2 * i) + b * math.cos(2.2 * i))
        w.plate(d * h + o * 7, d, o, (13, 9, 13), team)


def cracks(w):
    """Where the ice split with a noise like a whip: walls hanging down from the roof, deep in the middle and running out to nothing."""
    from scipy.spatial import SphericalVoronoi
    rng = np.random.default_rng(SEED)
    P = W.unit(np.array(W.fibonacci(17)) + rng.normal(size=(17, 3)) * 0.16)
    S = SphericalVoronoi(P, 1.0, np.zeros(3))
    S.sort_vertices_of_regions()
    done = set()
    for reg in S.regions:
        for i, j in zip(reg, reg[1:] + reg[:1]):
            key = (min(i, j), max(i, j))
            if key in done:
                continue
            done.add(key)
            k = len(done)
            p, q = S.vertices[i], S.vertices[j]
            side = W.unit(np.cross(p, q))
            x = np.linspace(0, 1, 30)[:, None]
            jag = 0.030 * np.sin(x * 9 + k) + 0.016 * np.sin(x * 23 + 2 * k)
            run = W.unit(p * (1 - x) + q * x + side * jag * np.sin(x * math.pi))
            mid, go, long = land.even(run, max(3, round(land.span(run) * TOP / 58)))
            team = W.TEAMS[k % 3]
            for s, (m, g, L) in enumerate(zip(mid, go, long)):
                f = (s + 0.5) / len(mid)
                deep = 1 + round(3.2 * math.sin(math.pi * f) ** 0.7 * (0.55 + 0.45 * math.sin(3 * k)))
                n = np.cross(g, m)
                for h in range(deep):
                    w.part = "crack"
                    r = TOP - 22 - 47 * h
                    lean = 0.10 * math.sin(k + 0.3 * h)
                    w.plate(m * r + n * lean * 47 * h, W.unit(n + m * lean), g, (43, 6, L * r * 0.93), team if h == 0 else W.BLUE)
                w.part = "roof"                                  # the crack seen from above: a bright line along the top of it
                w.plate(m * (TOP + 14), m, g, (24, 9, L * TOP * 0.93), team)


def bed(w):
    """Mud in ripples, stones, and the brown stems of last summer."""
    v = land.noise(62, 5.0)
    G = np.array(W.fibonacci(1080))
    f = v(G)
    A = np.array(VENTS)
    for i, p in enumerate(G):
        near = float((A @ p).max())
        if near > math.cos(0.10):
            continue
        w.part = "mud"
        band = int((f[i] + 3) * 3.2) % 4
        g = W.unit(np.cross(p, H[:, 0]) + 1e-6)
        w.plate(p * (G0 - 8 + 4 * math.sin(f[i] * 6)), W.unit(p + 0.16 * g * math.cos(f[i] * 6)), g, (34, 6, 37), W.TEAMS[(i // 180) % 3] if band == 0 else W.BLUE)
        if i % 21 == 4:
            w.sow(p * (G0 - 2), p, (W.BED, W.CLIMB, W.WATER)[i // 21 % 3])


def build(w):
    for k in range(len(VENTS)):
        stack(w, k)
    cracks(w)
    bed(w)
    land.first(w, "disc", "rim", "vent", "roof", "crack")


def by(k, p, q, r, tr, fov=90):
    d = VENTS[k]
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * p + b * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 78, "elevation": -12, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "stack": by(8, 230, 90, 760, 820, 88),
    "roof": by(13, -160, 190, 700, 1010, 94),
    "bed": by(20, 210, -200, 560, 660, 92),
    "crack": by(4, 260, 260, 940, 960, 92),
}
PARTS = {"nucleus": "Bathtime", "membrane": "Fishofthedayagain", "cytoplasm": ("Underice", "layers"), "sky": "Notthefishone"}
FLORA = [
    {"species": "Cattail", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.6},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Mass", 5), ("Firefly", "Charge", 6), ("Dragonfly", "Time", 5), ("Beetle", "Mass", 4), ("Silkmoth", "Space", 4))]
HIVES = []
