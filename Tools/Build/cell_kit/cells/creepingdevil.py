"""Seven creeping devils, fat spiny cacti lying on the sand like caterpillars, with their heads up round the core and their tails gone to wood behind them.

They do about two feet a year.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "creepingdevil"
SEED = 3463
NAME = "It Is Coming This Way"
DESCRIPTION = "There is a cactus in Mexico that has given up standing. It lies down. It is as thick as your leg and it is covered in white spikes, and it lies on the sand on its stomach with its head up. And you look at it, and it is a cactus. Fine. And you go back in ten years and it is somewhere else. Because it grows at the front, and it dies at the back, and it puts down roots as it goes, and that is walking. That is all walking is. It does two feet a year. They have got it on a map. And there are seven of them here, and they have all got their heads up, and they were not facing this way when I sat down. I am not worried. I have worked it out, it is quite all right, it will be some time in the spring of 2061. But I do think somebody ought to write it down. Fly in between the heads, round the light, along the back of one, and out over the tail. Do not stop."
ORIGIN = {
    "maker": "a flat hot coast, a sandy wind, and a great deal of patience",
    "today": "a flora stays where it was put",
    "needs": "a flora that grows at the front and dies at the back, and so gets about",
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
    n = 7
    for q in range(n):
        a = math.pi / 2 + math.tau * (q + 0.5) / n
        o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        hi = (240, -40, 330, 120, 420, 60, 300)[q] if abs(o @ G) < 0.8 or o @ G < 0 else -160
        z = 1 if q % 2 else -1
        pts = [o * (560 + 24 * math.sin(3 * t)) + U * (hi - (hi + 800) * math.sin(math.pi / 2 * min(1, t / 0.42))) + (o * 420 * max(0, t - 0.42) / 0.58 + sd * z * 640 * max(0, t - 0.42) ** 1.15) for t in np.linspace(0, 1, 60)]
        head = [pts[0] + W.unit(pts[0] - pts[2]) * 60 * (1 - t) - o * 40 * (1 - t) for t in np.linspace(0, 0.8, 4)]
        run = [P(p @ S, max(p @ U, land(p @ S, p @ G) + 108), p @ G) for p in head + pts]
        run = [p for p in W.resample(run, 42) if ok(p) and clear(p, 270)]
        if len(run) < 8:
            continue
        L = len(run)
        R_ = lambda t: 112 * min(1, (0.10 + 6.5 * t)) ** 0.5
        w.part = "great devils"                                 # the front half of it, very well
        live = run[:int(L * 0.66)]
        T.stem(w, live, lambda t: R_(t * 0.66), 14, 42, lambda k, i: second if i % 2 else subject, thick=13, flute=lambda t, b: 1 + 0.10 * math.cos(7 * b))
        w.part = "great wood"                                   # the back half, not so well, and full of holes
        dead = run[int(L * 0.66):]
        if len(dead) > 3:
            T.stem(w, dead, lambda t: 108 - 30 * t, 11, 42, second, thick=11, skip=lambda t, b, k, i: (i * 3 + k * 2) % 7 < 1 + 3.5 * t)
        w.part = "great spines"
        for k in range(1, int(L * 0.66) - 1):
            d = W.unit(run[k + 1] - run[k - 1]); x = W.tangent_pair(d)[0]; y = np.cross(d, x)
            for i in range(7):
                b = math.tau * (i + 0.5 * (k % 2)) / 7
                h = W.unit(x * math.cos(b) + y * math.sin(b) - d * 0.35)
                p = run[k] + h * (R_(k / L) + 74)
                if ok(p) and p @ U > land(p @ S, p @ G) + 34 and np.linalg.norm(p) > 470:
                    w.plate(p, np.cross(h, d), h, (12, 12, 92), leaf_)
        w.part = "great crowns"                                 # and a hat, for the front
        d = W.unit(run[0] - run[3]); x = W.tangent_pair(d)[0]; y = np.cross(d, x)
        for i in range(11):
            b = math.tau * i / 11
            h = W.unit((x * math.cos(b) + y * math.sin(b)) * 0.8 + d * 0.8)
            p = run[0] + d * 34 + h * 92
            if 455 < np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(d - h * 0.5), h, (38, 13, 92), second if i % 2 else subject)
    w.part = "tracks"                                           # you can see where they have been
    for i in range(170):
        a = i * W.GOLDEN; r = 300 + 720 * ((i * 0.7549) % 1)
        s, g_ = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g_) + 44, g_)
        if ok(p) and clear(p, 230):
            o = W.unit(P(math.cos(a), 0, math.sin(a)))
            w.plate(p, U, W.unit(o + 0.9 * np.cross(U, o)), (26, 16, 96), second)
    w.part = "sun"                                              # it is about four in the afternoon
    c = P(-420, 590, -760)
    for ring, r in enumerate((60, 118, 176)):
        m = 6 + 7 * ring
        for i in range(m):
            b = math.tau * i / m
            nn = W.unit(-c); x = W.tangent_pair(nn)[0]; h = x * math.cos(b) + np.cross(nn, x) * math.sin(b)
            w.plate(c + h * r, nn, np.cross(nn, h), (48, 13, math.tau * r / m * 0.84), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great crowns", "great devils")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 430, 1022).tolist(), "target": P(0, -190, 0).tolist(), "fov": 122},
    "side": {"pos": P(840, 420, 580).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-300, 960, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-430, -250, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Onlyalittlescratch", "membrane": "Canyon", "cytoplasm": ("Drought", "hourglass"), "sky": "Seehowyoulikeit"}
FLORA = [
    {"species": "Cholla", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Jerboa", "Mass"), ("Beetle", "Charge"), ("Hummingbird", "Time"), ("Harvestman", "Space"), ("Wisp", "Mass"), ("Ladybird", "Charge"))]
HIVES = []
