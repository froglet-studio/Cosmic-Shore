"""One pod of the sandbox tree, the moment it goes off, fifteen wooden crescents flying outward from a wheel with a coin of a seed in front of each, and the core where it was all holding together.

The tree is known locally as monkey-no-climb.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "sandboxpod"
SEED = 3467
NAME = "They Called It the Monkey's Pistol"
DESCRIPTION = "There is a tree that you do not sit under. It has spikes all up it, for a start. And it has a little round fruit like a pumpkin, very neat, you could put it on a desk. And they did, they used to fill them with sand, for blotting letters. And they had to boil them first, or tie them up with wire. Because if you do not, then one hot afternoon, when somebody is writing to an aunt, it goes off. It goes bang. It goes off like a pistol, and the pieces come out at a hundred and sixty miles an hour. In a study. And you have to ask what it has got to be so cross about. It is only trying to have children. It wants them to get on, that is all, it wants them to go a long way and do well. Fly in between the pieces while there is time, round the light, and out behind one of the seeds. Do not hang about."
ORIGIN = {
    "maker": "a hot dry afternoon, fifteen springs, and a letter to an aunt",
    "today": "a flora lets its seeds go",
    "needs": "a flora that is wound up all summer and lets go of everything in one bang",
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
    X = W.unit(G * 0.90 + U * 0.36 - S * 0.22)
    Y = W.unit(U - X * (U @ X)); Z = np.cross(X, Y)
    n = 15
    for q in range(n):
        a = math.tau * (q + 0.5) / n
        o = Y * math.cos(a) + Z * math.sin(a); sd = np.cross(X, o)
        go = 40 + 90 * ((q * 0.7549) % 1)                       # some have got further than others
        tip = 0.42 * math.sin(2.3 * q)
        x = X * math.cos(tip) + o * math.sin(tip) * 0.5; o2 = W.unit(o - x * (o @ x)); x = W.unit(x)
        w.part = "great pieces"
        us, vs = np.linspace(-1, 1, 6), np.linspace(-1, 1, 23)
        def f(u, v):                                            # a half moon, thick in the back, with its points turned in
            b = v * 1.92
            wd = 74 * math.cos(math.pi / 2 * v) ** 0.6 + 5
            return o * (505 + go) + o2 * (215 * math.cos(b) + 90 * (1 - abs(u))) + x * 335 * math.sin(b) + sd * u * wd
        T.sheet(w, f, us, vs, lambda i, j: subject, thick=13, skip=lambda i, j: not ok(f(mid(us, i), mid(vs, j))))
        w.part = "great linings"
        g = lambda u, v: f(u * 0.8, v * 0.94) - o2 * (52 + 60 * (1 - abs(u))) * 1.0
        T.sheet(w, g, np.linspace(-1, 1, 4), np.linspace(-1, 1, 19), second, thick=11, skip=lambda i, j: not ok(g(mid(np.linspace(-1, 1, 4), i), mid(np.linspace(-1, 1, 19), j))))
        w.part = "great seeds"                                  # a coin each, to start them off
        c = o * min(965, 505 + go + 390)
        if ok(c) and clear(c, 260):
            h1 = W.unit(x + sd * math.sin(1.7 * q)); h1 = W.unit(h1 - o * (h1 @ o) * 0.2)
            nn = W.unit(np.cross(h1, o) + 0.2 * o); e1 = W.unit(np.cross(nn, o)); e2 = np.cross(nn, e1)
            for ring, (r, m) in enumerate(((0, 1), (44, 6), (86, 12))):
                for k in range(m):
                    b = math.tau * k / m
                    h = e1 * math.cos(b) + e2 * math.sin(b)
                    p = c + h * r
                    if ok(p):
                        w.plate(p, nn, h, (40, 22, 38), leaf_ if ring < 2 else second)
        w.part = "great crack"                                  # you do not see it, you hear it
        for k in range(3):
            b = a + (k - 1) * 0.12 + math.pi / n
            h = Y * math.cos(b) + Z * math.sin(b)
            p = h * (640 + 110 * abs(k - 1)) + X * 60 * (k - 1)
            if ok(p) and ok(p + h * 150):
                w.plate(p + h * 80, X, h, (13, 13, 170), leaf_)
    w.part = "great stalk"
    run = [-X * (470 + 560 * t) + U * 60 * t * t for t in np.linspace(0, 1, 14)]
    run = [p for p in W.resample(run, 42) if ok(p)]
    T.stem(w, run, lambda t: 62 + 10 * t, 10, 42, second, thick=13)
    for q in range(8):                                          # no climb
        a = -math.pi / 2 + (q - 3.5) * 0.55
        foot = P(960 * math.cos(a), 0, 960 * math.sin(a))
        run = [foot + U * (-560 + 1080 * t) - W.unit(foot) * 40 * math.sin(math.pi * t) for t in np.linspace(0, 1, 26)]
        run = [p for p in W.resample(run, 44) if ok(p) and clear(p, 640)]
        if len(run) < 5:
            continue
        w.part = "trunks"
        T.stem(w, run, lambda t: 66 - 12 * t, 9, 44, leaf_, thick=12)
        w.part = "spikes"
        for k in range(1, len(run) - 1):
            for z in range(4):
                h = W.unit(T.round_about(U, z * 1.571 + 0.8 * k) + U * 0.1)
                p = run[k] + h * 104
                if ok(p):
                    w.plate(p, U, h, (26, 26, 46), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great seeds", "great linings", "great pieces")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 60, 1108).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(870, 160, 680).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-370, -420, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Onehumportwo", "membrane": "Mindbelow", "cytoplasm": ("Splinter", "streams"), "sky": "Asagreed"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Charge"), ("Gecko", "Time"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Wisp", "Charge"), ("Hornet", "Mass"))]
HIVES = []
