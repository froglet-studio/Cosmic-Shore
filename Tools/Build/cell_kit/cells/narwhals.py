"""Six narwhals risen round the core with their tusks crossed over it.

They stand upright in the water with their backs to the wall, close together, and every tusk leans past the next, so that from above
the six make a star with a hole in it. The ice is a broken ring round their heads.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "narwhals"
SEED = 263
NAME = "Crossed Tusks"
DESCRIPTION = "Six narwhals have come up round the core to cross tusks. Climb between two bellies from the dark, thread the star of tusks at the top, and break out through the floes."
PARTS = {"nucleus": "Whalewatch", "membrane": "Icefishing", "cytoplasm": ("Snowflake", "layers"), "sky": "Icebergs"}
ORIGIN = {
    "maker": "a pod of living narwhals at a hole in living ice",
    "today": "creatures of one kind keep together and take no notice of each other",
    "needs": "a meeting: a pod that gathers at one place, does one thing together there, and leaves",
}
Y = W.unit(np.array([0.20, 0.96, -0.18]))
X, Z = W.tangent_pair(Y)
BACK, BELLY, TUSK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
N = 6


def hold(p, lo=460.0, hi=1140.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def polar(lat, lon, r):
    return (Y * math.sin(lat) + (X * math.cos(lon) + Z * math.sin(lon)) * math.cos(lat)) * r


def whale(w, i):
    a = i / N * math.tau
    lean = 0.10
    dip = 0.10 * math.sin(2 * a + 0.6)
    P = [polar(-1.36, a - 0.9, 860), polar(-1.10, a - 0.42, 880), polar(-0.70, a - 0.14, 830), polar(-0.25, a, 735), polar(0.18, a, 680), polar(0.52 + dip, a + lean, 700)]
    spine = B.path(P, 80)
    body = B.Body(spine, [(0, 22), (0.10, 34), (0.30, 92), (0.60, 146), (0.80, 138), (0.92, 104), (0.98, 64), (1, 40)],
                  [(0, 30), (0.10, 44), (0.30, 96), (0.60, 140), (0.80, 134), (0.92, 108), (0.98, 66), (1, 42)])
    drift = D.wander(SEED + i, fineness=5.2)

    def hide(s, f, _r, _k):
        if abs(f) > 1.75:
            return BELLY
        p = W.unit(body.at(s, f))
        return W.BLUE if drift(p)[0] > 0.75 - 0.5 * (1 - abs(f) / 1.75) else BACK
    w.part = "hide"
    body.lay(w, 27, 50, hide, thick=13, stagger=0.5, fill=0.89)
    c, z, o, b = body.frame(1.0)
    w.part = "tusk"                                                        # two strands wound round each other, past the next one's
    flat = W.unit(c - Y * (c @ Y))
    d = W.unit(-flat * 0.76 + Y * 0.54 + np.cross(Y, flat) * 0.30)
    base = c + z * 10
    L = 60.0
    while np.linalg.norm(base + d * (L + 20)) < 1135 and L < 900:
        L += 10
    u, v = W.tangent_pair(d)
    n = int(L / 20)
    for k in range(2 * n):
        t = (k // 2 + 0.5) / n
        q = k // 2 * 0.62 + (k % 2) * math.pi
        r = 30 * (1 - 0.70 * t)
        o2 = u * math.cos(q) + v * math.sin(q)
        g = W.unit(d + np.cross(d, o2) * 0.75)
        w.add(base + d * L * t + o2 * r * 0.62, W.frame(g, o2), (r * 1.25, r * 1.0, 28), TUSK if k % 2 else W.BLUE)
    for m in (-1, 1):
        w.part = "eye"
        p, n2 = body.at(0.925, m * 1.72, 6), body.out(0.925, m * 1.72)
        w.ring(p + n2 * 5, n2, 14, 18, 13, 7, W.BLUE, face="axis")
        w.ring(p, n2, 34, 15, 13, 13, TUSK, face="axis")
        w.part = "flipper"
        r0 = body.at(0.74, m * 1.9, 4)
        _c, z1, o1, b1 = body.frame(0.74)
        out = W.unit(b1 * m * 0.92 - z1 * 0.62 + o1 * 0.10)
        for k in range(6):
            t = (k + 0.5) / 6
            p = r0 + out * (24 + 168 * t) + z1 * 60 * t * t
            wide = 88 * math.sin(math.pi * (0.22 + 0.70 * t)) ** 0.8
            w.plate(p, W.unit(o1 + b1 * m * 0.2), out, (wide, 15, 26), BACK if k % 3 else W.BLUE)
        w.part = "fluke"                                                   # each half a leaf with a round hind edge
        c0, z0, o0, b0 = body.frame(0.02)
        for k in range(6):
            t = (k + 0.5) / 6
            p = hold(c0 - z0 * (26 + 66 * math.sin(math.pi * t) * 0.6) + b0 * m * (24 + 200 * t))
            w.plate(p, o0, z0, (30, 14, 128 * math.sin(math.pi * (0.25 + 0.68 * t)) ** 0.8), BACK)
    w.part = "mouth"
    for k in range(7):
        f = math.pi + (k - 3) * 0.24
        w.plate(body.at(0.955, f, 9), body.out(0.955, f), body.frame(0.955)[1], (22, 9, 11), TUSK)
    w.sow(body.at(0.52, 0.0, 14), body.out(0.52, 0.0), W.LEDGE)


def floes(w):
    """A broken lid of ice at the height of their brows, each floe a thick slab with a bright edge."""
    rng = np.random.default_rng(SEED)
    pts = [d for d in W.fibonacci(150) if 0.44 < d @ Y < 0.82]
    rm = D.Room(w)
    n = 0
    for i, d in enumerate(pts):
        if not rm.free(d * 1092, 66, 6):
            continue
        u, v = W.tangent_pair(d)
        sides = 5 + i % 3
        spin = rng.uniform(0, math.tau)
        size = 78 + 20 * rng.uniform()
        w.part = "floe"
        w.plate(d * 1100, d, u, (size * 0.96, 26, size * 0.96), W.BLUE if n % 3 else TUSK)
        for k in range(sides):
            a = spin + k / sides * math.tau
            o = u * math.cos(a) + v * math.sin(a)
            w.plate(W.unit(d * 1100 + o * size * 0.92) * 1100, d, np.cross(d, o), (size * 0.46, 22, math.tau * size * 0.92 / sides * 0.80), W.BLUE if n % 3 else TUSK)
        if n % 3 == 0:
            w.sow(d * 1068, -d, W.CLIMB)
        n += 1
        rm.see()


def shoal(w):
    """The fish they came for, going down out of the light in a ring."""
    rm = D.Room(w)
    w.part = "cod"
    for k in range(150):
        t = k / 150
        a = t * math.tau * 5.0
        lat = -0.50 - 0.75 * ((k * 0.618) % 1)
        p = polar(lat, a, 540 + 80 * math.sin(k * 1.9))
        g = W.unit(np.cross(Y, W.unit(p)) + Y * 0.12)
        if not rm.free(p, 32, 6):
            continue
        o = W.unit(p - g * (p @ g))
        w.plate(p, np.cross(g, o), g, (18, 8, 44), TUSK)
        w.plate(p - g * 33, np.cross(g, o), g, (24, 6, 13), TUSK)


def build(w):
    for i in range(N):
        whale(w, i)
    floes(w)
    shoal(w)
    B.first(w, "eye", "tusk", "mouth", "fluke", "flipper")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 4, air=(430, 480))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.WATER, 9, air=(500, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (W.unit(Y * 0.22 + X * 0.86 + Z * 0.5) * 1165).tolist(), "target": (Y * 90).tolist(), "fov": 96},
    "star": {"pos": (Y * 1165 + X * 60).tolist(), "target": [0, 0, 0], "fov": 100},
    "side": {"pos": (W.unit(X * 0.9 - Z * 0.3 + Y * 0.42) * 760).tolist(), "target": (Y * 640 - X * 200).tolist(), "fov": 96},
    "under": {"pos": (-Y * 1130 + X * 90).tolist(), "target": [0, 0, 0], "fov": 104},
}
FLORA = [
    {"species": "FrostFlower", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Snowflake", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "TubeWorm", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Narwhal", "Space"), ("Narwhal", "Time"), ("Seal", "Mass"), ("Krill", "Charge"))]
HIVES = []
