"""A chilli split along its side, seeds in rows on their white ribs, with the core for the hot part.

The milk is over there. It is further than it looks.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "chillipod"
SEED = 2617
NAME = "It Said Mild"
DESCRIPTION = "It is very smooth and very red and somebody has slit it down the side to have a look at it. That was all right. Then they rubbed their eye. A bird can eat these all day long and not notice a thing, and that is the arrangement, because a bird will drop the seeds a long way off, and a mouse only chews them. You are being mistaken for a mouse. There is a glass of milk standing over there under the trees, and it is further than it looks. Fly in at the slit, along the rows of seeds, round the core, and leave quickly by the thin end."
ORIGIN = {
    "maker": "a hot windowsill, and a parrot that did not mind",
    "today": "a flora in a cell does the same to whatever eats it",
    "needs": "a flora that one creature eats without harm, and that sends every other away at top speed looking for water",
}
U = W.unit(np.array([0.02, 0.99, 0.06]))
G = W.unit(np.array([-0.71, -0.05, 0.7]) - U * (np.array([-0.71, -0.05, 0.7]) @ U))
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


TS = np.linspace(0, 1, 61)


def curve(keys, vals):
    v = np.interp(TS, keys, vals)
    return np.convolve(np.pad(v, 6, mode="edge"), np.ones(13) / 13, "valid")


CX = curve([0, 0.2, 0.42, 0.62, 0.8, 1], [900, 580, 120, -390, -790, -985])
CY = curve([0, 0.2, 0.42, 0.62, 0.8, 1], [330, 110, -10, -60, 40, 420])
CR = curve([0, 0.05, 0.2, 0.42, 0.62, 0.8, 0.93, 1], [150, 330, 560, 625, 420, 210, 90, 16])


def pod(w, place, x, y, z, k, skin, lining, seed, leaf_, split=True, na=44, nt=44):
    """A long bent pod in the plane of x and y, open towards z."""
    v = lambda a, t: float(np.interp(t, TS, a))
    mid = lambda t: place + (x * v(CX, t) + y * v(CY, t)) * k
    def frame(t):
        d = W.unit(mid(min(1, t + 0.01)) - mid(max(0, t - 0.01)))
        n = W.unit(np.cross(z, d))
        return d, n
    ok = lambda p: 430 < np.linalg.norm(p) < 1118
    def f(a, t, s=1.0):                                         # a = 0 faces the slit
        d, n = frame(t)
        r = v(CR, t) * (1 + 0.035 * math.cos(3 * a + 0.5)) * s
        return mid(t) + (z * math.cos(a) * 0.96 + n * math.sin(a)) * r * k
    gape = lambda t: 0.80 * math.sin(math.pi * min(1, max(0, (t - 0.13) / 0.52))) ** 0.6 if split else -1
    A = np.linspace(-math.pi, math.pi, na + 1)
    Tt = np.linspace(0, 1, nt)
    part = w.part
    w.part = part + " skin"
    T.sheet(w, f, A, Tt, skin, thick=12 if split else 11, skip=lambda i, j: abs((A[i] + A[i + 1]) / 2) < gape((Tt[j] + Tt[j + 1]) / 2)
            or not ok(f((A[i] + A[i + 1]) / 2, (Tt[j] + Tt[j + 1]) / 2)) or not clear(f(A[i], Tt[j]), 150))
    if split:
        w.part = part + " lining"
        g = lambda a, t: f(a, 0.05 + 0.80 * t, 0.905)
        T.sheet(w, g, A, np.linspace(0, 1, nt - 9), lining, thick=11, skip=lambda i, j: abs((A[i] + A[i + 1]) / 2) < gape(0.05 + 0.80 * (j + 0.5) / (nt - 10)) - 0.02
                or not ok(g((A[i] + A[i + 1]) / 2, (j + 0.5) / (nt - 10))))
        w.part = part + " ribs"
        for a in (-2.05, math.pi, 2.05):
            pts = [f(a, t, 0.82) for t in np.linspace(0.09, 0.80, 50)]
            w.rod([p for p in W.resample(pts, 40) if ok(p)], 40, 26, 39, leaf_)
            w.part = part + " seeds"
            for i in range(21):
                t = 0.12 + 0.62 * i / 20
                for e in (-1, 1):
                    p = f(a + e * 0.20 * (0.62 / max(0.35, v(CR, t) / 625)) * 0.62, t, 0.80)
                    if np.linalg.norm(p) < 470 or not ok(p):
                        continue
                    d, n = frame(t)
                    q = W.unit(mid(t) - p)
                    w.plate(p, W.unit(q + 0.5 * e * d), d, (58, 14, 50), seed)
            w.part = part + " ribs"
    w.part = part + " cap"                                      # green, and like a hat that is too small
    d, n = frame(0.0)
    h = mid(0.0) - d * 6 * k
    T.turned(w, h + d * 70 * k, -d, lambda t: (np.interp(t, [0, 0.35, 0.6, 1], [385, 330, 170, 78]) * k, 150 * k * t), 20 if split else 8, 6, leaf_, thick=12)
    pts = [h - d * 84 * k, h - d * 170 * k + y * 40 * k, h - d * 230 * k + y * 170 * k]
    pts = [p for p in W.resample(pts, 28) if ok(p)]
    if len(pts) > 1:
        w.rod(pts, max(14, 74 * k), max(13, 66 * k), 27, leaf_)
    w.part = part


def build(w):
    leaf_, lining, red = W.TEAMS
    w.part = "pod"
    zz = W.unit(G * 0.95 + U * 0.30)
    yy = W.unit(U - zz * (U @ zz))
    pod(w, U * 0, S, yy, zz, 1.0, red, lining, red, leaf_)
    w.part = "bush"                                             # more of them, hanging on, quite harmless to look at
    for q, (s, u, g, k, tw) in enumerate(((-650, 420, -520, 0.17, 0.4), (-300, 620, -620, 0.16, 1.3), (180, 660, -590, 0.17, 2.0), (600, 460, -560, 0.16, 2.8), (-820, 140, -330, 0.15, 0.1), (820, 60, -420, 0.15, 3.0))):
        c = P(s, u, g)
        if not 720 < np.linalg.norm(c) < 960:
            c = c * (900 / np.linalg.norm(c))
        x = W.unit(-U + 0.30 * (S * math.cos(tw) + G * math.sin(tw)))
        x = -x                                                  # they hang by the stalk
        zq = W.unit(np.cross(x, S * math.sin(tw) - G * math.cos(tw)))
        pod(w, c, x, np.cross(zq, x), zq, k, red, lining, red, leaf_, split=False, na=10, nt=13)
        e = c + x * 190 * k / 0.17
        o = W.unit(S * math.cos(5 * q) + G * math.sin(5 * q) + 0.5 * U)
        for m in range(2):
            T.leaf(w, e + o * 20, W.unit(o + (m - 0.5) * 1.6 * np.cross(U, o)), U, 190, 84, leaf_, fold=0.18, thick=11)
    w.part = "milk"
    s, g = -560, 470
    b = P(s, land(s, g) + 26, g)
    ux = U
    T.turned(w, b, ux, lambda t: ((84 + 34 * t), 270 * t), 16, 8, lining, thick=11)
    T.turned(w, b + ux * 196, ux, lambda t: (100 * (1 - t) + 6, 6 * t), 12, 5, lining, thick=11)
    w.part = "seeds on the ground"
    for q in range(46):
        a = 2.39996 * q
        r = 260 + 480 * math.sqrt((q + 0.5) / 46)
        s, g = r * math.cos(a) * 0.9, r * math.sin(a)
        c = P(s, land(s, g) + 26, g)
        if clear(c, 240) and np.linalg.norm(c) < 1090:
            w.plate(c, W.unit(U + 0.5 * S * math.sin(q)), W.unit(P(math.cos(q), 0, math.sin(q))), (46, 12, 40), red)
    w.part = "heat"                                             # what comes off it
    for q in range(11):
        x0 = 520 - 104 * q
        t = (720 - x0) / 1500
        b = S * x0 + yy * (float(np.interp(t, TS, CY)) + float(np.interp(t, TS, CR)) + 60)
        pts = [b + U * h + S * 26 * math.sin(h / 40 + q) for h in np.linspace(0, 150 + 60 * math.sin(2 * q), 12)]
        pts = [p for p in W.resample(pts, 30) if 560 < np.linalg.norm(p) < 1108]
        if len(pts) > 2:
            w.rod(pts, 17, 13, 29, lining, taper=lambda t: 1 - 0.6 * t)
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
    "whole": {"pos": P(120, 300, 1100).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "above": {"pos": P(-420, 860, 640).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(460, -300, 990).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "end": {"pos": P(-950, 90, 620).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Kusudama", "membrane": "Flames", "cytoplasm": ("Spice", "layers"), "sky": "Comingdown"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
