"""A crowd of umbrellas in the rain, seen from every height at once: open, half open, blown inside out, and one that got away.

An umbrella is eight ribs with a dished gore between each pair, scalloped at the hem, on a pole with a hooked handle. The rain is long
threads that all fall toward the core and stop where a canopy is in the way, so every umbrella keeps a dry room under it. One belt of the sky has already cleared.
"""
import math

import numpy as np

import land
import world as W

KEY = "rainyday"
SEED = 505
NAME = "Rainy Day"
DESCRIPTION = "Umbrellas as wide as plazas crowd a wet world while the rain comes down in threads. Duck under a canopy into the dry, swing round the handle, and chase the one the wind took."
ORIGIN = {
    "maker": "a creature that opens when it is struck from above, and shelters whatever is quick enough",
    "today": "nothing falls in a cell, so nothing needs a roof (ECOSYSTEM 41.3.3)",
    "needs": "weather with a direction, and shade that is worth something",
}


def canopy(w, c, up, a, R, open_, team, trim, spin=0.0, flip=False):
    """Eight gores in rows from ferrule to hem. open_ runs 0 (rolled) to 1 (spread)."""
    b = np.cross(up, a)
    rows, m = 5, 8
    edge = []

    def at(f, e, dip):
        th = (1.18 * open_ + 0.16) * f
        r = R * math.sin(th) / math.sin(1.18 * open_ + 0.16) * (0.25 + 0.75 * open_)
        z = -R * (0.62 - 0.30 * open_) * (1 - math.cos(th)) / (1 - math.cos(1.18 * open_ + 0.16))
        z += dip * R * 0.055 * f * f
        if flip:
            z = -z * 0.9 * f
        o = a * math.cos(e) + b * math.sin(e)
        return c + o * r * (1 - 0.05 * dip * f) + up * z
    for g in range(m):
        e0 = math.tau * g / m + spin
        w.part = "gore"
        for q in range(rows):
            f0, f1 = (q + 0.25) / (rows + 0.25), (q + 1.25) / (rows + 0.25)
            n = (1, 2, 2, 3, 3)[q]
            for j in range(n):
                u0, u1 = j / n, (j + 1) / n
                um = (u0 + u1) / 2
                dip = 4 * um * (1 - um)
                e = e0 + math.tau / m * um
                p0, p1 = at(f0, e, dip), at(f1, e, dip)
                s0, s1 = at((f0 + f1) / 2, e0 + math.tau / m * u0, 4 * u0 * (1 - u0)), at((f0 + f1) / 2, e0 + math.tau / m * u1, 4 * u1 * (1 - u1))
                go = p1 - p0
                w.plate((p0 + p1) / 2, np.cross(s1 - s0, go), go, (np.linalg.norm(s1 - s0) * 0.90, 6, np.linalg.norm(go) * 0.93), team if g % 2 else trim)
        w.part = "rib"
        for q in range(4):
            p0, p1 = at(q / 4, e0, 0) - up * 7, at((q + 1) / 4, e0, 0) - up * 7
            w.plate((p0 + p1) / 2, np.cross(p1 - p0, np.cross(up, a * math.cos(e0) + b * math.sin(e0))), p1 - p0, (6, 6, np.linalg.norm(p1 - p0) * 0.95), W.BLUE)
        edge.append(at(1.0, e0, 0))
        w.part = "tip"
        w.plate(edge[-1] - up * 4, W.unit(edge[-1] - c), up, (8, 8, 18), W.BLUE)
        w.part = "stay"
        p0, p1 = at(0.52, e0, 0) - up * 9, c - up * R * (0.72 if not flip else -0.1)
        if open_ > 0.4:
            w.plate((p0 + p1) / 2, np.cross(p1 - p0, np.cross(up, p1 - p0) + a * 1e-3), p1 - p0, (5, 5, np.linalg.norm(p1 - p0) * 0.92), W.BLUE)


def pole(w, c, up, a, R, team):
    b = np.cross(up, a)
    w.part = "pole"
    w.rod([c + up * R * 0.24, c - up * R * 1.45], 9, 9, 40, W.BLUE)
    w.part = "handle"
    r = R * 0.20
    o = c - up * R * 1.45 + a * r
    pts = [o - a * math.cos(t) * r - up * math.sin(t) * r for t in np.linspace(0, math.pi * 1.12, 8)]
    pts = [c - up * R * 1.24] + pts
    for i in range(8):
        t = pts[i + 1] - pts[i]
        for s in (-1, 1):
            w.plate((pts[i] + pts[i + 1]) / 2 + b * s * 6, b, t, (17, 9, np.linalg.norm(t) * 0.96), team)


def crowd():
    """Where they stand: each clear of the rest, held up at three heights."""
    rng = np.random.default_rng(SEED)
    out = []
    for i, d in enumerate(W.fibonacci(20)):
        d = W.unit(d + 0.09 * rng.normal(size=3))
        lvl = (0, 2, 1)[i % 3]
        R = (150, 168, 188)[lvl] * float(rng.uniform(0.92, 1.06))
        c = d * ((742, 882, 1030)[lvl])
        if any(np.linalg.norm(c - q[0]) < (R + q[2]) * 0.94 for q in out):
            continue
        lean = W.unit(d + 0.16 * rng.normal(size=3))
        a = W.unit(np.cross(lean, rng.normal(size=3)))
        out.append((c, lean, R, a, i))
    return out


