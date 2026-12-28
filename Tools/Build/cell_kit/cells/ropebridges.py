"""High spires with hanging bridges slung from one to the next, at every height, over a patchwork of walled fields.

A spire is a stack of beds, each a little out of line with the one under it, with ledges where a hard bed sticks out. Every bridge is
drawn as it would hang: planks on two ropes that sag, two ropes for the hand above them, and a hanger at each plank. Strings of
pennants run between the tops.
"""
import math

import numpy as np
from scipy.spatial import SphericalVoronoi

import land
import detail
import world as W

KEY = "ropebridges"
SEED = 311
NAME = "Rope Bridges"
DESCRIPTION = "Tall spires joined by hanging bridges at every height. Run along the planks between the ropes, dive under the next bridge, circle a spire and climb the pennants to its top."
ORIGIN = {
    "maker": "spinners that crossed from rock to rock so often on one thread that they doubled it, and then laid a floor",
    "today": "a spinner's web is a flat wheel in one place, and no thread here sags (ECOSYSTEM 41.3.3)",
    "needs": "a spinner that throws a line across a gap and comes back to strengthen the lines most used",
}
N = 22
SPIRES = W.fibonacci(N)
_r = np.random.default_rng(SEED)
SPIRES = W.unit(SPIRES + 0.07 * _r.normal(size=SPIRES.shape))
TOPS = np.array([(1010, 830, 1090, 900, 760, 1050, 870)[(i * 3) % 7] for i in range(N)], float)
WIDE = np.array([46 + 14 * ((i * 5) % 4) / 3 for i in range(N)])


def middle(k, h):
    """The middle of spire k at height h: it leans, and wanders a little."""
    d = SPIRES[k]
    u, v = W.tangent_pair(d)
    t = (h - 440) / 600
    return d * h + (u * math.sin(2.6 * t + k) + v * math.cos(2.1 * t + 2 * k) - v * math.cos(2 * k) - u * math.sin(k)) * 26


def girth(k, h):
    t = (h - 440) / (TOPS[k] - 440)
    bed = int((h + 31 * k) / 26)
    return WIDE[k] * (1.55 - 0.95 * t ** 0.7) * (1 + (0.20 if bed % 4 == 0 else 0.05 * math.sin(3.3 * bed)))


def spires(w):
    for k, d in enumerate(SPIRES):
        u, v = W.tangent_pair(d)
        own, other = W.TEAMS[k % 2], W.TEAMS[(k + 1) % 2]
        for j, h in enumerate(np.arange(462, TOPS[k], 27)):
            hard = int((h + 31 * k) / 26) % 4 == 0
            w.part = "ledge" if hard else "spire"
            r, c = girth(k, h), middle(k, h)
            n = max(6, round(math.tau * r / 36))
            for i in range(n):
                a = math.tau * (i + 0.5 * (j % 2)) / n
                g = u * math.cos(a) + v * math.sin(a)
                rr = r * (1 + 0.10 * math.sin(3 * a + k))
                if hard:
                    w.plate(c + g * (rr - 9), d, np.cross(d, g), (32, 10, math.tau * rr / n * 0.92), W.BLUE if i % 3 == 0 else other)
                else:
                    w.plate(c + g * rr, W.unit(g + d * 0.10), np.cross(d, g), (24, 11, math.tau * rr / n * 0.90), own)
            if hard and j % 2 == k % 2:
                g = u * math.cos(1.7 * j) + v * math.sin(1.7 * j)
                w.sow(c + g * (r + 2) + d * 8, d, W.LEDGE)
        c, r = middle(k, TOPS[k]), girth(k, TOPS[k])
        w.part = "top"
        w.ring(c, d, r * 0.62, 20, 9, 7, other)
        w.plate(c + d * 6, d, u, (r * 0.9, 9, r * 0.9), W.BLUE)
        w.sow(c + d * 14, d, W.BASKET)


def pairs():
    """Which spires are joined, and how high: neighbours, each pair at one or two heights that both spires reach."""
    out = []
    near = SPIRES @ SPIRES.T
    for a in range(N):
        for b in range(a + 1, N):
            if near[a, b] < math.cos(0.80) or sum(1 for x in range(N) if x not in (a, b) and near[a, x] > near[a, b] and near[b, x] > near[a, b]):
                continue
            low = min(TOPS[a], TOPS[b])
            out.append((a, b, low - 46 - 40 * ((a + b) % 2), "deck"))
            if low > 850:
                out.append((a, b, 610 + 60 * ((a * b) % 3), "deck"))
            out.append((a, b, low + 6, "line"))
    return out


JOINED = pairs()


def sling(a, b, h, sag):
    """A rope from spire a to spire b at height h: its places from one side to the other."""
    pa, pb = middle(a, h), middle(b, h)
    go = W.unit(pb - pa)
    pa, pb = pa + go * girth(a, h) * 0.95, pb - go * girth(b, h) * 0.95
    return lambda t: W.unit(pa * (1 - t) + pb * t) * (h - 4 * sag * t * (1 - t))


