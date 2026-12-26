"""A sea mat: one small animal in one small box, and everybody who came of it, spread over the core like paving.

Each lives behind its own front door and puts out a crown of feelers to eat with. They are all one family, joined through the party walls. Here and
there one has been brought up to be nothing but a beak, and is fed by the neighbours, and sees to anybody who treads on the roof.
"""
import math

import numpy as np
from scipy.spatial import SphericalVoronoi

import land
import room
import setting
import world as W

KEY = "seamat"
SEED = 1249
NAME = "It Started with One"
DESCRIPTION = "Some seaweed has a crust on it like lace. This is the lace. Everybody in it has a box of their own, with a door, and puts a crown of feelers out to eat and whips it in again if you so much as look at them. The first one is at the top, with the door shut. It does not get out much now. The new boxes are still going up round the edge, where nobody has moved in and you can see right down to the core. Mind the beaks. They are family too."
ORIGIN = {
    "maker": "a colony that builds outward from its founder, one room at a time",
    "today": "a colony buds a neighbour when it has eaten enough (FAUNA REPRODUCTION)",
    "needs": "division of work inside a colony: members that never feed, are fed by their neighbours, and strike at whoever lands on them",
}
CROWN, BEAK, BOX = W.TEAMS
FIRST = W.unit([-0.35, 0.86, 0.36])                                          # where the first one settled
FRONT = W.unit([0.62, 0.30, 0.72])
LOW, TOP = 452, 610
EDGE = math.radians(112)                                                     # how far round they have got


def rooms():
    P = W.fibonacci(40)
    P = np.array([W.unit(p + 0.10 * np.array([math.sin(7 * i), math.cos(5 * i), math.sin(3 * i + 1)])) for i, p in enumerate(P)])
    x, y = W.tangent_pair(FIRST)
    P = P @ np.array([x, FIRST, y])
    v = SphericalVoronoi(P, 1.0)
    v.sort_vertices_of_regions()
    out = []
    for p, region in zip(P, v.regions):
        out.append((p, v.vertices[region], math.acos(max(-1, min(1, p @ FIRST)))))
    return sorted(out, key=lambda q: q[2])


def outline(c, corners, shrink, n=26):
    """The room's edge, drawn in from its neighbours and with the corners taken off."""
    V = [W.unit(c + (q - c) * shrink) for q in corners]
    L = []
    for i in range(len(V)):
        a, b = V[i], V[(i + 1) % len(V)]
        L += [W.unit(a + (b - a) * t) for t in (0.16, 0.5, 0.84)]
    L = W.resample(np.array(L + [L[0]]), sum(np.linalg.norm(np.array(L + [L[0]])[1:] - np.array(L + [L[0]])[:-1], axis=1)) / n)
    return [W.unit(q) for q in L]


def walls(w, c, corners, high):
    """Party walls in courses, a pale course for each season."""
    ring = outline(c, corners, 0.87)
    for k, r in enumerate(np.arange(LOW + 22, LOW + 22 + high, 41.0)):
        for i in range(len(ring) - 1):
            a, b = ring[i] * r, ring[i + 1] * r
            m, g = (a + b) / 2, W.unit(b - a)
            w.part = "wall"
            w.plate(m, W.unit(np.cross(W.unit(m), g)), g, (36, 5, np.linalg.norm(b - a) * 0.90), W.BLUE if k == 3 else BOX)
    return ring


def front(w, c, ring, sill):
    """Ribs from the walls to the sill of the door: the roof is a basket."""
    x, y = W.tangent_pair(c)
    for i in range(0, len(ring) - 1, 3):
        a = ring[i] * (TOP + 14)
        o = W.unit(a - c * (a @ c))
        b = c * (TOP + 62) + o * (sill + 20)
        m = (a + b) / 2 + c * 18
        w.part = "roof"
        w.rod([a, m, b], 22, 16, 44, BOX, normal=c, taper=lambda t: 1.15 - 0.45 * t)
    w.part = "sill"
    w.ring(c * (TOP + 66), c, sill, 24, 22, max(8, int(math.tau * sill / 34)), W.BLUE, face="axis")


