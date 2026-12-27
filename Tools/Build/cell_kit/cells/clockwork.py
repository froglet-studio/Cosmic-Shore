"""A watch turned inside out: two shells of gear wheels, and every tooth of every wheel sits in a gap of its neighbour.

Outside, six great wheels and eight small ones; inside, six and twelve. A wheel only ever meets wheels of the other size, so the whole
train could turn at once without locking. Six axles tie the shells together, coiled mainsprings lie on the core round their feet, and
balance wheels hang in the gaps with their hairsprings showing.
"""
import math

import numpy as np

import world as W

KEY = "clockwork"
SEED = 271
NAME = "Clockwork"
DESCRIPTION = "A great watch with its works all round you. Thread the spokes of the big wheels, slip through where the teeth meet, and follow an axle down to the coiled spring at its foot."
ORIGIN = {
    "maker": "creatures that walk in circles beside one another, each keeping step with the next, until the paths wore into wheels",
    "today": "mass stands still where it was laid, and nothing here turns another thing by touching it (ECOSYSTEM 41.3.3)",
    "needs": "bodies of mass that turn as one piece, and a push that passes from tooth to tooth",
}
TILT = W.frame([0.35, 0.62, 0.7], [0.75, -0.5, 0.1])
FACES = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
CORNERS = [W.unit(np.array((a, b, c), float)) for a in (1, -1) for b in (1, -1) for c in (1, -1)]
EDGES = [W.unit(np.array(v, float)) for a in (1, -1) for b in (1, -1) for v in ((a, b, 0), (0, a, b), (a, 0, b))]
OUTER, INNER = 900.0, 640.0


def share(apart, big, small):
    """The two angles that add up to `apart` and are to each other as the wheels' teeth, so that both have teeth of one size."""
    return math.atan2(math.sin(apart), small / big + math.cos(apart))


FAR = math.acos(1 / math.sqrt(3))
OUT_BIG = share(FAR, 40, 24)
IN_BIG = share(math.pi / 4, 28, 24)


def wheel(w, axis, towards, angle, r, teeth, on_tooth, own, other, spokes, tag):
    """A wheel that lies on the ball of radius r. `towards` is where a neighbour stands: a tooth points there, or a gap."""
    axis, towards = TILT @ axis, TILT @ towards
    u = W.unit(towards - axis * (towards @ axis))
    v = np.cross(axis, u)
    way = lambda a: u * math.cos(a) + v * math.sin(a)
    at = lambda th, a, up=0.0: (axis * math.cos(th) + way(a) * math.sin(th)) * (r + up)
    out = lambda th, a: way(a) * math.cos(th) - axis * math.sin(th)
    wide = math.tau * math.sin(angle) * r / teeth
    tooth = 0.62 * wide / r                                      # half above the line where the wheels touch, half below
    w.part = tag + " tooth"
    for i in range(teeth):
        a = math.tau * (i + (0 if on_tooth else 0.5)) / teeth
        for up in (-13, 13):
            w.plate(at(angle - 0.06 * tooth, a, up), at(angle, a), out(angle, a), (wide * 0.40, 20, tooth * r * 1.0), own if up > 0 else other)
    w.part = tag + " rim"
    edge = angle - tooth * 0.60 - 13 / r
    n = teeth
    for up in (-15, 15):
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            w.plate(at(edge, a, up), at(edge, a), np.cross(axis, way(a)), (22, 22, math.tau * math.sin(edge) * r / n * 0.92), own)
    lip = edge - 20 / r
    for i in range(n):
        a = math.tau * i / n
        w.plate(at(lip, a), at(lip, a), np.cross(axis, way(a)), (10, 44, math.tau * math.sin(lip) * r / n * 0.90), W.BLUE)
    hub = 0.26 * angle
    w.part = tag + " hub"
    for th, team, tall in ((hub, own, 58), (hub * 0.70, W.BLUE, 76)):
        m = max(9, round(math.tau * math.sin(th) * r / 34))
        for i in range(m):
            a = math.tau * i / m
            w.plate(at(th, a), out(th, a), np.cross(axis, way(a)), (tall, 10, math.tau * math.sin(th) * r / m * 0.90), team)
    w.part = tag + " spoke"
    for s in range(spokes):                                      # spokes that sweep and split in two before they meet the rim
        a0 = math.tau * (s + 0.5) / spokes
        for fork in (-1, 1):
            pts = [at(hub + (lip - hub) * t, a0 + 0.55 * math.sin(math.pi * t * 0.75) + fork * (0.05 + 0.30 * t ** 2)) for t in np.linspace(0.06, 0.94, 14)]
            w.rod(pts, 17, 15, 34, other if fork > 0 else own, normal=lambda q: q)
    for s in range(spokes):
        a = math.tau * (s + 0.5) / spokes + 0.45
        p = at(lip, a, 26)
        w.sow(p, W.unit(p), W.LEDGE if tag == "outer" else W.CLIMB)
    w.sow(at(0, 0, -44), -axis, W.BASKET)


