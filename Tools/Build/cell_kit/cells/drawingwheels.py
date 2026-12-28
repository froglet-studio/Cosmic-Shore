"""A toothed wheel rolls round inside a toothed ring with a pen in one of its holes, and what it leaves is a flower.

Every figure here is one unbroken line. How many petals it has, and how many times round it takes to close, is settled by nothing but the teeth
on the two wheels. The line climbs a little as it goes, so each figure is also a crown that can be flown through.
"""
import math

import numpy as np

import land
import world as W

KEY = "drawingwheels"
SEED = 859
NAME = "Drawing Wheels"
DESCRIPTION = "Toothed wheels roll inside toothed rings and leave flowers drawn on the air, every one a single line. Pick up a line at the pen, ride it petal by petal, and drop through the heart of the figure."
ORIGIN = {
    "maker": "a spinner whose thread is laid by its own rolling",
    "today": "a trail here goes where the flyer goes and has no rule of its own (ECOSYSTEM 41.3)",
    "needs": "a body with two turnings, one inside the other",
}
H = W.frame([0.35, 0.60, 0.72], [0.85, -0.5, 0.0])
SITES = [W.unit(H @ d) for d in W.fibonacci(7)]
#        ring  wheel  pen   (teeth, teeth, share of the wheel's radius)
GEARS = ((96, 36, 0.86), (105, 45, 0.80), (96, 60, 0.62), (105, 30, 0.92), (96, 42, 0.78), (105, 63, 0.66), (96, 28, 0.95))
RING = 226.0


def pen(k, t, share=None):
    """The figure of site k at the turn t, in the plane of its ring."""
    R, r, p = GEARS[k]
    a = RING * r / R
    q = a * (share or p)
    return (RING - a) * math.cos(t) + q * math.cos(t * (R - r) / r), (RING - a) * math.sin(t) - q * math.sin(t * (R - r) / r)


def figure(w, k):
    d = SITES[k]
    x, y = W.tangent_pair(d)
    R, r, p = GEARS[k]
    turns = r // math.gcd(R, r)
    team, trim, third = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    base = 740 + 24 * (k % 3)
    rise = 19 * turns
    for j, (share, lift, colour) in enumerate(((None, 0, team), (p * 0.52, -rise - 14, third))):
        last = turns * math.tau * (0.93 if j == 0 else 1.0)
        ts = np.linspace(0, last, 260 * turns)
        pts = []
        for t in ts:
            u, v = pen(k, t, share)
            pts.append(d * (base + lift + rise * t / (turns * math.tau)) + x * u + y * v)
        pts = np.array(pts)
        w.part = "figure" if j == 0 else "inner"
        L = float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
        w.rod(pts, 17 if j == 0 else 11, 6, 25, colour, normal=lambda _c: d, fill=0.90)
    t = turns * math.tau * 0.93                                  # the wheel where it has got to, with the pen standing in its hole
    a = RING * r / R
    c0 = d * (base + rise + 22)
    hub = c0 + (x * math.cos(t) + y * math.sin(t)) * (RING - a)
    turn = -t * (R - r) / r
    w.part = "wheel"
    m = max(12, r // 2)
    for i in range(m):
        e = turn + math.tau * i / m
        o = x * math.cos(e) + y * math.sin(e)
        g = np.cross(d, o)
        w.plate(hub + o * (a - 19), d, g, (17, 9, math.tau * (a - 19) / m * 0.9), trim)
        if i % 2 == 0:
            w.plate(hub + o * (a - 4), d, o, (11, 9, 11), trim)
    for i in range(5):
        e = turn + math.tau * i / 5
        o = x * math.cos(e) + y * math.sin(e)
        w.plate(hub + o * (a - 28) * 0.55, d, o, (13, 8, (a - 28) * 0.72), W.BLUE)
    u, v = pen(k, t)
    nib = c0 + x * u + y * v
    w.part = "pen"
    lean = W.unit(d + 0.35 * x * math.cos(t) + 0.35 * y * math.sin(t))
    for i in range(6):                                           # a hollow pencil, sharpened
        e = math.tau * (i + 0.5) / 6
        px, py = W.tangent_pair(lean)
        o = px * math.cos(e) + py * math.sin(e)
        for z, long in ((86, 72), (161, 72)):
            w.plate(nib + lean * z + o * 17, o, lean, (17, 6, long), team if i % 2 else W.BLUE)
        w.plate(nib + lean * 28 + o * 10, W.unit(o - lean * 0.33), lean + o * 0.33, (11, 5, 38), third)
    w.part = "ring"                                              # the ring, its teeth inward
    n = 48
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        o = x * math.cos(e) + y * math.sin(e)
        g = np.cross(d, o)
        w.plate(c0 + o * (RING + 27), d, g, (27, 11, math.tau * (RING + 27) / n * 0.93), third if i % 8 == 0 else W.BLUE)
        w.plate(c0 + o * (RING + 6), d, o, (11, 9, 10), trim)
    if k % 2 == 0:
        w.sow(nib + lean * 210, lean, W.BASKET)


def band(w):
    """Engraver's work on the ground: strands in step that weave round the world in four belts, as on a banknote."""
    for j, (lat, strands, waves, swing) in enumerate(((0.0, 6, 14, 0.20), (0.62, 5, 11, 0.16), (-0.62, 5, 11, 0.16), (1.12, 4, 7, 0.13), (-1.12, 4, 7, 0.13))):
        for s in range(strands):
            pts = []
            for e in np.linspace(0, math.tau, 420, endpoint=False):
                ph = waves * e + math.tau * s / strands
                la = lat + swing * math.sin(ph)
                r = 460 + 7 * math.cos(ph) * (1 if s % 2 else -1) + 3.4 * s
                pts.append(H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)]) * r)
            w.part = "belt"
            w.rod(np.array(pts), 9, 4, 33, W.TEAMS[(s // 2 + j) % 3] if s % 2 == 0 else W.BLUE, normal=lambda c: c, closed=True, fill=0.9)
    w.part = "paper"
    rows = 24
    for j in range(rows):
        t = math.pi * (j + 0.5) / rows
        m = max(4, round(math.tau * 440 * math.sin(t) / 66))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            p = H @ np.array([math.sin(t) * math.cos(e), math.sin(t) * math.sin(e), math.cos(t)])
            w.plate(p * 440, p, np.cross(H[:, 2], p), (50, 5, math.tau * 440 * math.sin(t) / m * 0.93), W.BLUE)
            if (i * 3 + j * 5) % 23 == 0:
                w.sow(p * 478, p, (W.BED, W.CLIMB, W.LEDGE, W.WATER)[(i + j) % 4])


def build(w):
    for k in range(7):
        figure(w, k)
    band(w)
    land.first(w, "pen", "wheel", "figure", "inner", "ring", "belt")


def by(k, p, q, r, tr, fov=88):
    d = SITES[k]
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * p + b * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": (a if abs(p) + abs(q) < 120 else d).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 52},
    "figure": by(0, 40, 30, 1130, 700, 84),
    "side": by(1, 330, 230, 960, 780),
    "under": by(2, 90, 160, 540, 860, 100),
    "wheel": by(3, 250, -260, 1040, 800),
}
PARTS = {"nucleus": "Gears", "membrane": "Nineintheair", "cytoplasm": ("Cartload", "streams"), "sky": "Straightthrough"}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Rose", "element": "Charge", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Space", 4), ("Hummingbird", "Charge", 5), ("Beetle", "Mass", 5), ("Swallow", "Time", 6), ("Firefly", "Charge", 5), ("Dragonfly", "Time", 4))]
HIVES = []
