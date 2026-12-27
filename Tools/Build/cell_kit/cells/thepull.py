"""One pull of a muscle, caught at five moments. Five fibres run from pole to pole round the core and gather into tendons. In each, thick rods armed
with heads lie between thin twisted threads, and the heads row the threads inward: nothing in it gets shorter, it only slides. The first fibre is at
rest and the fifth is pulled tight, so one lap round the world is one pull.
"""
import math

import numpy as np

import world as W

KEY = "thepull"
SEED = 640
NAME = "The Pull"
DESCRIPTION = "Inside a muscle, at five moments of one pull. Gold rods row the blue threads past them with rows of small heads, and nothing gets shorter, it only slides. Fly up the middle of one fibre and down the next, and feel the rooms close."
PARTS = {"nucleus": "Anatomy", "membrane": "Stringsattached", "cytoplasm": ("Flatout", "layers"), "sky": "Likeitnoted"}
ORIGIN = {
    "maker": "an animal that moved once; each fibre laid its own rods and threads and kept them for life",
    "today": "the world lays the fibres, and they stand still at five stages of the pull",
    "needs": "threads that really slide: a wall whose two halves close on each other when a pilot passes and open again after",
}
THREAD, WALL, ROD = W.TEAMS
AXIS = W.unit([0.30, 0.88, 0.36])
_X, _Y = W.tangent_pair(AXIS)
FIBRES, ROOMS = 5, 3
HIGH = 792.0                                                    # how far out the middle of a fibre runs
SPIRAL = 0.55                                                   # how far round the world a fibre leans on its way down
THICK, THIN = 320.0, 192.0                                      # a rod and a thread: the same length in every fibre
LONG = [604.0, 556.0, 506.0, 456.0, 412.0]                      # from wall to wall, at rest to pulled tight


def swell(i):
    """A fibre that has pulled is fatter: what it lost in length it keeps in width."""
    return math.sqrt(LONG[0] / LONG[i]) * 1.02


def spine(i, s):
    """The middle of fibre `i`, `s` units along from its equator."""
    a = s / HIGH
    turn = i * math.tau / FIBRES + SPIRAL * math.sin(a)
    return HIGH * (AXIS * math.sin(a) + (_X * math.cos(turn) + _Y * math.sin(turn)) * math.cos(a))


def section(i, s):
    p = spine(i, s)
    go = W.unit(spine(i, s + 2) - spine(i, s - 2))
    out = W.unit(p - go * (p @ go))
    return p, go, out, np.cross(go, out)


def at(i, s, r, a):
    p, _, out, side = section(i, s)
    return p + (out * math.cos(a) + side * math.sin(a)) * r


def spoke(i, s, a):
    _, _, out, side = section(i, s)
    return out * math.cos(a) + side * math.sin(a)


def line(i, s0, s1, r, a, n=24):
    return [at(i, s, r, a) for s in np.linspace(s0, s1, n)]


def room(w, i, k):
    """One room of a fibre, wall to wall: six rods in the middle, six threads from each wall."""
    L, f = LONG[i], swell(i)
    mid = (k - (ROOMS - 1) / 2) * L
    for j in range(6):
        a = j * math.tau / 6
        r = 132 * f
        w.part = "rod"
        w.rod(line(i, mid - THICK / 2, mid + THICK / 2, r, a), 26, 26, 40, ROD, normal=spoke(i, mid, a))
        w.part = "head"                                         # the oars, in a slow spiral, leaning away from the bare middle
        for m in range(6):
            for way in (-1, 1):
                s = mid + way * (40 + 22 * m)
                b = a + (0.55 if (m + j) % 2 else -0.55) + 0.25 * way
                o, (_, go, _, _) = spoke(i, s, b), section(i, s)
                lean = W.unit(o + go * way * 0.75)
                w.plate(at(i, s, r, a) + lean * 42, np.cross(lean, go), lean, (12, 10, 34), W.BLUE)
                w.plate(at(i, s, r, a) + lean * 68, np.cross(lean, go), lean, (24, 20, 15), ROD)
        w.part = "spring"                                       # what holds a rod in the middle: loose at rest, folded small when it has pulled
        for way in (-1, 1):
            gap = L / 2 - THICK / 2
            n = 5
            zig = [at(i, mid + way * (THICK / 2 + 8 + (gap - 16) * q / n), r + (15 if q % 2 else -15), a) for q in range(n + 1)]
            for p, q in zip(zig, zig[1:]):
                w.plate((p + q) / 2, spoke(i, mid, a), q - p, (9, 9, np.linalg.norm(q - p) * 0.82), W.BLUE)
        w.part = "thread"                                       # two strands of beads wound round each other
        b = a + math.pi / 6
        for way in (-1, 1):
            foot = mid - way * L / 2
            for strand in (0, 1):
                for m in range(8):
                    s = foot + way * (12 + (THIN - 12) * (m + 0.5) / 8)
                    t = math.pi * strand + 0.72 * m
                    c, (_, go, _, _) = at(i, s, 196 * f, b), section(i, s)
                    o, side = spoke(i, s, b), np.cross(go, spoke(i, s, b))
                    d = o * math.cos(t) + side * math.sin(t)
                    w.plate(c + d * 14, d, go, (24, 18, 22), THREAD)


