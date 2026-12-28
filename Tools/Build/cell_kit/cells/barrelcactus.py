"""One golden barrel cactus, twenty ribs of spines and a ring of flowers on top, with a slice out of it and the core inside.

Do sit down.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "barrelcactus"
SEED = 3187
NAME = "Do Sit Down"
DESCRIPTION = "It is round, and it is comfortable looking, and it is about the height of a stool, and all over the world, in eleven languages, it is called the mother-in-law's cushion. She has heard. She was told by somebody at a garden centre. She did not say anything, she just went a little bit quiet, and she bought it, and she has it at home by the good chair, and she waters it twice a year and it is thriving. And on Sundays people come. They stand about in the room with their plates. And she looks up from her tea, and she smiles, and she says it. Fly in by the slice, round the light, down between the ribs, and up through the flowers. It is quite all right. Everybody always says that they would rather stand."
ORIGIN = {
    "maker": "a dry hillside in Mexico, thirty years, and a remark that somebody made at a wedding",
    "today": "a flora has nothing sharp on it",
    "needs": "a flora whose outside is all danger prisms and whose inside is not, with one way in, for those who are polite",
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


def barrel(w, c, k, up, skin, spine, bloom, big=True):
    """Ribs, spines along every rib, and flowers in a ring at the crown."""
    x = W.unit(G - up * (G @ up)); y = np.cross(up, x)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1108 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1108)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    part = w.part
    ribs = 18 if big else 7
    na, nv = (ribs * 4, 24) if big else (ribs * 2, 5)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.03, 0.985, nv + 1)
    def f(a, v, m=1.0):
        t = math.pi * v
        rib = 1 + 0.085 * math.cos(ribs * a) * math.sin(t)
        return c + ((x * math.cos(a) + y * math.sin(a)) * 740 * math.sin(t) ** 0.80 * rib * m - up * 690 * math.cos(t) * (1 if v < 0.5 else 1 - 0.10 * math.sin(math.pi * v) ** 6)) * k
    away = lambda a: abs((a - 0.10 + math.pi) % math.tau - math.pi)   # how far round from the slice
    cut = lambda a, v: big and away(a) < 0.62 and v > 0.16
    w.part = part + " skin"
    T.sheet(w, f, A, V, skin, thick=15 if big else 11, skip=lambda i, j: cut(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))))
    w.part = part + " spines"
    for i in range(ribs):
        a = math.tau * i / ribs
        for q, v in enumerate(np.linspace(0.14, 0.88, 11 if big else 3)):
            if cut(a, v) and away(a) < 0.60:
                continue
            p = f(a, v)
            o = W.unit(f(a, v, 1.05) - f(a, v, 0.95))
            o = W.unit(o * 1.0 - up * 0.8 * math.cos(math.pi * v))
            tt = W.unit(np.cross(up, o))
            if not big:
                if ok(p + o * 190 * k):
                    w.plate(p + o * 120 * k, tt, o, (13, 11, 240 * k), spine)
                continue
            for m in (-1, 0, 1):
                d = W.unit(o + tt * 0.75 * m + (0.25 if m == 0 else -0.15) * up)
                L = 150 if m == 0 else 116
                if ok(p + d * 40) and np.linalg.norm(p + d * (L + 26)) < 1104:
                    w.plate(p + d * (L / 2 + 26) , tt if m == 0 else W.unit(up - d * (up @ d)), d, (19, 13, L), spine)
    w.part = part + " blooms"
    n = 13 if big else 5
    for i in range(n):
        a = math.tau * i / n + 0.2
        o = x * math.cos(a) + y * math.sin(a)
        b = c + (o * 250 + up * 690) * k
        if not ok(b):
            continue
        if big:
            for j in range(6):
                d = W.unit(up + 0.55 * T.round_about(up, math.tau * j / 6 + i) + 0.25 * o)
                T.leaf(w, b + T.round_about(up, math.tau * j / 6 + i) * 18, d, T.round_about(up, math.tau * j / 6 + i), 128, 40, bloom, fold=0.1, thick=11)
        else:
            w.plate(b + up * 60 * k, o, up, (110 * k, 11, 170 * k), bloom)
    if big:
        w.part = part + " flesh"                                # the two faces of the slice, pale, and wet
        for z in (-1, 1):
            a = 0.10 + 0.66 * z
            us, vs = np.linspace(0.70, 0.985, 7), np.linspace(0.18, 0.96, 22)
            g = lambda u, v, a=a: c + (f(a, v) - c) * u
            T.sheet(w, g, us, vs, lambda i, j: bloom if i == 5 else skin, thick=12, skip=lambda i, j, g=g: not ok(g(mid(us, i), mid(vs, j))))
    w.part = part


def build(w):
    leaf_, gold, skin = W.TEAMS
    w.part = "great"
    barrel(w, U * 0, 1.0, W.unit(U * 0.985 + G * 0.15 - S * 0.05), skin, gold, leaf_)
    w.part = "others"                                           # the rest of the suite
    for q, (s, g, k) in enumerate(((-760, 420, 0.20), (790, 370, 0.22), (-880, -150, 0.27), (890, -200, 0.26), (-560, -760, 0.30), (500, -800, 0.29), (30, -960, 0.24), (-380, 800, 0.13), (420, 790, 0.12))):
        lo = land(s, g)
        c = P(s, lo + 640 * k, g)
        if not clear(c, 300) or not 600 < np.linalg.norm(c) < 1000:
            c = c * (960 / np.linalg.norm(c)) if np.linalg.norm(c) >= 1000 else c
            if not clear(c, 300):
                continue
        barrel(w, c, k, W.unit(U + 0.10 * T.round_about(U, 2.1 * q)), skin, gold, leaf_, big=False)
    w.part = "stones"                                           # raked
    for i in range(130):
        a, r = i * W.GOLDEN + 0.4, 1010 * math.sqrt((i + 0.5) / 130)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 28, g)
        if 520 < np.linalg.norm(p) < 1130 and clear(p, 220):
            w.plate(p, W.unit(U + 0.3 * T.round_about(U, i)), T.round_about(U, 2.2 * i), (40 + 8 * (i % 4), 28, 46), gold)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, gold, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-60, 250, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(820, 260, 720).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 520).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-360, -330, 1010).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Onlyalittlescratch", "membrane": "Canyon", "cytoplasm": ("Barb", "arches"), "sky": "Glasshouse"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Charge"), ("Cassida", "Time"), ("Echidna", "Mass"), ("Wisp", "Time"), ("Cassida", "Charge"), ("MoonMoth", "Space"))]
HIVES = []
