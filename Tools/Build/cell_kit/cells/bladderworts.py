"""Bladderworts: a rootless plant adrift in still water, hung with traps.

Each bladder pumps itself out until its walls are sucked in. A hair is touched, the door gives, and the water rushes in with
whatever touched it, in half a thousandth of a second. Nothing else that grows moves so fast.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "bladderworts"
SEED = 919
NAME = "Bladderworts"
DESCRIPTION = "Long green runners adrift in still water, feathered on every side and hung with traps. The set ones have their walls sucked in. The sprung ones are full and round with the door swung wide, and you can go in past the whiskers and turn around."
ORIGIN = {
    "maker": "a living plant that hunts, and has given up roots to do it",
    "today": "plants here take from the light and are eaten",
    "needs": "a plant that takes the creature that brushes it, and grows a joint with what it took",
}
RUNS = 5


def runner(z):
    a = T.spread(RUNS, 919, jitter=0.3)[z]
    x, y = W.tangent_pair(a)
    R = 570 + 82 * z

    def f(t):
        q = t * math.tau * 0.62 + z * 1.4
        v = W.unit(x * math.cos(q) + y * math.sin(q) + a * 0.42 * math.sin(1.7 * q + z))
        return v * (R + 46 * math.sin(2.6 * q + z))
    return f


def trap(w, p, out, go, S, dom, hair, sprung, k):
    """A bladder hung at p, its mouth looking back along the runner."""
    m = W.unit(-go * 0.8 + out * 0.6)
    s = np.cross(out, go)
    c = p + out * (S * 1.0 + 48) - m * S * 0.05
    w.part = "stalk"
    w.rod([p + out * 19, p + out * 26 + go * 4, c - out * S * 1.02], 9, 9, 14, dom)
    x, _y = W.tangent_pair(m)
    u0 = math.atan2(s @ np.cross(m, x), s @ x)                  # where round the body its flat sides are
    pinch = 0.0 if sprung else 0.42
    prof = lambda v: (S * math.sin(math.pi * (0.05 + 0.80 * v)) ** 0.75, S * (-1.05 + 1.95 * v))
    w.part = "bladder"
    T.turned(w, c, m, prof, 14, 7, dom, thick=7, flute=lambda a: 1 - pinch * abs(math.cos(a - u0)) ** 2)
    lip = c + m * S * 0.93
    r = S * math.sin(math.pi * 0.85) ** 0.75
    w.part = "lip"
    w.ring(lip + m * 9, m, r * (1.10 if sprung else 0.98), 13, 9, 12, hair)
    hinge = W.unit(out * -1 + m * (out @ m))
    g = W.unit(hinge * -0.35 + m) if sprung else W.unit(-hinge)
    for i in range(3):                                          # the door: up and away, or shut
        w.plate(lip + hinge * r * (0.95 if sprung else 0.02) + s * (i - 1) * r * 0.60 + (g * r * 0.75 if sprung else 0), np.cross(s, g), g, (r * 0.52, 6, r * (1.35 if sprung else 1.5) * (1 if i == 1 else 0.8)), T.after(hair) if T.after(hair) != dom else hair)
    w.part = "whisker"
    for z in (-1, 1):                                           # forked whiskers that steer things in
        q = W.unit(m + s * z * 0.75 - hinge * 0.35)
        a = lip + s * z * r * 1.0 - hinge * r * 0.3
        h = lambda t: a + q * S * 1.35 * t + hinge * S * 0.4 * t * t
        w.rod([h(t) for t in np.linspace(0.08, 1, 6)], 7, 7, S * 0.26, hair, taper=lambda t: 1.3 - 0.8 * t)
        for j in range(4):
            b = W.unit(q + s * z * (0.8 if j % 2 else -0.5) + hinge * (0.7 if j > 1 else -0.7))
            w.plate(h(0.36 + 0.2 * j) + b * S * 0.20, np.cross(b, m), b, (6, 5, S * 0.34), hair)


def build(w):
    k = 0
    for z in range(RUNS):
        f = runner(z)
        path = W.resample([f(t) for t in np.linspace(0, 1, 160)], 47)
        dom = W.TEAMS[z % 3]
        bag = T.after(dom, 1 + z // 3)
        hair = T.after(dom, 2 - z // 3)
        w.part = "runner"
        T.stem(w, path, lambda t: 15 - 6 * abs(t - 0.4), 5, 47, dom, thick=6, stagger=0.5)
        n = len(path)
        for i in range(2, n - 1):
            p = path[i]
            go = W.unit(path[i + 1] - path[i - 1])
            x, y = W.tangent_pair(go)
            full = min(1.0, (n - i) / 9, i / 5)
            if i % 6 == 3 and full > 0.8:
                o = x * math.cos(i * 1.45) + y * math.sin(i * 1.45)
                S = 74 + 22 * math.sin(i * 1.7 + z)
                sprung = k % 3 == 1
                trap(w, p, o, go, S * (1.18 if sprung else 1.0), bag, hair, sprung, k)
                k += 1
                if k % 3 == 0:
                    w.sow(p - o * 16, -o, W.LEDGE)
                continue
            if i % 2:
                continue
            w.part = "hair"
            for j in range(4):                                  # a whorl of forked green hairs
                a = j * math.tau / 4 + i * 0.7
                o = x * math.cos(a) + y * math.sin(a)
                g = W.unit(o + go * 0.35)
                L = 92 * full
                w.plate(p + g * (14 + L * 0.5), go, g, (5.5, 4, L), dom)
                for q in (-1, 1):
                    b = W.unit(g + np.cross(go, o) * q * 0.62 + go * 0.2)
                    w.plate(p + g * (16 + L) + b * L * 0.46, go, b, (4.5, 3.5, L * 0.84), dom)
        if z % 2 == 0:                                          # flowers, held up into the air
            i = n // 2 + 1
            p = path[i]
            u = W.unit(p)
            H = min(330, 1060 - np.linalg.norm(p))
            w.part = "scape"
            e = lambda t: p + u * H * t + W.tangent_pair(u)[0] * 26 * math.sin(2.6 * t)
            w.rod([e(t) for t in np.linspace(0.05, 1, 9)], 10, 10, 34, hair)
            for j in range(4):
                a = e(0.52 + 0.16 * j)
                o = T.round_about(u, j * W.GOLDEN + z)
                w.part = "flower"
                q = lambda s_, v: a + o * (16 + 78 * v) + np.cross(u, o) * (s_ - 0.5) * 118 * math.sin(math.pi * (0.16 + 0.68 * v)) + u * (34 * math.sin(math.pi * v) - 30 * v)
                T.sheet(w, q, np.linspace(0, 1, 5), np.linspace(0, 1, 4), bag, thick=5)
                q2 = lambda s_, v: a + o * (12 + 30 * v) + np.cross(u, o) * (s_ - 0.5) * 70 * math.sin(math.pi * (0.2 + 0.6 * v)) + u * (22 + 62 * v)
                T.sheet(w, q2, np.linspace(0, 1, 4), np.linspace(0, 1, 3), bag, thick=5)
    for i, d in enumerate(T.spread(26, 77, jitter=0.5)):
        w.sow(d * (T.FLOOR + 2), d, W.BED)


def _trap(z, i):
    f = runner(z)
    path = W.resample([f(t) for t in np.linspace(0, 1, 160)], 47)
    p, go = path[i], W.unit(path[i + 1] - path[i - 1])
    x, y = W.tangent_pair(go)
    o = x * math.cos(i * 1.45) + y * math.sin(i * 1.45)
    return p, go, o, np.cross(o, go)


P0, G0, O0, S0 = _trap(4, 21)
P1, G1, O1, S1 = _trap(3, 27)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "traps": {"pos": (P0 - G0 * 330 + O0 * 130 + S0 * 270).tolist(), "target": (P0 + O0 * 80).tolist(), "fov": 88},
    "along": {"pos": (P1 - G1 * 420 + O1 * 230 + S1 * 60).tolist(), "target": (P1 + G1 * 160).tolist(), "fov": 96},
    "adrift": {"pos": (P1 - S1 * 480 + O1 * 80).tolist(), "target": P1.tolist(), "fov": 92},
}
PARTS = {"nucleus": "Samovar", "membrane": "Guestsfordinner", "cytoplasm": ("Rod", "clumps"), "sky": "Drifters"}
FLORA = [
    {"species": "Frogspawn", "element": "Space", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Lotus", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Reed", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Tendril", "element": "Charge", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Charge"), ("Copepod", "Space"), ("Tadpole", "Mass"), ("Tadpole", "Time"), ("WaterStrider", "Space"), ("Glasscud", "Charge"))]
HIVES = []
