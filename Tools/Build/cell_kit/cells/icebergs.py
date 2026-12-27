"""Icebergs, seen from the side that sailors never get to see.

What stands above the sea is the smallest part, and the only part with a name on a chart. Under it goes a blue mountain upside down, with flat
faces where it broke from the glacier and hollows where the warm water has been at it.
"""
import math

import numpy as np

import land
import world as W

KEY = "icebergs"
SEED = 1163
NAME = "Nine Tenths"
DESCRIPTION = "A sea hangs in the air right round the world, with great icebergs caught in it. From above they are small white hills. Dive through a gap in the pack ice and see the rest of them, blue mountains hanging upside down over the dark."
ORIGIN = {
    "maker": "a slow thing that lets a piece of itself go every spring",
    "today": "ice here stands on the ground (Icefall, Penitentes)",
    "needs": "a sea with an underside, and bodies that float at the right height in it",
}
H = W.frame([0.47, 0.35, 0.81], [0.9, 0.2, -0.3])
G0, SEA = 456.0, 806.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(7)]


def berg(k):
    """Flat faces: a dozen planes, each as far out as the ice was thick there. Returns the planes in the berg's own frame."""
    rng = np.random.default_rng(SEED + 7 * k)
    N, D = [], []
    for i, o in enumerate(W.fibonacci(18)):
        n = W.unit(o + 0.42 * rng.normal(size=3))
        up = n[2]
        side = 158 + 26 * rng.random()
        N.append(n)
        D.append(side * math.sqrt(1 - up * up) + (92 if up > 0 else 262) * abs(up) * (0.80 + 0.35 * rng.random()) if abs(up) > 0.12 else side)
    if k % 3 == 0:                                               # the flat topped kind
        N.append(np.array([0, 0, 1.0]))
        D.append(62.0)
    return np.array(N), np.array(D)


BERGS = [berg(k) for k in range(7)]


def frame(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.3 * k
    return a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t), d


def ice(w, k):
    x, y, d = frame(k)
    F = np.array([x, y, d])
    c = d * (SEA - 4)
    N, D = BERGS[k]
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    hole = W.unit(np.array([math.cos(2.1 * k), math.sin(2.1 * k), -0.35]))
    size = 37.0
    for i in range(len(N)):                                      # face by face, in courses, as far as the other faces let it go
        n = N[i]
        u = W.unit(np.cross(n, [0, 0, 1.0]) if abs(n[2]) < 0.97 else np.array([1.0, 0, 0]))
        v = np.cross(n, u)
        colour = team if i % 3 == 0 else other if i % 7 == 1 else W.BLUE
        for p in range(-9, 10):
            for q in range(-9, 10):
                o = n * D[i] + u * (p + 0.5 * (q % 2)) * size + v * q * size
                gap = D - N @ o
                gap[i] = 1e9
                if gap.min() < 9:
                    continue
                s = W.unit(o)
                if (s @ hole) > 0.90 or (s @ -hole) > 0.93:      # a tunnel worn through it, below the water
                    continue
                at = c + o @ F
                if np.linalg.norm(at) < G0 + 34:
                    continue
                w.part = "top" if o[2] > 6 else "keel"
                w.plate(at, n @ F, u @ F, (size * 0.90, 7, size * 0.91), (W.BLUE if i % 4 else other) if o[2] > 6 else colour)
    w.part = "tunnel"
    axis = hole @ F
    u = W.unit(np.cross(axis, d))
    v = np.cross(axis, u)
    for j in range(7):
        q = (j - 3) * 40
        for i in range(9):
            e = math.tau * (i + 0.5 * (j % 2)) / 9
            o = u * math.cos(e) + v * math.sin(e)
            R = 58 + 9 * math.sin(2.3 * j + i)
            w.plate(c + axis * q - d * 10 + o * R, o, axis, (math.tau * R / 9 * 0.84, 6, 33), other if j % 2 else W.BLUE)
    w.part = "brine"                                             # fingers of ice growing down from its foot
    for m in range(5):
        e = math.tau * m / 5 + k
        f = c + (x * math.cos(e) + y * math.sin(e)) * 205 - d * 14
        for j in range(5):
            r = 9 - 1.5 * j
            for i in range(3):
                g = math.tau * i / 3 + 0.5 * j
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(f - d * 25 * j + o * r * 0.8, o, d, (r * 1.3, 4, 22), W.BLUE if j % 2 else team)


