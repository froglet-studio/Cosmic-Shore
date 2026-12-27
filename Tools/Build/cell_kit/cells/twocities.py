"""Two cities face each other: one standing on the core, one hanging from the wall, with the roads of both in the air between.

The lower city is laid out in blocks on six great squares, tallest at the middle of each. The upper is thinner, its towers pointing down.
Two ring roads run round between them on piers of nothing, with traffic both ways, and bridges cross from tower to tower.
"""
import math

import numpy as np

import land
import world as W

KEY = "twocities"
SEED = 379
NAME = "Two Cities"
DESCRIPTION = "One city stands on the core and another hangs over it from the wall. Drop into the streets, climb past the roofs, and join the traffic on the roads between."
ORIGIN = {
    "maker": "two colonies that build toward each other because each smells the other's crystals",
    "today": "a colony builds where it is hatched and has no neighbours in mind (ECOSYSTEM 41.3.3)",
    "needs": "a colony that builds higher where a rival stands across from it",
}
F = W.frame([0.42, 0.79, 0.45], [0.84, -0.18, -0.50])
SIDES = [(F[:, i] * s, F[:, (i + 1) % 3], F[:, (i + 2) % 3]) for i in range(3) for s in (1, -1)]
N = 4


def block(side, i, j, n=N, off=(0.0, 0.0)):
    nn, aa, bb = side
    p, q = [math.tan(((x + 0.5 + o) / n - 0.5) * math.pi / 2) for x, o in ((i, off[0]), (j, off[1]))]
    d = W.unit(nn + aa * p + bb * q)
    a = W.unit(aa - d * (aa @ d))
    b = W.unit(bb - d * (bb @ d) - a * (bb @ a))
    return d, a, b


def roads():
    """The two ring roads: (points) in order, each a closed line."""
    out = []
    for axis, r0, wave in ((F @ W.unit(np.array([1.0, 1.0, 1.0])), 800, 0.16), (F @ W.unit(np.array([1.0, -1.0, 0.35])), 890, 0.13)):
        u, v = W.tangent_pair(axis)
        pts = []
        for t in np.linspace(0, math.tau, 150, endpoint=False):
            d = W.unit(u * math.cos(t) + v * math.sin(t) + axis * wave * math.sin(3 * t))
            pts.append(d * (r0 + 45 * math.sin(2 * t + r0)))
        out.append(np.array(pts))
    return out


def tower(w, d, a, b, foot, tall, wide, deep, team, trim, kind, hang=False):
    """A tower on or under a street: bands of wall with a dark line of windows between, set back as it goes up."""
    s = -1 if hang else 1
    w.part = "hanging" if hang else "tower"
    rows = max(2, round(tall / 41))
    step = tall / rows
    at = foot
    for r in range(rows):
        t = r / rows
        k = (1.0, 1.0 if t < 0.45 else 0.74 if t < 0.8 else 0.5, 1.0 - 0.45 * t)[kind]
        x, y = wide * k / 2, deep * k / 2
        c = d * (at + s * step / 2)
        for n, along, half, span in ((a, b, x, y), (-a, b, x, y), (b, a, y, x), (-b, a, y, x)):
            m = 2 if span * 2 > 58 else 1
            for q in range(m):
                o = (q - (m - 1) / 2) * 2 * span / m
                w.plate(c + n * half + along * o, n, along, (step * 0.72, 7, 2 * (span - (0 if n is a or along is b else 7)) / m * 0.94), team if (r % 4) else trim)
        if r % 2 == 0 and not hang:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    w.plate(c + W.unit(a * sx + b * sy) * 9 + a * sx * x + b * sy * y, W.unit(a * sx + b * sy), d, (7, 7, step * 1.7), W.BLUE)
        at += s * step
    k = (1.0, 0.5, 0.55)[kind]
    w.plate(d * (at + s * 4), d, a, (deep * k * 0.9, 6, wide * k * 0.9), trim)
    if kind:
        w.rod([d * (at + s * 8), d * (at + s * (44 + 0.10 * tall))], 6, 6, 44, W.BLUE)
    return at


def lower(w, R):
    rng = np.random.default_rng(SEED)
    tops = []
    for f, side in enumerate(SIDES):
        for i in range(N):
            for j in range(N):
                d, a, b = block(side, i, j)
                mid = 1.0 - math.hypot(i - 1.5, j - 1.5) / 2.3
                if (i, j) == ((f * 5) % N, (f * 3 + 1) % N):
                    square(w, d, a, b, f)
                    continue
                tall = 110 + 330 * mid * rng.uniform(0.55, 1.1) + 60 * rng.random()
                clear = np.linalg.norm(R - np.outer(R @ d, d), axis=1)
                over = R[(clear < 105) & (R @ d > 0)]
                if len(over):
                    tall = min(tall, np.linalg.norm(over, axis=1).min() - 455 - 78)
                k = 1.0 if min(i, j) > 0 and max(i, j) < 3 else 0.84
                kind = int(rng.integers(3))
                if rng.random() < 0.22 and tall < 260:           # a pair of low houses instead
                    for sx in (-1, 1):
                        tower(w, W.unit(d * 455 + a * sx * 33), a, b, 455, tall * (0.6 if sx > 0 else 0.42), 46 * k, 96 * k, (W.JADE, W.GOLD)[f % 2], W.BLUE, 0)
                    continue
                top = tower(w, d, a, b, 455, tall, 98 * k, 98 * k, (W.JADE, W.GOLD)[f % 2], W.BLUE, kind)        # the standing city, a district to a colour
                tops.append((d, top))
                if kind == 0:
                    w.sow(d * (top + 12), d, (W.LEDGE, W.CLIMB)[(i + j) % 2])
    return tops


