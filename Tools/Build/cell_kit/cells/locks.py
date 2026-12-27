"""Padlocks as big as houses, and the keys to them drifting by: five shut, one sprung open.

The keyhole goes right through each lock and is wide enough to fly. No two keys are cut alike, and the wards inside each lock are the same
shape as the teeth of the one key that belongs to it.
"""
import math

import numpy as np

import land
import world as W

KEY = "locks"
SEED = 709
NAME = "Under Lock and Key"
DESCRIPTION = "Six giant padlocks hang round the core and only one has been opened. Shoot the keyholes, loop the shackles, and read the teeth of the keys to see which fits where."
ORIGIN = {
    "maker": "two forms that grew to fit only each other, as a flower and the one moth that can reach into it did",
    "today": "every flower here opens to every visitor (ECOSYSTEM 41.3)",
    "needs": "a way in that only one shape can use",
}
SITES = [W.unit(W.frame([0.55, 0.3, 0.78], [0.8, 0.2, -0.6]) @ np.array(v, float)) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
CUTS = [(3, 1, 2, 4), (1, 4, 2, 3), (2, 3, 4, 1), (4, 2, 1, 3), (1, 3, 4, 2), (4, 1, 3, 2)]
WIDE, TALL, DEEP = 300.0, 250.0, 96.0


def place(k):
    """(middle of the lock, across, up it, through it)"""
    d = SITES[k]
    a, b = W.tangent_pair(d)
    e = 1.1 * k + 0.4
    x = a * math.cos(e) + b * math.sin(e)
    return d * 648, x, d, np.cross(x, d)


def hole(u, v):
    """Whether a place on the face is in the keyhole: a round, and a slot that widens below it."""
    return math.hypot(u, v - 24) < 52 or (-88 < v < 24 and abs(u) < 25 + 0.16 * (24 - v))


def lock(w, k):
    c, x, up, z = place(k)
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    n, m = 10, 9
    du, dv = WIDE / n, TALL / m
    w.part = "face"
    for s in (-1, 1):
        for i in range(n):
            for j in range(m):
                u, v = (i + 0.5) * du - WIDE / 2, (j + 0.5) * dv - TALL / 2
                corner = abs(u) > WIDE / 2 - du and abs(v) > TALL / 2 - dv
                if corner or any(hole(u + p * du * 0.42, v + q * dv * 0.42) for p in (-1, 0, 1) for q in (-1, 0, 1)):
                    continue
                w.plate(c + x * u + up * v + z * s * DEEP / 2, z, up, (du * 0.95, 8, dv * 0.95), W.BLUE if j in (1, m - 2) else team)
    w.part = "side"
    for q in range(3):
        o = z * (q - 1) * DEEP / 3.2
        for i in range(n - 2):
            u = (i + 1.5) * du - WIDE / 2
            for s in (-1, 1):
                w.plate(c + x * u + up * s * TALL / 2 + o, up, x, (DEEP / 3.2 * 0.9, 8, du * 0.95), team)
        for j in range(m - 2):
            v = (j + 1.5) * dv - TALL / 2
            for s in (-1, 1):
                w.plate(c + x * s * WIDE / 2 + up * v + o, x, up, (DEEP / 3.2 * 0.9, 8, dv * 0.95), team)
    w.part = "lip"                                               # the keyhole's edge, all the way through
    edge = [(52 * math.cos(a), 24 + 52 * math.sin(a)) for a in np.linspace(-1.02, math.pi + 1.02, 15)] + [(-42, -88), (42, -88), (52 * math.cos(-1.02), 24 + 52 * math.sin(-1.02))]
    for (u0, v0), (u1, v1) in zip(edge[:-1], edge[1:]):
        p, q = c + x * u0 + up * v0, c + x * u1 + up * v1
        run = q - p
        for s in (-1, 1):
            w.plate((p + q) / 2 + z * s * 30, np.cross(run, z), run, (46, 7, np.linalg.norm(run) * 0.92), trim)
    w.part = "ward"                                              # inside, a gate cut like the key
    for j, cut in enumerate(CUTS[k]):
        for s in (-1, 1):
            w.plate(c + x * s * (92 + 7 * cut) + up * (66 - 40 * j), up, x, (40, 9, 56 - 14 * cut + 40), trim)
    w.part = "shackle"
    lift = 70 if k == 2 else 0                                   # the one that is open
    turn = 0.7 if k == 2 else 0.0
    foot = c + up * (TALL / 2 + 6)
    side = x * math.cos(turn) + z * math.sin(turn)
    root = foot - x * 92
    pts = [root - up * (30 if lift else 0), root + up * (50 + lift)]
    pts += [root + side * (92 - 92 * math.cos(a)) + up * (50 + lift + 92 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 14)]
    pts += [root + side * 184 + up * (50 + lift), root + side * 184 + up * (12 + lift * 0.9)]
    land.tube(w, pts, lambda f: 21, 7, 31, lambda j, i, _n: W.BLUE if j % 6 == 3 else trim, 6)
    w.sow(foot + up * (150 + lift) + side * 0 + x * 0, up, W.BASKET)
    w.sow(c + x * (WIDE / 2 - 40) + up * (TALL / 2 + 7), up, W.LEDGE)


def key(w, k):
    """A key: a bow of three rings to hold it by, a long shank, and its own teeth."""
    q = (k + 2) % 6                                              # it drifts nowhere near its lock
    d = W.unit(SITES[q] + SITES[(q + 1) % 6] + (0.8 if k % 2 else -0.8) * SITES[(q + 2) % 6])
    a, b = W.tangent_pair(d)
    e = 2.1 * k
    go = W.unit(a * math.cos(e) + b * math.sin(e) + 0.35 * d * math.sin(1.7 * k))
    y = W.unit(np.cross(d, go))
    n = np.cross(go, y)
    c = d * (820 + 50 * (k % 3))
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]            # the colours of its lock
    w.part = "shank"
    land.tube(w, [c - go * 100, c + go * 190], lambda f: 17, 7, 42, lambda j, i, _n: trim if j in (0, 5) else team, 6)
    w.part = "bow"
    for o, r in ((-go * 178, 56), (-go * 142 + y * 82, 36), (-go * 142 - y * 82, 36)):
        m = 16 if r > 40 else 11
        for i in range(m):
            t = go * math.cos(math.tau * i / m) + y * math.sin(math.tau * i / m)
            w.plate(c + o + t * r, t, np.cross(n, t), (26, 13, math.tau * r / m * 0.92), team)
    w.part = "tooth"
    for j, cut in enumerate(CUTS[k]):
        L = 26 + 18 * cut
        w.plate(c + go * (72 + 32 * j) + y * (22 + L / 2), go, y, (26, 24, L), trim)
    w.sow(c + n * 24, n, W.LEDGE)


