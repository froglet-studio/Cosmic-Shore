"""A sun animal: a ball of froth with a hundred straight rays, hanging in still water, with the core inside it.

It never chases anything. Each ray is a stiff thread, and small sticky beads slide along it all day, out to the tip and home again. Something swims past, brushes
a ray and stops. Its neighbours lean over, one after another, and close. Then the rays shorten, and what they are holding goes down with them. When the
catch is too large for one, two sun animals run together, share it, and part again afterward.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "heliozoan"
SEED = 1103
NAME = "Come a Little Closer"
DESCRIPTION = "A sun animal, a ball of froth with a hundred sticky rays, and the core is inside it. Weave between the rays while the beads run out along them and home again. Three swimmers have touched one and the rays are closing over them like fingers. Fly in through the gaps, take the great empty bubble on the far side for a rest, and do not brush anything."
ORIGIN = {
    "maker": "still water, and patience",
    "today": "it is laid whole, with three meals at three stages",
    "needs": "a rooted creature whose limbs lean toward whatever touches one of them, and carry it in",
}
BEAD, MEAL, FROTH = W.TEAMS
FACE = W.unit([0.62, -0.60, 0.50])
SIDE, OVER = W.tangent_pair(FACE)
N = 104


def toward(a, b):
    """FACE turned by a and b, in radians."""
    return W.unit(FACE + SIDE * math.tan(a) + OVER * math.tan(b))


# where each meal is, how far out it is still being held, how large it is, and how far the rays have closed
MEALS = ((toward(0.52, 0.17), 900.0, 150.0, 1.0), (W.unit(-0.35 * FACE + SIDE * -0.85 + OVER * 0.30), 850.0, 135.0, 1.0),
         (W.unit(-0.55 * FACE + SIDE * 0.55 + OVER * -0.65), 760.0, 130.0, 1.0))
BIG = W.unit(-0.30 * FACE - 0.15 * SIDE + 0.95 * OVER)                       # the bubble that fills and empties


def slip(a, b, t):
    """From one direction to another along the sphere."""
    c = math.acos(max(-1.0, min(1.0, float(a @ b))))
    if c < 1e-4:
        return a
    return W.unit((math.sin((1 - t) * c) * a + math.sin(t * c) * b) / math.sin(c))


def ray(d, far):
    """A straight ray, unless a meal is near: then it leans over it, and the end curls round behind."""
    grip = None
    for m, out, size, _ in MEALS:
        c = math.acos(max(-1, min(1, float(d @ m))))
        if c < 0.62:
            grip = (m, out, size, c)
    P = []
    if grip is None:
        return np.array([d * r for r in np.linspace(575, far, 30)]), False
    m, out, size, c = grip
    side = W.unit(d - m * (d @ m)) if c > 0.02 else W.tangent_pair(m)[0]
    for s in np.linspace(0, 1, 46):
        r = 575 + (out + size * 1.05 - 575) * s
        wide = r * math.sin(c)                                               # how far off the meal's own line a straight ray would be
        t = min(1, s / 0.62)
        t = t * t * (3 - 2 * t)
        hug = size + 26
        if s > 0.72:
            q = (s - 0.72) / 0.28
            hug = (size + 26) * math.cos(0.5 * math.pi * q * 0.80)
        w_ = wide * (1 - t) + hug * t
        P.append(m * r + side * w_)
    return np.array(P), True


def slipper(w, c, ax, up, long, wide):
    """One that swims with oars: a slipper with a groove down one side."""
    x = W.unit(up - ax * (up @ ax))
    y = np.cross(ax, x)
    w.part = "meal"
    k = 11
    for g in range(k):
        L = []
        for t in np.linspace(-0.96, 0.96, 22):
            a = math.tau * g / k + 0.8 * t
            r = wide * (1 - abs(t) ** 2.4) ** 0.6 * (1 - 0.16 * t)
            if abs(math.sin((a - 0.5) / 2)) < 0.30 and -0.2 < t < 0.7:
                r *= 0.72
            L.append(c + ax * long * t + (x * math.cos(a) + y * math.sin(a)) * r)
        w.rod(np.array(L), math.tau * wide / k * 0.78, 32, 32, MEAL, normal=lambda p: p - c - ax * ((p - c) @ ax), taper=lambda t: 0.35 + 0.65 * math.sin(math.pi * t) ** 0.6, fill=0.93)
    w.part = "oars"
    for t in np.linspace(-0.85, 0.85, 13):
        for g in range(k):
            a = math.tau * (g + 0.5) / k + 0.8 * t
            r = wide * (1 - abs(t) ** 2.4) ** 0.6 * (1 - 0.16 * t)
            o = x * math.cos(a) + y * math.sin(a)
            d = W.unit(o + ax * 0.6 * math.sin(4 * t + a))
            w.plate(c + ax * long * t + o * r + d * 15, ax, d, (6, 6, 30), W.BLUE)


def beads(w, c, ax, n, size):
    """A string of round algae, blown against a ray."""
    x, y = W.tangent_pair(ax)
    w.part = "meal"
    for i in range(n):
        s = i - (n - 1) / 2
        q = c + ax * s * size * 1.9 + x * 26 * math.sin(1.1 * i)
        for d in W.fibonacci(22):
            w.plate(q + d * size, d, W.tangent_pair(d)[0], (size * 0.72, 30, size * 0.72), MEAL)


def spinner(w, c, ax, long):
    """A small one with a whip, turning as it goes."""
    x, y = W.tangent_pair(ax)
    w.part = "drift"
    for g in range(4):
        L = []
        for t in np.linspace(-1, 1, 14):
            a = math.tau * g / 4 + 2.2 * t
            L.append(c + ax * long * t + (x * math.cos(a) + y * math.sin(a)) * long * 0.42 * (1 - abs(t) ** 2))
        w.rod(np.array(L), 32, 19, 24, MEAL, fill=0.95, taper=lambda t: 0.4 + 0.6 * math.sin(math.pi * t))
    w.rod(np.array([c + ax * long * (1.05 + 1.5 * s) + x * 22 * math.sin(7 * s) * s for s in np.linspace(0, 1, 12)]), 7, 7, 20, W.BLUE, fill=0.95)


def build(w):
    D = W.fibonacci(N)
    turn_ = np.array([SIDE, OVER, FACE])
    D = [W.unit(d @ turn_) for d in D]
    # the froth: a bubble at the root of every ray, open at the top
    w.part = "froth"
    gap = math.sqrt(4 * math.pi / N)
    for i, d in enumerate(D):
        if d @ BIG > math.cos(0.30):
            continue
        near = min(math.acos(max(-1, min(1, float(d @ e)))) for k, e in enumerate(D) if k != i)
        x, y = W.tangent_pair(d)
        k = 11
        bowl = ((0.17, 446), (0.33, 474), (0.43, 520), (0.455, 572))        # half widths and heights of a round bowl, foot to lip
        for h in range(3):
            (w0, r0), (w1, r1) = bowl[h], bowl[h + 1]
            for j in range(k):
                a = math.tau * j / k + 0.3 * i
                o = x * math.cos(a) + y * math.sin(a)
                lo, hi = W.unit(d + o * math.tan(w0 * near)) * r0, W.unit(d + o * math.tan(w1 * near)) * r1
                up = hi - lo
                v = -x * math.sin(a) + y * math.cos(a)
                mid = (lo + hi) / 2
                w.plate(mid, np.cross(W.unit(up), v), W.unit(up), (math.tau * float(mid @ o) / k * 0.84, 7, np.linalg.norm(up) * 0.92), FROTH)
        w.part = "lip"
        w.ring(d * 578 * math.cos(0.455 * near), d, 578 * math.sin(0.455 * near), 10, 12, 16, W.BLUE, fill=0.96)
        w.part = "froth"
    # what is left of yesterday, lying in the bottoms of the bowls
    w.part = "crumb"
    for i in range(5, N, 4):
        d = D[i]
        if d @ BIG > 0.93:
            continue
        x, y = W.tangent_pair(d)
        q = d * 548 + (x * math.cos(i) + y * math.sin(i)) * 43
        for e in (d, x, y):
            for f in (-1, 1):
                w.plate(q + e * f * 21, e, x if e is not x else y, (27, 13, 27), MEAL)
    # the rays, and the beads that run out along them and home again
    n_wave = W.unit(FACE * 0.3 + OVER)
    for i, d in enumerate(D):
        if d @ BIG > math.cos(0.34):
            continue
        far = 1120 + 36 * math.sin(1.7 * i)
        if d @ FACE > 0.93:                                                   # leave the way in clear
            far = 800
        P, held = ray(d, far)
        P = W.resample(P, 32)
        w.part = "ray"
        w.rod(P, 17, 17, 32, W.BLUE, taper=lambda t: 1 - 0.55 * t, fill=0.95)
        w.part = "bead"
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        start = 100 * ((2.2 * (d @ n_wave) + 0.5 * math.atan2(d @ SIDE, d @ FACE)) % 1.0)
        s = start + 24
        x0, y0 = W.tangent_pair(d)
        while s < along[-1] - 14:
            j = int(np.searchsorted(along, s)) - 1
            u = W.unit(P[j + 1] - P[j])
            c = P[j] + u * (s - along[j])
            x, y = W.tangent_pair(u)
            f = 1.15 - 0.5 * s / along[-1]
            for m in range(4):
                o = x * math.cos(m * math.pi / 2 + s) + y * math.sin(m * math.pi / 2 + s)
                w.plate(c + o * 21 * f, o, u, (25 * f, 13 * f, 36 * f), BEAD)
            s += 100
    # the three meals, each a different thing, each held differently
    m, out, size, _ = MEALS[0]
    a, b = W.tangent_pair(m)
    slipper(w, m * out, W.unit(np.cross(m, FACE) + 0.25 * m), m, 225, 112)
    m, out, size, _ = MEALS[1]
    beads(w, m * out, W.unit(np.cross(m, OVER)), 5, 50)
    m, out, size, _ = MEALS[2]
    slipper(w, m * out, W.unit(np.cross(m, SIDE)), m, 160, 96)
    # the ones that have not touched anything yet
    for i, q in enumerate(W.fibonacci(26)):
        if min(abs(math.acos(max(-1, min(1, float(q @ e))))) for e in D) > 0.13 and max(q @ g[0] for g in MEALS) < 0.72 and q @ BIG < 0.9 and q @ FACE < 0.9:
            spinner(w, q * (790 + 210 * ((i * 0.618) % 1)), W.unit(W.tangent_pair(q)[i % 2] + 0.4 * W.tangent_pair(q)[1 - i % 2]), 78)
    # the great bubble that fills with water and empties again, a room with a way in at every side
    w.part = "room"
    c = BIG * 790
    R = 235
    x, y = W.tangent_pair(BIG)
    for g in range(8):
        a0 = math.tau * g / 8
        o = x * math.cos(a0) + y * math.sin(a0)
        L = [c + (BIG * math.cos(t) + o * math.sin(t)) * R for t in np.linspace(0.50, 2.62, 26)]
        w.rod(np.array(L), 30, 13, 34, FROTH, normal=lambda p: p - c, fill=0.94)
    w.part = "lip"
    for t in (0.46, 2.66):
        w.ring(c + BIG * R * math.cos(t), BIG, R * math.sin(t), 16, 20, 22, W.BLUE, fill=0.95)
    w.ring(c, BIG, R + 16, 13, 13, 44, W.BLUE, fill=0.95)
    # around the foot of the bubble the froth is thin
    w.part = "froth"
    for g in range(14):
        a = math.tau * g / 14
        q = W.unit(BIG + (x * math.cos(a) + y * math.sin(a)) * 0.33)
        for d in W.fibonacci(20):
            if d @ q > -0.25:
                w.plate(q * 500 + d * 40, d, W.tangent_pair(d)[0], (24, 10, 24), FROTH)
    k = 0
    for i in range(24):
        d = D[(i * 17 + 3) % N]
        if d @ BIG > 0.9:
            continue
        q = W.unit(d + W.tangent_pair(d)[0] * gap * 0.5)
        w.sow(q * 560, q, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ray", "lip", "meal", "drift", "crumb")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(W.unit(FACE - 0.10 * SIDE) * 1168, FACE * 60 + MEALS[0][0] * 190, 108, OVER),
    "meal": eye(W.unit(MEALS[0][0] + 0.42 * SIDE - 0.40 * OVER) * 1130, MEALS[0][0] * 830, 96, OVER),
    "between": eye(W.unit(FACE * 0.6 - SIDE * 0.7 - OVER * 0.35) * 860, W.unit(FACE * -0.2 - SIDE * 0.9 + OVER * 0.35) * 760, 104, OVER),
    "room": eye(W.unit(BIG + 0.62 * SIDE + 0.35 * FACE) * 1120, BIG * 720, 98, FACE),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Cactushotel", "cytoplasm": ("Sunnyspell", "streams"), "sky": "Jugglers"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "Diatom", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Wisp", "Charge"), ("Vorticella", "Mass"), ("Daphne", "Space"), ("Tadpole", "Time"), ("Spore", "Charge"))]
HIVES = []
