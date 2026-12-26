"""A hellebore in the snow, a wide speckled bowl hung upside down on a bent neck, with the core where it hopes nobody will look.

You have to get down on your knees to see its face. It is worth it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "hellebore"
SEED = 2731
NAME = "It Will Not Look Up"
DESCRIPTION = "Everything else in the garden has gone to bed. It has chosen today, in the snow, in the dark end of the year, and now that it is here it has gone shy. It has been told it is beautiful. It says that is very kind of you, and it says it to the ground. If you want to see its face you must get down on your knees in the snow, and put your cheek right on the cold, and look up, and then you will find that it has got freckles, and is very pleased you came. Fly in low, right over the snow, and up into the bowl, through the ring of little horns, round the core."
ORIGIN = {
    "maker": "the shady side of a wall, in the week when nothing else would",
    "today": "every flora in a cell opens facing the pilots",
    "needs": "a flora that opens in a cell with nothing else left alive in it, and turns its face away until a pilot comes in low",
}
U = W.unit(np.array([-0.04, 0.99, 0.03]))
G = W.unit(np.array([0.69, 0.05, -0.72]) - U * (np.array([0.69, 0.05, -0.72]) @ U))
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


FA = W.unit(-U * 0.72 + G * 0.70)                               # it is looking at the ground, more or less
FX = S
FY = W.unit(np.cross(FA, FX))
FY = FY if FY @ U > 0 else -FY


def bell(w, c, k, fa, fx, fy, pale, fleck, green, big=True):
    ok = (lambda p: 440 < np.linalg.norm(p) < 1112) if big else (lambda p: 560 < np.linalg.norm(p) < 1112)
    part = w.part
    for q in range(5):
        a = math.tau * q / 5 + math.pi / 2
        o = fx * math.cos(a) + fy * math.sin(a)
        s = np.cross(fa, o)
        over = 1.0 + 0.05 * (q % 2) + 0.03 * (q == 4)
        def tep(v, t, sc=1.0, o=o, s=s, over=over):             # a broad round shell, every one tucked behind the next
            b = 2.80 - 1.62 * t
            wd = 0.86 * math.sin(math.pi * (0.16 + 0.72 * t)) ** 0.6
            r = (650 + 200 * t ** 2) * over * sc
            g = wd * v
            return c + (fa * (math.cos(b) * r - 40 * v * v * t) + (o * math.cos(g) + s * math.sin(g)) * math.sin(b) * r) * k
        nv, nt = (15, 15) if big else (5, 5)
        w.part = part + " bowl"
        T.sheet(w, tep, np.linspace(-1, 1, nv), np.linspace(0, 1, nt), pale, thick=9 if big else 8,
                skip=lambda i, j, f=tep: not ok(f(-1 + 2 * (i + 0.5) / (nv - 1), (j + 0.5) / (nt - 1))) or not clear(f(0, (j + 0.5) / (nt - 1)), 170))
        if big:
            w.part = part + " freckles"
            for m in range(34):
                t = 0.26 + 0.52 * ((m * 0.618) % 1)
                v = -0.80 + 1.6 * ((m * 0.382 + 0.17 * q) % 1)
                p = tep(v, t, 0.955)
                n = W.unit(c - p)
                z = 44 - 26 * (t - 0.26) / 0.52
                if ok(p) and clear(p, 170):
                    w.plate(p, n, T.round_about(n, m), (z, 13, z), fleck)
            w.part = part + " veins"
            for v in (-0.5, 0.0, 0.5):
                pts = [tep(v * (0.4 + 0.6 * t), t, 1.04) for t in np.linspace(0.10, 0.93, 16)]
                pts = [p for p in W.resample(pts, 42) if ok(p) and clear(p, 180)]
                if len(pts) > 1:
                    w.rod(pts, 18, 14, 41, green)
    if big:
        w.part = part + " horns"                                # where it keeps the honey
        for q in range(18):
            a = math.tau * q / 18
            o = fx * math.cos(a) + fy * math.sin(a)
            b = c - fa * 300 + o * 400
            T.turned(w, b, W.unit(fa * 0.75 + o * 0.5), lambda t: (22 + 26 * t, 150 * t), 7, 5, green, thick=11)
        w.part = part + " threads"
        for q in range(44):
            a = math.tau * q / 44
            o = fx * math.cos(a) + fy * math.sin(a)
            L = 0.86 + 0.22 * ((q * 0.618) % 1)
            pts = [c - fa * 120 + o * 452, c + fa * 130 * L + o * 520, c + fa * 400 * L + o * 470]
            pts = [p for p in W.resample(pts, 40) if ok(p) and clear(p, 170)]
            if len(pts) > 2:
                w.rod(pts, 11, 10, 39, pale)
                w.plate(pts[-1] + fa * 26, fa, o, (30, 18, 34), fleck)
    w.part = part


def build(w):
    leaf_, fleck, pale = W.TEAMS
    w.part = "great"
    bell(w, U * 0, 1.0, FA, FX, FY, pale, fleck, leaf_)
    w.part = "neck"                                             # up, and over, and down again
    back = -FA * 690
    pts = [back, back - FA * 120 + U * 60, P(60, 860, -620), P(130, 520, -880), P(160, 0, -930), P(150, land(150, -800) + 10, -760)]
    line = [p for p in W.resample(pts, 34) if 500 < np.linalg.norm(p) < 1100]
    T.stem(w, line, lambda t: 40 + 22 * t, 7, 33, leaf_, thick=13)
    w.part = "ruff"                                             # two leaves it pulled on in a hurry
    for q in range(6):
        a = -1.2 + 0.48 * q
        o = W.unit(S * math.sin(a) + U * 0.5 * math.cos(a) - G * 0.35)
        c = P(30, 850, -600)
        if clear(c + o * 200, 220) and np.linalg.norm(c + o * 210) < 1112:
            T.leaf(w, c + o * 50, o, W.unit(U - 0.4 * G), 190, 80, leaf_, fold=0.15, thick=11)
    w.part = "hands"                                            # the leaves are like hands laid flat in the snow
    for q, (s, g) in enumerate(((-470, -350), (520, -330), (-600, 60), (610, 40), (-130, -640), (300, -610))):
        b = P(s, land(s, g) + 50, g)
        for m in range(7):
            a = math.tau * (0.5 + m) / 9 + 1.1 * q
            o = S * math.cos(a) + G * math.sin(a)
            if clear(b + o * 180, 230):
                T.leaf(w, b + o * 24, W.unit(o + 0.22 * U), U, 190 - 12 * abs(m - 3), 56, leaf_, fold=0.14, thick=11)
    w.part = "shy ones"
    for q, (s, g, h) in enumerate(((-600, 470, 330), (640, 430, 360), (-840, 120, 420), (850, 80, 400), (-500, -620, 520), (560, -600, 500))):
        b = P(s, land(s, g), g)
        c = b + U * h
        if not clear(c, 310) or not 700 < np.linalg.norm(c) < 980:
            continue
        o = W.unit(S * math.cos(1.9 * q) + G * math.sin(1.9 * q))
        fa = W.unit(-U * 0.8 + o * 0.55)
        fx = W.unit(np.cross(fa, U))
        fy = np.cross(fa, fx)
        bell(w, c, 0.15, fa, fx, fy, pale, fleck, leaf_, big=False)
        top = c - fa * 104
        w.rod([p for p in W.resample([top, top + U * 46 - o * 40, b + U * h * 0.6 - o * 90, b - o * 60], 30) if np.linalg.norm(p) < 1108], 16, 15, 29, leaf_)
    w.part = "snow"                                             # it came down in the night
    for q in range(90):
        a = 2.39996 * q
        r = 250 + 640 * math.sqrt((q + 0.5) / 90)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 30, g)
        if clear(c, 200):
            z = 56 + 30 * ((q * 0.618) % 1)
            w.plate(c, W.unit(U + 0.15 * S * math.sin(q)), G, (z, 14, z), pale)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, fleck, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(150, -420, 1020).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(1080, 60, 320).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 820, 700).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "front": {"pos": P(-420, 160, 1030).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Icebloom", "membrane": "Butterflies", "cytoplasm": ("Snowflake", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Gecko", "Mass"))]
HIVES = []
