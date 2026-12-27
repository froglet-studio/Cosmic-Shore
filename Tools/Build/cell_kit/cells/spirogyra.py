"""Two threads of pond weed lie side by side right round the core. Each is a glass tube in rooms, and a toothed ribbon winds round the inside of
every room. One lap tells a story in order: two threads that ignore each other, bumps that reach out, bridges that meet, one room's ribbon
balled up and squeezing across, and a banded egg beside an empty room. Desmids, each two halves in mirror image, hang about outside.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "spirogyra"
SEED = 1889
NAME = "Spirogyra"
DESCRIPTION = "Two glass threads run side by side round the core, a toothed ribbon winding through every room. Fly one lap down the middle of a tube and watch the threads reach for each other, join, and leave a row of banded eggs."
PARTS = {"nucleus": "Maypole", "membrane": "Stringsattached", "cytoplasm": ("Plankton", "twine"), "sky": "Cygnets"}
ORIGIN = {
    "maker": "the weed itself, which is alive and grows by dividing its rooms",
    "today": "the world lays both threads whole, every room at its own moment",
    "needs": "a plant that grows as a tube of rooms, and two plants that can join and set an egg between them",
}
GLASS, GIVER, KEEPER = W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]    # tubes, bridges and desmids; the thread that gives; the thread that keeps
AX = W.unit([0.42, 0.74, -0.52])
_U, _V = W.tangent_pair(AX)
ROOMS, R, APART = 14, 98.0, 0.185


def lane(a, side):
    """The middle of a thread. Both sway together, so the gap between them never changes."""
    lat = side * APART + 0.10 * math.sin(2 * a)
    return W.unit((_U * math.cos(a) + _V * math.sin(a)) * math.cos(lat) + AX * math.sin(lat)) * (800 + 34 * math.sin(3 * a + 0.5))


def frame(a, side):
    z = W.unit(lane(a + 0.01, side) - lane(a - 0.01, side))
    e = W.unit(np.cross(z, lane(a, side)))
    return z, np.cross(e, z), e                              # along, out from the core, across


def wound(a, side, b, r):
    _z, o, e = frame(a, side)
    return lane(a, side) + (o * math.cos(b) + e * math.sin(b)) * r


def tube(w, side):
    """The glass: a double hoop where two rooms meet, with a round hole left through it, and thin staves between."""
    step = math.tau / ROOMS
    for m in range(ROOMS):
        a0 = m * step
        z, o, e = frame(a0, side)
        w.part = "glass"
        for off in (-13, 13):
            w.ring(lane(a0, side) + z * off, z, R + 4, 19, 9, 26, W.BLUE)
        for r, n in ((R - 21, 20), (R - 45, 13)):
            for k in range(n):
                b = (k + 0.5) * math.tau / n
                q = o * math.cos(b) + e * math.sin(b)
                w.plate(lane(a0, side) + q * r, z, q, (math.tau * r / n * 0.82, 7, 19), GLASS)
        for k in range(6):
            b = (k + 0.5 * (m % 2)) * math.tau / 6
            pts = [wound(a0 + step * t, side, b, R + 5 * math.sin(math.pi * t)) for t in np.linspace(0.085, 0.915, 9)]
            w.rod(pts, 11, 5, 48, GLASS, normal=lambda p: p - lane(math.atan2(p @ _V, p @ _U), side))
        if m % 2 == 0:
            _z, o, e = frame(a0 + step / 2, side)
            c = lane(a0 + step / 2, side)
            w.sow(c + o * (R + 14), o, W.LEDGE)
            w.sow(c - o * (R + 14), -o, W.WATER)


def ribbon(w, side, m, dom, turns=1.75, strands=1, squeeze=0.0):
    """A ribbon wound round the inside of one room, with a pale rib down the middle, toothed edges, and round beads along it."""
    step = math.tau / ROOMS
    a0 = m * step
    long = np.linalg.norm(lane(a0 + step, side) - lane(a0, side))
    n = int(turns * 19)
    w.part = "ribbon"
    for s in range(strands):
        for i in range(n):
            t = 0.115 + 0.77 * (i + 0.5) / n
            t = 0.5 + (t - 0.5) * (1 - 0.45 * squeeze)
            b = s * math.tau / strands + turns * math.tau * i / n + m
            r = (R - 26) * (1 - 0.35 * squeeze)
            a = a0 + step * t
            z, o, e = frame(a, side)
            out, round_ = o * math.cos(b) + e * math.sin(b), -o * math.sin(b) + e * math.cos(b)
            go = W.unit(round_ * r * turns * math.tau + z * long * 0.77 * (1 - 0.45 * squeeze))
            wide = np.cross(go, out)
            p = lane(a, side) + out * r
            w.plate(p, out, go, (9, 13, 23), W.BLUE)
            for q in (-1, 1):
                w.plate(p + wide * q * 14, out, go, (17, 10, 23), dom)
                if i % 2 == 0:
                    w.plate(p + wide * q * 29, out, wide, (12, 9, 11), dom)
            if i % 6 == 3:
                for d in W.fibonacci(6):
                    w.plate(p - out * 17 + d * 8, d, W.tangent_pair(d)[0], (8, 4, 8), W.BLUE)


def heart(w, side, m):
    """The room's own core, slung in the middle on threads."""
    a = (m + 0.5) * math.tau / ROOMS
    c = lane(a, side)
    z, o, e = frame(a, side)
    w.part = "slung core"
    for d in W.fibonacci(12):
        w.plate(c + d * 16, d, W.tangent_pair(d)[0], (14, 6, 14), W.BLUE)
    for k in range(6):
        b = k * math.tau / 6
        q = W.unit(o * math.cos(b) + e * math.sin(b) + z * 0.6 * (-1) ** k)
        w.rod([c + q * r for r in (24, 38, 52)], 4, 4, 18, W.BLUE)


