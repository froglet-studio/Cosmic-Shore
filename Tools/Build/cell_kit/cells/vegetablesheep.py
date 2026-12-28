"""A vegetable sheep on a mountain, a cushion of ten thousand little woolly rosettes, hollow, with the core inside it, a real sheep standing beside it, and a dog.

The dog has been told to fetch it in.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "vegetablesheep"
SEED = 3511
NAME = "One of These Is a Sheep"
DESCRIPTION = "It is on a mountain in New Zealand, a very long way up, and it is a bush. But it is a bush that is white, and round, and woolly, and about four feet long, and it sits on the hillside in the mist with a few others. And shepherds have climbed up there. For hours. In the rain. They have stood in front of it, and they have said, come on, then. And they have sent the dog. And the dog goes up there and has a look. And comes back, and does not know how to put it. You see, it is all leaves. It is about ten thousand little leaves, very tight, with fur on, because it is cold. It has got no idea it is doing an impression. And there is a real one next to it. I have been looking for a quarter of an hour, and I am nearly sure it is the one that moved. Fly in through the wool, round the light, and out by the back. If one of them coughs, that is the sheep."
ORIGIN = {
    "maker": "a cold stony mountain, a great deal of wind, and one tired shepherd",
    "today": "a flora is not mistaken for anybody",
    "needs": "a flora so well wrapped up that people have tried to shear it",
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
    # the bush
    form = lambda d: P(d[0] * 660, d[1] * 590, d[2] * 640) * (1 + 0.05 * math.sin(5 * d[0] + 1) * math.cos(6 * d[2]))
    door = lambda d: d[2] > 0.62 + 0.05 * math.sin(9 * d[0]) and abs(d[0]) < 0.62 or d[2] < -0.86 or d[0] > 0.93
    pts = [np.array([x, y, z]) for x, y, z in (tuple(v) for v in W.fibonacci(640))]
    for k, d in enumerate(pts):
        if door(d):
            continue
        p = form(d)
        if p @ U < -500 or not ok(p):
            continue
        n_ = W.unit(P(d[0] / 660, d[1] / 590, d[2] / 640))
        x = T.round_about(n_, 1.3 * k); y = np.cross(n_, x)
        w.part = "great wool"                                   # one of the ten thousand
        w.plate(p, n_, x, (60, 34, 60), subject)
        for q in range(5):
            b = math.tau * q / 5
            h = x * math.cos(b) + y * math.sin(b)
            e = p + h * 46 + n_ * -8
            if ok(e):
                w.plate(e, W.unit(n_ + h * 0.7), h, (34, 13, 32), subject if k % 7 else second)
    w.part = "great inside"                                     # twigs, and it is quite warm
    for k, d in enumerate(W.fibonacci(90)):
        d = np.array(d)
        if door(d) or d[1] < -0.75:
            continue
        a_, b_ = P(*d) * 474, form(d) - W.unit(form(d)) * 60
        if np.linalg.norm(b_ - a_) > 60:
            run = [a_ + (b_ - a_) * t + T.round_about(P(*d), k) * 24 * math.sin(math.pi * t) for t in np.linspace(0, 1, 5)]
            run = [p for p in W.resample(run, 40) if ok(p)]
            if len(run) > 2:
                w.rod(run, 20, 20, 38, second)
    def quad(c, d, L, fleece, skin, face, tag, sit=False):
        """Somebody with four legs: c the middle, d the way they face, L how long."""
        sd = np.cross(U, d)
        w.part = tag
        back = [c + d * L * (t - 0.5) + U * L * (0.30 * (1 - t) * -1 if sit else 0.03 * math.sin(math.pi * t)) + (U * L * 0.22 * t if sit else 0) for t in np.linspace(0, 1, 16)]
        T.stem(w, back, lambda t: L * (0.30 if not sit else 0.17) * math.sin(math.pi * (0.24 + 0.54 * t)) ** 0.8, 13, L / 11, fleece, thick=12)
        nk = back[-1] + d * L * (0.10 if not sit else 0.12) + U * L * (0.22 if not sit else 0.20); H = 1.35 if not sit else 1.15
        w.part = tag + " face"
        T.turned(w, nk - d * L * 0.06, W.unit(d - U * 0.22), lambda v: (H * L * (0.125 - 0.055 * v), H * L * 0.34 * v), 11, 5, face, thick=12)
        for z in (-1, 1):
            h = W.unit(sd * z + U * (0.05 if not sit else 1.1) - d * 0.2)
            w.plate(nk + sd * z * L * 0.12 * H + h * L * 0.11 * H + U * L * 0.06 * H, W.unit(np.cross(h, d)), h, (L * 0.085 * H, L * 0.035, L * 0.17 * H), face)
            w.plate(nk + d * L * 0.10 + sd * z * L * 0.115 * H + U * L * 0.06 * H, W.unit(sd * z + 0.4 * U), d, (L * 0.035, L * 0.035, L * 0.045), leaf_ if face != leaf_ else subject)
            for t in ((-0.32, 0.30) if not sit else (0.42,)):
                top = c + d * L * t + sd * z * L * 0.13 - U * L * (0.20 if not sit else 0.0)
                for m in range(4):
                    w.plate(top - U * L * (0.05 + 0.10 * m), d, U, (L * 0.075, L * 0.075, L * 0.09), skin)
    def crag(c, r):                                             # a place to stand
        w.part = "crag"
        for i in range(46):
            a = i * W.GOLDEN; q = r * math.sqrt((i + 0.5) / 46)
            for k in range(4):
                p = c + P(q * 1.25 * math.cos(a), -74 * k - 0.0016 * q * q, q * math.sin(a)) * (1 + 0.0 * k)
                if ok(p) and p @ U > land(p @ S, p @ G) and np.linalg.norm(p) > 640:
                    w.plate(p, W.unit(U + 0.25 * T.round_about(U, i + k)), T.round_about(U, i), (66, 30, 74), leaf_)
    c = P(-815, -150, 330)
    crag(c - U * 262, 190)                     # it is this one
    quad(c, W.unit(P(0.96, 0, 0.28)), 450, subject, second, second, "sheep")
    w.part = "sheep wool"                                       # this is the real thing
    hd_ = W.unit(P(0.96, 0, 0.28)); sd_ = np.cross(U, hd_)
    for i, e in enumerate(W.fibonacci(120)):
        p = c + hd_ * e[0] * 235 + U * (e[1] * 168) + sd_ * e[2] * 168
        if ok(p) and e[1] > -0.75 and e[0] < 0.88:
            n_ = W.unit(p - c)
            w.plate(p, n_, T.round_about(n_, 1.7 * i), (50, 22, 50), subject)
    c2 = P(800, -190, 380)
    crag(c2 - U * 230, 150)                      # and somebody who would rather not say
    quad(c2, W.unit(P(-0.95, 0, 0.30)), 400, second, second, leaf_, "dog", sit=True)
    for q, (s, g_, k) in enumerate(((-860, -420, 0.27), (860, -420, 0.27), (-600, -760, 0.33), (640, -740, 0.30), (30, -960, 0.27))):
        c = P(s, land(s, g_) + 420 * k, g_)                     # not these
        w.part = "others"
        for i, d in enumerate(W.fibonacci(110)):
            if d @ U < -0.5:
                continue
            p = c + P(d[0] * 800, d[1] * 590, d[2] * 640) * k
            if ok(p) and clear(p, 260):
                n_ = W.unit(p - c)
                w.plate(p, n_, T.round_about(n_, i), (42, 26, 42), subject)
    w.part = "scree"                                            # it is steeper than it looks
    for i in range(190):
        a, r = i * W.GOLDEN, 1040 * math.sqrt((i + 0.5) / 190)
        s, g_ = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g_) + 40 + 26 * ((i * 0.5698) % 1), g_)
        if ok(p) and clear(p, 230):
            z = 40 + 62 * ((i * 0.7549) % 1)
            w.plate(p, W.unit(U + 0.6 * T.round_about(U, 1.9 * i)), T.round_about(U, i), (z, 30, z * 1.3), second if i % 3 else leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "sheep face", "dog face", "sheep", "dog")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-420, 60, 1020).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(0, -60, 1108).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-120, -300, 1050).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Cloudrepairs", "cytoplasm": ("Lawn", "streams"), "sky": "Yarnballs"}
FLORA = [
    {"species": "MossCampion", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Edelweiss", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Space"), ("Siskin", "Time"), ("Rootvole", "Mass"), ("Wisp", "Charge"), ("Owl", "Mass"), ("Butterfly", "Space"))]
HIVES = []
