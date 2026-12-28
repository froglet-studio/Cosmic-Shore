"""A frozen sea from above and from below: floes with dark water between them, and a hanging country on their undersides.

The sea stands well off the core. Its floes are cut from one sheet, so every edge still fits the one across the water; where two have
been driven together the ice is heaped in a ridge, with a keel under it. Below, the undersides hang in long tongues, brine has frozen
into tubes that reach down to the bed, and light falls through the open leads in slanted sheets.
"""
import math

import numpy as np
from scipy.spatial import SphericalVoronoi

import detail
import land
import world as W

KEY = "packice"
SEED = 307
NAME = "Pack Ice"
DESCRIPTION = "A frozen sea with another country under it. Skim the floes and jump the ridges, then drop through a crack into the light below and weave between hanging ice."
ORIGIN = {
    "maker": "a skin of mass that sets on still water, breaks when the water moves, and sets again",
    "today": "a prism never drifts from where it was laid (ECOSYSTEM 41.3.3)",
    "needs": "mass that floats at one height and is pushed about, whole plates at a time",
}
SEA = 770.0
POINTS = W.fibonacci(32)
_r = np.random.default_rng(SEED)
POINTS = W.unit(POINTS + 0.10 * _r.normal(size=POINTS.shape))
MAP = SphericalVoronoi(POINTS)
MAP.sort_vertices_of_regions()


def shared():
    """Every edge between two floes, once: (floe, floe, end, end, how hard they have been driven together)."""
    seen = {}
    for k, reg in enumerate(MAP.regions):
        for a, b in zip(reg, reg[1:] + reg[:1]):
            seen.setdefault((min(a, b), max(a, b)), []).append(k)
    out = []
    for n, ((a, b), ks) in enumerate(sorted(seen.items())):
        if len(ks) == 2:
            push = math.sin(2.3 * MAP.vertices[a][0] + 4 * POINTS[ks[0]][2]) + math.sin(5 * POINTS[ks[1]][1] + n)
            out.append((ks[0], ks[1], MAP.vertices[a], MAP.vertices[b], push))
    return out


EDGES = shared()
CLOSED = 0.55


def arc(a, b, n):
    return [W.unit(a * (1 - t) + b * t) for t in np.linspace(0, 1, n)]


def floes(w):
    """Each floe: a raised rim of broken ice, then rings of slabs that follow its own outline in to a snow drift."""
    for k, reg in enumerate(MAP.regions):
        c = W.unit(np.mean([MAP.vertices[i] for i in reg], axis=0))
        own, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        lift = 9 * math.sin(3.7 * k)
        outline = []
        for a, b in zip(reg, reg[1:] + reg[:1]):
            outline += arc(MAP.vertices[a], MAP.vertices[b], 9)[:-1]
        outline = np.array(outline)
        for ring, (s, wide, team, tall) in enumerate(((0.885, 22, own, 26), (0.73, 40, own, 9), (0.53, 40, own, 9), (0.33, 38, other, 9), (0.14, 28, W.BLUE, 12))):
            w.part = "rim" if ring == 0 else "floe"
            line = W.unit(c + (outline - c) * s)
            line = np.vstack([line, line[:1]])
            C, G, L = land.even(line, max(5, round(land.span(line) * SEA / (42 if ring else 32))))
            for i, (p, g, l) in enumerate(zip(C, G, L)):
                n = W.unit(p + (0.10 * math.sin(2.1 * i + k)) * np.cross(p, g) + 0.06 * math.cos(1.3 * i) * g)
                w.plate(p * (SEA + lift + tall / 2 - 5), n, g, (wide, tall, l * SEA * 0.92), team)
        for i in range(3):
            q = W.unit(c + (outline[(i * 11 + k) % len(outline)] - c) * 0.46)
            w.sow(q * (SEA + lift + 8), q, (W.LEDGE, W.BED, W.LEDGE)[i])
        under(w, k, c, outline, own, other, lift)


def under(w, k, c, outline, own, other, lift):
    """The underside: tongues of ice that hang longest in the middle, and one frozen tube of brine."""
    w.part = "tongue"
    for ring, (s, n) in enumerate(((0.60, 7), (0.24, 3))):
        for i in range(n):
            q = W.unit(c + (outline[int(len(outline) * (i + 0.5 * ring) / n) % len(outline)] - c) * s)
            long = (70 + 60 * ring) * (1 + 0.35 * math.sin(2.9 * i + k))
            for j in range(4):
                h = SEA + lift - 16 - long * (j + 0.5) / 4
                size = 40 * (1 - j / 4.4)
                a = 0.25 * j + i
                u, v = W.tangent_pair(q)
                w.plate(q * h, u * math.cos(a) + v * math.sin(a), q, (size, size * 0.6, long / 4 * 0.94), W.BLUE if j == 3 else own)
    if k % 2 == 0:
        w.part = "brine"
        u, v = W.tangent_pair(c)
        for j, h in enumerate(np.arange(452, SEA - 60, 26)):
            t = (h - 452) / (SEA - 60 - 452)
            sway = u * 22 * math.sin(4 * t + k) * (1 - t) + v * 15 * math.sin(6 * t)
            w.ring(c * h + sway, c, 13 + 13 * t ** 2 + 15 * math.exp(-t * 14), 22, 5, 5, W.BLUE if j % 4 == 0 else own)
        w.sow(c * 455 + u * 46, c, W.WATER)


