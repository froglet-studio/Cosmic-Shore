"""A library with no walls but its shelves: six long cases that curve round the ball, a gallery to each, and the books let out to fly.

A case is two rows of spines back to back on their boards, with gaps where books are out. The missing ones are above, open, beating their
covers, in flocks that keep to one colour. Ladders lean at the gaps. Loose pages blow down the aisles.
"""
import functools
import math

import numpy as np

import detail
import world as W

KEY = "stacks"
SEED = 397
NAME = "The Stacks"
DESCRIPTION = "Bookcases seven shelves high curve away on both sides and the books that are missing from them are flying overhead. Fly the aisles, slip through an empty shelf, and join a flock."
ORIGIN = {
    "maker": "leaf-winged creatures that roost packed side by side, spine out, and leave a gap when they fly",
    "today": "nothing in a cell roosts, and a creature's place is taken as soon as it leaves (ECOSYSTEM 41.3.3)",
    "needs": "a creature that comes back to the same place, between the same two neighbours",
}
F = W.frame([0.30, 0.72, 0.62], [0.94, -0.12, -0.32])
#        the axis each case runs round, how far off the middle line, from, to
CASES = [(0, 0.33, 0.15, 2.75), (0, -0.33, 0.55, 3.0), (0, 0.33, 3.45, 5.95), (0, -0.33, 3.6, 6.0), (0, 0.98, 0.2, 2.5), (0, 0.98, 3.3, 5.6), (0, -0.98, 1.6, 3.9), (0, -0.98, 4.7, 7.0)]
SHELVES, LOW, RISE = 6, 470.0, 62.0


def at(lat, lon, r):
    ax, u, v = F[:, 1], F[:, 0], F[:, 2]
    return (ax * math.sin(lat) + (u * math.cos(lon) + v * math.sin(lon)) * math.cos(lat)) * r


