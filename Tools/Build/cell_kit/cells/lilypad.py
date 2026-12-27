"""One leaf of a giant water lily in a drowned wood, with the core sat on it like a child in a photograph.

It is two metres across. It would hold you up, if you kept still.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "lilypad"
SEED = 2357
NAME = "Keep Very Still"
DESCRIPTION = "Somebody always puts the baby on it. There is a photograph, there is one in every botanical garden, and the baby is never pleased. It holds, too. It is a leaf as thin as a leaf, and underneath are ribs like the roof of a railway station, and that is no accident, because somebody looked at this and went home and drew the roof. Fly in over the rim, round the core, then down through the notch where the rain runs out, and look up. That is the best part. Mind the spikes. They are for the fish."
ORIGIN = {
    "maker": "a slow brown river that comes up into the trees once a year",
    "today": "the core of a cell floats, and nothing holds it",
    "needs": "a flora flat enough and stiff enough to hold up the core, which sinks a little when a pilot lands",
}
U = W.unit(np.array([-0.03, 0.99, -0.05]))
G = W.unit(np.array([-0.71, -0.02, -0.7]) - U * (np.array([-0.71, -0.02, -0.7]) @ U))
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



def pad(w, c, k, R, rim, top, rib, spike=None, na=66, nr=13, notch=1.2, ribs=True, thick=12):
    """A Victoria leaf at c: radius R, a turned-up rim, and the ribs beneath it."""
    o_ = lambda a: S * math.cos(a) + G * math.sin(a)
    gap = lambda a: abs((a - notch + math.pi) % math.tau - math.pi)
    part = w.part
    A = [math.tau * i / na for i in range(na + 1)]
    w.part = part + " leaf"
    T.sheet(w, lambda a, t: c + o_(a) * R * t + U * (12 * math.sin(9 * t + 2 * a) * t), A, np.linspace(0.06, 0.97, nr), top, thick=thick,
            skip=lambda i, j: gap(math.tau * (i + 0.5) / na) < 0.05 + 0.06 * (j > nr - 4) and j > 1)
    w.part = part + " rim"
    T.sheet(w, lambda a, t: c + o_(a) * (R * 0.98 + 26 * math.sin(math.pi * t) * k) + U * rim * t, A, np.linspace(0.04, 1, 4), lambda i, j: rib if j == 2 else top, thick=thick,
            skip=lambda i, j: gap(math.tau * (i + 0.5) / na) < 0.13)
    if ribs:
        w.part = part + " ribs"
        for q in range(12):                                     # they fork, and fork again
            a = math.tau * (q + 0.5) / 12 + 0.02
            stand = lambda t: 118 * (1 - t) ** 0.7 + 26
            def arm(a0, a1, t0, t1):
                m = max(3, int(R * (t1 - t0) / 62))
                f = lambda v, t: c + o_(a0 + (a1 - a0) * t) * R * (t0 + (t1 - t0) * t) - U * (22 + stand(t0 + (t1 - t0) * t) * v)
                T.sheet(w, f, [0, 1], np.linspace(0, 1, m), rib, thick=13)
            arm(a, a, 0.10, 0.44)
            for m in (-1, 1):
                arm(a, a + m * 0.13, 0.46, 0.72)
                for n in (-1, 1):
                    arm(a + m * 0.13, a + m * 0.13 + n * 0.062, 0.74, 0.95)
        for t in (0.30, 0.46, 0.60, 0.73, 0.85):                # and tied across, as in the station
            n = int(math.tau * R * t / 58)
            f = lambda v, a, t=t: c + o_(a) * R * t - U * (24 + 40 * v)
            T.sheet(w, f, [0, 1], [math.tau * i / n for i in range(n + 1)], rib, thick=11)
        if spike is not None:
            w.part = part + " spikes"
            for q in range(70):
                a = W.GOLDEN * q
                t = 0.20 + 0.76 * math.sqrt((q + 0.5) / 70)
                p = c + o_(a) * R * t - U * (150 - 90 * t)
                if np.linalg.norm(p - U * 80) < 1112:
                    w.rod([p, p - U * 40, p - U * 82], 17, 16, 34, spike, taper=lambda s: 1.3 - s)
    w.part = part


def build(w):
    leaf_, bloom_, rib = W.TEAMS
    w.part = "pad"
    pad(w, -U * 455, 1.0, 880, 150, leaf_, rib, spike=bloom_, thick=9)
    w.part = "rope"
    pts = [p for p in W.resample([-U * 610, P(30, -760, -60), P(-20, -900, -130), P(30, -1080, -160)], 40) if np.linalg.norm(p) < 1115]
    T.stem(w, pts, lambda t: 60, 9, 40, rib, thick=13)
    w.part = "flower"                                           # white on the first night, and by the second it has blushed
    for q, (s, u, g, k) in enumerate(((-560, -290, 300, 1.25), (520, -290, -360, 1.1), (-330, -300, -560, 0.9))):
        c = P(s, u, g)
        for h in range(4):
            n = 11 - 2 * h
            for m in range(n):
                a = math.tau * (m + 0.5 * h) / n
                d = S * math.cos(a) + G * math.sin(a)
                el = 0.18 + 0.36 * h
                e = W.unit(d * math.cos(el) + U * math.sin(el))
                L = (215 - 24 * h) * k
                nn = W.unit(U * math.cos(el) - d * math.sin(el))
                f = lambda v, t: c + d * 30 * k + e * L * t + np.cross(U, d) * v * 44 * k * math.sin(math.pi * (0.18 + 0.78 * t)) + nn * (26 * v * v + 30 * t * t)
                T.sheet(w, f, [-1, 0, 1], np.linspace(0, 1, 6), bloom_, thick=11)
        T.turned(w, c + U * 10, U, lambda t: (54 * k * (1 - 0.6 * t), 92 * k * t), 11, 4, rib, thick=12)
    w.part = "others"                                           # smaller ones, higher and lower, like steps
    for q, (s, u, g, R) in enumerate(((-760, 330, -430, 300), (700, 480, -430, 270), (-160, 640, -760, 260), (880, 0, 330, 210), (-930, -60, 180, 190))):
        c = P(s, u, g)
        pad(w, c, 0.4, R, 62, leaf_, rib, na=26, nr=5, notch=1.2 + q, ribs=False, thick=11)
        w.part = "others ribs"
        for m in range(8):
            a = math.tau * (m + 0.5) / 8
            d = S * math.cos(a) + G * math.sin(a)
            f = lambda v, t: c + d * R * (0.10 + 0.82 * t) - U * (18 + (12 + 44 * (1 - t)) * v)
            T.sheet(w, f, [0, 1], np.linspace(0, 1, 6), rib, thick=13, skip=lambda i, j: np.linalg.norm(f(0, (j + 0.5) / 5)) > 1115)
        w.part = "others"
        b = P(s * 0.9, land(s * 0.9, g * 0.9), g * 0.9)
        ps = [p for p in W.resample([c - U * 70, (c + b) / 2 + S * 50 * math.sin(2 * q), b], 38) if 520 < np.linalg.norm(p) < 1112 and not (abs(p @ U + 455) < 190 and math.hypot(p @ S, p @ G) < 930)]
        if len(ps) > 3:
            w.rod(ps, 26, 24, 37, rib)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 950 or foot @ G > 330):
            tree(w, foot, 980, 48, bloom_, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 950 or p @ G > 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, 330, 1060).tolist(), "target": P(0, -110, 0).tolist(), "fov": 122},
    "look up": {"pos": P(330, -900, 560).tolist(), "target": P(0, -330, 0).tolist(), "fov": 122},
    "above": {"pos": P(-260, 1010, 420).tolist(), "target": P(0, -120, 0).tolist(), "fov": 118},
    "side": {"pos": P(-880, 160, 700).tolist(), "target": P(0, -160, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Parasols", "membrane": "Dragonflies", "cytoplasm": ("Minnow", "layers"), "sky": "Shallows"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("TreeFrog", "Space"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Heron", "Space"), ("Hornet", "Charge"))]
HIVES = []