def ball(w, c, axis, long, r, bands):
    """A room's worth of ribbon packed up: an egg shape wound with bands."""
    x, y = W.tangent_pair(axis)
    rows = 9
    for i in range(rows):
        f = math.pi * (i + 0.5) / rows
        rr, h = r * math.sin(f), long * math.cos(f)
        n = max(4, int(math.tau * rr / 21))
        for k in range(n):
            b = (k + 0.5 * (i % 2)) * math.tau / n
            o = x * math.cos(b) + y * math.sin(b)
            nn = W.unit(o * math.sin(f) / r + axis * math.cos(f) / long)
            w.plate(c + o * rr + axis * h, nn, axis - nn * float(axis @ nn) + 1e-6 * x, (math.tau * rr / n * 0.84, 9, math.pi * (r + long) / 2 / rows * 0.82), bands[i % len(bands)])


def bridge(w, m, reach):
    """A bump from each thread toward the other. At a reach of 1 they have met and the way between is open."""
    a = (m + 0.5) * math.tau / ROOMS
    p, q = lane(a, -1), lane(a, 1)
    go = W.unit(q - p)
    gap = np.linalg.norm(q - p) - 2 * R
    w.part = "bridge"
    z = frame(a, 1)[0]
    up = np.cross(go, z)
    for c, d in ((p, go), (q, -go)):
        rings = max(1, int(round(gap / 2 * reach / 21)))
        for i in range(rings):
            closed = reach < 0.95 and i == rings - 1
            r = 47 - (15 if closed else 0) + 9 * math.cos(math.pi * i / 3)
            n = 12
            for k in range(n):
                b = (k + 0.5 * (i % 2)) * math.tau / n
                o = z * math.cos(b) + up * math.sin(b)
                w.plate(c + d * (R + 12 + 21 * i) + o * r, W.unit(o + d * (0.9 if closed else 0)), d, (math.tau * r / n * 0.84, 6, 18), W.BLUE if i == rings - 1 else GLASS)


STORY = ["apart"] * 3 + ["reach"] * 2 + ["met"] * 2 + ["balled"] * 2 + ["crossing"] * 2 + ["egg"] * 3


def threads(w):
    for m, act in enumerate(STORY):
        a = (m + 0.5) * math.tau / ROOMS
        p, q = lane(a, -1), lane(a, 1)
        z = frame(a, 1)[0]
        if act in ("apart", "reach", "met"):
            ribbon(w, -1, m, GIVER)
            ribbon(w, 1, m, KEEPER)
            heart(w, -1, m)
            heart(w, 1, m)
        elif act == "balled":
            w.part = "ball"
            ball(w, p, z, 78, 56, [GIVER, GIVER, W.BLUE])
            ribbon(w, 1, m, KEEPER, squeeze=0.6)
        elif act == "crossing":
            w.part = "ball"
            go = W.unit(q - p)
            ball(w, p + go * 34, W.unit(z + go * 0.8), 60, 50, [GIVER, GIVER, W.BLUE])
            ball(w, (p + q) / 2, go, 52, 31, [GIVER, W.BLUE])
            ball(w, q, z, 78, 52, [KEEPER, KEEPER, W.BLUE])
        else:
            w.part = "egg"
            ball(w, q, z, 98, 66, [KEEPER, KEEPER, GIVER, W.BLUE])
            for d in (-1, 1):
                w.sow(p + z * d * 40, -W.unit(p), W.WATER)
        if act != "apart":
            bridge(w, m, 0.55 if act == "reach" else 1.0)


