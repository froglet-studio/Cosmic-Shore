"""The docks: great cranes striding over the quays, stacks of boxes in every colour, and a ship under each crane half unloaded.

A box is four walls and a roof, open at its ends, so a stack is a honeycomb of short tunnels. The cranes are open frames with a boom that
reaches out over the ship, a cab, and a box on its way across on four cables.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "docks"
SEED = 557
NAME = "The Docks"
DESCRIPTION = "Giant cranes stand over ships stacked with boxes, and every box is open at both ends. Thread the stacks, race down the boom of a crane, and pass under a load on its way across."
ORIGIN = {
    "maker": "a creature that sorts what others leave lying about, and stacks it by size",
    "today": "what a creature drops stays where it fell (ECOSYSTEM 41.3.3)",
    "needs": "something that carries without eating",
}
F = W.frame([0.28, 0.90, 0.33], [0.94, -0.18, -0.29])
SPOTS = [F @ W.unit(v) for v in ((1, 0.15, 0.1), (-0.2, 1, 0.12), (0.1, -0.12, 1), (-1, -0.1, 0.18), (0.14, -1, -0.1), (-0.1, 0.1, -1))]
BL, BW, BH = 74.0, 36.0, 34.0


def fr(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    e = 0.7 * k
    go = a * math.cos(e) + b * math.sin(e)                       # the ship lies along go
    return d, go, np.cross(d, go)


def box(w, c, up, go, team, trim=None):
    """Open at both ends: a floor is the roof of the one below, so only the lowest has its own."""
    x = np.cross(up, go)
    w.part = "box"
    for s in (-1, 1):
        w.plate(c + x * s * (BW / 2 - 3), x, go, (BH - 9, 6, BL - 5), team)
    w.plate(c + up * (BH / 2 - 3), up, go, (BW - 2, 6, BL - 5), team if trim is None else trim)


def ship(w, k):
    d, go, x = fr(k)
    A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    base = 478.0
    L, half = 430.0, 62.0

    def beam(f):
        return half * (1 - max(0, abs(f) - 0.45) ** 2 * (2.9 if f > 0 else 1.2))

    def at(f, s, h):
        c = d * base + go * f * L / 2 + x * s
        return W.unit(c) * (np.linalg.norm(c) * 0.35 + 0.65 * base + h)
    n = 11
    w.part = "hull"
    for i in range(n):
        f0, f1 = 2 * i / n - 1, 2 * (i + 1) / n - 1
        for s in (-1, 1):
            for q in range(3):
                g0, g1 = 0.74 + 0.13 * q, 0.74 + 0.13 * (q + 1)
                p = [at(f, s * beam(f) * g, h) for f, g, h in ((f0, g0, 24 * q), (f1, g0, 24 * q), (f1, g1, 24 * (q + 1)), (f0, g1, 24 * (q + 1)))]
                ln = (p[1] + p[2] - p[0] - p[3]) / 2
                hi = (p[3] + p[2] - p[0] - p[1]) / 2
                w.plate(sum(p) / 4, np.cross(ln, hi), ln, (np.linalg.norm(hi) * 0.93, 7, np.linalg.norm(ln) * 0.95), A if q else W.BLUE)
        w.plate(at((f0 + f1) / 2, 0, -2), d, go, (beam((f0 + f1) / 2) * 1.36, 7, L / n * 0.94), W.BLUE)
    w.part = "bridge"                                            # the house at the stern, five decks and a funnel
    for q in range(5):
        p = at(-0.80, 0, 78 + 27 * q)
        up = W.unit(p)
        wd = 88 - 6 * q + (34 if q == 4 else 0)
        for s in (-1, 1):
            w.plate(p + go * s * 21, go, x, (13, 6, wd * 0.95), C if q % 2 else W.BLUE)
            w.plate(p + x * s * wd / 2, x, go, (22, 6, 40), C)
        w.plate(p + up * 14, up, x, (46, 5, wd), C)
    for i in range(6):
        e = math.tau * (i + 0.5) / 6
        v = go * math.cos(e) + x * math.sin(e)
        w.plate(at(-0.92, 0, 118) + v * 14 - go * 6, v, d, (15, 6, 58), B)
    rng = np.random.default_rng(SEED + k)
    for i in range(4):                                           # the cargo, higher where the crane has not been
        f = -0.46 + 0.36 * i
        tall = (4, 3, 2, 3)[i] if k % 2 else (3, 4, 3, 2)[i]
        for j in range(3):
            for q in range(max(1, tall - (j == 1) * int(rng.integers(0, 2)))):
                c = at(f, (j - 1) * (BW + 2), 34 + BH * q + BH / 2)
                box(w, c, W.unit(c), go, W.TEAMS[int(rng.integers(3)) % 2])
    w.sow(at(-0.80, 0, 232), d, W.BASKET)
    return base


def lattice(w, p0, p1, side, size, team, step=46):
    """An open box girder from p0 to p1: four rails and a zigzag on two faces."""
    L = np.linalg.norm(p1 - p0)
    go = (p1 - p0) / L
    side = W.unit(side - go * (side @ go))
    up = np.cross(go, side)
    n = max(1, round(L / step))
    for i in range(n):
        for s in (-1, 1):
            for u in (-1, 1):
                w.plate(p0 + go * L * (i + 0.5) / n + side * s * size + up * u * size, side * s, go, (9, 8, L / n * 0.95), team)
            a = p0 + go * L * i / n + side * s * size + up * size * (1 if i % 2 else -1) * 0.8
            b = p0 + go * L * (i + 1) / n + side * s * size - up * size * (1 if i % 2 else -1) * 0.8
            w.plate((a + b) / 2, side, b - a, (5, 5, np.linalg.norm(b - a) * 0.82), W.BLUE)


def crane(w, k):
    d, go, x = fr(k)
    A, B, C = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3], W.TEAMS[k % 3]
    o = d * 466 + x * 196 - go * 24                              # on the quay, beside the ship

    def at(f, s, z):
        return o + go * f + x * s + d * z
    w.part = "crane"
    H = 372
    for f in (-86, 86):
        for s in (-46, 60):
            lattice(w, at(f * 1.12, s, 6), at(f * 0.86, s * 0.7, H), go, 13, A)
        w.plate(at(f, 7, 118), go, x, (17, 12, 100), A)
        w.plate(at(f * 0.9, 7, 262), go, x, (15, 12, 82), A)
    for s in (-46, 60):
        for z in (150, H - 12):
            lattice(w, at(-80, s * 0.8, z), at(80, s * 0.8, z), d, 10, A)
    w.part = "boom"                                              # out over the ship and back over the quay
    for f in (-34, 34):
        lattice(w, at(f, 160, H + 24), at(f, -352, H + 24), go, 13, B)
    for q in range(7):
        w.plate(at(0, 140 - 78 * q, H + 40), d, go, (9, 7, 54), W.BLUE)
    w.part = "mast"
    top = at(0, 20, H + 158)
    for f in (-1, 1):
        w.rod([at(f * 52, 20, H + 36), top + go * f * 8], 14, 12, 42, A)
        w.rod([top, at(f * 34, -190, H + 40)], 7, 6, 44, W.BLUE)
        w.rod([top, at(f * 34, -340, H + 40)], 7, 6, 44, W.BLUE)
        w.rod([top, at(f * 34, 150, H + 40)], 7, 6, 44, W.BLUE)
    w.part = "trolley"                                           # the load, on its way
    s = (-196, -120, -250, -60, -170, -290)[k]
    h = (120, 200, 60, 150, 230, 100)[k]
    w.plate(at(0, s, H + 4), d, go, (46, 10, 82), C)
    for f in (-1, 1):
        for t in (-1, 1):
            w.rod([at(f * 32, s + t * 14, H - 4), at(f * 30, s + t * 14, H - h)], 4, 4, 36, W.BLUE)
    w.plate(at(0, s, H - h - 6), d, go, (BW, 8, BL), W.BLUE)
    box(w, at(0, s, H - h - 32), d, go, C, B)
    w.part = "cab"
    for q in (-1, 1):
        w.plate(at(58, s + q * 15, H - 16), x, go, (26, 5, 32), B)
        w.plate(at(58 + q * 17, s, H - 16), go, x, (26, 5, 28), W.BLUE)
    w.sow(at(110, 60, 120), go, W.CLIMB)
    w.sow(at(-110, 60, 60), -go, W.LEDGE)


def yard(w, k):
    """Behind each crane the boxes wait in rows, with lanes between just wide enough."""
    d, go, x = fr(k)
    rng = np.random.default_rng(SEED * 3 + k)
    for r in range(2):
        for i in range(4):
            c0 = d * 470 + x * (342 + 74 * r) + go * ((i - 1.5) * (BL + 5) - 20)
            up = W.unit(c0)
            g = W.unit(go - up * (go @ up))
            tall = int(rng.integers(1, 6))
            for q in range(tall):
                box(w, up * (470 + BH * (q + 0.5)), up, g, W.TEAMS[int(rng.integers(3)) % 2])
            if i == 1 and r == 0:
                w.sow(up * (474 + BH * tall), up, W.BASKET)


def ground(w):
    """The quays, in long slabs with a kerb at the water, and swell on the water itself."""
    room = detail.Room(w)
    P = [fr(k) for k in range(6)]
    S = np.array(SPOTS)
    for i, p in enumerate(W.fibonacci(940)):
        k = int(np.argmax(S @ p))
        d, go, x = P[k]
        s, f = p @ x * 460, p @ go * 460
        g = W.unit(go - p * (go @ p))
        if not room.free(p * 455, 15, 1):
            continue
        if s < 88 and abs(f) < 290:                              # water
            if (int((s + 600) / 30)) % 2:
                w.part = "swell"
                h = math.sin(f / 26 + s / 60)
                w.plate(p * (454 + 4 * h), W.unit(p + g * 0.30 * math.cos(f / 26 + s / 60)), np.cross(p, g), (20, 5, 40), W.BLUE)
        else:
            w.part = "quay"
            w.plate(p * 455, p, g, (30, 6, 38), W.TEAMS[k % 3] if int((s + 600) / 62) % 2 else W.BLUE)
    for k in range(6):
        d, go, x = P[k]
        w.part = "bollard"
        for i in range(6):
            c = W.unit(d * 460 + x * 104 + go * (i - 2.5) * 74) * 466
            for q in range(4):
                e = math.tau * q / 4
                v = go * math.cos(e) + x * math.sin(e)
                w.plate(c + v * 7, v, d, (12, 5, 20), W.TEAMS[(k + 1) % 3])
        w.sow(W.unit(d * 460 - x * 190 + go * 60) * 462, d, W.WATER)
        w.sow(W.unit(d * 460 + x * 280 + go * 190) * 462, d, W.BED)


def harbour(w):
    """The water they all stand in, in long rolling roads, and the gulls that live on what is dropped."""
    e = setting.Empty(w, np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866]), 400)
    way = lambda p: np.cross(SPOTS[1], p) + 240 * SPOTS[1] * math.sin(p @ SPOTS[0] / 260)
    for k, L in enumerate(e.lines(17, way, 900, 135, 360)):
        setting.swell(w, L, W.unit, W.TEAMS[0], W.BLUE, 6, 24, 300)
    e.see()
    for k, p in enumerate(e.places(60, 74, 165)):
        w.part = "gull"
        go = W.unit(way(p) + 260 * W.unit(p) * math.sin(2.4 * k))
        setting.gull(w, p, go, W.unit(W.unit(p) + 0.5 * np.cross(go, p) / np.linalg.norm(p) * math.sin(1.7 * k)), 88 + 30 * (k % 3), W.BLUE, W.TEAMS[1])



def build(w):
    for k in range(6):
        ship(w, k)
        crane(w, k)
        yard(w, k)
    ground(w)
    harbour(w)
    gold, iron = W.TEAMS[2], W.TEAMS[1]
    detail.paint(w, crane=gold, boom=gold, mast=gold, cab=gold, trolley=gold, quay=gold, hull=iron, bridge=iron, bollard=iron)


def shot(k, f, s, z, f2, s2, z2, fov=86):
    d, go, x = fr(k)
    q = lambda f, s, z: d * (466 + z) + go * f + x * s
    return {"pos": q(f, s, z).tolist(), "target": q(f2, s2, z2).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "crane": shot(0, 480, -120, 240, -20, 60, 210, 76),
    "boom": shot(1, -24, 380, 396, -24, -200, 380, 96),
    "ship": shot(2, 330, -170, 200, -60, 0, 70, 88),
    "stack": shot(3, 230, 360, 90, -100, 360, 70, 96),
}
PARTS = {"nucleus": "Trawler", "membrane": "Arkworks", "cytoplasm": ("Quayside", "layers"), "sky": "Downtown"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gull", "Space", 6), ("Crab", "Mass", 5), ("Swift", "Charge", 4), ("Swallow", "Time", 4))]
HIVES = []
