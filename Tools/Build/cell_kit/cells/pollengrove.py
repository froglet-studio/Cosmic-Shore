"""Inside one flower, among its stamens: a grove of bowed stalks, each with a beam on top that swings on a pivot.

The petals stand all round and close the view; the core is the heart of the flower, and out of the top of it goes one
tall column with five arms, waiting. Every beam is two split sacs that have opened, and what was in them is in the air,
spiked globes no two of which are quite alike.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "pollengrove"
SEED = 487
NAME = "Pollen Grove"
DESCRIPTION = "You are inside a flower. Bowed stalks carry swinging beams heavy with pollen, petals stand all round like cliffs, and one tall column waits in the middle."
ORIGIN = {
    "maker": "a living flower, which is a tree's way of sending itself somewhere else",
    "today": "Hummingbird and the bees visit plants, and carry nothing between them",
    "needs": "pollen that sticks to a hull and grows a new plant where that pilot next slows down",
}
AXIS = W.unit(np.array([0.28, 0.90, 0.34]))
UA, VA = W.tangent_pair(AXIS)


def P(a, r, z):
    return (UA * math.cos(a) + VA * math.sin(a)) * r + AXIS * z


def stamen(w, k, a, tier, dom, sac):
    """Up from the ring under the core, out and over; the beam sits across the end."""
    R = (505, 660, 800)[tier]
    top = (430, 330, 130)[tier] + 60 * math.sin(k * 2.3)
    wob = 0.10 * math.sin(k * 1.7)
    p = lambda t: P(a + wob * t, 300 + (R - 300) * math.sin(min(1, t * 1.25) * math.pi / 2) ** 0.9, -470 + (top + 470) * t ** 1.15)
    pts = [q for q in (p(t) for t in np.linspace(0, 1, 30)) if np.linalg.norm(q) > 440]
    w.part = "filament"
    w.rod(pts, 19, 15, 36, dom, normal=lambda q: W.unit(q - AXIS * np.dot(q, AXIS)), fill=0.94, taper=lambda t: 1.35 - 0.8 * t)
    c, g = pts[-1], W.unit(pts[-1] - pts[-2])
    side = W.unit(np.cross(g, P(a, 1, 0)))
    swing = 0.9 * math.sin(k * 1.31)
    b = W.unit(side * math.cos(swing) + W.unit(P(a, 1, 0)) * math.sin(swing) + AXIS * 0.35 * math.sin(k * 2.7))
    u = W.unit(g - b * np.dot(g, b))
    v = np.cross(b, u)
    c = c + u * 26
    L = 216 - 20 * tier
    w.part = "anther"
    n = 7
    for q in (-1, 1):                                           # two sacs side by side, each split along the top
        for j in range(n):
            t = (j + 0.5) / n * 2 - 1
            r = 27 * (1 - 0.55 * t ** 4)
            bow = u * -34 * t * t
            for i, x in enumerate((-2.5, -1.5, -0.5, 0.5, 1.5)):
                f = v * math.sin(x * 0.72) * q + u * -math.cos(x * 0.72)
                w.add(c + b * L * 0.5 * t + bow + v * q * 26 + f * r, W.frame(b, f), (r * 0.66, 5, L / n * 0.93), W.BLUE if (i + j * 3 + k) % 37 == 0 else sac)
    w.sow(c + u * 34, u, W.LEDGE)
    return c, u


def grain(w, c, r, dom, k, kind):
    """A grain of pollen: studded, grooved or netted."""
    w.part = "pollen"
    rng = np.random.default_rng(k)
    x = W.unit(rng.normal(size=3))
    if kind == 0:                                               # studded all over
        for i, d in enumerate(W.fibonacci(26)):
            w.plate(c + d * r, d, T.round_about(d, i), (r * 0.55, 6, r * 0.55), dom)
            if i % 2:
                w.plate(c + d * (r + r * 0.24), T.round_about(d, i), d, (6, 6, r * 0.38), W.BLUE if i % 6 == 1 else dom)
    elif kind == 1:                                             # three deep grooves from end to end
        for i in range(12):
            if i % 4 == 3:
                continue
            for j in range(5):
                a0, a1 = 0.25 + j * 0.53, 0.25 + (j + 1) * 0.53
                o = T.round_about(x, i * math.tau / 12)
                p, q = c + (x * 1.35 * math.cos(a0) + o * math.sin(a0)) * r, c + (x * 1.35 * math.cos(a1) + o * math.sin(a1)) * r
                w.add((p + q) / 2, W.frame(q - p, o), (max(6, r * 0.46 * math.sin((a0 + a1) / 2)), 6, np.linalg.norm(q - p) * 0.92), dom)
    else:                                                       # a net
        D = W.fibonacci(20)
        for i in range(20):
            for j in np.argsort(-(D @ D[i]))[1:4]:
                if j > i or D[j] @ D[int(np.argsort(-(D @ D[j]))[3])] > D[j] @ D[i] + 1e-9:
                    a, b = c + D[i] * r, c + D[int(j)] * r
                    w.add((a + b) / 2, W.frame(b - a, (a + b) / 2 - c), (10, 8, np.linalg.norm(b - a) * 0.80), dom)


def petals(w):
    """Six, overlapping, standing all round: ribs fanned from the foot, blades hung between them, lips rolled out."""
    for k in range(6):
        a0 = k * math.tau / 6 + 0.2
        inner = k % 2
        col = W.TEAMS[k % 3]
        for i in range(13):
            s = (i - 6) / 6
            wide = 0.60
            R = 930 + (60 if inner else 118) * 1.0 - 26 * s * s
            def p(t, s=s, R=R):
                a = a0 + s * wide * math.sin(math.pi * (0.13 + 0.68 * t)) ** 0.8
                th = -1.12 + 1.86 * t                           # latitude: from under the core to well past the middle
                roll = 1 + 0.02 * math.sin(5 * t + i)
                th -= 0.16 * abs(s) ** 3
                return P(a, R * math.cos(th) * roll, R * math.sin(th))
            ts = np.linspace(0, 1 - 0.13 * abs(s) ** 2.5, 12)
            for j in range(11):
                if (i + j * 2 + k) % 9 == 0 and i % 6:
                    continue
                q0, q1 = p(ts[j]), p(ts[j + 1])
                m = (q0 + q1) / 2
                nb = p((ts[j] + ts[j + 1]) / 2, min(1.0, s + 1 / 6)) - p((ts[j] + ts[j + 1]) / 2, s - 1 / 6)
                w.part = "petal"
                rib = i in (3, 6, 9)
                w.add(m * (0.985 if rib else 1.0), W.frame(q1 - q0, m), (np.linalg.norm(nb) / 2 * (0.86 if s < 1 else 0.6), 10 if rib else 5, np.linalg.norm(q1 - q0) * 0.93), W.BLUE if rib and j % 4 == 1 else col)


def column(w, dom, arm):
    """The one that waits: a fluted column from the core to near the wall, and five arms that catch."""
    w.part = "style"
    T.stem(w, [AXIS * z for z in np.linspace(430, 905, 12)], lambda t: 40 - 12 * t + 26 * math.exp(-t * 9), 10, 36, dom, thick=8, twist=0.8, furrow=0.16)
    for i in range(5):
        o = P(i * math.tau / 5, 1, 0)
        s = np.cross(AXIS, o)
        pts = [AXIS * (900 + 95 * math.sin(t * 1.9)) + o * (24 + 215 * t) - AXIS * 60 * t ** 3 for t in np.linspace(0, 1, 9)]
        w.part = "arm"
        for q in (-1, 1):
            w.rod([x + s * q * 13 for x in pts], 25, 12, 34, arm, normal=AXIS, fill=0.92, taper=lambda t: 1.1 - 0.45 * t)
        for j in range(1, 9):
            for q in (-1, 0, 1):
                w.plate(pts[j] + AXIS * 17 + s * q * 17, s, AXIS + s * q * 0.5, (6, 6, 25), arm)


def build(w):
    _A, B, C = W.TEAMS
    n = 0
    heads = []
    for tier, m in enumerate((9, 12, 15)):
        for i in range(m):
            heads.append(stamen(w, n, (i + 0.5 * (tier % 2)) * math.tau / m + 0.13 * math.sin(n * 2.1), tier, W.TEAMS[tier], T.after(W.TEAMS[tier])))
            n += 1
    column(w, C, B)
    petals(w)
    rng = np.random.default_rng(SEED)
    room = np.array([c for c, _u in heads])
    grains = []
    for i in range(4000):
        d = W.unit(rng.normal(size=3))
        c = d * rng.uniform(500, 860)
        r = rng.choice((30, 40, 52))
        if c @ AXIS < -420 or np.linalg.norm(room - c, axis=1).min() < 150 or any(np.linalg.norm(c - g) < r + q + 95 for g, q in grains):
            continue
        if np.linalg.norm(c - AXIS * np.clip(c @ AXIS, 400, 1000)) < 120:
            continue
        grains.append((c, r))
        grain(w, c, r, W.TEAMS[len(grains) % 3], len(grains), len(grains) % 3)
        if len(grains) >= 44:
            break
    for i, d in enumerate(T.spread(40, 3)):                     # ground to plant in
        w.sow(d * (T.FLOOR + 2), d, W.BED)


SHOTS = {
    "whole": {"pos": (AXIS * 1500 + UA * 1250).tolist(), "target": [0, 0, 0], "fov": 52},
    "grove": {"pos": P(0.35, 760, 330).tolist(), "target": P(1.25, 560, 230).tolist(), "fov": 92},
    "column": {"pos": P(3.2, 420, 640).tolist(), "target": (AXIS * 860).tolist(), "fov": 90},
    "low": {"pos": P(2.2, 760, -230).tolist(), "target": P(3.0, 520, 120).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Beekeeper", "membrane": "Insideflower", "cytoplasm": ("Bee", "clumps"), "sky": "Tulips"}
FLORA = [
    {"species": "Gentian", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "FrostFlower", "element": "Space", "count": 10, "cap": 15, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Charge"), ("Butterfly", "Time"), ("Butterfly", "Mass"), ("Hornet", "Space"), ("PeacockSpider", "Time"), ("Mantid", "Charge"))]
HIVES = [("Bee Hive", "Time")]
