"""An emperor moth with his feathers up, and one thread of scent on the night air. He has never seen her. She is miles off.

His antennae are combs, made to be blown through: ribs off a stem, ribs off the ribs, so that almost nothing in the wind gets past. What he is after is
drawn here as the ribbons it really comes in, for a scent does not spread out like a stain. It comes torn, with clean air between.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "downwind"
SEED = 859
NAME = "Miles Downwind"
DESCRIPTION = "A moth has caught one thread of scent, and his feathers are up. Race the trough between the double combs from his brow to the very tip, slip out between two ribs, and follow the torn ribbons of scent back over the top."
ORIGIN = {
    "maker": "a creature that finds its mate by her scent alone, and grew two great combs to strain the night for it",
    "today": "creatures here find what they want by looking; nothing leaves a trail of scent",
    "needs": "a trail left on the air that only one kind of creature can follow",
}
UP = W.unit(np.array([0.05, 0.12, 0.99]))
EX, EY = W.tangent_pair(UP)
BROW = -UP * 880


def go(p):
    return np.asarray(p, float)


def stem(side, f):
    """The stem of one antenna: out from the brow, round the core and in again towards the top."""
    a = -1.16 + 2.42 * f                                                  # from low beside the head to high near the middle line
    r = 800 + 26 * math.sin(math.pi * f)
    return EX * side * math.cos(a) * r + UP * math.sin(a) * r + EY * (70 * math.sin(math.pi * f) - 30)


def comb(w, side):
    n = 46
    for k in range(n):
        f = 0.03 + 0.95 * k / (n - 1)
        c, t = stem(side, f), W.unit(stem(side, f + 0.004) - stem(side, f - 0.004))
        o = W.unit(c - EY * (c @ EY))
        long = 322 * math.sin(math.pi * (0.07 + 0.88 * f)) ** 0.62
        for inout in (1, -1):
            for lift in (1, -1):
                reach = long * (1.0 if inout > 0 else 0.98)
                pts = []
                for s in np.linspace(0.05, 1, 12):
                    e = 0.36 + 0.16 * s                                    # the double comb opens like a book
                    p = c + (o * inout * math.cos(e) + EY * lift * math.sin(e)) * reach * s + t * reach * (0.10 + 0.34 * s * s)
                    q = np.linalg.norm(p)
                    pts.append(go(p * min(1, 1150 / q) * max(1, 440 / (q * min(1, 1150 / q)))))
                w.part = "rib"
                w.rod(pts, 18, 9, 46, W.TEAMS[2], normal=lambda p: EY, taper=lambda s: 1.25 - 0.6 * s)
                if k % 2 == 0:                                             # hairs off the rib, pale, in one row
                    P = W.resample(np.array(pts), 40)
                    for i in range(1, len(P)):
                        g = W.unit(P[i] - P[i - 1])
                        w.part = "hair"
                        w.plate(go(P[i] + EY * lift * 20 + t * 6), go(np.cross(g, EY)), go(W.unit(EY * lift + g * 0.6)), (6, 5, 24), W.BLUE)
    w.part = "stem"
    w.rod([go(stem(side, f)) for f in np.linspace(-0.02, 1, 60)], 40, 34, 44, W.TEAMS[2], normal=lambda p: EY, taper=lambda s: 1.3 - 0.85 * s)


def head(w):
    """A furry brow, two eyes, and a ruff of scales behind."""
    c = BROW
    for i, n in enumerate(W.fibonacci(420)):
        if n @ UP < -0.75:
            continue
        p = c + n * np.array(205.0)
        side = 1 if n @ EX > 0 else -1
        if np.linalg.norm(p - (c + EX * side * 170 - EY * 60 + UP * 20)) < 128:
            continue
        if np.linalg.norm(p) > 1150 or np.linalg.norm(p) < 440:
            continue
        w.part = "fur"
        lay = W.unit(W.unit(np.cross(np.cross(n, UP), n) + 1e-6) * 0.8 + n * 0.75)
        w.plate(go(p + n * 14 * (i % 3)), go(np.cross(np.cross(lay, n), lay)), go(lay), (27, 12, 58), W.TEAMS[0])
    for side in (1, -1):
        e = c + EX * side * 176 - EY * 62 + UP * 22
        out = W.unit(EX * side * 0.8 - EY * 0.55)
        for n in W.fibonacci(230):
            if n @ out < -0.15:
                continue
            w.part = "eye"
            w.plate(go(e + n * 112), go(n), go(np.cross(n, out + 0.01)), (25, 9, 25), W.BLUE if n @ W.unit(out + UP * 0.6) > 0.90 else W.TEAMS[1])
    for ring, (r, m, tall) in enumerate(((276, 32, 150), (370, 42, 170), (462, 52, 150))):     # the ruff, like a fur collar
        for j in range(m):
            a = math.tau * (j + 0.5 * (ring % 2)) / m
            o = EX * math.cos(a) + EY * math.sin(a)
            base = o * r - UP * (868 - 10 * ring)
            g = W.unit(o * (0.5 + 0.35 * ring) + UP * (0.95 - 0.25 * ring))
            w.part = "ruff"
            w.rod([go(base + g * tall * s - UP * 30 * s * s) for s in np.linspace(0, 1, 5)], math.tau * r / m * 0.74, 15, 44, W.TEAMS[0], normal=lambda p, o=o: o, taper=lambda s: 1.1 - 0.7 * s)


def scent(w):
    """Torn ribbons from over the top, some straight through the combs, each with clean air on both sides."""
    for k in range(15):
        a = math.tau * k / 15 + 0.2
        o = EX * math.cos(a) * 1.1 + EY * math.sin(a)
        pts = []
        for s in np.linspace(0, 1, 60):
            b = 0.10 + (1.75 + 0.25 * math.sin(k * 2.1)) * s
            r = 560 + 60 * math.sin(k * 1.7) + 90 * math.sin(5.0 * s + k) + 330 * (1 - s) ** 2
            q = W.unit(UP * math.cos(b) + W.unit(o + np.cross(UP, o) * 0.35 * math.sin(4 * s + k)) * math.sin(b))
            pts.append(go(q * min(1110, r)))
        if abs(math.sin(a)) < 0.35:                                       # none along the combs' own plane, where the ribs are
            continue
        P = W.resample(np.array(pts), 44)
        w.part = "scent"
        cut = 5 + k % 4
        for i in range(len(P) - 1):
            if i % (cut + 4) >= cut:                                      # torn
                continue
            u = W.unit(P[i + 1] - P[i])
            n = W.unit(P[i])
            x = np.cross(u, n)
            turn = 0.55 * math.sin(i * 0.4 + k)
            w.plate(go((P[i] + P[i + 1]) / 2), go(n * math.cos(turn) + x * math.sin(turn)), go(u), (44 + 16 * math.sin(i * 0.7), 14, 41), W.TEAMS[1])
        if k % 2:
            w.sow(go(P[len(P) // 2] * 1.05), go(W.unit(P[len(P) // 2])), W.WATER)
    for k in range(18):
        f = 0.10 + 0.8 * (k // 2) / 8
        side = 1 if k % 2 else -1
        p = stem(side, f) + EY * 46
        w.sow(go(p), go(EY), (W.CLIMB, W.LEDGE, W.BED)[k // 2 % 3])


def plume(w):
    """The rest of the scent, torn thinner the further it has come: long threads that curl and break, each a road."""
    e = setting.Empty(w, -EY * 1130 - UP * 60, 430)
    way = lambda p: np.cross(EX, p) + EX * 420 * math.sin(p @ UP / 170 + p @ EY / 300) + 130 * W.unit(p) * math.sin(p @ EX / 140)
    for k, L in enumerate(e.lines(70, way, 900, 58, 165)):
        w.part = "thread"
        P = W.resample(L, 38)
        for i in range(len(P) - 1):
            if (i + 3 * k) % 9 == 8:                                          # where the wind has torn it
                continue
            t = W.unit(P[i + 1] - P[i])
            n = W.unit(P[i])
            x = np.cross(t, n)
            a = 0.35 * i + k
            w.plate((P[i] + P[i + 1]) / 2, W.unit(n * math.cos(a) + x * math.sin(a)), t, (24 + 20 * math.sin(math.pi * i / len(P)), 6, 34), W.TEAMS[1] if k % 3 else W.BLUE)
    e.see()
    w.part = "pollen"
    for k, p in enumerate(e.places(60, 62, 150)):                               # and what else is on the air at night
        for d in W.fibonacci(8):
            w.plate(p + d * 21, d, W.tangent_pair(d)[0], (20, 11, 20), W.TEAMS[0])


def build(w):
    for side in (1, -1):
        comb(w, side)
    head(w)
    scent(w)
    plume(w)
    land.first(w, "eye", "stem", "rib", "ruff", "fur", "scent", "hair")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye(-EY * 1130 - UP * 60, -UP * 40, 108),
    "trough": eye(stem(1, 0.20) - EY * 90, stem(1, 0.42) - EY * 40, 100, -EY),
    "face": eye(-EY * 690 - UP * 560 + EX * 210, BROW + UP * 40 - EY * 60, 100),
    "scent": eye(UP * 800 + EY * 500, UP * 500 - EY * 620, 100),
    "side": eye(stem(-1, 0.5) - EY * 560 + EX * 220, stem(-1, 0.56), 96),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Roots", "cytoplasm": ("Dust", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plume", "Time"), ("Glasscud", "Time"), ("Wisp", "Space"), ("Spore", "Charge"), ("Isopod", "Mass"))]
HIVES = []