def ground(w):
    """The door it all belongs to: plates riveted edge to edge, and a round boss under each lock."""
    w.part = "boss"
    for k, d in enumerate(SITES):
        a, b = W.tangent_pair(d)
        for j in range(3):
            r = 46 + 36 * j
            m = round(math.tau * r / 42)
            for i in range(m):
                o = a * math.cos(math.tau * (i + 0.5 * j) / m) + b * math.sin(math.tau * (i + 0.5 * j) / m)
                c = W.unit(d * 455 + o * r)
                w.plate(c * (462 - 4 * j), c, np.cross(c, o), (32, 8, math.tau * r / m * 0.93), W.TEAMS[(k + 1) % 3] if j == 2 else W.BLUE)
        w.sow(W.unit(d * 455 + a * 172) * 460, d, W.BED)
        w.sow(W.unit(d * 455 - b * 172) * 460, d, W.CLIMB)
    w.part = "door"
    for p in W.fibonacci(520):
        near = max(p @ d for d in SITES)
        if near > math.cos(0.33):
            continue
        a, b = W.tangent_pair(p)
        w.plate(p * 450, p, a, (52, 6, 52), W.BLUE)
    w.part = "strap"                                             # iron straps from boss to boss
    for i in range(6):
        for j in range(i + 1, 6):
            if abs(SITES[i] @ SITES[j]) > 0.5:
                continue
            for s in (-1, 1):
                x = np.cross(SITES[i], SITES[j])
                pts = [W.unit(SITES[i] * math.cos(f) + SITES[j] * math.sin(f)) * 459 + x * s * 15 for f in np.linspace(0.33, math.pi / 2 - 0.33, 9)]
                w.rod(np.array(pts), 24, 8, 46, W.TEAMS[(i + j) % 3], normal=lambda c: c)


def build(w):
    for k in range(6):
        lock(w, k)
        key(w, k)
    ground(w)
    land.first(w, "lip", "shackle", "tooth", "bow", "strap")


def by(k, a, u, t, ta, tu, tt, fov=86):
    c, x, up, z = place(k)
    return {"pos": (c + x * a + up * u + z * t).tolist(), "target": (c + x * ta + up * tu + z * tt).tolist(), "fov": fov, "up": up.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "lock": by(0, 190, 130, 430, 0, 60, 0, 80),
    "keyhole": by(1, 10, 30, 190, 0, 0, -100, 96),
    "open": by(2, -260, 260, 330, 20, 150, 0, 84),
    "keys": by(4, 340, 330, 260, -60, 160, -80, 92),
}
PARTS = {"nucleus": "Basalt", "membrane": "Keys", "cytoplasm": ("Lockandkey", "layers"), "sky": "Blueprint"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 5), ("Hummingbird", "Charge", 4), ("Swallow", "Time", 5), ("Crane", "Space", 3), ("Firefly", "Charge", 5), ("Ram", "Mass", 3))]
HIVES = []
