"""The inside of a nose, one second before the sneeze, with a grain of pollen for the core's house.

Under a microscope pollen is not powder: every plant makes its own, and each is carved. The great one is a hollyhock's, a hollow ball in a net of ridges
with a spike at every knot. The hairs of the nose have caught it, and forty more of four other sorts, and strung them together with something wet.
"""
import math

import numpy as np
from scipy.spatial import SphericalVoronoi

import land
import room
import setting
import world as W

KEY = "pollen"
SEED = 1123
NAME = "Bless You"
DESCRIPTION = "Up a nose, one second before the sneeze. A single grain of pollen hangs round the core, carved like a palace, with a spike at every corner. Go in by one of its three round doors, follow the coiled tube inside, and come out among the hairs, where forty more grains are stuck and nothing is going to hold much longer."
ORIGIN = {
    "maker": "a flower that throws its dust on the wind, and a creature that happened to breathe in",
    "today": "it is laid whole, a second before the sneeze",
    "needs": "a creature that breathes: one great gust through the cell, that takes everything loose with it",
}
TUBE, SPIKE, NET = W.TEAMS
AIR = W.unit([0.30, 0.25, 0.92])                                             # the way in, up the nose
U, V = W.tangent_pair(AIR)
DOORS = [W.unit(U * math.cos(a) + V * math.sin(a) + AIR * z) for a, z in ((0.35, 0.55), (2.45, -0.25), (4.50, 0.15))]
LENS = W.unit(DOORS[0] * 0.75 + AIR * 0.75)
FLOOR, WALL = 588.0, 622.0


def net(n):
    s = SphericalVoronoi(W.fibonacci(n), 1.0)
    s.sort_vertices_of_regions()
    edges = {tuple(sorted(e)) for r in s.regions for e in zip(r, r[1:] + r[:1])}
    return s, sorted(edges)


def shut(p, more=0.0):
    d = W.unit(p)
    return any(d @ h > math.cos(0.30 + more) for h in DOORS)


def great(w):
    s, edges = net(104)
    w.part = "net"
    for a, b in edges:                                                       # ridges that stand on edge, and every one the side of two rooms
        p, q = s.vertices[a], s.vertices[b]
        if np.linalg.norm(p - q) < 0.035 or shut(p + q):
            continue
        for k in range(2):
            m = p + (q - p) * (0.15 + 0.70 * (k + 0.5) / 2)
            d = W.unit(m)
            L = np.linalg.norm(q - p) * WALL * 0.335
            w.plate(d * WALL, np.cross(d, W.unit(q - p)), W.unit(q - p), (46, 13, L), NET)
    w.part = "spike"
    for v in s.vertices:
        if shut(v, 0.05) or v @ LENS > 0.93:
            continue
        x, y = W.tangent_pair(v)
        a = 1.9 * float(v @ U) + 2.3 * float(v @ V)                          # four sides to a spike, and each turned its own way
        x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        for h, t in ((672, 38), (724, 28), (776, 18), (822, 8)):
            w.plate(v * h, x, v, (t, t, 49 if h < 800 else 38), SPIKE)
    w.part = "floor"
    for r, c in zip(s.regions, s.points):                                    # a pierced floor to every room
        if shut(c):
            continue
        P = s.vertices[r]
        for p, q in zip(P, np.roll(P, -1, 0)):
            m = W.unit(W.unit(p + q) * 0.66 + c * 0.34)
            t = W.unit(q - p)
            w.plate(m * FLOOR, m, t, (np.linalg.norm(W.unit(p + q) - c) * FLOOR * 0.40, 9, np.linalg.norm(q - p) * FLOOR * 0.52), W.BLUE)
    for h in DOORS:
        for k, (a, r, wide, dom) in enumerate(((0.300, 604, 58, SPIKE), (0.345, 640, 30, NET), (0.262, 574, 24, TUBE))):
            w.part = "door"
            w.ring(h * r * math.cos(a), h, r * math.sin(a), wide, 14, 30, dom, face="out", fill=0.94)


