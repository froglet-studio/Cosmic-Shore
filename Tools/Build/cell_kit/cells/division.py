"""One cell in the minute it becomes two. From a pole at each end, fibres bow out round the core like the lines on a globe. Along them
two sets of chromosomes, a moment ago one set of pairs, are being hauled apart: each folds back in a V behind the point that pulls it. Round the
middle a belt is tightening, and the cell's skin is already pinched in under it.
"""
import math

import numpy as np

import detail as D
import ground as G
import world as W

KEY = "division"
SEED = 1882
NAME = "The Division"
DESCRIPTION = "One world is about to become two. Fly pole to pole inside the spindle, weave through the banded arms of the chromosomes as they are hauled apart, and slip out under the belt that is closing round the middle."
PARTS = {"nucleus": "Keepthemgoing", "membrane": "Bloodstream", "cytoplasm": ("Tenfold", "globes"), "sky": "Laboratory"}
ORIGIN = {
    "maker": "a giant's own body, making more of itself: this is one of its cells at the moment it splits",
    "today": "a Volvox carries her young and lets them go; no cell of the game divides",
    "needs": "a cell that can split: its core draws out to two, its living things sort themselves to either side, and its wall closes between them",
}
HEAD, TAIL, ROPE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]    # one set of chromosomes, the other, and everything that pulls
AX = W.unit([0.30, 0.86, 0.42])
_U, _V = W.tangent_pair(AX)
POLE, GIRTH, PAIRS = 985.0, 735.0, 11


def around(a):
    return _U * math.cos(a) + _V * math.sin(a)


def fibre(t, a, girth=GIRTH):
    """t runs from the first pole (0) to the other (1), at the angle a round the spindle."""
    return AX * POLE * math.cos(math.pi * t) + around(a) * girth * math.sin(math.pi * t) ** 0.85


def spindle(w):
    w.part = "fibre"
    for k in range(3 * PAIRS):
        a = (k + 0.5) * math.tau / (3 * PAIRS)
        hauls = k % 3 == 1                                       # these end on a chromosome; the others run on and pass each other
        for side in (0, 1):
            far = 0.315 if hauls else 0.60 + 0.04 * math.sin(k * 2.1)
            line = [fibre(t if side == 0 else 1 - t, a + (0 if hauls else 0.035 * (1 - 2 * side)), GIRTH + (0 if hauls else 34 - 68 * side)) for t in np.linspace(0.055, far, 40)]
            w.rod(line, 13 if hauls else 8, 8, 62, lambda i, n: W.BLUE if i % 5 == 4 else ROPE, normal=lambda p: p)
    for t, kind in ((0.12, W.WATER), (0.88, W.WATER), (0.5, W.BASKET)):
        for k in range(8):
            a = (k + 0.25) * math.tau / 8
            p = fibre(t, a, GIRTH + 30)
            w.sow(p, W.unit(p - AX * float(p @ AX)), kind)


def chromosome(w, k, side):
    """Two arms trailing from the point that is hauled, a thick coil in both, banded as each one always is."""
    a = (k + 0.5) * math.tau / PAIRS
    own = HEAD if side == 0 else TAIL
    size = 1.0 - 0.30 * ((k * 4) % PAIRS) / PAIRS
    turn = lambda t: t if side == 0 else 1 - t
    w.part = "head" if side == 0 else "tail"
    for m in (-1, 1):
        reach = 0.155 * size * (1.0 if m > 0 else 0.80)
        pts = []
        for s in np.linspace(0, 1, 26):
            t = 0.300 + reach * s
            lean = a + m * (0.030 + 0.155 * size * s ** 0.75) + 0.018 * math.sin(7 * s + k)
            pts.append(fibre(turn(t), lean, GIRTH + 26 * math.sin(math.pi * s) + 14 * math.sin(5 * s + k * 1.7)))
        r = [31 * size * min(1.0, 0.62 + 2.2 * s, 0.30 + 6.0 * (1 - s)) * (1 + 0.10 * math.cos(s * 38)) for s in np.linspace(0, 1, 26)]
        code = (k * 7 + (m > 0) * 3) % 5
        G.loft(w, pts, r, lambda i, q, mm, n, code=code: W.BLUE if (i * 3 + code) % 7 < 2 else own, step=23, count=8, thick=7, twist=0.5)
        tip, back = pts[-1], W.unit(pts[-1] - pts[-2])
        w.plate(tip + back * 5, back, W.tangent_pair(back)[0], (21 * size, 9, 21 * size), own)
        mid = pts[14]
        o = W.unit(mid - AX * float(mid @ AX))
        w.sow(mid + o * 40 * size, o, W.LEDGE)
        if m > 0:
            w.sow(mid - o * 40 * size, -o, W.WATER)
    p = fibre(turn(0.292), a)                                    # the plate the fibre is fixed to
    go = W.unit(fibre(turn(0.28), a) - p)
    for ring, (rad, n) in enumerate(((15, 6), (33, 11))):
        for q in range(n):
            b = q * math.tau / n
            x, y = W.tangent_pair(go)
            o = x * math.cos(b) + y * math.sin(b)
            w.plate(p + o * rad - go * 0.012 * rad * rad, W.unit(go + o * 0.4), o, (math.tau * rad / n * 0.84, 7, 16), W.BLUE)