def train(w):
    for k, d in enumerate(FACES):
        own, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        wheel(w, d, CORNERS[int(np.argmax([c @ d + 0.01 * (c @ np.array((0.3, 0.2, 0.1))) for c in CORNERS]))], OUT_BIG, OUTER, 40, True, own, other, 6, "outer")
        wheel(w, d, next(e for e in EDGES if e @ d > 0.7), IN_BIG, INNER, 28, True, other, own, 4, "inner")
    for k, d in enumerate(CORNERS):
        wheel(w, d, max(FACES, key=lambda f: f @ d), FAR - OUT_BIG, OUTER, 24, False, W.TEAMS[(k + k // 4) % 3], W.TEAMS[(k + k // 4 + 1) % 3], 3, "outer")
    for k, d in enumerate(EDGES):
        gone = int(np.argmin(np.abs(d)))                         # an edge lies between two faces: it wears the third one's colour
        wheel(w, d, max(FACES, key=lambda f: f @ d), math.pi / 4 - IN_BIG, INNER, 24, False, W.TEAMS[gone], W.TEAMS[(gone + 2) % 3], 4, "inner")


def axles(w):
    w.part = "axle"
    for k, d in enumerate(FACES):
        d = TILT @ d
        for j, h in enumerate(np.arange(462, 1100, 30)):
            if abs(h - INNER) < 34 or abs(h - OUTER) < 34:
                continue
            collar = j % 5 == 2
            w.ring(d * h, d, 27 if collar else 17, 18 if collar else 26, 8, 9 if collar else 6, W.BLUE if collar else W.TEAMS[(k + 2) % 3])
        w.ring(d * 1110, d, 30, 20, 12, 9, W.TEAMS[k % 3])


def springs(w):
    """Six mainsprings wound flat on the core, and between them the dial: hours in blocks, minutes in ticks."""
    w.part = "spring"
    for k, d in enumerate(FACES):
        d = TILT @ d
        u, v = W.tangent_pair(d)
        pts = []
        for t in np.linspace(0, 1, 200):
            a, th = math.tau * 4.5 * t, 0.10 + 0.42 * t ** 0.85
            pts.append((d * math.cos(th) + (u * math.cos(a) + v * math.sin(a)) * math.sin(th)) * 452)
        w.rod(pts, 24, 8, 34, W.TEAMS[k % 3], normal=lambda q, d=d: np.cross(np.cross(d, q), q))
        for i in range(60):
            a, th = math.tau * i / 60, 0.60 if i % 5 else 0.585
            g = u * math.cos(a) + v * math.sin(a)
            c = d * math.cos(th) + g * math.sin(th)
            w.plate(c * 440, c, g * math.cos(th) - d * math.sin(th), (6 if i % 5 else 14, 6, 15 if i % 5 else 34), W.BLUE if i % 5 else W.TEAMS[(k + 1) % 3])
        for i in range(4):
            a, th = math.tau * (i + 0.5) / 4, 0.66
            c = d * math.cos(th) + (u * math.cos(a) + v * math.sin(a)) * math.sin(th)
            w.sow(c * 446, c, W.BED)


def balances(w):
    """A balance wheel in each gap of the outer shell: a heavy rim with its screws, one bar across, and a rising hairspring."""
    w.part = "balance"
    for k, e in enumerate(EDGES):
        d = TILT @ e
        u, v = W.tangent_pair(d)
        c, size = d * 1010, 74
        w.ring(c, d, size, 16, 9, 18, W.TEAMS[k % 3])
        for i in range(12):
            g = u * math.cos(math.tau * i / 12) + v * math.sin(math.tau * i / 12)
            w.plate(c + g * (size + 15), d, g, (9, 9, 14), W.BLUE)
        w.rod([c + u * t for t in np.linspace(-size + 8, size - 8, 9)], 12, 7, 24, W.TEAMS[(k + 1) % 3], normal=lambda q, d=d: d)
        pts = [c + d * (14 + 74 * t) + (u * math.cos(math.tau * 4 * t) + v * math.sin(math.tau * 4 * t)) * (42 - 20 * t) for t in np.linspace(0, 1, 70)]
        w.rod(pts, 7, 5, 17, W.TEAMS[(k + 1) % 3], normal=lambda q, c=c, d=d: (q - c) - d * ((q - c) @ d))
        w.sow(c - d * 16, -d, W.WATER)


def build(w):
    train(w)
    axles(w)
    springs(w)
    balances(w)


def at(d, r):
    return TILT @ W.unit(np.array(d, float)) * r


def view(a, r, b, r2, fov=84):
    p = at(a, r)
    return {"pos": p.tolist(), "target": at(b, r2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "mesh": view((1, 0.15, 0.1), 1090, (1, 0.72, 0.72), 900),
    "between": view((1, 0.35, -0.1), 770, (0.35, 1, 0.25), 760, 90),
    "axle": view((1, 0.42, 0.25), 560, (1, 0, 0), 700, 90),
    "spokes": view((0.25, 0.3, 1), 1040, (0.05, 0.1, 1), 640, 86),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Windingthemoon", "cytoplasm": ("Horology", "rings"), "sky": "Knowsthistune"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 9, "cap": 13, "sites": W.BED, "scale": 0.9},
    {"species": "StarMoss", "element": "Space", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Fiddlehead", "element": "Time", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.5},
    {"species": "BeardLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Dragonfly", "Time"), ("Swift", "Charge"), ("Silkmoth", "Space"), ("Armadillo", "Mass"), ("StarMole", "Time"))]
HIVES = []