def crown(w, c, sill, tall, k):
    """The one who lives there, out to dinner: a stalk, and a bell of feelers with a fringe of beating hairs."""
    x, y = W.tangent_pair(c)
    lean = W.unit(c + 0.16 * (x * math.sin(2.4 * k) + y * math.cos(2.4 * k)))
    base = c * (TOP + 40)
    for i, h in enumerate(np.arange(0, 150, 37.0)):
        w.part = "stalk"
        w.ring(base + lean * h, lean, sill * 0.46 + 5 * i, 32, 11, 8, CROWN if i % 2 else W.BLUE, face="out")
    n = 12
    top = base + lean * 146
    w.part = "lip"
    w.ring(top + lean * 2, lean, sill * 0.60, 15, 13, 9, W.BLUE, face="axis")
    for j in range(n):
        f = math.tau * j / n + k
        o = x * math.cos(f) + y * math.sin(f)
        P = [top + lean * tall * t + o * (sill * 0.86 + 0.80 * tall * t ** 1.9) for t in np.linspace(0, 1, 12)]
        P = [p for p in P if np.linalg.norm(p) < 1150]
        w.part = "feeler"
        w.rod(np.array(P), 21, 17, 42, CROWN, normal=lambda p, o=o: o, taper=lambda t: 1.2 - 0.55 * t)
        for i in range(5, len(P) - 1, 2):
            g = W.unit(P[i + 1] - P[i])
            s = W.unit(np.cross(g, o))
            for m in (-1, 1):
                w.part = "hair"
                w.plate(P[i] + s * m * 25, o, W.unit(s * m + g * 0.5), (7, 7, 27), W.BLUE if i == 5 else CROWN)


def door(w, c, sill, ajar):
    """A lid, on its hinge."""
    x, y = W.tangent_pair(c)
    n = W.unit(c * math.cos(ajar) - x * math.sin(ajar))
    g = W.unit(np.cross(y, n))
    m = c * (TOP + 80) - x * sill * 0.9 + g * sill * 0.9
    for i in range(-2, 3):
        h = math.sqrt(max(0.05, 1 - (i / 2.7) ** 2)) * sill * 0.92
        w.part = "door"
        w.plate(m + y * i * sill * 0.37, n, g, (sill * 0.33, 15, 2 * h), W.BLUE if i == 0 else BOX)


def beak(w, c, k):
    """One of the family that is all jaw: a skull like a bird's on a short neck, and the lower half open."""
    x, y = W.tangent_pair(c)
    f = 2.4 * k
    a = W.unit(x * math.cos(f) + y * math.sin(f) + c * 0.55)                 # where it is looking
    s = W.unit(np.cross(a, c))
    u = np.cross(s, a)
    neck = c * (TOP + 40)
    for i in range(4):
        w.part = "neck"
        w.ring(neck + c * 40 * i, c, 48 - 4 * i, 33, 14, 9, BEAK if i % 2 else W.BLUE, face="out")
    h = neck + c * 218
    for d in W.fibonacci(90):
        if d @ W.unit(a - u * 0.35) > 0.66:
            continue
        w.part = "skull"
        e = W.unit(a * (d @ a) / 1.2 + s * (d @ s) + u * (d @ u))
        w.plate(h + a * (d @ a) * 104 + s * (d @ s) * 84 + u * (d @ u) * 88, e, W.tangent_pair(e)[0], (31, 24, 31), BEAK)
    for m, (up, drop) in enumerate(((1, 0.55), (-1, 0.75))):                 # the hook above, the trap below, wide open
        P = [h + a * (70 + 185 * t) + u * up * ((42 + 48 * math.sin(math.pi * t * 0.7)) if up > 0 else (40 + 118 * t)) - u * (95 * t ** 3 if up > 0 else 0) for t in np.linspace(0, 1, 9)]
        for z in (-1, 0, 1):
            w.part = "bill" if up > 0 else "trap"
            w.rod([p + s * z * 40 * (1 - i / 11) for i, p in enumerate(P)], 30, 22, 34, W.BLUE if z == 0 else BEAK, normal=u, taper=lambda t: 1.2 - 0.75 * t)
    for m in (-1, 1):
        w.part = "eye"
        w.ring(h + s * m * 90 + a * 22 + u * 24, s, 20, 12, 12, 6, W.BLUE, face="axis")


