"""One Darwin's slipper flower, a small round person holding out a white tray, with the core in its belly.

Would anybody like one? Nobody has ever taken one.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "slipperwort"
SEED = 3089
NAME = "Would Anybody Like One"
DESCRIPTION = "At the very bottom of South America, on a cliff, in a gale, there is a row of little round people an inch high, in orange, holding out a tray. It is a white tray. It has been held out for some thousands of years. Would anybody like one, they say, and nobody can hear them for the wind. It is a sort of sandwich. A bird comes, the seedsnipe, every so often, and eats the tray, and knocks its forehead on the way out, and that is the whole of their social life and they talk about it for weeks. You could just take one. You need not eat it. Fly in over the tray, down into the belly, round the core, and up behind the eyes, and say thank you, it was lovely."
ORIGIN = {
    "maker": "a cliff, a gale, and one small bird with a sweet tooth",
    "today": "a flora gives nothing away until it is killed",
    "needs": "a flora that holds one part of itself out to be eaten, and grows it back, and marks whoever ate it",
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


def waiter(w, c, k, up, f_, coat, white, big=True):
    """A round belly with a wide mouth, a tray held out of it, and a small hooded head with two eyes."""
    s = np.cross(up, f_)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    at = lambda x, y, z=0: c + (s * x + up * y + f_ * z) * k
    part = w.part
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    na, nv = (48, 28) if big else (9, 6)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.03, 1, nv + 1)
    def f(a, v):                                                # the belly, wider than tall, longer in front at the bottom
        t = math.pi * 0.93 * v
        r = 690 * math.sin(t) ** 0.72
        return at(math.sin(a) * r * 1.10, -60 - 610 * math.cos(t), math.cos(a) * r * 0.94 + 60 * math.sin(t))
    def mouth(p):
        q = (p - c) / k
        x, y = q @ s, q @ up
        return q @ f_ > 0 and (x / 520) ** 2 + ((y - 90) / (265 if y > 90 else 250)) ** 2 < 1
    w.part = part + " belly"
    T.sheet(w, f, A, V, (lambda i, j: white if (i * 5 + j * 13) % 31 == 0 else coat) if big else coat, thick=15 if big else 11,
            skip=lambda i, j: mouth(f(mid(A, i), mid(V, j))) or (big and math.cos(mid(A, i)) < -0.2 and 0.24 < mid(V, j) < 0.80 and i % 6 > 1) or not ok(f(mid(A, i), mid(V, j))))
    w.part = part + " tray"                                     # held out
    if big:
        def g(u, v):
            return at(560 * u * (1 - 0.10 * v * v), -150 + 40 * u * u - 190 * v, 520 * math.sqrt(max(0.0, 1 - 0.55 * u * u)) + 210 * v)
        us, vs = np.linspace(-1, 1, 25), np.linspace(0, 1, 6)
        T.sheet(w, g, us, vs, white, thick=20, skip=lambda i, j: not ok(g(mid(us, i), mid(vs, j))))
        w.part = part + " sandwiches"
        for i in range(9):
            u = -0.8 + 1.6 * i / 8
            p = g(u, 0.55) + up * 44
            if ok(p):
                w.plate(p, up, W.unit(s + 0.5 * f_ * (-1) ** i), (58, 40, 58), coat)
    else:
        w.plate(at(0, -130, 860), up, s, (260 * k, 12, 1000 * k), white)
    w.part = part + " hood"                                     # the head, up at the back, looking over
    hc = at(0, 540, 170)
    hx = W.unit(up * 0.86 + f_ * 0.20)
    T.turned(w, hc, hx, lambda v: (300 * k * math.sin(math.pi * (0.16 + 0.80 * v)) ** 0.6, 440 * k * v), 20 if big else 6, 12 if big else 3, coat, thick=13 if big else 11)
    w.part = part + " eyes"
    for z in (-1, 1):
        if big:
            e = hc + hx * 130 + f_ * 322 + s * z * 128
            for q, (r, col, d) in enumerate(((66, white, 0), (2, coat, 0))):
                for i in range(8 if r > 9 else 1):
                    a = math.tau * i / 8
                    o = s * math.cos(a) + up * math.sin(a)
                    if ok(e + o * r):
                        w.plate(e + o * r, f_, o, (44, 15, 44), col)
        else:
            w.plate(hc + (hx * 215 + f_ * 330 + s * z * 130) * k, f_, up, (100 * k, 12, 130 * k), white)
    w.part = part + " cuffs"                                    # two sepals, for elbows
    for z in (-1, 1):
        a_ = at(640 * z, 230, 0)
        if big:
            if ok(a_):
                T.leaf(w, a_, W.unit(s * z * 0.75 + up * 0.75 + f_ * 0.1), f_, 330, 150, white, fold=0.15, thick=13)
        else:
            T.leaf(w, a_, W.unit(s * z + up * 0.6), f_, 420 * k, 240 * k, white, fold=0.1, thick=11)
    w.part = part


def build(w):
    leaf_, white, coat = W.TEAMS
    up = W.unit(U * 0.99 + S * 0.08 + G * 0.05)
    f_ = W.unit(G - up * (G @ up))
    w.part = "great"
    waiter(w, U * 0, 1.0, up, f_, coat, white)
    w.part = "stalk"
    pts = [p for p in W.resample([-up * 690 - f_ * 60, -up * 900 - f_ * 140, P(-60, land(-60, -330), -330)], 32) if 520 < np.linalg.norm(p) < 1116]
    if len(pts) > 2:
        T.stem(w, pts, lambda t: 44 + 10 * t, 9, 31, leaf_, thick=13)
    w.part = "the others"                                       # a row of them, and all of them have a tray
    for q, (s, u, g, k) in enumerate(((-640, 330, 540, 0.17), (660, 300, 520, 0.17), (-880, 60, 60, 0.21), (890, 40, -20, 0.21), (-720, 60, -580, 0.23), (720, 80, -580, 0.23), (-250, 340, -860, 0.22), (290, 320, -850, 0.22), (-700, -400, 470, 0.15), (720, -390, 450, 0.15), (-330, 820, -230, 0.20), (380, 810, -260, 0.20))):
        c = P(s, u, g)
        if not clear(c, 320) or not 690 < np.linalg.norm(c) < 960:
            continue
        u2 = W.unit(U + 0.10 * S * math.sin(1.7 * q))
        f2 = W.unit(G * 1.0 - 0.30 * P(s, 0, g) / 900)
        f2 = W.unit(f2 - u2 * (f2 @ u2))
        waiter(w, c, k, u2, f2, coat, white, big=False)
        foot = P(s * 0.97, max(land(s * 0.97, g * 0.97), u - 640), g * 0.97)
        run = [p for p in W.resample([c - u2 * 700 * k, (c + foot) / 2 + S * 18, foot], 60) if 540 < np.linalg.norm(p) < 1110]
        if len(run) > 2:
            w.rod(run, 14, 13, 58, leaf_)
    w.part = "rosettes"                                         # flat to the cliff, out of the wind
    for i in range(16):
        a = i * W.GOLDEN + 0.4
        r = 600 + 380 * ((i * 0.7549) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 24, g)
        if np.linalg.norm(p) > 1090 or not clear(p, 350):
            continue
        for j in range(6):
            o = T.round_about(U, math.tau * j / 6 + i)
            T.leaf(w, p + o * 26, W.unit(o + U * 0.30), U, 130, 52, leaf_, fold=0.15, thick=11)

    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, white, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-70, 170, 1110).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(870, 170, 720).tolist(), "target": P(0, 50, 0).tolist(), "fov": 120},
    "above": {"pos": P(-430, 840, 640).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(-400, -330, 1000).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Smallbucket", "membrane": "Blossom", "cytoplasm": ("Hoverby", "streams"), "sky": "Tissue"}
FLORA = [
    {"species": "StarMoss", "element": "Charge", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Charge"), ("Ant", "Mass"), ("Butterfly", "Charge"), ("Wisp", "Time"), ("Beetle", "Space"), ("Ant", "Space"))]
HIVES = []
