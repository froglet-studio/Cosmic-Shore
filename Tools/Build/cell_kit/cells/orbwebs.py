"""Six great orb webs in one rigging: twelve long lines carry them from hub to hub round the core.

Each web is spun as a real one is: radii, a wide free zone round the hub, one spiral thread, and an open sector with only a
signal line down it, which is the door. The dew sits on the spiral. Eight funnels lead down to a tangle spun over the core,
young webs hang in the corners of the rigging, and what was caught hangs wrapped under the lines.
"""
import math

import numpy as np

import detail as D
import world as W
from ground import neighbours
from lineup import CUBE, OCTA, Seat

KEY = "orbwebs"
SEED = 83
NAME = "Orb Webs"
DESCRIPTION = "Six great webs hang in one rigging. Skim a spiral from rim to hub, slip out through the open sector, and ride a line to the next web, or dive down a funnel to the tangle on the core."
ORIGIN = {
    "maker": "living spiders (Garrett, 2026-12-23): they spin the webs the way bees build comb",
    "today": "the Weaver swims but spins nothing; the bee hive (ECOSYSTEM 66) and the builder colonies do build in place",
    "needs": "a spider that spins: mass it has eaten laid back as a web, thread by thread",
}
RADII = 24
REACH = 330.0
TURNS = 11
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
    n = TURNS * 48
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
        if (k * 7 + i * 5) % 27 == 0:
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


def funnel(w, i, d, dom):
    """A funnel web: a trumpet of silk with its mouth at the rigging and its throat open at the core."""
    s = Seat(d * 452, W.unit(d + 0.16 * W.tangent_pair(d)[0]), i * 0.9)
    H = 330.0
    r = lambda z: 27 + 128 * (z / H) ** 2.3
    lean = lambda z: 38 * math.sin(math.pi * z / H * 0.8)
    n = 16
    w.part = "funnel"
    for k in range(n):
        a = k * math.tau / n
        w.rod([s.polar(r(z), a + 0.5 * z / H, z) + s.x * lean(z) for z in np.linspace(0, H * (0.93 + 0.07 * math.sin(k * 2.3)), 15)], 3.2, 2.6, 44,
              dom if k % 2 else W.BLUE, normal=lambda p: W.unit(p - s.o - s.z * ((p - s.o) @ s.z)))
    for g in range(7):
        z = H * ((g + 0.55) / 7.4) ** 0.8
        m = 16 if g < 4 else 24
        for k in range(m):
            if (k + g * 3) % 11 == 5:
                continue                                 # torn
            a = 0.5 * z / H + (k + 0.5) * math.tau / m
            c = s.polar(r(z) + 5, a, z) + s.x * lean(z)
            along = s.polar(1, a + math.pi / 2) - s.o
            w.plate(c, s.polar(1, a) - s.o, along, (3.4, 2.2, r(z) * math.tau / m * 0.78), W.BLUE if g % 2 else dom)
    top = s.polar(r(H) + 20, 1.0, H) + s.x * lean(H)
    w.sow(top, W.unit(top - s.o), W.CLIMB)


