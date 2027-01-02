"""Sycamore keys: a seed on one wing, and no engine. It falls off the tree and is a helicopter at once.

The wing is heavy along its front edge and at the root, so it cannot help but spin, and the spinning holds it up long enough for
a wind to take it out from under its mother. The threads show where each has been.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "keys"
SEED = 971
NAME = "Sycamore Keys"
DESCRIPTION = "October, and the sycamores are letting go of their keys. Every one is a wing with a seed for an engine, and it screws itself down through the air and leaves its track behind it. Ride a spiral from the branch to the ground, and mind the blade."
ORIGIN = {
    "maker": "a living tree that builds aircraft",
    "today": "seeds here drift, whatever their shape",
    "needs": "a seed that spins, and flies the way its wing makes it",
}
TREES = 6


def key(w, c, up, a, S, wing, seed, pitch=0.22):
    """One winged seed, spinning about `up`, its blade pointing at the angle a."""
    x, y = W.tangent_pair(up)
    o = x * math.cos(a) + y * math.sin(a)
    e = np.cross(up, o)

    def f(u, v):                                                # straight in front, bellied behind, curled at the tip
        chord = S * (0.13 + 0.36 * math.sin(math.pi * min(1, 0.10 + 0.80 * v)) ** 1.2)
        return c + o * S * (0.16 + 0.98 * v) + e * (S * 0.05 - chord * u) + up * S * (0.16 * v * v + pitch * 0.5 * u * (0.4 + v))
    w.part = "wing"
    T.sheet(w, f, (0, 0.16, 0.44, 0.72, 1.0), np.linspace(0, 1, 9), lambda i, j: seed if i == 0 else wing, thick=6)
    w.part = "seed"
    T.turned(w, c - o * S * 0.02, o, lambda v: (S * 0.125 * math.sin(math.pi * (0.08 + 0.84 * v)), S * (-0.17 + 0.33 * v)), 7, 4, seed, thick=9)


def build(w):
    feet = T.spread(TREES, 971, jitter=0.3)
    k = 0
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        wing = T.after(dom, 1 + (i // 3) % 2)
        seed = T.after(dom, 2 - (i // 3) % 2)
        lean = T.round_about(d, i * 2.0)
        at = lambda t: d * (T.FLOOR + 5 + 430 * t) + lean * 46 * math.sin(2 * t)
        w.part = "trunk"
        T.stem(w, [at(t) for t in np.linspace(0, 1, 16)], lambda t: 40 - 17 * t + 20 * math.exp(-9 * t), 8, 32, dom, thick=9, stagger=0.5)
        x, y = W.tangent_pair(d)
        goals = []
        for j in range(34):
            a, r = j * W.GOLDEN + i, 330 * math.sqrt((j + 0.5) / 34)
            goals.append(W.unit(d * 1010 + (x * math.cos(a) + y * math.sin(a)) * r) * (1085 - 150 * (r / 330) ** 2))
        wood = T.reach(w.rng, [at(0.72), at(0.80), at(0.88)], goals, 42, kill=1.0, hold=0.45)
        w.part = "limb"
        T.limbs(w, wood, lambda load: 8 + 3.2 * math.sqrt(load), dom)
        for j, (p, g) in enumerate(T.ends(wood)):
            if j % 3 == 1 and np.linalg.norm(p) < 1080:         # a pair still joined, hanging like a moustache
                w.part = "pair"
                w.rod([p, p - d * 20, p - d * 38], 6, 6, 18, dom)
                s = T.round_about(d, j * 1.9)
                for z in (-1, 1):
                    h = W.unit(s * z - d * 0.55)
                    w.plate(p - d * 46 + s * z * 9, d, h, (17, 12, 20), seed)
                    w.plate(p - d * 46 + s * z * 9 + h * 48, np.cross(h, d), h, (30, 5, 70), wing)
            else:                                               # the last leaves, five lobes each
                w.part = "leaf"
                for z in range(5):
                    b = (z - 2) * 0.66
                    o = W.unit(g + T.round_about(d, j) * 0.3)
                    s = W.unit(np.cross(d, o))
                    h = W.unit(o * math.cos(b) + s * math.sin(b))
                    w.plate(p + h * 32, W.unit(d + o * 0.3), h, (19, 4, 40 - 5 * abs(z - 2)), dom)
        for j in range(5):                                      # and what is in the air under it
            a0 = j * math.tau / 5 + 0.4 + i
            o = W.unit(x * math.cos(a0) + y * math.sin(a0))
            top = W.unit(d * 1000 + o * (170 + 50 * (j % 3))) * 930
            low = W.unit(d * 700 + o * (300 + 70 * (j % 2))) * (560 + 55 * (j % 4))
            ax = W.unit(top - low)
            u, v = W.tangent_pair(ax)
            r = 42 + 8 * (j % 2)
            m = 3.2 + 0.5 * (j % 3)
            spin = lambda t: a0 * 3 + m * math.tau * t
            p = lambda t: top + (low - top) * t + (u * math.cos(spin(t)) + v * math.sin(spin(t))) * r * min(1, 3 * t)
            w.part = "track"
            w.rod([p(t) for t in np.linspace(0.02, 0.80, 70)], 6, 5, 24, seed, taper=lambda t: 0.6 + 0.6 * t)
            key(w, low, W.unit(low * 0.6 + ax), spin(1.0), 215 + 30 * math.sin(k * 2.2), wing, seed)
            if j % 2 == 0:
                key(w, p(0.42) * 0.55 + (top + (low - top) * 0.42) * 0.45, W.unit(low * 0.6 + ax), spin(0.42) + 1.4, 120, wing, seed)
            k += 1
        for j in range(4):                                      # on the ground: some flat, some standing where they stuck, some sprouted
            o = T.round_about(d, i + 0.5 + j * math.tau / 4)
            q = T.ground(d, o, 190 + 35 * (j % 2), 24 if j % 2 else 66)
            key(w, q, W.unit(q) if j % 2 else W.unit(o + d * 0.5), j * 1.7 + i, 105, wing, seed)
            b = T.ground(d, T.round_about(d, i + j * math.tau / 4 - 0.3), 130, 2)
            w.sow(b, b, W.BED)


F = T.spread(TREES, 971, jitter=0.3)
D0 = F[2]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "falling": {"pos": (D0 * 700 + X0 * 620).tolist(), "target": (D0 * 740).tolist(), "fov": 92},
    "under": {"pos": (D0 * 540 + Y0 * 330).tolist(), "target": (D0 * 900 - Y0 * 40).tolist(), "fov": 98},
    "above": {"pos": (D0 * 960 + X0 * 520 + Y0 * 200).tolist(), "target": (D0 * 620 + X0 * 80).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Isthistheone", "membrane": "Insideflower", "cytoplasm": ("Hedgerow", "streams"), "sky": "Askingforafriend"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "LanternCap", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "FallFern", "element": "Space", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.9},
    {"species": "Earthstar", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Mass"), ("Owl", "Space"), ("Samara", "Charge"), ("Swift", "Time"), ("Hare", "Charge"), ("Beetle", "Mass"))]
HIVES = [("Bee Hive", "Space")]
