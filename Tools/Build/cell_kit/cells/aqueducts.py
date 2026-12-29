"""Aqueducts: three lines of arches on arches that carry water round the world, and spill it where they are broken.

Each line is a great circle at its own height, so where two cross, the higher strides over the lower. The arches of a tier are all one
size, the tier above has two for every one, and the channel runs along the top. Two lines have lost a stretch and the water falls there.
"""
import math

import numpy as np

import land
import detail
import world as W

KEY = "aqueducts"
SEED = 409
NAME = "Aqueducts"
DESCRIPTION = "Tiers of stone arches carry three rivers right round the world, one over another. Run the arcade like a slalom, ride the water along the top, and dive with it where the channel has fallen."
ORIGIN = {
    "maker": "a colony that needs water where there is none, and builds a road for it at one level the whole way",
    "today": "nothing in a cell carries anything from one place to another (ECOSYSTEM 41.3.3)",
    "needs": "a builder that holds a height, and something worth carrying",
}
F = W.frame([0.30, 0.80, 0.52], [0.90, -0.05, -0.43])
#        axis, tiers as (foot, spring of the arch, top), spans in the lowest tier, team, broken stretch
LINES = [
    (F[:, 0], [(452, 560, 652), (652, 712, 752)], 16, 0, (1.15, 1.62)),
    (F[:, 1], [(452, 640, 772), (772, 842, 890)], 14, 1, (3.9, 4.32)),
    (F[:, 2], [(452, 700, 860), (860, 940, 996)], 12, 2, None),
]
CROSS = 0.17                                                     # how far round a crossing a lower line keeps out of a taller one's piers


def ring(axis):
    u, v = W.tangent_pair(axis)
    return lambda t, r=1.0, x=0.0: W.unit(u * math.cos(t) + v * math.sin(t) + axis * x) * r


def gone(t, cut):
    return cut and cut[0] < t % math.tau < cut[1]


def blocked(n, d, lo, hi):
    """Would a pier here stand in another line's arcade?"""
    for m, (ax, tiers, *_r) in enumerate(LINES):
        if m < n and abs(d @ ax) < 0.115 and lo < tiers[-1][2] + 40:
            return True
    return False


def line(w, n):
    axis, tiers, spans, tn, cut = LINES[n]
    at = ring(axis)
    team, trim = W.TEAMS[tn], W.TEAMS[(tn + 1) % 3]
    for s, (foot, spring, top) in enumerate(tiers):
        N = spans * (2 if s else 1)
        step = math.tau / N
        pier = 0.17 * step if s == 0 else 0.20 * step
        deep = 40 if s == 0 else 30
        for k in range(N):
            t = step * k
            d = at(t)
            along = W.unit(at(t + 0.01) - at(t - 0.01))
            if not gone(t, cut):
                w.part = "pier"
                rows = max(1, round((spring - foot) / 62))
                for q in range(rows):
                    a, b = foot + (spring - foot) * q / rows, foot + (spring - foot) * (q + 1) / rows
                    m = (a + b) / 2
                    if blocked(n, d, a, b):
                        continue
                    wide = 2 * pier * m * (1.10 - 0.16 * q / rows)
                    for sd in (-1, 1):
                        w.plate(d * m + axis * sd * deep, axis, d, (wide, 9, (b - a) * 0.94), team)
                        w.plate(d * m + along * sd * wide * 0.5, along, d, (deep * 1.7, 9, (b - a) * 0.94), team)
                if not blocked(n, d, spring, spring):
                    w.plate(d * (spring + 3), d, along, (deep * 2 + 26, 8, 2 * pier * spring + 22), trim)
                    if s == 0 and k % 2 == 0:
                        w.sow(d * (spring + 9) + axis * (deep + 6), axis, W.CLIMB)
            # the arch: a half ring of wedge stones, dark ring outside a bright one
            c = t + step / 2
            if gone(t, cut) or gone(t + step, cut):
                continue
            half = (step / 2 - pier)
            w.part = "arch"
            m = 9 if s == 0 else 7
            R = half * spring
            tall = min(top - spring - 16, R)
            for q in range(m):
                g = math.pi * (q + 0.5) / m
                p = at(c - half * math.cos(g), spring + tall * math.sin(g))
                e = 0.02
                go = at(c - half * math.cos(g + e), spring + tall * math.sin(g + e)) - at(c - half * math.cos(g - e), spring + tall * math.sin(g - e))
                go = W.unit(go)
                out = W.unit(np.cross(axis, go))
                out = out if out @ p > 0 or abs(out @ p) < 1 else -out
                L = math.pi * (R + tall) / 2 / m * 0.93
                w.plate(p + out * 7, out, go, (deep * 2 + 6, 10, L), trim)
            # the wall over the arch, in level courses, only where there is wall
            w.part = "wall"
            for sd in (-1, 1):
                for q in range(-3, 3):
                    x = (q + 0.5) / 3 * (half + pier) / half
                    low = spring + tall * math.sqrt(max(0, 1 - min(1, abs(x)) ** 2)) + 30
                    if top - low > 14:
                        tt = c + half * x
                        w.plate(at(tt, (low + top) / 2) + axis * sd * deep, axis, at(tt), ((half + pier) / 3 * top * 0.93, 8, (top - low) * 0.92), team)
        # the course along the top of the tier
        w.part = "course"
        M = N * 3
        for k in range(M):
            t = math.tau * (k + 0.5) / M
            if gone(t, cut):
                continue
            along = W.unit(at(t + 0.01) - at(t - 0.01))
            w.plate(at(t, top + 2), at(t), along, (deep * 2 + 18, 8, math.tau * top / M * 0.94), trim)
            if s == 0 and k % 9 == 4:
                w.sow(at(t, top + 8) + axis * (deep + 2), at(t), W.LEDGE)
    # the channel: two walls and a bed of water
    top = tiers[-1][2]
    M = round(math.tau * top / 58)
    for k in range(M):
        t = math.tau * (k + 0.5) / M
        if gone(t, cut):
            continue
        along = W.unit(at(t + 0.01) - at(t - 0.01))
        L = math.tau * top / M
        w.part = "channel"
        for sd in (-1, 1):
            w.plate(at(t, top + 26) + axis * sd * 33, axis, along, (40, 8, L * 0.94), team)
        w.part = "water"
        for x in (-16, 0, 16):
            w.plate(at(t, top + 15 + 3 * math.sin(k * 0.9 + x)) + axis * x, at(t), along, (12, 4, L * 0.86), W.BLUE)
        if k % 11 == 5:
            w.sow(at(t, top + 20), at(t), W.WATER)
    if cut:
        fall(w, n, at, axis, top, cut)


