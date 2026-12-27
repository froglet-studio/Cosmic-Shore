"""A geyser field: ten columns of hot water caught at every stage of going up, over pools ringed in colour.

A geyser is strands that leave one throat together, spread, lose their speed and fall outside themselves. Round each throat the ground is
terraced in rims; the still pools are ringed in bands of colour, each band a heat that something likes.
"""
import math

import numpy as np

import land
import detail
import world as W

KEY = "geysers"
SEED = 439
NAME = "Geyser Field"
DESCRIPTION = "Ten geysers going up at once, from a first bulge of water to a fountain that touches the sky. Ride one from the throat to the crown, then fall with the spray into a pool of many colours."
ORIGIN = {
    "maker": "water under a hot floor, that waits until the weight above it is not enough",
    "today": "the core is warm in name only, and nothing in a cell happens all at once and then rests (ECOSYSTEM 41.3.3)",
    "needs": "a ground that saves up and lets go",
}
#        how far along in its eruption: height of the crown, spread
STAGE = [(650, 185), (520, 155), (620, 170), (400, 130), (580, 180), (300, 105), (480, 145), (640, 165), (230, 95), (380, 135)]


def vents():
    rng = np.random.default_rng(SEED)
    return [W.unit(d + 0.10 * rng.normal(size=3)) for d in W.fibonacci(10)]


VENTS = vents()


def pools():
    out = []
    for d in W.fibonacci(60):
        if all(d @ v < math.cos(0.42) for v in VENTS) and all(d @ p < math.cos(0.50) for p in out):
            out.append(d)
    return out


POOLS = pools()


def geyser(w, k, d):
    H, S = STAGE[k]
    a, b = W.tangent_pair(d)
    base = 462.0
    H = min(H, 1150 - base)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "jet"
    for ring, (rise, wide, m, fall, wd) in enumerate(((1.0, 0.34, 7, 0.30, 26), (0.80, 1.0, 12, 0.74, 25))):
        r0 = m * wd * 1.12 / math.tau                            # side by side at the throat, so no strand cuts another
        for i in range(m):
            e = math.tau * (i + 0.5 * ring) / m
            o = a * math.cos(e) + b * math.sin(e)
            jit = 1 + 0.07 * math.sin(3 * e + k + ring)
            top, out = H * rise * jit, S * wide * 1.55
            pts = []
            for q in range(17):
                t = q / 16 * (1 + fall)
                r = r0 + (out - r0) * (t / (1 + fall)) ** 1.5
                pts.append(d * (base + top * (1 - (1 - t) ** 2)) + o * r)
            w.rod(np.array(pts), wd, 7, 62, W.BLUE if ring == 0 else team, normal=lambda c, o=o: o)
    w.part = "drop"
    rng = np.random.default_rng(SEED + k)
    for i in range(26):                                          # beads thrown off the crown
        e = rng.uniform(0, math.tau)
        o = a * math.cos(e) + b * math.sin(e)
        z = H * rng.uniform(0.5, 1.02)
        p = d * (base + z) + o * S * rng.uniform(1.35, 1.75)
        if np.linalg.norm(p) < 1155:
            w.plate(p, o, W.unit(d + 0.4 * o), (15, 12, 26), other)
    w.part = "rim"
    for j in range(4):                                           # terraces round the throat, which the jet fills
        R, z = 74 + 27 * j, 34 - 9 * j
        m = round(math.tau * R / 40)
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = a * math.cos(e) + b * math.sin(e)
            rr = R * (1 + 0.10 * math.sin(4 * e + k))
            c = W.unit(d * 446 + o * rr)
            x = np.cross(d, o)
            w.plate(c * (446 + z), W.unit(o + d * 0.35), x, (13, 7, math.tau * (rr - 5) / m * 0.90), W.TEAMS[2])
            if j:
                w.plate(c * (446 + z + 3) - o * 14, d, x, (10, 4, math.tau * (rr - 19) / m * 0.86), W.BLUE)
    w.sow(W.unit(d * 446 + a * 176) * 454, d, W.BED)
    w.sow(W.unit(d * 446 - b * 176) * 454, d, W.LEDGE)
    if H > 500:
        w.sow(d * (base + H * 0.93) + a * S * 0.2, d, W.BASKET)


