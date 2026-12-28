"""A wood of snake plant, a hundred stiff banded blades standing straight up round the core, twice as tall as anybody.

The dentist will see you now.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "snakeplant"
SEED = 3359
NAME = "The Dentist Will See You Now"
DESCRIPTION = "It is in the corner, by the magazines. It has been there since the practice opened. It is tall and it is green and it goes straight up, it has yellow edges, and it is in a pot that has got gravel in it and one toffee paper. Nobody waters it. Nobody has ever moved it. It has heard every word that anybody has said in that room, which is mostly nothing, and the noise from next door. It does not wave about. It stands there quite straight with its arms by its sides, being an example. And you sit opposite with your coat on, and after a while you start to look at the bands. They go up, light, dark, light, dark, and you think that if you went in there, in among them, and kept quite still, they might call somebody else. There is a light on inside. It is quite nice in there. Fly in low between the blades, round the light, up where they lean apart, and out over the points. Somebody has been in there since Tuesday."
ORIGIN = {
    "maker": "a north corner, no water, and thirty years of old magazines",
    "today": "a flora is hurt when it is forgotten",
    "needs": "a flora that grows only while nobody is looking, straight up, and is never any trouble",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)


def build(w):
    leaf_, second, subject = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    def blade(foot, h, wd, a, lean, tw, part, m):
        """One stiff leaf, a shallow trough, with a pale edge and bands across it."""
        o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        us, vs = np.linspace(-1, 1, 6), np.linspace(0, 1, m + 1)
        def f(u, v):
            t = tw * v
            sx = sd * math.cos(t) + o * math.sin(t); ox = o * math.cos(t) - sd * math.sin(t)
            wide = wd * (0.55 + 0.75 * math.sin(math.pi * (0.10 + 0.62 * v))) * (1 - max(0, (v - 0.72) / 0.28) ** 1.7)
            return foot + U * h * v + o * lean * h * v ** 1.8 + sx * u * wide * 0.72 + ox * -0.34 * wide * (1 - u * u)
        def band(i, j):
            if i in (0, 4):
                return subject
            return second if (j + (1 if i == 2 else 0)) % 3 == 0 else leaf_
        w.part = part
        T.sheet(w, f, us, vs, band, thick=11, skip=lambda i, j: not ok(f(mid(us, i), mid(vs, j))) or not clear(f(mid(us, i), mid(vs, j)), 240))
    for ring, (r, n, h, wd, lean) in enumerate(((500, 11, 1420, 92, 0.05), (660, 15, 1560, 100, 0.10), (830, 19, 1330, 104, 0.10))):
        for i in range(n):
            a = math.tau * (i + 0.5 * (ring % 2)) / n + 0.10 * math.sin(3.3 * i + ring)
            rr = r + 40 * math.sin(2.1 * i + ring)
            s, g_ = rr * math.cos(a), rr * math.sin(a)
            face = abs((a - math.pi / 2 + math.pi) % math.tau - math.pi)
            if face < (0.36, 0.42, 0.50)[ring]:
                continue
            foot = P(s, max(land(s, g_), -math.sqrt(max(1.0, 1090 ** 2 - rr * rr))) + 34, g_)
            hh = h * (0.78 + 0.26 * abs(math.sin(1.7 * i + 2 * ring)))
            for _ in range(20):                                 # as tall as the wall lets it be
                tip = foot + U * hh + P(math.cos(a), 0, math.sin(a)) * lean * hh
                if np.linalg.norm(tip) < 1095:
                    break
                hh *= 0.95
            if hh > 380:
                blade(foot, hh, wd, a, lean, 0.55 * math.sin(1.3 * i + ring), "great blades", max(8, int(hh / 62)))
    for i in range(26):                                         # pups, coming up through the gravel
        a, r = i * W.GOLDEN + 0.3, 420 + 540 * ((i * 0.7549) % 1)
        s, g_ = r * math.cos(a), r * math.sin(a)
        foot = P(s, land(s, g_) + 40, g_)
        if np.linalg.norm(foot) < 1090 and clear(foot + U * 100, 330):
            blade(foot, 230 + 120 * math.sin(1.9 * i), 54, a + 0.7 * math.sin(i), 0.10, 0.4, "pups", 6)
    w.part = "flower"                                           # it did it once. There was nobody in
    run = [P(-330, -820, -330), P(-350, -200, -420), P(-340, 420, -520), P(-320, 850, -470)]
    run = [p for p in W.resample(run, 38) if ok(p)]
    w.rod(run, 22, 22, 36, subject)
    for k, p in enumerate(run[8:]):
        for j in range(3):
            o = T.round_about(U, 2.1 * j + 0.8 * k)
            if ok(p + o * 130):
                T.leaf(w, p + o * 24, W.unit(o + 0.35 * U), U, 100, 20, subject, fold=0.1, thick=10)
    w.part = "gravel"
    for i in range(330):
        a, r = i * W.GOLDEN, 1000 * math.sqrt((i + 0.5) / 330)
        s, g_ = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g_) + 46, g_)
        if np.linalg.norm(p) < 1108 and clear(p, 190):
            w.plate(p, W.unit(U + 0.4 * T.round_about(U, 3 * i)), T.round_about(U, 2 * i), (30 + 9 * (i % 3), 24, 38), second)
    w.part = "toffee paper"
    p = P(260, land(260, 620) + 96, 620)
    for z in (-1, 0, 1):
        w.plate(p + S * z * 46, W.unit(U + 0.5 * z * S), G, (40 if z else 48, 14, 62 if z else 40), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great blades", "flower")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, -60, 1116).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(840, 60, 730).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-330, 980, 380).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -420, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Longneck", "membrane": "Rainforest", "cytoplasm": ("Snakegrass", "even"), "sky": "Giraffes"}
FLORA = [
    {"species": "ElephantEar", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Space"), ("Tarsier", "Time"), ("Wisp", "Time"), ("GiraffeWeevil", "Charge"), ("Ant", "Charge"), ("Wisp", "Space"))]
HIVES = []
