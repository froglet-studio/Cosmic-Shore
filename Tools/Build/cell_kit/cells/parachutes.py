"""A drop: ten round canopies coming down with their crates, and a display team of four winding coloured smoke round one another.

A canopy is a bag of air with a hole in its crown. Without the hole the air would spill out of one side and then the other, and the whole thing
would swing; so the hole is what keeps it steady, and it is wide enough to fly through.
"""
import math

import numpy as np

import land
import world as W

KEY = "parachutes"
SEED = 883
NAME = "The Drop"
DESCRIPTION = "Parachutes as wide as a street float down over a patchwork of fields. Dive through the crown of a canopy, slip out between the cords, and chase the display team down its ropes of smoke."
ORIGIN = {
    "maker": "seeds that open a roof over themselves to come down slowly",
    "today": "whatever falls here falls at one speed (ECOSYSTEM 41.3)",
    "needs": "a body that can hold air",
}
H = W.frame([0.28, 0.62, 0.73], [0.9, -0.4, 0.0])
G0 = 455.0
DROPS = [W.unit(H @ d) for d in W.fibonacci(10)]
HIGH = [585, 660, 540, 700, 610, 560, 690, 575, 640, 600]
FIELDS = [W.unit(d + 0.10 * np.array([math.sin(5 * i), math.cos(3 * i), math.sin(7 * i + 1)])) for i, d in enumerate(W.fibonacci(34))]


def canopy(w, k):
    d0 = DROPS[k]
    a, b = W.tangent_pair(d0)
    lean = 0.13 * math.sin(2.1 * k)
    e0 = 1.3 * k
    d = W.unit(d0 + (a * math.cos(e0) + b * math.sin(e0)) * lean)
    a, b = W.tangent_pair(d)
    load = d0 * HIGH[k]
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    R, gores = 142.0, 16
    base = load + d * 232
    rows = 6

    def rib(i, q):
        """q runs from the skirt (0) to the edge of the hole in the crown (1)."""
        th = 0.10 + (1.36 - 0.10) * q
        e = math.tau * i / gores
        o = a * math.cos(e) + b * math.sin(e)
        return base + o * R * math.cos(th) * (1 + 0.05 * math.sin(math.pi * q)) + d * 104 * math.sin(th)
    for i in range(gores):
        for j in range(rows):
            p = [rib(i, j / rows), rib(i + 1, j / rows), rib(i + 1, (j + 1) / rows), rib(i, (j + 1) / rows)]
            up, over, m = (p[2] + p[3] - p[0] - p[1]) / 2, (p[1] + p[2] - p[0] - p[3]) / 2, sum(p) / 4
            n = np.cross(over, up)
            n = n if n @ (m - base) > 0 else -n
            puff = n / np.linalg.norm(n) * 5 * math.sin(math.pi * (j + 0.5) / rows)
            if k % 3 == 1 and j == 3:
                continue                                         # a ring sail: one course left out all round
            colour = (team if i % 2 else trim) if k % 3 == 0 else (team if j in (0, 1, 5) else W.BLUE) if k % 3 == 1 else (team if (i + j) % 4 < 2 else W.BLUE)
            w.part = "canopy"
            w.plate(m + puff, n, up, (np.linalg.norm(over) * 0.88, 6, np.linalg.norm(up) * 0.92), colour)
        if i % 2 == 0:
            w.part = "cord"
            w.rod([rib(i, 0) - d * 7, load + d * 64], 5, 5, 58, W.BLUE if i % 4 else trim, normal=lambda _c, i=i: a * math.cos(math.tau * i / gores) + b * math.sin(math.tau * i / gores), fill=0.95)
    w.part = "crate"                                             # an open crate: boards with gaps, and straps
    f, s = a, b
    for ax, u, v in ((d, f, s), (f, s, d), (s, d, f)):
        for g in (-1, 1):
            for q in (-1, 0, 1):
                w.plate(load + ax * g * 38 + v * q * 25, ax, u, (21, 8, 68), trim if q == 0 else team)
    w.sow(base + d * 118, d, W.BASKET)


