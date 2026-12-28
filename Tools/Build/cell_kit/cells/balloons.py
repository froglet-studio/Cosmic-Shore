"""A balloon fiesta: thirteen great balloons at every height, each open at the mouth and at the crown, over a patchwork of fields.

An envelope is gores: strips from the mouth to the crown, sewn side by side, and every balloon colours its gores by a pattern of its own.
Under each hang a ring of flame, ropes and a woven basket. Pennants fly on lines between them.
"""
import math

import numpy as np

import detail
import land
import setting
import world as W

KEY = "balloons"
SEED = 431
NAME = "Balloon Fiesta"
DESCRIPTION = "Thirteen hot air balloons climb away from a quilt of fields. Go in at the mouth past the flame, burst out through the crown, and follow the strings of pennants to the next one."
ORIGIN = {
    "maker": "a drifter that fills a sail with warm breath and lets go of the ground",
    "today": "creatures swim by beating, and none of them float (ECOSYSTEM 41.3.3)",
    "needs": "a body that rises by being light, and sinks when it cools",
}
#        angle down from the crown, half width at that height (of the widest), height (of the widest)
SHAPE = [(0.16, 1.02), (0.45, 0.97), (0.72, 0.82), (0.91, 0.57), (1.00, 0.26), (0.985, -0.06), (0.90, -0.36), (0.76, -0.64), (0.59, -0.90), (0.42, -1.12), (0.29, -1.28)]


def places():
    """Where each hangs: its line out from the core, how high its middle is, how big it is."""
    rng = np.random.default_rng(SEED)
    out = []
    for k, d in enumerate(W.fibonacci(13)):
        d = W.unit(d + 0.10 * rng.normal(size=3))
        R = (128, 104, 116)[k % 3]
        mid = (905, 745, 985)[k % 3] if k else 860
        mid = min(mid, 1160 - R * 1.12)
        a = W.unit(np.cross(d, rng.normal(size=3)))
        out.append((d, a, np.cross(d, a), mid, R))
    return out


P = places()


