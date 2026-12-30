"""An alarm clock with two bells in the middle of a wood, with the core for its face.

It was thrown out of a window, from a good way off, by somebody with a very good arm.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "alarmclock"
SEED = 2143
NAME = "It Still Goes Off"
DESCRIPTION = "It went off at six, as it had been asked to, and was not thanked. It went out of the window, over the garden and the road and the first eleven trees, and landed on its feet. Fly in past the hands, round the core, which is the face, up through the back, and out between the bells. It has gone off every morning since. The whole wood gets up at six now, and the owls have written a letter."
ORIGIN = {
    "maker": "somebody who was once late for something",
    "today": "nothing in a cell happens at a time",
    "needs": "a dead flora that rings all at once when its hour comes round, and wakes every creature in the cell",
}
U = W.unit(np.array([0.05, 0.99, -0.03]))
G = W.unit(np.array([0.72, 0.04, 0.69]) - U * (np.array([0.72, 0.04, 0.69]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 900.0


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
    leaf_, brass, case = W.TEAMS
    n = 84
    A = [math.tau * i / n for i in range(n + 1)]
    o_ = lambda a: S * math.cos(a) + U * math.sin(a)
    c0 = U * -40
    w.part = "case"
    T.sheet(w, lambda a, g: c0 + o_(a) * 640 + G * g, A, np.linspace(-360, 330, 16), case, thick=12)
    T.sheet(w, lambda a, r: c0 + o_(a) * r + G * (-372 - 0.12 * (640 - r)), A[::2], np.linspace(470, 640, 5), case, thick=12)
    w.part = "bezel"
    for g, r, h in ((356, 668, 40), (-392, 660, 36)):
        w.ring(c0 + G * g, G, r, h, 32, 84, brass)
    w.part = "dial"                                             # a ring of white, with the hours on it
    T.sheet(w, lambda a, r: c0 + o_(a) * r + G * 300, A, [478, 530, 582, 626], leaf_, thick=11)
    for k in range(60):
        a = math.tau * k / 60
        L, wd = ((104, 34) if k % 15 == 0 else (76, 24) if k % 5 == 0 else (28, 11))
        o = o_(a)
        if k % 5 == 0:
            for q in range(2):
                w.plate(c0 + o * (606 - L * (0.25 + 0.5 * q)) + G * 326, G, o, (wd, 14, L / 2 * 0.94), case)
        else:
            w.plate(c0 + o * 604 + G * 326, G, o, (wd, 13, L), brass)
    w.part = "hands"                                            # one minute to
    hub = G * 470
    T.turned(w, hub - G * 12, G, lambda t: (52 - 22 * t, 46 * t), 14, 3, brass, thick=12)
    for a, L, wd in ((math.pi / 2 + 0.10, 540, 76), (-math.pi / 2 + 0.01, 390, 96), (math.pi / 2 - 0.72, 440, 18)):
        o = o_(a)
        pts = [hub + G * (20 if wd > 20 else 44) + o * v for v in np.arange(60, L, 39)]
        w.rod(pts, wd, 14, 36, brass if wd > 20 else case, normal=G, taper=lambda t: 1.15 - 0.75 * t)
    w.part = "bells"                                            # one for each ear
    for z in (-1, 1):
        d = W.unit(U + S * 0.62 * z)
        c = c0 + d * 712 + G * 130
        x = W.unit(np.cross(d, G))
        dome = lambda a, t: c + d * (30 + 210 * math.sin(1.5 * t)) + (x * math.cos(a) + G * math.sin(a)) * 262 * math.cos(1.5 * t) ** 0.8
        T.sheet(w, dome, A[::3], np.linspace(0, 0.95, 9), brass, thick=12)
        w.ring(c + d * 22, d, 274, 30, 26, 44, case)
        w.rod([c0 + G * 130 + d * v for v in (662, 702, 742, 782)], 34, 34, 38, case)
        T.turned(w, c + d * 236, d, lambda t: (40 * math.sin(math.pi * (0.12 + 0.76 * t)), 70 * t), 11, 4, case, thick=12)
    w.part = "hammer"
    w.rod([c0 + U * v for v in np.arange(664, 860, 38)], 22, 22, 36, case)
    for q in range(2):
        T.turned(w, c0 + U * 860 + S * (-62 + 62 * q), S, lambda t: (44, 60 * t), 12, 2, case, thick=12)
    w.part = "handle"
    w.rod(W.resample([c0 + S * 470 * math.cos(a) + U * (820 + 262 * math.sin(a)) for a in np.linspace(0.62, math.pi - 0.62, 15)], 38), 44, 30, 36, leaf_)
    w.part = "feet"
    for z in (-1, 1):
        for g in (-210, 210):
            p, q = c0 + P(360 * z, -540, g), P(520 * z, -790, g * 1.15)
            T.stem(w, W.resample([p, (p + q) / 2, q], 40), lambda t: 56 - 24 * t, 10, 40, brass, thick=12)
            T.turned(w, q + W.unit(q - p) * 4, W.unit(q - p), lambda t: (48 * math.sin(math.pi * (0.14 + 0.72 * t)), 66 * t), 11, 3, case, thick=12)
    w.part = "keys"                                             # two at the back, that go round when it does
    for z in (-1, 1):
        c = c0 + P(330 * z, -40, -470)
        w.rod([c + G * v for v in (84, 44, 4)], 26, 26, 38, brass)
        for y in (-1, 1):
            for k in range(12):
                a = math.tau * k / 12
                w.plate(c - G * 30 + S * y * 62 + (S * math.cos(a) + U * math.sin(a)) * 46, G, S * -math.sin(a) + U * math.cos(a), (26, 14, 22), brass)
    w.part = "window"                                           # it brought a bit of it along
    for k in range(9):
        a = 2.39996 * k
        s, g = 330 + 80 * math.cos(a) + 24 * k, 560 + 90 * math.sin(a)
        p = P(s, land(s, g) + 40, g)
        if np.linalg.norm(p) < 1110:
            f = W.unit(P(math.sin(3 * k), 0.7, math.cos(5 * k)))
            for q in range(3):
                w.plate(p + W.unit(np.cross(f, S)) * 32 * (q - 1), f, S, (29, 11, 84 - 26 * q), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 780 or foot @ G > 380):
            tree(w, foot, 980, 48, brass, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 780 or p @ G > 380):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, 330, 1070).tolist(), "target": P(0, 130, 0).tolist(), "fov": 122},
    "side": {"pos": P(-880, 330, 620).tolist(), "target": P(0, 80, 0).tolist(), "fov": 116},
    "bells": {"pos": P(420, 960, 420).tolist(), "target": P(0, 120, 0).tolist(), "fov": 114},
    "back": {"pos": P(330, 200, -1040).tolist(), "target": P(0, 60, 0).tolist(), "fov": 116},
}
PARTS = {"nucleus": "Bandstand", "membrane": "Threeturnsandstop", "cytoplasm": ("Key", "layers"), "sky": "Asagreed"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Hummingbird", "Time"))]
HIVES = []
