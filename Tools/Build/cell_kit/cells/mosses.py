"""A cushion of moss at the size of a mite: a forest that has no wood in it at all.

A moss is a stem of spiral leaves with a single wire rising from its tip, and on the wire an urn. When the urn is ripe its
lid falls and a ring of teeth is left round the mouth, which open in dry air and shut in damp, and let the spores out a
few at a time. Every urn here is open.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "mosses"
SEED = 239
NAME = "Moss Giants"
DESCRIPTION = "Moss grown as tall as redwoods, each stalk nodding under an open urn. Climb a wire, dive between the teeth of an urn, and fly out through its split side."
ORIGIN = {
    "maker": "living moss, the oldest forest there is, whose urns open and shut with the weather",
    "today": "Haircap and StarMoss grow small shoots from a crystal, without an urn that opens",
    "needs": "a plant with a part that opens in one phase of the cell and shuts in another, and frees seeds only while open",
}
SHOOTS = T.spread(30, 57, jitter=0.4)


def urn(w, mouth_to, base, R, L, dom, k):
    """A ribbed urn hung mouth first, split down one side, with two rings of teeth round the mouth."""
    g = W.unit(mouth_to)
    u, v = W.tangent_pair(g)
    prof = lambda t: R * (0.30 + 0.86 * math.sin(math.pi * min(1, 0.10 + 0.72 * t)) ** 0.8)
    n, rows = 14, 6
    w.part = "urn"
    for j in range(rows):
        t0, t1 = j / rows, (j + 1) / rows
        for i in range(n):
            if i in (0, 1) and 1 <= j <= 4:
                continue
            a = i * math.tau / n + k
            o = u * math.cos(a) + v * math.sin(a)
            p, q = base + g * L * t0 + o * prof(t0), base + g * L * t1 + o * prof(t1)
            c = (prof(t0) + prof(t1)) / 2
            w.add((p + q) / 2, W.frame(q - p, o), (math.tau * c / n * 0.86, 5, np.linalg.norm(q - p) * 0.90), W.BLUE if i % 7 == 3 else dom)
    rim = base + g * L
    w.part = "rim"
    w.ring(rim + g * 5, g, prof(1.0) * 1.05, 9, 8, 18, W.BLUE)
    w.part = "tooth"
    for i in range(16):
        a = i * math.tau / 16 + k
        o = u * math.cos(a) + v * math.sin(a)
        h = W.unit(g + o * (0.62 if i % 2 else 0.22))
        s = rim + g * 12 + o * prof(1.0) * 1.03
        for j, (at, L2, b) in enumerate(((0.0, 25, 10), (25, 21, 6.5), (46, 17, 3.6))):
            h2 = W.unit(h + o * 0.22 * j)
            w.plate(s + h * at + h2 * L2 / 2, W.unit(o - h2 * np.dot(o, h2)), h2, (b, 2.6, L2 * 0.92), dom)


def shoot(w, d, k, dom):
    H = (350, 150, 250)[k % 3]
    o = T.round_about(d, k * 2.1)
    stem = lambda t: d * (T.FLOOR + 4 + H * t) + o * H * 0.14 * t * t
    w.part = "stem"
    w.rod([stem(t) for t in np.linspace(0, 1, 10)], 15, 15, 30, dom, taper=lambda t: 1.1 - 0.4 * t)
    n = int(H / 5.4)
    x, y = W.tangent_pair(d)
    for i in range(n):                                          # leaves by the golden angle, the way every moss sets them
        t = 0.05 + 0.95 * i / n
        a = i * W.GOLDEN + k
        s = x * math.cos(a) + y * math.sin(a)
        L = (62 + H * 0.12) * (0.55 + 0.75 * math.sin(math.pi * (0.12 + 0.80 * t)))
        g = W.unit(s + d * (0.35 + 0.9 * t ** 2))
        c = stem(t) + s * 9
        g2 = W.unit(g - d * 0.55)
        w.part = "leaf"
        f = W.unit(d - g * np.dot(d, g))
        w.plate(c + g * L * 0.25, f, g, (L * 0.24, 3, L * 0.48), dom)
        w.plate(c + g * L * 0.49 + g2 * L * 0.22, W.unit(d - g2 * np.dot(d, g2)), g2, (L * 0.15, 2.4, L * 0.42), W.BLUE if i % 9 == 0 else dom)
    top = stem(1.0)
    S = (270, 250, 340)[k % 3]
    s = T.round_about(d, k * 1.3 + 0.8)
    wire = lambda t: top + d * S * (t - 0.30 * t ** 4) + s * S * (0.10 * t + 0.40 * t ** 4)
    w.part = "wire"
    for h in range(2):                                          # the wire is two threads wound together, which is how it turns
        pts = []
        for t in np.linspace(0.0, 1, 60):
            g = W.unit(wire(min(1, t + 0.01)) - wire(t - 0.01))
            a, b = W.tangent_pair(g)
            q = t * 15 + h * math.pi
            pts.append(wire(t) + (a * math.cos(q) + b * math.sin(q)) * 4.6)
        w.rod(pts, 5.4, 5.4, 25, W.TEAMS[(W.TEAMS.index(dom) + 1) % 3] if h else dom)
    tip = wire(1.0)
    g = W.unit(s * 1.0 - d * (0.10 if k % 2 else 0.55))
    urn(w, g, tip + g * 4, (54, 40, 48)[k % 3], (142, 108, 128)[k % 3], dom, k)
    w.sow(stem(0.55) + T.round_about(d, k) * 20, W.unit(T.round_about(d, k) + d * 0.5), W.CLIMB)
    for i in range(4):
        b = T.ground(d, T.round_about(d, i * math.tau / 4 + k), 96, 2)
        w.sow(b, b, W.BED)
    w.sow(top + d * 8 - s * 26, d, W.LEDGE)


def build(w):
    for k, d in enumerate(SHOOTS):
        shoot(w, d, k, W.TEAMS[(k // 3 + k) % 3])
    w.part = "thread"                                           # the felt the cushion begins as, branching over the ground
    for k, d in enumerate(SHOOTS):
        for i in range(5):
            a = i * math.tau / 5 + k
            pts = [T.ground(d, T.round_about(d, a + 0.45 * math.sin(3 * t + i)), 30 + 135 * t, 3) for t in np.linspace(0, 1, 9)]
            w.rod(pts, 5.5, 4, 23, W.TEAMS[(k + i) % 3], normal=W.unit, taper=lambda t: 1.2 - 0.6 * t)
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, leaf=W.TEAMS[0], urn=W.TEAMS[2], stem=W.TEAMS[1], wire=W.TEAMS[1], tooth=W.TEAMS[1], thread=W.TEAMS[1])


D0 = SHOOTS[4]
S0 = T.round_about(D0, 4 * 1.3 + 0.8)
TOP = D0 * (T.FLOOR + 4 + 150 + 175) + S0 * 135
SHOTS = {
    "whole": {"azimuth": 38, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "urn": {"pos": (TOP + S0 * 330 - D0 * 150).tolist(), "target": TOP.tolist(), "fov": 74},
    "stalks": {"pos": (W.unit(D0 + S0 * 0.5) * 760).tolist(), "target": (W.unit(D0 - S0 * 0.6) * 700).tolist(), "fov": 90},
    "floor": {"pos": (W.unit(D0 + S0 * 0.38) * 530).tolist(), "target": (D0 * 640).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Chromatin", "membrane": "Toadstools", "cytoplasm": ("Sprig", "clumps"), "sky": "Shafts"}
FLORA = [
    {"species": "PixieCup", "element": "Time", "count": 18, "cap": 26, "sites": W.BED, "scale": 1.2},
    {"species": "ReindeerLichen", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.0},
    {"species": "Sundew", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.1},
    {"species": "Earthstar", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.1},
    {"species": "BeardLichen", "element": "Space", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Saxifrage", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("PeacockSpider", "Time"), ("PeacockSpider", "Mass"), ("Weaver", "Space"), ("Beetle", "Charge"), ("Ant", "Time"), ("Glasscud", "Time"), ("Spore", "Time"))]
HIVES = []
