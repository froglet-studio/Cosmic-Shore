"""One weaver ants nest, a ball of living leaves sewn edge to edge with silk round the core, the last seam still open, and two rows of ants holding each other round the waist and pulling.

One of them is holding the baby. The baby is the glue.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "weaverants"
SEED = 3571
NAME = "Everybody Pull"
DESCRIPTION = "They wanted to make a house out of leaves, and the leaves were too far apart. You or I would have gone home. And one of them got hold of that leaf, and could not reach the other one. So another one got hold of him, round the middle. And another one got hold of him. And they made a chain, of ants, across nothing, and got hold of the other leaf, and everybody pulled. And it came. And they are holding it, and nobody can let go to do the sewing. So somebody goes and gets the baby. And the baby has got silk, it was saving it up for a cocoon, it was going to be very smart. And they hold it by the middle and dab it, this side, that side, like a tube of glue. And nobody asks the baby. It is quite happy. It gets to come to work. Fly in at the open seam, round the light, up under the stitches, and out where the leaf stalks are. Breathe in as you pass."
ORIGIN = {
    "maker": "a mango tree, a warm wind, and rather a lot of people with one idea",
    "today": "a flora keeps its leaves apart",
    "needs": "a flora whose leaves have been introduced to each other",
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
    n = 7
    seam = math.pi / 2                                          # not quite done yet
    def f(q, u, v):
        a0 = seam + math.tau * (q + 0.5) / n
        lat = -1.25 + 2.55 * v
        half = math.pi / n * (0.985 if q not in (0, n - 1) else 0.86)
        sh = (0.86 if q == 0 else -0.86) * 0 + (0.13 if q == 0 else -0.13 if q == n - 1 else 0)
        a = a0 + sh + u * half * (1 - 0.10 * math.cos(3 * lat))
        r = 640 + 30 * math.cos(2 * lat) - 34 * u * u + (70 * max(0, abs(u) - 0.6) if (q == 0 and u < 0) or (q == n - 1 and u > 0) else 0)
        return P(r * math.cos(lat) * math.cos(a), 1.12 * r * math.sin(lat), r * math.cos(lat) * math.sin(a))
    us, vs = np.linspace(-1, 1, 10), np.linspace(0, 1, 26)
    for q in range(n):
        w.part = "great leaves"
        T.sheet(w, lambda u, v: f(q, u, v), us, vs, leaf_, thick=3.5, skip=lambda i, j: not ok(f(q, mid(us, i), mid(vs, j))) or (q == 3 and i in (3, 4, 5) and 9 < j < 16))
        w.part = "great ribs"
        run = [p for p in W.resample([f(q, 0, v) * 1.045 for v in np.linspace(0.02, 0.98, 40)], 40) if ok(p)]
        if q != 3:
            for x, y in zip(run, run[1:]):
                w.plate((x + y) / 2, W.unit(x + y), W.unit(y - x), (34, 26, 38), second)
        if q == n - 1:
            continue
        w.part = "great stitches"                               # this side, that side
        for k in range(26):
            v = 0.05 + 0.90 * (k + 0.5) / 26; z = 1 if k % 2 else -1
            p = (f(q, 1, v) + f(q + 1, -1, v)) / 2 * 1.035
            along = W.unit(f(q, 1, min(1, v + 0.03)) - f(q, 1, max(0, v - 0.03))); out = W.unit(p); h = W.unit(np.cross(out, along) + along * 0.5 * z)
            if ok(p):
                w.plate(p, out, h, (18, 13, 118), second)
    def ant(c, d, up, L, tag, gape=0.0):
        """One of us."""
        d = W.unit(d); up = W.unit(up - d * (up @ d)); sd = np.cross(up, d)
        w.part = tag
        for at_, rx, rr in ((-0.36, 0.20, 0.155), (0.04, 0.17, 0.085), (0.36, 0.13, 0.125)):
            m = 20 if rr > 0.1 else 12
            for i, e in enumerate(W.fibonacci(m)):
                e = P(*e)
                p = c + d * L * (at_ + e[2] * rx) + sd * e[0] * rr * L + up * e[1] * rr * L
                w.plate(p, W.unit(d * e[2] * rr + (sd * e[0] + up * e[1]) * rx), T.round_about(e, i), (L * 0.10, 44, L * 0.10), subject)
        w.part = tag + " legs"
        for z in (-1, 1):
            for m in range(3):
                h = W.unit(sd * z * 0.9 + up * 0.5 + d * (0.7 - 0.7 * m)); k = W.unit(sd * z * 0.5 - up + d * (0.35 - 0.35 * m))
                a0 = c + d * L * (0.12 - 0.09 * m) + sd * z * L * 0.07
                w.plate(a0 + h * L * 0.13, d, h, (L * 0.05, L * 0.05, L * 0.22), subject)
                w.plate(a0 + h * L * 0.25 + k * L * 0.15, d, k, (L * 0.045, L * 0.045, L * 0.27), subject)
            h = W.unit(d + sd * z * (0.35 + gape))
            w.plate(c + d * L * 0.53 + sd * z * L * 0.05, up, h, (L * 0.035, L * 0.05, L * 0.12), second)
            h = W.unit(d * 0.7 + sd * z * 0.7 + up * 0.6)
            w.plate(c + d * L * 0.46 + sd * z * L * 0.07 + up * L * 0.10 + h * L * 0.13, up, h, (L * 0.022, L * 0.022, L * 0.26), subject)
    for row, lat in enumerate((-0.50, 0.02, 0.52)):             # everybody got hold of him, round the middle
        v = (lat + 1.25) / 2.55
        A, B = f(n - 1, 0.97, v) * 1.06, f(0, -0.97, v) * 1.06
        m = 2
        L = np.linalg.norm(B - A) / m * 1.12
        for k in range(m):
            t = (k + 0.5) / m
            c = A + (B - A) * t; c = c + W.unit(c) * (56 + 60 * math.sin(math.pi * t)) - U * 26 * math.sin(math.pi * t)
            ant(c, (B - A) * (1 if row % 2 else -1), W.unit(c), max(150, L), "ants chain", 0.3)
    c = P(-330, 420, 560); ant(c, W.unit(P(0.8, -0.35, 0.1)), W.unit(c), 260, "ants nurse", 0.5)
    w.part = "great baby"                                       # it gets to come to work
    b = c + W.unit(P(0.8, -0.35, 0.1)) * 190
    for m in range(5):
        for i, e in enumerate(W.fibonacci(9)):
            e = P(*e); r = 34 - 3.5 * abs(m - 2) * 2
            w.plate(b + W.unit(P(-0.2, -0.9, 0.35)) * (30 * m - 40) + e * r, e, T.round_about(e, i), (24, 11, 24), second)
    for k, (d, s) in enumerate(((P(0.8, 0.45, 0.45), 230), (P(-0.9, -0.1, 0.42), 240), (P(0.62, -0.55, 0.62), 220), (P(0.95, -0.1, -0.2), 230), (P(-0.6, 0.75, -0.2), 230), (P(0.1, 0.97, 0.1), 240), (P(-0.7, -0.55, 0.45), 220), (P(0.9, 0.1, 0.1), 240), (P(-0.95, 0.35, 0.1), 240), (P(0.4, 0.85, -0.5), 240), (P(-0.3, 0.2, -1), 240), (P(0.7, 0.3, -0.75), 240), (P(-0.75, -0.2, -0.6), 230), (P(0.2, -0.5, -0.85), 230), (P(-0.35, 0.9, 0.35), 230))):
        d = W.unit(d); p = d * (640 + 88 + 70 * abs(d[1]) ** 2)
        if ok(p) and clear(p, 300):
            ant(p, T.round_about(d, 1.7 * k), d, s, "ants")
    w.part = "twig"
    run = [P(-960 + 1900 * t, 800 + 120 * math.sin(math.pi * t) , -360 - 60 * math.sin(5 * t)) for t in np.linspace(0, 1, 46)]
    run = [p for p in W.resample(run, 44) if ok(p)]
    T.stem(w, run, lambda t: 62 - 18 * t, 9, 44, second, thick=13)
    for q in range(16):
        c = run[min(len(run) - 1, 2 + q * len(run) // 17)]; z = 1 if q % 2 else -1
        h = W.unit(P(0.3 * math.sin(2.1 * q), -0.55 + 0.2 * z, 0.4 * z - 0.5)); w.part = "leaves"
        if ok(c + h * 300) and np.linalg.norm(c + h * 250) > 850 and clear(c + h * 200, 300):
            T.leaf(w, c + h * 60, h, W.unit(U - h * (U @ h)), 300, 74, second, fold=0.2, thick=11)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great baby", "ants chain legs", "ants chain", "ants nurse legs", "ants nurse", "ants legs", "ants")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 100, 1104).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 220, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-240, -360, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Marchers", "membrane": "Beetlemarch", "cytoplasm": ("Foragers", "streams"), "sky": "Dandelions"}
FLORA = [
    {"species": "AirPlant", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Charge"), ("Ant", "Mass"), ("Ant", "Time"), ("Gecko", "Space"), ("Butterfly", "Space"), ("Wisp", "Mass"))]
HIVES = []
