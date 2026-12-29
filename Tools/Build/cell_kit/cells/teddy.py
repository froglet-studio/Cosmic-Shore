"""A teddy bear left sitting in a wood, with something in its lap to mind until somebody comes back.

It has been a good while now. It has not mentioned it.
"""
import math

import numpy as np

import land as order
import world as W
import wood as T
from cells.cuckoo import bird

KEY = "teddy"
SEED = 1741
NAME = "You Said You Would Come Back"
DESCRIPTION = "He was put down here while somebody tied a shoelace, and told to look after this. He is still looking after it. One ear has gone and one eye is a button off a coat, and the wood has grown up round him very politely. Fly in under his chin and between his arms, round the core, and out over his feet. He will not mind. Nobody has been for ages."
ORIGIN = {
    "maker": "a grandmother, from a coat and a pillow, in one evening",
    "today": "a creature in a cell guards its heart and nothing else",
    "needs": "a dead fauna, stuffed, that will hold a living heart for somebody and give it back when asked",
}
U = W.unit(np.array([0.04, 0.99, 0.1]))
G = W.unit(np.array([0.73, 0.0, 0.68]) - U * (np.array([0.73, 0.0, 0.68]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 830.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)



def build(w):
    leaf_, thread, plush = W.TEAMS
    def ball(c, r, up, n, m, dom, sx=1.0, sy=1.0, sz=1.0, skip=None, thick=9):
        """A stuffed ball: rows of plush round `up`, stretched along S, U and G."""
        x, y = W.tangent_pair(up)
        def f(v, a):
            b = math.pi * v
            d = up * math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b)
            return c + (S * (d @ S) * sx + U * (d @ U) * sy + G * (d @ G) * sz) * r
        T.sheet(w, f, np.linspace(0.05, 0.95, m + 1), np.linspace(0, math.tau, n + 1), dom, skip=skip, thick=thick)
    # sitting behind the core, leaning over it a little
    w.part = "body"
    n, m = 46, 18
    def body(v, a):
        b = math.pi * v
        r = 730 * math.sin(b) ** 0.75 * (1 - 0.16 * math.cos(b))
        return P(r * math.cos(a) * 1.02, -150 + 600 * math.cos(b), -560 + 400 * math.sin(b) ** 0.75 * math.sin(a) + 110 * math.cos(b))
    def kept(p):
        return 446 < np.linalg.norm(p) < 1150
    us, vs = np.linspace(0.06, 0.95, m + 1), np.linspace(0, math.tau, n + 1)
    def bodygone(i, j):
        p = body((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)
        return not kept(p) or ((p @ S - 330) / 120) ** 2 + ((p @ U + 130) / 100) ** 2 < 1 and math.sin(vs[j]) < 0
    T.sheet(w, body, us, vs, plush, skip=bodygone, thick=8)
    w.part = "stuffing"                                         # out at the back, where a seam has gone
    for k in range(20):
        o = W.unit(P(0.4 * math.sin(2.4 * k), 0.4 * math.cos(1.7 * k), -1))
        p = P(330 + 80 * math.sin(2.4 * k), -130 + 70 * math.cos(2.4 * k), -935) + o * 20
        if np.linalg.norm(p) < 1140:
            w.plate(p, o, T.round_about(o, k), (52, 30, 52), leaf_)
    w.part = "head"
    H = P(0, 610, -330)
    R = 330
    ball(H, R, U, 34, 15, plush, 1.08, 0.94, 0.98)
    w.part = "face"
    M = H + G * 262 - U * 70
    ball(M, 150, G, 20, 8, thread, 1.12, 0.86, 0.9)
    T.turned(w, M + G * 128 + U * 34, G, lambda t: (56 * math.cos(1.4 * t), 40 * math.sin(1.4 * t)), 11, 3, leaf_, thick=14)
    for k in range(9):                                          # a stitched mouth, hopeful
        a = math.pi * (0.16 + 0.68 * k / 8)
        w.plate(M + G * 142 + S * 74 * math.cos(a) + U * (6 - 52 * math.sin(a)), G, W.unit(-S * math.sin(a) - U * math.cos(a)), (15, 16, 25), leaf_)
    T.turned(w, H + P(-128, 62, 306), W.unit(P(-0.35, 0.1, 1)), lambda t: (44 * math.cos(1.4 * t), 34 * math.sin(1.4 * t)), 11, 3, leaf_, thick=14)
    e = W.unit(P(0.35, 0.1, 1))                                 # the other one is off a coat
    c = H + P(128, 62, 312)
    w.ring(c, e, 58, 24, 18, 13, leaf_)
    x, y = W.tangent_pair(e)
    for q in range(4):
        w.ring(c + (x * math.cos(math.tau * q / 4) + y * math.sin(math.tau * q / 4)) * 22, e, 9, 9, 16, 5, thread)
    w.part = "ears"
    ear = H + P(-262, 268, -10)
    ball(ear, 118, G, 18, 7, plush, 1.0, 1.0, 0.55)
    ball(ear + G * 40, 74, G, 13, 5, thread, 1.0, 1.0, 0.5)
    for k in range(9):                                          # and where one was
        a = math.tau * k / 9
        w.rod([H + P(236, 236, -10) + P(math.cos(a), -math.cos(a), 0) * 52 + P(0, 0, 50 * math.sin(a)) + P(0.7, 0.7, 0) * z for z in (0, 30, 60)], 12, 12, 28, thread)
    w.part = "arms"                                             # round what he was given
    for z in (-1, 1):
        L = [P(z * 480, 190, -450), P(z * 690, 30, -260), P(z * 730, -110, 40), P(z * 610, -190, 340), P(z * 370, -230, 560)]
        path = W.resample(L, 40)
        T.stem(w, path, lambda t: 128 - 22 * math.sin(math.pi * t) + 12 * t, 13, 56, plush, thick=8)
        ball(path[-1] + P(-z * 50, 0, 30), 128, W.unit(P(-z, 0, 0.5)), 15, 6, thread, 1.0, 0.95, 0.95)
    w.part = "legs"
    for z in (-1, 1):
        path = W.resample([P(z * 380, -560, -380), P(z * 480, -640, -60), P(z * 520, -650, 330), P(z * 540, -630, 620)], 44)
        T.stem(w, path, lambda t: 172 - 34 * t, 15, 58, plush, thick=8)
        c = path[-1] + G * 30
        T.turned(w, c, W.unit(P(z * 0.12, 0.10, 1)), lambda t: (196 * math.sin(math.pi * (0.10 + 0.52 * t)) ** 0.7, 90 * t - 40), 19, 3, plush, thick=13)
        for r, k_ in ((130, 20), (70, 11)):                     # the pads, one of them patched
            w.ring(c + G * 66, W.unit(P(z * 0.12, 0.10, 1)), r, 46, 16, k_, thread, face="axis")
        if z > 0:
            for q in range(-2, 3):
                w.plate(c + G * 88 + S * 34 * q + U * 20, G, U, (30, 13, 150), leaf_)
    w.part = "scarf"
    k_ = 34
    for k in range(k_):
        a = math.tau * k / k_
        p = P(278 * math.cos(a), 318 + 20 * math.sin(a), -400 + 250 * math.sin(a))
        if np.linalg.norm(p) > 440:
            w.plate(p, W.unit(P(math.cos(a), 0.2, math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (96, 26, 48), leaf_ if k % 4 < 2 else thread)
    for z in (0, 1):
        path = [P(-210 - 90 * z - 100 * t, 270 - 330 * t, -160 + 40 * z - 60 * t) + P(-1, 0, 0) * 130 * math.sin(2 * t) for t in np.linspace(0, 1, 9)]
        for k, p in enumerate(path):
            if np.linalg.norm(p) > 445:
                w.plate(p, W.unit(P(-0.7, 0.2, 0.6)), U, (88, 18, 46), leaf_ if k % 2 else thread)
    # the wood, keeping its distance: toadstools and a fairy ring of ferns, a robin
    w.part = "ground"
    floor(w, leaf_, 520, 0.6)
    w.part = "toadstools"
    for k in range(18):
        a = 0.35 + 2.45 * k / 17
        r = 860 + 40 * math.sin(3 * k)
        s, g = r * math.cos(a), r * math.sin(a)
        f = P(s, land(s, g), g)
        up = W.unit(U - P(s, 0, g) / 3000)
        h, q = 80 + 50 * abs(math.sin(2.1 * k)), 50 + 24 * abs(math.sin(2.1 * k))
        if np.linalg.norm(f + up * h) > 1130 or not clear(f + up * h, 230):
            continue
        w.rod([f + up * h * t for t in (0, 0.33, 0.66, 1)], q * 0.4, q * 0.4, h / 3, plush)
        T.turned(w, f + up * h, up, lambda t: (q * math.cos(t * 1.46), q * 0.75 * math.sin(t * 1.46)), 10, 4, lambda i, j: plush if (i * 3 + j * 5) % 11 == 0 else thread, thick=13)
    w.part = "ferns"
    for k in range(26):
        a_ = 2.4 * k + 0.4
        r = 780 + 60 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and (abs(s) > 720 or g < -600):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    w.part = "trees"
    for k, (a_, H_) in enumerate(((3.45, 1150), (4.05, 1250), (5.35, 1250), (5.95, 1150))):
        s, g = 990 * math.cos(a_), 990 * math.sin(a_)
        tree(w, P(s, land(s, g), g), H_, 48, thread, leaf_, k, low=0.42, n=20, L=200)
    for d in T.spread(14, 353, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)
    order.first(w, "stuffing")


SHOTS = {
    "whole": {"pos": P(150, 230, 1100).tolist(), "target": P(0, 80, -80).tolist(), "fov": 114},
    "face": {"pos": P(-560, 640, 700).tolist(), "target": P(0, 200, -120).tolist(), "fov": 108},
    "arms": {"pos": P(860, -200, 700).tolist(), "target": P(0, 0, -60).tolist(), "fov": 108},
    "above": {"pos": P(330, 960, 460).tolist(), "target": P(0, 100, -60).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Doingthehall", "membrane": "Woodside", "cytoplasm": ("Nurseryfloor", "layers"), "sky": "Skeps"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("LeafInsect", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
