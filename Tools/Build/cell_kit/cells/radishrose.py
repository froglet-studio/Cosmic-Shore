"""A radish cut into a rose, its red skin turned back in petals with the white behind, and the core for the middle of it.

It took somebody twenty minutes. It will be eaten by a man talking about roads.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "radishrose"
SEED = 2749
NAME = "Somebody Is Having People Round"
DESCRIPTION = "There is a book, and the book says that anyone can do it. You take a radish and a small sharp knife and you cut it here, and here, and here, and then you leave it in cold water, and in the night it opens. It really does. It is a rose, and it is also a radish. There are eleven more on the plate, and not one of them is the same, and the last three are not roses, they are what happened. Nobody at the party will say a word about them. Fly in over the red petals, down past the white ones, round the core, and out through the leaves underneath."
ORIGIN = {
    "maker": "a small sharp knife, a bowl of cold water, and a library book",
    "today": "a pilot's cut in a living thing only ever takes a piece away",
    "needs": "a flora root that opens into a flower along the cuts that a pilot has made in it, if it is then left alone overnight",
}
U = W.unit(np.array([-0.02, 0.99, 0.06]))
G = W.unit(np.array([-0.68, -0.05, 0.73]) - U * (np.array([-0.68, -0.05, 0.73]) @ U))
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


TOP = W.unit(U * 0.80 + G * 0.60)
X = S
Y = W.unit(np.cross(TOP, X))


def rose(w, c, k, up, x, y, red, white, green, rows, big=True, slip=0.0):
    ok = (lambda p: 440 < np.linalg.norm(p) < 1112) if big else (lambda p: 540 < np.linalg.norm(p) < 1112)
    d = lambda a: x * math.cos(a) + y * math.sin(a)
    part = w.part
    for r, (n, R, stop, curl) in enumerate(rows):
        for q in range(n):
            a0 = math.tau * (q + 0.5 * (r % 2)) / n + slip * math.sin(5 * q)
            cu = curl * (1 + slip * 2 * math.sin(3 * q + 1))
            def pet(v, t, sc=1.0):                              # skin of a ball as far as the knife went, then thrown back
                b = math.pi - 0.10 - (math.pi - 0.10 - stop) * t
                wd = math.pi / n * 0.94 * (1 if t < 0.28 else math.cos((t - 0.28) / 0.72 * 1.30) ** 0.62)
                a = a0 + wd * v
                f = max(0.0, (t - 0.30) / 0.70)
                rr = R * sc
                return c + (up * (math.cos(b) * rr * 0.96 - cu * 0.95 * f ** 2.6) + d(a) * (math.sin(b) * rr + cu * f ** 1.6)) * k
            nv, nt = (9, 15) if big else (4, 6)
            sk = lambda f, m, nn: (lambda i, j: not ok(f(-1 + 2 * (i + 0.5) / (m - 1), (j + 0.5) / (nn - 1))) or not clear(f(0, (j + 0.5) / (nn - 1)), 170))
            w.part = part + f" row {r}"
            T.sheet(w, pet, np.linspace(-1, 1, nv), np.linspace(0, 1, nt), red if r == 0 else white, thick=13 if big else 11, skip=sk(pet, nv, nt))
            if big and r == 0:
                w.part = part + " white"
                inn = lambda v, t: pet(0.92 * v, 0.04 + 0.92 * t, 0.925) + up * 6
                T.sheet(w, inn, np.linspace(-1, 1, 8), np.linspace(0, 1, 13), white, thick=11, skip=sk(inn, 8, 13))
            if big and r == 1:                                  # a red edge on every inside one, where the knife left the skin on
                w.part = part + " edges"
                pts = [pet(v, 0.99 - 0.16 * v * v) + up * 30 for v in np.linspace(-0.8, 0.8, 9)]
                pts = [p for p in W.resample(pts, 34) if ok(p) and clear(p, 180)]
                if len(pts) > 1:
                    w.rod(pts, 24, 16, 33, red)
    w.part = part


def build(w):
    leaf_, white, red = W.TEAMS
    w.part = "great"
    rose(w, U * 0, 1.0, TOP, X, Y, red, white, leaf_, ((6, 640, 0.80, 430), (6, 535, 0.62, 190)))
    w.part = "ruff"                                             # they left the leaves on, for a handle
    for q in range(9):
        a = math.tau * q / 9
        o = W.unit(X * math.cos(a) + Y * math.sin(a) - TOP * 0.75)
        b = -TOP * 740
        def lf(v, t, o=o, b=b):                                 # wavy, and too big
            sd = np.cross(TOP, o)
            g = 1 + 0.18 * math.sin(20 * t)
            return b + o * 400 * t - U * 70 * t * t + sd * v * 74 * g * math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.7 + TOP * 26 * v * v
        T.sheet(w, lf, np.linspace(-1, 1, 5), np.linspace(0, 1, 11), leaf_, thick=11,
                skip=lambda i, j, f=lf: not 460 < np.linalg.norm(f(0, (j + 0.5) / 10)) < 1108 or not clear(f(0, (j + 0.5) / 10), 190))
    w.part = "tail"
    b = -TOP * 740
    pts = [b, b - TOP * 110 + S * 20, b - TOP * 220 + S * 90 - G * 20, b - TOP * 300 + S * 180]
    pts = [p for p in W.resample(pts, 30) if np.linalg.norm(p) < 1108]
    if len(pts) > 2:
        w.rod(pts, 40, 34, 29, red, taper=lambda t: 1 - 0.75 * t)
    w.part = "plate"                                            # eleven more
    for q in range(11):
        a = math.tau * (q + 0.5) / 11 + 0.05
        r = 590 + 90 * (q % 2)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 118, g)
        if not clear(c, 290):
            continue
        up = W.unit(U * 0.9 + 0.35 * (S * math.cos(2.2 * q) + G * math.sin(2.2 * q)))
        x = T.round_about(up, q)
        bad = q >= 8                                            # these are what happened
        rows = ((6, 690, 0.62, 300), (5, 520, 0.8, 100)) if not bad else ((4, 690, 0.9 + 0.2 * (q - 8), 90),)
        rose(w, c, 0.145, up, x, np.cross(up, x), red, white, leaf_, rows, big=False, slip=0.22 if bad else 0.03)
        for m in range(3):
            o = W.unit(-up * 0.4 + S * math.cos(2.1 * m + q) + G * math.sin(2.1 * m + q))
            T.leaf(w, c - up * 46 + o * 56, o, up, 96, 44, leaf_, fold=0.1, thick=11)
    w.part = "knife"
    c = P(-690, land(-690, 350) + 60, 350)
    h = W.unit(P(0.55, 0.05, 0.62)); z = W.unit(U + 0.1 * S); sd = np.cross(z, h)
    if clear(c, 260):
        for m in range(8):
            w.plate(c + h * 34 * m, z, h, (56 - 5.5 * m, 11, 33), white)
        w.rod([c - h * 24, c - h * 90, c - h * 150], 40, 26, 62, leaf_, normal=z)
    w.part = "bowl of water"                                    # overnight
    c = P(500, land(500, -390) + 84, -390)
    T.turned(w, c, U, lambda t: (76 + 116 * t ** 0.6, 130 * t), 18, 6, white, thick=12)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-440, 60, 1030).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(1080, 260, 280).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 990, 260).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "front": {"pos": P(110, 620, 950).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Segments", "membrane": "Upforthewedding", "cytoplasm": ("Slicing", "layers"), "sky": "Window"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Ant", "Mass"), ("Butterfly", "Space"), ("Ant", "Time"))]
HIVES = []