def sea(w):
    """The skin of the sea: floes that fit together where they have only just parted, rings of swell, and open water."""
    pack = land.noise(SEED + 1, 2.6)
    n = 0
    for i, d in enumerate(W.fibonacci(2300) @ H.T):
        g = max(range(7), key=lambda k: SPOTS[k] @ d)
        away = math.acos(max(-1, min(1, SPOTS[g] @ d))) * SEA
        if away < 196:
            continue
        ring = away < 292
        if not ring and pack(d) < 0.42:
            if i % 5 == 0:                                       # loose bits
                w.part = "brash"
                a = W.tangent_pair(d)[0]
                w.plate(d * (SEA + 3 * math.sin(i)), W.unit(d + 0.12 * a), a, (12, 6, 17), W.BLUE)
            continue
        t = W.unit(np.cross(d, SPOTS[g]))
        w.part = "floe"
        h = 5 * math.sin(away * 0.085)
        w.plate(d * (SEA + h), W.unit(d + (0.0 if not ring else 0.10 * math.cos(away * 0.085)) * np.cross(t, d)), t, (43, 7, 45), W.TEAMS[g % 3] if ring and int(away // 48) % 2 else W.BLUE)
        n += 1


def ship(w, k):
    """An icebreaker, with the lane it has made behind it."""
    d = W.unit(SPOTS[k] + SPOTS[(k + 3) % 7] * 0.9)
    a, b = W.tangent_pair(d)
    g = W.unit(SPOTS[(k + 3) % 7] - d * (SPOTS[(k + 3) % 7] @ d))
    s = np.cross(d, g)
    c = d * (SEA + 12)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 2) % 3]
    w.part = "ship"
    for j in range(9):
        z = (j - 4) * 23
        half = 27 * (1 - max(0, (j - 5) / 3.6) ** 1.8)
        for m in (1, -1):
            for h, q in ((-15, 0.72), (4, 1.0), (21, 1.06)):
                w.plate(c + g * z + s * m * half * q + d * h, W.unit(s * m - 0.25 * d + 0.3 * g * max(0, j - 5)), g, (17, 6, 21.5), team if h < 20 else W.BLUE)
        if half > 9:
            w.plate(c + g * z + d * 28, d, g, (half * 1.7, 5, 21), W.BLUE)
    for j in range(3):
        for m in (1, -1):
            w.plate(c - g * 30 + s * m * (18 - 3 * j) + d * (42 + 20 * j), s * m, g, (17, 5, 52 - 12 * j), other if j == 2 else W.BLUE)
            w.plate(c - g * 30 + g * m * (27 - 6 * j) + d * (42 + 20 * j), g * m, s, (17, 5, 30 - 6 * j), W.BLUE)
    w.plate(c - g * 30 + d * 93, d, g, (32, 5, 44), other)
    for i in range(6):
        e = math.tau * i / 6
        o = s * math.cos(e) + g * math.sin(e)
        w.plate(c - g * 62 + o * 9 + d * 62, o, d, (8.5, 4, 42), other)
    w.rod([c + g * 40 + d * 32, c + g * 40 + d * 112], 5, 5, 25, W.BLUE, normal=s, fill=0.94)


def bed(w):
    """The bottom: soft, ribbed, and scored with long grooves where some keel once dragged."""
    N, R = land.noise(SEED + 3, 3.0), land.noise(SEED + 4, 1.4)
    for i, d in enumerate(W.fibonacci(1700) @ H.T):
        a, b = W.tangent_pair(d)
        v = 11 * R(d)
        groove = abs(v - round(v)) < 0.13 and N(d) > -0.2
        w.part = "bed"
        w.plate(d * (G0 - 6 + 10 * N(d) - (12 if groove else 0)), d, a, (28, 8, 28), W.TEAMS[int(round(v)) % 3] if groove else W.BLUE)
        if i % 37 == 0:
            w.sow(d * (G0 + 4), d, (W.WATER, W.BED, W.CLIMB)[(i // 37) % 3])


def build(w):
    for k in range(7):
        ice(w, k)
    for k in (0, 2):
        ship(w, k)
    sea(w)
    bed(w)
    land.first(w, "ship", "tunnel", "keel", "top", "brine", "floe", "brash", "bed")


def by(k, side, up, turn=0.0, aim=0.0, fov=84):
    x, y, d = frame(k)
    o = x * math.cos(turn) + y * math.sin(turn)
    return {"pos": (d * (SEA + up) + o * side).tolist(), "target": (d * (SEA + aim)).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 26, "radius": 1040, "distance": 1.0, "centreOrigin": True, "fov": 60},
    "above": by(1, 420, 150, 0.6),
    "below": by(1, 390, -190, 0.6, -90),
    "tunnel": by(3, 330, -80, 2.1 * 3, -20),
    "flat": by(6, 400, -230, 2.2, -70),
    "deep": by(5, 300, -300, 4.0, -40, 96),
}
PARTS = {"nucleus": "Anchors", "membrane": "Captainsbeard", "cytoplasm": ("Krill", "even"), "sky": "Whatisleft"}
FLORA = [
    {"species": "GiantKelp", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "TubeWorm", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Mass", 5), ("Swallow", "Space", 6), ("Firefly", "Charge", 5), ("Silkmoth", "Time", 4))]
HIVES = []