def wing(w, c, f, team, trim, bank):
    """A square canopy: seven cells side by side, open at the front, blown up by their own going forward."""
    d = W.unit(c)
    f = W.unit(f)
    s = W.unit(np.cross(d, f))
    u = np.cross(f, s)
    s, u = s * math.cos(bank) + u * math.sin(bank), u * math.cos(bank) - s * math.sin(bank)
    top = c + u * 150
    n = 7
    w.part = "wing"
    for i in range(n):
        e = (i - (n - 1) / 2) * 0.17
        o = u * math.cos(e) + s * math.sin(e)
        t = np.cross(f, o)
        m = top + (o - u) * 260
        for h, g in ((17, 1), (-17, -1)):
            for x in (-1, 1):
                w.plate(m + o * (h - (5 if x < 0 and g > 0 else 0)) + f * x * 34, W.unit(o * g - f * 0.1 * (x < 0) * g), f, (39, 6, 62), (team if i % 2 else trim) if g > 0 else W.BLUE)
        r = top + (u * math.cos(e - 0.085) + s * math.sin(e - 0.085) - u) * 260
        o2 = u * math.cos(e - 0.085) + s * math.sin(e - 0.085)
        w.plate(r, np.cross(f, o2), f, (22, 6, 100), team)
        if i % 2 == 0:
            w.part = "cord"
            for x in (-1, 1):
                w.rod([m - o * 25 + f * x * 40, c + u * 16], 5, 5, 60, W.BLUE, normal=lambda _c, t=t: t)
            w.part = "wing"
    w.part = "crate"
    for g in (-1, 1):
        w.plate(c + s * g * 13, s, u, (22, 9, 38), trim)


def display(w):
    """Four wings chasing one another down a wide helix, each with a rope of smoke behind it."""
    for k in range(4):
        def fly(q, k=k):
            """q runs from the start of the smoke, high and far round, to where the flyer is now."""
            e = math.tau * (k / 4 + 1.55 * q)
            la = 0.34 + 0.10 * math.sin(math.tau * 1.5 * q)
            return H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)]) * (1080 - 330 * q + 28 * math.sin(math.tau * (2 * q + k / 4)))
        pts = np.array([fly(q) for q in np.linspace(0, 0.955, 400)])
        w.part = "smoke"
        for j in range(3):                                       # a rope of three strands
            e = np.linspace(0, 60, len(pts)) + math.tau * j / 3
            go = W.unit(np.gradient(pts, axis=0))
            up = W.unit(pts - go * (pts * go).sum(1)[:, None])
            side = np.cross(up, go)
            wide = np.linspace(26, 11, len(pts))[:, None]
            strand = pts + (up * np.cos(e)[:, None] + side * np.sin(e)[:, None]) * wide
            w.rod(strand, 14, 6, 46, W.TEAMS[k % 3] if j else W.BLUE, normal=lambda c: c, fill=0.82)
        wing(w, fly(1.0), fly(1.01) - fly(0.99), W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], 0.35)


def patchwork(w):
    """Fields, each ploughed its own way, with a hedge wherever two of them meet."""
    F = np.array(FIELDS)
    for p in W.fibonacci(1180):
        dots = F @ p
        order = np.argsort(-dots)
        k, k2 = int(order[0]), int(order[1])
        edge = (dots[k] - dots[k2]) / np.linalg.norm(F[k] - F[k2]) * G0
        if edge < 17:
            n = F[k2] - F[k]
            n = W.unit(n - p * (n @ p))
            w.part = "hedge"
            w.plate(p * (G0 + 5), p, np.cross(p, n), (19, 22, 35), W.TEAMS[2])
            continue
        e = 1.7 * k
        ref = W.unit(np.cross(F[k], [math.cos(e), math.sin(e), 0.3]))
        g = W.unit(ref - p * (ref @ p))
        w.part = "field"
        kind = k % 5
        w.plate(p * (G0 - 6), p, g, (30, 6, 36), W.BLUE if kind in (0, 2) else W.TEAMS[kind % 3 if kind != 4 else 1])
        if int(p[2] * 6007) % 41 == 0:
            w.sow(p * G0, p, (W.BED, W.CLIMB, W.LEDGE, W.WATER)[k % 4])


def build(w):
    for k in range(10):
        canopy(w, k)
    display(w)
    patchwork(w)
    land.first(w, "crate", "wing", "canopy", "smoke", "cord")


def by(k, p, q, r, tr, fov=90):
    d = DROPS[k]
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * p + b * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": (a if abs(p) + abs(q) < 90 else d).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 52},
    "canopy": by(6, 330, 200, 800, 830, 84),
    "under": by(1, 60, 40, 680, 1000, 92),
    "crown": by(3, 260, -190, 1110, 820, 88),
    "smoke": {"pos": (H @ np.array([math.cos(0.9) * 0.96, math.sin(0.9) * 0.96, 0.10]) * 900).tolist(), "target": (H @ np.array([math.cos(1.9), math.sin(1.9), 0.38]) * 860).tolist(), "fov": 96, "up": (H @ np.array([math.cos(0.9), math.sin(0.9), 0.1])).tolist()},
}
PARTS = {"nucleus": "Bigbrolly", "membrane": "Secretbase", "cytoplasm": ("Airdrop", "streams"), "sky": "Balloons"}
FLORA = [
    {"species": "Barley", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 7), ("Hare", "Time", 5), ("Hummingbird", "Charge", 5), ("Beetle", "Mass", 5), ("Silkmoth", "Space", 4), ("Firefly", "Charge", 4))]
HIVES = []