def tangle(w, rng):
    """The oldest silk: threads strung anyhow over the core from peg to peg, some low and some lifted, with knots where they meet."""
    pegs = D.scatter(rng, 175, 0.138, ok=lambda d: max(d @ c for c in CUBE) < 0.994)
    high = 428 + 58 * rng.random(len(pegs)) ** 2.2
    w.part = "tangle"
    for n, (i, j) in enumerate(neighbours(pegs, 3)):
        a, b = pegs[i] * high[i], pegs[j] * high[j]
        L = np.linalg.norm(b - a)
        along = (b - a) / L
        pts = []
        for t in np.linspace(8 / L, 1 - 8 / L, 7):
            p = a + along * L * t
            pts.append(W.unit(p) * max(425, np.linalg.norm(a) * (1 - t) + np.linalg.norm(b) * t - 7 * math.sin(math.pi * t)))
        w.rod(pts, 3, 2, 17, W.TEAMS[n // 3 % 3] if n % 3 == 0 else W.BLUE, normal=W.unit)
    w.part = "knot"
    for i, d in enumerate(pegs):
        if i % 3 == 0:
            w.add(d * high[i], W.frame(W.tangent_pair(d)[0], d), (6, 6, 6), W.BLUE)


def young_web(w, a, b, c, dom, k):
    """A small web in the corner where three lines pass: a triangle of frame, radii to a hub off its middle, one spiral."""
    hub = (a + b + c) / 3
    n = W.unit(np.cross(b - a, c - a))
    ring = []
    for p, q in ((a, b), (b, c), (c, a)):
        ring += [p + (q - p) * t for t in (0.0, 0.25, 0.5, 0.75)]
    w.part = "young radius"
    for p in ring:
        w.rod([hub + (p - hub) * t for t in (0.09, 0.99)], 2.4, 1.8, 19, W.BLUE, normal=n)
    w.part = "young spiral"
    m = len(ring)
    for g in range(1, 8):
        for i in range(m):
            if g > 2 and (i in (k % m, (k + 1) % m)):
                continue
            p, q = (hub + (ring[(i + e) % m] - hub) * (0.12 + 0.115 * (g + e / m * 0 + i / m)) + n * 3.4 for e in (0, 1))
            L = np.linalg.norm(q - p)
            if L > 7:
                w.plate((p + q) / 2, n, q - p, (3.2, 1.8, L * 0.80), dom)


def bundle(w, at, up, dom, g):
    """Something caught, wrapped and hung: a spindle of silk on a short thread."""
    w.part = "bundle"
    w.rod([at, at - up * 15], 2, 2, 14, W.BLUE)
    s = Seat(at - up * (18 + 1.6 * g), up)
    for j, r in enumerate((0.30, 0.55, 0.62, 0.42, 0.16)):
        z = (2 - j) * 0.62 * g
        for k in range(6):
            a = (k + 0.5 * (j % 2)) * math.tau / 6
            o = s.polar(1, a) - s.o
            w.plate(s.p(0, 0, z) + o * r * g, o, s.z * 1.0 + 0.5 * np.cross(s.z, o), (r * g * 0.86, 1.8, 0.56 * g), dom if (j + k) % 3 else W.BLUE)


def build(w):
    lines = []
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
            lines.append(line)
            mid = line[30]
            w.sow(mid + W.unit(mid) * 9, W.unit(mid), W.BED)
            w.sow(mid - W.unit(mid) * 9, -W.unit(mid), W.BASKET)
            w.sow(line[16] + W.unit(line[16]) * 9, W.unit(line[16]), W.BED)
            w.sow(line[44] - W.unit(line[44]) * 9, -W.unit(line[44]), W.BASKET)
            n += 1
    rng = np.random.default_rng(SEED)
    for i, d in enumerate(CUBE):
        funnel(w, i, d, W.TEAMS[i % 3])
    w.part = "bundle"
    for i, line in enumerate(lines):
        for j in (14, 45):
            bundle(w, line[j] - W.unit(line[j]) * 6, W.unit(line[j]), W.TEAMS[(i + j) % 3], 10 + 5 * rng.random())
    k = 0
    for i, line in enumerate(lines):
        for j in range(i + 1, len(lines)):
            for t in (12, 47):
                p = line[t]
                q = min(lines[j], key=lambda x: np.linalg.norm(x - p))
                gap = np.linalg.norm(q - p)
                if not 130 < gap < 330:
                    continue
                r = line[t + (12 if t < 30 else -12)]
                e = W.unit(p + q + r) * 14
                young_web(w, p - e, q - e, r - e, W.TEAMS[k % 3], k)
                k += 1
    tangle(w, rng)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 22, "radius": 1010, "distance": 0.90, "centreOrigin": True, "fov": 48},
    "face": {"pos": [900, 640, 330], "target": [800, 0, 0], "fov": 62},
    "door": {"pos": [560, 330, 640], "target": [60, 120, 800], "fov": 74},
    "tangle": {"pos": [330, 560, 400], "target": [-120, 330, -300], "fov": 82},
}
PARTS = {"nucleus": "Vampire", "membrane": "Guestsfordinner", "cytoplasm": ("Nonet", "streams"), "sky": "Backbymorning"}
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