def ridges(w):
    """Where floes were driven together: slabs stood on end above, a keel of the same below."""
    rng = np.random.default_rng(SEED + 1)
    for ka, kb, a, b, push in EDGES:
        apart = math.acos(np.clip(a @ b, -1, 1))
        if apart < 0.05:
            continue
        line = arc(a, b, 24)
        if push > CLOSED:
            n = max(3, round(apart * SEA / 19))
            C, G, _L = land.even(np.array(line), n)
            for i, (p, g) in enumerate(zip(C, G)):
                side = np.cross(p, g)
                high = 34 + 40 * math.sin(math.pi * (i + 0.5) / n) * rng.uniform(0.6, 1.15)
                tip = W.unit(p + side * rng.uniform(-0.8, 0.8) + g * rng.uniform(-0.3, 0.3))
                w.part = "ridge"
                w.plate(p * (SEA + 8) + tip * high * 0.45, W.unit(np.cross(tip, g) + 1e-6), tip, (17, 8, high), W.TEAMS[(ka if i % 2 else kb) % 3] if i % 5 else W.BLUE)
                if i % 2 == 0:
                    w.part = "keel"
                    down = W.unit(-p + side * rng.uniform(-0.5, 0.5))
                    w.plate(p * (SEA - 20) + down * high * 0.65, side, down, (20, 10, high * 1.25), W.TEAMS[(kb if i % 4 else ka) % 3])
            w.sow(C[n // 2] * (SEA + 58), C[n // 2], W.CLIMB)
        else:
            w.part = "light"                                     # an open lead lets the day through in a slanted sheet
            C, G, _L = land.even(np.array(line), max(2, round(apart * SEA / 80)))
            for i, (p, g) in enumerate(zip(C, G)):
                slant = W.unit(-p + 0.32 * np.cross(p, g) + 0.16 * g)
                far = 130 + 55 * math.sin(1.9 * i + ka)
                for j in range(3):
                    w.plate(p * (SEA - 24) + slant * far * (j + 0.5) / 3, np.cross(slant, g), slant, (6, 4, far / 3 * 0.88), W.BLUE)


def bed(w):
    """The sea bed: scours that old keels have ploughed, running all one way, and boulders they let fall."""
    w.part = "bed"
    V, _F = land.ball(6)
    H = np.array([math.sin(9 * p[2] + 1.6 * math.sin(3.1 * p[0]) + 1.2 * math.sin(2.7 * p[1])) for p in V])
    for level, wide, team in ((0.0, 15, 0), (0.62, 19, 1), (-0.62, 19, 2)):
        for run in land.lines(H, level):
            if land.span(run) < 0.12:
                continue
            C, G, L = land.even(run, max(4, round(land.span(run) * 440 / 38)))
            for i, (p, g, l) in enumerate(zip(C, G, L)):
                w.plate(p * (440 + (6 if level > 0 else 0)), p, g, (wide, 6, l * 440 * 0.88), W.TEAMS[team] if i % 7 else W.BLUE)
                if i % 19 == 3:
                    w.sow(p * 449, p, W.WATER)


def bergs(w):
    """A few old bergs, frozen in: stepped tables whose greater part is below."""
    room = detail.Room(w)
    rng = np.random.default_rng(SEED + 4)
    laid = 0
    for i in rng.permutation(len(MAP.vertices)):
        d = MAP.vertices[i]
        if laid >= 7 or not room.free(d * 960, 90, 20) or not room.free(d * 620, 40, 5):
            continue
        u, v = W.tangent_pair(d)
        own, other = W.TEAMS[laid % 3], W.TEAMS[(laid + 1) % 3]
        w.part = "berg"
        for j, h in enumerate(np.arange(812, 1040, 24)):
            size = 88 * (1 - 0.055 * j) * (1 - 0.16 * (j % 3 == 2))
            sides = 9
            for s in range(sides):
                a = math.tau * s / sides + 0.10 * j
                g = u * math.cos(a) + v * math.sin(a)
                r = size * (1 + 0.16 * math.sin(2 * a + laid))
                w.plate(d * h + g * r, W.unit(g + d * 0.12), np.cross(d, g), (22, 11, math.tau * r / sides * 0.90), W.BLUE if j % 4 == 3 else own if (j // 4) % 2 == 0 else other)
        w.sow(d * 1050, d, W.LEDGE)
        room.see()
        laid += 1


def build(w):
    floes(w)
    ridges(w)
    bed(w)
    bergs(w)


def seen(k, x, y, up, k2, up2, fov=86):
    d = POINTS[k]
    u, v = W.tangent_pair(d)
    p = W.unit(d + u * x + v * y) * (SEA + up)
    return {"pos": p.tolist(), "target": (POINTS[k2] * (SEA + up2)).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "floes": seen(8, 0.10, 0.05, 120, 16, 0),
    "ridge": seen(20, 0.05, -0.1, 70, 28, 10, 90),
    "below": seen(12, 0.05, 0.1, -170, 20, -110, 92),
    "lead": seen(30, 0.2, 0.0, -230, 25, 20, 90),
}
PARTS = {"nucleus": "Itsaysdrycleanonly", "membrane": "Whales", "cytoplasm": ("Krill", "layers"), "sky": "Fjord"}
FLORA = [
    {"species": "FrostFlower", "element": "Space", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 1.0},
    {"species": "CottonGrass", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.0},
    {"species": "Snowflake", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 9, "cap": 13, "sites": W.WATER, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Penguin", "Time", 7), ("Walrus", "Mass", 3), ("Narwhal", "Charge", 4), ("Squid", "Space", 3), ("Glasscud", "Space", 4), ("Tern", "Time", 4))]
HIVES = []
