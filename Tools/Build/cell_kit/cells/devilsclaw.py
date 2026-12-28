"""A devil's claw, a dry pod with two long hooked horns, lying in wait on the path with the core inside it.

It is not angry. It only wants to go somewhere.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "devilsclaw"
SEED = 2693
NAME = "Mind Your Ankles"
DESCRIPTION = "It starts as a sort of pickle. Then it dries, and the green comes off it in rags, and it splits from the point, and the two halves of the point go up and round like the horns of something that you would not want to meet at a gate. Then it lies down on the path with its arms up and waits for a foot. It was made with elephants in mind. There have been no elephants here for eleven thousand years and nobody has liked to tell it. Fly in between the horns, down through the split, round the core, and out at the back with the seeds."
ORIGIN = {
    "maker": "a dry track, a long memory, and elephants",
    "today": "a flora in a cell is made for the creatures that are in the cell now",
    "needs": "a flora made for a giant that used to live here, which still works on one if one ever comes by",
}
U = W.unit(np.array([-0.04, 0.99, 0.03]))
G = W.unit(np.array([0.72, 0.05, 0.69]) - U * (np.array([0.72, 0.05, 0.69]) @ U))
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


FR = W.unit(G * 0.80 + U * 0.60)                                # the way that it points before it divides
SD = S
TP = np.cross(FR, SD)
TP = TP if TP @ U > 0 else -TP


def claw(w, c, k, fr, sd, tp, bark, rag, inner, big=True):
    fl = 438 if big else 560
    ok = lambda p: fl < np.linalg.norm(p) < 1116
    part = w.part
    # each half of the pod is one long shape, a half shell at the back that runs out into a horn
    for e in (-1, 1):
        keys = [0, 0.12, 0.28, 0.42, 0.54, 0.68, 0.82, 1.0]
        X = [60, 120, 175, 210, 330, 640, 830, 640]             # out to its own side
        F_ = [-900, -560, -120, 260, 560, 640, 330, -160]       # forwards, and then back over
        H = [0, -20, -30, 0, 110, 330, 640, 900]                # and up
        ts = np.linspace(0, 1, 81)
        sm = lambda v: np.convolve(np.pad(np.interp(ts, keys, v), 6, mode="edge"), np.ones(13) / 13, "valid")
        x_, f_, h_ = sm(X), sm(F_), sm(H)
        at = lambda t: c + (sd * e * float(np.interp(t, ts, x_)) + fr * float(np.interp(t, ts, f_)) + tp * float(np.interp(t, ts, h_))) * k
        rad = lambda t: float(np.interp(t, [0, 0.10, 0.26, 0.42, 0.54, 0.72, 0.9, 1], [60, 360, 520, 400, 150, 92, 52, 16]))
        def frame(t):
            d = W.unit(at(min(1, t + 0.012)) - at(max(0, t - 0.012)))
            o = sd * e - d * (d @ (sd * e))
            o = W.unit(o + 1e-6 * tp)
            return d, o, np.cross(d, o)
        def shell(a, t, s=1.0):
            d, o, y = frame(t)
            return at(t) + (o * math.cos(a) + y * math.sin(a)) * rad(t) * s * k
        na, nt = (25, 40) if big else (8, 15)
        A = np.linspace(-math.pi, math.pi, na)
        TT = np.linspace(0, 1, nt)
        w.part = part + " horns"
        def skip(i, j, e=e):
            a, t = (A[i] + A[i + 1]) / 2, (TT[j] + TT[j + 1]) / 2
            p = shell(a, t)
            split = 125 if t < 0.50 else -1e9                    # the pod part is open along the middle
            return not ok(p) or not clear(p, 160) or (p - c) @ (sd * e) < split * k
        T.sheet(w, shell, A, TT, bark, thick=14 if big else 11, skip=skip)
        if big:
            w.part = part + " ridges"                           # and what is left of the green
            for a in (-0.9, 0.0, 0.9):
                pts = [shell(a, t) + (shell(a, t, 1.1) - shell(a, t)) / max(1e-6, np.linalg.norm(shell(a, t, 1.1) - shell(a, t))) * 25 for t in np.linspace(0.04, 0.94, 60)]
                pts = [p for p in W.resample(pts, 40) if ok(p) and clear(p, 180)]
                if len(pts) > 2:
                    w.rod(pts, 24, 14, 39, rag, taper=lambda t: 1 - 0.5 * t)
            w.part = part + " comb"                             # a crest of teeth along the back
            for i in range(26):
                t = 0.03 + 0.40 * i / 25
                p = shell(0.45, t)
                d, o, y = frame(t)
                n = W.unit(p - at(t))
                if ok(p + n * 110) and clear(p, 190):
                    w.rod([p + n * 22, p + n * 66, p + n * 108 + d * 30], 20, 13, 42, bark, taper=lambda t: 1 - 0.6 * t)
            w.part = part + " lining"
            sh2 = lambda a, t: shell(a, 0.05 + 0.42 * t, 0.88)
            A2 = np.linspace(-1.9, 1.9, 16)
            T.sheet(w, sh2, A2, np.linspace(0, 1, 17), inner, thick=11,
                    skip=lambda i, j: not ok(sh2((A2[i] + A2[i + 1]) / 2, (j + 0.5) / 16)) or (sh2((A2[i] + A2[i + 1]) / 2, (j + 0.5) / 16) - c) @ (sd * e) < 138)
    w.part = part


def build(w):
    leaf_, inner, bark = W.TEAMS
    w.part = "great"
    claw(w, U * 0, 1.0, FR, SD, TP, bark, leaf_, inner)
    w.part = "seeds"                                            # black, and rough, and in no hurry
    for q in range(30):
        t = (q + 0.5) / 30
        s = 210 * math.sin(2.7 * q)
        g = -430 + 1050 * t
        c = P(s, land(s, g) + 32, g)
        if clear(c, 240):
            ax = W.unit(P(math.cos(3 * q), 0.3, math.sin(3 * q)))
            T.turned(w, c - ax * 38, ax, lambda t: (24 * math.sin(math.pi * (0.08 + 0.84 * t)) + 3, 76 * t), 7, 4, inner, thick=11)
    w.part = "rags"
    for q in range(12):
        a = 2.39996 * q
        r = 380 + 300 * ((q * 0.618) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 26, g)
        d = W.unit(P(math.cos(2 * q), 0.1, math.sin(2 * q)))
        if clear(c, 240):
            T.leaf(w, c, d, U, 150, 46, leaf_, fold=0.4, thick=11)
    w.part = "others"
    for q, (s, g, k) in enumerate(((-640, 420, 0.17), (670, 400, 0.18), (-820, -190, 0.18), (820, -230, 0.17), (-240, 760, 0.12), (330, 740, 0.12), (-560, -620, 0.18), (520, -660, 0.17))):
        c = P(s, land(s, g) + 560 * k, g)
        if not clear(c, 300) or np.linalg.norm(c) > 990:
            continue
        a = 1.9 * q
        f2 = W.unit(P(math.cos(a), 0.45, math.sin(a)))
        s2 = W.unit(np.cross(U, f2))
        t2 = np.cross(f2, s2)
        claw(w, c, k, f2, s2, t2 if t2 @ U > 0 else -t2, bark, leaf_, inner, big=False)
    w.part = "prints"                                           # somebody very big, a long time ago
    for q in range(6):
        t = q / 5
        s, g = -700 + 520 * t + (70 if q % 2 else -70), 690 - 60 * t - 760 * t * t
        c = P(s, land(s, g) + 24, g)
        if not clear(c, 220) or np.linalg.norm(c) > 1090 or math.hypot(s, g) < 330:
            continue
        for m in range(14):
            a = math.tau * m / 14
            p = c + S * 86 * math.cos(a) + G * 86 * math.sin(a)
            w.plate(p, U, W.unit(-S * math.sin(a) + G * math.cos(a)), (18, 13, 36), inner)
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
    "whole": {"pos": P(200, 330, 1080).tolist(), "target": P(0, 110, 0).tolist(), "fov": 122},
    "side": {"pos": P(1110, 120, 120).tolist(), "target": P(0, 130, 0).tolist(), "fov": 120},
    "above": {"pos": P(-300, 1010, 360).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-480, -280, 980).tolist(), "target": P(0, 130, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Antlers", "membrane": "Brambles", "cytoplasm": ("Drought", "layers"), "sky": "Nearlygotone"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Gecko", "Mass"), ("Butterfly", "Space"), ("Beetle", "Time"))]
HIVES = []
