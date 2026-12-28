"""Six great rings ploughed in sand by a very small fish: ridges like sun rays, a second ring inside, a raked heart.

Real pufferfish draw these to please a mate and set a shell on every ridge. Each ring faces out from the core, and the
fish's last furrow runs from the edge of one ring to the next, a lane that takes a pilot round all six.
"""
import math

import numpy as np

import world as W

KEY = "puffercircles"
SEED = 83
NAME = "Puffer Circles"
DESCRIPTION = "A small fish ploughed these six great rings to please a mate. Skim the ridges like a record groove, spiral in to the raked heart, then follow its furrow to the next ring."
PARTS = {"nucleus": "Nearlythere", "membrane": "Sandcastles", "cytoplasm": ("Midnight", "streams"), "sky": "Nightfishers"}
ORIGIN = {
    "maker": "one small living fish that ploughed each ring with its fins and set a shell on every ridge",
    "today": "builder colonies and bees lay mass in a plan (BUILDERS_AND_THIEVES 2, ECOSYSTEM 66); neither draws a pattern in the open",
    "needs": "a builder whose plan is a figure: it lays mass prism by prism to a drawn table, the way a figure plant grows one",
}
CORNERS = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
AT = 790.0
EDGE = 392.0
ORDER = (0, 1, 2, 3, 4, 5)


class Ring:
    def __init__(self, i):
        d = CORNERS[i]
        u, v = W.tangent_pair(d)
        a = i * 0.3
        self.d, self.o = d, d * AT
        self.x, self.y = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)

    def out(self, a):
        return self.x * math.cos(a) + self.y * math.sin(a)

    def at(self, r, a, h=0.0):
        return self.o + self.out(a) * r + self.d * (h - r * r / 1700)      # the bed is a shallow dome over the core


def ridge(w, s, a, r0, r1, high, wide, dom, crest):
    """One ray: a little roof of two slopes that swells and sinks, with shells along its crest."""
    n = int(round((r1 - r0) / 18))
    o = s.out(a)
    side = np.cross(s.d, o)
    for j in range(n):
        t = (j + 0.5) / n
        r = r0 + t * (r1 - r0)
        h = high * math.sin(math.pi * (0.13 + 0.76 * t))
        half = wide * (0.55 + 0.45 * r / r1) * 0.5
        slope = math.hypot(h, half)
        for m in (-1, 1):
            face = W.unit(s.d * half + side * m * h)
            w.plate(s.at(r, a, h * 0.5) + side * m * (half * 0.5 + 1.8), face, o, (slope * 0.86, 3.4, 15.4), dom)
        if j in crest:
            w.add(s.at(r, a, h + 9), W.frame(o, s.d), (9, 9, 15), W.BLUE)


def ring(w, i):
    s = Ring(i)
    dom, two, three = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3], W.TEAMS[(i + 2) % 3]
    K = 28
    w.part = "ray"
    for k in range(K):
        a = k * math.tau / K
        ridge(w, s, a, 218, 372, 62, 40, dom, (3, 5) if k % 2 else (4,))
        ridge(w, s, a + math.pi / K, 128, 212, 40, 22, two, (2,))
        w.part = "furrow"                                          # fine sand thrown up between the rays
        for r in (300, 330, 358):
            w.plate(s.at(r, a + math.pi / K, 1), s.d, s.out(a + math.pi / K), (7, 3, 20), three)
        w.part = "ray"
    w.part = "heart"                                               # the raked middle: waves that meet in a spiral
    a, r = 0.0, 14.0
    k = 0
    while r < 118:
        lift = 9 + 8 * math.sin(a * 5 + r * 0.05)
        q = s.at(r + 2 * math.sin(a * 5), a, lift)
        p = s.at(r + 13 * 0.02 + 2 * math.sin((a + 0.02) * 5), a + 0.02, 9 + 8 * math.sin((a + 0.02) * 5 + r * 0.05))
        w.plate(q, s.d, p - q, (7.5, 5, 12.5), three if math.sin(a * 5 + r * 0.05) < 0.55 else W.BLUE)
        a += 15.0 / r
        r = 14 + 14.5 * a / math.tau
        k += 1
    w.part = "rim"
    n = 96
    for k in range(n):
        a = k * math.tau / n
        w.plate(s.at(EDGE, a, 6), s.out(a), np.cross(s.d, s.out(a)), (10 + 7 * (k % 4 == 0), 6, EDGE * math.tau / n * 0.84), W.BLUE if k % 4 else dom)
    for k in range(6):
        a = (k + 0.5) * math.tau / 6
        w.sow(s.at(EDGE + 14, a, 8), W.unit(s.d + s.out(a) * 0.5), W.LEDGE)
        w.sow(s.at(120, a, 6), s.d, W.BED)
        w.sow(s.at(250, a, -16), -s.d, W.WATER)
    w.sow(s.at(0, 0, 6), s.d, W.CLIMB)


def furrow(w, i, j, k0):
    """The groove the fish left as it swam off to begin the next ring: two banks of thrown sand, open between."""
    a, b = Ring(i), Ring(j)
    w.part = "groove"
    toward = lambda s, d: W.unit(d - s.d * float(d @ s.d))
    p0, p3 = a.o + toward(a, b.d) * (EDGE + 30), b.o + toward(b, a.d) * (EDGE + 30)
    side = W.unit(np.cross(a.d, b.d))
    mid = W.unit(a.d + b.d) * 640
    for k in range(17):
        t = (k + 0.5) / 17
        c = p0 * (1 - t) ** 2 + 2 * mid * t * (1 - t) + p3 * t * t
        go = W.unit(2 * (1 - t) * (mid - p0) + 2 * t * (p3 - mid))
        up = W.unit(c - go * float(c @ go))
        for m in (-1, 1):
            q = c + side * m * (54 + 7 * math.sin(k * 1.7 + m))
            w.plate(q, W.unit(up - side * m * 0.8), go, (17, 4, 17 + 4 * (k % 3)), W.TEAMS[(k // 3 + k0) % 3])
            w.plate(q + side * m * 19 - up * 7, W.unit(up + side * m * 0.8), go, (15, 4, 15), W.BLUE)


def build(w):
    for i in range(6):
        ring(w, i)
    tour = (0, 1, 2, 3, 4, 5)
    for k in range(6):
        i, j = tour[k], tour[(k + 1) % 6]
        furrow(w, i, j, k)


def near(i, out, side, up, look=(0, 0, 0), fov=64):
    s = Ring(i)
    f = lambda q: (s.o + s.x * q[0] + s.y * q[1] + s.d * q[2]).tolist()
    return {"pos": f((side, up, out)), "target": f(look), "fov": fov}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 1010, "distance": 0.94, "centreOrigin": True, "fov": 48},
    "ring": near(2, 350, 330, 230, (20, 0, 0), 66),
    "skim": near(1, 120, 470, 120, (60, -20, 10), 74),
    "heart": near(0, 190, 120, 130, (0, 0, 0), 72),
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.1},
    {"species": "Anemone", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Reed", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
    {"species": "StarMoss", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Rosette", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "BeardLichen", "element": "Time", "count": 10, "cap": 16, "sites": W.WATER, "scale": 0.9},
    {"species": "Thistledown", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ray", "Time"), ("Clawfish", "Time"), ("Brittlestar", "Mass"), ("Copepod", "Space"), ("Salp", "Time"), ("Tadpole", "Charge"))]
HIVES = []
