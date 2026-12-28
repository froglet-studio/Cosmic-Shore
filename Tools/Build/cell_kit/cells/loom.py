"""Three cloths on the loom at once: plain weave, twill and herringbone, each running out into bare warp where the weaving has not come yet.

A cloth is a wide band that rolls round the core. At its unfinished end the warp threads part into two sheets, every other one up and
the rest down, and the open space between them is the shed the shuttle flies through: so does a pilot. Past the shed the threads come
together on a beam. Bobbins hang about with their thread still running, and the core is knitted, row on row.
"""
import math

import numpy as np

import detail
import world as W

KEY = "loom"
SEED = 269
NAME = "The Loom"
DESCRIPTION = "Three great cloths still being woven. Skim along the finished weave, then fly between the parted threads where the shuttle runs, out over the beam and on to the next cloth."
ORIGIN = {
    "maker": "a creature that lays one strand over and one under, and never stops to look at the whole",
    "today": "a spider's web here is laid strand on strand and never passes under itself (ECOSYSTEM 41.3.3)",
    "needs": "a spinner that carries its thread over one standing strand and under the next",
}
TILT = W.frame([0.3, 0.6, 0.74], [0.8, -0.4, 0.1])
#         middle of the woven part, the way it runs, how far out, how it is woven
CLOTHS = [(TILT @ W.unit(np.array(d, float)), TILT @ np.array(g, float), r, kind) for d, g, r, kind in (
    ((1, 0.12, 0.0), (0, 0, 1), 800, "plain"), ((-0.5, 0.85, 0.1), (0.2, 0.0, -1), 860, "twill"), ((-0.5, -0.85, -0.1), (-0.8, 0.5, 0.6), 760, "herringbone"))]
WARPS, PITCH, WEFTS = 17, 27.0, 46
WOVEN, SHED = 1.55, 1.15                                        # radians of cloth, and of bare warp after it


def frame_of(k):
    d, g, r, _kind = CLOTHS[k]
    g = W.unit(g - d * (g @ d))
    return d, g, np.cross(d, g), r


def cloth(k, s, x, up=0.0):
    """A place on cloth k: s radians along from its finished end, x units across, `up` units off its face."""
    d, g, side, r = frame_of(k)
    a = s - (WOVEN + SHED) / 2
    y = x / r + 0.16 * math.sin(1.5 * a + k)
    c = (d * math.cos(a) + g * math.sin(a)) * math.cos(y) + side * math.sin(y)
    fold = 70 * math.sin(2.3 * s + k) + 30 * math.sin(x / 95 + 3.1 * s)
    return c * (r + fold + up)


def lie(k, s, x):
    p = cloth(k, s, x)
    go, over = cloth(k, s + 0.004, x) - p, cloth(k, s, x + 2) - p
    n = W.unit(np.cross(over, go))
    return p, W.unit(go), W.unit(over), n if n @ p > 0 else -n