def pool(w, k, d):
    """A hot spring: deep blue in the middle, then a band for each heat."""
    a, b = W.tangent_pair(d)
    w.part = "pool"
    size = 0.85 + 0.3 * ((k * 7) % 5) / 4
    for j in range(6):
        R = (13 + 20 * j) * size
        m = max(5, round(math.tau * R / 34))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = a * math.cos(e) + b * math.sin(e)
            rr = R * (1 + 0.09 * math.sin(3 * e + k) * (j > 1))
            c = W.unit(d * 446 + o * rr)
            w.plate(c * (443 + 2.0 * j), c, np.cross(c, o), (16 * size, 5, math.tau * rr / m * 0.93), (W.BLUE, W.BLUE, W.TEAMS[0], W.TEAMS[0], W.TEAMS[2], W.TEAMS[1])[j])
    # breath off the water: three hoops, each wider and higher, leaning with one wind
    w.part = "steam"
    wind = W.unit(np.cross(d, [0.3, 0.9, 0.2]))
    for i in range(3):
        c, R = d * (560 + 95 * i) + wind * 16 * i * i, 44 + 20 * i
        m = 10 + 3 * i
        for q in range(m):
            e = math.tau * (q + 0.5 * (i % 2)) / m
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + o * R, W.unit(o + d * 0.4), np.cross(d, o), (15, 6, math.tau * R / m * 0.86), W.TEAMS[(k + 1) % 3])
    w.sow(W.unit(d * 446 + a * 150) * 453, d, W.WATER)


def crust(w):
    """Sinter: the ground in ripples that keep level, one line inside the next, and part round every pool and vent."""
    V, _f = land.ball()
    C = np.array(VENTS + POOLS)
    near = np.arccos(np.clip(V @ C.T, -1, 1)).min(1)
    f = near + 0.045 * land.noise(SEED, 6.0)(V)
    w.part = "crust"
    for j in range(5):
        for run in land.lines(f, 0.385 + 0.062 * j):
            if land.span(run) < 0.20:
                continue
            P, G, L = land.even(run, max(4, round(land.span(run) * 446 / 46)))
            for c, g, l in zip(P, G, L):
                if near[np.argmax(V @ c)] < 0.33:
                    continue
                w.plate(c * 446, W.unit(c + 0.3 * np.cross(c, g)), g, (22, 5, l * 446 * 0.92), W.TEAMS[2] if j % 2 else W.BLUE)


def build(w):
    for k, d in enumerate(VENTS):
        geyser(w, k, d)
    for k, d in enumerate(POOLS):
        pool(w, k, d)
    crust(w)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, jet=W.TEAMS[0], pool=W.TEAMS[1], drop=W.TEAMS[1], rim=W.TEAMS[2], crust=W.TEAMS[2], steam=W.TEAMS[2])
    land.first(w, "jet", "rim", "pool")


def by(d, x, y, z, tz, fov=86):
    a, b = W.tangent_pair(d)
    return {"pos": (d * z + a * x + b * y).tolist(), "target": (d * tz).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "beside": by(VENTS[0], 460, 260, 640, 800),
    "throat": by(VENTS[4], 8, 4, 520, 1000, 96),
    "pool": by(POOLS[0], 190, 130, 660, 470),
    "field": by(VENTS[3], 420, -260, 760, 620, 92),
}
PARTS = {"nucleus": "Fountains", "membrane": "Firemountain", "cytoplasm": ("Drop", "pillars"), "sky": "Volcanoes"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.9},
    {"species": "RockJasmine", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Cattail", "element": "Space", "count": 7, "cap": 10, "sites": W.WATER, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Crane", "Space", 4), ("Dragonfly", "Time", 5), ("Lacewing", "Charge", 5), ("Starfish", "Mass", 4))]
HIVES = []
