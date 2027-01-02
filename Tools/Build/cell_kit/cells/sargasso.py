"""The Sargasso: a forest with no ground anywhere, held up by its own bubbles.

The weed never touches bottom in its life. It breaks, and each piece is a new plant, and the wind combs the lot into long
rows that go on for days. Under a row it is a nursery: everything small in the ocean is in there, dressed as weed.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "sargasso"
SEED = 809
NAME = "The Sargasso"
DESCRIPTION = "Long rows of golden weed drifting round the core with nothing under them, held up by floats as big as rooms. Swim down a row between the saw-edged leaves, and in at a burst float for a rest."
ORIGIN = {
    "maker": "living weed that breaks to breed, and a wind that sweeps up after it",
    "today": "a plant stands on the core or on a ledge",
    "needs": "a plant that floats, drifts, and becomes two when a pilot cuts it",
}


def bladder(w, c, stalk, R, dom, k, burst):
    """A float: a net of cells, a rib round it, a spike on the end. Burst ones have a hole to go in by."""
    g = W.unit(stalk)
    x, y = W.tangent_pair(g)
    f = lambda a, q: c + (x * math.cos(a) + y * math.sin(a)) * R * math.sin(q) + g * R * math.cos(q) * 1.08
    n = 12 if R > 44 else 8
    w.part = "float"
    T.sheet(w, f, np.linspace(0, math.tau, n + 1), np.linspace(0.16, math.pi - 0.16, 7 if n > 8 else 5), dom,
            skip=(lambda i, j: (i + k) % n in (0, 1, 2) and j in (1, 2, 3)) if burst else None, thick=6)
    w.add(c + g * R * 1.32, W.frame(g, x), (7, 7, R * 0.42), dom)


def blade(w, p, g, face, L, wide, dom, k):
    """A leaf with teeth, a wave down its length."""
    s = np.cross(face, g)
    wave = lambda v: face * 0.10 * L * math.sin(5.2 * v + k)
    f = lambda u, v: p + g * L * (0.06 + 0.94 * v) + s * (u - 0.5) * wide * math.sin(math.pi * (0.13 + 0.80 * v)) ** 0.7 + wave(v) + face * wide * 0.12 * abs(2 * u - 1)
    w.part = "blade"
    T.sheet(w, f, (0, 0.5, 1), np.linspace(0, 1, 6), dom, thick=5)
    w.part = "tooth"
    for j in range(3):
        v = 0.30 + 0.22 * j
        for q in (0, 1):
            e = f(q, v)
            h = W.unit(s * (2 * q - 1) * 0.8 + g * 0.6)
            w.plate(e + h * 9, face, h, (9, 4, 17), dom)


def build(w):
    rng = np.random.default_rng(809)
    axes = [W.unit(a) for a in ((0.2, 0.95, 0.25), (0.92, -0.25, 0.3), (-0.3, 0.35, 0.9), (0.65, 0.6, -0.55))]
    teams = T.share([620, 760, 890, 1010])
    for r, ax in enumerate(axes):                               # each row is one ring the wind has bent
        u, v = W.tangent_pair(ax)
        base = (620, 760, 890, 1010)[r]
        dom = teams[r]
        ring = lambda a: ((u * math.cos(a) + v * math.sin(a)) + ax * (0.20 * math.sin(2 * a + r) + 0.07 * math.sin(5 * a))) * (base + 62 * math.sin(3 * a + 2 * r))
        # the main stem: three strands turning on each other
        w.part = "stem"
        m = int(math.tau * base / 34)
        for q in range(2):
            pts = []
            for j in range(m):
                a = j * math.tau / m
                c = ring(a)
                g = W.unit(ring(a + 0.01) - c)
                x = W.unit(np.cross(g, W.unit(c)))
                y = np.cross(g, x)
                b = 11 * a + q * math.pi
                pts.append(c + (x * math.cos(round(11) * a + q * math.pi) + y * math.sin(round(11) * a + q * math.pi)) * 12)
            w.rod(pts, 13, 12, 34, dom, normal=W.unit, closed=True)
        n = int(math.tau * base / 88)
        for j in range(n):
            a = (j + 0.5) * math.tau / n
            if math.sin(3 * a + 1.7 * r) < -0.86:               # gaps, where the row has come apart
                continue
            c = ring(a)
            g = W.unit(ring(a + 0.01) - c)
            up = W.unit(c)
            up = W.unit(up - g * (up @ g))
            side = np.cross(g, up)
            b = j * W.GOLDEN
            o = side * math.cos(b) + up * math.sin(b)
            h = W.unit(o + g * 0.55)
            L = 165 + 50 * rng.random()
            blade(w, c + o * 16, h, W.unit(np.cross(h, np.cross(g, o)) + g * 0.0), L, 58, dom, j)
            o2 = -o
            if j % 2 == 0:
                R = 30 + 9 * math.sin(j * 2.1) if j % 8 else 66
                e = c + o2 * (28 + R * 1.25) + g * 12
                if 440 + R < np.linalg.norm(e) < 1150 - R:
                    w.part = "stem"
                    w.rod([c + (e - c) * t for t in (0.2, 0.5, 0.8)], 7, 7, 24, dom, normal=g)
                    bladder(w, e, o2, R, T.after(dom), j, R > 60)
            else:
                blade(w, c + o2 * 16, W.unit(o2 + g * 0.7), W.unit(np.cross(W.unit(o2 + g * 0.7), np.cross(g, o2))), 100, 36, dom, j + 1)
    for k, d in enumerate(T.spread(16, 811, jitter=0.4)):       # what drops off sinks, and lies about the core
        s = T.round_about(d, k * 1.3)
        c = T.ground(d, s, 20, 46)
        bladder(w, c, W.unit(s + d * 0.3), 30, W.TEAMS[k % 3], k, k % 2 == 0)
        for q in (-1, 1):
            b = T.ground(d, s, q * 105, 2)
            w.sow(b, b, W.BED)
        blade(w, T.ground(d, -s, 40, 16), W.unit(-s + d * 0.35), W.unit(d + s * 0.35), 120, 42, W.TEAMS[k % 3], k)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, float=W.TEAMS[2], blade=W.TEAMS[0], tooth=W.TEAMS[0], stem=W.TEAMS[1])


_ax = W.unit((0.2, 0.95, 0.25))
_u, _v = W.tangent_pair(_ax)
_at = lambda a, r, z=0.0: ((_u * math.cos(a) + _v * math.sin(a)) * r + _ax * z).tolist()
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "row": {"pos": _at(2.9, 720, 60), "target": _at(3.5, 640, 0), "fov": 96},
    "over": {"pos": _at(1.6, 1000, 330), "target": _at(2.2, 640, 40), "fov": 88},
    "out": {"pos": _at(3.4, 520, -60), "target": _at(3.8, 960, 40), "fov": 96},
}
PARTS = {"nucleus": "Bessiewentfirst", "membrane": "Bigjelly", "cytoplasm": ("Thereshe", "streams"), "sky": "Tallships"}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "TubeSponge", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "SeaPen", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Turtle", "Mass"), ("Turtle", "Space"), ("Seahorse", "Time"), ("Seahorse", "Charge"), ("Eel", "Charge"), ("Crab", "Mass"), ("Firefish", "Time"))]
HIVES = []
