"""Six phages standing on the core, each a crystal-shaped head on a sprung tail and six jointed legs.

Three faces of every head are open, so the thread it carries shows inside, spooled in rings: a true double helix, which
runs down through the tail and comes out coiled on the shore. The core's own thread, torn loose, winds between them, a ladder to fly along.
"""
import math

import numpy as np

import ground as G
import world as W

KEY = "phages"
SEED = 19
NAME = "Phages"
DESCRIPTION = "Six phages have landed on the core and are pouring their thread into it. Weave between their legs, spiral up a sprung tail, and dive through the open faces of the head to see the coil inside."
PARTS = {"nucleus": "Chromatin", "membrane": "Honeycomb", "cytoplasm": ("Spore", "clumps"),
         "sky": "Tissue"}
ORIGIN = {
    "maker": "six living phages that landed on the core to turn it into more of themselves",
    "today": "a parasite rides or grazes a host (the fauna's feeding rules) and a swarm grows by eating; nothing feeds on the core",
    "needs": "a creature that stands on the core and spends its own mass there to raise its young",
}
_turn = W.frame(W.unit(np.array([0.5, 0.7, 0.55])), W.unit(np.array([0.3, -0.2, 1.0])))
_turn = _turn if isinstance(_turn, np.ndarray) and _turn.shape == (3, 3) else np.eye(3)
STAND = [_turn @ np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
CORNERS = [_turn @ W.unit(np.array(v, float)) for v in ((1, 1, 1), (1, 1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1), (-1, -1, -1), (-1, 1, -1), (-1, 1, 1))]
PHI = (1 + 5 ** 0.5) / 2
VERTS = np.array([W.unit(np.array(v, float)) for v in ((-1, PHI, 0), (1, PHI, 0), (-1, -PHI, 0), (1, -PHI, 0), (0, -1, PHI), (0, 1, PHI), (0, -1, -PHI), (0, 1, -PHI), (PHI, 0, -1), (PHI, 0, 1), (-PHI, 0, -1), (-PHI, 0, 1))])
FACES = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
OPEN = (2, 6, 14)
R = 158.0


class Phage:
    def __init__(self, i):
        self.z = STAND[i]
        u, v = W.tangent_pair(self.z)
        a = i * 0.8
        self.x, self.y = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
        self.base = 516 + 18 * (i % 3)                           # some still ride high on their legs, some have sunk down
        self.head = self.base + 262 + R
        self.own = i % 3
        # stand the solid on a corner: its first corner points down the tail
        d = VERTS[0]
        e = W.unit(VERTS[11] - d * float(VERTS[11] @ d))
        F = np.stack([e, np.cross(d, e), d])
        self.turn = F.T @ np.stack([self.x, self.y, -self.z])

    def p(self, x, y, z):
        return self.x * x + self.y * y + self.z * z

    def polar(self, r, a, z):
        return self.p(r * math.cos(a), r * math.sin(a), z)


def head(w, f):
    c = f.z * f.head
    V = c + VERTS @ f.turn * R
    own, two = W.TEAMS[f.own], W.TEAMS[(f.own + 1) % 3]
    w.part = "edge"
    done = set()
    for t in FACES:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            if (min(a, b), max(a, b)) not in done:
                done.add((min(a, b), max(a, b)))
                w.rod([V[a] + (V[b] - V[a]) * q for q in (0.07, 0.35, 0.65, 0.93)], 10, 8, 31, W.BLUE, normal=lambda p: p - c)
    for v in V:
        o = W.unit(v - c)
        if o @ f.z > -0.9:
            w.plate(v + o * 8, W.tangent_pair(o)[0], o, (13, 13, 22), two)
    w.part = "face"
    m = 4
    for k, t in enumerate(FACES):
        if k in OPEN:
            continue
        A, B, C = V[t[0]], V[t[1]], V[t[2]]
        n = W.unit(np.cross(B - A, C - A))
        n = n if n @ ((A + B + C) / 3 - c) > 0 else -n
        for i in range(m):                                       # capsomers: a small three-armed boss on each lattice point
            for j in range(m - i):
                q = np.array([i + 0.62, j + 0.62, m - 1 - i - j + 0.62]) / (m + 0.86)
                g = A * q[0] + B * q[1] + C * q[2]
                for h, corner in enumerate((A, B, C)):
                    go = corner - g
                    go = W.unit(go - n * float(go @ n))
                    w.plate(g + go * 9.4 + n * (2.0 if (i + j) % 2 else -1.0), n + go * 0.28, go, (10.5, 3, 15.5), own if (i + j + k) % 3 else two)


def spool(w, f):
    """The thread in the head: a double helix wound in four rings one over another, then down the tail to the shore."""
    w.part = "thread"
    c = f.z * f.head
    pts = []
    for t in np.linspace(0, 1, 420):
        a = t * math.tau * 4.0
        r = 74 * (0.75 + 0.35 * math.sin(math.pi * t))
        pts.append(c + f.p(r * math.cos(a), r * math.sin(a), 66 - 132 * t))
    end = pts[-1]
    pts += [end * (1 - q) + (f.z * (f.head - 122)) * q for q in np.linspace(0.1, 1, 12)]
    helix(w, f, np.array(pts), 10.5, 23)
    helix(w, f, np.array([f.z * z for z in np.linspace(f.base - 12, 452, 20)]), 8, 17)
    coil = []
    for t in np.linspace(0, 1, 200):                             # what has come out lies on the shore in a flat coil
        a = t * math.tau * 2.6
        d = W.unit(f.z + (f.x * math.cos(a) + f.y * math.sin(a)) * (0.05 + 0.20 * t))
        coil.append(d * (449 + 4 * math.sin(a * 5)))
    helix(w, f, np.array(coil), 8.5, 24)


def helix(w, f, line, r, step):
    P = W.resample(line, step)
    Z = W.unit(np.gradient(P, axis=0))
    x = W.unit(np.cross(Z, f.z + f.x * 0.013))
    y = np.cross(Z, x)
    for k in range(len(P)):
        a = k * 0.78
        o = x[k] * math.cos(a) + y[k] * math.sin(a)
        for m in (-1, 1):
            w.plate(P[k] + o * m * r, o, W.unit(Z[k] + np.cross(Z[k], o) * m * r * 0.78 / step), (5.5, 3.5, step * 0.86), W.TEAMS[(f.own + (2 if m > 0 else 1)) % 3])
        if k % 2 == 0:
            w.plate(P[k], Z[k], o, (3, 2.4, 2 * r - 7), W.BLUE)


def tail(w, f):
    own, two = W.TEAMS[f.own], W.TEAMS[(f.own + 1) % 3]
    top = f.head - R * 1.02
    w.part = "tail"
    for z, r, n in ((top - 8, 34, 12), (top - 20, 46, 16)):      # the collar and its whiskers
        w.ring(f.z * z, f.z, r, 9, 7, n, W.BLUE)
    for k in range(6):
        o = f.polar(1, k * math.tau / 6, 0)
        w.rod([f.z * (top - 20) + o * (54 + 62 * q) - f.z * (30 * q - 58 * q * q) for q in np.linspace(0, 1, 8)], 4, 4, 19, two, normal=f.z)
    rows = int((top - 34 - f.base - 26) / 16)
    for j in range(rows):                                        # the sheath: six strands wound up the tail, swelling where it is squeezed
        z = f.base + 28 + 16 * j
        r = 27 + 5 * math.sin(j * 0.42 + f.own) + 5 * max(0, 1 - j / 5)
        for k in range(12):
            a = (k + 0.42 * j) * math.tau / 12
            o = f.polar(1, a, 0)
            w.plate(f.z * z + o * r, o, f.z + np.cross(f.z, o) * 0.52, (10.5, 6, 15), own if (k // 2) % 3 else W.BLUE)
    w.part = "plate"
    for r, n, z, c in ((20, 8, 0, two), (36, 12, 2, own), (53, 18, 5, W.BLUE)):       # the six-sided base
        for k in range(n):
            a = k * math.tau / n
            hexed = r / math.cos((a + math.pi / 6) % (math.pi / 3) - math.pi / 6)
            w.plate(f.polar(hexed, a, f.base + z), f.z, np.cross(f.z, f.polar(1, a, 0)), (12, 9, math.tau * r / n * 0.88), c)
    for k in range(6):                                           # short pins, down from its corners
        o = f.polar(1, k * math.tau / 6, 0)
        w.rod([f.z * (f.base - 8 - 52 * q) + o * (56 + 9 * q) for q in (0, 0.5, 1)], 7, 7, 24, two, normal=o, taper=lambda q: 1.2 - 0.7 * q)


def legs(w, f):
    w.part = "leg"
    for k in range(6):
        a = (k + 0.5) * math.tau / 6
        o, side = f.polar(1, a, 0), f.polar(1, a + math.pi / 2, 0)
        hip = f.z * (f.base + 8) + o * 62
        knee = f.z * (f.base + 150 + 14 * (k % 2)) + o * 182
        d = W.unit(f.z + o * 0.70)
        foot = d * 424
        dom = W.TEAMS[(f.own + (k % 2)) % 3]
        for a0, a1, n in ((hip, knee, 1), (knee, foot, 2)):
            go = a1 - a0
            for m in (-1, 1):                                    # each length is two thin rails, crossed between
                w.rod([a0 + go * q + side * m * (4 + 5 * math.sin(math.pi * q)) for q in np.linspace(0.05, 0.95, 9)], 6, 6, 33, dom, normal=side)
        w.add(knee, W.frame(o, side), (22, 13, 22), W.BLUE)
        u, v = W.tangent_pair(d)
        for q in range(5):                                       # toes
            t = u * math.cos(q * math.tau / 5) + v * math.sin(q * math.tau / 5)
            w.plate(d * 429 + t * 17, d, t, (7, 4, 20), W.BLUE)
        w.sow(W.unit(d + side * 0.10) * 424, d, (W.BED, W.CLIMB)[k % 3 == 0])
        if k % 2:
            w.sow(knee + o * 10, o, W.LEDGE)


def build(w):
    for i in range(6):
        f = Phage(i)
        head(w, f)
        tail(w, f)
        spool(w, f)
        legs(w, f)
        for k in range(3):
            q = f.polar(1, k * math.tau / 3, 0)
            w.sow(f.z * (f.head - R * 0.2) + q * R * 1.12, q, W.WATER)
    w.part = "gate"                                              # the core's own small gates stand between them, waiting to be fooled
    for d in W.fibonacci(230):
        if (np.array(STAND) @ d).max() > 0.955:
            continue
        u, v = W.tangent_pair(d)
        for q in range(3):
            a = q * math.tau / 3 + d[0] * 9
            o = u * math.cos(a) + v * math.sin(a)
            w.plate(d * 435 + o * 8, o, d + o * 0.45, (7, 3.5, 26), W.TEAMS[q])
    torn(w)


def torn(w):
    """The core's own thread, pulled out of it: one great ladder that winds round the whole cell between the phages."""
    w.part = "ladder"
    keys = []
    for k in range(8):
        a, b = CORNERS[k], CORNERS[(k + 1) % 8]
        keys.append(a * (690 + 130 * math.sin(k * 2.4)))
        keys.append(W.unit(a + b) * (640 + 190 * (k % 2)))
    P = W.resample(np.array(G.smooth(np.array(keys + keys[:3]), 700)), 25)
    Z = W.unit(np.gradient(P, axis=0))
    o0 = W.unit(P)
    for k in range(len(P)):
        if np.linalg.norm(P[k] - P[0]) < 60 and k > len(P) // 2:
            break
        x = W.unit(o0[k] - Z[k] * float(o0[k] @ Z[k]))
        y = np.cross(Z[k], x)
        a = k * 0.30
        o = x * math.cos(a) + y * math.sin(a)
        gap = (k // 9) % 5 == 4                                  # here and there the two sides have come apart
        for m in (-1, 1):
            r = 44 + (16 if gap else 0)
            w.plate(P[k] + o * m * r, o, Z[k] + np.cross(Z[k], o) * m * r * 0.30 / 25, (15, 6, 25), W.TEAMS[(k // 24 + (1 if m > 0 else 0)) % 3])
            if not gap:
                w.plate(P[k] + o * m * 19, Z[k], o, (7, 5, 30), W.BLUE if (k * 7 + m) % 3 else W.TEAMS[(k // 24 + 2) % 3])
            elif k % 2:
                w.plate(P[k] + o * m * 44, Z[k], o, (7, 5, 18), W.BLUE)
        if k % 16 == 8:
            w.sow(P[k] + x * 62, x, W.LEDGE)
    for d in CORNERS:
        u, v = W.tangent_pair(d)
        for j in range(3):
            a = j * math.tau / 3
            e = W.unit(d + (u * math.cos(a) + v * math.sin(a)) * 0.22)
            w.sow(e * 424, e, W.BASKET)


def near(i, x, y, z, to, fov):
    f = Phage(i)
    return {"pos": f.p(x, y, z).tolist(), "target": f.p(*to).tolist(), "fov": fov}


SHOTS = {
    "whole": {"azimuth": 20, "elevation": 14, "radius": 1010, "distance": 0.94, "centreOrigin": True, "fov": 48},
    "phage": near(0, 560, 300, 860, (0, 0, 740), 62),
    "coil": near(0, 215, -160, 985, (0, 0, 925), 72),
    "legs": near(0, 330, 200, 500, (-60, 0, 640), 82),
}
FLORA = [
    {"species": "Radiolarian", "element": "Space", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Snowflake", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.1},
    {"species": "Diatom", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "StarMoss", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "Spire", "element": "Space", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 1.0},
    {"species": "Lantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 1.0},
    {"species": "BeardLichen", "element": "Mass", "count": 6, "cap": 8, "sites": W.WATER, "scale": 0.3},
    {"species": "Rosette", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Phage", "Charge"), ("Phage", "Space"), ("Nettle", "Space"), ("Copepod", "Time"), ("Wisp", "Mass"), ("Tadpole", "Time"))]
HIVES = []
