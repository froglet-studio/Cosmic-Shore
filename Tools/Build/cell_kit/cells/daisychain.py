"""One daisy chain, a ring of thirteen great daisies each with its stalk pushed through the next, hung round the core like a crown, in a field with plenty more.

It will not last till tea, and nobody has said so.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "daisychain"
SEED = 3623
NAME = "She Has Made You One"
DESCRIPTION = "You need a thumbnail. You pick one with a good fat stalk, and you make a slit in it, about there, and you do not go right through. And you get another one and you post him in, up to his neck. And you do that, for the whole of the afternoon. And they all look pleased. And you get to the end, and the last one has to go back through the first one, and that is the hard bit, because you are holding a hoop of flowers with your chin. And she did it, she is five. And she came all the way across the grass with it, in both hands, like a person carrying soup. And it was for me. And I had to bend down. I wore it on the bus. I wore it in the bank. And in the evening it had all gone a bit quiet, and I put it in some water. You never know. Fly in under the hoop, round the light, up through the middle, and in and out of the stalks. Keep your head still."
ORIGIN = {
    "maker": "a whole afternoon, a field nobody has mown, and one good thumbnail",
    "today": "a flora is on its own on its stalk",
    "needs": "a flora that has been introduced to twelve others and asked to hold on",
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
    N = W.unit(U * 0.80 + G * 0.60); X = S; Y = np.cross(N, X)  # tipped, the way you put it on
    n = 13; R_ = 735
    ring = lambda t, k=0.0, h=0.0: (X * math.cos(t) + Y * math.sin(t)) * (R_ + k) + N * h
    def daisy(c, n_, x, L, k, tag):
        """Pleased."""
        x = W.unit(x - n_ * (x @ n_)); y = np.cross(n_, x)
        w.part = tag + " eyes"
        for i in range(30):
            r = 0.40 * L * math.sqrt((i + 0.4) / 30); a = i * W.GOLDEN; h = x * math.cos(a) + y * math.sin(a); p = c + h * r + n_ * (0.26 * L * (1 - (r / (0.42 * L)) ** 2) + 6)
            if ok(p):
                w.plate(p, W.unit(n_ + h * 1.1 * r / (0.4 * L)), h, (0.135 * L, 0.22 * L + 16, 0.135 * L), subject)
        w.part = tag + " petals"
        for q in range(17):
            a = math.tau * q / 17; h = x * math.cos(a) + y * math.sin(a); up = 0.20 + 0.16 * math.sin(2.7 * q + k)
            for m in range(3):
                p = c + h * L * (0.55 + 0.24 * m) + n_ * L * up * (0.3 + 0.35 * m) * (0.55 + 0.24 * m)
                if ok(p):
                    w.plate(p, W.unit(n_ - h * up), W.unit(h + n_ * up), (L * (0.155, 0.19, 0.15)[m], 11, L * 0.225), second)
    for q in range(n):
        t = math.tau * (q + 0.5) / n; c = ring(t, 26 * math.sin(2.1 * q), 34 * math.cos(1.7 * q)); o = W.unit(ring(t)); tn = W.unit(-X * math.sin(t) + Y * math.cos(t))
        f_ = W.unit(o * 0.55 + N * (0.65 if q % 2 else 0.25) + G * 0.55 + tn * 0.22 * math.sin(2.9 * q))
        daisy(c + f_ * 34, f_, tn, 196, q, "great daisies")
        t1 = math.tau * (q + 1.5) / n; c1 = ring(t1, 26 * math.sin(2.1 * (q + 1)), 34 * math.cos(1.7 * (q + 1)))
        w.part = "great stalks"                                 # up to his neck
        run = [c + (c1 - c) * s + W.unit(c + (c1 - c) * s) * (46 * math.sin(math.pi * s) - 40) - N * 26 for s in np.linspace(0, 1.16, 14)]
        run = [p for p in W.resample(run, 34) if ok(p)]
        if len(run) > 3:
            T.stem(w, run, lambda s: 26, 7, 34, leaf_, thick=10)
        e = c1 - W.unit(c1) * 24 - N * 30; w.part = "great slits"   # and you do not go right through
        for z in (-1, 1):
            w.plate(e + W.unit(c1) * z * 34, W.unit(c1), tn, (26, 14, 92), leaf_)
    for i in range(52):                                         # plenty more
        a, r = i * W.GOLDEN, 380 + 640 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); H = 70 + 110 * ((i * 0.5698) % 1)
        b0 = P(s, land(s, g_) + 24, g_); h = W.unit(U + 0.25 * T.round_about(U, 2.1 * i)); top = b0 + h * H
        if not ok(top) or not clear(top, 270):
            continue
        w.part = "field stalks"
        w.rod([b0 + h * H * u for u in np.linspace(0, 0.92, 5)], 13, 13, 30, leaf_)
        daisy(top, W.unit(h + 0.5 * G), T.round_about(h, i), 62, i, "field")
    w.part = "grass"
    for i in range(260):
        a, r = i * W.GOLDEN + 0.4, 420 + 620 * ((i * 0.5698) % 1); s, g_ = r * math.cos(a), r * math.sin(a); L = 70 + 90 * ((i * 0.7549) % 1)
        b0 = P(s, land(s, g_) + 24, g_); h = W.unit(U + 0.5 * T.round_about(U, 1.7 * i))
        if ok(b0 + h * L) and clear(b0 + h * L, 250):
            w.plate(b0 + h * L * 0.55, W.unit(np.cross(h, S)), h, (20, 9, L), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great daisies eyes", "great daisies petals", "great slits", "great stalks")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 250, 1078).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 360, 730).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-240, -390, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Thereisonepieceover", "membrane": "Sunflowers", "cytoplasm": ("Daisychain", "even"), "sky": "Onemorefurrow"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Time"), ("Ladybird", "Charge"), ("Butterfly", "Space"), ("Grasshopper", "Mass"), ("Wisp", "Time"), ("Siskin", "Space"))]
HIVES = []
