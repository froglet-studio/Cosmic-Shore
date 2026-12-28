"""Bark peeled off a dead trunk in sheets, and what the beetles wrote on the inside of it.

A mother bores one straight gallery and lays an egg at each step; every grub eats its own way out, never crossing
another, wider as it fattens, to a round room at the end. In a sheet the size of a harbour those are slots to fly.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "galleries"
SEED = 171
NAME = "Beetle Galleries"
DESCRIPTION = "Curled sheets of bark hang round the core, cut right through by the galleries of beetles. Run the straight mother gallery and peel off down any side tunnel."
ORIGIN = {
    "maker": "grubs that each ate one winding way through the living layer of a trunk, turning from every way already eaten",
    "today": "grazers eat the nearest mass and leave no pattern; bark is a stem's own prisms and goes when the stem withers",
    "needs": "a grazer that keeps a heading, steers from places already eaten, and widens its bite as it grows",
}
SHEETS = T.spread(12, 31, jitter=0.25)
TILE = 27.0


def engrave(rng, long, wide):
    """[(points, half width)] of every gallery on a sheet: the mother along x, the grubs away from her."""
    cuts = [(np.array([[x, 13 * math.sin(x / 120)] for x in np.linspace(-long * 0.40, long * 0.40, 60)]), np.full(60, 29.0))]
    eggs = np.linspace(-long * 0.36, long * 0.36, 7)
    for m in (-1, 1):
        for i, x in enumerate(eggs + 24 * m):
            fan = 1.05 * x / (long * 0.40)
            n = 46
            pts, a, p = [], math.pi / 2 - 0.35 * fan, np.array([x, m * 27.0])
            far = wide * (0.40 + 0.06 * math.sin(3 * i + m))
            for j in range(n):
                pts.append(p)
                a += (math.pi / 2 - fan - a) * 0.08 + 0.12 * math.sin(j * 0.45 + i * 1.7)
                p = p + np.array([math.cos(a), m * math.sin(a)]) * (far - 27) / n
            t = np.linspace(0, 1, n)
            cuts.append((np.array(pts), 10 + 11 * t + 17 * np.exp(-((t - 0.97) / 0.07) ** 2)))
    return cuts


def sheet(w, d, k, dom, rng):
    long, wide = (900, 820, 860)[(k // 3) % 3], (560, 620, 520)[(k // 3) % 3]
    r = (640, 860, 1010, 760)[k % 4]
    go = T.round_about(d, k * 2.4)
    tilt = 0.32 * math.sin(k * 1.9)
    s = np.cross(d, go)
    n0 = W.unit(d + s * tilt)
    s = np.cross(n0, go)
    R = 330 + 60 * (k % 3)                                          # it curls the way the trunk was round

    def lay(x, y, h=0.0):
        a = y / R
        edge = 26 * math.sin(x / 95 + k) * (abs(y) / (wide / 2)) ** 3
        n = n0 * math.cos(a) + s * math.sin(a)
        c = d * r - n0 * R + n * (R + h + edge) + go * x
        return c - n0 * (x / (long / 2)) ** 2 * (46 if k % 3 else -30), n
    cuts = engrave(rng, long, wide)
    pts = np.vstack([c for c, _ in cuts])
    half = np.concatenate([h for _, h in cuts])
    ragged = [rng.uniform(0, 6) for _ in range(4)]
    w.part = "bark"
    nx, ny = int(long / TILE), int(wide / TILE)
    for i in range(nx):
        for j in range(ny):
            x, y = (i + 0.5) * TILE - long / 2, (j + 0.5 * (i % 2)) * TILE - wide / 2
            if abs(x) > long / 2 - 24 - 22 * math.sin(y / 47 + ragged[0]) or abs(y) > wide / 2 - 16 - 18 * math.sin(x / 61 + ragged[1]):
                continue
            gap = np.linalg.norm(pts - (x, y), axis=1) - half
            if gap.min() < 9:
                continue
            ridge = 0.5 + 0.5 * math.sin(y / 17 + 1.6 * math.sin(x / 90 + ragged[2]))
            c, n = lay(x, y, 5 * ridge)
            w.plate(c, n, go, (TILE * 0.90, 5 + 8 * ridge, TILE * 0.92), dom if (3 * i + 5 * j) % 23 else W.BLUE)
    w.part = "lip"
    for g, (c, h) in enumerate(cuts):                                # packed dust along both walls
        for m in (-1, 1):
            t = np.gradient(c, axis=0)
            t /= np.linalg.norm(t, axis=1)[:, None]
            q = c + np.column_stack([-t[:, 1], t[:, 0]]) * (m * (h + 1.5))[:, None]
            q = q[(np.abs(q[:, 1]) < wide / 2 - 20)]
            if len(q) < 3:
                continue
            line = W.resample([lay(x, y, -6)[0] for x, y in q], 27)
            w.rod(line, 5, 9, 27, W.BLUE if g == 0 or g % 3 == 0 else dom, normal=n0)
        if g % 4 == 1:
            p, n = lay(*c[-1], -10)
            w.sow(p, -n, W.CLIMB)
        if g % 4 == 3:
            p, n = lay(c[-1][0] + 34, c[-1][1], 16)
            w.sow(p, n, W.LEDGE)
    if k % 2 == 0:                                                   # a grub still in its room
        w.part = "grub"
        c = cuts[3][0][-1]
        for j in range(6):
            a = -1.2 + 0.48 * j
            p, n = lay(c[0] + 15 * math.cos(a), c[1] + 15 * math.sin(a), 0)
            w.add(p, W.frame(go * -math.sin(a) + s * math.cos(a), n), (13 - abs(j - 2.5) * 1.6, 13 - abs(j - 2.5) * 1.6, 6), W.BLUE)


def floor(w):
    """The core is the bare trunk: long grain, with the same writing left on it as shallow ridges."""
    axis = W.unit(np.array([0.3, 0.9, 0.3]))
    x, y = W.tangent_pair(axis)
    w.part = "grain"
    n = 26
    for i in range(n):
        a0 = i * math.tau / n
        z = np.linspace(-0.93, 0.93, 26)
        P = []
        for t in z:
            a = a0 + 0.07 * math.sin(6 * t + i) + 0.10 * math.sin(3 * t)
            P.append(W.unit(axis * t + (x * math.cos(a) + y * math.sin(a)) * math.sqrt(1 - t * t)) * (440 + 5 * (i % 2)))
        for a, b, j in zip(P[:-1], P[1:], range(25)):
            if (i * 7 + j * 3) % 10 < 3:
                continue
            w.add((a + b) / 2, W.frame(b - a, a), (22 * math.sqrt(max(0.1, 1 - z[j] ** 2)), 6, np.linalg.norm(b - a) * 0.90), W.TEAMS[(i // 3 + j // 5) % 3] if (i + j) % 6 else W.BLUE)
            if (i * 7 + j * 3) % 41 == 4:
                w.sow(b * 451 / np.linalg.norm(b), b, W.BED)


def build(w):
    for k, d in enumerate(SHEETS):
        sheet(w, d, k, W.TEAMS[k % 3], w.rng)
    floor(w)


A = SHEETS[2]
GA = T.round_about(A, 2 * 2.4)
SA = np.cross(A, GA)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "writing": {"pos": (A * 480 + SA * 60).tolist(), "target": (A * 1000).tolist(), "fov": 86},
    "mother": {"pos": (A * 1060 - GA * 420).tolist(), "target": (A * 990 + GA * 100).tolist(), "fov": 80},
    "between": {"pos": (W.unit(A + SHEETS[int(np.argsort(-(SHEETS @ A))[1])]) * 800 + GA * 250).tolist(), "target": (A * 700 - GA * 200).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Holdstillsir", "membrane": "Antcity", "cytoplasm": ("Haunting", "clumps"), "sky": "Hollowtree"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 18, "cap": 26, "sites": W.LEDGE, "scale": 1.4},
    {"species": "ShelfStair", "element": "Time", "count": 12, "cap": 18, "sites": W.LEDGE, "scale": 1.0},
    {"species": "MapLichen", "element": "Time", "count": 14, "cap": 26, "sites": W.BED, "scale": 1.6},
    {"species": "GlowThreads", "element": "Time", "count": 14, "cap": 20, "sites": W.CLIMB, "scale": 1.1},
    {"species": "StarMoss", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.6},
    {"species": "Saxifrage", "element": "Charge", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Mass"), ("Beetle", "Space"), ("Beetle", "Charge"), ("Ant", "Time"), ("PeacockSpider", "Space"))]
HIVES = []
