"""A pond at spawning time: six clutches of eggs among reeds, and the long strings a toad winds round the stems.

The eggs are plants (Frogspawn, Tools/Build/author_drawn_flora_assets.py), and the crystal is the life in each. The world
lays the reeds, the curled young beside every crystal, and three double strings of small eggs from reed to reed. Those that hatched early swim in schools
among the reeds. Last autumn's leaves lie on the bottom, with a caddis grub in its case here and there.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "frogspawn"
SEED = 23
NAME = "Frogspawn"
DESCRIPTION = "Spawning time in a pond with no surface. Weave through clutches of clear eggs with something curled in each, then follow a string of little ones round the reeds. One egg in every clutch has gone bad, and stings."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): an egg is a ball of shoots, each opening one flat star of jelly",
    "today": "the Frogspawn species grows the eggs at this cell's PlantScale; the young, reeds and strings are laid by the world",
    "needs": "an egg that hatches: a plant whose crystal, left alone long enough, becomes a small creature of its element",
}
CORNERS = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
EGG = 72.0


def young(w, at, axis, turn, size):
    """A tadpole curled round the crystal: a blunt head, and a tail that thins as it winds."""
    u, v = W.tangent_pair(axis)
    p = lambda a: at + (u * math.cos(a + turn) + v * math.sin(a + turn)) * 27 * size + axis * (6 * math.sin(a)) * size
    w.part = "young"
    w.rod([p(a) for a in np.linspace(0, 4.7, 22)], 17 * size, 13 * size, 10.5 * size, W.BLUE, normal=axis,
          taper=lambda t: (1.25 if 0.06 < t < 0.24 else 0.95) * (1.12 - 0.92 * t))


def reed(w, foot, d, lean, H, dom, head):
    """A round stem in jointed lengths, two long blades that fold over, and a mace at the top of some."""
    u, v = W.tangent_pair(d)
    side = u * math.cos(lean) + v * math.sin(lean)
    at = lambda t: foot + d * H * t + side * 70 * t * t
    w.part = "reed"
    w.rod([at(t) for t in np.linspace(0, 1, 30)], 11, 11, 24, lambda k, n: W.BLUE if k % 6 == 5 else dom, normal=side, taper=lambda t: 1.3 - 0.6 * t)
    w.part = "blade"
    for m in (-1, 1):
        o = W.unit(np.cross(d, side) * m + side * 0.5)
        L = H * (0.72 if m > 0 else 0.55)
        b = lambda s: at(0.10) + o * (9 + L * 0.42 * s * s) + d * L * (s - 0.42 * s ** 3)
        w.rod([b(s) for s in np.linspace(0, 1, 24)], 15, 2.6, 23, dom, normal=o, taper=lambda t: 1.15 - 0.95 * t ** 2)
    if head:
        w.part = "mace"
        for r in range(7):
            c = at(0.80 + 0.03 * r)
            w.ring(c, d, 15 if 0 < r < 6 else 11, 9.5, 5, 8, W.BLUE if r in (0, 6) else dom)
    return at


def leaf(w, d, go, size, lobes, dom):
    """A drowned leaf: a midrib, and on each side veins that carry two panes each, longest in the middle."""
    side = np.cross(d, go)
    sag = lambda x, y: d * (432 + size * 0.10 * (1 + math.sin(x * 2.4 + size)) + size * 0.10 * y * y)
    w.part = "leaf"
    w.rod([sag(s, 0) + go * size * s for s in np.linspace(-0.72, 0.62, 7)], 4.6, 3.4, size * 0.22, W.BLUE, normal=d, taper=lambda t: 1.3 - 0.8 * t)
    for k in range(lobes):
        s = -0.34 + 0.86 * k / (lobes - 1)
        reach = size * 0.50 * math.sin(math.pi * (0.16 + 0.76 * (k + 0.4) / lobes)) * (1.0 if k % 2 == 0 else 0.72)
        for m in (-1, 1):
            o = W.unit(side * m + go * 0.55)
            for q, (at, long) in enumerate(((0.34, 0.50), (0.82, 0.38))):
                c = sag(s, at) + go * size * s + o * reach * at
                w.plate(c, W.unit(d - o * 0.22 * at), o, (size * 0.80 / lobes * (1 - 0.3 * q), 2.4, reach * long), dom)


def caddis(w, d, go, size, dom):
    """A grub in the case it built: four rings of whatever lay about, and a head looking out."""
    w.part = "caddis"
    c = d * (434 + size * 0.34)
    for k in range(4):
        w.ring(c + go * size * (0.42 * k - 0.6), go, size * (0.20 + 0.035 * k), size * 0.34, 4, 6, W.BLUE if k % 2 else dom, face="out")
    w.add(c + go * size * 0.94, W.frame(go, d), (size * 0.2, size * 0.2, size * 0.3), W.BLUE)


def tadpole(w, at, go, up, size, dom, beat):
    """A swimmer: a round head of four plates and a tail with a fin that sweeps."""
    side = np.cross(up, go)
    w.part = "tadpole"
    for m in (-1, 1):
        w.plate(at + side * m * size * 0.13, W.unit(side * m + up * 0.35), go, (size * 0.30, 3.4, size * 0.42), dom)
    w.add(at + go * size * 0.22 + up * 1.0, W.frame(go, up), (size * 0.20, size * 0.24, size * 0.14), W.BLUE)
    tail = lambda s: at - go * size * (0.24 + 1.05 * s) + side * size * 0.26 * s * math.sin(beat + 3.6 * s)
    for k in range(5):
        a, b = tail(k / 5), tail((k + 1) / 5)
        w.plate((a + b) / 2, np.cross(b - a, up), b - a, (size * (0.24, 0.32, 0.30, 0.22, 0.12)[k], 2.6, size * 0.19), W.BLUE if k == 4 else dom)


def bottom(w, rng):
    room = D.Room(w)
    lie = D.wander(3, 2.0)
    for k, d in enumerate(D.scatter(rng, 260, 0.138, tries=12000)):
        size = 54 + 36 * rng.random()
        go = W.unit(lie(d) + np.cross(d, lie(d)) * rng.normal() * 0.7)
        if not room.free(d * 440, size * 0.42, 30):
            continue
        if k % 15 == 4:
            caddis(w, d, go, 34, W.TEAMS[k // 15 % 3])
        else:
            leaf(w, d, go, size, 4 + k % 2, W.TEAMS[k // 4 % 3] if k % 4 == 0 else W.BLUE)
    room.see()
    school = D.wander(16, 1.5)
    n = 0
    for _ in range(1500):
        d = W.unit(rng.normal(size=3))
        size = 30 + 34 * rng.random() ** 2
        p = d * rng.uniform(530, 1120)
        if n < 145 and room.free(p, size * 0.75 + 10):
            go = W.unit(school(W.unit(p + 200 * np.array([0, 1.0, 0]))) + d * 0.25 * math.sin(n))
            tadpole(w, p, go, W.unit(d - go * float(d @ go)), size, W.TEAMS[int(3 * (0.5 + 0.499 * school(d)[0]))], n * 1.1)
            room.see()
            n += 1


def build(w):
    for i, d in enumerate(CORNERS):
        c = d * 800
        u, v = W.tangent_pair(d)
        for k, q in enumerate(W.fibonacci(9)):
            q = W.unit(q @ np.array([u, v, d]))
            at = c + q * 196
            kind = W.CLIMB if k == 4 else W.WATER if k % 2 else W.BASKET
            w.sow(at, d, kind)
            young(w, at, W.unit(q + u * math.cos(k * 2.4) + v * math.sin(k * 2.4)), k * 1.7, 0.62 if k == 4 else 1.0 if k % 2 else 0.86)
    reeds = []
    for i, d in enumerate(W.fibonacci(21)):
        if max(abs(d)) > 0.93:
            continue
        lean = i * W.GOLDEN
        at = reed(w, d * 420, d, lean, 430 + 150 * ((i * 0.618) % 1), W.TEAMS[i % 3], i % 2 == 0)
        reeds.append((d, at))
        w.sow(at(1.0) + d * 14, d, W.LEDGE)
        u, v = W.tangent_pair(d)
        w.sow(d * 420 + u * 46, d, W.BED)
    # the strings: each winds up one reed, crosses to the next and winds down it
    for s in range(3):
        mine = reeds[s::3][:5]
        pts = []
        for k, (d, at) in enumerate(mine):
            u, v = W.tangent_pair(d)
            for t in np.linspace(0, 1, 26):
                h = 0.22 + 0.55 * (t if k % 2 == 0 else 1 - t)
                a = t * math.tau * 1.25
                pts.append(at(h) + (u * math.cos(a) + v * math.sin(a)) * 40)
        line = [np.array(pts[0])]
        for p in pts[1:]:                           # the crossings bow outward, clear of the core
            a = line[-1]
            gap = np.linalg.norm(p - a)
            for q in range(1, int(gap / 30)):
                f = q / int(gap / 30)
                m = W.unit(W.unit(a) * (1 - f) + W.unit(p) * f) * (np.linalg.norm(a) * (1 - f) + np.linalg.norm(p) * f + 60 * math.sin(math.pi * f))
                line.append(m)
            line.append(p)
        w.part = "string"
        p = W.resample(np.array(line), 19)
        for k in range(1, len(p) - 1):
            go = W.unit(p[k + 1] - p[k - 1])
            u, v = W.tangent_pair(go)
            o = u * math.cos(k * 0.3) + v * math.sin(k * 0.3)
            for m in (-1, 1):                       # two rows of eggs twisted together, each a bead and its jelly
                c = p[k] + o * m * 9
                w.add(c, W.frame(go, o), (9, 9, 9) if k % 2 else (5, 5, 14), W.TEAMS[(s + k // 60) % 3] if k % 2 else W.BLUE)
    bottom(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 20, "radius": 1010, "distance": 0.78, "centreOrigin": True, "fov": 48},
    "clutch": {"pos": [1130, 330, 400], "target": [800, 0, 0], "fov": 66},
    "egg": {"pos": [930, 190, 250], "target": [820, 40, 30], "fov": 80},
    "reeds": {"pos": [560, 520, 560], "target": [420, 330, 80], "fov": 84},
}
PARTS = {"nucleus": "Itsaysitonthemenu", "membrane": "Nearlyhadit", "cytoplasm": ("Pond", "beads"), "sky": "Rushes"}
FLORA = [
    {"species": "Frogspawn", "element": "Time", "count": 24, "cap": 24, "sites": W.WATER, "scale": 6.4},
    {"species": "Frogspawn", "element": "Space", "count": 24, "cap": 24, "sites": W.BASKET, "scale": 4.2},
    {"species": "Frogspawn", "element": "Charge", "count": 6, "cap": 6, "sites": W.CLIMB, "scale": 3.4},
    {"species": "Rosette", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "Saxifrage", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.6},
    {"species": "Frond", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Charge"), ("Heron", "Space"), ("Wisp", "Time"), ("Tadpole", "Mass"), ("Tadpole", "Space"))]
HIVES = []