def poles(w):
    """At each end a pair of barrels set square to each other, each of nine leaning staves, with short rays all round."""
    for side in (1, -1):
        d = AX * side
        c = d * (POLE + 8)
        w.part = "barrel"
        for axis, at in ((_U, c + d * 34), (_V, c - d * 34 + _U * 10)):
            x, y = W.unit(np.cross(axis, d)), d
            for q in range(9):
                b = q * math.tau / 9
                o, e = x * math.cos(b) + y * math.sin(b), -x * math.sin(b) + y * math.cos(b)
                for j in range(3):
                    for z in range(4):
                        w.plate(at + o * (23 + 6 * j) + e * (9 * (j - 1)) + axis * (z - 1.5) * 25, o + e * 0.5, axis, (7, 6, 21), ROPE if j != 1 else W.BLUE)
        w.part = "ray"
        rays = [r for r in W.fibonacci(64) if -0.62 < r @ d < 0.62]
        for i, r in enumerate(rays):
            p0, long = c + r * 88, 120 + 60 * math.sin(i * 1.9)
            bend = W.unit(np.cross(r, d)) * 16 * math.sin(i)
            pts = [p0 + r * long * s + bend * s * s for s in np.linspace(0, 1, 7)]
            pts = [p for p in pts if np.linalg.norm(p) < 1160]
            if len(pts) > 2:
                w.rod(pts, 8, 7, 28, ROPE if i % 3 else W.BLUE, normal=d, taper=lambda s: 1.2 - 0.7 * s)
            if i % 7 == 3:
                w.sow(p0 + r * 40, r, W.CLIMB)


def skin_height(lat):
    """The cell's wall, already pinched at the middle."""
    return 1138 - 205 * math.exp(-(lat / 0.235) ** 2)


def skin(w):
    """The wall that is dividing: a whole skin of tiles drawn in at the waist, with three long windows down each half to see in and get in by."""
    size = 98.0
    lats = [0.17]
    while lats[-1] < 1.40:
        a = lats[-1]
        rise = (skin_height(a + 0.01) - skin_height(a - 0.01)) / 0.02
        lats.append(a + size / math.hypot(skin_height(a), rise))
    for side in (1, -1):
        w.part = "skin of the head" if side > 0 else "skin of the tail"
        for m, lat in enumerate(lats):
            h = skin_height(lat)
            rise = (skin_height(lat + 0.01) - skin_height(lat - 0.01)) / 0.02
            n = max(int(math.tau * h * math.cos(lat) / size), 4)
            for i in range(n):
                a = math.tau * (i + 0.5 * (m % 2)) / n
                if lat > 0.24 and math.sin(3 * a + 1.1 * math.sin(4.2 * lat * side)) > 0.05:
                    continue
                out = around(a) * math.cos(lat) + AX * side * math.sin(lat)
                up = AX * side * math.cos(lat) - around(a) * math.sin(lat)
                along = W.unit(up * h + out * rise)
                w.plate(out * h, W.unit(out * h - up * rise), along, (size * 0.92, 6, size * 0.92), ROPE if (i + 2 * m) % 5 < 2 else HEAD if side > 0 and (i + m) % 5 == 3 else TAIL if side < 0 and (i + m) % 5 == 3 else W.BLUE)
                if m in (2, 5) and i % 9 == 4:
                    w.sow(out * (h - 14), -out, W.WATER)


