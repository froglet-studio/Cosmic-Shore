"""One flower of Dutchman's breeches, a pair of baggy trousers upside down on a line, with the core in the seat of them.

He has not been back for them.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "breeches"
SEED = 3167
NAME = "He Has Not Been Back for Them"
DESCRIPTION = "It is April, in the woods, in Ohio, and somebody has hung out eleven pairs of trousers. They are white. They are very baggy, and they are tied at the ankle, no, at the waist, no, they are upside down, with the legs in the air, all along the line in order of size. There was a Dutchman. That is all that anyone can tell you. He came through here, and he did his washing, and he put it up to dry on a stalk, and he went off down the hill to see about something. A bumblebee has been round to look at them. She does not think that they would fit. Fly up the left leg, round the core, and down the right one, and then try walking about as if nothing had happened."
ORIGIN = {
    "maker": "an April wood, before the leaves, and a man in a hurry",
    "today": "a flora keeps its flowers wherever they happen to open",
    "needs": "a flora that hangs its flowers in a row along one bent stalk, the biggest first, and lets the wind fill them",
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


def pair(w, c, k, up, side, cloth, cuff, big=True):
    """Two fat legs in the air, joined at the seat, and a frill and a belt where the waist hangs down."""
    f_ = np.cross(side, up)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    at = lambda x, y, z=0: c + (side * x + up * y + f_ * z) * k
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    part = w.part
    w.part = part + " seat"
    na, nv = (52, 14) if big else (9, 3)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    def f(a, v):                                                # from the belt up to where the legs begin
        rx = 210 + 480 * math.sin(math.pi / 2 * v) ** 0.9
        rz = 190 + 400 * math.sin(math.pi / 2 * v) ** 0.9
        q = 1 + 0.045 * math.cos(9 * a) * (1 - 0.6 * v)
        return at(rx * q * math.cos(a), -720 + 700 * v, rz * q * math.sin(a))
    fly_ = lambda a, v: big and abs(a - math.pi / 2) < 0.62 and v > 0.45
    T.sheet(w, f, A, V, (lambda i, j: cuff if i % 13 == 0 else cloth) if big else cloth, thick=15 if big else 11, skip=lambda i, j: fly_(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))))
    for z in (-1, 1):
        w.part = part + " legs"
        nl = 15 if big else 3
        VL = np.linspace(0, 1, nl + 1)
        def g(a, v, z=z):                                       # each leaning out, blown full, and gathered at the foot
            cx = z * (330 + 330 * v ** 1.2)
            r = 330 + 90 * math.sin(math.pi * min(1, 1.15 * v)) - 250 * max(0, v - 0.45) / 0.55
            r *= 1 + 0.04 * math.cos(8 * a)
            # the two legs share the seat, so near the bottom each is only its own half
            return at(cx + r * math.cos(a) * (1.05 if v < 0.5 else 1.0), -10 + 830 * v - 0.22 * z * r * math.cos(a) * v, r * math.sin(a) * (1.62 - 0.62 * min(1, 2.2 * v)))
        AL = np.linspace(0, math.tau, (36 if big else 7) + 1)
        inner = lambda a, v, z=z: v < 0.40 and math.cos(a) * z < -0.25
        T.sheet(w, g, AL, VL, (lambda i, j: cuff if i % 12 == 0 else cloth) if big else cloth, thick=15 if big else 11,
                skip=lambda i, j, g=g, inner=inner: inner(mid(AL, i), mid(VL, j)) or (big and abs(mid(AL, i) - math.pi / 2) < 0.75 and mid(VL, j) < 0.42) or not ok(g(mid(AL, i), mid(VL, j))))
        if big:
            w.part = part + " ankles"                           # the ends flare again, and are yellow
            for i in range(14):
                a = math.tau * i / 14
                p = g(a, 1.0)
                o = W.unit(side * (math.cos(a) + 0.3 * z) + f_ * math.sin(a) + up * 0.8)
                L = min(110, 1095 - np.linalg.norm(p))
                if ok(p) and L > 40 and np.linalg.norm(p + o * (L + 20)) < 1100:
                    w.plate(p + o * (L / 2 + 16), W.unit(up - o * (up @ o)), o, (44, 13, L), cuff)
    w.part = part + " belt"
    if big:
        for y_, r in ((-752, 1.06), (-800, 1.0)):
            run = [at(214 * r * math.cos(a), y_, 194 * r * math.sin(a)) for a in np.linspace(0, math.tau, 40)]
            w.rod(W.resample(run, 34), 14, 40, 32, cuff)
        w.part = part + " frill"
        for z in (-1, 1):
            for m in (-0.5, 0.5):
                T.leaf(w, at(70 * z, -830, 90 * m), W.unit(side * z * 0.9 - up * 0.8 + f_ * m), f_, 220, 80, cuff, fold=0.15, thick=13)
    else:
        w.plate(at(0, -800), up, side, (330 * k, 110 * k, 330 * k), cuff)
    w.part = part


def build(w):
    leaf_, cuff, cloth = W.TEAMS
    side = W.unit(S * 0.98 + G * 0.12)
    up = W.unit(U + 0.05 * S); up = W.unit(up - side * (up @ side))
    w.part = "great"
    pair(w, U * 0, 1.0, up, side, cloth, cuff)
    w.part = "line"                                             # the stalk, bent over with it all
    arch = lambda t: P(-960 + 1920 * t, 330 + 620 * math.sin(math.pi * t) - 60 * t, -520 - 60 * math.sin(math.pi * t))
    run = [p for p in W.resample([arch(t) for t in np.linspace(0, 1, 60)], 33) if np.linalg.norm(p) < 1105 and clear(p, 230)]
    T.stem(w, run, lambda t: 26 - 8 * t, 7, 32, leaf_, thick=12)
    w.part = "washing"                                          # in order of size
    for q, t in enumerate((0.10, 0.23, 0.36, 0.50, 0.63, 0.75, 0.86)):
        k = 0.235 - 0.017 * q
        b = arch(t)
        c = b - U * (1000 * k + 60)
        if not clear(c, 300) or not 610 < np.linalg.norm(c) < 990:
            continue
        w.rod([b - U * 28, c + U * 930 * k], 12, 11, 40, leaf_)
        sd = W.unit(S + 0.5 * G * math.sin(1.9 * q))
        pair(w, c, k, U, sd, cloth, cuff, big=False)
    for q, (s, u, g, k) in enumerate(((-800, 90, 420, 0.18), (820, 60, 400, 0.18), (-850, -190, -180, 0.19), (860, -190, -200, 0.19), (-560, -400, 640, 0.13), (580, -410, 620, 0.13))):
        c = P(s, u, g)
        if not clear(c, 320) or not 660 < np.linalg.norm(c) < 960:
            continue
        pair(w, c, k, W.unit(U + 0.1 * S * math.sin(q)), W.unit(S + 0.4 * G * math.sin(1.3 + q)), cloth, cuff, big=False)
        w.part = "washing"
        foot = P(s * 0.98, max(land(s * 0.98, g * 0.98), u - 560), g * 0.98)
        run = [p for p in W.resample([c - U * 900 * k, foot], 56) if 540 < np.linalg.norm(p) < 1110]
        if len(run) > 2:
            w.rod(run, 13, 12, 54, leaf_)
    w.part = "leaves"                                           # like parsley, on the floor
    for i in range(16):
        a = i * W.GOLDEN + 0.3
        r = 620 + 370 * ((i * 0.7549) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 24, g)
        if np.linalg.norm(p) < 1080 and clear(p, 340):
            for j in range(5):
                o = T.round_about(U, math.tau * j / 5 + i)
                T.leaf(w, p + o * 24, W.unit(o + U * 0.6), U, 150, 42, leaf_, fold=0.2, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, cuff, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(50, 40, 1116).tolist(), "target": P(0, 30, 0).tolist(), "fov": 122},
    "side": {"pos": P(820, 160, 760).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 850, 610).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "low": {"pos": P(-360, -460, 960).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Boots", "membrane": "Ripples", "cytoplasm": ("Dryingday", "even"), "sky": "Allfrill"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Ant", "Charge"), ("Wisp", "Mass"), ("Beetle", "Time"), ("Butterfly", "Mass"), ("Wisp", "Time"))]
HIVES = []
