"""What a star leaves when it goes off: a net of glowing thread, the fingers growing out through it, and the front of the blast far ahead.

The light heavy gas and the thin fast gas behind it cannot pass one another evenly. Wherever the thin gas pushes it breaks through as a finger,
and the end of the finger rolls back on itself like the cap of a mushroom. That is the only rule here; the net is what the fingers left between them.
"""
import math

import numpy as np

import land
import world as W

KEY = "remnant"
SEED = 907
NAME = "Old Light"
DESCRIPTION = "A star went off here, and this is the light still leaving. Fly out through the net of burning thread, between fingers of gas with caps like mushrooms, and catch up with the front of the blast."
ORIGIN = {
    "maker": "the core, the one time it let go of everything at once",
    "today": "the core gives out crystals one by one (ECOSYSTEM 12)",
    "needs": "a cell that remembers its own beginning",
}
H = W.frame([0.42, -0.55, 0.72], [0.8, 0.6, 0.0])
FINGERS = [W.unit(H @ d) for d in W.fibonacci(30)]
SHOTS_OUT = [W.unit(H @ d) for d in W.fibonacci(8)]
COARSE, FINE, FRONT = land.noise(31, 2.6), land.noise(32, 6.2), land.noise(33, 3.4)


def net(d):
    return 655 + 48 * COARSE(d)


def threads(w):
    """The net: walls of a froth whose bubbles have burst, so only the edges where they met are left. Thick threads, and thin ones across them."""
    from scipy.spatial import SphericalVoronoi
    rng = np.random.default_rng(SEED)
    P = W.unit(np.array(W.fibonacci(74)) + rng.normal(size=(74, 3)) * 0.075)
    S = SphericalVoronoi(P, 1.0, np.zeros(3))
    S.sort_vertices_of_regions()
    done = set()
    for k, reg in enumerate(S.regions):
        for i, j in zip(reg, reg[1:] + reg[:1]):
            if (min(i, j), max(i, j)) in done:
                continue
            done.add((min(i, j), max(i, j)))
            p, q = S.vertices[i], S.vertices[j]
            x = np.linspace(0, 1, 15)[:, None]
            arc = W.unit(p * (1 - x) + q * x)
            side = W.unit(np.cross(p, q))
            arc = W.unit(arc + side * 0.028 * np.sin(x * math.tau * 1.0 + k))
            r = np.atleast_1d(net(arc))
            w.part = "thread"
            w.rod(arc[1:-1] * r[1:-1, None], 22, 13, 36, W.TEAMS[0], normal=lambda c: c, fill=0.93)
        if k % 2 == 0:                                           # what is left of the burst skin: short threads running in from the edges
            w.part = "wisp"
            m = P[k]
            for i in reg:
                v = S.vertices[i]
                x = np.linspace(0.12, 0.62, 9)[:, None]
                arc = W.unit(v * (1 - x) + m * x)
                w.rod(arc * (np.atleast_1d(net(arc)) + 40 * x[:, 0] * 1.4)[:, None], 8, 6, 30, W.TEAMS[1] if k % 4 else W.BLUE, normal=lambda c: c, fill=0.85)


def finger(w, k):
    d = FINGERS[k]
    a, b = W.tangent_pair(d)
    tall = 150 + 60 * math.sin(2.3 * k + 1)
    R = 74 + 22 * math.sin(1.7 * k)
    foot = float(net(d)) + 6
    lean = a * math.cos(k) + b * math.sin(k)
    top = d * (foot + tall) + lean * 34
    team = W.TEAMS[1]
    w.part = "stalk"
    n = 5
    for i in range(n):                                           # an open stalk: threads that draw together and part again
        e = math.tau * i / n
        o = a * math.cos(e) + b * math.sin(e)
        pts = [d * (foot + tall * q) + lean * 34 * q * q + o * (30 * (1 - q) ** 2 + 13 + 9 * q ** 4) for q in np.linspace(0, 1, 9)]
        w.rod(pts, 10, 7, 32, W.BLUE if i % 2 else team, normal=lambda _c, o=o: o, fill=0.9)
    w.part = "cap"
    m = 14
    for j, (r0, h0, r1, h1) in enumerate(((0.14, 0.46, 0.55, 0.40), (0.55, 0.40, 0.92, 0.14), (0.92, 0.14, 1.0, -0.22), (1.0, -0.22, 0.78, -0.46), (0.78, -0.46, 0.56, -0.34))):
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = a * math.cos(e) + b * math.sin(e)
            p, q = top + (o * r0 + d * h0) * R, top + (o * r1 + d * h1) * R
            go = q - p
            out = np.cross(go, np.cross(d, o))
            wide = math.tau * R * (r0 + r1) / 2 / m
            w.plate((p + q) / 2, out, go, (wide * 0.86, 7, np.linalg.norm(go) * 0.93), team if j != 2 else W.TEAMS[2])
    w.sow(top + d * R * 0.46, d, (W.CLIMB, W.LEDGE)[k % 2])


