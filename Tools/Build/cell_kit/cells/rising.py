"""A lump of dough an hour after it was left in the warm.

Somebody in there is eating the sugar and breathing out. Every breath is a bubble, the bubbles have grown until they lean on one another, and the
dough between them has been pulled out into straps and skins. Where a skin got too thin it tore, and now there is a window from one room to the next.
The yeast sits on the straps, budding: a mother, a daughter on her shoulder, and a granddaughter on hers.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "rising"
SEED = 967
NAME = "Rising"
DESCRIPTION = "A lump of dough left in the warm. Its bubbles have swollen until they press on one another, and every room has windows torn through to the next. Go in at any window, pick another one, and keep going until you meet the core."
ORIGIN = {
    "maker": "yeast, eating the sugar in a lump of dough and breathing out",
    "today": "a crowd of creatures lives in a cell without changing its shape",
    "needs": "a creature whose breath pushes the walls apart, so a well fed cell grows new rooms",
}
YEAST, SKIN, STRAP = W.TEAMS
ROOMS, LOW, HIGH = 32, 580.0, 1040.0


def rooms():
    """Bubble middles, small near the core and large by the wall, settled until none is squashed flat."""
    rng = np.random.default_rng(SEED)
    d = rng.normal(size=(16000, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    cloud = d * (LOW + (HIGH - LOW) * rng.random((16000, 1)) ** 0.8)
    mid = cloud[:ROOMS].copy()
    for _ in range(14):
        near = ((cloud[:, None, :] - mid[None]) ** 2).sum(2).argmin(1)
        mid = np.array([cloud[near == i].mean(0) for i in range(ROOMS)])
    return mid


MIDDLES = rooms()


def swell():
    """How far each bubble has swollen: until it is well into its neighbours, or up against the core or the crust."""
    r = np.linalg.norm(MIDDLES, axis=1)
    gap = np.linalg.norm(MIDDLES[:, None] - MIDDLES[None], axis=2)
    np.fill_diagonal(gap, 1e9)
    near = np.sort(gap, axis=1)[:, :4].mean(1)
    most = np.minimum(r - 424, 1168 - r)                                  # not through the core, nor the crust
    size = np.minimum(near * 0.57, most)
    for _ in range(40):                                                   # a room with fewer than two ways out goes on swelling
        few = ((size[:, None] + size[None] - gap) > 26).sum(1) < 2
        size = np.where(few, np.minimum(size * 1.03, most), size)
    return size


SIZE = swell()


def windows():
    """Where two bubbles have run together: (one, the other, middle of the hole, the way through, how wide)."""
    out = []
    for i in range(ROOMS):
        for j in range(i):
            g = MIDDLES[j] - MIDDLES[i]
            d = np.linalg.norm(g)
            h = (d * d + SIZE[i] ** 2 - SIZE[j] ** 2) / (2 * d)
            if d < SIZE[i] + SIZE[j] and SIZE[i] ** 2 - h * h > 38 ** 2:
                out.append((i, j, MIDDLES[i] + g / d * h, g / d, math.sqrt(SIZE[i] ** 2 - h * h)))
    return out


HOLES = windows()


def ball(w, p, r, k, dom, scar=None):
    for i, o in enumerate(W.fibonacci(14)):
        if scar is not None and o @ scar > 0.72:
            continue
        x, _y = W.tangent_pair(o)
        w.plate(p + o * r * 0.90, o, x, (r * 0.80, r * 0.18, r * 0.80), W.BLUE if (i + k) % 13 == 0 else dom)


def bubble(w, i):
    """The skin of one bubble, stretched in hoops round its widest window, and gone wherever it has met another."""
    mid, r = MIDDLES[i], SIZE[i]
    mine = [(h[3] if h[0] == i else -h[3], h[4]) for h in HOLES if i in h[:2]]
    axis = max(mine, key=lambda m: m[1])[0] if mine else W.unit(mid)
    x, y = W.tangent_pair(axis)
    n = max(5, round(math.pi * r / 64))
    for m in range(n):
        a = math.pi * (m + 0.5) / n
        c = max(4, round(math.tau * r * math.sin(a) / 72))
        for j in range(c):
            q = math.tau * (j + 0.5 * (m % 2)) / c
            o = axis * math.cos(a) + (x * math.cos(q) + y * math.sin(q)) * math.sin(a)
            at = mid + o * r
            if not 424 < np.linalg.norm(at) < 1166:
                continue
            if any(k != i and np.linalg.norm(at - MIDDLES[k]) < SIZE[k] + 9 for k in range(ROOMS)):
                continue
            along = -x * math.sin(q) + y * math.cos(q)
            w.plate(at, o, along, (28, 4, math.tau * r * math.sin(a) / c * 0.93), W.BLUE if (m * 5 + j) % 11 == 0 else SKIN)


def build(w):
    rng = w.rng
    w.part = "skin"
    for i in range(ROOMS):
        bubble(w, i)
    w.part = "strap"                                                      # round every window the torn skin has drawn back into a thick rim
    seats = []
    for f, (i, j, at, g, r) in enumerate(HOLES):
        x, y = W.tangent_pair(g)
        n = max(8, round(math.tau * r / 40))
        for m in range(n):
            q = math.tau * m / n
            o = x * math.cos(q) + y * math.sin(q)
            for side in (-1, 1):
                out = W.unit(o + g * side * 0.9)
                w.plate(at + o * (r + 3) + g * side * 11, out, np.cross(g, o), (21, 12, math.tau * r / n * 0.97), W.BLUE if (m + f) % 9 == 0 else STRAP)
            if m % 4 == f % 4:
                seats.append((at + o * (r + 14), o))
    order = rng.permutation(len(seats))
    for k, i in enumerate(order[:90]):                                    # the yeast, in the thick dough behind the rims
        p, o = seats[i]
        c, r = p + o * 44, 40 + 10 * rng.random()
        for m in range(2 + k % 3):
            if not 470 < np.linalg.norm(c) < 1110:
                break
            nxt = W.unit(o + 0.55 * rng.normal(size=3))
            w.part = ("mother", "daughter", "bud", "bud")[m]
            ball(w, c, r, k + m, YEAST, nxt if m < 1 + k % 3 else None)
            c = c + nxt * r * 1.72
            r *= 0.74
            o = nxt
    for k in range(24):
        p, o = seats[order[-1 - k]]
        w.sow(p - o * 18, -o, (W.BED, W.LEDGE, W.CLIMB, W.BASKET)[k // 2 % 4])
    land.first(w, "bud", "daughter", "mother", "strap")
    room.open_starts(w)


def eye(p, q, fov=92, up=None):
    s = {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov}
    if up is not None:
        s["up"] = np.asarray(up, float).round(3).tolist()
    return s


_big = max(HOLES, key=lambda h: h[4])
_i, _j, _at, _g, _r = _big
_low = min(HOLES, key=lambda h: np.linalg.norm(h[2]) - h[4])
_out = int(np.argmax(np.linalg.norm(MIDDLES, axis=1)))
SHOTS = {
    "whole": eye(MIDDLES[_out], np.zeros(3), 108),
    "window": eye(_at - _g * (SIZE[_i] * 0.95), _at, 104),
    "through": eye(_at + _g * 20, _at + _g * 300 - W.unit(_at) * 160, 104),
    "by_core": eye(_low[2] - _low[3] * 120, _low[2] + _low[3] * 60, 104),
}
PARTS = {"nucleus": "Peel", "membrane": "Veins", "cytoplasm": ("Grain", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Charge"), ("Wisp", "Space"), ("Glasscud", "Time"), ("Isopod", "Mass"), ("Plume", "Time"))]
HIVES = []
