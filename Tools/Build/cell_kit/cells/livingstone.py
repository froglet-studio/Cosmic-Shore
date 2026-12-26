"""One living stone, two fat leaves like halves of a pebble with the core in the crack between them, and a daisy coming up out of it.

Everything else here is a stone. Probably.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "livingstone"
SEED = 2897
NAME = "That Was Not a Stone"
DESCRIPTION = "You have just stepped over it. Do not look round, it will be unbearable. It has two leaves and no stalk and no branches, and it has painted itself the exact brown of the pebbles on either side, cracks and all, and it has been sitting here for forty years going, nothing, nobody, only us stones. It is extremely good at it. Goats have stood on it. And then one afternoon in the autumn it cannot stand it any longer, and it splits down the middle, and up comes a great big shining daisy, hello. And by four o'clock it has gone in again and is saying nothing. Fly in down the crack, round the core, up past the daisy, and see how many of the others you can catch."
ORIGIN = {
    "maker": "a desert with a great many stones, and a great many goats",
    "today": "every prism can be read for what it is",
    "needs": "a flora that wears the shape and the colour of the ground beside it until it flowers",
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


def stones(w, c, k, up, x, win, rind, big=True):
    """Two halves of a pebble with a crack between them along `x`: outside, painted top, and the inner faces, hollowed for the core."""
    y = np.cross(up, x)
    ok = (lambda p: 450 < np.linalg.norm(p) < 1106 and clear(p, 180)) if big else (lambda p: np.linalg.norm(p) < 1106)
    part = w.part
    for z in (-1, 1):
        def edge(a, z=z):                                       # the lip of the crack
            return x * 700 * math.sin(a) + y * z * (200 + 230 * math.cos(a)) + up * (430 + 40 * math.cos(a))
        def out(a, t, z=z):
            o = x * 770 * math.sin(a) + y * z * (60 + 850 * math.cos(a))
            b = -1.05 + 1.35 * t
            return o * math.cos(b) ** 0.55 + up * (60 + 420 * math.sin(b))
        def top(a, t, z=z):
            p, q = out(a, 1.0), edge(a)
            return p * (1 - t) + q * t + up * 95 * math.sin(math.pi * t) ** 0.8
        def face(a, t, z=z):                                    # down from the lip and out round the core
            h = 430 + 40 * math.cos(a) - 830 * t
            g = 700 * math.sin(a) * (1 - 0.10 * t)
            gap = max(200 + 230 * math.cos(a), math.sqrt(max(0.0, 505 ** 2 - h * h - g * g)))
            return x * g + y * z * gap + up * h
        na, no, nt, nf = (28, 9, 9, 17) if big else (9, 3, 4, 3)
        A = np.linspace(-1.50, 1.50, na + 1)
        mott = lambda a, t: math.sin(5.1 * a + 2.0 * z) + math.sin(3.7 * a - 6.5 * t + z) + 0.8 * math.sin(11 * a + 9 * t)
        for name, f, m in (("sides", out, no), ("tops", top, nt), ("faces", face, nf)):
            if name == "faces" and not big:
                continue
            V = np.linspace(0, 1, m + 1)
            w.part = part + " " + name
            dom = (lambda i, j, V=V: win if 0 < j < nt - 1 and mott((A[i] + A[i + 1]) / 2, V[j]) > 0.35 else rind) if name == "tops" else (win if name == "faces" else rind)
            T.sheet(w, lambda a, t, f=f: c + f(a, t) * k, A, V, dom, thick=13 if big else 11,
                    skip=lambda i, j, f=f, V=V: not ok(c + f((A[i] + A[i + 1]) / 2, (V[j] + V[j + 1]) / 2) * k))
    w.part = part


def daisy(w, c, d, R, n, white, eye, step=34):
    """A daisy of very many thin petals, in two rows, the outer lower."""
    x = T.round_about(d, 0.3); y = np.cross(d, x)
    part = w.part
    w.part = part + " petals"
    for r in range(2):
        for q in range(n):
            a = math.tau * (q + 0.5 * r) / n
            o = x * math.cos(a) + y * math.sin(a)
            L = R * (1.0 - 0.16 * r)
            pts = [c + o * (0.24 * R + (L - 0.24 * R) * t) + d * R * ((0.05 + 0.20 * r) * math.sin(math.pi * 0.62 * t) + 0.09 * r) for t in np.linspace(0, 1, 6)]
            pts = [p for p in pts if 452 < np.linalg.norm(p) < 1106 and clear(p, 200)]
            if len(pts) > 2:
                w.rod(pts, max(11, R * 0.085), 10, step, white, normal=d)
    w.part = part + " eyes"
    T.turned(w, c + d * 0.03 * R, d, lambda v: (0.20 * R * math.cos(math.pi / 2 * v) ** 0.6 + 2, 0.12 * R * v), 9, 3, eye, thick=11)
    w.part = part


def build(w):
    leaf_, white, rind = W.TEAMS
    up = W.unit(U * 0.99 + S * 0.08)
    x = W.unit(G - up * (G @ up) - S * 0.10); x = W.unit(x - up * (x @ up))
    w.part = "great"
    stones(w, U * 0, 1.0, up, x, white, rind)
    w.part = "great daisy"                                      # hello
    d = W.unit(up * 0.55 + 0.84 * x)
    c = up * 770 - x * 150
    daisy(w, c, d, 400, 26, white, leaf_)
    w.part = "neck"
    T.stem(w, [up * 460 - x * 230, up * 600 - x * 260, c - d * 30], lambda t: 40, 7, 34, leaf_, thick=12)
    w.part = "others"                                           # you can count them, if you are quick
    for q, (s, g, k, op) in enumerate(((-560, 610, 0.13, 1), (610, 560, 0.12, 0), (-850, 240, 0.15, 0), (850, 170, 0.15, 1), (-640, -470, 0.17, 0), (690, -500, 0.16, 0), (-270, -800, 0.16, 1), (330, -820, 0.15, 0), (150, 760, 0.10, 0))):
        b = P(s, land(s, g), g)
        c = b + U * 420 * k
        if not clear(c, 270) or np.linalg.norm(c) < 560:
            continue
        x2 = T.round_about(U, 1.3 * q)
        stones(w, c, k, U, x2, white, rind, big=False)
        if op:
            w.part = "small daisies"
            daisy(w, c + U * (560 * k + 34), W.unit(U + 0.3 * x2), 105, 13, white, leaf_, step=36)
            w.part = "others"
    w.part = "pebbles"                                          # and these are stones
    for q in range(64):
        a = 2.39996 * q + 0.7
        r = 400 + 570 * ((0.618 * q + 0.2) % 1) ** 0.7
        s, g = r * math.cos(a), r * math.sin(a)
        R = 34 + 46 * ((0.7548 * q) % 1) ** 2
        c = P(s, land(s, g) + R * 0.42, g)
        if not clear(c, 220) or np.linalg.norm(c) < 520 or np.linalg.norm(c) > 1060:
            continue
        k = 1 + 0.5 * ((0.37 * q) % 1)
        T.turned(w, c - U * R * 0.62, U, lambda v: (R * k * math.sin(math.pi * (0.10 + 0.82 * v)) ** 0.8, R * 1.24 * v), 9, 5, leaf_ if q % 3 else rind, thick=11, flute=lambda a, q=q: 1 + 0.12 * math.sin(2 * a + q) + 0.06 * math.sin(5 * a))
    w.part = "boulders"
    for q, (s, g, R) in enumerate(((-740, -270, 120), (750, -300, 125), (-90, -800, 130), (470, -660, 95), (-500, -650, 100))):
        c = P(s, land(s, g) + R * 0.5, g)
        if clear(c, 380):
            T.turned(w, c - U * R * 0.70, U, lambda v: (R * 1.15 * math.sin(math.pi * (0.10 + 0.84 * v)) ** 0.75, R * 1.5 * v), 17, 9, leaf_, thick=12,
                     flute=lambda a, q=q: 1 + 0.13 * math.sin(2 * a + 2 * q) + 0.05 * math.sin(7 * a + q),
                     skip=lambda i, j, R=R, c=c: np.linalg.norm(c + U * R * (1.5 * j / 9 - 0.70)) > 1085)   # what is under the ground stays there
    w.part = "goat"                                             # tracks, across the top and off again
    for q in range(9):
        c = P(-760 + 120 * q, 0, 780 - 44 * q)
        c = c + U * (land(c @ S, c @ G) + 24)
        if clear(c, 230) and 480 < np.linalg.norm(c) < 1080:
            for z in (-1, 1):
                w.plate(c + S * z * 11 + G * 16 * (q % 2), U, W.unit(G * -0.35 + S), (15, 10, 38), white)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-110, 330, 1080).tolist(), "target": P(0, 90, 0).tolist(), "fov": 122},
    "side": {"pos": P(960, 420, 480).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 960, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -200, 1060).tolist(), "target": P(0, 110, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Shattered", "membrane": "Fronds", "cytoplasm": ("Grain", "layers"), "sky": "Shallows"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Ant", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"), ("Ant", "Charge"), ("Wisp", "Time"))]
HIVES = []
