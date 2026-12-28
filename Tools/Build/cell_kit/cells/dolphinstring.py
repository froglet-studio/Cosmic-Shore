"""A hanging pot of string-of-dolphins, fifteen green strings with a leaf at every inch, and every leaf is a dolphin, going round the core.

Not one of them has ever moved.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "dolphinstring"
SEED = 3371
NAME = "They Are Not Going Anywhere"
DESCRIPTION = "It is a house plant. It hangs in a pot in the bathroom window. And it has long strings that come over the edge, and they have leaves on them, and every leaf is a dolphin. It has a nose, and it has a fin on its back, and it is jumping. There are about a hundred of them. And they are all jumping at once, all in the same direction, and they have been in the middle of it for two years. It is extraordinarily silly. A grown man cannot look at it without making the noise. And the plant does not know. That is what gets you. It has never seen the sea. It was trying to have a leaf with a little window on top, to let the light in, somewhere very dry. It has no idea what it has done. Fly round with them, over the fins, under the strings, round the light, and jump when they do. Do not overwater it."
ORIGIN = {
    "maker": "a dry hillside, two sorts of groundsel, and a bathroom window",
    "today": "a flora's leaf is a leaf",
    "needs": "a flora whose every leaf is caught in the middle of a jump, and all of them the same way round",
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
    def dolphin(c, d, up, L):
        # one leaf: c its middle, d the way it is going, up its back
        sd = np.cross(d, up)
        at = lambda t: c + d * L * (t - 0.5) + up * L * 0.42 * (math.sin(math.pi * t) - 0.6)
        fat = lambda t: L * 0.15 * math.sin(math.pi * (0.06 + 0.76 * t ** 1.35)) ** 0.75
        run = [p for p in (at(t) for t in np.linspace(0, 1, 15)) if ok(p)]
        if len(run) < 15:
            return
        T.stem(w, run, fat, 8, L / 13, subject, thick=11)
        was, w.part = w.part, "great fins"
        tip = at(1.0); e = W.unit(at(1.0) - at(0.88) - up * L * 0.03)
        for k in range(2):                                      # its nose, long and pleased with itself
            c_ = tip + e * L * (0.075 + 0.115 * k) - up * L * 0.02
            if ok(c_):
                w.plate(c_, np.cross(sd, e), e, (L * (0.10 - 0.03 * k), L * 0.065, L * 0.105), second)
        for k in range(3):                                      # its fin, on edge, leaning back
            c_ = at(0.52 - 0.055 * k) + up * L * (0.215 + 0.068 * k)
            if ok(c_):
                w.plate(c_, sd, d, (L * 0.060, L * 0.045, L * (0.21 - 0.055 * k)), second)
        b = at(0.0); e = W.unit(at(0.0) - at(0.1))
        for z in (-1, 1):                                       # its tail, flat, as a dolphin's is, and a flipper under each side
            h = W.unit(e * 0.8 + sd * z)
            if ok(b + h * L * 0.16):
                w.plate(b + e * L * 0.05 + h * L * 0.15, np.cross(sd, e), h, (L * 0.075, L * 0.035, L * 0.22), second)
            h = W.unit(sd * z - up * 0.7 - d * 0.6); c_ = at(0.70) + sd * z * L * 0.15 - up * L * 0.06
            if ok(c_ + h * L * 0.1):
                w.plate(c_ + h * L * 0.11, W.unit(np.cross(h, np.cross(d, h) + 0.01 * d)), h, (L * 0.060, L * 0.030, L * 0.17), second)
        w.part = was
    n = 15
    for q in range(n):
        a = math.pi / 2 + math.tau * (q + 0.5) / n
        d_ = abs((a - math.pi / 2 + math.pi) % math.tau - math.pi)
        o = P(math.cos(a), 0, math.sin(a)); go = np.cross(U, o)
        lo = -790 if d_ > 0.7 else 330                          # the front strings are short, somebody has trimmed them
        R_ = 720 + 60 * math.sin(2.4 * q)
        run = [o * (330 + (R_ - 330) * math.sin(math.pi / 2 * min(1, 2.2 * t))) + U * (740 + 70 * math.sin(math.pi * min(1, 3 * t)) - 1560 * t ** 1.25) for t in np.linspace(0, 1, 60)]
        run = [p for p in W.resample(run, 40) if p @ U > lo and ok(p)]
        if len(run) < 4:
            continue
        w.part = "strings"
        w.rod(run, 20, 20, 38, leaf_)
        w.part = "great pod"
        for k in range(5 + 5 * (q % 3), len(run) - 1, 15):
            back = W.unit(U * 0.95 + o * 0.35)
            dolphin(run[k] + o * 74, W.unit(go - back * (go @ back)), back, 470 + 40 * math.sin(1.9 * k + q))
    for s, v_, g_, z, L in ((-60, -400, 690, 1, 600), (440, -560, 470, 1, 440), (-520, -590, 420, 1, 430)):
        dolphin(P(s, v_, g_), W.unit(P(z, 0.05, -0.12)), W.unit(U + 0.15 * G), L)                             # three that dropped off, and did not stop
    w.part = "great pot"
    T.turned(w, P(0, 560, 0), U, lambda v: (250 + 110 * v, 280 * v), 24, 5, second, thick=15)
    w.part = "great rim"
    w.rod([P(395 * math.cos(a), 862, 395 * math.sin(a)) for a in np.linspace(0, math.tau, 80)], 44, 30, 40, leaf_, normal=U)
    w.part = "chains"
    for q in range(3):
        o = P(math.cos(2.094 * q + 0.52), 0, math.sin(2.094 * q + 0.52))
        run = [o * 380 * (1 - t) ** 0.9 + U * (890 + 200 * t) for t in np.linspace(0, 1, 10)]
        w.rod([p for p in W.resample(run, 34) if np.linalg.norm(p) < 1100], 18, 18, 28, leaf_)
    w.part = "tiles"                                            # it is a bathroom
    for i in range(-7, 8):
        for j in range(-7, 8):
            s, g_ = 128 * i, 128 * j
            p = P(s, land(s, g_) + 34, g_)
            if ok(p) and clear(p, 200) and math.hypot(s, g_) < 840:
                w.plate(p, U, G, (112, 14, 112), leaf_)
    w.part = "duck"                                             # the only one here that has seen water
    c = P(430, land(430, 520) + 190, 520)
    T.turned(w, c - U * 105, U, lambda v: (118 * math.sin(math.pi * (0.12 + 0.76 * v)) ** 0.7, 170 * v), 11, 5, subject, thick=12)
    hd = c + U * 128 - S * 46
    T.turned(w, hd - U * 60, U, lambda v: (62 * math.sin(math.pi * (0.14 + 0.72 * v)) ** 0.7, 118 * v), 9, 4, subject, thick=12)
    w.plate(hd - S * 98, U, S, (54, 18, 44), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great pot", "great rim", "duck", "great fins")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 60, 1108).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(870, 120, 680).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -460, 950).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Kickfromthehip", "membrane": "Shipanddolphins", "cytoplasm": ("Butterfly", "beads"), "sky": "Pencil"}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Maidenhair", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silverfish", "Time"), ("Gecko", "Charge"), ("Butterfly", "Mass"), ("Midge", "Space"), ("Silkmoth", "Mass"), ("Wisp", "Charge"))]
HIVES = []