def square(w, d, a, b, f):
    """One block of each great square is left open, for trees and a ring of steps."""
    w.part = "square"
    for r, m in ((52, 12), (31, 8)):
        for k in range(m):
            g = math.tau * k / m
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(d * (452 + (52 - r) * 0.3) + o * r, d, np.cross(d, o), (17, 7, math.tau * r / m * 0.88), W.TEAMS[(f + r) % 3])
    w.sow(d * 462, d, W.BED)
    for s in (-1, 1):
        w.sow(d * 455 + a * s * 41, d, W.WATER)


def upper(w, R):
    """The hanging city: fewer, slimmer, each ending in a spike that points at the streets."""
    rng = np.random.default_rng(SEED + 1)
    n = 5
    for f, side in enumerate(SIDES):
        for i in range(n):
            for j in range(n):
                if (i + j + f) % 2 or rng.random() < 0.10:
                    continue
                d, a, b = block(side, i, j, n)
                tall = 90 + 170 * (1 - math.hypot(i - 2, j - 2) / 3.0) * rng.uniform(0.5, 1.15)
                clear = np.linalg.norm(R - np.outer(R @ d, d), axis=1)
                over = R[(clear < 95) & (R @ d > 0)]
                if len(over):
                    tall = min(tall, 1140 - np.linalg.norm(over, axis=1).max() - 95)
                if tall < 60:
                    continue
                tower(w, d, a, b, 1140, tall, 88, 88, W.RUBY, W.BLUE, 1 + (i * j) % 2, True)        # the hanging one, all ruby
                if (i * 3 + j) % 4 == 0:
                    w.sow(d * (1132 - tall * 0.2) + a * 52, a, W.BASKET)


def traffic(w, lines):
    for n, P in enumerate(lines):
        m = len(P)
        go = W.unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
        up = W.unit(P)
        side = np.cross(go, up)
        long = np.linalg.norm(P - np.roll(P, 1, 0), axis=1).mean()
        for k in range(m):
            w.part = "road"
            for s in (-1, 1):
                w.plate(P[k] + side[k] * s * 21, up[k], go[k], (32, 6, long * 0.95), W.BLUE)
                w.plate(P[k] + side[k] * s * 42 + up[k] * 8, side[k], go[k], (12, 5, long * 0.95), W.TEAMS[n * 2])
            if k % 6 == 0:                                       # hoops of lamps over the way
                w.part = "lamp"
                for q in range(7):
                    g = math.pi * (q + 0.5) / 7
                    o = side[k] * math.cos(g) + up[k] * math.sin(g)
                    w.plate(P[k] + o * 54, o, side[k] * -math.sin(g) + up[k] * math.cos(g), (9, 5, 21), W.TEAMS[1])
            w.part = "car"
            for s in (-1, 1):
                if (k * 7 + s * 3 + n) % 5 < 2:
                    c = P[k] + side[k] * s * 21 + up[k] * 11
                    own = W.TEAMS[(k + s) % 3]
                    w.plate(c, up[k], go[k], (17, 9, 34), own)
                    w.plate(c + up[k] * 9 - go[k] * s * 3, up[k], go[k], (13, 7, 17), W.BLUE)


def streets(w):
    """The grid of the lower city, kerb and lane, and crossings at the corners."""
    w.part = "street"
    for side in SIDES:
        for line in range(N + 1):
            for k in range(N * 3):
                if line in (0, N) and k % 2:
                    continue
                for turn in (0, 1):
                    x, y = line - 0.5, (k + 0.5) / 3 - 0.5
                    d, a, b = block(side, *((x, y) if turn else (y, x)))
                    along = b if turn else a
                    w.plate(d * 447, d, along, (17, 5, 50 if line not in (0, N) else 40), W.TEAMS[0 if turn else 1] if line not in (0, N) else W.BLUE)


def build(w):
    lines = roads()
    R = np.concatenate(lines)
    traffic(w, lines)
    lower(w, R)
    upper(w, R)
    streets(w)


def down(side, i, j, r, k, l, r2, fov=88):
    d, a, _b = block(SIDES[side], i, j)
    e, _a, _b2 = block(SIDES[side], k, l)
    return {"pos": (d * r).tolist(), "target": (e * r2).tolist(), "fov": fov, "up": d.tolist()}


def drive(n, k, off, ahead=9, fov=88):
    P = roads()[n]
    go = W.unit(P[(k + 1) % 150] - P[k - 1])
    up = W.unit(P[k])
    side = np.cross(go, up)
    return {"pos": (P[k] + side * off[0] + up * off[1]).tolist(), "target": P[(k + ahead) % 150].tolist(), "fov": fov, "up": up.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "street": down(0, 1.5, -0.6, 500, 1.5, 3.4, 560, 92),
    "roofs": down(2, 0.5, 0.5, 760, 2.6, 2.6, 700, 90),
    "road": drive(0, 20, (0, 30)),
    "between": drive(1, 60, (170, 20), 14, 92),
}
PARTS = {"nucleus": "Castle", "membrane": "CityLights", "cytoplasm": ("Goingup", "streams"), "sky": "Downtown"}
FLORA = [
    {"species": "DragonTree", "element": "Mass", "count": 5, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 7, "cap": 10, "sites": W.WATER, "scale": 1.5},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swift", "Charge", 6), ("Beetle", "Mass", 5), ("Silkmoth", "Time", 4), ("Dragonfly", "Space", 5), ("Glasscud", "Space", 3))]
HIVES = []
