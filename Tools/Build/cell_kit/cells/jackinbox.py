"""A jack-in-the-box left in a wood with its lid up, and the core half way up the spring.

It jumped out once, to tremendous effect. Nobody was there. It has decided to hold the pose.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "jackinbox"
SEED = 1801
NAME = "Surprise"
DESCRIPTION = "It had been wound, and it had waited, and one night the catch went by itself. Out came the whole performance, hat, bells and grin, in the middle of a wood, to nobody. It is still sure that somebody is about to scream. Be kind. Fly down inside the spring, round the core, and out between two of the coils, then go up and look it in the face."
ORIGIN = {
    "maker": "a toymaker who did not like children to be bored",
    "today": "a cell shows a pilot everything it has at once",
    "needs": "a dead fauna on a spring, that stays shut until a pilot has gone past it",
}
U = W.unit(np.array([0.06, 0.99, -0.06]))
G = W.unit(np.array([0.72, -0.02, 0.69]) - U * (np.array([0.72, -0.02, 0.69]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 885.0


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
    leaf_, paint, gilt = W.TEAMS
    B, LO, HI = 455, -880, -560
    w.part = "box"                                              # four painted sides, lozenges on each
    n, m = 14, 5
    for o, x in ((G, S), (-G, S), (S, G), (-S, G)):
        for i in range(n):
            for j in range(m):
                s, u = B * (2 * (i + 0.5) / n - 1), LO + (HI - LO) * (j + 0.5) / m
                loz = abs((i + 0.5) % (n / 3) - n / 6) / (n / 6) + abs(j - 2) / 2.6 < 0.86
                w.plate(o * B + x * s + U * u, o, U, (2 * B / n * 0.95, 13, (HI - LO) / m * 0.95), gilt if loz else paint)
        for u in (LO - 6, HI + 10):
            for i in range(12):
                w.plate(o * (B + 16) + x * B * (2 * (i + 0.5) / 12 - 1) + U * u, o, x, (30, 22, 2 * B / 12 * 0.95), gilt)
    w.part = "lid"                                              # thrown back behind it
    hinge = P(0, HI + 26, -B - 24)
    d = W.unit(U * 0.90 - G * 0.44)
    nn = W.unit(np.cross(S, d))
    for i in range(n):
        for j in range(8):
            s, v = B * (2 * (i + 0.5) / n - 1), 34 + 72 * (j + 0.5)
            loz = abs(s) / (B * 0.62) + abs(v - 322) / 230 < 1
            p = hinge + d * v + S * s
            if np.linalg.norm(p) < 1140:
                w.plate(p, nn, d, (2 * B / n * 0.95, 13, 68), gilt if loz else paint)
    for z in (-1, 0, 1):
        w.rod([hinge + S * (z * 300 + v) for v in np.linspace(-50, 50, 4)], 30, 30, 32, gilt)
    w.part = "crank"
    T.turned(w, P(-B - 14, -720, 0), -S, lambda t: (56 - 20 * t, 60 * t), 12, 2, gilt, thick=14)
    w.rod([P(-B - 80, -720, 0), P(-B - 92, -640, 60), P(-B - 92, -560, 120)], 28, 22, 44, gilt)
    T.stem(w, [P(-B - 92 - v, -550, 126) for v in np.linspace(8, 150, 4)], lambda t: 26 + 14 * math.sin(math.pi * t), 9, 38, paint, thick=13)
    w.part = "spring"
    turns = 4.5
    h = lambda t: P(math.cos(math.tau * turns * t + 0.6), 0, math.sin(math.tau * turns * t + 0.6)) * (505 - 150 * max(0, (t - 0.80) / 0.20)) + U * (-600 + 1090 * t) + S * 24 * math.sin(math.pi * t)
    T.stem(w, [h(t) for t in np.linspace(0, 1, 190)], lambda t: 41, 8, 54, gilt, thick=13)
    # the one who lives in it
    w.part = "ruff"
    for lay in range(2):
        k_ = 46
        for k in range(k_):
            a = math.tau * k / k_
            o = P(math.cos(a), 0, math.sin(a))
            up = math.sin(9 * a + lay * 2) * 34
            w.plate(P(0, 520 + 54 * lay, 0) + o * (300 - 60 * lay) + U * up, W.unit(U + np.cross(U, o) * 0.8 * math.cos(9 * a + lay * 2)), o, (math.tau * 270 / k_ * 0.72, 14, 176 - 40 * lay), leaf_)
    w.part = "head"
    H, R = P(20, 770, 30), 205
    def skull(v, a):
        b = math.pi * v
        return H + U * math.cos(b) * R * 0.98 + (S * math.cos(a) + G * math.sin(a)) * math.sin(b) * R
    T.sheet(w, skull, np.linspace(0.06, 0.92, 12), np.linspace(0, math.tau, 25), gilt, thick=10)
    w.part = "face"
    T.turned(w, H + G * (R + 2) + U * -6, G, lambda t: (46 * math.sin(math.pi * (0.12 + 0.84 * t)), 78 * t), 12, 4, paint, thick=14)
    for z in (-1, 1):
        e = W.unit(G + S * z * 0.42 + U * 0.30)
        c = H + e * (R + 20)
        w.ring(c, e, 34, 18, 16, 12, leaf_)
        w.plate(c, e, U, (20, 20, 40), paint)
        w.rod([H + W.unit(G + S * z * (0.24 + 0.36 * t) + U * (0.62 + 0.16 * math.sin(math.pi * t))) * (R + 18) for t in np.linspace(0, 1, 4)], 16, 16, 24, paint)
        e = W.unit(G * 0.8 + S * z * 0.72 - U * 0.16)
        w.ring(H + e * (R + 14), e, 24, 24, 14, 9, paint, face="axis")
    for k in range(15):                                         # a very wide grin, with teeth
        t = -1 + 2 * k / 14
        q = W.unit(G + S * 0.62 * t + U * (-0.52 + 0.30 * t * t))
        w.plate(H + q * (R + 20), q, W.unit(np.cross(q, S)), (15, 17, 40 * (1.05 - 0.5 * t * t)), leaf_ if k % 2 else paint)
    w.part = "hat"                                              # three horns with a bell on each
    for a0, L, fall in ((0.05, 560, 1.0), (math.pi - 0.15, 540, 1.1), (-math.pi / 2, 470, 0.8)):
        o = P(math.cos(a0), 0, math.sin(a0))
        f = lambda t: H + U * (R * 0.52 + 300 * t - fall * 470 * t * t) + o * (74 + 0.80 * L * t)
        pts = [q for q in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(q) < 1105]
        T.stem(w, pts, lambda t: 118 * (1 - t) ** 0.8 + 16, 11, 46, lambda k, i: paint if k % 2 else leaf_, thick=13)
        T.turned(w, pts[-1] - U * 22, -U, lambda t: (48 * math.sin(math.pi * (0.12 + 0.82 * t)), 92 * t), 12, 5, gilt, thick=14)
    w.part = "arms"
    for z in (-1, 1):
        pts = [P(z * 190, 520, 70), P(z * 400, 420, 210), P(z * 640, 420, 260), P(z * 800, 560, 270)]
        T.stem(w, W.resample(pts, 44), lambda t: 56 + 34 * t ** 3, 10, 46, lambda k, i: paint if (k + i) % 2 else gilt, thick=13)
        c, up = pts[-1] + P(z * 20, 34, 0), W.unit(P(z * 0.5, 0.86, 0.1))
        for q in range(5):                                      # white gloves, flung open
            o = W.unit(up + W.unit(np.cross(up, G)) * (q - 2) * 0.55)
            T.stem(w, [c + o * v for v in np.linspace(24, 150 - 14 * abs(q - 2), 4)], lambda t: 25 - 5 * t, 7, 36, leaf_, thick=13)
    w.part = "wood"
    for q in range(17):
        a = math.tau * q / 17 + 0.12 * math.sin(3 * q)
        r = 985 - 90 * (q % 3 == 1)
        foot = P(r * math.cos(a), 0, r * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 420) for v in (0, 250, 500)):
            fir(w, foot, 520 + 130 * math.sin(2 * q), 150, leaf_, 7, 9, None)
    w.part = "ground"
    floor(w, leaf_, 540, 0.4)
    w.part = "ferns"
    for k in range(20):
        a_ = 2.4 * k + 0.8
        r = 720 + 50 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(230, 60, 1110).tolist(), "target": P(0, 60, 0).tolist(), "fov": 114},
    "face": {"pos": P(-330, 660, 900).tolist(), "target": P(0, 380, 0).tolist(), "fov": 108},
    "crank": {"pos": P(-1010, -180, 400).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "behind": {"pos": P(700, 260, -820).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Jackinthebox", "membrane": "Toyshop", "cytoplasm": ("Bounce", "fountain"), "sky": "Hewastoldawallaby"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Wisp", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("TreeFrog", "Time"))]
HIVES = []
