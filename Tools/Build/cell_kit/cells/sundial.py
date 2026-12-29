"""A sundial made of hoops, in a garden that has been let go.

It is a map of the sky with a hole in the middle for whoever is looking. It counts none but sunny hours.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "sundial"
SEED = 1583
NAME = "Only the Sunny Hours"
DESCRIPTION = "A dial made of hoops, one for the hours, one for noon, one for each end of the summer, and an arrow through the lot of them to point at the star that does not move. It used to need the sun. Now it has the core. Fly the hour band with the numbers beside you, slip between the hoops, and follow the arrow out over the hedges."
ORIGIN = {
    "maker": "a clockmaker who did not trust clocks",
    "today": "a cell has an age, and no way to tell the time of day",
    "needs": "a dead flora of rings, each turned to a different part of the sky, that throws the hour on itself",
}
U = W.unit(np.array([0.0, 1.0, 0.0]))
G = W.unit(np.array([0.8, 0.0, 0.6]) - U * (np.array([0.8, 0.0, 0.6]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 860.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


POLE = W.unit(U * 0.74 - S * 0.67)                              # where the arrow points
NOON = W.unit(np.cross(POLE, G))


def hoop(w, axis, r, wide, thick, n, dom, off=0.0, face="out", gap=None):
    """A band: `face` "out" is a barrel hoop, "axis" is a flat washer."""
    axis = W.unit(axis)
    e = T.round_about(axis, 0)
    f = np.cross(axis, e)
    L = math.tau * r / n * 0.47
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if gap and gap[0] < k < gap[1]:
            continue
        o = e * math.cos(a) + f * math.sin(a)
        w.plate(o * r + axis * off, o if face == "out" else axis, np.cross(axis, o), (wide * 1.85, thick, 2 * L), dom)


def build(w):
    green, rose, brass = W.TEAMS
    w.part = "hours"                                            # the hour band, with its numbers standing up inside
    hoop(w, POLE, 652, 94, 19, 56, brass)
    for off in (-108, 108):
        hoop(w, POLE, 658, 12, 32, 56, rose, off)
    numerals = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
    for z in (0, 1):
        for h, name in enumerate(numerals):
            a = math.tau * (h + 12 * z + 0.5) / 24
            o = NOON * math.cos(a) + G * math.sin(a)
            x = np.cross(POLE, o)
            at = -15 * (len(name) - 1)
            for c in name:
                m = o * 690 + x * at
                if c == "I":
                    w.plate(m, o, POLE, (16, 16, 78), rose)
                else:
                    for q in (-1, 1):
                        w.plate(m + x * (q * 9 if c == "V" else 0), o, W.unit(POLE + x * q * (0.42 if c == "V" else 0.5)), (14, 16, 80), rose)
                at += 30 if c == "I" else 44
    w.part = "noon"                                             # the ring that stands, and holds the rest
    hoop(w, G, 760, 50, 24, 60, brass)
    hoop(w, G, 818, 28, 13, 60, green, 0, "axis")
    w.part = "seasons"
    for s_, dom in ((0.40, brass), (-0.40, brass), (0.915, rose), (-0.915, rose)):
        hoop(w, POLE, 716 * math.sqrt(1 - s_ * s_), 40, 18, 48 if abs(s_) < 0.5 else 22, dom, 716 * s_)
    for a in (math.pi / 4, 3 * math.pi / 4):
        hoop(w, NOON * math.cos(a) + G * math.sin(a), 708, 34, 13, 52, green)
    hoop(w, U, 892, 40, 18, 72, brass, 0, "axis", gap=(9, 14))  # the horizon, flat, with the months on it
    for k in range(72):
        a = math.tau * k / 72
        if k % 6 == 0:
            w.plate(P(math.cos(a), 0, math.sin(a)) * 892 + U * 26, U, P(math.cos(a), 0, math.sin(a)), (16, 14, 70), rose)
    w.part = "arrow"
    w.rod([POLE * t for t in np.linspace(470, 960, 9)], 24, 24, 58, brass)
    w.rod([POLE * t for t in np.linspace(-1010, -470, 9)], 24, 24, 58, brass)
    for q in range(4):
        h = T.round_about(POLE, q * math.pi / 2 + 0.4)
        w.plate(POLE * 1000 + h * 46, np.cross(POLE, h), W.unit(POLE * 1.6 - h), (60, 15, 130), brass)
        for k in range(5):
            w.plate(-POLE * (780 + 52 * k) + h * 74, np.cross(POLE, h), W.unit(h * 1.1 - POLE), (38, 13, 96), rose)
    # what it stands on
    w.part = "stand"
    prof = [(170, -778), (120, -800), (70, -826), (96, -850), (150, -872), (210, -892)]
    T.turned(w, U * 0, U, lambda t: prof[min(5, int(round(t * 5)))], 14, 5, green, thick=20)
    for q in range(4):
        h = T.round_about(U, q * math.pi / 2)
        w.rod([U * -790 + h * 120 + (h * 330 * math.sin(1.5 * t) + U * 200 * t * t) for t in np.linspace(0, 1, 8)], 26, 22, 52, brass)
    # the garden: a round of paving, box edging in a figure, clipped trees, and roses gone over the top of it all
    w.part = "paving"
    for j in range(5):
        r = 260 + 74 * j
        n = int(math.tau * r / 92)
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            p = P(r * math.cos(a), -878, r * math.sin(a))
            if np.linalg.norm(p) < 1120:
                w.plate(p, U, P(-math.sin(a), 0, math.cos(a)), (64, 18, 80), brass if (j + k) % 3 else rose)
    w.part = "lawn"
    floor(w, green, 460, 0.3, 610)
    w.part = "box"
    for q in range(8):
        a0 = math.tau * q / 8
        path = [P((700 + 150 * math.sin(math.pi * t)) * math.cos(a0 + 0.66 * t), 0, (700 + 150 * math.sin(math.pi * t)) * math.sin(a0 + 0.66 * t)) for t in np.linspace(0.04, 0.96, 13)]
        for k, p in enumerate(path):
            c = P(p @ S, land(p @ S, p @ G) + 46, p @ G)
            d = W.unit(path[min(k + 1, 12)] - path[max(k - 1, 0)])
            for y in range(5):
                o = W.unit(U * math.sin(0.785 * y) + np.cross(U, d) * math.cos(0.785 * y))
                if np.linalg.norm(c + o * 48) < 1140:
                    w.plate(c + o * 44, o, d, (38, 22, 48), green)
    w.part = "topiary"
    for q in range(6):
        a = math.tau * (q + 0.5) / 6 + 0.25
        s, g = 905 * math.cos(a), 905 * math.sin(a)
        f = P(s, land(s, g), g)
        up = W.unit(U - P(s, 0, g) * 0.00022)
        if not clear(f + up * 280, 400):
            continue
        T.turned(w, f, up, lambda t: (58 + 26 * t, 78 * t), 9, 2, rose, thick=15)
        w.rod([f + up * t for t in (70, 110, 150, 190)], 14, 14, 42, rose)
        if q % 2:                                               # a spiral
            for k in range(64):
                t = k / 63
                h = T.round_about(up, 5.5 * math.tau * t / 1.6)
                r = 104 * (1 - t) ** 0.8 + 14
                w.plate(f + up * (170 + 400 * t) + h * r * 0.6, W.unit(up + h * 0.5), np.cross(up, h), (r * 0.62, 18, 24), green)
        else:                                                   # three balls, one over another
            for c, r in ((228, 98), (400, 72), (528, 50)):
                T.turned(w, f + up * c, up, lambda t: (r * math.sin(math.pi * (0.06 + 0.88 * t)), -r * math.cos(math.pi * (0.06 + 0.88 * t))), 11, 6, green, thick=12)
    w.part = "roses"
    for q in range(5):
        a0 = 0.7 + math.tau * q / 5
        def f(t):
            r = 640 + 230 * t + 40 * math.sin(7 * t + q)
            return P(r * math.cos(a0 + 0.8 * t), -870 + 700 * math.sin(1.75 * t) + 60 * t, r * math.sin(a0 + 0.8 * t))
        path = [p for p in (f(t) for t in np.linspace(0, 1, 24)) if 700 < np.linalg.norm(p) < 1120 and clear(p, 300)]
        if len(path) < 6:
            continue
        w.rod(path, 14, 14, 48, green)
        for k, p in enumerate(path[1:]):
            o = W.unit(p)
            for y in (0, 1):
                h = W.unit(T.round_about(o, 2.4 * k + 2.7 * y) + 0.3 * o)
                T.leaf(w, p + h * 14, h, o, 78, 52, green, fold=0.3, thick=11)
            if k % 3 == 1:
                for ring_, n, b in ((44, 5, 0.35), (24, 4, 1.1)):
                    for y in range(n):
                        d = W.unit(T.round_about(o, math.tau * y / n + ring_) + o * b)
                        w.plate(p + o * 48 + d * ring_, W.unit(o - d * 0.3), d, (26, 11, 24), rose)
    for d in T.spread(14, 229, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-560, 300, 940).tolist(), "target": P(0, -30, 0).tolist(), "fov": 112},
    "hours": {"pos": P(960, 330, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 104},
    "garden": {"pos": P(620, -560, -720).tolist(), "target": P(0, -90, 0).tolist(), "fov": 110},
    "above": {"pos": P(160, 960, 500).tolist(), "target": P(0, -60, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Herturn", "membrane": "Headinthesand", "cytoplasm": ("Waiting", "disc"), "sky": "Edge"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Charge"), ("Dragonfly", "Time"))]
HIVES = []
