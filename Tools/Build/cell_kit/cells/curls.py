"""Curl on Curl: one line wound into a coil, the coil wound into a greater coil, and that closed into a ring round the core.

The same rule three times: a limb that winds and throws off smaller limbs that wind. The Ringlet plant (Tools/Build/
limb_figures.py) is that rule alive, and stands at both poles, where the ring leaves the core bare. One turn of the
greater coil is one team's colour. The ground is the rule laid flat: spirals that throw off spirals.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "curls"
SEED = 29
NAME = "Curl on Curl"
DESCRIPTION = "One line is wound into a coil, and the coil into a greater one that closes round the core. Fly the wide coil from the inside, or dive down the narrow one and let it carry you nine times round."
ORIGIN = {
    "maker": "a living plant: a limb that winds and throws off smaller limbs that wind, grown until its tip met its own foot",
    "today": "the Ringlet species is this plant at garden size (Docs/ECOSYSTEM.md 73); the great coil is laid by the world",
    "needs": "a plant whose tip may join its own foot and stop growing there: a finished figure that closes",
}
RING, WIDE, TURNS, WINDS = 792.0, 246.0, 9, 198         # the ring, the greater coil on it, and the narrow coil on that
AXIS = W.unit(np.array([0.30, 1.0, 0.16]))
E1, E2 = W.tangent_pair(AXIS)


def spine(t):
    """The middle of the narrow coil, t in 0..1 once round the ring."""
    a, b = math.tau * t, math.tau * TURNS * t
    out = E1 * math.cos(a) + E2 * math.sin(a)
    return out * (RING + WIDE * math.cos(b)) + AXIS * WIDE * math.sin(b)


def hub(t):
    a = math.tau * t
    return (E1 * math.cos(a) + E2 * math.sin(a)) * RING


def frame(t):
    p = spine(t)
    go = W.unit(spine(t + 1e-5) - spine(t - 1e-5))
    off = p - hub(t)
    n = W.unit(off - go * (off @ go))
    return p, go, n, np.cross(go, n)


def bore(t):
    """The narrow coil breathes: wide on the outside of each turn, tight where it dives past the core."""
    return 66 + 18 * math.cos(math.tau * TURNS * t)


def wire(s):
    p, _go, n, b = frame(s)
    a = math.tau * WINDS * s
    return p + (n * math.cos(a) + b * math.sin(a)) * bore(s)


def tendril(at, out, go, size, turns=1.35, n=11):
    """A flat curl that leaves `at` along `go` and winds in toward its own middle, on the side of `out`."""
    pts, a, p = [at], 0.0, at
    length = size * 3.4
    for k in range(n * 3):
        f = k / (n * 3)
        a += turns * math.tau * (0.35 + 1.5 * f) / (n * 3) / 1.1
        p = p + (go * math.cos(a) + out * math.sin(a)) * length * (1 - 0.72 * f) / (n * 3) / 0.64
        pts.append(p)
    return pts


def ground(w):
    """The same rule flat on the core: a spiral, and smaller spirals off its outer turn."""
    rng = np.random.default_rng(SEED)
    centres = W.fibonacci(46)
    for i, d in enumerate(centres):
        u, v = W.tangent_pair(d)
        s = rng.uniform(0, math.tau)
        x, y = u * math.cos(s) + v * math.sin(s), -u * math.sin(s) + v * math.cos(s)
        big = 0.225
        lift = 434
        def on(ang, r, c=(0.0, 0.0), up=0.0):
            q = d + x * (c[0] + r * math.cos(ang)) + y * (c[1] + r * math.sin(ang))
            return W.unit(q) * (lift + up)
        w.part = "scroll"
        dom = W.TEAMS[i % 3]
        th = np.linspace(0.5, 2.05 * math.tau, 60)
        w.rod([on(a, big * (0.10 + 0.72 * (a / th[-1]) ** 1.25)) for a in th], 13, 7, 21, dom, normal=lambda q: q)
        w.part = "curl"
        for k in range(5):
            a0 = th[-1] - 0.35 - k * 1.05
            r0 = big * (0.10 + 0.72 * (a0 / th[-1]) ** 1.25)
            r1 = big * (0.23 - 0.022 * k)
            c = ((r0 + r1 + 0.026) * math.cos(a0), (r0 + r1 + 0.026) * math.sin(a0))
            w.rod([on(a0 + math.pi + a, r1 * (1 - 0.78 * a / 8.2), c) for a in np.linspace(0, 8.2, 26)], 6.5, 4.5, 12, W.BLUE,
                  normal=lambda q: q)


def build(w):
    for sgn in (1, -1):                          # the two bare caps: one great Ringlet each, and its young round it
        w.sow(AXIS * sgn * 424, AXIS * sgn, W.WATER)
        for k in range(5):
            a = k * math.tau / 5 + 0.3 * sgn
            d = W.unit(AXIS * sgn * 1.0 + (E1 * math.cos(a) + E2 * math.sin(a)) * 0.62)
            w.sow(d * 424, d, W.CLIMB)
    w.part = "coil"
    per = 14
    n = WINDS * per
    pts = [wire(k / n) for k in range(n + 1)]
    for k in range(n):
        t = (k + 0.5) / n
        ab, mid = pts[k + 1] - pts[k], (pts[k] + pts[k + 1]) / 2
        p = frame(t)[0]
        turn = int(t * TURNS) % TURNS
        w.add(mid, W.frame(ab, mid - p), (12.5, 7.5, np.linalg.norm(ab) * 0.88), W.TEAMS[turn % 3])
    w.part = "tendril"
    for j in range(WINDS):                       # the third time: a curl off every wind
        s = (j + 0.02) / WINDS
        p, go, nrm, b = frame(s)
        at = wire(s)
        out = W.unit(at - p)
        along = W.unit(wire(s + 1e-5) - at)
        side = go if j % 2 else -go
        start = at + out * 9
        path = tendril(start, side, W.unit(out + 0.35 * along), min(bore(s) * 0.85, 0.24 * (1120 - np.linalg.norm(at)) + 14))
        w.rod(path, 6.5, 5, 13, W.TEAMS[(int(s * TURNS) + 1) % 3], normal=lambda q, a=along: a)
    for k in range(2 * TURNS):                   # ledges on the outside of each great turn
        t = (k // 2 + (0.06 if k % 2 else -0.06)) / TURNS
        p, go, nrm, b = frame(t)
        w.sow(p - W.unit(p) * (bore(t) + 30), -W.unit(p), W.LEDGE)
    ground(w)
    k = 0
    for d in W.fibonacci(70):
        if abs(d @ AXIS) < 0.80:
            w.sow(d * 424, d, W.BED)
            k += 1


SHOTS = {
    "whole": {"azimuth": 20, "elevation": 34, "radius": 1080, "distance": 0.98, "centreOrigin": True, "fov": 48},
    "pole": {"pos": [350, 1060, 420], "target": [60, 380, 20], "fov": 70},
    "wide": {"pos": (hub(0.02)).tolist(), "target": (hub(0.10)).tolist(), "fov": 84},
    "narrow": {"pos": spine(0.300).tolist(), "target": spine(0.3035).tolist(), "fov": 88},
    "over": {"azimuth": 80, "elevation": 74, "radius": 1080, "distance": 0.98, "centreOrigin": True, "fov": 48},
}
PARTS = {"nucleus": "Windings", "membrane": "Veins", "cytoplasm": ("Dust", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "Ringlet", "element": "Time", "count": 2, "cap": 2, "sites": W.WATER, "scale": 4.4, "pace": 0.5},
    {"species": "Coil", "element": "Time", "count": 6, "cap": 8, "sites": W.CLIMB, "scale": 2.4},
    {"species": "Scroll", "element": "Time", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Ringlet", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Coil", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.6},
    {"species": "Fiddlehead", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.6},
    {"species": "Coil", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ammon", "Time"), ("Ammon", "Space"), ("Seahorse", "Time"), ("Seahorse", "Charge"), ("Copepod", "Time"), ("Salp", "Mass"))]
HIVES = []
