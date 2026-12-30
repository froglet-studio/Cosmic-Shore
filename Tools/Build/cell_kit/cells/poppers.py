"""Surprise! No, stay there, they are still parking. We will do it again.
"""
import math

import numpy as np

import land
import world as W

KEY = "poppers"
SEED = 1951
NAME = "Everybody Hide"
DESCRIPTION = "The core is a present, done up in ribbon with a bow at the top, and somebody has pulled every party popper round it in the same second. Paper streamers corkscrew out through a storm of confetti, and the squeakers have unrolled as far as they go. Pick a streamer and fly down the inside of its curl."
ORIGIN = {
    "maker": "nine people behind a sofa, trying not to laugh",
    "today": "things here burst when they are ripe, or when they are shot",
    "needs": "a bang with nothing in it but paper",
}
G0 = 456.0
H = W.frame([0.20, 0.92, 0.30], [0.95, -0.15, 0.1])
AIMS = [W.unit(H @ np.array(v, float)) for v in ((1, 0.35, 0.9), (-0.95, 0.30, 0.95), (0.95, 0.45, -0.9), (-0.9, 0.35, -1), (0.75, -0.95, 0.2), (-0.8, -0.95, -0.1), (0.02, -0.8, 0.95), (0.05, -0.75, -1.0))]


def tube_curl(w, line, r0, r1, turns, hue, wide=17):
    """A paper ribbon wound round `line`, opening from r0 to r1."""
    P = W.resample(np.array(line), 6)
    n = len(P)
    side = W.tangent_pair(W.unit(P[1] - P[0]))[0]
    pts, outs = [], []
    for i in range(n):
        v = W.unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        side = W.unit(side - v * (side @ v))
        a = math.tau * turns * i / n
        o = side * math.cos(a) + np.cross(v, side) * math.sin(a)
        r = r0 + (r1 - r0) * min(1, 1.6 * i / n)
        pts.append(P[i] + o * r)
        outs.append(o)
    pts, outs = np.array(pts), np.array(outs)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    m = max(4, round(run[-1] / 27))
    for i in range(m):
        a, b = (np.array([np.interp(run[-1] * q / m, run, pts[:, c]) for c in range(3)]) for q in (i, i + 1))
        j = min(n - 1, int(np.searchsorted(run, run[-1] * (i + 0.5) / m)))
        v = b - a
        o = outs[j]
        w.plate((a + b) / 2, W.unit(o - v * (o @ v) / (v @ v)), v, (wide, 4, np.linalg.norm(v) * 0.96), hue)


def poppers(w):
    rng = np.random.default_rng(SEED)
    for k, d in enumerate(AIMS):
        a, b = W.tangent_pair(d)
        A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
        v = W.unit(d + 0.38 * (a * math.cos(2.0 * k) + b * math.sin(2.0 * k)))
        x, _ = W.tangent_pair(v)
        y = np.cross(v, x)
        root = d * (G0 + 40)
        mouth = root + v * 168
        w.part = "popper"                                        # a neck, a shoulder and a wide mouth, and the string
        prof = ((0, 17), (26, 17), (52, 26), (76, 47), (100, 54), (124, 57), (148, 60))
        for (h0, r0), (h1, r1) in zip(prof[:-1], prof[1:]):
            n = 9 if r1 < 30 else 14
            for i in range(n):
                t = math.tau * (i + 0.5) / n
                o = x * math.cos(t) + y * math.sin(t)
                p, q = root + v * h0 + o * r0, root + v * h1 + o * r1
                stripe = (i + round(h0 / 25)) % 4 < 2
                w.plate((p + q) / 2, W.unit(o - v * (r1 - r0) / 30), q - p, (math.tau * (r0 + r1) / 2 / n * 0.95, 6, np.linalg.norm(q - p) * 0.94), A if stripe else W.BLUE)
        for i in range(16):
            t = math.tau * (i + 0.5) / 16
            o = x * math.cos(t) + y * math.sin(t)
            w.plate(root + v * 154 + o * 63, o, np.cross(v, o), (12, 9, math.tau * 63 / 16 * 0.95), B)
        w.part = "string"
        for i in range(4):
            w.plate(root - v * (9 + 17 * i) + x * 5 * math.sin(2 * i), x, v, (5, 5, 15), W.BLUE)
        for i in range(7):                                       # the streamers
            t = math.tau * i / 7 + 0.4 * k
            spread = 0.0 if i == 0 else 0.62 + 0.13 * math.sin(3 * i + k)
            o = x * math.cos(t) + y * math.sin(t)
            go = W.unit(v + o * spread)
            reach = 430 + 70 * math.sin(2.2 * i + k)
            sag = -d * 95 + np.cross(v, o) * 60 * math.sin(1.7 * i)
            line = [mouth + o * (0 if i == 0 else 26) + go * reach * q + sag * q * q for q in np.linspace(0, 1, 12)]
            far = [p for p in line if np.linalg.norm(p) < 1120]
            if len(far) < 4:
                continue
            w.part = "streamer"
            tube_curl(w, far, 9, 30 if i else 40, (6 + i % 3) * len(far) / 12, (A, C, B)[i % 3], 16)
        w.part = "confetti"
        for i in range(120):
            q = rng.uniform(0.08, 1.0)
            t, s0 = rng.uniform(0, math.tau), math.sqrt(rng.uniform(0, 1)) * 0.82
            go = W.unit(v + (x * math.cos(t) + y * math.sin(t)) * s0)
            p = mouth + go * 520 * q ** 0.8 - d * 70 * q * q
            if not 480 < np.linalg.norm(p) < 1140:
                continue
            n = W.unit(rng.normal(size=3))
            size = rng.uniform(11, 18)
            w.plate(p, n, W.tangent_pair(n)[0], (size, 3.5, size * rng.choice([1.0, 1.7])), W.TEAMS[i % 3])