def bridges(w):
    for n, (a, b, h, kind) in enumerate(JOINED):
        own, other = W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3]
        if kind == "line":                                       # pennants from top to top
            w.part = "pennant"
            f = sling(a, b, h, 34)
            long = np.linalg.norm(f(1) - f(0))
            count = max(4, round(long / 34))
            for i in range(count):
                t = (i + 0.5) / count
                p, g = f(t), W.unit(f(t + 0.01) - f(t - 0.01))
                up = W.unit(p)
                w.plate(p, up, g, (4, 4, long / count * 0.94), W.BLUE)
                w.plate(p - up * 14, np.cross(g, up), -up + 0.25 * g * math.sin(i), (17, 4, 20), W.TEAMS[(i + n) % 3])
            continue
        f = sling(a, b, h, 52)
        long = np.linalg.norm(f(1) - f(0))
        if long < 60:
            continue
        count = max(5, round(long / 17))
        for i in range(count):
            t = (i + 0.5) / count
            p, g = f(t), W.unit(f(t + 0.01) - f(t - 0.01))
            up = W.unit(np.cross(np.cross(g, W.unit(p)), g))
            side = np.cross(g, up)
            w.part = "plank"
            if (i * 7 + n) % 23:                                 # a plank is missing here and there
                w.plate(p, up, side, (12.5, 6, 54), own if i % 6 else W.BLUE)
            if i % 2 == 0:
                w.part = "rope"
                span = long / count * 2
                for s in (-1, 1):
                    w.plate(p + side * s * 33 + up * 38, up, g, (6, 6, span * 0.95), other)
                    w.plate(p + side * s * 33 + up * 17, side, up, (4, 4, 34), W.BLUE)
        w.sow(f(0.5) - W.unit(f(0.5)) * 12, -W.unit(f(0.5)), W.CLIMB)


def fields(w):
    """The ground: fields with walls round them, each ploughed its own way."""
    P = W.unit(W.fibonacci(74) + 0.10 * np.random.default_rng(SEED + 2).normal(size=(74, 3)))
    sv = SphericalVoronoi(P)
    sv.sort_vertices_of_regions()
    w.part = "wall"
    done = set()
    for reg in sv.regions:
        for a, b in zip(reg, reg[1:] + reg[:1]):
            e = (min(a, b), max(a, b))
            if e in done:
                continue
            done.add(e)
            va, vb = sv.vertices[a], sv.vertices[b]
            long = math.acos(np.clip(va @ vb, -1, 1)) * 442
            m = max(1, round(long / 26))
            for i in range(m):
                t = (i + 0.5) / m
                p = W.unit(va * (1 - t) + vb * t)
                if (SPIRES @ p).max() > math.cos(0.16):
                    continue
                w.plate(p * 446, p, vb - va, (10, 20, long / m * 0.90), W.BLUE)
    w.part = "furrow"
    grid = W.fibonacci(2300)
    own = (grid @ P.T).argmax(1)
    for k in range(74):
        d = P[k]
        u, v = W.tangent_pair(d)
        a = 1.9 * k
        g, s = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
        for i in range(-4, 5):
            for j in range(-3, 4):
                p = W.unit(d + (s * i * 17 + g * j * 34) / 442)
                order = np.sort(P @ p)
                if (P @ p).argmax() != k or order[-1] - order[-2] < 0.012 or (SPIRES @ p).max() > math.cos(0.17):
                    continue
                w.plate(p * 438, p, g, (11, 6, 30), W.TEAMS[(k + (i % 2) * (k % 2)) % 3])
        if k % 2 and (SPIRES @ d).max() < math.cos(0.2):
            w.sow(d * 445, d, W.BED)


def build(w):
    spires(w)
    bridges(w)
    fields(w)
    # the spires share two teams, and everything you run along is the third, so a bridge shows from across the cell
    detail.paint(w, ledge=W.TEAMS[2], top=W.TEAMS[2], plank=W.TEAMS[2], rope=W.TEAMS[2], pennant=W.TEAMS[2], furrow=W.TEAMS[0])


def deck(n, t, up, t2, up2, out=0.0, fov=88):
    a, b, h, _k = [j for j in JOINED if j[3] == "deck"][n]
    f = sling(a, b, h, 52)
    p = f(t)
    side = W.unit(np.cross(f(t + 0.01) - p, p))
    q = p + W.unit(p) * up + side * out
    return {"pos": q.tolist(), "target": (f(t2) + W.unit(f(t2)) * up2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "deck": deck(2, 0.12, 30, 0.8, 20),
    "side": deck(9, 0.3, 60, 0.6, 0, 190),
    "under": deck(16, 0.4, -120, 0.7, 40, 90, 92),
    "high": deck(24, 0.5, 210, 0.9, -40, 60, 90),
}
PARTS = {"nucleus": "Castle", "membrane": "Shehasletitgrow", "cytoplasm": ("Sawmill", "pillars"), "sky": "Longbridge"}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Gentian", "element": "Time", "count": 9, "cap": 13, "sites": W.BED, "scale": 0.8},
    {"species": "Groundsel", "element": "Mass", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "BeardLichen", "element": "Time", "count": 9, "cap": 13, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Charge"), ("Tern", "Time"), ("Silkmoth", "Space"), ("WeaverBird", "Time"), ("Beetle", "Mass"), ("Jerboa", "Charge"))]
HIVES = []
