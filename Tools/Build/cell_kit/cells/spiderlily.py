"""A red spider lily, a wheel of ribbons curled right back and long stamens arching up over them, with the core for the hub.

The leaves come up when the flower has gone. They have never once met.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "spiderlily"
SEED = 2707
NAME = "It Leaves a Note"
DESCRIPTION = "The leaves come up in the cold and have the place to themselves all winter, and wonder who they are doing it for. In spring they lie down. The whole summer there is nothing there at all. Then a storm comes, and three days after it there is a bare green stalk and a red firework on top of it, looking about for somebody to thank. It leaves a note. They have been writing to each other like this for a very long time. Fly in under the long curved stamens as under the ribs of an umbrella, over the ribbons, round the core, and down the bare stalk to see what is just coming up."
ORIGIN = {
    "maker": "the bank of a rice field, a storm, and three days",
    "today": "a flora in a cell has all its parts at once",
    "needs": "a flora that is leaves in one season and a flower in the next and never both, each growing on what the other put by",
}
U = W.unit(np.array([0.04, 0.99, -0.05]))
G = W.unit(np.array([0.71, -0.03, -0.7]) - U * (np.array([0.71, -0.03, -0.7]) @ U))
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


def lily(w, d, up, red, pale, k=1.0, hub=None):
    """One flower of the wheel, out along d. Six crinkled ribbons that roll back, and seven long threads that sweep up."""
    hub = U * 0 if hub is None else hub
    ok = lambda p: 438 < np.linalg.norm(p) < 1114
    e = np.cross(d, up)
    part = w.part
    for q in range(6):
        a = math.tau * q / 6 + 0.26
        o = W.unit(e * math.cos(a) + up * math.sin(a))
        s = np.cross(d, o)
        def f(v, t):                                            # out, over, and round into a curl
            ang = 4.3 * t ** 1.25
            R = 205 * (1 - 0.42 * t)
            c = d * (520 + 150 * math.sin(min(ang, 1.9)) - 60 * max(0, t - 0.4)) + o * (60 + R * (1 - math.cos(ang)) + 60 * t)
            wd = 60 * math.sin(math.pi * (0.13 + 0.80 * t)) ** 0.6 * (1 + 0.16 * math.sin(26 * t + 3 * v))
            return hub + (c + s * wd * v + d * 9 * math.sin(24 * t) * v) * k
        w.part = part + " ribbons"
        T.sheet(w, f, np.linspace(-1, 1, 4), np.linspace(0, 1, 17), red, thick=12,
                skip=lambda i, j, f=f: not ok(f(0, (j + 0.5) / 16)) or not clear(f(0, (j + 0.5) / 16), 170))
        if q % 2 == 0:
            w.part = part + " midribs"
            pts = [f(0, t) + W.unit(np.cross(f(0.5, t) - f(-0.5, t), f(0, min(1, t + 0.03)) - f(0, max(0, t - 0.03)))) * 24 for t in np.linspace(0.04, 0.72, 20)]
            pts = [p for p in W.resample(pts, 32) if ok(p) and clear(p, 180)]
            if len(pts) > 2:
                w.rod(pts, 12, 11, 31, pale)
    w.part = part + " threads"
    for q in range(7):
        b = -0.60 + 0.20 * q
        o = W.unit(d * math.cos(b) + e * math.sin(b))
        L = 1.0 if q != 3 else 1.06
        pts = [d * 500 + o * 20, o * 760 - up * 60, o * 985 + up * 60, o * 1010 * L + up * 270, o * 900 * L + up * 500]
        pts = [hub + p * k for p in W.resample(pts, 38)]
        pts = [p for p in pts if ok(p) and clear(p, 180)]
        if len(pts) > 2:
            w.rod(pts, 15, 13, 37, red)
            n = W.unit(pts[-1] - pts[-2])
            x = W.unit(np.cross(n, o))
            w.rod([pts[-1] + n * 20 - x * 34, pts[-1] + n * 24, pts[-1] + n * 20 + x * 34], 22, 18, 33, pale)
    w.part = part


def build(w):
    leaf_, pale, red = W.TEAMS
    w.part = "wheel"
    n = 7
    for q in range(n):
        a = math.tau * (q + 0.5) / n + 0.02
        d = W.unit(S * math.cos(a) + G * math.sin(a) + 0.10 * U)
        up = W.unit(U - d * (U @ d))
        lily(w, d, up, red, pale)
    w.part = "collar"                                           # a scrap of dry paper, where they all come from
    for q in range(7):
        a = math.tau * q / 7
        d = W.unit(S * math.cos(a) + G * math.sin(a) - 0.75 * U)
        T.leaf(w, d * 470, W.unit(d + 0.5 * U), W.unit(-U), 170, 60, pale, fold=0.1, thick=11)
    w.part = "stalk"                                            # with nothing on it at all
    b = P(0, land(0, 0), 0)
    T.stem(w, list(W.resample([-U * 480, b], 33)), lambda t: 52 + 8 * t, 7, 32, leaf_, thick=13)
    w.part = "leaves"                                           # just coming up, and looking about
    for q in range(34):
        a = 2.39996 * q
        r = 120 + 330 * math.sqrt((q + 0.5) / 34)
        s, g = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g) + 8, g)
        o = P(math.cos(a), 0, math.sin(a))
        L = 90 + 80 * ((q * 0.618) % 1)
        if clear(b + U * L, 240):
            w.rod(W.resample([b, b + U * L * 0.6 + o * 8, b + U * L + o * 34], 26), 26, 11, 25, leaf_, taper=lambda t: 1 - 0.55 * t)
    w.part = "field"                                            # all along the bank, on the same day
    for q, (s, g, h) in enumerate(((-560, 520, 230), (600, 480, 250), (-820, 120, 270), (840, 60, 260), (-260, 760, 170), (320, 760, 170), (-680, -420, 280), (690, -450, 280), (-240, -780, 270), (260, -800, 260))):
        b = P(s, land(s, g), g)
        c = b + U * h
        if not clear(c, 320) or not 700 < np.linalg.norm(c) < 960:
            continue
        w.rod(list(W.resample([b + U * 6, c - U * 26], 30)), 17, 16, 29, leaf_)
        for m in range(6):
            a = math.tau * m / 6 + q
            o = S * math.cos(a) + G * math.sin(a)
            for e in (-0.35, 0.35):
                x = W.unit(o + e * np.cross(U, o))
                pts = [c + x * 22, c + x * 62 + U * 26, c + x * 92 + U * 6, c + x * 84 - U * 26, c + x * 62 - U * 28]
                w.rod(W.resample(pts, 22), 17, 11, 21, red)
            pts = [c + o * 24, c + o * 100 - U * 4, c + o * 142 + U * 50, c + o * 130 + U * 108]
            pts = [p for p in W.resample(pts, 26) if clear(p, 220) and np.linalg.norm(p) < 1108]
            if len(pts) > 1:
                w.rod(pts, 9, 9, 25, red)
                w.plate(pts[-1] + U * 14, U, o, (26, 13, 14), pale)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, pale, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-430, -250, 1010).tolist(), "target": P(0, 120, 0).tolist(), "fov": 122},
    "above": {"pos": P(-330, 960, 480).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "side": {"pos": P(1110, 40, 230).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
    "over": {"pos": P(260, 420, 1030).tolist(), "target": P(0, 90, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Keepthemgoing", "membrane": "Nothingtowear", "cytoplasm": ("Hallowseve", "layers"), "sky": "Toedancers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Dragonfly", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Beetle", "Time"))]
HIVES = []