def squeakers(w):
    """Unrolled, and about to snap back."""
    for k in range(6):
        e = math.tau * (k + 0.5) / 6
        d = W.unit(H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e) + H[:, 1] * (-0.12 if k % 2 else 0.62))
        a, b = W.tangent_pair(d)
        f = W.unit(a * math.cos(1.7 * k) + b * math.sin(1.7 * k) + d * 0.35)
        s = W.unit(np.cross(d, f))
        u = np.cross(f, s)
        p = d * (690 + 120 * (k % 3)) - f * 150
        A, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        w.part = "squeaker"
        for i in range(8):
            t = math.tau * i / 8
            o = s * math.cos(t) + u * math.sin(t)
            for h in range(2):
                w.plate(p + f * (32 * h - 40) + o * (12 + 5 * h), W.unit(o - f * 0.15), f, (11 + 2 * h, 5, 30), C)
        line = [p + f * 14 * i for i in range(1, 16)]
        for i in range(1, 30):                                   # the end is still curled
            t, r = 0.24 * i, 46 * (1 - i / 42)
            line.append(p + f * 210 + u * 46 + (f * math.sin(t) - u * math.cos(t)) * r)
        line = W.resample(np.array(line), 21)
        for i, (q0, q1) in enumerate(zip(line[:-1], line[1:])):
            v = q1 - q0
            w.plate((q0 + q1) / 2, W.unit(np.cross(s, v)), v, (42, 9, np.linalg.norm(v) * 0.95), A if i % 2 else W.BLUE)
        for i in range(5):
            t = math.tau * i / 5
            w.plate(line[-1] + (s * math.cos(t) + u * math.sin(t)) * 6 + s * 34, s, u * math.cos(t) + f * math.sin(t), (8, 5, 34), C)


def hats(w):
    for k in range(9):
        d = W.fibonacci(9)[k]
        if max(d @ q for q in AIMS) > 0.90 or d @ H[:, 1] > 0.8:
            continue
        a, b = W.tangent_pair(d)
        v = W.unit(d + 0.6 * (a * math.cos(k) + b * math.sin(k)))
        x, _ = W.tangent_pair(v)
        y = np.cross(v, x)
        p = d * (900 if k % 2 else 620)
        w.part = "hat"
        for j in range(6):
            r = 58 * (1 - (j + 0.5) / 6.3)
            n = max(5, 14 - 2 * j)
            for i in range(n):
                t = math.tau * (i + 0.5 * (j % 2)) / n
                o = x * math.cos(t) + y * math.sin(t)
                w.plate(p + v * 25 * j + o * r, W.unit(o + v * 0.38), np.cross(v, o), (25, 5, math.tau * r / n * 0.94), W.TEAMS[(k + j) % 3] if j % 2 == 0 else W.BLUE)
        for i in range(8):
            q = W.fibonacci(8)[i]
            w.plate(p + v * 160 + q * 12, q, W.tangent_pair(q)[0], (6, 6, 20), W.TEAMS[(k + 1) % 3])


