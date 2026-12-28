"""Eleven great sea urchins where they fell, their needles still up and still sharp.

Each is a flattened shell of plates in five double rows, open at the mouth and at the crown, so the largest can be
threaded from pole to pole; and round it the spines, that lengthen toward the shell's waist. Three kinds take turns: one all long needles,
one with a few heavy clubs, and one close-set and short whose shell is broken open. Every spine's last third is a sting.
Their small flat cousins, the sand dollars, stand on edge in the current over the whole core, and shed spines turn in the water.
"""
import math

import numpy as np

import detail as D
import world as W
from lineup import Seat

KEY = "urchins"
SEED = 103
NAME = "Urchins"
DESCRIPTION = "Eleven great urchins, and every needle still stings. Read the gaps between the spines, and thread an open shell from mouth to crown."
ORIGIN = {
    "maker": "eleven giant urchins, each taken for its crystals and left where it hung, needles up",
    "today": "a taken creature's body stays with its stings live (ECOSYSTEM 26.2, and 26.11 for a giant); the living Diadem has the same five rows",
    "needs": "a giant urchin; the living Diadem is one body of one crystal",
}
#        kind, test radius, distance from the core
FIELD = [("needle", 138, 790), ("club", 108, 850), ("broken", 172, 780), ("needle", 80, 900), ("club", 130, 800), ("needle", 140, 785),
         ("broken", 116, 850), ("club", 92, 890), ("needle", 122, 820), ("broken", 158, 790), ("club", 116, 820)]
TEAM = (0, 1, 1, 1, 2, 0, 0, 0, 2, 1, 2)       # which colour each wears, chosen so the three weigh the same
KIND = {  # rows of spines, one spine in how many plates, longest (in shell radii), thickness, taper
    "needle": dict(reach=1.72, thick=5.0, taper=lambda t: 1.45 - 1.15 * t, every=2),
    "club": dict(reach=1.35, thick=11.0, taper=lambda t: 0.55 + 0.75 * math.sin(math.pi * min(1, 0.15 + 0.85 * t)), every=4),
    "broken": dict(reach=0.95, thick=5.0, taper=lambda t: 1.4 - 0.9 * t, every=2),
}


