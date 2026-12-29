"""One angel orchid, wings up, a halo, and a long gown with a fringe on it, holding the core in its arms.

It is about two inches tall and it lives in a ditch.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "angelorchid"
SEED = 3547
NAME = "It Was in a Ditch"
DESCRIPTION = "I was looking for my glove. And I got down on my hands and knees in the ditch, and there was an angel. It was white, and it had wings, up, like that, and its arms out, and a very good frock, right down to the ground. It was two inches high. And I did not say anything, because you do not, do you, you do not know what the form is. And I had a look along the ditch, and there were about forty. And I thought, well, that is a lot, for a ditch. Somebody must be in a great deal of trouble. And it turns out it is an orchid. It is trying to look like something nice to a moth. And the moth cannot see it at all, it is dark, he goes by the smell. So nobody knows who it is for. I found the glove. I have never been so careful getting up. Fly in between the arms, round the light, up behind the wings, and mind the hem."
ORIGIN = {
    "maker": "a wet ditch in the hills, a dark night, and forty of them",
    "today": "a flora in a ditch is a weed",
    "needs": "a flora in a ditch that makes you take your hat off",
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
    for z in (-1, 1):                                           # wings, up
        for row, (L0, th, n, fw) in enumerate(((620, 0.84, 8, 62), (640, 0.34, 7, 60), (540, -0.14, 6, 52))):
            w.part = "great wings"
            for k in range(n):
                t = k / (n - 1)
                root = P(z * (150 + 130 * t), 340 - 90 * row - 30 * t, -290 - 30 * row)
                an = th + 0.52 * (0.5 - t)
                h = W.unit(P(z * math.cos(an), math.sin(an), -0.10 - 0.10 * t))
                L = L0 * (1 - 0.34 * abs(t - 0.35))
                run = [root + h * L * s + P(z * 90 * s * s, -70 * s * s, 0) for s in np.linspace(0.08, 1, max(5, int(L / 62)))]
                for x, y in zip(run, run[1:]):
                    p = (x + y) / 2; s = np.linalg.norm(p - root) / L
                    if ok(p):
                        w.plate(p, W.unit(G + 0.25 * U), W.unit(y - x), (fw * (0.7 + 0.5 * math.sin(math.pi * min(1, s))), 13, np.linalg.norm(y - x) * 0.95), subject)
    c = P(0, 640, -20)                                          # a face, looking down at what it has got
    look = W.unit(P(0, -0.50, 1.0))
    w.part = "great head"
    for k, e in enumerate(W.fibonacci(86)):
        e = P(*e)
        w.plate(c + e * 118, e, T.round_about(e, k), (38, 15, 38), second)
    w.part = "great hair"
    for k, e in enumerate(W.fibonacci(130)):
        e = P(*e)
        if e @ look < 0.35 and e[1] > -0.75:
            w.plate(c + e * 158 - look * 12, e, W.unit(U - e * (U @ e)), (30, 16, 52), subject)
    w.part = "great eyes"
    for z in (-1, 1):                                           # shut
        for m in range(3):
            b = (m - 1) * 0.5
            w.plate(c + W.unit(look + P(z * 0.36 + 0.14 * (m - 1), 0.06 - 0.06 * math.cos(2 * b), 0)) * 142, look, S, (26, 12, 14), leaf_)
    w.part = "great halo"
    for ring in range(2):
        for i in range(30):
            a = math.tau * i / 30; o = P(math.cos(a), 0.26 * math.sin(a), 0.97 * math.sin(a))
            p = c + P(0, 215, -46) + o * (190 + 30 * ring)
            w.plate(p, W.unit(np.cross(o, P(-math.sin(a), 0.26 * math.cos(a), 0.97 * math.cos(a)))), P(-math.sin(a), 0.26 * math.cos(a), 0.97 * math.cos(a)), (22, 20, 40 + 5 * ring), leaf_)
    for z in (-1, 1):
        w.part = "great arms"                                   # it is holding it quite carefully
        run = [P(z * 190, 480, -90), P(z * 430, 380, -40), P(z * 530, 130, 60), P(z * 590, -130, 250), P(z * 330, -350, 440), P(z * 100, -480, 430)]
        pts = []
        for q in range(len(run) - 1):
            p0, p1, p2, p3 = run[max(0, q - 1)], run[q], run[q + 1], run[min(len(run) - 1, q + 2)]
            for t in np.linspace(0, 1, 8, endpoint=False):
                pts.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        run = [p for p in W.resample(pts, 36) if ok(p)]
        T.stem(w, run, lambda t: 58 - 26 * t + 34 * max(0, 1 - 5 * abs(t - 0.10)), 9, 36, lambda k, i: leaf_ if k in (len(run) - 9, len(run) - 8) else second, thick=12)
        w.part = "great hands"
        for m in range(4):
            h = W.unit(P(-z, 0.10 + 0.16 * (m - 1.5), 0.25))
            w.plate(P(z * 60, -480 + 26 * (m - 1.5), 446) + h * 40, G, h, (20, 20, 88), second)
    us, vs = np.linspace(-1, 1, 43), np.linspace(0, 1, 11)      # and a very good frock
    def gown(u, v, k=1.0):
        a = -math.pi / 2 + u * math.pi * 0.74
        r = (440 + 300 * v ** 0.9) * k + 34 * v * math.sin(12 * u * math.pi)
        return P(r * math.cos(a) * 1.02, -210 - 540 * v, r * math.sin(a) * (0.94 - 0.25 * v))
    w.part = "great gown"
    T.sheet(w, gown, us, vs, lambda i, j: subject if i % 7 else second, thick=12, skip=lambda i, j: not ok(gown(mid(us, i), mid(vs, j))) or not clear(gown(mid(us, i), mid(vs, j)), 260))
    w.part = "great fringe"
    for i in range(66):
        u = -1 + 2 * (i + 0.5) / 66
        p = gown(u, 1.0); q = P(p[0], 0, p[2]); h = W.unit(W.unit(q) * 0.7 - U + S * 0.25 * math.sin(2.3 * i))
        for m in range(2):
            x = p + h * (44 + 56 * m)
            if ok(x) and clear(x, 250):
                w.plate(x, W.unit(np.cross(h, S)), h, (15 - 3 * m, 12, 50), subject)
    w.part = "great back"
    run = [P(0, 540 - 60 * t, -60 - 420 * t ** 0.6) for t in np.linspace(0.1, 1, 8)] + [P(0, 480 - 900 * t, -480 - 90 * math.sin(math.pi * t)) for t in np.linspace(0.05, 1, 20)]
    T.stem(w, [p for p in W.resample(run, 38) if ok(p)], lambda t: 86 + 30 * t, 11, 38, second, thick=12)
    for q in range(9):                                          # there were about forty
        a = -math.pi / 2 + (q - 4) * 0.52; r = 930
        c1 = P(r * math.cos(a), land(r * math.cos(a), r * math.sin(a)) + 250 + 50 * math.sin(2 * q), r * math.sin(a))
        if not clear(c1, 400) or not ok(c1):
            continue
        w.part = "others"
        f_ = W.unit(P(-c1[0], 0, -c1[2] + 500)); sd = np.cross(U, f_)
        for e in W.fibonacci(12):
            w.plate(c1 + U * 92 + P(*e) * 26, P(*e), T.round_about(P(*e), 1), (18, 11, 18), second)
        for z in (-1, 1):
            for m in range(4):
                h = W.unit(sd * z + U * (0.35 + 0.45 * m))
                w.plate(c1 + U * 46 + h * 92 - f_ * 20, f_, h, (34, 12, 130), subject)
        for m in range(9):
            b = -1.2 + 2.4 * m / 8; h = W.unit(-U + sd * b * 0.8)
            w.plate(c1 + h * 70, W.unit(f_ + 0.1 * sd * b), h, (24, 13, 150), subject)
        w.part = "others stalks"
        st = [c1 - U * (150 + 34 * m) for m in range(6)]
        st = [p for p in st if ok(p) and p[1] > land(p[0], p[2])]
        if len(st) > 2:
            w.rod(st, 18, 18, 32, leaf_)
    w.part = "leaves"                                           # it is only grass
    for i in range(170):
        a = i * W.GOLDEN; r = 460 + 560 * ((i * 0.7549) % 1)
        s, g_ = r * math.cos(a), r * math.sin(a)
        b0 = P(s, land(s, g_) + 30, g_); h = W.unit(U + 0.5 * T.round_about(U, 2.1 * i)); L = 90 + 130 * ((i * 0.5698) % 1)
        if ok(b0) and ok(b0 + h * L) and clear(b0 + h * L, 280):
            for m in range(2):
                p = b0 + h * L * (0.28 + 0.5 * m) + T.round_about(U, 2.1 * i) * 18 * m
                w.plate(p, W.unit(np.cross(h, S)), h, (24 - 9 * m, 11, L * 0.46), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great eyes", "great head", "great halo", "great hands")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 110, 1104).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-840, 240, 680).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-260, -300, 1030).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Chrysalis", "membrane": "Rainforest", "cytoplasm": ("Lamplight", "streams"), "sky": "Rushes"}
FLORA = [
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "CottonGrass", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("Silkmoth", "Mass"), ("Midge", "Space"), ("Wisp", "Charge"), ("TreeFrog", "Mass"), ("Owl", "Space"))]
HIVES = []
