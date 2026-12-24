"""Six great moths that came to the light of the core and died there with their wings spread.

They stand on the octahedron's corners, each turned a little further round than the last, as moths circle a lamp. Each
has two fore wings and two tailed hind wings of panes that run out along the veins, an open eyespot in every wing to fly
through, a furred body and two feathered antennae. The sting at the end of the body still stings.
The core is barked like the tree they hatched on, and the cocoons they left are still fixed to it, each open at the top.
"""
import math

import numpy as np

import detail as D
import world as W
from lineup import OCTA, Seat

KEY = "moths"
SEED = 97
NAME = "Moth Court"
DESCRIPTION = "Six great moths came to the light of the core and never left. Skim their wings and fly through the eyes painted on them."
ORIGIN = {
    "maker": "six giant moths, drawn to the core as to a lamp and jousted there for their crystals, their wings left open",
    "today": "a living Luna Moth circles outside, and a giant whose crystals are all taken is laid down whole where it is, stings live (ECOSYSTEM 26.11)",
    "needs": "a Luna Moth that comes in to the core as to a lamp; today she circles outside the membrane, and a hunted one falls there",
}
STAND = 760.0


def bez(a, b, c, t):
    a, b, c = (np.asarray(p, float) for p in (a, b, c))
    return a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t


# a wing is ruled between two edges that leave the body together: (root, bend, end) of each, in the moth's own plane
# (across, forward), and how far each vein runs past or short of the straight margin
FORE = dict(lead=((20, 74), (205, 372), (486, 392)), hind=((26, 24), (190, 58), (372, -4)), veins=18, rows=19,
            margin=lambda u: 1 - 0.13 * math.sin(math.pi * u) ** 1.4 + 0.022 * math.cos(u * math.tau * 5),
            eye=(0.53, 0.63), hole=50.0)
HIND = dict(lead=((24, 8), (190, 18), (356, -62)), hind=((14, -34), (58, -156), (84, -292)), veins=16, rows=15,
            margin=lambda u: 1 + 0.10 * math.sin(math.pi * u) + 0.80 * math.exp(-((u - 0.80) / 0.105) ** 2) + 0.02 * math.cos(u * math.tau * 5),
            eye=(0.42, 0.64), hole=40.0)


def wing(w, s, m, form, own, other, rise):
    """One wing: panes along each vein, longer toward the margin, parted at the eyespot."""
    def flat(u, v):
        v = v * form["margin"](u)
        p = bez(*form["lead"], v) * (1 - u) + bez(*form["hind"], v) * u if v <= 1 else \
            bez(*form["lead"], 1) * (1 - u) + bez(*form["hind"], 1) * u + (v - 1) * (np.array([150.0, -300.0]))
        return p

    def at(u, v):
        x, y = flat(u, v)
        r = math.hypot(x, y)
        # the wing is a shallow bowl that opens away from the core, with a soft fold along every vein
        return s.p(m * x, y, rise + 0.17 * r + 0.00026 * r * r + 5 * math.cos(u * math.tau * form["veins"] / 2) * min(1, v * 2))
    eye = flat(*form["eye"])
    n, rows, hole = form["veins"], form["rows"], form["hole"]
    # the eye: an open hole with a pale iris and a coloured lid round it, whole rings a pilot can aim for
    w.part = "eye"
    c, e = at(*form["eye"]), 0.01
    face = W.unit(np.cross(at(form["eye"][0] + e, form["eye"][1]) - c, at(form["eye"][0], form["eye"][1] + e) - c))
    w.ring(c, face, hole + 6, 3, 12, round(hole * 0.42), W.BLUE, fill=0.88, face="axis")
    w.ring(c, face, hole + 22, 15, 3, round(hole * 0.50), other, fill=0.88, face="axis")
    w.part = "wing"
    for i in range(n):
        u = (i + 0.5) / n
        for j in range(rows):
            v0, v1 = 0.05 + 0.95 * (j / rows) ** 0.94, 0.05 + 0.95 * ((j + 1) / rows) ** 0.94
            v = (v0 + v1) / 2
            d = math.dist(flat(u, v), eye)
            if d < hole + 34:
                continue
            a, b = at(u, v1) - at(u, v0), at(u + 0.5 / n, v) - at(u - 0.5 / n, v)
            normal = np.cross(a, b)
            la = np.linalg.norm(a)
            lb = np.linalg.norm(normal) / max(la, 1e-6)          # the width square to the vein, not the slanted one
            if la < 4 or lb < 4:
                continue
            band = 0.70 < v < 0.79 or 0.17 < v < 0.24
            dom = other if d < hole + 58 else W.BLUE if j == rows - 1 else other if band else own
            w.plate(at(u, v), normal, a, (lb * 0.86, 2.2, la * 0.88), dom)
    # the leading edge, a stout rod that a wing hangs from
    w.part = "edge"
    lead = [at(0, v) - W.unit(at(0.06, v) - at(0, v)) * 7 for v in np.linspace(0.02, 1.0, 40)]
    w.rod(lead, 11, 9, 22, own, normal=s.z, taper=lambda t: 1.3 - 0.75 * t, fill=0.9)
    return at


