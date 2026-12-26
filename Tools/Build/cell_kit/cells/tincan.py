"""A tin of peaches opened in a wood with its lid bent back, and the core left in it for manners.

There was one peach left, and everybody had said no, you have it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "tincan"
SEED = 2081
NAME = "After You"
DESCRIPTION = "There was one left in the tin. She said that he should have it, and he said that he could not possibly, and they had both been very well brought up. Fly in under the lid, minding the edge, round the core, down among the juice, and out where the side has been trodden in. The fork is still standing in it. The label says to eat it within three days of opening, and somebody has very nearly spoken, several times."
ORIGIN = {
    "maker": "a cannery, in a good year for peaches",
    "today": "there is one core in a cell, and three teams that want it",
    "needs": "a dead flora with a lid, that opens for whichever team leaves the core alone the longest",
}
U = W.unit(np.array([0.04, 0.99, -0.06]))
G = W.unit(np.array([0.71, 0.02, 0.7]) - U * (np.array([0.71, 0.02, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 860.0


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
    leaf_, paper, tin = W.TEAMS
    ring_ = lambda a: S * math.cos(a) + G * math.sin(a)
    n = 66
    A = [math.tau * i / n for i in range(n + 1)]
    R_ = 545.0
    TOP, LOW = -20.0, -800.0
    trod = lambda a, u: 1 - 0.13 * math.exp(-((((a - 2.45 + math.pi) % math.tau) - math.pi) / 0.42) ** 2 - ((u + 420) / 170) ** 2)
    us = np.linspace(LOW, TOP, 20)
    rib = lambda u: 13 * math.cos((u - LOW) / (TOP - LOW) * math.tau * 5) if -720 < u < -90 else 0
    f = lambda a, u: ring_(a) * (R_ + rib(u)) * trod(a, u) + U * u
    tear = lambda i, j: math.hypot(((A[i] - 2.45 + math.pi) % math.tau - math.pi) * R_ / 150, (us[j] + 400) / 130) < 1
    w.part = "tin"
    T.sheet(w, f, A, us, tin, skip=lambda i, j: tear(i, j), thick=14)
    for u, r in ((TOP + 14, R_ + 14), (LOW - 6, R_ + 12)):
        w.ring(U * u, U, r, 34, 30, 66, tin)
    w.part = "label"                                            # wrapped round, and coming away at the join
    B_ = np.linspace(-2.05, 2.95, 62)
    v_ = np.linspace(-690, -130, 13)
    def lab(b, u):
        off = 26 + (150 * ((b - 2.35) / 0.6) ** 2 if b > 2.35 else 0)
        a = b - 0.55
        return ring_(a) * (R_ + off) * trod(a, u) + U * (u - (30 * ((b - 2.35) / 0.6) ** 2 if b > 2.35 else 0))
    FACE = 1.35                                                 # the middle of the picture, as an angle
    def art(i, j):
        a, u = (B_[i] + B_[i + 1]) / 2 - 0.55, (v_[j] + v_[j + 1]) / 2
        x, y = (a - FACE) * R_, u + 430
        if j in (0, 11):
            return leaf_
        if min(math.hypot(x + 95, y), math.hypot(x - 95, y + 10)) < 98:
            return tin                                          # two peaches
        if math.hypot(x / 1.7, y - 110) < 62 and y > 70:
            return leaf_                                        # and a leaf
        return paper
    T.sheet(w, lab, B_, v_, art, skip=lambda i, j: np.linalg.norm(lab(B_[i], v_[j])) > 1130 or abs((B_[i] - 0.55) - 2.45) < 0.33 and abs(v_[j] + 390) < 150, thick=13)
    w.part = "words"
    for k in range(11):
        a = FACE - 0.42 + 0.084 * k
        w.plate(ring_(a) * (R_ + 46) - U * 200, ring_(a), W.unit(U + np.cross(U, ring_(a)) * 0.5 * (-1) ** k), (14, 14, 66 if k % 3 else 50), tin)
    w.part = "lid"                                              # cut nearly all the way, and bent up
    c = P(0, 505, -R_ - 26)
    nn = W.unit(P(0, -0.04, 1))
    x, y = S, W.unit(np.cross(nn, S))
    y = y if y @ U > 0 else -y
    for r, m, wd in ((40, 6, 56), (104, 14, 58), (168, 22, 58), (232, 30, 58), (296, 38, 58), (360, 46, 58), (424, 54, 58), (484, 60, 54)):
        for k in range(m):
            a = math.tau * (k + 0.5) / m
            o = x * math.cos(a) + y * math.sin(a)
            p = c + o * r + nn * (12 if int(r / 64) % 3 == 0 else 0)
            if np.linalg.norm(p) < 1150:
                w.plate(p, nn, np.cross(nn, o), (wd, 14, math.tau * r / m * 0.95), tin)
    for k in range(66):                                         # the edge that you mind
        a = math.tau * k / 66
        o = x * math.cos(a) + y * math.sin(a)
        p = c + o * (528 + 8 * (k % 2))
        if a < 4.3 or a > 5.1:
            if np.linalg.norm(p) < 1150:
                w.plate(p, nn, W.unit(o + np.cross(nn, o) * 0.7 * (-1) ** k), (17, 13, 44), leaf_)
    for i in range(5):
        for j in range(3):
            w.plate(P(48 * (i - 2), TOP + 14 - 14 * j * 0 + 22 * j, -R_ - 22 - 3 * j), G, S, (20, 15, 45), tin)
    w.part = "juice"                                            # what is left in the bottom of it
    for r, m in ((70, 7), (150, 15), (230, 23), (310, 31), (390, 38), (464, 46)):
        for k in range(m):
            a = math.tau * (k + 0.5) / m + 0.1 * r
            p = ring_(a) * r + U * (-560 + 10 * math.sin(3 * a + r))
            w.plate(p, U, np.cross(U, ring_(a)), (66, 13, math.tau * r / m * 0.9), paper if (k + int(r / 80)) % 4 else leaf_)
    w.part = "fork"
    d = W.unit(P(0.55, 0.80, 0.26))
    b = P(330, -330, 270)
    pts = [b + d * v for v in np.linspace(0, 830, 20)]
    pts = [p for p in pts if 440 < np.linalg.norm(p) < 1140]
    w.rod(pts, 40, 18, 41, leaf_, taper=lambda t: 0.75 + 0.6 * t * t)
    x_ = W.unit(np.cross(d, G))
    for q in range(4):
        w.rod([b - d * v + x_ * (22 * (q - 1.5)) for v in np.linspace(-10, 160, 5)], 12, 14, 40, leaf_)
    w.part = "opener"                                           # and the key that did it
    c = P(-600, land(-600, 520) + 26, 520)
    e = W.unit(P(0.75, 0, 0.65))
    w.rod([c + e * v for v in np.linspace(-130, 130, 8)], 24, 20, 35, tin)
    w.ring(c + e * 176, U, 48, 20, 20, 12, tin)
    w.ring(c - e * 150, U, 28, 26, 36, 9, leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 800):
            tree(w, foot, 980, 48, paper, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 800):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(240, 330, 1060).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "trodden": {"pos": P(-900, -90, 700).tolist(), "target": P(0, -40, 0).tolist(), "fov": 112},
    "above": {"pos": P(560, 860, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "lid": {"pos": P(700, 330, -820).tolist(), "target": P(0, 30, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Segments", "membrane": "Clockwork", "cytoplasm": ("Bolt", "layers"), "sky": "Smoke"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Hornet", "Charge"), ("Ant", "Time"), ("Beetle", "Mass"), ("Butterfly", "Space"))]
HIVES = []