CROWD = crowd()


def umbrellas(w):
    for n, (c, up, R, a, i) in enumerate(CROWD):
        team, trim = W.TEAMS[n % 3], (W.TEAMS[(n + 1) % 3] if n % 2 else W.BLUE)
        canopy(w, c, up, a, R, 1.0 if n % 6 != 4 else 0.52, team, trim, 0.2 * n)
        pole(w, c, up, a, R, W.TEAMS[(n + 2) % 3])
        if n % 2 == 0:
            w.sow(c + up * R * 0.27, up, W.BASKET)
    # the one that got away: inside out, on its side, with the wind that took it drawn behind
    c = GONE
    up = W.unit(np.cross(c, [0.3, 1, 0.2]) + 0.35 * W.unit(c))
    a, _ = W.tangent_pair(up)
    canopy(w, c, up, a, 140, 0.9, W.TEAMS[0], W.TEAMS[1], 0.0, True)
    pole(w, c, up, a, 140, W.TEAMS[2])


GONE = W.unit(np.array([0.35, -0.2, 0.9])) * 1000


def rain(w):
    """Threads that end on whatever is under them, with a crown of drops where they hit."""
    w.part = "rain"
    for i, d in enumerate(W.fibonacci(190)):
        if abs(d[1]) < 0.24:
            continue                                             # a break in the cloud, right round the world
        lo = 474.0
        roof = None
        for c, up, R, a, _ in CROWD:                             # the highest canopy this line meets
            s = c @ d
            miss = np.linalg.norm(c - d * s)
            if miss < R * 0.93:
                z = s - R * 0.32 * (miss / R) ** 2 + 12
                if z > lo:
                    lo, roof = z, up
        hi = 1168.0
        phase = (i * 0.618) % 1
        z = lo + 34 * phase + 14
        a, b = W.tangent_pair(d)
        while z + 46 < hi:
            w.plate(d * (z + 21), a, d, (5, 5, 42), W.BLUE)
            z += 92 + 22 * phase
        if i % 3 == 0:
            w.part = "drop"
            for g in range(4):
                e = math.tau * g / 4
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * (lo + 7) + o * 13, W.unit(d - o * 0.6), W.unit(o + d), (5, 4, 14), W.BLUE)
            w.part = "rain"


def ground(w):
    """The street: setts laid in fans, and puddles with the rings still opening in them."""
    w.part = "sett"
    pud = [W.unit(p) for p in W.fibonacci(17)]
    P = np.array(pud)
    for i, p in enumerate(W.fibonacci(760)):
        j = int(np.argmax(P @ p))
        g = math.acos(np.clip(P[j] @ p, -1, 1)) * 452
        if g < 78:
            continue
        t = W.unit(np.cross(p, P[j]))
        w.plate(p * 455, p, t, (27, 6, 37), W.TEAMS[j % 3] if int(g / 34) % 2 else W.BLUE)
    w.part = "puddle"
    for j, p in enumerate(pud):
        a, b = W.tangent_pair(p)
        for q, r in enumerate((20, 42, 66)):
            m = max(6, round(math.tau * r / 27))
            for i in range(m):
                e = math.tau * (i + 0.5 * (q % 2)) / m
                o = a * math.cos(e) + b * math.sin(e)
                c = W.unit(p * 455 + o * r)
                w.plate(c * 456, W.unit(c + o * (0.3 if q % 2 else -0.3)), np.cross(c, o), (11, 5, math.tau * r / m * 0.92), W.TEAMS[j % 3])
        w.sow(p * 462, p, (W.WATER, W.BED)[j % 2])
        if j % 3 == 0:
            w.sow(W.unit(p + 0.2 * a) * 462, p, W.LEDGE)


def build(w):
    umbrellas(w)
    ground(w)
    rain(w)
    land.first(w, "tip")


def under(n, out, z, tz, e=0.3, fov=96):
    c, up, R, a, _ = CROWD[n]
    b = np.cross(up, a)
    o = a * math.cos(e) + b * math.sin(e)
    return {"pos": (c + o * out * R + up * z * R).tolist(), "target": (c + up * tz * R).tolist(), "fov": fov, "up": up.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "under": under(1, 0.8, -1.25, -0.2),
    "over": under(3, 1.7, 0.7, -0.3, 1.0, 80),
    "street": under(2, 1.9, -1.1, -0.5, 2.2, 84),
    "gone": {"pos": (GONE * 0.86 + W.tangent_pair(W.unit(GONE))[0] * 420).tolist(), "target": GONE.tolist(), "fov": 72, "up": W.unit(GONE).tolist()},
}
PARTS = {"nucleus": "Itkeepstherainoff", "membrane": "Comesundone", "cytoplasm": ("Rain", "layers"), "sky": "Intothewind"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BASKET, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Ladybird", "Mass", 5), ("Crane", "Space", 3), ("Hare", "Charge", 4))]
HIVES = []
