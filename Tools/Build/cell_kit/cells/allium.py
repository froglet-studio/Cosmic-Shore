"""One allium, a ball of a hundred stars on spokes, with the core where all the spokes start.

It is an onion. It has done very well.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "allium"
SEED = 2437
NAME = "Went Off Quietly"
DESCRIPTION = "It is a firework that went up some time last week and has not come down. There was no bang. Nobody said ooh. It went up on a tall green stick, and opened, a hundred stars all at the same time and all the same way from the middle, and then it stayed there, so that people could have a proper look. It is an onion, underneath. It would rather you did not bring that up. Fly in between the stars, down among the spokes, round the core, and out through the other side. Every way out is a good one."
ORIGIN = {
    "maker": "an onion that somebody forgot to eat",
    "today": "a flora grows along its branches one after another",
    "needs": "a flora that opens every branch at the same moment, the same length, in every direction there is",
}
U = W.unit(np.array([0.02, 0.99, -0.05]))
G = W.unit(np.array([-0.69, -0.05, 0.72]) - U * (np.array([-0.69, -0.05, 0.72]) @ U))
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


FACE = W.unit(G * 0.86 + U * 0.42)


def star(w, p, d, r, dom, eye, turn=0.0, cup=0.14, plates=4, thick=10):
    """Six pointed petals about p, looking along d, with an eye."""
    x = T.round_about(d, turn)
    y = np.cross(d, x)
    for q in range(6):
        a = math.tau * q / 6
        o = x * math.cos(a) + y * math.sin(a)
        e = W.unit(o + d * cup)
        n = W.unit(d - o * cup)
        for m in range(plates):
            t = (m + 0.5) / plates
            w.plate(p + e * r * (0.16 + 0.84 * t), n, e, (r * 0.31 * math.sin(math.pi * (0.24 + 0.69 * t)) ** 1.2, thick, r * 0.84 / plates * 0.95), dom)
    if eye is not None:
        w.plate(p + d * r * 0.10, d, x, (r * 0.24, r * 0.16, r * 0.24), eye)
        for q in range(6):
            a = math.tau * (q + 0.5) / 6
            o = x * math.cos(a) + y * math.sin(a)
            w.rod([p + d * r * 0.10 + o * r * 0.16, p + d * r * 0.42 + o * r * 0.30], 11, 11, r * 0.4, eye)


def build(w):
    leaf_, spoke, stars = W.TEAMS
    w.part = "stars"
    n = 92
    dirs = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = W.GOLDEN * i
        d = S * math.sqrt(1 - z * z) * math.cos(a) + U * z + G * math.sqrt(1 - z * z) * math.sin(a)
        dirs.append(d)
    for i, d in enumerate(dirs):
        if d @ -U > 0.965 or d @ FACE > 0.955:                  # the stick; and the way in
            continue
        R = 820 + 46 * math.sin(2.7 * i)
        w.part = "spokes"
        bend = T.round_about(d, 1.3 * i) * 16
        w.rod([d * 440, d * (440 + R) / 2 + bend, d * (R - 10)], 16, 15, 40, spoke)
        w.part = "stars"
        star(w, d * R, d, 138 + 14 * math.sin(1.9 * i), stars, leaf_, turn=0.9 * i)
    w.part = "buds"                                             # the ones that are not ready
    for i in range(74):
        z = 1 - 2 * (i + 0.5) / 74
        a = W.GOLDEN * i + 1.1
        d = S * math.sqrt(1 - z * z) * math.cos(a) + U * z + G * math.sqrt(1 - z * z) * math.sin(a)
        if d @ -U > 0.93 or max(d @ e for e in dirs) > 0.988 or d @ FACE > 0.90:
            continue
        r = 600 + 50 * math.sin(3.1 * i)
        w.rod([d * 440, d * (r - 20)], 13, 12, 38, spoke)
        w.rod([d * r, d * (r + 34), d * (r + 58)], 34, 30, 30, leaf_, taper=lambda t: 1 - 0.7 * t)
    w.part = "stick"
    line = [p for p in W.resample([-U * 440, -U * 620, P(-10, land(0, 0) - 10, 10)], 36) if np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 44, 9, 36, leaf_, thick=12)
    w.part = "straps"                                           # long leaves that have all fallen over
    for q in range(11):
        a = math.tau * q / 11 + 0.2
        d = P(math.cos(a), 0, math.sin(a))
        sd = np.cross(U, d)
        L = 620 + 90 * math.sin(2.3 * q)
        def strap(v, t, d=d, sd=sd, L=L, q=q):
            r = 70 + L * t
            s, g = (d * r) @ S, (d * r) @ G
            wd = 62 * (1 - 0.92 * t ** 2.2)
            tw = 1.5 * t * math.sin(q)
            return P(s, land(s, g) + 26 + 330 * math.sin(math.pi * t) ** 1.0 * (1 - 0.35 * t), g) + (sd * math.cos(tw) + U * math.sin(tw)) * wd * v + U * 14 * abs(v)
        T.sheet(w, strap, np.linspace(-1, 1, 5), np.linspace(0, 1, 18), leaf_, thick=11,
                skip=lambda i, j, f=strap: not 440 < np.linalg.norm(f(0, (j + 0.5) / 17)) < 1112 or not clear(f(0, (j + 0.5) / 17), 260))
    w.part = "others"
    for q, (s, g, u, r) in enumerate(((-760, -330, 430, 150), (720, -420, 460, 160), (130, -830, 560, 140), (-400, -720, 660, 130), (900, 40, 160, 120), (-900, 150, 130, 120))):
        c = P(s, u, g)
        if np.linalg.norm(c) > 960:
            c = c * 960 / np.linalg.norm(c)
        m = 22
        for i in range(m):
            z = 1 - 2 * (i + 0.5) / m
            a = W.GOLDEN * i + q
            d = S * math.sqrt(1 - z * z) * math.cos(a) + U * z + G * math.sqrt(1 - z * z) * math.sin(a)
            w.rod([c + d * 20, c + d * (r - 14)], 11, 11, r * 0.42, spoke)
            star(w, c + d * r, d, 40, stars, None, turn=i, plates=1, cup=0.3)
        b = P(s * 0.95, land(s * 0.95, g * 0.95), g * 0.95)
        w.rod([p for p in W.resample([c - U * 22, (c + b) / 2 + S * 26 * math.sin(q), b], 38) if 440 < np.linalg.norm(p) < 1112], 26, 24, 37, leaf_)
    w.part = "onion"                                            # nobody is to bring it up
    s, g = 300, 640
    c = P(s, land(s, g) + 84, g)
    T.turned(w, c - U * 90, U, lambda t: (np.interp(t, [0, 0.08, 0.35, 0.6, 0.8, 1], [30, 80, 126, 96, 34, 16]), 250 * t), 16, 11, lambda i, j: spoke if i % 4 == 0 else stars, thick=12)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 250):
            tree(w, foot, 980, 48, spoke, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 250):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-120, 380, 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "above": {"pos": P(430, 940, 480).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "side": {"pos": P(1110, 90, 260).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "below": {"pos": P(-520, -440, 900).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Greenhouse", "membrane": "Hehasnotsaid", "cytoplasm": ("Midnight", "layers"), "sky": "Hehastakenhisshoesoff"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hornet", "Charge"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Beetle", "Time"))]
HIVES = []