def brood(w, c, corners):
    """A round nursery on the doorstep, with one egg in it."""
    q = W.unit(corners[0] * 0.45 + c * 0.55) * (TOP + 70)
    for d in W.fibonacci(34):
        if d @ FRONT > 0.7:
            continue
        w.part = "nursery"
        w.plate(q + d * 48, d, W.tangent_pair(d)[0], (24, 11, 24), W.BLUE if abs(d @ c) < 0.2 else BOX)


def build(w):
    k = 0
    for i, (c, corners, far) in enumerate(rooms()):
        if far > EDGE + 0.42:
            continue
        if far > EDGE:                                                       # still going up
            walls(w, c, corners, 40 if far > EDGE + 0.20 else 82)
            continue
        ring = walls(w, c, corners, 150)
        sill = 62
        if i == 0:
            front(w, c, ring, 74)
            door(w, c, 74, 0.0)
        elif i % 6 == 3:
            front(w, c, ring, 60)
            beak(w, c, i)
        else:
            front(w, c, ring, sill)
            shut = far < 0.75 and i % 2 or c @ FRONT > 0.86
            door(w, c, sill, 0.35 if shut else 1.75)
            if shut:
                brood(w, c, corners)
            else:
                crown(w, c, sill, (290, 240, 200)[k % 3], i)
            k += 1
    e = setting.Empty(w, FRONT, 330)                                         # dinner: single green cells with a pair of oars, and some with a skirt
    for q, p in enumerate(e.places(34, 80, 190)):
        n = W.unit(np.array([math.sin(3 * q), math.cos(2 * q), math.sin(5 * q + 1)]))
        x, y = W.tangent_pair(n)
        s = 26 + 12 * ((q * 0.618) % 1)
        w.part = "dinner"
        dom = CROWN if q % 3 else BEAK
        w.ring(p, n, s, s * 1.25, 9, 7, dom, face="out")
        w.plate(p - n * s * 0.9, n, x, (s * 1.1, 9, s * 1.1), dom)
        for m in (-1, 1):
            w.rod([p + n * s * 0.8 + x * m * 8, p + n * s * 1.8 + x * m * s * 0.8, p + n * s * 2.1 + x * m * s * 2.0], 7, 7, 26, W.BLUE, normal=y)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 940), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "wall", "sill", "skull", "bill", "trap", "roof", "stalk", "feeler", "door", "neck")
    room.open_starts(w)


def eye(p, q, fov=92, up=FIRST):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_s = W.unit(np.cross(FIRST, FRONT))
SHOTS = {
    "whole": eye(FRONT * 1150, FRONT * 0, 112),
    "edge": eye(-FIRST * 960 + FRONT * 560, FIRST * 120, 104, FRONT),
    "street": eye(FRONT * 830 + _s * 260 + FIRST * 160, _s * 700 + FIRST * 330, 104, FRONT),
    "first": eye(FIRST * 1110 + FRONT * 240, FIRST * 420, 104, FRONT),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Lace", "cytoplasm": ("Jelly", "layers"), "sky": "Shallows"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Halimeda", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Peacock", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SeaDragon", "Mass"), ("Scallop", "Space"), ("SeaSpider", "Time"), ("Angelfish", "Charge"))]
HIVES = []
