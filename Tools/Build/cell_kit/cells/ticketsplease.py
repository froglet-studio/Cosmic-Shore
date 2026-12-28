"""The spleen: a long wall of upright staves with narrow slits, red blood cells squeezing through one at a time, and the old ones being taken aside.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "ticketsplease"
SEED = 2111
NAME = "You Will Have to Breathe In, Love"
DESCRIPTION = "Nobody is quite sure what the spleen is for. This is what it is for. There is a wall, made of planks, with gaps between, and every red blood cell in you has to get through one of the gaps about twice a day. The gap is a third as wide as they are. The young ones go through like a letter through a door. The core is a cell of a hundred and twenty days, and it has gone in as far as the middle, and it is thinking about it. If you are a bit stiff you do not get through, and there is somebody on the other side with a chair and a blanket who has been expecting you. They keep the iron. Fly at a gap, sideways. It has been a very long way, twice round the world and never once sat down. You will have to breathe in, love. That is it. Nearly."
ORIGIN = {
    "maker": "an organ that you can manage without, and it knows that people say so",
    "today": "two million of them this second, and the same again the next",
    "needs": "a fence to go through sideways, with a crowd on one side of it and an old friend on the other",
}
STAVE, CELL, KEEPER = W.TEAMS
N = W.unit([0.93, 0.05, -0.36])                                              # the way through the wall
UP = np.array([0.0, 1.0, 0.0])
V = W.unit(UP - N * float(UP @ N))
U = np.cross(V, N)


def ok(p, lo=446, hi=1145):
    return lo < np.linalg.norm(p) < hi


def at(u, v, n):
    return U * u + V * v + N * n


def wall(w):
    """The wall: upright staves, thick in the middle and pointed at the ends, with hoops tied round them like a barrel's, bowed a little."""
    for i in range(-8, 9):
        u = i * 128.0 + 64 * 0
        for j in range(-13, 14):
            v = j * 82.0 + 41 * (i % 2)
            bow = -0.00022 * (u * u + v * v)
            wide = 78 * (1 - 0.45 * abs(math.sin(math.pi * (j + 13) / 13)) ** 4)
            for s in (-1, 1):
                p = at(u, v, bow + s * 24)
                if ok(p):
                    w.part = "stave"
                    w.plate(p, N * s + U * 0.00044 * u, V, (wide, 16, 78), W.BLUE if j % 7 == 0 else STAVE)
    for k in (-3, -1, 1, 3):
        for i in range(-17, 18):
            u = i * 64.0
            v = k * 230.0 + 20 * math.sin(u / 170)
            p = at(u, v, -0.00022 * (u * u + v * v) + 74)
            if ok(p):
                w.part = "hoop"
                w.plate(p, N, U, (24, 26, 60), W.BLUE)


def disc(w, c, n, r, colour, part, squeeze=1.0, long=None):
    """A red blood cell: a round cushion with a dimple in each side, or one pulled thin on its way through a gap."""
    a, b = W.tangent_pair(n) if long is None else (long, np.cross(n, long))
    for ring, (t, h, m) in enumerate(((1.0, 0.0, 14), (0.80, 0.30, 12), (0.48, 0.20, 7), (0.10, 0.12, 1))):
        for s in ((1,) if ring == 0 else (-1, 1)):
            for j in range(m):
                f = math.tau * (j + 0.5 * (ring % 2)) / m
                d = a * math.cos(f) / squeeze + b * math.sin(f) * squeeze
                p = c + d * r * t + n * s * h * r
                if not ok(p):
                    continue
                o = W.unit(W.unit(d) + n * s * (0 if ring == 0 else 1.1 if ring == 1 else 6))
                w.part = part
                w.plate(p, o, np.cross(n, d), (r * (0.38 if ring < 2 else 0.36), 14, math.tau * r * max(t, 0.18) / max(m, 5) * 0.88), W.BLUE if ring == 3 else colour)


def crowd(w):
    """The queue on one side, tumbling; those in the gaps, pulled thin; the young ones away on the other."""
    rng = np.random.default_rng(SEED)
    put = []
    for t in range(6000):
        if len(put) > 27:
            break
        u, v = rng.uniform(-820, 820), rng.uniform(-820, 820)
        n = rng.uniform(-820, -190) if len(put) < 19 else rng.uniform(230, 800)
        c = at(u, v, n - 0.00022 * (u * u + v * v))
        if not 560 < np.linalg.norm(c) < 1040 or any(np.linalg.norm(c - q) < 235 for q in put):
            continue
        if n > 0 and (u + 420) ** 2 + (v - 380) ** 2 < 330 ** 2:
            continue
        put.append(c)
        disc(w, c, W.unit(rng.normal(size=3)), 98, CELL, "cell")
    for i, v in ((-5, 260), (4, 420), (6, -180), (-3, -560), (3, -480), (-6, -160)):
        u = i * 128.0 + 64
        c = at(u, v, -0.00022 * (u * u + v * v))
        disc(w, c, U, 100, CELL, "going", 0.72, N)


def keepers(w):
    """Whoever is on the other side: two big soft cells with long arms round the ones that did not get any further, and grains of iron in them."""
    rng = np.random.default_rng(SEED + 1)
    for c0, look in ((at(-430, 390, 520), at(0, 0, 0)), (at(420, -380, 620), at(0, -200, 0))):
        for i, d in enumerate(W.fibonacci(110)):
            r = 175 * (1 + 0.16 * math.sin(4 * d[0] + 3 * d[1]) + 0.12 * math.sin(5 * d[2]))
            p = c0 + d * r
            if float(d @ W.unit(np.array([0, 0.1, 1.0]))) > 0.62 or not ok(p):
                continue
            w.part = "keeper"
            w.plate(p, d, W.tangent_pair(d)[0], (54, 15, 54), W.BLUE if i % 10 == 0 else KEEPER)
        for i in range(16):                                                  # the iron, kept
            p = c0 + rng.normal(size=3) * 55
            if ok(p):
                w.part = "iron"
                w.plate(p, rng.normal(size=3), rng.normal(size=3), (34, 30, 38), CELL)
        for k in range(7):
            f = math.tau * k / 7
            g = W.unit(W.unit(look - c0) * 0.5 + U * math.cos(f) + V * math.sin(f))
            q = c0 + g * 185
            bend = W.unit(rng.normal(size=3))
            for i in range(7):
                g = W.unit(g + bend * 0.20 - N * 0.06)
                z = 52 - 5.5 * i
                p = q + g * 34
                if ok(p):
                    w.part = "arm"
                    w.plate(p, W.unit(np.cross(g, bend)), g, (z, z * 0.6, 62), KEEPER)
                q = q + g * 66


def build(w):
    wall(w)
    crowd(w)
    keepers(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "going", "keeper", "iron", "cell", "stave", "hoop", "arm")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(560, 260, -900), at(-60, -30, 120), 112),
    "edge": eye(at(-1060, 240, 60), at(0, 0, 0), 108),
    "after": eye(at(260, 330, 980), at(-160, 40, 100), 108),
    "gap": eye(at(-500, 260, -420), at(-560, 240, 400), 96),
}
PARTS = {"nucleus": "Cupid", "membrane": "Ranuptheclock", "cytoplasm": ("Fare", "streams"), "sky": "Eggtimers"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 3), ("Koi", "Time", 4), ("Hippo", "Mass", 1), ("Crab", "Charge", 3))]
HIVES = []