def urchin(w, i, d, kind, R, far):
    turn = W.unit(np.cross(d, W.fibonacci(11)[(i * 4 + 3) % 11]) + d * 0.35)
    s = Seat(d * far, turn, i * 0.7)
    own, other = W.TEAMS[TEAM[i]], W.TEAMS[(TEAM[i] + 1) % 3]
    K = KIND[kind]
    flat = 0.74
    lo, hi = 0.36, math.pi - 0.36                           # the crown's opening and the mouth's

    def on(a, lat, push=0.0):
        """a round the axis, lat from the crown (0) to the mouth (pi); a soft five-sided swell, as a real one has."""
        r = R * (1 + 0.045 * math.cos(5 * a))
        n = W.unit((s.x * math.cos(a) + s.y * math.sin(a)) * math.sin(lat) * flat + s.z * math.cos(lat))
        return s.o + (s.x * math.cos(a) + s.y * math.sin(a)) * (r * math.sin(lat)) + s.z * (r * flat * math.cos(lat)) + n * push, n

    rows = max(8, int(round(R / 10.5)))
    # five double rows of tube-foot plates, and between each two of them four columns of the broad plates that carry the spines
    cols = [(f, off, 0.115, True) for f in range(5) for off in (-0.0575, 0.0575)]
    cols += [(f, 0.115 + 0.1925 * (g + 0.5), 0.1925, False) for f in range(5) for g in range(4)]
    broke = (0.5 + i, 1.15) if kind == "broken" else None     # a hole knocked in the side: where, and how wide
    side_gap = lambda a, lat: broke and math.hypot((math.remainder(a - broke[0], math.tau)) * math.sin(lat), lat - 1.45) < 0.52
    spines = []
    w.part = "shell"
    for f, off, wide, foot in cols:
        a = (f + off) * math.tau / 5
        for j in range(rows):
            lat = lo + (hi - lo) * (j + 0.5) / rows
            p, n = on(a, lat)
            if side_gap(a, lat):
                continue
            q0, q1 = on(a, lat - (hi - lo) / rows / 2)[0], on(a, lat + (hi - lo) / rows / 2)[0]
            across = np.linalg.norm(on(a + 0.5 * wide * math.tau / 5, lat)[0] - on(a - 0.5 * wide * math.tau / 5, lat)[0])
            w.plate(p, n, q1 - q0, (max(3, across * 0.88), 4, np.linalg.norm(q1 - q0) * 0.84), W.BLUE if foot else own)
            if not foot and (j + int(off / 0.1925 - 0.5)) % K["every"] == 0:
                spines.append((a, lat, len(spines)))
    w.part = "rim"
    for lat, count in ((lo - 0.10, 14), (hi + 0.10, 14)):
        c, r = s.o + s.z * (R * flat * math.cos(lat)), R * math.sin(lat)
        w.ring(c, s.z, r, 6, 6, count, other, fill=0.84)
    w.part = "spine"
    for a, lat, k in spines:
        p, n = on(a, lat, 4)
        L = R * K["reach"] * (0.42 + 0.58 * math.sin(lat) ** 1.6) * (0.82 + 0.18 * math.cos(k * 2.4))
        lean = W.unit(n + s.z * 0.10 * math.cos(k * 1.7) + np.cross(s.z, n) * 0.10 * math.sin(k * 2.9))
        dom = other if (k // 2) % 5 == 4 else own
        w.rod([p, p + lean * L], K["thick"], K["thick"], 30 if kind != "club" else 24, dom,
              lambda q, n: W.DANGER if q >= n * 0.66 else W.PLAIN, taper=K["taper"], fill=0.86)
    if R > 95:                                             # the lantern: five jaws that hang inside the mouth
        w.part = "lantern"
        for f in range(5):
            a = (f + 0.5) * math.tau / 5
            o = s.x * math.cos(a) + s.y * math.sin(a)
            c = s.o - s.z * R * flat * 0.92
            w.rod([c + o * R * 0.46 + s.z * R * 0.12, c + o * R * 0.52 + s.z * R * 0.36, c + o * R * 0.40 + s.z * R * 0.58], 11, 6, 14, W.BLUE, normal=o)
    w.sow(on(0.3, lo)[0] + s.z * 12, s.z, W.CLIMB)
    for f in range(5):
        a = f * math.tau / 5
        for lat, k in ((0.75, W.BED), (1.30, W.LEDGE), (1.85, W.LEDGE), (2.4, W.WATER)):
            if not side_gap(a, lat):
                p, n = on(a, lat, 8)
                w.sow(p, n, k)
        p, n = on(a, 1.57, -10)
        if R > 95 and not side_gap(a, 1.57):
            w.sow(p, -n, W.BASKET)


def dollar(w, d, go, size, dom):
    """A sand dollar standing on edge, a third of it in the sand: a rim, and the flower of five petals on its face."""
    face = W.unit(go + d * 0.55)                            # it leans back from the current
    up = W.unit(d - face * float(d @ face))
    side = np.cross(up, face)
    c = d * 434 + up * size * 0.42
    w.part = "dollar"
    for k in range(11):
        a = k * math.tau / 11
        o = up * math.cos(a) + side * math.sin(a)
        if o @ up > -0.75:
            w.plate(c + o * size * 0.86, W.unit(face + o * 0.3), np.cross(face, o), (size * 0.26, 3.4, size * 0.40), W.BLUE)
    for k in range(5):
        a = k * math.tau / 5
        o = up * math.cos(a) + side * math.sin(a)
        for m in (-1, 1):
            w.plate(c + o * size * 0.36 + np.cross(face, o) * m * size * 0.085 + face * 2, face, W.unit(o + np.cross(face, o) * m * 0.16), (size * 0.11, 3, size * 0.44), dom)


def bed(w, rng):
    room = D.Room(w)
    current = D.wander(19, 1.1)
    for k, d in enumerate(D.scatter(rng, 104, 0.182, tries=9000)):
        size = 30 + 24 * rng.random()
        if room.free(d * (436 + size * 0.5), size * 0.7, 20):
            dollar(w, d, current(d), size, W.TEAMS[k % 3])
    room.see()
    n = 0
    for _ in range(900):
        p = W.unit(rng.normal(size=3)) * rng.uniform(500, 1120)
        L = 34 + 50 * rng.random() ** 1.5
        if n < 90 and room.free(p, L * 0.6 + 8):
            go = W.unit(rng.normal(size=3))
            w.part = "shed"
            w.rod([p - go * L * 0.5, p + go * L * 0.5], 5, 5, L / 3, W.TEAMS[n % 3] if n % 2 else W.BLUE, taper=lambda t: 1.4 - 1.0 * t)
            room.see()
            n += 1


def build(w):
    for i, (d, (kind, R, far)) in enumerate(zip(W.fibonacci(11), FIELD)):
        urchin(w, i, d, kind, R, far)
    bed(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1050, "distance": 0.96, "centreOrigin": True, "fov": 48},
    "near": {"azimuth": 70, "elevation": -12, "radius": 1050, "distance": 0.62, "centreOrigin": True, "fov": 60},
    "bed": {"pos": [430, 320, 120], "target": [60, 400, -230], "fov": 84},
    "gaps": {"pos": [330, 330, 980], "target": [430, 120, 100], "fov": 74},
    "broken": {"pos": [458, 80, 128], "target": [627, 425, -182], "fov": 58},
}
PARTS = {"nucleus": "Pincushion", "membrane": "Airyinhere", "cytoplasm": ("Copepod", "clumps"), "sky": "Mermaids"}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.1},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 16, "sites": W.BED, "scale": 0.9},
    {"species": "MossCampion", "element": "Mass", "count": 12, "cap": 18, "sites": W.LEDGE, "scale": 1.6},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 16, "sites": W.LEDGE, "scale": 1.3},
    {"species": "GiantKelp", "element": "Space", "count": 14, "cap": 22, "sites": W.LEDGE, "scale": 3.5},
    {"species": "VeilLantern", "element": "Space", "count": 14, "cap": 20, "sites": W.BASKET, "scale": 3.5},
    {"species": "BeardLichen", "element": "Time", "count": 12, "cap": 18, "sites": W.WATER, "scale": 0.7},
    {"species": "StarMoss", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Diadem", "Time"), ("Diadem", "Charge"), ("Diadem", "Space"), ("Ammon", "Mass"), ("Glasscud", "Time"), ("Copepod", "Space"), ("Beetle", "Mass"))]
HIVES = []