def present(w):
    """Wrapping paper, two ribbons, and a bow with four loops and two tails."""
    up = H[:, 1]
    pts = W.fibonacci(1500)
    for i, d in enumerate(pts):
        band = min(abs(d @ H[:, 0]), abs(d @ H[:, 2]))
        if band < 0.115:
            continue
        g = W.unit(np.cross(up, d))
        w.part = "paper"
        spot = max(d @ q for q in W.fibonacci(90)) > math.cos(0.075)
        w.plate(d * (G0 - 18), d, g, (34, 6, 34), (W.TEAMS[1] if i % 2 else W.TEAMS[0]) if spot else W.BLUE)
        if i % 19 == 3:
            w.sow(d * (G0 - 12), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 19) % 3])
    for q, axis in enumerate((H[:, 0], H[:, 2])):
        o = np.cross(axis, up)
        m = 78
        for i in range(m):
            t = math.tau * (i + 0.5) / m
            d = up * math.cos(t) + o * math.sin(t)
            g = o * math.cos(t) - up * math.sin(t)
            if q and abs(d @ up) > 0.985:
                continue
            w.part = "ribbon"
            for z in (-1, 0, 1):
                w.plate(d * (G0 + (2 if z else 5)) + axis * 33 * z, d, g, (31, 7, math.tau * G0 / m * 0.96), W.TEAMS[2] if z else W.TEAMS[1])
    c = up * (G0 + 40)
    w.part = "bow"
    for k in range(4):
        e = math.tau * k / 4 + 0.785
        o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
        s = np.cross(up, o)
        m = 22
        big = 1.0 if k % 2 else 0.82
        loop = lambda t: c + (o * (175 * math.sin(math.pi * t) ** 0.9 * 1.45) + up * (250 * math.sin(math.tau * t * 0.5) * (1 - 0.0) * (0.55 - 0.75 * (t - 0.5)) - 0)) * big
        L = W.resample(np.array([loop(t) for t in np.linspace(0, 1, 90)]), 29)
        for i in range(len(L) - 1):
            v = L[i + 1] - L[i]
            f = (i + 0.5) / (len(L) - 1)
            wide = 42 + 66 * math.sin(math.pi * f)
            for z in (-1, 1):
                w.plate((L[i] + L[i + 1]) / 2 + s * z * wide * 0.25, W.unit(np.cross(s, v)), v, (wide * 0.48, 7, np.linalg.norm(v) * 0.95), W.TEAMS[2] if (i + k) % 5 else W.TEAMS[1])
    for k in range(2):
        e = math.pi * k
        o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
        s = np.cross(up, o)
        L = [c + o * (60 + 250 * t) + up * (30 + 120 * math.sin(3.1 * t) + 40 * math.sin(9 * t)) for t in np.linspace(0, 1, 30)]
        L = W.resample(np.array(L), 28)
        for i in range(len(L) - 1):
            v = L[i + 1] - L[i]
            for z in (-1, 1):
                w.plate((L[i] + L[i + 1]) / 2 + s * 20 * z, W.unit(np.cross(s, v)), W.unit(v + s * z * (0.25 if i == len(L) - 2 else 0) * 28), (37, 7, 27), W.TEAMS[2])
    for i, d in enumerate(W.fibonacci(18)):
        w.plate(c + up * 30 + d * 44, d, W.tangent_pair(d)[0], (28, 8, 28), W.TEAMS[1])


def build(w):
    present(w)
    poppers(w)
    squeakers(w)
    hats(w)
    land.first(w, "bow", "popper", "squeaker", "hat", "streamer", "ribbon", "string", "confetti", "paper")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def by(k, away, turn, h, th, fov=82):
    d = AIMS[k]
    a, b = W.tangent_pair(d)
    return look(d * (G0 + h) + (a * math.cos(turn) + b * math.sin(turn)) * away, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 36, "elevation": 34, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "pop": by(0, 560, 1.0, 330, 300),
    "over": by(1, 230, 2.5, 640, 120, 88),
    "curl": by(2, 420, 4.0, 420, 380, 78),
    "bow": look(H[:, 1] * 900 + H[:, 0] * 420 + H[:, 2] * 330, H[:, 1] * 590, 78, H[:, 1]),
    "below": by(6, 520, 5.2, 260, 300),
}
PARTS = {"nucleus": "Balloons", "membrane": "Lidwasloose", "cytoplasm": ("Fairground", "clumps"), "sky": "Balloons"}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Space", 5), ("Swallow", "Time", 6), ("Firefly", "Charge", 5), ("Hare", "Mass", 3))]
HIVES = []