def moth(w, i):
    d = OCTA[i]
    s = Seat(d * STAND, d, i * 0.9 + 0.35)
    own, other = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
    # the body first: it is the part every wing leaves from
    w.part = "body"
    for k in range(9):                                       # the belly: rings that shrink toward the sting
        t = k / 8
        r = 23 * (1 - 0.62 * t ** 1.5)
        w.ring(s.p(0, -30 - 19.5 * k, 0), s.y, r, 9.5, 7, 10, own if k % 2 else W.BLUE, fill=0.84)
    for k in range(4):                                       # the thorax, a ruff of fur standing out of it
        r = (22, 28, 28, 21)[k]
        w.ring(s.p(0, -8 + 19 * k, 0), s.y, r, 11, 8, 12, W.BLUE, fill=0.84)
    for k in range(24):
        a = k * math.tau / 24
        o = s.x * math.cos(a) + s.z * math.sin(a)
        if abs(math.sin(a)) < 0.34:
            continue
        w.rod([s.p(0, 20, 0) + o * 36, s.p(0, 8, 0) + o * 66], 6, 3.5, 15, own, normal=s.y, taper=lambda t: 1.2 - 0.6 * t)
    w.ring(s.p(0, 74, 0), s.y, 14, 10, 7, 9, own, fill=0.84)
    for m in (-1, 1):
        w.plate(s.p(m * 21, 82, 4), s.x * m, s.y, (13, 9, 13), W.BLUE, W.PLAIN)
    w.part = "sting"
    w.rod([s.p(0, -200, 0), s.p(0, -262, -6)], 8, 8, 20, own, W.DANGER, normal=s.z, taper=lambda t: 1.2 - 0.8 * t)
    ends = []
    for m in (-1, 1):
        ends.append((wing(w, s, m, FORE, own, other, 6), m))
        wing(w, s, m, HIND, own, other, -5)
        w.part = "antenna"                                   # a feather: a curved stalk with a barb each side of it
        stalk = [s.p(m * (12 + 118 * t ** 1.25), 96 + 150 * t - 34 * t * t, 10 + 74 * t) for t in np.linspace(0, 1, 18)]
        w.rod(stalk, 5.5, 5.5, 13, W.BLUE, normal=s.z, taper=lambda t: 1.3 - 0.7 * t)
        for k in range(1, 17):
            a = W.unit(stalk[k + 1] - stalk[k - 1])
            q = W.unit(np.cross(a, s.z))
            L = 40 * math.sin(math.pi * (k / 17) ** 0.8) + 5
            for g in (-1, 1):
                b = W.unit(q * g + a * 0.55)
                w.rod([stalk[k] + b * 6, stalk[k] + b * (6 + L)], 3.6, 2.4, 22, own, normal=s.z)
    # ground: plants stand on the wings' outer faces, hang from their inner ones, and climb the back
    for at, m in ends:
        for u, v in ((0.22, 0.42), (0.80, 0.44), (0.18, 0.88), (0.86, 0.84)):
            p = at(u, v)
            w.sow(p + d * 7, d, W.BED)
            w.sow(p - d * 7, -d, W.WATER)
    w.sow(s.p(0, 20, 46), d, W.CLIMB)
    for k in (2, 5):
        w.sow(s.p(0, -30 - 19.5 * k, 36), d, W.LEDGE)
        w.sow(s.p(0, -30 - 19.5 * k, -36), -d, W.WATER)


