"""A street lamp, with no street.

There was going to be a town here. They started with the lamp, so that they could see what they were doing.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "lamppost"
SEED = 1487
NAME = "The Lamp in the Wood"
DESCRIPTION = "One street lamp, miles from any street, with the snow coming down through its light. The core is what is burning in it. One pane hangs open for whoever comes to trim the wick, so go in there, round the light, and out by the chimney. Every tree is gold on the side that faces it and dark on the side that does not."
ORIGIN = {
    "maker": "a town that was called off",
    "today": "a flora leans toward the light and keeps what it gets",
    "needs": "a living flora that wears the light it stands in, so a pilot can tell from any tree which way the core is",
}
U = W.unit(np.array([0.04, 0.99, 0.08]))
G = W.unit(np.array([0.76, 0.0, 0.64]) - U * (np.array([0.76, 0.0, 0.64]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


LOW, HIGH = -470.0, 470.0


def wall(k, x, t, r=0.0):
    """Pane `k` of six: `x` across it from -1 to 1, `t` up it."""
    q = 500 + 165 * t + r
    a = math.tau * k / 6 + 0.30
    o, y = P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a))
    return o * q + y * q * math.tan(math.pi / 6) * x + U * (LOW + (HIGH - LOW) * t)


SWING = W.unit(P(math.cos(0.30), 0, math.sin(0.30)) * 0.42 - P(-math.sin(0.30), 0, math.cos(0.30)))     # the way the open pane stands


def fir(w, foot, H, R, dark, lit, tiers=9, n=9):
    """A fir with the lamp on one side of it."""
    lamp = W.unit(-(foot - U * (foot @ U)))
    for j in range(tiers):
        r = R * (1 - 0.86 * j / tiers)
        c = foot + U * H * (0.16 + 0.78 * j / tiers)
        m = n if j < tiers - 2 else n - 3
        for q in range(m):
            o = T.round_about(U, q * math.tau / m + j * 0.35)
            h = W.unit(o - U * 0.62)
            w.plate(c + h * r * 0.70, np.cross(np.cross(U, o), h), h, (max(17, r * 0.34), 13, r * 0.74), lit if o @ lamp > 0.35 else dark)
    w.rod([foot + U * H * t for t in np.linspace(0, 0.9, 12)], 17, 17, H * 0.08, dark)
    w.plate(foot + U * H * 0.97, G, U, (14, 14, H * 0.12), lit)


def build(w):
    dark, iron, lit = W.TEAMS
    # the lantern: six panes in an iron frame, one of them open
    w.part = "frame"
    for k in range(6):
        w.rod([wall(k, 1, t, 8) for t in np.linspace(0, 1, 19)], 46, 46, 54, iron)
        for t, wide in ((0.0, 54), (0.5, 26), (1.0, 60)):
            if k == 0 and t == 0.5:
                continue
            w.rod([wall(k, x, t, 6) for x in np.linspace(-0.94, 0.94, 13)], wide, 40, 60, iron, normal=lambda p: U)
        if k:
            w.rod([wall(k, 0, t, 4) for t in np.linspace(0.05, 0.95, 17)], 24, 24, 52, iron)
    w.part = "pane"                                             # frost creeping in from the corners of the glass
    for k in range(6):
        for i in range(12):
            for j in range(16):
                x, t = -0.88 + 1.76 * (i + 0.5) / 12, 0.04 + 0.92 * (j + 0.5) / 16
                corner = min(math.hypot((1 - abs(x)) * 1.1, z) for z in (t * 1.7, (1 - t) * 1.7, abs(t - 0.5) * 2.4 + 0.18))
                if corner > 0.44 + 0.13 * math.sin(3 * i + 5 * j + k) or abs(x) < 0.07 or abs(t - 0.5) < 0.03:
                    continue
                if k == 0:                                      # the open one, swung on its hinge
                    e = SWING
                    p = wall(0, -1, t, 30) + e * (30 + 205 * (x + 0.88))
                    m = W.unit(np.cross(e, U))
                else:
                    p, m = wall(k, x, t), W.unit(wall(k, 0, t, 100) - wall(k, 0, t))
                if np.linalg.norm(p) < 1140:
                    w.plate(p, m, U, (46, 9, 52), dark)
    w.part = "door"
    e = SWING
    for t in (0.02, 0.5, 0.98):
        w.rod([wall(0, -1, t, 30) + e * x for x in np.linspace(20, 400, 8)], 34, 26, 52, iron, normal=lambda p: U)
    w.rod([wall(0, -1, t, 30) + e * 420 for t in np.linspace(0.02, 0.96, 17)], 34, 30, 52, iron)
    # the cap: iron ribs, snow lying on them, a chimney and a crown
    w.part = "cap"
    top = lambda k, x, t: wall(k, x, 1.0, 40) * 1.0 * (1 - 0.74 * t) + U * (HIGH * 0.74 * t + 36 + 290 * t ** 0.8)
    for k in range(6):
        for q in range(7):
            t0, t1 = q / 7, (q + 1) / 7
            m = max(1, int(round(7 * (1 - 0.74 * t0))))
            for i in range(m):
                x = -1 + 2 * (i + 0.5) / m
                a, b, c = top(k, x, t0), top(k, x, t1), top(k, x + 0.1, t0)
                n = W.unit(np.cross(b - a, c - a))
                n = n if n @ U > 0 else -n
                w.plate((a + b) / 2, n, b - a, (np.linalg.norm(top(k, 1, (t0 + t1) / 2) - top(k, -1, (t0 + t1) / 2)) / m * 0.93, 16, np.linalg.norm(b - a) * 0.94), dark if q > 1 + (k * 2 + i) % 3 else iron)
        w.plate(wall(k, 1, 1.0, 66) + U * 60, W.unit(wall(k, 1, 1.0) * 1.0 - U * (wall(k, 1, 1.0) @ U)), U, (44, 26, 120), iron)
    for v, r in ((850, 150), (905, 165)):
        w.ring(U * v, U, r, 46, 30, 16, iron, face="out")
    T.turned(w, U * 985, U, lambda v: (float(np.interp(v, [0, .25, .6, 1], [150, 120, 60, 16])), 110 * (v - 0.4)), 12, 5, iron, thick=15)
    w.plate(U * 1100, G, U, (26, 26, 90), lit)
    # the post, fluted, with the bar a ladder leans on
    w.part = "post"
    prof = [(-500, 150), (-540, 120), (-580, 78), (-660, 62), (-700, 84), (-730, 60), (-860, 66), (-940, 82), (-980, 120), (-1040, 128), (-1070, 165)]
    for (a, r0), (b, r1) in zip(prof, prof[1:]):
        T.sheet(w, lambda q, t: P(math.cos(q) * (r0 + (r1 - r0) * t), a + (b - a) * t, math.sin(q) * (r0 + (r1 - r0) * t)), np.linspace(0, math.tau, 11), np.linspace(0, 1, 2 + int((a - b) / 70)), iron, thick=16)
    w.rod([S * x - U * 715 for x in np.linspace(-270, 270, 12)], 34, 34, 48, iron)
    for z in (-1, 1):
        w.plate(S * z * 300 - U * 715, S, U, (54, 54, 54), lit)
    # snow on the ground, with the light of six windows lying on it
    w.part = "snow"
    for r in range(11):
        q = 200 + 58 * r
        m = int(math.tau * q / 64)
        for i in range(m):
            a = math.tau * (i + 0.5 * (r % 2)) / m
            s, g = q * math.cos(a), q * math.sin(a)
            v = -1010 + 24 * math.sin(s / 140 + 1) * math.cos(g / 120) + 330 * max(0, (q - 260) / 540) ** 1.7
            p = P(s, v, g)
            if np.linalg.norm(p) > 1140:
                continue
            f = ((a - 0.30) / math.tau * 6 + 0.5) % 1
            glow = 0.16 < f < 0.84 and 280 < q < 720 and abs(f - 0.5) > 0.035 and not 480 < q < 520
            w.plate(p, W.unit(U - P(math.cos(a), 0, math.sin(a)) * max(0, (q - 260) / 540) ** 0.7 * 0.9), P(-math.sin(a), 0, math.cos(a)), (54, 17, math.tau * q / m * 0.93), lit if glow else dark)
    w.part = "wood"
    placed = []
    k = m = 0
    while m < 30 and k < 700:
        a = k * W.GOLDEN
        r = 850 + 190 * ((k * 0.7549) % 1)
        k += 1
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, 0, g)
        if any(np.linalg.norm(p - q) < 175 for q in placed) or not all(np.linalg.norm(p - np.array(z["pos"]) + U * (np.array(z["pos"]) @ U)) > 330 for z in SHOTS.values()) or abs(((a - 0.05) + math.pi) % math.tau - math.pi) < 0.42:
            continue
        placed.append(p)
        half = math.sqrt(max(0, 1125 ** 2 - (r + 40) ** 2))
        lo = max(-half, -640)
        H = min(half - lo, 1150) * (0.90 + 0.10 * math.sin(m * 1.9))
        if H < 260:
            continue
        m += 1
        fir(w, p + U * lo, H, 165, dark, lit)
        if m % 4 == 0:
            w.sow(p * 0.92 + U * lo, U, W.BED)
    w.part = "flake"
    for k, d in enumerate(T.spread(260, 33, jitter=0.6)):
        p = d * (720 + 110 * ((k * 0.7549) % 1))
        if not clear(p, 190) or abs(p @ U) > 820 or np.linalg.norm(p - U * (p @ U)) < 690:
            continue
        n = W.unit(d + T.round_about(d, k) * 0.7)
        for q in range(3):
            w.plate(p, n, T.round_about(n, q * math.pi / 3 + k), (9, 7, 44), lit)
    for d in T.spread(14, 151, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(230, -70, 1090).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "door": {"pos": P(960, 40, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 104},
    "up": {"pos": P(470, -650, -330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
    "chimney": {"pos": P(-560, 720, 640).tolist(), "target": P(0, 120, 0).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Shehasawarmheart", "membrane": "Geniescloud", "cytoplasm": ("Snowday", "layers"), "sky": "Callboxes"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "LanternCap", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Charge"), ("Butterfly", "Space"), ("Wisp", "Charge"), ("Wisp", "Space"), ("Beetle", "Mass"), ("LeafInsect", "Mass"))]
HIVES = []
