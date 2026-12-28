"""Badlands: a crowd of banded stone spires, each kept standing by the hard cap on its head.

The same beds run level through every spire, so the colours line up from one to the next right across the valley, and where a bed is soft
all of them are pinched in at once. Between them the ground is gullied, every gully joining a bigger one on its way to the wash.
"""
import math

import numpy as np

import land
import world as W

KEY = "hoodoos"
SEED = 401
NAME = "Badlands"
DESCRIPTION = "Banded spires stand in rows, each under its own hard cap, with every colour at the same height on them all. Weave the rows, and duck the windows in the fins."
ORIGIN = {
    "maker": "rain, or anything that eats soft beds faster than hard ones and cannot eat what a hard lid covers",
    "today": "grazers eat all mass alike, and nothing shelters what is below it (ECOSYSTEM 41.3.3)",
    "needs": "mass of two hardnesses, and a grazer that comes only from above",
}
#        top of each bed, how far it stands out, its colour
BEDS = [(505, 1.22, 2), (545, 0.98, 0), (592, 1.14, 1), (632, 0.80, 2), (684, 1.08, 0), (726, 0.78, 1), (782, 1.06, 2), (826, 0.74, 0), (884, 1.00, 1), (930, 0.72, 2), (990, 0.94, 0)]


def wash():
    """The dry river everything drains to: a line round the ball that wanders."""
    fr = W.frame([0.5, 0.62, -0.6], [0.7, -0.7, 0.1])
    t = np.linspace(0, math.tau, 500, endpoint=False)
    b = math.pi / 2 + 0.42 * np.sin(2 * t) + 0.16 * np.sin(5 * t + 1)
    return (fr @ np.array([np.sin(b) * np.cos(t), np.sin(b) * np.sin(t), np.cos(b)])).T


def rows():
    """Spires stand in rows that run down to the wash, as the ridges they were cut from did."""
    R = wash()
    rng = np.random.default_rng(SEED)
    out = []
    n = 21
    for k in range(n):
        i = int(500 * (k + 0.3 * rng.random()) / n)
        p, q = R[i], R[(i + 3) % 500]
        for s in (-1, 1):
            way = W.unit(np.cross(p, q - p)) * s
            bend = rng.uniform(-0.5, 0.5)
            g, m = 0.19 + 0.05 * rng.random(), 0
            while g < 1.25:
                h = way * math.cos(bend * g) + np.cross(p, way) * math.sin(bend * g)
                d = p * math.cos(g) + h * math.sin(g)
                away = np.arccos(np.clip(R @ d, -1, 1)).min()
                if away < 0.17 or (away < g - 0.22):
                    if away < g - 0.22:
                        break
                if all(d @ e[0] < math.cos(0.128 + 0.022 * (e[1] > 760)) for e in out):
                    tall = 590 + 480 * min(1, (away - 0.12) / 0.75) * rng.uniform(0.62, 1.05)
                    out.append((d, tall, W.unit(np.cross(d, np.cross(h, d))), m))
                    m += 1
                g += rng.uniform(0.145, 0.185)
    return out


def spire(w, d, top, along, k):
    rng = np.random.default_rng(SEED + 7 * k)
    x, y = along, np.cross(d, along)
    base = 0.047 + 0.012 * rng.random()
    lo = 456.0
    w.part = "spire"
    turn = rng.uniform(0, math.tau)
    lean = 0.035 * rng.normal(size=2)
    for t, (hi, out, team) in enumerate(BEDS):
        if lo > top - 14:
            break
        hi = min(hi, top)
        f = (lo - 456) / (top - 440)
        R = max(9.0, base * 560 * (1.18 - 0.62 * f ** 0.8) * out)
        m = 6
        mid = W.unit(d + (x * lean[0] + y * lean[1]) * f)
        for q in range(m):
            g = turn + 0.25 * t + math.tau * q / m
            o = x * math.cos(g) + y * math.sin(g)
            o = W.unit(o - mid * (o @ mid))
            rr = R * (1 + 0.10 * math.sin(3 * g + k))
            w.plate(mid * (lo + hi) / 2 + o * rr, o, mid, (2 * rr * math.tan(math.pi / m) * 0.95, 8, (hi - lo) * 0.93), W.TEAMS[team])
        lo = hi
    mid = W.unit(d + (x * lean[0] + y * lean[1]))
    w.part = "cap"
    R = 38 + 12 * rng.random()
    tip = W.unit(mid + 0.16 * rng.normal(size=3))
    u, v = W.tangent_pair(tip)
    c = mid * (lo + 11)
    w.plate(c + tip * 5, tip, u * math.cos(turn) + v * math.sin(turn), (R * 0.84, 15, R * 0.84), W.BLUE)
    for q in range(6):
        g = math.tau * q / 6 + turn
        o = u * math.cos(g) + v * math.sin(g)
        w.plate(c + o * R * 0.88, W.unit(tip + 0.12 * o), np.cross(tip, o), (R * 0.50, 13, R * 0.72), W.BLUE)
    if k % 4 == 0:
        w.sow(c + tip * 11, tip, (W.LEDGE, W.BASKET)[k % 2])
    return lo


