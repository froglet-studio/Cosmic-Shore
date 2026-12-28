"""Iron ground so fine that it pours, and the core is a magnet: a skin of black liquid that has stood up in spikes.

The lines it is standing along are drawn in. The spikes are longest where they are closest, at the two ends, and lie down flat round the middle.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import limb

KEY = "itlikesyou"
SEED = 1447
NAME = "Hold Still, It Likes You"
DESCRIPTION = "Take some iron and grind it until it forgets it is a metal. Put it in oil and it pours like ink. Now bring a magnet. The ink gets up. It stands in spikes, all the same distance apart, because each spike would like to reach the magnet's far end and none of them can bear the others. Take the magnet away and it lies down again and denies everything. The core is the magnet. Ride a line of force from one end over to the other, then come down between the spikes, slowly, and go in where the skin has torn."
ORIGIN = {
    "maker": "a magnet, and a spoonful of iron too fine to be iron",
    "today": "the spikes stand and stay standing, whatever goes past",
    "needs": "a liquid that rises toward a vessel that carries a charge and falls flat when it has gone",
}
INK, POOL, FORCE = W.TEAMS
UP = W.unit([0.34, 1.0, 0.16])
Z = np.array([0.0, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)
SKIN = 560


def torn(d):
    """The hole in front, with a ragged edge."""
    a = math.atan2(float(d @ UP), float(d @ X))
    return float(d @ Z) > 0.70 + 0.07 * math.sin(5 * a) + 0.04 * math.sin(11 * a)


def spike(w, d, tall, wide):
    """One of them: a cone with a hollow foot, drawn in below its shoulders like a flame, leaning the way the force goes."""
    pole = math.copysign(1.0, float(d @ UP))
    lean = W.unit(UP * pole - d * float(UP * pole @ d)) if abs(float(d @ UP)) < 0.985 else np.zeros(3)
    g = W.unit(d + lean * 0.42 * (1 - abs(float(d @ UP))))
    x, y = W.tangent_pair(g)
    foot = d * SKIN
    rows = max(3, int(tall / 62))
    for k in range(rows):
        t0, t1 = k / rows, (k + 1) / rows
        r0, r1 = (wide * (0.16 + 0.84 * (1 - t) ** 1.7) for t in (t0, t1))
        m = 8 if k == 0 else 7 if k < rows - 1 else 5
        for j in range(m):
            a = math.tau * (j + 0.5 * (k % 2)) / m
            o = x * math.cos(a) + y * math.sin(a)
            p, q = foot + g * tall * t0 + o * r0, foot + g * tall * t1 + o * r1
            w.part = "spike"
            w.plate((p + q) / 2, np.cross(np.cross(g, o), W.unit(q - p)), W.unit(q - p),
                    (math.tau * (r0 + r1) / 2 / m * 0.90, 11, np.linalg.norm(q - p) * 0.94), INK)
    w.part = "tip"
    w.plate(foot + g * (tall + 16), x, g, (13, 13, 40), W.BLUE)


def ink(w):
    seats = []
    for i, d in enumerate(W.fibonacci(118)):
        if torn(d):
            continue
        h = abs(float(d @ UP))
        tall = 110 + 330 * h ** 1.6 + 22 * math.sin(i * 2.4)
        spike(w, d, tall, 78)
        seats.append(d)
    S = np.array(seats)
    for i, d in enumerate(W.fibonacci(620)):                                 # the pool they stand up out of, low between them
        if torn(d):
            continue
        near = math.acos(min(1.0, float((S @ d).max())))
        if near < 0.125:
            continue
        w.part = "pool"
        w.plate(d * (SKIN - 22 + 60 * max(0, 0.20 - near)), d, W.tangent_pair(d)[0], (70, 12, 70), POOL)
    n = 64
    for j in range(n):                                                       # the lip of the hole, still wet
        a = math.tau * j / n
        c = 0.70 + 0.07 * math.sin(5 * a) + 0.04 * math.sin(11 * a)
        d = W.unit(Z * c + (X * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - c * c))
        w.part = "lip"
        w.plate(d * (SKIN - 6), W.unit(d - Z * 0.4), np.cross(d, Z), (30, 24, 44), W.BLUE)


def force(w):
    """The lines: out of one end, over, and in at the other, wider the further out they started."""
    for ring, (out, count) in enumerate(((1010, 7), (1120, 6))):
        for j in range(count):
            f = math.tau * (j + 0.5 * ring) / count + 0.62
            o = X * math.cos(f) + Z * math.sin(f)
            if float(o @ Z) > 0.93:
                continue
            P = []
            for t in np.linspace(0.42, math.pi - 0.42, 60):
                r = out * math.sin(t) ** (0.34 if ring else 0.42)
                P.append((o * math.sin(t) + UP * math.cos(t)) * max(r, 800))
            limb(w, P, (9, 12, 9), 4, 46, 9, "force", FORCE, band=6)
            for s in (0.30, 0.62):                                           # and which way it runs
                k = int(len(P) * s)
                g = W.unit(P[k + 1] - P[k - 1])
                side = np.cross(g, W.unit(P[k]))
                for q in (-1, 1):
                    w.part = "arrow"
                    w.plate(P[k] + side * q * 44 - g * 30, W.unit(P[k]), W.unit(g - side * q * 0.9), (15, 13, 66), FORCE)


def build(w):
    ink(w)
    force(w)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, Z, 240)
    for k, p in enumerate(e.places(44, 40, 105, low=440)):                   # drops that jumped too soon
        w.part = "drop"
        g = W.unit(p)
        x, _y = W.tangent_pair(g)
        s = rng.uniform(0.8, 1.3)
        w.plate(p, x, g, (26 * s, 26 * s, 40 * s), INK if k % 3 else POOL)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 900), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tip", "spike", "lip", "force", "arrow", "pool")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1160, UP * 0, 112),
    "spikes": eye(UP * 940 + X * 560 + Z * 200, UP * 520, 98),
    "line": eye(-X * 1130 + UP * 260, UP * 120, 104),
    "back": eye(-Z * 1130 - UP * 220, UP * 0, 108),
}
PARTS = {"nucleus": "Linked", "membrane": "Shallibemother", "cytoplasm": ("Reading", "funnel"), "sky": "Allpoints"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Teasel", "element": "Mass", "count": 2, "cap": 4, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 4), ("Stingray", "Charge", 3), ("Pike", "Time", 4), ("Porcupine", "Space", 3))]
HIVES = []
