"""A toaster in a wood, going off, with the core coming up between the two slices.

It is plugged into a tree. The tree has not said anything.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "toaster"
SEED = 2017
NAME = "Nearly Done"
DESCRIPTION = "Somebody wanted toast, and had everything but a kitchen. The plug goes into the oak, and the oak has turned out to be on. Fly in between the two slices, round the core, which has come up with them, and out where a corner has been bitten off to see. The dial goes from one to six. It has been left on six, and still they are not brown, and from time to time somebody pushes them down again."
ORIGIN = {
    "maker": "a person who could not wait for breakfast",
    "today": "the core stays in the middle however hard a cell pushes",
    "needs": "a dead flora with a spring in it, that goes down slowly while a team is winning and up all at once when it stops",
}
U = W.unit(np.array([0.06, 0.99, 0.03]))
G = W.unit(np.array([0.69, -0.03, 0.72]) - U * (np.array([0.69, -0.03, 0.72]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 880.0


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
    leaf_, tin, bread = W.TEAMS
    HS, HG, TOP, LOW = 650.0, 470.0, -170.0, -770.0
    def edge(a, r=0.24):                                        # a box with well rounded corners, as a curve
        c, s = math.cos(a), math.sin(a)
        return HS * np.sign(c) * abs(c) ** 0.42, HG * np.sign(s) * abs(s) ** 0.42
    n = 68
    A = [math.tau * i / n for i in range(n + 1)]
    w.part = "body"
    rows = [(1.02, LOW + 50), (1.03, -640), (1.03, -540), (1.02, -440), (1.01, -340), (0.985, -260), (0.93, -200), (0.86, TOP)]
    def f(a, j):
        s, g = edge(a)
        return P(s * rows[int(j)][0], rows[int(j)][1], g * rows[int(j)][0])
    T.sheet(w, f, A, list(range(len(rows))), lambda i, j: bread if j == 4 else tin, thick=14)
    for k in range(n):                                          # a skirt round the bottom, in black
        s, g = edge((A[k] + A[k + 1]) / 2)
        s1, g1 = edge(A[k])
        s2, g2 = edge(A[k + 1])
        d = P(s2 - s1, 0, g2 - g1)
        if np.linalg.norm(d) > 8:
            w.plate(P(s * 0.98, LOW + 14, g * 0.98), W.unit(np.cross(d, U)), d, (52, 16, np.linalg.norm(d) * 0.94), leaf_)
    w.part = "slots"                                            # the lips that the slices come up through
    for z in (-1, 1):
        for q in (-1, 1):
            w.rod([P(z * 500 + q * 62, TOP + 14, g) for g in np.linspace(-360, 360, 17)], 26, 26, 43, leaf_)
        for g in (-385, 385):
            w.rod([P(z * 500 + s, TOP + 14, g) for s in np.linspace(-50, 50, 4)], 26, 26, 32, leaf_)
        for k in range(8):                                      # the cage inside, showing down the slot
            w.rod([P(z * 500, u, -320 + 92 * k) for u in np.linspace(-460, -280, 5)], 12, 12, 42, bread)
    w.part = "toast"
    def inside(g, u, s):                                        # a slice, with its shoulders, and a bite out of one
        body = abs(g) < 330 and -330 < u < 300 or math.hypot((abs(g) - 205) / 172, (u - 300) / 118) < 1 or abs(g) < 210 and 0 < u < 392
        return body and not (s > 0 and math.hypot(g - 330, u - 340) < 218 + 20 * math.sin(5 * math.atan2(u - 340, g - 330)))
    m = 48
    for z in (-1, 1):
        lean = lambda u: 0.10 * max(0, u + 200)
        for i in range(-8, 9):
            for j in range(-8, 10):
                g, u = m * i, m * j + 18
                if not inside(g, u, z):
                    continue
                rim = [(di, dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if not inside(g + m * di, u + m * dj, z)]
                bitten = z > 0 and math.hypot(g - 330, u - 340) < 300
                for q in (-1, 1):
                    dom = bread
                    if not rim and z < 0 and q < 0 and (math.hypot(abs(g) - 110, u - 120) < 34 or 100 < math.hypot(g, u + 10) < 160 and u < -50):
                        dom = tin                               # somebody's face, a bit burnt
                    w.plate(P(z * (500 + lean(u)) + q * 34, u, g), S * q, U, (m * 0.95, 14, m * 0.95), dom)
                for di, dj in rim:
                    w.plate(P(z * (500 + lean(u)), u + dj * m / 2, g + di * m / 2), G * di + U * dj, S, (m * 0.95, 14, 54), bread if bitten else leaf_)
    w.part = "lever"
    for g in (-24, 24):
        w.rod([P(HS * 1.03 + 18, u, g) for u in np.linspace(-620, -300, 9)], 14, 14, 38, leaf_)
    for i in range(3):
        for j in range(3):
            w.plate(P(HS * 1.03 + 40 + 34 * i, -330, 36 * (j - 1)), U, G, (32, 34, 34), bread)
    w.part = "dial"
    c = P(330, -610, HG * 1.03 + 22)
    w.ring(c, G, 88, 22, 22, 26, leaf_)
    T.turned(w, c - G * 6, G, lambda t: (60, 50 * t), 14, 2, bread, thick=13)
    w.rod([c + G * 50 + P(math.cos(0.7), math.sin(0.7), 0) * v for v in (-30, 0, 30)], 20, 17, 29, tin)
    for k in range(6):
        a = 3.9 - 0.94 * k
        w.plate(c + P(math.cos(a), math.sin(a), 0) * 122, G, P(math.cos(a), math.sin(a), 0), (13 + 3 * k, 15, 34), bread)
    w.part = "badge"                                            # the maker's name in chrome, in joined up writing
    pts = [P(-420 + 330 * t, -600 + 46 * math.sin(24 * t) * (1 - 0.4 * t), HG * 1.03 + 24) for t in np.linspace(0, 1, 54)]
    w.rod(pts, 16, 16, 15, bread)
    w.rod([P(-430 + 340 * t, -680, HG * 1.03 + 24) for t in np.linspace(0, 1, 9)], 14, 14, 38, bread)
    w.part = "feet"
    for z in (-1, 1):
        for q in (-1, 1):
            T.turned(w, P(z * 500, LOW - 8, q * 340), -U, lambda t: (52 - 12 * t, 70 * t), 12, 2, leaf_, thick=13)
    w.part = "flex"                                             # out of the back, through the ferns, and into the tree
    tree_ = P(-760, land(-760, -560), -560)
    pts = [P(-300, -690, -HG - 30), P(-330, -760, -640), P(-120, -790, -760), P(-380, -780, -800), P(-560, -740, -700), P(-640, -600, -600), P(-690, -470, -540)]
    line = W.resample(pts, 27)
    w.rod([p if p @ U > land(p @ S, p @ G) + 16 else P(p @ S, land(p @ S, p @ G) + 16, p @ G) for p in line], 22, 22, 26, leaf_)
    d = W.unit(P(-0.8, 0.1, -0.35))
    p = P(-690, -470, -540)
    for i in range(3):
        w.ring(p + d * 22 * i, d, 34 - 4 * i, 24, 21, 9, bread)
    T.stem(w, W.resample([tree_, tree_ + U * 500 + P(-20, 0, -10), tree_ + U * 900 + P(120, 0, 60)], 46), lambda t: 82 - 34 * t, 13, 46, tin, thick=14, furrow=0.1)
    w.part = "plate"                                            # and one that came out earlier, with butter
    c = P(-200, land(-200, 620) + 70, 620)
    w.ring(c, U, 146, 50, 15, 22, leaf_)
    for i in range(-2, 3):
        for j in range(-2, 3):
            w.plate(c + P(44 * i, 34, 44 * j), U, S, (42, 26, 42), bread)
    w.plate(c + P(10, 62, -8), U, P(1, 0, 0.4), (58, 26, 72), leaf_)
    w.rod([c + P(-190, 10, -110 + 40 * k) for k in range(6)], 22, 14, 38, tin)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (foot @ S < -450 and -900 < foot @ G < -200):
            tree(w, foot, 980, 48, tin, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (p @ S < -450 and -900 < p @ G < -200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(430, 330, 990).tolist(), "target": P(0, -20, 0).tolist(), "fov": 116},
    "bite": {"pos": P(1020, 330, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "above": {"pos": P(-420, 960, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "face": {"pos": P(-990, 260, 400).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Nineofthem", "membrane": "Setittofour", "cytoplasm": ("Bakery", "layers"), "sky": "Bothsides"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Ant", "Time"), ("Ant", "Mass"))]
HIVES = []