def warp_on_top(kind, i, j):
    if kind == "plain":
        return (i + j) % 2 == 0
    if kind == "twill":
        return (i + j) % 4 < 2
    return ((j + (i if (i // 6) % 2 else -i)) % 4) < 2


def weave(w):
    half = (WARPS - 1) / 2
    for k, (_d, _g, r, kind) in enumerate(CLOTHS):
        warp, weft = W.TEAMS[k], W.TEAMS[(k + 1) % 3]
        gap = WOVEN * r / WEFTS
        w.part = "weave"
        for i in range(WEFTS):
            s = WOVEN * (i + 0.5) / WEFTS
            for j in range(WARPS):
                p, go, over, n = lie(k, s, (j - half) * PITCH)
                top = 1 if warp_on_top(kind, i, j) else -1
                w.plate(p + n * 4.5 * top, n, go, (PITCH * 0.80, 5, gap * 1.0 * 0.92), warp)
                if top < 0:                       # the crossing thread where it shows, and every other one from below
                    w.plate(p - n * 4.5 * top, n, over, (gap * 0.74, 5, PITCH * 0.92), weft)
        w.part = "warp"
        for j in range(WARPS):
            side = 1 if j % 2 else -1
            x = (j - half) * PITCH
            pts = []
            for t in np.linspace(0.01, 0.97, 34):
                s = WOVEN + SHED * t
                pts.append(cloth(k, s, x * (1 - 0.18 * t), side * 92 * math.sin(math.pi * t) ** 0.8))
            w.rod(pts, 15, 6, 52, warp if j % 4 else W.BLUE, normal=lambda c: c)
        w.part = "beam"
        s = WOVEN + SHED * 1.02
        a, b = cloth(k, s, -half * PITCH * 0.92), cloth(k, s, half * PITCH * 0.92)
        axis = W.unit(b - a)
        long = np.linalg.norm(b - a)
        for q in range(11):
            c = a + (b - a) * (q + 0.5) / 11
            w.ring(c, axis, 34 if 0 < q < 10 else 52, long / 11 * 0.86, 8, 11 if 0 < q < 10 else 15, W.BLUE if q in (0, 10) else warp if q % 2 else weft)
        w.part = "reed"                                         # the comb that beats each thread home, across the mouth of the shed
        for j in range(WARPS + 1):
            p, go, over, n = lie(k, WOVEN + 0.07, (j - half - 0.5) * PITCH)
            w.plate(p, over, n, (12, 5, 96), W.BLUE if j % 3 else weft)
        for sgn in (-1, 1):
            pts = [lie(k, WOVEN + 0.07, x)[0] + lie(k, WOVEN + 0.07, x)[3] * sgn * 56 for x in np.linspace(-(half + 0.8) * PITCH, (half + 0.8) * PITCH, 16)]
            w.rod(pts, 18, 10, 36, W.TEAMS[(k + 2) % 3], normal=lambda c: c)
        shuttle(w, k, W.TEAMS[(k + 2) % 3])
        for i in range(8):
            p, _go, _over, n = lie(k, WOVEN * (i + 0.5) / 8, (-1) ** i * (half + 0.6) * PITCH)
            w.sow(p + n * 8, n, W.LEDGE if i % 2 else W.CLIMB)


def shuttle(w, k, own):
    """A boat, sharp at both ends, halfway across the shed, with its thread behind it."""
    w.part = "shuttle"
    s = WOVEN + SHED * 0.5
    p, go, over, n = lie(k, s, 70)
    for i in range(12):
        a = math.tau * i / 12
        g = go * math.cos(a) + n * math.sin(a)
        pts = [p + over * 78 * t + g * 21 * (1 - abs(t) ** 2.2) for t in np.linspace(-0.96, 0.96, 12)]
        w.rod(pts, 9, 5, 26, W.BLUE if i % 3 == 0 else own, normal=lambda c, p=p, over=over: (c - p) - over * ((c - p) @ over))
    half = (WARPS - 1) / 2 * PITCH
    pts = [cloth(k, s - 0.16 * t ** 2, 70 - 84 - (half + 30) * t * 0.72, 14 * math.sin(5 * t)) for t in np.linspace(0, 1, 16)]
    w.rod(pts, 9, 5, 27, own, normal=lambda c: c)


def bobbins(w):
    """Bobbins of thread, each with its end running off in a slack curve."""
    room = detail.Room(w)
    rng = np.random.default_rng(SEED + 1)
    laid = 0
    for _ in range(2500):
        if laid >= 16:
            break
        d = W.unit(rng.normal(size=3))
        c = d * rng.uniform(590, 1040)
        if not room.free(c, 96, 40):
            continue
        axis = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(axis)
        own = W.TEAMS[laid % 3]
        w.part = "bobbin"
        for end in (-1, 1):
            w.ring(c + axis * 58 * end, axis, 42, 9, 22, 13, W.BLUE)
        turns = 5
        pts = [c + axis * 48 * (2 * t - 1) + (u * math.cos(turns * math.tau * t) + v * math.sin(turns * math.tau * t)) * (24 + 9 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 110)]
        w.rod(pts, 15, 6, 25, lambda j, n, own=own: W.BLUE if j % 7 == 0 else own, normal=lambda q, c=c, axis=axis: (q - c) - axis * ((q - c) @ axis))
        drift = W.unit(np.cross(d, axis))
        loose = [c + axis * 48 + u * 34 + drift * 230 * t + d * 46 * math.sin(4.2 * t) + axis * 50 * math.sin(3 * t) for t in np.linspace(0.05, 1, 30)]
        loose = [q for q in loose if room.free(q, 14, 6) and 450 < np.linalg.norm(q) < 1140]
        if len(loose) > 5:
            w.rod(loose, 9, 5, 26, own, normal=lambda q: q)
        room.see()
        w.sow(c + axis * 72, axis, W.BASKET)
        laid += 1


def knit(w):
    """The core: stockinette, every stitch a pair of leaning strokes sitting in the one below it."""
    w.part = "knit"
    pole, u, v = TILT[:, 1], TILT[:, 0], TILT[:, 2]
    row = 0.112
    at = lambda th, a: pole * math.cos(th) + (u * math.cos(a) + v * math.sin(a)) * math.sin(th)
    for k in range(2, int(math.pi / row) - 1):
        th = k * row
        n = round(math.tau * math.sin(th) * 440 / 60)
        own = W.TEAMS[(k // 4) % 3]
        for j in range(n):
            a = math.tau * j / n
            c = at(th, a)
            up = W.unit(at(th - 0.01, a) - c)
            side = np.cross(up, c)
            for s in (-1, 1):
                p = W.unit(c + side * s * 14.0 / 440)
                w.plate(p * 450, p, up + side * s * 0.52, (19, 6, 50), W.BLUE if k % 4 == 0 else own)
            if (j * 5 + k) % 23 == 0:
                w.sow(c * 459, c, W.BED)


def build(w):
    weave(w)
    knit(w)
    bobbins(w)


def view(k, s, x, up, s2, x2, up2, fov=84):
    p = cloth(k, s, x, up)
    return {"pos": p.tolist(), "target": cloth(k, s2, x2, up2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "weave": view(0, 0.25, -60, 90, 0.85, 40, 0),
    "shed": view(1, WOVEN + SHED * 0.72, 10, 0, WOVEN + 0.1, 0, 0, 90),
    "reed": view(2, WOVEN + SHED * 0.45, 150, 230, WOVEN, 0, 0, 86),
    "under": view(0, 0.5, 120, -120, 1.2, 0, 0, 88),
}
PARTS = {"nucleus": "Spinningwheel", "membrane": "Comesundone", "cytoplasm": ("Helix", "even"), "sky": "Backbymorning"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 9, "cap": 13, "sites": W.BED, "scale": 0.8},
    {"species": "Tendril", "element": "Time", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Thistledown", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "RockJasmine", "element": "Time", "count": 9, "cap": 13, "sites": W.LEDGE, "scale": 2.0},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("Silkmoth", "Space"), ("Dragonfly", "Charge"), ("Tern", "Time"), ("Beetle", "Mass"), ("Ray", "Mass"))]
HIVES = []