def colour(k, g, q, m):
    """Six patterns: gores, rings, a spiral, a chevron, a chequer, and one bold band."""
    t = [W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]]
    p = k % 6
    if p == 0:
        return t[(g // 2) % 2]
    if p == 1:
        return t[0] if q % 3 else t[1]
    if p == 2:
        return t[((g + q) // 2) % 2] if (g + q) % 8 else W.BLUE
    if p == 3:
        return t[((q + abs((g % 8) - 4)) // 2) % 2]
    if p == 4:
        return t[(g // 2 + q // 2) % 2]
    return t[1] if 3 <= q <= 5 else (W.BLUE if q in (2, 6) else t[0])


def balloon(w, k, d, a, b, mid, R):
    c = d * mid
    m = 16
    w.part = "envelope"
    for q, ((r0, z0), (r1, z1)) in enumerate(zip(SHAPE, SHAPE[1:])):
        for g in range(m):
            e = math.tau * (g + 0.5) / m
            o = a * math.cos(e) + b * math.sin(e)
            t = b * math.cos(e) - a * math.sin(e)
            go = o * (r1 - r0) + d * (z1 - z0)
            puff = 1.0 + 0.02 * (g % 2)
            w.plate(c + (o * (r0 + r1) / 2 * puff + d * (z0 + z1) / 2) * R, np.cross(t, go), go, (2 * min(r0, r1, key=lambda x: abs(x - (r0 + r1) / 2)) * R * math.tan(math.pi / m) * 0.95, 6, np.linalg.norm(go) * R * 0.95), colour(k, g, q, m))
    w.part = "rig"
    mouth, top = c + d * R * -1.28, -1.28 * R
    skirt = R * 0.29
    for g in range(8):
        e = math.tau * (g + 0.5) / 8
        o = a * math.cos(e) + b * math.sin(e)
        w.rod([mouth + o * skirt - d * 5, mouth - d * R * 0.62 + o * R * 0.17], 5, 5, 46, W.BLUE)
    # the flame: tongues leaning in to a point inside the mouth
    w.part = "flame"
    for g in range(5):
        e = math.tau * g / 5
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(mouth - d * R * 0.20 + o * R * 0.092, W.unit(o + d * 0.2), W.unit(d - o * 0.2), (R * 0.066, 5, R * 0.30), W.TEAMS[2] if g % 2 else W.TEAMS[1])
    # the basket: woven, open at the top
    w.part = "basket"
    s = R * 0.17
    for row in range(4):
        for side, off in ((a, b), (b, a), (a, -b), (b, -a)):
            for x in (-0.5, 0.5):
                w.plate(mouth - d * (R * 0.64 + 11 * row) + off * s + side * x * s * 0.98, off, side, (9, 6, s * 0.93), W.TEAMS[(k + 1) % 3] if (row + (x > 0)) % 2 else W.TEAMS[k % 3])
    w.plate(mouth - d * (R * 0.64 + 44), d, a, (2 * s, 6, 2 * s), W.TEAMS[k % 3])
    w.sow(mouth - d * (R * 0.64 + 52), -d, W.CLIMB)
    w.sow(c + d * R * 1.05 + a * R * 0.24, d, W.LEDGE)
    if k % 2:
        w.sow(c + d * R * 0.4 + b * R * 1.10, b, W.BASKET)


def lines(w):
    """Strings of pennants, each hanging between two balloons, and mooring ropes to the ground."""
    room = detail.Room(w)
    w.part = "pennant"
    done = set()
    for k, (d, a, b, mid, R) in enumerate(P):
        near = sorted((q for q in range(len(P)) if q != k), key=lambda q: np.linalg.norm(P[q][0] * P[q][3] - d * mid))[:3]
        for q in near:
            if (min(k, q), max(k, q)) in done:
                continue
            done.add((min(k, q), max(k, q)))
            e, mid2, R2 = P[q][0], P[q][3], P[q][4]
            p0, p1 = d * (mid - 1.9 * R), e * (mid2 - 1.9 * R2)
            way = W.unit(p1 - p0)
            n = round(np.linalg.norm(p1 - p0) / 34)
            for j in range(2, n - 1):
                f = j / n
                p = p0 + (p1 - p0) * f
                up = W.unit(p)
                p = p + up * (np.linalg.norm(p0) * (1 - f) + np.linalg.norm(p1) * f - np.linalg.norm(p)) - up * 60 * math.sin(math.pi * f)
                if np.linalg.norm(p) < 520 or not room.free(p, 16, 4):
                    continue
                side = W.unit(np.cross(up, way))
                w.plate(p, up, way, (5, 5, 31), W.BLUE)
                for z, wide in ((9, 22), (20, 13), (29, 6)):
                    w.plate(p - up * z, side, way, (10, 4, wide), W.TEAMS[(j + k) % 3])
    w.part = "rope"
    for k, (d, a, b, mid, R) in enumerate(P):
        for s in (-1, 1):
            foot = W.unit(d * 460 + a * s * 60) * 460
            head = d * (mid - 2.35 * R)
            if np.linalg.norm(head) > 520 and k % 3 != 2:
                w.rod([foot, (foot + head) / 2 + b * s * 9, head], 4, 4, 44, W.BLUE)


def quilt(w):
    """Fields: each a patch of rows, sown its own way, with hedges where they meet."""
    rng = np.random.default_rng(SEED + 3)
    S = W.fibonacci(38)
    ways = [W.unit(np.cross(s, rng.normal(size=3))) for s in S]
    for i, s in enumerate(S):
        g = ways[i]
        x = np.cross(s, g)
        w.part = "field"
        for row in range(-6, 7):
            run = []
            for j in range(-6, 7):
                p = W.unit(s + x * row * 0.047 + g * j * 0.047)
                dots = S @ p
                o = np.argsort(-dots)
                edge = dots[o[0]] - dots[o[1]]
                if o[0] == i and edge > 0.030:
                    run.append(p)
            if len(run) < 2:
                continue
            pts = np.array(run) * 448
            w.rod(pts, 14, 5, 44, (W.TEAMS[i % 3], W.TEAMS[i % 3], W.BLUE)[row % 3] if i % 4 else W.TEAMS[(i + row) % 3], normal=lambda c: c)
        if i % 2:
            w.sow(s * 456, s, (W.BED, W.WATER)[i % 4 == 1])


def kites(w):
    """Kites, let out from the ground on the same wind, every one with its tail behind it."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 340)
    w.part = "kite"
    for k, p in enumerate(e.places(46, 100, 250, low=640)):
        q = W.unit(p)
        wind = W.unit(np.cross(np.array([0.2, 0.95, 0.24]), q))
        up = W.unit(q * 0.55 - wind * 0.85)
        size = min(96, 0.55 * float(e.clear(p)[0]))
        setting.kite(w, p + up * size * 0.8, W.unit(np.cross(up, np.cross(q, up)) + 0.5 * np.cross(q, wind) * math.sin(k)), up, size, W.TEAMS[k % 3], W.BLUE if k % 2 else W.TEAMS[(k + 1) % 3], k)


def build(w):
    for k, p in enumerate(P):
        balloon(w, k, *p)
    quilt(w)
    kites(w)
    lines(w)
    land.first(w, "flame")


def by(k, x, y, z, tz, fov=86):
    d, a, b, mid, R = P[k]
    return {"pos": (d * (mid + z * R) + a * x * R + b * y * R).tolist(), "target": (d * (mid + tz * R)).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "beside": by(3, 2.5, 0.6, -0.7, -0.3),
    "under": by(2, 0.55, 0.35, -2.9, 0.2, 84),
    "inside": by(5, 0.1, 0.05, -1.0, 1.2, 96),
    "down": by(8, 1.6, 0.9, 1.0, -1.2, 92),
}
PARTS = {"nucleus": "Twolefttofind", "membrane": "Mindthecandles", "cytoplasm": ("Overthehills", "streams"), "sky": "Howmuchisthebigone"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.9},
    {"species": "Marram", "element": "Time", "count": 7, "cap": 10, "sites": W.WATER, "scale": 0.6},
    {"species": "RockJasmine", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.3},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Crane", "Space", 4), ("Ladybird", "Mass", 4), ("Grasshopper", "Charge", 4))]
HIVES = []