def fall(w, n, at, axis, top, cut):
    """The water leaves the broken end, bends over, and widens into strands on the way down to a pool."""
    w.part = "fall"
    for end, way in ((cut[0] - 0.04, 1), (cut[1] + 0.04, -1)):
        for x in range(-4, 5):
            pts = []
            for q in range(15):
                f = q / 14
                r = top + 15 - (top + 15 - 462) * f ** 1.7
                pts.append(at(end + way * 0.17 * f ** 0.62, 1.0) * r + axis * x * (7 + 9 * f) + axis * 3 * math.sin(4 * f + x))
            w.rod(np.array(pts), 9, 4, 44, W.BLUE if x % 2 else W.TEAMS[0 if n else 1], normal=lambda c: c)
        d = at(end + way * 0.19)
        u, v = W.tangent_pair(d)
        for j in range(1, 6):
            R = 24 * j
            m = round(math.tau * R / 34)
            for k in range(m):
                g = math.tau * (k + 0.5 * (j % 2)) / m
                o = u * math.cos(g) + v * math.sin(g)
                w.plate(W.unit(d * 455 + o * R) * (455 + 4 * (j % 2)), d, np.cross(d, o), (13, 4, 29), W.BLUE if j % 2 else W.TEAMS[2])
        w.sow(W.unit(d * 455 + u * 140) * 456, d, W.WATER)
    # fallen stones, lying as they dropped
    rng = np.random.default_rng(SEED + n)
    w.part = "stone"
    lying = []
    for _ in range(90):
        t = rng.uniform(cut[0] + 0.02, cut[1] - 0.02)
        c = at(t, rng.uniform(462, 520)) + axis * rng.choice((-1, 1)) * (48 + abs(rng.normal()) * 75)
        if any(np.linalg.norm(c - q) < 58 for q in lying):
            continue
        lying.append(c)
        nn = W.unit(rng.normal(size=3))
        w.plate(c, nn, W.tangent_pair(nn)[0], (rng.uniform(22, 44), 14, rng.uniform(34, 62)), W.TEAMS[LINES[n][3]])


def fields(w):
    """Ploughed land between the lines, each field's furrows running its own way."""
    V, _f = land.ball()
    rng = np.random.default_rng(SEED + 5)
    S = W.fibonacci(46)
    ways = [W.unit(np.cross(s, rng.normal(size=3))) for s in S]
    w.part = "field"
    P = W.fibonacci(1300)
    for k, p in enumerate(P):
        if any(abs(p @ ax) < 0.10 for ax, *_r in LINES):
            continue
        dots = S @ p
        o = np.argsort(-dots)
        if dots[o[0]] - dots[o[1]] < 0.018:
            continue
        i = o[0]
        g = W.unit(ways[i] - p * (ways[i] @ p))
        w.plate(p * 446, W.unit(p + np.cross(p, g) * 0.25), g, (20, 5, 47), (W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3], W.BLUE)[(k % 5 == 0) * 2 if i % 2 else 0])
        if k % 29 == 0:
            w.sow(p * 453, p, W.BED)


def build(w):
    for n in range(3):
        line(w, n)
    fields(w)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, pier=W.TEAMS[1], wall=W.TEAMS[1], field=W.TEAMS[1], arch=W.TEAMS[2], course=W.TEAMS[2], channel=W.TEAMS[0], stone=W.TEAMS[0], fall=W.TEAMS[0])
    land.first(w, "stone")


def eye(n, t, r, x, t2, r2, x2=0.0, fov=88):
    at = ring(LINES[n][0])
    p = at(t, r) + LINES[n][0] * x
    return {"pos": p.tolist(), "target": (at(t2, r2) + LINES[n][0] * x2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "arcade": eye(2, 0.26, 600, 190, 0.75, 700),
    "through": eye(1, 0.225, 590, 330, 0.225, 640, 0, 92),
    "channel": eye(2, 2.0, 1090, 40, 2.6, 990),
    "fall": eye(0, 1.38, 640, 260, 1.20, 640, 0, 92),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Arches", "cytoplasm": ("Gull", "streams"), "sky": "Attheplugend"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.6},
    {"species": "Cattail", "element": "Space", "count": 8, "cap": 11, "sites": W.WATER, "scale": 0.5},
    {"species": "Fiddlehead", "element": "Time", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.45},
    {"species": "RockJasmine", "element": "Time", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swift", "Time", 6), ("Dragonfly", "Space", 5), ("Beetle", "Mass", 4), ("FrilledLizard", "Charge", 3), ("Crab", "Mass", 4))]
HIVES = []