def fins(w, S):
    """Where a ridge is not yet cut through, a wall of the same beds joins two spires, with a window low in it."""
    w.part = "fin"
    done = set()
    for a in range(len(S)):
        if a % 2:
            continue
        d, top, _al, _m = S[a]
        near = sorted((np.arccos(np.clip(d @ S[b][0], -1, 1)), b) for b in range(len(S)) if b != a)[0]
        if near[0] > 0.24 or (near[1], a) in done:
            continue
        done.add((a, near[1]))
        e, top2 = S[near[1]][0], S[near[1]][1]
        tall = min(top, top2) * 0.93
        lo = 456.0
        for t, (hi, out, team) in enumerate(BEDS):
            if hi > tall:
                break
            f = ((lo + hi) / 2 - 456) / (min(top, top2) - 440)
            gap = near[0] * (lo + hi) / 2 - 2 * 36 * (1.18 - 0.62 * f ** 0.8) * out       # what the two spires leave between them
            if gap < 14:
                lo = hi
                continue
            for q in range(2):
                if 1 <= t <= 3:
                    continue                                     # the window
                f = 0.5 + (q - 0.5) * 0.5 * gap / (near[0] * (lo + hi) / 2)
                m = W.unit(d * (1 - f) + e * f)
                run = W.unit(e - d)
                n = np.cross(m, run)
                w.plate(m * (lo + hi) / 2, n, run, ((hi - lo) * 0.93, 17 * out, gap * 0.47), W.TEAMS[team])
            lo = hi


def ground(w, S):
    """Gullies: a tree of them from every part of the land down to the wash, and the wash itself in braids."""
    V, _F = land.ball()
    R = wash()
    far = np.arccos(np.clip(V @ R.T, -1, 1)).min(1)
    rough = land.noise(SEED + 1, 7.0)(V) * 0.085 + land.noise(SEED + 2, 17.0)(V) * 0.030
    w.part = "gully"
    for j in range(17):
        for run in land.lines(far + rough * np.minimum(1, far / 0.25), 0.075 + 0.079 * j):
            if land.span(run) < 0.14:
                continue
            C, G, L = land.even(run, max(3, round(land.span(run) * 446 / 44)))
            for k, (c, g, l) in enumerate(zip(C, G, L)):
                side = np.cross(c, g)
                w.plate(c * (446 + 5 * (j % 2)), W.unit(c + side * (0.42 if j % 2 else -0.42)), g, (30, 5, l * 446 * 0.93), W.TEAMS[(2, 0, 1)[(j // 2) % 3]] if j else W.BLUE)
                if (k * 3 + 5 * j) % 43 == 0:
                    w.sow(c * 455, c, W.BED if j % 3 else W.CLIMB)
    w.part = "wash"
    for s in (-1, 0, 1):
        pts = []
        for i in range(0, 500, 4):
            p, q = R[i], R[(i + 2) % 500]
            x = W.unit(np.cross(p, q - p))
            pts.append(W.unit(p + x * (0.030 * s + 0.016 * math.sin(i * 0.16 + 2 * s))) * 444)
            if i % 60 == 20 and s == 0:
                w.sow(p * 450, p, W.WATER)
        w.rod(np.array(pts), 9, 5, 34, W.BLUE, normal=lambda c: c, closed=True)


def build(w):
    S = rows()
    for k, (d, top, along, _m) in enumerate(S):
        spire(w, d, top, along, k)
    fins(w, S)
    ground(w, S)
    land.first(w, "fin", "cap", "spire")


def down(i, r, j, r2, side=0.0, fov=88):
    R = wash()
    p = R[i % 500]
    x = W.unit(np.cross(p, R[(i + 3) % 500] - p))
    a = W.unit(p + x * side) * r
    return {"pos": a.tolist(), "target": (R[j % 500] * r2).tolist(), "fov": fov, "up": W.unit(a).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "wash": down(60, 560, 95, 590),
    "rows": down(210, 700, 235, 640, 0.45),
    "among": down(330, 640, 365, 620, -0.5, 92),
    "over": down(420, 1050, 455, 640, 0.3, 84),
}
PARTS = {"nucleus": "Stonecircle", "membrane": "Strata", "cytoplasm": ("Drought", "pillars"), "sky": "Mindyourheads"}
FLORA = [
    {"species": "JoshuaTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "PricklyPear", "element": "Charge", "count": 8, "cap": 11, "sites": W.BED, "scale": 0.6},
    {"species": "RockJasmine", "element": "Time", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 1.3},
    {"species": "Marram", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Moloch", "Mass", 4), ("Cobra", "Charge", 3), ("Swift", "Time", 5), ("Fennec", "Space", 4), ("Scarab", "Mass", 4), ("Sidewinder", "Time", 3))]
HIVES = []
