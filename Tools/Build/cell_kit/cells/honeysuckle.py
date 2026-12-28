"""Honeysuckle, a ring of long trumpets that all start at the core and blow outwards, one lip up and one lip down.

It does its best work after everybody has gone to bed.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "honeysuckle"
SEED = 2683
NAME = "Mostly After Dark"
DESCRIPTION = "All day it is only a tangle on a fence. Then somebody puts the lights out and it opens a dozen trumpets, white ones for tonight and yellow ones for last night, and it leaves a smell on the air that you can lean on. It is not meant for you. It is meant for a big soft moth with a tongue as long as itself, that has been asleep on a gatepost since five this morning and can smell it from the far side of the hill. The honey is right at the bottom. Fly in at any trumpet, over the lip that is let down for a doorstep, along the tube to the core, and out by another."
ORIGIN = {
    "maker": "a hedge, a lane, and somebody walking home slowly",
    "today": "every way in to the core of a cell is about as good as the next",
    "needs": "a flora whose tubes open at night and lead right in to the core, with the sweetest at the bottom of the longest",
}
U = W.unit(np.array([-0.05, 0.99, 0.04]))
G = W.unit(np.array([-0.71, -0.03, 0.7]) - U * (np.array([-0.71, -0.03, 0.7]) @ U))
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


def horn(w, d, bend, R, dom, lip, stamen, spin):
    """One trumpet from the core out along d, bending over towards bend, wide enough to fly in."""
    ok = lambda p: 432 < np.linalg.norm(p) < 1116
    bend = W.unit(bend - d * (bend @ d))
    mid = lambda t: d * (440 + (R - 440) * t) + bend * 150 * t * t
    def frame(t):
        a = W.unit(d * (R - 440) + bend * 300 * t)
        y = W.unit(bend - a * (bend @ a))
        return a, np.cross(y, a), y
    rad = lambda t: float(np.interp(t, [0, 0.15, 0.55, 0.85, 1], [82, 74, 96, 138, 176]))
    part = w.part
    w.part = part + " tube"
    def f(u, t):
        a, x, y = frame(t)
        return mid(t) + (x * math.cos(u) + y * math.sin(u)) * rad(t)
    UU = np.linspace(0, math.tau, 13)
    T.sheet(w, f, UU, np.linspace(0, 1, 12), dom, thick=12, skip=lambda i, j: not ok(f(UU[i], (j + 0.5) / 11)) or not clear(f(UU[i], (j + 0.5) / 11), 170))
    a, x, y = frame(1.0)
    e0 = mid(1.0)
    w.part = part + " lips"
    for up, cnt, half in ((1, 4, 1.25), (-1, 1, 0.42)):         # four fingers up, and one let down
        for q in range(cnt):
            c = up * math.pi / 2 + (0 if cnt == 1 else (q - 1.5) * 0.56)
            h2 = half if cnt == 1 else 0.25
            def g(v, t, c=c, h2=h2, up=up):
                u = c + v * h2 * (1 - 0.45 * t)
                o = x * math.cos(u) + y * math.sin(u)
                L = 190 if up > 0 else 250
                ang = (1.0 if up > 0 else 1.9) * t              # it curls back
                k = L / max(0.3, (1.0 if up > 0 else 1.9))
                return e0 + o * (176 + k * (1 - math.cos(ang))) + a * (k * math.sin(ang)) + a * 13
            nv = 4 if cnt > 1 else 5
            T.sheet(w, g, np.linspace(-1, 1, nv), np.linspace(0, 1, 6), lip, thick=11,
                    skip=lambda i, j, g=g, nv=nv: not ok(g(-1 + 2 * (i + 0.5) / (nv - 1), (j + 0.5) / 5)) or not clear(g(0, (j + 0.5) / 5), 190))
    w.part = part + " stamens"
    for q in range(6):
        u = math.tau * q / 6 + spin
        o = x * math.cos(u) + y * math.sin(u)
        L = 330 if q else 400                                   # and one of them is not a stamen, and is longer
        pts = [mid(0.72) + o * 34, e0 + o * 60, e0 + a * L * 0.5 + o * 110 + y * 40, e0 + a * L * 0.72 + o * 150 + y * 110]
        pts = [p for p in W.resample(pts, 34) if ok(p) and clear(p, 200)]
        if len(pts) > 2:
            w.rod(pts, 11, 11, 33, stamen)
            n = W.unit(pts[-1] - pts[-2])
            w.plate(pts[-1] + n * 22, T.round_about(n, 0), np.cross(n, T.round_about(n, 0)), (18, 14, 50) if q else (28, 28, 28), stamen)
    w.part = part


def build(w):
    leaf_, last_night, tonight = W.TEAMS
    w.part = "ring"
    n = 15
    for q in range(n):                                          # a crown of them, tipped up and out
        z = (0.10, 0.52, -0.30)[q % 3]
        a = math.tau * q / n + 0.21
        d = W.unit(S * math.cos(a) + G * math.sin(a) + U * z)
        R = 800 + 30 * math.sin(2.2 * q)
        horn(w, d, U, R, tonight if q % 5 < 3 else last_night, tonight if q % 5 < 3 else last_night, leaf_ if q % 5 < 3 else tonight, 0.4 * q)
    w.part = "buds"                                             # tomorrow, and the night after
    for q in range(9):
        a = W.GOLDEN * q
        d = W.unit(U + 0.52 * (S * math.cos(a) + G * math.sin(a)) * math.sqrt((q + 0.5) / 9))
        o = T.round_about(d, q)
        T.turned(w, d * 440, W.unit(d + 0.10 * o), lambda t: (np.interp(t, [0, 0.5, 0.82, 1], [30, 34, 52, 10]), 330 * t + 30 * math.sin(q) * t), 9, 9, tonight if q % 2 else last_night, thick=11)
    w.part = "plate"                                            # the last pair of leaves has grown together round the stalk, like a ruff
    def ruff(a, t):
        r = 440 + 330 * t * (1 + 0.22 * math.cos(2 * a))
        return (S * math.cos(a) + G * math.sin(a)) * r * math.sin(2.35) + U * r * math.cos(2.35) + U * 80 * t * t
    A = np.linspace(0, math.tau, 41)
    T.sheet(w, ruff, A, np.linspace(0, 1, 7), leaf_, thick=12, skip=lambda i, j: not 440 < np.linalg.norm(ruff((A[i] + A[i + 1]) / 2, (j + 0.5) / 6)) < 1110 or not clear(ruff(A[i], (j + 0.5) / 6), 190))
    w.part = "vine"                                             # it only ever goes round clockwise
    post = [P(-300, land(-300, -760), -760), P(-120, -160, -960), P(60, 380, -900), P(160, 800, -640)]
    line = [p for p in W.resample(post, 34) if 620 < np.linalg.norm(p) < 1085]
    T.stem(w, line, lambda t: 54 - 14 * t, 6, 33, last_night, thick=13)
    root = P(120, land(120, -420), -420)
    for e in range(2):
        pts = []
        for i, p in enumerate(line):
            d = W.unit(line[min(i + 1, len(line) - 1)] - line[max(0, i - 1)])
            x = T.round_about(d, 0)
            y = np.cross(d, x)
            a = 0.42 * i + math.pi * e
            pts.append(p + (x * math.cos(a) + y * math.sin(a)) * 92)
        pts = [p for p in W.resample(pts, 32) if 560 < np.linalg.norm(p) < 1108]
        w.rod(pts, 19, 18, 31, leaf_)
        for i in range(3, len(pts) - 1, 5):
            d = W.unit(pts[i + 1] - pts[i])
            for s in (-1, 1):
                o = T.round_about(d, 0.9 * i) * s
                if clear(pts[i] + o * 90, 230):
                    T.leaf(w, pts[i] + o * 16, W.unit(o + 0.3 * d), d, 130, 74, leaf_, fold=0.14, thick=11)
    w.rod([p for p in W.resample([-U * 470, (-U * 470 + root) / 2 - G * 60, root], 32) if np.linalg.norm(p) < 1110], 30, 28, 31, leaf_)
    w.part = "moth"                                             # it has been asleep on a gatepost
    c = P(-560, 560, 560)
    c = c * (985 / np.linalg.norm(c))
    if clear(c, 300):
        d = W.unit(-c + 0.2 * U)
        x = W.unit(np.cross(d, U)); y = np.cross(x, d)
        T.turned(w, c - d * 110, d, lambda t: (np.interp(t, [0, 0.45, 0.8, 1], [8, 44, 48, 24]), 200 * t), 10, 8, last_night, thick=11)
        for e in (-1, 1):
            for fore in (0, 1):
                T.leaf(w, c + x * e * 40 + d * (24 if fore else -26), W.unit(x * e + d * (0.35 if fore else -0.55) + y * 0.42), y, 250 if fore else 150, 84, tonight if fore else last_night, fold=0.05, thick=11)
        pts = [p for p in W.resample([c + d * 100, c + d * 190 - y * 40, c + d * 300 - y * 10], 28)]
        w.rod(pts, 10, 10, 27, leaf_)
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
    "whole": {"pos": P(-440, -260, 1010).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "above": {"pos": P(330, 1010, 330).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "side": {"pos": P(1080, 210, 380).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "front": {"pos": P(110, 330, 1090).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Onemanband", "membrane": "Hivehall", "cytoplasm": ("Picnicthief", "layers"), "sky": "Wildflowers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hummingbird", "Time"), ("Beetle", "Time"))]
HIVES = []
