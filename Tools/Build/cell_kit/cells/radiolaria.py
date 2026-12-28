"""Six glass globes with a globe inside each, and the glass bells and broken shells that settle round the core.

The globes are plants (Radiolarian, Tools/Build/author_drawn_flora_assets.py). The world is their kin and their dust:
eight open bells of hexagon lattice on three feet each, and arcs of old shell lying over the core like a cracked cup. Between the arcs lies the ooze such things make:
little helmets, spoked wheels and three-armed splints, and more of them on the way down.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "radiolaria"
SEED = 17
NAME = "Radiolaria"
DESCRIPTION = "Glass that grew. Slip between the struts of a globe to the smaller globe inside it, circle its heart, and leave along a needle. The glass bells are open at the foot."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): each needle is a shoot, and opens a star of struts at either shell",
    "today": "the Radiolarian species grows the globes at this cell's PlantScale; bells and old shell are laid by the world",
    "needs": "a plant whose neighbouring shoots join where they meet, so the stars of struts close into one lattice",
}
CORNERS = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]


def lattice(w, f, rows, cols, dom, thick, skip=None):
    """A honeycomb drawn on f(u, v): u once round, v from one end to the other. dom may be a function of the row."""
    node = {}
    for j in range(rows + 1):
        for i in range(cols * 2):
            node[i, j] = f((i / 2 + (0.25 if j % 2 else 0.0)) / cols % 1.0, (j + (0.17 if (i + j) % 2 else -0.17)) / rows)
    for j in range(rows + 1):
        for i in range(cols * 2):
            if skip and skip(i, j):
                continue
            d = dom(j) if callable(dom) else dom
            a, b = node[i, j], node[(i + 1) % (cols * 2), j]
            strut(w, a, b, thick, d)
            if (i + j) % 2 and j < rows and (i, j + 1) in node:
                strut(w, a, node[i, j + 1], thick, d)


def strut(w, a, b, thick, dom):
    L = np.linalg.norm(b - a)
    if L > thick * 1.6:
        w.rod([a, b], thick, thick, L + 1, dom, fill=max(0.5, 1 - 1.15 * thick / L))


def bell(w, d, i):
    """A helmet, a wide skirt and three feet, open end toward the core."""
    dom, other = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
    u, v = W.tangent_pair(d)
    H, R = 300.0, 128.0
    top = 1010.0

    def f(a, t):
        t = min(1.0, max(0.0, t))
        r = 20 + 46 * math.sin(math.pi * min(1, t / 0.36) * 0.62) if t < 0.36 else 62 + (R - 62) * math.sin((t - 0.36) / 0.64 * math.pi / 2)
        return d * (top - 30 - H * t) + (u * math.cos(a * math.tau) + v * math.sin(a * math.tau)) * r
    w.part = "bell"
    lattice(w, f, 9, 13, lambda j: other if j < 3 else dom, 5.5)
    w.part = "horn"
    w.rod([d * (top - 24), d * (top + 120)], 9, 9, 24, W.BLUE, taper=lambda t: 1.2 - 0.9 * t)
    w.part = "foot"
    for k in range(3):
        a = k * math.tau / 3 + i
        o = u * math.cos(a) + v * math.sin(a)
        pts = [d * (top - 34 - H * t) + o * (R + 6 + 70 * math.sin((t - 1) * 2.4)) for t in np.linspace(1.0, 1.72, 14)]
        w.rod(pts, 9, 9, 18, W.BLUE, normal=d, taper=lambda t: 1.25 - 0.8 * t)
        for q in np.linspace(0.12, 0.92, 6):    # three-bladed wings up the skirt
            p = f(((a + 0.12) / math.tau) % 1.0, 0.4 + 0.58 * q) + o * 15
            w.rod([p, p + o * (18 + 22 * q) - d * 8], 4, 4, 40, W.BLUE)
    w.sow(d * (top - 60 - H * 0.36), -d, W.BASKET)


def shard(w, i):
    """A piece of old shell over the core, broken along the honeycomb."""
    turn, dom = i * math.tau / 3 + 0.5, W.TEAMS[i]
    axis = W.unit([math.cos(turn), 0.75 * (-1) ** i, math.sin(turn)])
    u, v = W.tangent_pair(axis)
    R = 438.0

    def f(a, t):
        lat = 0.12 + 0.86 * t
        return (axis * math.cos(lat) + (u * math.cos(a * math.tau) + v * math.sin(a * math.tau)) * math.sin(lat)) * R
    edge = lambda q: 5.0 + 2.4 * math.sin(q * 0.7 + i) + 1.8 * math.sin(q * 1.9 + 2 * i)
    w.part = "shell"
    lattice(w, f, 9, 22, dom, 7, skip=lambda q, j: j > edge(q % 44 * math.tau / 44 * 3))
    for k in range(10):
        a, t = k * 0.618 % 1, 0.18 + 0.45 * ((k * 0.37) % 1)
        p = f(a, t * 0.8)
        w.sow(p * 1.02, W.unit(p), W.BED if k % 2 else W.LEDGE)


def helmet(w, at, up, size, dom, turn, rows=4):
    """A shell the size of a wing: a cone of rings, each wider than the last, with a spike on top."""
    w.part = "helmet"
    for j in range(rows):
        t = (j + 0.4) / rows
        n = 5 + 2 * j
        r = size * (0.12 + 0.42 * t ** 0.8)
        for k in range(n):
            a = turn + (k + 0.5 * (j % 2)) * math.tau / n
            u, v = W.tangent_pair(up)
            o = u * math.cos(a) + v * math.sin(a)
            w.plate(at + up * size * (0.95 - 0.92 * t) + o * r, W.unit(o + up * 0.4), W.unit(up - o * 0.4), (r * math.tau / n * 0.62, 3, size * 0.74 / rows), W.BLUE if j == rows - 1 else dom)
    w.rod([at + up * size * 0.98, at + up * size * 1.5], 3.6, 3.6, size * 0.26, W.BLUE, taper=lambda t: 1.2 - 0.7 * t)


def wheel(w, at, up, size, dom, turn):
    """A spoked disc: a hub, eight spokes and a rim."""
    u, v = W.tangent_pair(up)
    w.part = "wheel"
    for k in range(8):
        a = turn + k * math.tau / 8
        o = u * math.cos(a) + v * math.sin(a)
        w.rod([at + o * size * 0.2, at + o * size * 0.84], 4, 3.4, size * 0.62, dom, normal=up)
        w.plate(at + o * size * 0.96, up, np.cross(up, o), (size * 0.17, 3.4, size * 0.60), W.BLUE)
    w.ring(at + up * 4.5, up, size * 0.5, size * 0.12, 3, 8, dom, face="axis")     # it lies on the spokes


def splint(w, at, up, size, dom, turn):
    """Three arms, each forked at the end."""
    u, v = W.tangent_pair(up)
    w.part = "splint"
    for k in range(3):
        a = turn + k * math.tau / 3
        o = u * math.cos(a) + v * math.sin(a)
        s = np.cross(up, o)
        w.rod([at + o * size * 0.06, at + o * size * 0.62], 5, 4, size * 0.28, dom, normal=up)
        for m in (-1, 1):
            w.rod([at + o * size * 0.66 + s * m * 3, at + o * size * 1.02 + s * m * size * 0.24 + up * size * 0.1], 3.8, 3.2, size * 0.4, W.BLUE, normal=up)


def ooze(w, rng):
    room = D.Room(w)
    drift = D.wander(2, 1.8)
    for k, d in enumerate(D.scatter(rng, 300, 0.104, tries=12000)):
        size = 20 + 24 * rng.random() ** 1.5
        if not room.free(d * 440, size * 0.72, 26):
            continue
        t = int(3 * (0.5 + 0.499 * drift(d)[0]))
        tip = W.unit(d + drift(d) * rng.uniform(0, 0.55))
        if k % 3 == 0:
            helmet(w, d * (433 + size * 0.2), tip, size * 1.3, W.TEAMS[t], k)
        elif k % 3 == 1:
            wheel(w, d * (434 + size * 0.3), W.unit(d + 0.32 * drift(d)), size, W.TEAMS[t], k)
        else:
            splint(w, d * 434, d, size * 1.25, W.TEAMS[t], k)
    room.see()
    n = 0
    for _ in range(1200):
        d = W.unit(rng.normal(size=3))
        size = 18 + 26 * rng.random() ** 1.8
        p = d * rng.uniform(520, 1120)
        if n < 72 and room.free(p, size * 1.1 + 12):
            up = W.unit(d + 0.7 * rng.normal(size=3))
            (helmet, wheel, splint)[n % 3](w, p, up, size * 1.2, W.TEAMS[n // 3 % 3], n)
            room.see()
            n += 1


def build(w):
    for i, d in enumerate(CORNERS):
        w.sow(d * 800, W.unit(d + 0.3 * CORNERS[(i + 1) % 6]), W.WATER)
        w.sow(d * 801, d, W.CLIMB)
    for i, d in enumerate([W.unit([a, b, c]) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]):
        bell(w, d, i)
    for i in range(3):
        shard(w, i)
    ooze(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 20, "radius": 1010, "distance": 0.78, "centreOrigin": True, "fov": 48},
    "globe": {"pos": [1090, 330, 420], "target": [790, 0, 0], "fov": 66},
    "inside": {"pos": [860, 150, 170], "target": [780, -30, -40], "fov": 88},
    "bell": {"pos": [330, 560, 720], "target": [560, 500, 470], "fov": 76},
}
PARTS = {"nucleus": "Shipinabottle", "membrane": "Nestingdolls", "cytoplasm": ("Diatom", "globes"), "sky": "Sideways"}
FLORA = [
    {"species": "Radiolarian", "element": "Space", "count": 6, "cap": 6, "sites": W.WATER, "scale": 5.4, "pace": 0.5},
    {"species": "Thistledown", "element": "Charge", "count": 6, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Snowflake", "element": "Time", "count": 8, "cap": 8, "sites": W.BASKET, "scale": 1.8},
    {"species": "StarMoss", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.8},
    {"species": "Spire", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lantern", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Spore", "Mass"), ("Glasscud", "Space"), ("Copepod", "Time"), ("Salp", "Time"), ("Wisp", "Space"))]
HIVES = []
