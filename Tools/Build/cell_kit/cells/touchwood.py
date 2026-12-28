"""A great fist knocking on the trunk of a tree beside the core, twice, for luck, and everybody who lives in the tree looking out to see who it is.

The woodpecker thinks it is a relation.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "touchwood"
SEED = 3967
NAME = "Who Is It"
DESCRIPTION = "Well, she said that they had never had a puncture. And she said, touch wood. And she did it, knock knock. And off she went, and she had forgotten all about it before she got to the car. And in here all the plates came off. And the owl has only been in bed for an hour, and he has come to the door with one eye shut. And the squirrel on the second floor said it is not for us. And there is somebody at the bottom, with a great many legs, who says that he did not order anything. And the woodpecker is ever so excited, he has gone knock knock back, and he has been listening. And nobody is there. Nobody is ever there. This is the fourth time this week. It has worked, mind you. They have never had a puncture. Fly in under the knuckles, round the light, up past the front doors, and in at the one that is empty. He has put his teeth in and everything."
ORIGIN = {
    "maker": "some very good luck, and a tree that has to live with it",
    "today": "a flora is lived in",
    "needs": "a flora that is lived in, and can not get a moment's peace",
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
    def solid(at, frame, size, n, plate, dom, tag, keep=lambda e: True):
        """An egg of small tiles. `frame` is across, up, along."""
        w.part = tag; x, y, z = frame
        for i, e in enumerate(W.fibonacci(n)):
            e = np.asarray(e); o = W.unit(x * e[0] / size[0] + y * e[1] / size[1] + z * e[2] / size[2]); p = at + x * e[0] * size[0] + y * e[1] * size[1] + z * e[2] * size[2]
            if ok(p) and keep(e):
                w.plate(p, o, W.unit(z - o * (z @ o) + 0.01 * x), plate, dom(e) if callable(dom) else dom)
    def line(pts, step, wide, thick, dom, tag):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], step)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                w.plate(m, W.unit(m), W.unit(b - a), (wide, thick, np.linalg.norm(b - a) * 0.93), dom)
    def rod_(pts, wd, th, dom, tag, st=30):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], st)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                t = W.unit(b - a); nm = W.unit(m - t * (m @ t)); w.plate(m, nm, t, (wd, th, np.linalg.norm(b - a) * 0.93), dom)
    T_ = P(-590, 0, 90); gy = land(T_ @ S, T_ @ G); w.part = "great trunk"; R = 215; hs = [(0.55, 420, 62), (1.25, 180, 66), (0.35, 20, 58), (1.35, -160, 60), (0.60, -330, 66)]
    ctr = lambda y: T_ + U * y + S * 24 * math.sin(y / 240); dirp = lambda a: P(math.cos(a), 0, math.sin(a)); rad = lambda y: R - 40 * (y - gy) / 1200 + 150 * max(0, 1 - (y - gy) / 170) ** 2
    holes = [ctr(y) + dirp(a) * rad(y) for a, y, r in hs]
    for i, y in enumerate(np.arange(gy + 30, 800, 44)):         # everybody who lives in the tree
        m = int(math.tau * rad(y) / 50)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m; p = ctr(y) + dirp(a) * (rad(y) + 9 * math.sin(7 * a + y / 90))
            if ok(p) and np.linalg.norm(p) < 1092 and all(np.linalg.norm(p - h) > r * 1.12 for h, (_, _, r) in zip(holes, hs)):
                w.plate(p, dirp(a), U, (math.tau * rad(y) / m * 0.92, 4, 40), leaf_)
    for k, (h, (a, y, r)) in enumerate(zip(holes, hs)):         # the front doors
        o = dirp(a); x = np.cross(U, o); w.part = "great doors"
        for m in range(12):
            b = math.tau * m / 12; w.plate(h + o * 22 + (x * math.cos(b) + U * math.sin(b)) * r * 1.02, o, W.unit(-x * math.sin(b) + U * math.cos(b)), (24, 44, r * 0.46), second)
    def eyes(c, x, u, f, k, gap, shut=False):
        for s in (-1, 1):
            w.part = "great eyes"
            for m in range(8):
                b = math.tau * m / 8; w.plate(c + x * s * gap * k + (x * math.cos(b) + u * math.sin(b)) * 17 * k, f, W.unit(-x * math.sin(b) + u * math.cos(b)), (12 * k, 15, 13 * k), second)
            w.plate(c + x * s * gap * k + f * 8, f, u, (24 * k, 14, (6 if shut and s > 0 else 22) * k), leaf_)
    for k, (h, (a, y, r)) in enumerate(zip(holes, hs)):
        o = W.unit(dirp(a) + 0.2 * G); x = np.cross(U, o); c = h + o * 66
        if k == 0:                                              # with one eye shut
            solid(c - U * 6, (x, U, o), (54, 62, 48), 56, (27, 14, 28), subject, "great owl"); eyes(c + U * 14 + o * 52, x, U, o, 1.25, 20, True); rod_([c + o * 58 - U * 2, c + o * 74 - U * 26], 16, 16, second, "great beaks", 28)
            for s in (-1, 1):
                rod_([c + x * s * 30 + U * 54, c + x * s * 46 + U * 94], 20, 16, subject, "great owl", 40)
        elif k == 1:                                            # it is not for us
            solid(c, (x, U, o), (40, 42, 48), 46, (24, 14, 25), subject, "great squirrel"); eyes(c + U * 10 + o * 46, x, U, o, 0.95, 20)
            for s in (-1, 1):
                rod_([c + x * s * 26 + U * 38, c + x * s * 30 + U * 84], 20, 14, subject, "great squirrel", 40); rod_([c - U * 34 + x * s * 34 - o * 6, c - U * 46 + x * s * 30 + o * 34], 17, 17, subject, "great squirrel", 34)
        elif k == 2:                                            # the woodpecker thinks it is a relation
            q = h + o * 86 + U * 10; up = W.unit(U - 0.12 * o); solid(q, (x, up, np.cross(x, up)), (38, 74, 36), 54, (24, 14, 27), subject, "great woodpecker"); hd = q + up * 92 - o * 4; solid(hd, (x, up, o), (32, 34, 34), 30, (23, 14, 23), subject, "great woodpecker"); eyes(hd + o * 8 + G * 34 + up * 6, W.unit(np.cross(U, G)), U, G, 0.8, 0)
            rod_([hd - o * 26, hd - o * 92], 17, 17, second, "great beaks", 32); rod_([hd + up * 34 - o * 10, hd + up * 54 + o * 20, hd + up * 40 + o * 60], 20, 15, second, "great crest", 26); rod_([q - up * 74, q - up * 150 - o * 26], 34, 14, subject, "great woodpecker", 38)
        elif k == 3:                                            # with a great many legs
            for m in range(8):
                v = m / 7; q = h + o * (30 + 70 * math.sin(math.pi * v * 0.6)) - U * (150 * v - 30) + x * 60 * math.sin(4 * v); solid(q, (x, U, o), (25, 25, 25), 9, (20, 13, 20), subject, "great legs person")
                for s in (-1, 1):
                    rod_([q + x * s * 24, q + x * s * 62 - U * 22], 9, 9, second, "great many legs", 40)
            eyes(h + o * 58 + U * 40, x, U, o, 0.7, 16)
    d = W.unit(P(-0.94, -0.04, -0.12)); u = W.unit(U - d * (U @ d)); z = np.cross(d, u); z = z if z @ G > 0 else -z; c = P(-150, 330, 600)    # knock knock
    solid(c + S * 90, (z, u, d), (104, 124, 118), 118, (42, 46, 44), subject, "great fist", keep=lambda e: e[2] < 0.62)
    for m in range(4):
        q = c + S * 90 + u * (96 - 60 * m) + d * 104; pts = [q - d * 36 + z * 84, q + d * 44 + z * 92, q + d * 58 + z * 8, q + d * 22 - z * 66]; w.part = "great fingers"; T.stem(w, W.resample(pts, 27), lambda t: 28, 8, 27, subject, thick=32); w.part = "great fingers"
    q = c + S * 90; pts = [q - d * 40 + u * 120 + z * 40, q + d * 40 + u * 140 + z * 70, q + d * 96 + u * 60 + z * 128]; T.stem(w, W.resample(pts, 27), lambda t: 32 - 6 * t, 8, 27, subject, thick=32)
    arm = [q - d * 118, q - d * 250 - U * 20, P(540, 210, 660), P(760, 90, 600)]; r_ = [p for p in W.resample(arm, 42) if ok(p) and np.linalg.norm(p) < 1060]; w.part = "great wrist"; T.stem(w, r_[:4], lambda t: 78, 11, 42, subject, thick=36); w.part = "great sleeve"; T.stem(w, r_[4:], lambda t: 116 + 30 * t, 14, 42, second, thick=20)
    for v in range(2):                                          # twice
        for m in range(5):
            b = -1.1 + 0.55 * m; e = W.unit(d * 0.35 + u * math.sin(b) * 1.1 + z * math.cos(b) * 0.9); q = c + d * 72 + z * 40; rod_([q + e * (170 + 90 * v), q + e * (226 + 100 * v)], 22, 16, second, "great knocks", 60)
    for m in range(6):
        b = 0.35 + math.tau * m / 6; a = ctr(520 + 40 * m); e = P(math.cos(b), 0.75, math.sin(b)); r_ = [p for p in W.resample([a + e * 150, a + e * 260, a + e * 360 + U * 40], 34) if ok(p) and np.linalg.norm(p) < 1080]
        if len(r_) > 2:
            w.part = "boughs"; T.stem(w, r_, lambda t: 40 - 18 * t, 7, 34, second, thick=9)
    for k in range(120):
        a = k * W.GOLDEN; q = 120 + 330 * ((k * 0.7549) % 1); p = ctr(700) + P(math.cos(a) * q, 150 - 330 * ((k * 0.5698) % 1) ** 2, math.sin(a) * q)
        if ok(p) and np.linalg.norm(p) < 1098 and q > 230 - 0.4 * (p @ U - 600):
            w.part = "leaves"; w.plate(p, W.unit(U + 0.6 * T.round_about(U, k)), T.round_about(U, 2.1 * k), (62, 14, 84), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great eyes", "great beaks", "great crest", "great many legs", "great legs person", "great knocks", "great woodpecker", "great owl", "great squirrel", "great fingers", "great fist", "great wrist", "great sleeve", "great doors")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-130, 110, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(330, 250, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-880, 480, 380).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-500, -330, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Drumkit", "membrane": "Oldmanofthewood", "cytoplasm": ("Luck", "even"), "sky": "Swinging"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Butterfly", "Time"), ("Wisp", "Space"))]
HIVES = []