def case(w, n):
    _i, lat, lo, hi = CASES[n]
    rng = np.random.default_rng(SEED + n)
    mid = LOW + SHELVES * RISE / 2
    span = (hi - lo) * math.cos(lat)
    bays = round(span * mid / 118)
    board = W.TEAMS[2]
    out = []
    for q in range(bays + 1):                                    # uprights
        lon = lo + (hi - lo) * q / bays
        d = at(lat, lon, 1.0)
        along = W.unit(at(lat, lon + 0.01, 1.0) - at(lat, lon - 0.01, 1.0))
        x = np.cross(d, along)
        w.part = "upright"
        for r in range(SHELVES):
            w.plate(d * (LOW + RISE * (r + 0.5)), along, d, (66, 8, RISE - 2), board)
    for q in range(bays):
        lon = lo + (hi - lo) * (q + 0.5) / bays
        d = at(lat, lon, 1.0)
        along = W.unit(at(lat, lon + 0.01, 1.0) - at(lat, lon - 0.01, 1.0))
        x = np.cross(d, along)
        for s in range(SHELVES + 1):
            h = LOW + RISE * s
            wide = (hi - lo) * math.cos(lat) * h / bays
            w.part = "shelf"
            w.plate(d * h, d, along, (70, 6, wide * 0.90), board)
            if s == SHELVES:
                continue
            hole = (q * 5 + s * 3 + n) % 11 == 0                 # one shelf in eleven is empty, and open right through
            if hole:
                w.sow(d * (h + 6), d, (W.LEDGE, W.CLIMB, W.BED)[(q + s) % 3])
                out.append((d * (h + RISE / 2), x))
                continue
            room = wide * 0.90 - 10
            w.part = "book"
            for sd in (-1, 1):
                p, k = -room / 2, 0
                while p < room / 2 - 13:
                    t = rng.uniform(15, 27)
                    if p + t > room / 2:
                        t = room / 2 - p
                    tall = rng.uniform(0.66, 0.90) * RISE
                    own = W.TEAMS[(n + s + (k // 3)) % 2] if rng.random() < 0.82 else W.BLUE
                    lean = 0.22 if rng.random() < 0.08 else 0.0
                    if rng.random() > 0.10:
                        w.plate(d * (h + 4 + tall / 2) + along * (p + t / 2) + x * sd * 19, x * sd, W.unit(d + along * lean), (t * 0.90, 24, tall * 0.96), own)
                    p += t
                    k += 1
    for q in range(1, bays, 4):                                  # ladders
        lon = lo + (hi - lo) * (q + 0.5) / bays
        d = at(lat, lon, 1.0)
        along = W.unit(at(lat, lon + 0.01, 1.0) - at(lat, lon - 0.01, 1.0))
        x = np.cross(d, along) * (1 if q % 8 == 1 else -1)
        foot, head = d * 462 + x * 118, d * (LOW + SHELVES * RISE + 8) + x * 42
        w.part = "ladder"
        for s in (-1, 1):
            w.rod([foot + along * s * 17, head + along * s * 15], 6, 6, 62, W.BLUE)
        for k in range(1, 15):
            w.plate(foot + (head - foot) * k / 15, W.unit(head - foot), along, (6, 5, 28), W.BLUE)
    return out


def book(w, c, go, up, size, beat, team):
    """An open book in flight: two covers and a wedge of leaves to each side, spine along the way it goes."""
    x = np.cross(go, up)
    w.part = "flying"
    w.plate(c - up * size * 0.05, up, go, (size * 0.13, 5, size * 1.0), W.BLUE)
    for s in (-1, 1):
        a = W.unit(x * s * math.cos(beat) + up * math.sin(beat))
        n = W.unit(np.cross(a, go) * s)
        n = n if n @ up > 0 else -n
        w.plate(c + a * size * 0.42, n, go, (size * 0.68, 5, size * 1.0), team)
        for k in range(2):
            e = beat + 0.26 * (k + 1)
            l = W.unit(x * s * math.cos(e) + up * math.sin(e))
            nn = W.unit(np.cross(l, go))
            w.plate(c + l * size * 0.42 + up * size * 0.03, nn, go, (size * 0.58, 3, size * 0.90), W.BLUE)


def flocks(w):
    """Five flocks, each on a long curve of its own out of the top of a case and round to the next."""
    w.part = "flying"
    for i in range(6):
        rng = np.random.default_rng(SEED + 40 + i)
        team = W.TEAMS[i % 2] if i < 4 else W.TEAMS[2]
        lon0 = i * math.tau / 6
        for k in range(26):
            t = k / 25
            def way(t):
                return at(0.95 * math.sin(3.0 * t + i), lon0 + 1.9 * t, 890 + 90 * math.sin(4.2 * t + i))
            c, go = way(t), W.unit(way(t + 0.01) - way(t - 0.01))
            up = W.unit(c)
            up = W.unit(up - go * (up @ go))
            x = np.cross(go, up)
            c = c + x * rng.uniform(-62, 62) + up * rng.uniform(-46, 46)
            book(w, c, W.unit(go + 0.25 * x * rng.normal()), up, rng.uniform(44, 66), 0.60 * math.sin(1.7 * k + i), team)


def pages(w):
    """Loose leaves down the middle aisle, each curled."""
    rng = np.random.default_rng(SEED + 9)
    room = detail.Room(w)
    w.part = "page"
    laid = 0
    for _ in range(3000):
        if laid == 90:
            break
        lat = rng.normal() * 0.09 if laid % 2 else 0.65 * rng.choice([-1, 1]) + rng.normal() * 0.05
        c = at(lat, rng.uniform(0, math.tau), rng.uniform(520, 830))
        if not room.free(c, 26, 8):
            continue
        n = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(n)
        for s in (-1, 0, 1):
            w.plate(c + u * s * 12 + n * 4 * s * s, W.unit(n - u * 0.55 * s), v, (11.5, 3, 42), W.BLUE if laid % 3 else W.TEAMS[laid % 2])
        laid += 1


def floor(w):
    """Parquet: short boards in basket weave, and a long runner down each aisle."""
    rows = 25
    for j in range(rows):
        lat = -1.40 + 2.80 * j / (rows - 1)
        n = max(4, 2 * round(math.pi * math.cos(lat) * 446 / 52))
        for k in range(n):
            lon = math.tau * (k + 0.5) / n
            d = at(lat, lon, 1.0)
            east = W.unit(at(lat, lon + 0.01, 1.0) - at(lat, lon - 0.01, 1.0))
            north = np.cross(d, east)
            runner = min(abs(lat), abs(abs(lat) - 0.65)) < 0.075
            w.part = "runner" if runner else "floor"
            if runner:
                w.plate(d * 453, d, east, (49, 6, 50), W.TEAMS[1] if k % 4 else W.TEAMS[0])
            else:
                a, b = (east, north) if (j + k) % 2 else (north, east)
                for s in (-1, 1):
                    w.plate(d * 446 + b * s * 12, d, a, (21, 5, 47), W.TEAMS[2] if s > 0 else W.BLUE)
            if (3 * k + 7 * j) % 41 == 0:
                w.sow(d * 455, d, W.WATER)


def lamps(w):
    """Globes on long stems down the aisles."""
    w.part = "lamp"
    for k in range(14):
        lat, lon = (0.0, 0.65, -0.65)[k % 3], math.tau * k / 14
        d = at(lat, lon, 1.0)
        u, v = W.tangent_pair(d)
        w.rod([d * 455, d * 588], 8, 8, 48, W.BLUE)
        for h, r, tilt in ((600, 19, -0.8), (622, 27, 0.0), (645, 19, 0.8)):
            for q in range(8):
                g = math.tau * q / 8
                o = u * math.cos(g) + v * math.sin(g)
                w.plate(d * h + o * r, W.unit(o + d * tilt), np.cross(d, o), (21, 5, r * 0.74), W.TEAMS[k % 2])
        w.sow(d * 662, d, W.BASKET)


def build(w):
    for n in range(len(CASES)):
        case(w, n)
    lamps(w)
    flocks(w)
    pages(w)
    floor(w)


def eye(lat, lon, r, lat2, lon2, r2, fov=88):
    p = at(lat, lon, r)
    return {"pos": p.tolist(), "target": at(lat2, lon2, r2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "aisle": eye(0.03, 0.5, 640, 0.0, 1.05, 640),
    "flock": eye(0.75, 0.35, 960, 0.55, 0.85, 880),
    "shelf": eye(0.62, 1.3, 660, 0.33, 1.5, 640, 84),
    "over": eye(-0.1, 4.0, 1010, 0.15, 4.7, 700, 90),
}
PARTS = {"nucleus": "Typewriter", "membrane": "Ithasbeenfed", "cytoplasm": ("Vespers", "pillars"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.45},
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "RockJasmine", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Marram", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 6), ("Beetle", "Mass", 5), ("Swift", "Charge", 4), ("Dragonfly", "Space", 4), ("Glasscud", "Space", 3))]
HIVES = []