def wall(w, i, s):
    """The wall two rooms share, with a round door in the middle."""
    f = swell(i)
    p, go, out, side = section(i, s)
    w.part = "wall"
    w.ring(p, go, 224 * f, 34, 16, 24, WALL, face="out")
    w.ring(p, go, 104 * f, 18, 14, 14, WALL, face="axis")
    for j in range(12):
        a = (j + 0.5) * math.tau / 12
        o = out * math.cos(a) + side * math.sin(a)
        w.plate(p + o * 164 * f, go, o, (20, 9, 84 * f), WALL)
    for j, kind in ((0, W.BED), (3, W.CLIMB), (6, W.LEDGE), (9, W.BASKET)):
        a = (j + (i % 3)) * math.tau / 12
        o = out * math.cos(a) + side * math.sin(a)
        w.sow(p + o * (224 * f + 12), o, kind)


def tendon(w, i, way):
    """Crimped cords from the last wall to the knot at the pole. A fibre that has pulled has the longer ones."""
    s0 = way * (ROOMS * LONG[i] / 2 + 14)
    s1 = way * HIGH * math.radians(79)
    f = swell(i)
    w.part = "tendon"
    n = 8
    for j in range(n):
        a = (j + 0.5) * math.tau / n
        pts = []
        for t in np.linspace(0, 1, 60):
            r = (214 * f) * (1 - t) ** 1.5 + 30 * t
            pts.append(at(i, s0 + (s1 - s0) * t, r + 5 * math.sin(26 * t + j), a))
        w.rod(pts, 22, 9, 44, W.BLUE if j % 4 == 0 else WALL, normal=spoke(i, s0, a))


def knot(w, way):
    """Where all five end: a round of bone, open in the middle."""
    w.part = "bone"
    for m, (r, h) in enumerate(((70, 846), (112, 828), (156, 800))):
        w.ring(AXIS * way * h, AXIS, r, 34, 15, 10 + 5 * m, W.BLUE if m == 1 else WALL, face="axis")
    x, y = _X, _Y
    for j, kind in enumerate((W.BED, W.LEDGE, W.BED, W.CLIMB)):
        a = j * math.tau / 4
        w.sow(AXIS * way * 842 + (x * math.cos(a) + y * math.sin(a)) * 112, AXIS * way, kind)


def engines(w):
    """Between the fibres, what feeds them: hollow, ribbed, open at both ends, with half-shelves inside to slalom."""
    for i in range(FIBRES):
        for q, lat in (((0, -0.40),) if i % 2 else ((1, 0.40),)):   # one to a gap, high and low by turns
            turn = (i + 0.5) * math.tau / FIBRES + SPIRAL * math.sin(lat) + (0.09 if q else -0.09)
            c = (AXIS * math.sin(lat) + (_X * math.cos(turn) + _Y * math.sin(turn)) * math.cos(lat))
            east = W.unit(np.cross(AXIS, c))
            go = W.unit(np.cross(c, east) + 0.35 * (1 if i % 2 else -1) * east)
            c = c * 760
            u, v = W.tangent_pair(go)
            w.part = "engine"
            for m in range(7):
                z = (m - 3) * 42
                r = 86 * math.sqrt(1 - (z / 190) ** 2)
                w.ring(c + go * z, go, r, 34, 11, 12, W.BLUE, face="out")
            w.part = "shelf"
            for m in range(4):
                d = u if m % 2 else -u
                for e in (-1, 0, 1):
                    w.plate(c + go * (m - 1.5) * 52 + d * 46 + v * 28 * e, go, d, (24, 7, 38), WALL)
            w.sow(c + u * 100, u, W.WATER)


def build(w):
    for i in range(FIBRES):
        for k in range(ROOMS):
            room(w, i, k)
        for k in range(ROOMS + 1):
            wall(w, i, (k - ROOMS / 2) * LONG[i])
        for way in (-1, 1):
            tendon(w, i, way)
    for way in (-1, 1):
        knot(w, way)
    engines(w)


_t = 1.5 * math.tau / FIBRES                                    # the gap between the second fibre and the third
_g = _X * math.cos(_t) + _Y * math.sin(_t)
WIDE = [(_g * 1130 + AXIS * 60).round(1).tolist(), (_g * 330 - AXIS * 30).round(1).tolist()]
SHOTS = {
    "whole": {"pos": WIDE[0], "target": WIDE[1], "fov": 100},
    "rest": {"pos": spine(0, -300).round(1).tolist(), "target": spine(0, 100).round(1).tolist(), "fov": 94},
    "tight": {"pos": spine(4, -205).round(1).tolist(), "target": spine(4, 200).round(1).tolist(), "fov": 94},
    "side": {"pos": at(1, 250, 420, 2.0).round(1).tolist(), "target": spine(1, -20).round(1).tolist(), "fov": 84},
    "pole": {"pos": (AXIS * 1120 + _X * 60).round(1).tolist(), "target": (AXIS * 500).round(1).tolist(), "fov": 96},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "Anemone", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Phage", "Charge"), ("Spore", "Time"), ("Wisp", "Space"), ("Copepod", "Mass"), ("Salp", "Time"))]
HIVES = []