def front(w):
    """The blast front, out near the wall: torn sheets of ripples, one inside another, brightest at the leading edge."""
    V, _ = land.ball(5)
    f = FRONT(V)
    for j, at in enumerate((0.42, 0.74, 1.04, 1.32, 1.58, 1.82)):
        w.part = "edge" if j == 0 else "front"
        for run in land.lines(f, at, turns=5):
            if land.span(run) > 0.22:
                w.rod(run * (1062 + 9 * j), (30, 17, 13, 11, 9, 8)[j], (12, 7, 6, 6, 6, 6)[j], (56, 48, 44, 40, 36, 32)[j], W.BLUE if j in (2, 4) else W.TEAMS[2], normal=lambda c: c, fill=0.93)


def bullet(w, k):
    """A lump thrown out faster than all the rest, with the bow wave it pushes and the wake it leaves."""
    d = W.unit(SHOTS_OUT[k] + 0.2 * W.tangent_pair(SHOTS_OUT[k])[0])
    a, b = W.tangent_pair(d)
    tip = 1000 + 50 * math.sin(3 * k)
    w.part = "bow"
    n = 12
    for i in range(n):                                           # past its shoulder the wave tears into streaks
        e = math.tau * i / n
        o = a * math.cos(e) + b * math.sin(e)
        far = 1.55 + 0.35 * math.sin(2.4 * i + k)
        w.rod([d * (tip - 118 * x ** 2) + o * 138 * x ** 0.8 for x in np.linspace(0.86, far, 9)], 15, 7, 42, W.TEAMS[2] if i % 3 else W.BLUE, normal=lambda _c, o=o: o, fill=0.9)
    for j in range(4):
        x0, x1 = 0.10 + j * 0.18, 0.10 + (j + 1) * 0.18
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(e) + b * math.sin(e)
            p, q = d * (tip - 118 * x0 ** 2) + o * 138 * x0, d * (tip - 118 * x1 ** 2) + o * 138 * x1
            go = q - p
            w.plate((p + q) / 2, np.cross(go, np.cross(d, o)), go, (math.tau * 138 * (x0 + x1) / 2 / n * 0.86, 7, np.linalg.norm(go) * 0.92), W.TEAMS[0] if j in (0, 3) else W.BLUE)
    w.part = "wake"
    for i in range(4):
        e0 = math.tau * i / 4
        pts = [d * (tip - 30 - 270 * q) + (a * math.cos(e0 + 5 * q) + b * math.sin(e0 + 5 * q)) * (12 + 26 * q) for q in np.linspace(0, 1, 26)]
        w.rod(pts, 9, 6, 34, W.TEAMS[1] if i % 2 else W.BLUE, normal=lambda c: d, fill=0.8)


def ember(w):
    """What is left in the middle: a ball of cooling plates, bright along the cracks."""
    glow = land.noise(34, 4.4)
    G = np.array(W.fibonacci(760))
    v = glow(G)
    for i, p in enumerate(G):
        w.part = "crust"
        a, _ = W.tangent_pair(p)
        hot = abs(v[i]) < 0.22
        g = W.unit(np.cross(p, H[:, 2]))
        w.plate(p * (452 - 9 * hot), p, g, (36, 7, 44), (W.TEAMS[1] if v[i] > 0 else W.TEAMS[0]) if hot else W.BLUE)
        if i % 34 == 7:
            w.sow(p * 457, p, (W.BED, W.CLIMB, W.WATER)[i // 34 % 3])


def build(w):
    threads(w)
    for k in range(len(FINGERS)):
        finger(w, k)
    front(w)
    for k in range(len(SHOTS_OUT)):
        bullet(w, k)
    ember(w)
    land.first(w, "cap", "bow", "stalk", "thread", "edge", "front", "wake")


def by(d, p, q, r, tr, fov=90):
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * p + b * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": (a if abs(p) + abs(q) < 90 else d).tolist()}


GAP = max(W.fibonacci(300), key=lambda p: -FRONT(p[None])[0] - 3 * max(0, max(p @ f for f in FINGERS) - 0.965) * 30)
SHOTS = {
    "whole": {"pos": (GAP * 1110).tolist(), "target": [0, 0, 0], "fov": 86, "up": W.tangent_pair(GAP)[0].tolist()},
    "finger": by(FINGERS[8], 300, 120, 860, 790, 84),
    "net": by(FINGERS[4], 170, -260, 560, 760, 96),
    "bow": by(SHOTS_OUT[2], 330, 160, 900, 930, 86),
    "front": by(FINGERS[15], -260, 230, 960, 800, 94),
}
PARTS = {"nucleus": "Countdown", "membrane": "Planets", "cytoplasm": ("Stargazing", "streams"), "sky": "Starchart"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Blowball", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Ray", "Mass", 5), ("Silkmoth", "Space", 5), ("Dragonfly", "Time", 5), ("Hummingbird", "Charge", 4))]
HIVES = []