def desmid(w, c, n, turn, size, dom):
    """Two halves in mirror image, each cut into lobes and each lobe cut again."""
    x, y = W.tangent_pair(n)
    x, y = x * math.cos(turn) + y * math.sin(turn), y * math.cos(turn) - x * math.sin(turn)
    w.part = "desmid"
    for side in (-1, 1):
        for lobe, (b, long) in enumerate(((0.0, 1.0), (0.52, 0.94), (-0.52, 0.94), (1.04, 0.90), (-1.04, 0.90))):
            o = y * side * math.cos(b) + x * math.sin(b)
            e = np.cross(n, o)
            for i in range(3):
                r = size * (0.24 + 0.21 * i)
                w.plate(c + o * r, n, o, (size * (0.13 + 0.11 * i), 8 - i, size * 0.185), W.BLUE if i == 0 else dom)
            for m in (-1, 1):                                # the lobe forks, and each fork ends in two teeth
                f = W.unit(o + e * m * 0.26)
                w.plate(c + f * size * 0.84 * long, n, f, (size * 0.13, 5, size * 0.17), dom)
                w.plate(c + f * size * 1.01 * long + e * m * size * 0.05, n, W.unit(f + e * m * 0.4), (size * 0.055, 4, size * 0.13), W.BLUE)
    for d in W.fibonacci(8):
        w.plate(c + d * size * 0.12, d, W.tangent_pair(d)[0], (size * 0.10, 4, size * 0.10), W.BLUE)


def outside(w):
    rng = np.random.default_rng(SEED)
    room = D.Room(w)
    n = 0
    for _ in range(4000):
        d = W.unit(rng.normal(size=3))
        if abs(d @ AX) < 0.40:
            continue
        size = rng.uniform(78, 128)
        c = d * rng.uniform(560, 1020)
        if not room.free(c, size + 16) or np.linalg.norm(c) - size < 470:
            continue
        face = W.unit(rng.normal(size=3))
        desmid(w, c, face, rng.uniform(0, math.tau), size, GLASS)
        room.see()
        w.sow(c + face * 14, face, W.LEDGE)
        n += 1
        if n >= 22:
            break
    w.part = "mud"                                           # small boats of glass, laid down in drifts round the core
    for i, line in enumerate(D.streams(D.wander(SEED + 2, 2.0), 0.13, step=0.075, longest=24, shortest=4, seed=SEED)):
        for j in range(len(line) - 1):
            w.plate(W.unit(line[j]) * 441, line[j], W.unit(line[j + 1] - line[j]) + 0.5 * np.cross(line[j], line[j + 1] - line[j]) / 0.075, (15, 8, 34), W.BLUE if j % 4 == 0 else W.TEAMS[i % 3])
    for k, d in enumerate(W.fibonacci(64)):
        w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[k % 3])


def build(w):
    threads(w)
    for side in (-1, 1):
        tube(w, side)
    outside(w)


_n = lambda v: [int(round(x)) for x in v]
_room = lambda m: (m + 0.5) * math.tau / ROOMS
SHOTS = {
    "whole": {"azimuth": 75, "elevation": 28, "radius": 1010, "distance": 0.95, "centreOrigin": True, "fov": 86},
    "tube": {"pos": _n(lane(_room(0) - 0.13, 1)), "target": _n(lane(_room(1), 1)), "fov": 88},
    "bridge": {"pos": _n(lane(_room(8.6), 0.4) * 1.41), "target": _n(lane(_room(9.4), 0)), "fov": 98},
    "egg": {"pos": _n(lane(_room(11.5), 0.2) * 1.38), "target": _n(lane(_room(12.2), 0.5)), "fov": 92},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.0},
    {"species": "Tendril", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.8},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Space"), ("Copepod", "Time"), ("Spore", "Mass"), ("Salp", "Time"), ("Glasscud", "Space"))]
HIVES = []