def belt(w):
    """The belt: five cords lapped over one another, closing, with the wall gathered in pleats either side of it."""
    w.part = "belt"
    for j in range(5):
        lat = (j - 2) * 0.034
        P = [(around(a) * math.cos(lat) + AX * math.sin(lat)) * (938 + 9 * math.cos(9 * a + j * 2.1) + 60 * lat * lat * 40) for a in np.linspace(0, math.tau, 220, endpoint=False)]
        w.rod(P, 15, 8, 56, lambda i, n, j=j: W.BLUE if (i + 5 * j) % 11 < 2 else ROPE, normal=lambda p: p, closed=True)
    w.part = "pleat"
    for side in (1, -1):
        for k in range(44):
            a = (k + 0.5) * math.tau / 44
            long = 0.13 + 0.05 * (k % 2)
            pts = [(around(a) * math.cos(l) + AX * side * math.sin(l)) * (skin_height(l) + 6) for l in 0.15 + long * np.linspace(0, 1, 6)]
            w.rod(pts, 9, 14, 48, W.BLUE if k % 4 == 0 else HEAD if side > 0 else TAIL, normal=around(a), taper=lambda s: 1.15 - 0.6 * s)


def ground(w):
    """What is left of the old wall round the core: rags of it, all combed toward the poles."""
    w.part = "rag"
    for i, line in enumerate(D.streams(lambda d: W.unit(AX - d * float(d @ AX) + 0.55 * np.cross(AX, d) + 1e-6 * _U), 0.23, step=0.05, longest=16, shortest=4, seed=SEED)):
        half = float(line[len(line) // 2] @ AX)
        for j, d in enumerate(line[:-1]):
            w.plate(W.unit(d) * (434 + 8 * math.sin(math.pi * j / len(line))), d, line[j + 1] - d, (36 * math.sin(math.pi * (j + 1) / (len(line) + 1)) ** 0.5, 6, 19), W.BLUE if j % 5 == 2 else ROPE if i % 3 == 0 else HEAD if half > 0 else TAIL)
    for k, d in enumerate(W.fibonacci(56)):
        w.sow(d * 424, d, (W.BED, W.CLIMB, W.BED, W.BASKET)[k % 4])


def bubbles(w):
    """Small round loads that have been let go, drifting out to where the new wall will be."""
    w.part = "load"
    room, n = D.Room(w), 0
    rng = np.random.default_rng(SEED + 1)
    for _ in range(1500):
        lat = rng.normal() * 0.34
        c = (around(rng.uniform(0, math.tau)) * math.cos(lat) + AX * math.sin(lat)) * rng.uniform(500, 900)
        r = rng.uniform(17, 27)
        if not room.free(c, r + 12):
            continue
        for d in W.fibonacci(14):
            w.plate(c + d * r, d, W.tangent_pair(d)[0], (r * 0.74, 5, r * 0.74), W.BLUE if d @ AX > 0.5 else ROPE)
        room.see()
        n += 1
        if n >= 14:
            break


def build(w):
    for k in range(PAIRS):
        for side in (0, 1):
            chromosome(w, k, side)
    spindle(w)
    poles(w)
    belt(w)
    skin(w)
    ground(w)
    bubbles(w)


_n = lambda v: [int(round(x)) for x in v]
SHOTS = {
    "whole": {"pos": _n(around(0.52) * 1166 - AX * 30), "target": [0, 0, 0], "fov": 92},
    "spindle": {"pos": _n(AX * 760 + around(0.2) * 120), "target": _n(fibre(0.55, 0.9)), "fov": 92},
    "arms": {"pos": _n(around(1.15) * 1010 + AX * 40), "target": _n(fibre(0.36, 0.55)), "fov": 84},
    "belt": {"pos": _n(around(3.0) * 830 + AX * 60), "target": _n(around(4.0) * 900 - AX * 120), "fov": 88},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.0},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Spore", "Mass"), ("Phage", "Time"), ("Wisp", "Space"), ("Salp", "Time"), ("Nettle", "Time"))]
HIVES = []