def cocoon(w, d, lean, size, dom):
    """A woven husk: rings of slats that lean one way then the other, narrow at both ends, the top one torn into points."""
    z = W.unit(d + lean * 0.55)
    u, v = W.tangent_pair(z)
    foot = d * 432
    w.part = "cocoon"
    for j in range(7):
        t = (j + 0.5) / 7
        r = size * 0.36 * math.sin(math.pi * (0.12 + 0.72 * t)) ** 0.8
        n = 9
        for k in range(n):
            a = (k + 0.5 * (j % 2)) * math.tau / n
            o = u * math.cos(a) + v * math.sin(a)
            swing = np.cross(z, o) * (0.5 if j % 2 else -0.5)
            if j == 6:
                w.plate(foot + z * size * (0.96 + 0.05 * (k % 2)) + o * r * 1.25, W.unit(o - z * 0.5), W.unit(z + o * 0.6), (r * 0.34, 2.4, size * 0.20), W.BLUE)
            else:
                w.plate(foot + z * size * t + o * r, o, W.unit(z + swing), (r * math.tau / n * 0.50, 2.8, size * 0.150), W.BLUE if j in (0, 3) else dom)


def bark(w, rng):
    """Long plates that run up the trunk, staggered, with the cracks between them; and the cocoons."""
    grain = D.wander(41, 1.0, lean=W.unit(np.array([0.3, 1.0, 0.2])))
    for i, line in enumerate(D.streams(grain, 0.100, step=0.036, longest=74, shortest=6, seed=9)):
        k = int(rng.integers(0, 3))
        while k + 2 < len(line):
            m = min(int(rng.integers(4, 11)), len(line) - 1 - k)
            wide = 25 + 12 * rng.random()
            dom = W.TEAMS[i % 3] if (i + k) % 7 == 0 else W.BLUE
            w.part = "bark"
            for s in (-1, 1):                               # the two faces of a ridge, bent to the trunk
                face = [q * 439 + s * wide * 0.27 * W.unit(np.cross(q, line[k + m] - line[k])) for q in line[k:k + m + (s > 0)]]
                if len(face) > 1:
                    w.rod(face, wide * 0.50, 4, 40, dom, normal=lambda q, s=s, t=line[k + m] - line[k]: W.unit(W.unit(q) + s * 0.42 * W.unit(np.cross(q, t))), fill=0.96)
            k += m + 1
    room = D.Room(w)
    n = 0
    for d in D.scatter(rng, 60, 0.36):
        if n < 17 and room.free(d * 510, 48, 60):
            cocoon(w, d, grain(d), 104 + 34 * rng.random(), W.TEAMS[n % 3])
            n += 1


def build(w):
    for i in range(6):
        moth(w, i)
    bark(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 22, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 48},
    "front": {"pos": [1650, 120, 260], "target": [800, 0, 0], "fov": 52},
    "bark": {"pos": [360, 330, 340], "target": [-40, 400, -60], "fov": 84},
    "wing": {"pos": [1080, -330, 420], "target": [820, 60, -60], "fov": 74},
    "eye": {"pos": [1020, 420, 420], "target": [900, 180, 60], "fov": 78},
}
PARTS = {"nucleus": "Windings", "membrane": "Veins", "cytoplasm": ("Ash", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Rosette", "element": "Time", "count": 10, "cap": 16, "sites": W.BED, "scale": 1.3},
    {"species": "MossCampion", "element": "Mass", "count": 10, "cap": 16, "sites": W.BED, "scale": 1.6},
    {"species": "Thistledown", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.6},
    {"species": "VeilLantern", "element": "Space", "count": 14, "cap": 20, "sites": W.WATER, "scale": 4.0},
    {"species": "BeardLichen", "element": "Time", "count": 12, "cap": 18, "sites": W.WATER, "scale": 0.7},
    {"species": "Frond", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("Silkmoth", "Space"), ("Wisp", "Space"), ("Weaver", "Charge"), ("Dragonfly", "Time"), ("Heron", "Mass"))]
COLONIES = [{"colony": "luna_moth", "head": (-0.95, 0.25, 0.1), "axis": (0.25, 0.95, 0.15)}]
HIVES = []
