"""One spiral aloe with the core at the middle of it, five arms of fat pointed leaves wound round so exactly that it looks like a mistake.

It turns left. The one next to it turns right. They do not discuss it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "spiralaloe"
SEED = 3037
NAME = "Some of Them Go the Other Way"
DESCRIPTION = "It lives on one mountain. It sits on the wet side of it, on black rock, in the mist, and it puts out a leaf, and it thinks about it, and then it puts out another one a bit further round. Five rows, all turning the same way, for forty years, and it has never put one wrong. Mathematicians climb up there to look at it and have to sit down. Half of them go clockwise. The other half do not. You cannot tell which it will be when it is little, and it cannot either, and one day it just leans, and that is it decided for life. Fly in along an arm, round and round, down to the core. If you come out dizzy you went in at the wrong one."
ORIGIN = {
    "maker": "one mountain, the wet side of it, and forty years without a mistake",
    "today": "a flora lays its prisms wherever a site is free",
    "needs": "a flora that lays each new limb at one fixed angle from the last, to the left or the right, and settles which on its fifth",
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


def rosette(w, c, k, d, x, hand, flesh, tip, green=None, big=True, arms=5):
    """Five rows of leaves, wound to the left or the right."""
    y = np.cross(d, x)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    m = 15 if big else 5
    part = w.part
    for q in range(arms):
        for i in range(m):
            t = i / (m - 1)
            a = math.tau * q / arms + hand * (0.215 * i if big else 0.55 * i)
            r = 480 + 470 * t ** 0.95 if big else 120 + 620 * t
            o = x * math.cos(a) + y * math.sin(a)
            s = np.cross(d, o)
            L = (190 + 150 * t) if big else 260 + 200 * t
            wd = (112 + 64 * t) if big else 190 + 130 * t
            p0 = o * r - d * (40 + 200 * t ** 1.3 if big else 60 + 200 * t)
            h = W.unit(o * 0.42 + d * (0.50 - 0.25 * t) + s * hand * 0.95) if big else W.unit(o * (0.75 + 0.45 * t) + d * (0.62 - 0.34 * t))
            n = W.unit(d - h * (d @ h))
            z = np.cross(h, n)
            def f(v, u, p0=p0, h=h, n=n, z=z, L=L, wd=wd):      # fat, hollowed, and pointed
                g = wd * 0.5 * (1 - u ** 2.6) ** 0.8
                return c + (p0 + h * L * u + z * g * v + n * (0.20 * wd * v * v + 0.13 * L * u * u)) * k
            w.part = part + " leaves"
            if big:
                us, vs = np.linspace(-1, 1, 5), np.linspace(0, 0.97, 6)
                T.sheet(w, f, us, vs, (flesh, tip, flesh, tip, green)[q], thick=14, skip=lambda i_, j_, f=f: not ok(f(0, vs[j_ + 1])) or not ok(f(0, vs[j_])))
            else:
                b, e = f(0, 0.05), f(0, 0.95)
                if ok(b) and ok(e):
                    T.leaf(w, b, W.unit(e - b), n, np.linalg.norm(e - b), wd * k, flesh, fold=0.12, thick=11)
    w.part = part


def build(w):
    leaf_, tip, flesh = W.TEAMS
    d = W.unit(G * 0.80 + U * 0.58 - S * 0.12)
    x = W.unit(S - d * (S @ d))
    w.part = "great"
    rosette(w, U * 0, 1.0, d, x, 1, flesh, tip, leaf_)
    w.part = "old leaves"                                       # underneath, dry, still in order
    y = np.cross(d, x)
    for i in range(30):
        a = 0.21 * i
        o = x * math.cos(a) + y * math.sin(a)
        p = o * (560 + 40 * (i % 3)) - d * (430 + 36 * (i % 3))
        h = W.unit(o * 0.8 - d * 0.6)
        if 520 < np.linalg.norm(p + h * 220) < 1104:
            T.leaf(w, p, h, W.unit(d - h * (d @ h)), 220, 84, tip, fold=0.2, thick=11)
    w.part = "rock"                                             # the black rock, in columns
    for i in range(46):
        a = i * W.GOLDEN
        r = 300 + 640 * math.sqrt((i + 0.5) / 46)
        s, g = r * math.cos(a), r * math.sin(a)
        h = 90 + 60 * math.sin(1.7 * i) + (170 if g < -200 else 0)
        b = P(s, land(s, g), g)
        top = b + U * h
        if not clear(top, 260) or (g > 100 and h > 60) or np.linalg.norm(top) < 620 or np.linalg.norm(b) > 1130:
            continue
        for m in range(6):
            o = T.round_about(U, math.tau * m / 6 + 0.2 * i)
            w.plate(b + U * h / 2 + o * 44, o, U, (48, 13, h), tip)
        w.plate(top + U * 6, U, T.round_about(U, 0.2 * i), (74, 12, 74), leaf_)
    w.part = "others"
    for q, (s, u, g, k) in enumerate(((-820, -470, 120, 0.22), (830, -470, 100, 0.22), (-700, 480, -470, 0.24), (720, 460, -460, 0.24), (-60, 700, -700, 0.24), (-560, 780, 120, 0.17), (600, 740, 120, 0.17), (-300, -800, 440, 0.15), (360, -780, 440, 0.15))):
        c = P(s, u, g)
        if not clear(c, 300) or not 700 < np.linalg.norm(c) < 960:
            continue
        d2 = W.unit(-c / np.linalg.norm(c) + 0.6 * U + 0.3 * G)
        rosette(w, c, k, d2, T.round_about(d2, q), -1 if q % 2 else 1, flesh, tip, big=False)
        w.rod([c - d2 * 40, c - d2 * 90, W.unit(c - d2 * 110) * 1070], 26, 24, 60, tip)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, tip, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-110, 560, 960).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "side": {"pos": P(970, 260, 500).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(230, 1040, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -330, 980).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hummingtop", "membrane": "Stillgoinground", "cytoplasm": ("Ash", "twine"), "sky": "Listening"}
FLORA = [
    {"species": "Haircap", "element": "Charge", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Ant", "Charge"), ("Butterfly", "Charge"), ("Wisp", "Time"), ("Ant", "Mass"), ("Beetle", "Space"))]
HIVES = []