def coil(w):
    """Folded up inside: the tube it would have grown, if it had come down on a flower."""
    w.part = "tube"
    N = 9.0
    P = []
    for t in np.linspace(0.05, 0.95, 700):
        b = math.pi * (t - 0.5)
        a = math.tau * N * t
        r = 494 + 20 * math.sin(3 * a)
        P.append((DOORS[1] * math.sin(b) + (np.cross(DOORS[1], W.tangent_pair(DOORS[1])[0]) * math.sin(a) + W.tangent_pair(DOORS[1])[0] * math.cos(a)) * math.cos(b)) * r)
    P = [p for p in P]
    w.rod(np.array(P), 34, 22, 40, TUBE, normal=W.unit, fill=0.92)


def grain(w, c, R, sort, ax):
    """Four other plants' pollen: a birch's, a pine's with its two air bags, a ragweed's, a lily's long one."""
    x, y = W.tangent_pair(ax)
    w.part = "grain"
    if sort == 0:                                                            # smooth, with three stoppered mouths
        for d in W.fibonacci(38):
            w.plate(c + d * R, d, W.tangent_pair(d)[0], (R * 0.48, 10, R * 0.48), NET)
        for j in range(3):
            o = x * math.cos(math.tau * j / 3) + y * math.sin(math.tau * j / 3)
            w.ring(c + o * R * 1.12, o, R * 0.24, 16, 12, 8, SPIKE, face="axis")
    elif sort == 1:                                                          # a body and two balloons
        for d in W.fibonacci(34):
            w.plate(c + (d - ax * (d @ ax) * 0.25) * R * 0.86, d, W.tangent_pair(d)[0], (R * 0.44, 10, R * 0.44), NET)
        for m in (-1, 1):
            b = c + x * m * R * 1.12 + ax * R * 0.62
            for d in W.fibonacci(26):
                if (b + d * R * 0.66 - c) @ (b + d * R * 0.66 - c) > (0.95 * R) ** 2:
                    w.plate(b + d * R * 0.66, d, W.tangent_pair(d)[0], (R * 0.36, 7, R * 0.36), TUBE)
    elif sort == 2:                                                          # all thorns
        for d in W.fibonacci(40):
            w.plate(c + d * R * 0.82, d, W.tangent_pair(d)[0], (R * 0.38, 10, R * 0.38), NET)
            w.plate(c + d * R * 1.10, W.tangent_pair(d)[0], d, (R * 0.12, R * 0.12, R * 0.40), SPIKE)
    else:                                                                    # long, with a groove down it
        for i in range(7):
            s = -1 + 2 * (i + 0.5) / 7
            r = R * 0.72 * math.sqrt(1 - s * s)
            for j in range(1, 9):
                o = x * math.cos(math.tau * j / 9) + y * math.sin(math.tau * j / 9)
                n = W.unit(o * r / R / 0.72 + ax * s * 0.6)
                t = np.cross(np.cross(ax, o), n)
                w.plate(c + o * r + ax * s * R * 1.35, n, np.cross(ax, o), (R * 0.33, 10, math.tau * r / 9 * 0.92), NET if j not in (1, 8) else SPIKE)


def hairs(w):
    """Rooted in the wall, all blown the one way by the breath that is still coming in."""
    out, k = [], 0
    for d in W.fibonacci(74):
        z = float(d @ AIR)
        if abs(z) > 0.90 or d @ LENS > 0.80:
            continue
        P = []
        g = W.unit(AIR - d * z)
        s = np.cross(d, g) * (1 if k % 2 else -1)
        L = 330 + 110 * ((k * 0.618) % 1)
        for t in np.linspace(0, 1, 22):
            q = d * (1166 - L * math.sin(1.45 * t)) + g * (430 * t ** 1.7) + s * 90 * t * t
            r = np.linalg.norm(q)
            P.append(q / r * min(max(r, 700), 1168))
        P = np.array(P)
        k += 1
        if out and min(np.linalg.norm(P[8:, None] - o[None, 8:], axis=2).min() for o in out) < 70:
            continue
        out.append(P)
        w.part = "hair"
        w.rod(P, 40, 34, 40, TUBE, normal=W.unit, taper=lambda t: 1.15 - 0.92 * t, fill=0.93)
        w.part = "root"
        w.ring(P[0] - d * 8, d, 44, 26, 12, 9, SPIKE, face="axis")
        w.ring(P[1], W.unit(P[1] - P[0]), 33, 12, 22, 8, W.BLUE, face="out")
    return out


