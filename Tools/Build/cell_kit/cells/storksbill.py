"""One storksbill seed, a drill with a corkscrew above it and a long feather for a handle, screwing itself into the ground round the core.

It goes in when it rains and does not come out when it is fine.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "storksbill"
SEED = 3449
NAME = "Nobody Is Turning It"
DESCRIPTION = "I want you to watch this, because it is a seed. It is about an inch and a half long. It has a sharp point, and above that there is a corkscrew, and above that there is a long thin tail sticking out sideways. And it is lying on the ground. And in the evening it gets a bit damp, and it starts to unwind. All by itself. And the tail catches on a bit of grass, and stops, and so the other end has to go round. And it goes round, and it goes in. And in the morning it dries and it winds up again, and you would think it would come out, and it does not, because it has got little hairs pointing backwards. And the next night it goes in a bit more. In a week it has planted itself. There is no brain in there. There is no anything in there. It is a piece of dead string with a plan. Fly in between the turns, round the light the same way as the screw, up through the coil, and off along the tail."
ORIGIN = {
    "maker": "a dry bank, a damp evening, and one blade of grass in the way",
    "today": "a flora's seed waits to be buried",
    "needs": "a flora whose seed has a thread on it, and lets the weather do the turning",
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
    turns, y0, y1 = 5.0, -640, 640
    ang = lambda t: math.pi / 2 + 0.55 + math.tau * turns * t
    R_ = lambda t: 560 + 150 * math.sin(math.pi * t) ** 0.8
    us, vs = np.linspace(-1, 1, 6), np.linspace(0, 1, 190)
    def f(u, t, m=0.0):                                         # a flat strap wound on its edge, a little dished
        a = ang(t); o = P(math.cos(a), 0, math.sin(a))
        return o * (R_(t) + m - 26 * u * u) + U * (y0 + (y1 - y0) * t + u * 74 * (0.5 + 0.5 * math.sin(math.pi * min(1, 1.3 * t + 0.12))))
    gap = lambda t: abs((ang(t) - math.pi / 2 + math.pi) % math.tau - math.pi) < 0.30 and 0.30 < t < 0.62
    w.part = "great coil"
    T.sheet(w, f, us, vs, subject, thick=13, skip=lambda i, j: gap(mid(vs, j)) or not ok(f(mid(us, i), mid(vs, j))))
    for z in (-1, 1):
        w.part = "great edges"
        run = []
        for t in np.linspace(0, 1, 420):
            p = f(z * 1.28, t, -8)
            if gap(t) or not ok(p):
                if len(run) > 4: w.rod(W.resample(run, 38), 30, 26, 35, second)
                run = []
            else:
                run.append(p)
        if len(run) > 4: w.rod(W.resample(run, 38), 30, 26, 35, second)
    w.part = "great hairs"                                      # pointing backwards, which is the whole secret
    for k in range(170):
        t = (k + 0.5) / 170
        a = ang(t); o = P(math.cos(a), 0, math.sin(a)); go = np.cross(U, o)
        p = f(0, t, 74)
        h = W.unit(o * 0.8 + U * 0.75 + go * 0.25)
        if not gap(t) and ok(p) and ok(p + h * 110):
            w.plate(p + h * 40, W.unit(np.cross(h, go)), h, (14, 14, 118), leaf_)
    w.part = "great point"                                      # it is already in
    tip = P(0, -560, 0)
    T.turned(w, P(0, -905, 0), U, lambda v: (40 + 290 * v ** 0.8, 330 * v), 22, 8, second, thick=14, skip=lambda i, j: j > 5 and i % 3 == 1)
    for ring in range(4):
        w.part = "great barbs"
        for q in range(13):
            a = math.tau * (q + 0.5 * (ring % 2)) / 13
            o = P(math.cos(a), 0, math.sin(a)); v = 0.30 + 0.2 * ring
            p = P(0, -905 + 330 * v, 0) + o * (40 + 290 * v ** 0.8 + 40)
            h = W.unit(o * 0.7 + U)
            if ok(p) and ok(p + h * 90):
                w.plate(p + h * 50, W.unit(np.cross(h, np.cross(U, o))), h, (22, 14, 104), leaf_)
    w.part = "great tail"                                       # and the handle, caught on something
    e0 = f(0, 1.0); a = ang(1.0); go = np.cross(U, P(math.cos(a), 0, math.sin(a))) * -1
    tail = [e0 * (1 - t) ** 1.5 + P(-980, 330, -120) * t + U * (420 * math.sin(math.pi * t) ** 1.2) + G * -260 * math.sin(math.pi * t) for t in np.linspace(0.0, 1, 40)]
    tail = [p * min(1, 1080 / np.linalg.norm(p)) for p in tail]
    tail = [p for p in W.resample(tail, 38) if ok(p)]
    T.stem(w, tail, lambda t: 46 - 26 * t, 8, 38, subject, thick=12)
    w.part = "great plume"
    for k in range(3, len(tail) - 1):
        d = W.unit(tail[k + 1] - tail[k - 1]); sd = W.unit(np.cross(d, W.unit(tail[k])))
        for z in (-1, 1):
            h = W.unit(sd * z + d * 0.8)
            for m in range(2):
                p = tail[k] + h * (110 + 104 * m)
                if ok(p) and k % 2 == 0:
                    w.plate(p, W.unit(tail[k]), h, (16, 14, 96), leaf_)
    w.part = "spoil"                                            # what has come up round the hole
    for i in range(120):
        a, r = i * W.GOLDEN, 330 + 190 * ((i * 0.7549) % 1)
        s, g_ = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g_) + 52 + 0.42 * max(0, 500 - r), g_)
        if ok(p):
            w.plate(p, W.unit(U + 0.5 * T.round_about(U, 1.7 * i)), T.round_about(U, i), (58, 34, 66), second)
    for q, (s, g_, k) in enumerate(((-760, 420, 0.23), (770, 400, 0.25), (-860, -160, 0.30), (870, -140, 0.28), (-480, -800, 0.33), (520, -790, 0.30), (0, -930, 0.34))):
        lo = land(s, g_)                                        # the rest of this year's
        if not clear(P(s, lo + 300, g_), 520):
            continue
        lean = W.unit(U + 0.35 * T.round_about(U, 2.1 * q))
        x = W.tangent_pair(lean)[0]; y = np.cross(lean, x)
        w.part = "others"
        run = [P(s, lo + 40, g_) + lean * 1500 * k * t + (x * math.cos(26 * t) + y * math.sin(26 * t)) * 420 * k * math.sin(math.pi * (0.08 + 0.80 * t)) for t in np.linspace(0, 1, 90)]
        run = [p for p in W.resample(run, 34) if ok(p)]
        if len(run) > 4:
            w.rod(run, 44, 16, 33, subject, normal=lean)
    w.part = "grass"                                            # the other half of the machine
    for i in range(90):
        a, r = i * W.GOLDEN, 560 + 460 * ((i * 0.7549) % 1)
        s, g_ = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g_) + 16, g_); h = T.round_about(U, 2.7 * i)
        run = [b + U * 330 * t + h * 150 * t * t for t in np.linspace(0, 1, 6)]
        if all(ok(p) and clear(p, 260) for p in run[1:]) and max(g_, 0) < 700:
            w.rod(run[1:], 24, 12, 62, leaf_, normal=h)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great edges", "great coil", "great tail")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 110, 1104).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 280, 630).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(380, 900, 480).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-380, -380, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Popcorncart", "membrane": "Mudflat", "cytoplasm": ("Waterside", "streams"), "sky": "Rifling"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Time"), ("Grasshopper", "Charge"), ("Ladybird", "Space"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("Swallow", "Mass"))]
HIVES = []
