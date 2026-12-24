"""Six great orb webs in one rigging: twelve long lines carry them from hub to hub round the core.

Each web is spun as a real one is: radii, a wide free zone round the hub, one spiral thread, and an open sector with only a
signal line down it, which is the door. The dew sits on the spiral.
"""
import math

import numpy as np

import world as W
from lineup import OCTA, Seat

KEY = "orbwebs"
SEED = 83
NAME = "Orb Webs"
DESCRIPTION = "Six great webs hang in one rigging. Skim a spiral from rim to hub, slip out through the open sector, and ride a line to the next web."
ORIGIN = {
    "maker": "living spiders (Garrett, 2026-12-23): they spin the webs the way bees build comb",
    "today": "the Weaver swims but spins nothing; the bee hive (ECOSYSTEM 66) and the builder colonies do build in place",
    "needs": "a spider that spins: mass it has eaten laid back as a web, thread by thread",
}
RADII = 24
REACH = 330.0
TURNS = 13
DOOR = 3                 # radii gaps left open


def web(w, i, d, dom):
    ring = W.unit(OCTA[(i + 1) % 6] + 0.6 * OCTA[(i + 2) % 6])
    s = Seat(d * 800, W.unit(ring + 0.28 * d), i * 0.7)
    rim = lambda a: REACH * (1 + 0.09 * math.cos(3 * a + i) + 0.05 * math.cos(7 * a))
    sag = lambda r: 34 * (r / REACH) ** 2
    door = math.tau * DOOR / RADII
    w.part = "radius"
    for k in range(RADII):
        a = k * math.tau / RADII
        if 0 < k < DOOR:
            continue
        w.rod([s.polar(r, a, sag(r)) for r in np.linspace(24, rim(a), 12)], 3.4, 2.6, 27, W.BLUE, normal=s.z)
    w.part = "hub"
    for r in (17, 29):
        w.ring(s.p(0, 0, sag(r) - 5), s.z, r, 4, 3, int(r * 0.62), W.BLUE)
    w.part = "spiral"
    pts = []
    n = TURNS * 72
    for k in range(n + 1):
        t = k / n
        a = t * TURNS * math.tau
        inner = (a % math.tau) / math.tau
        r = 74 + (rim(a) - 88) * t
        pts.append((a % math.tau, s.polar(r, a, sag(r) + 5.5), inner))
    for k in range(n):
        a0, p, _ = pts[k]
        a1, q, _ = pts[k + 1]
        if a0 < door - 1e-6 or a1 < a0 - 3:
            continue
        L = np.linalg.norm(q - p)
        w.plate((p + q) / 2, s.z, q - p, (5.2, 2.6, L * 0.86), dom)
        if (k * 7 + i * 5) % 41 == 0:
            w.part = "dew"
            w.add((p + q) / 2 + s.z * 15, W.frame(s.z), (7, 7, 7), W.BLUE, W.SHIELDED)
            w.part = "spiral"
    w.part = "frame"
    edge = [s.polar(rim(a) + 9, a, sag(rim(a)) + 2) for a in np.linspace(0, math.tau, 90, endpoint=False)]
    w.rod(edge, 7, 5, 22, dom, normal=s.z, closed=True, fill=0.84)
    for k in range(0, RADII, 2):
        a = (k + 0.5) * math.tau / RADII
        w.sow(s.polar(rim(a) + 22, a, sag(rim(a))), s.polar(1, a) - s.o, W.LEDGE if k % 4 else W.WATER)
    w.sow(s.p(0, 0, -14), -s.z, W.CLIMB)
    w.sow(s.p(0, 0, 26), s.z, W.CLIMB)
    return s, rim, sag


def build(w):
    webs = [web(w, i, d, W.TEAMS[i % 3]) for i, d in enumerate(OCTA)]
    w.part = "line"
    n = 0
    for i in range(6):
        for j in range(i + 1, 6):
            if abs(OCTA[i] @ OCTA[j]) > 0.5:
                continue
            ends = []
            for a, b in ((i, j), (j, i)):
                s, rim, sag = webs[a]
                to = OCTA[b] * 800 - s.o
                k = math.atan2(to @ s.y, to @ s.x)
                k = round(k / math.tau * RADII) * math.tau / RADII
                ends.append(s.polar(rim(k) + 17, k, sag(rim(k)) + 2))
            A, B = ends
            line = []
            for t in np.linspace(0, 1, 60):
                p = A * (1 - t) + B * t
                lift = np.linalg.norm(A) * (1 - t) + np.linalg.norm(B) * t
                line.append(W.unit(p) * (np.linalg.norm(p) * 0.45 + lift * 0.55))
            w.rod(line, 7, 5, 21, lambda k, m, n=n: W.TEAMS[(n + k * 3 // m) % 3], normal=lambda p: W.unit(p), fill=0.84)
            mid = line[30]
            w.sow(mid + W.unit(mid) * 9, W.unit(mid), W.BED)
            w.sow(mid - W.unit(mid) * 9, -W.unit(mid), W.BASKET)
            w.sow(line[16] + W.unit(line[16]) * 9, W.unit(line[16]), W.BED)
            w.sow(line[44] - W.unit(line[44]) * 9, -W.unit(line[44]), W.BASKET)
            n += 1


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 22, "radius": 1010, "distance": 0.90, "centreOrigin": True, "fov": 48},
    "face": {"pos": [900, 640, 330], "target": [800, 0, 0], "fov": 62},
    "door": {"pos": [560, 330, 640], "target": [60, 120, 800], "fov": 74},
    "line": {"pos": [720, 420, 640], "target": [100, 700, 60], "fov": 74},
}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.0},
    {"species": "StarMoss", "element": "Time", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.3},
    {"species": "BeardLichen", "element": "Time", "count": 10, "cap": 14, "sites": W.WATER, "scale": 0.7},
    {"species": "Frond", "element": "Space", "count": 8, "cap": 11, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 15, "sites": W.BED, "scale": 2.0},
    {"species": "Rosette", "element": "Time", "count": 10, "cap": 15, "sites": W.BED, "scale": 1.6},
    {"species": "VeilLantern", "element": "Mass", "count": 14, "cap": 20, "sites": W.BASKET, "scale": 5.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weaver", "Time"), ("Weaver", "Space"), ("Weaver", "Charge"), ("Dragonfly", "Time"), ("Wisp", "Space"), ("Beetle", "Mass"),
    ("Swift", "Time"))]
HIVES = []