def caught(w, H):
    rng = np.random.default_rng(SEED)
    C = []
    for k, P in enumerate(H):
        for j in ((9, 17) if k % 3 == 1 else (14,) if k % 3 else (19,)):
            R = 50 + 16 * ((k * 0.38 + j) % 1) + 10 * (k % 2)
            o = W.unit(rng.normal(size=3))
            t = W.unit(P[min(j + 1, 21)] - P[j - 1])
            o = W.unit(o - t * (o @ t))
            c = P[j] + o * (R * 1.45 + 14)
            if not 560 < np.linalg.norm(c) < 1100 or np.linalg.norm(c) - 1.5 * R < 640 or c @ LENS > 0.88 * np.linalg.norm(c):
                continue
            if any(np.linalg.norm(c - b) < 1.6 * (R + r) for b, r in C) or min(np.linalg.norm(Q - c, axis=1).min() for m, Q in enumerate(H) if m != k) < 1.5 * R:
                continue
            C.append((c, R))
            grain(w, c, R, len(C) % 4, W.unit(rng.normal(size=3)))
    # and something wet, strung from hair to hair
    w.part = "wet"
    for k, P in enumerate(H):
        d = sorted(((np.linalg.norm(P[12] - Q[15]), m) for m, Q in enumerate(H) if m != k))[:1 + k % 2]
        for far, m in d:
            if not 90 < far < 420:
                continue
            a, b = P[12], H[m][15]
            sag = -W.unit(a + b) * 0.22 * far
            S = np.array([a + (b - a) * t + sag * 4 * t * (1 - t) for t in np.linspace(0.05, 0.95, 12)])
            w.rod(S, 9, 9, 27, W.BLUE, taper=lambda t: 1.5 - 2.4 * t * (1 - t), fill=0.95)
            for t in (3, 6, 8):
                for z in (-1, 1):
                    n = W.unit(S[t])
                    w.plate(S[t] + n * z * 13, n, W.unit(b - a), (24, 13, 24), W.BLUE)


def build(w):
    great(w)
    coil(w)
    H = hairs(w)
    caught(w, H)
    e = setting.Empty(w, LENS, 420)
    w.part = "dust"                                                          # broken pieces, and the plain dust of a room
    for k, p in enumerate(e.places(60, 60, 150)):
        x, y = W.tangent_pair(W.unit(p + 300 * V * math.sin(k)))
        for j in range(5):
            a = 2.4 * k + 0.62 * j
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(p + o * 40, o, np.cross(W.unit(np.cross(x, y)), o), (30, 8, 22), (SPIKE, NET)[k % 2])
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (470 if i % 2 else 700), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "door", "spike", "net", "hair")
    room.open_starts(w)


def eye(p, q, fov=92, up=AIR):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(LENS * 1165, np.zeros(3), 100, V),
    "door": eye(DOORS[1] * 900 - AIR * 160 + 120 * np.cross(DOORS[1], AIR), DOORS[1] * 420, 94),
    "inside": eye(W.unit(DOORS[2] + 0.35 * AIR) * 535, W.unit(DOORS[2] + 1.6 * np.cross(DOORS[2], AIR)) * 540, 108, DOORS[2]),
    "hairs": eye(W.unit(-LENS + 0.7 * U) * 1040, W.unit(-LENS - 0.5 * U) * 740, 98),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Pinwheels", "cytoplasm": ("Tenfold", "streams"), "sky": "Countingonit"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Elephant", "Charge"), ("Anteater", "Mass"), ("Wasp", "Space"), ("StarMole", "Time"))]
HIVES = []
