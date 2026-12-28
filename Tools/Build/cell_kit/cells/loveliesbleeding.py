"""One love-lies-bleeding, long red ropes of flowers falling from an arch right down to the ground, and the core behind the curtain.

It is an amaranth, and it is perfectly well.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "loveliesbleeding"
SEED = 3361
NAME = "Nobody Has Died"
DESCRIPTION = "It is called love-lies-bleeding. It is about four feet high and it stands by the back door, and somebody looked at it one morning, in about 1600, before breakfast, and said that. And everybody has gone along with it ever since. It has long red ropes, and they come out of the top and they fall all the way down, and they lie on the path, and they go on a bit. And I grant you that at dusk it does look as if there has been something. But it is a grain. You can make porridge of it. The Aztecs did, they were very fond of it. It is having a perfectly nice time. It has got more flowers than anybody in the street, and it simply has nowhere to put them. Fly in through the curtain, round the light with the ropes going by, and out at the back where it is all stalks. You may get some on you. It is only pollen."
ORIGIN = {
    "maker": "a warm wall, a great deal of manure, and one gloomy gardener",
    "today": "a flora holds its flowers up",
    "needs": "a flora whose flowers are too long for it, so they come down and go along the ground",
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
    w.part = "great ropes"
    for ring, (n, r1, off, top) in enumerate(((13, 640, 0.0, 850), (14, 860, 0.22, 700))):
        for q in range(n):
            a = math.pi / 2 + math.tau * (q + 0.5 + off) / n
            d_ = abs((a - math.pi / 2 + math.pi) % math.tau - math.pi)
            if d_ < (0.42 if ring == 0 else 0.62):
                continue                                        # the curtain is open at the front
            o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
            fall = lambda t: o * (130 + (r1 - 130) * math.sin(math.pi / 2 * min(1, 2.6 * t)) + 26 * math.sin(4 * t + q)) + U * (top + 90 * math.sin(math.pi * min(1, 3 * t)) - (top + 868) * max(0, t - 0.10) / 0.90) + sd * 40 * math.sin(3 * t + 2 * q)
            run = [p for p in W.resample([fall(t) for t in np.linspace(0, 1, 50)], 50) if ok(p)]
            if len(run) < 5:
                continue
            T.stem(w, run, lambda t: (30 + 34 * math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.7) * (1 + 0.20 * math.sin(46 * t + q)), 7, 50, subject, thick=8)
            if ring == 0:                                       # and it goes on a bit
                e = run[-1]; e = P(e @ S, land(e @ S, e @ G) + 62, e @ G)
                more = [e + o * 300 * t + sd * 130 * math.sin(2.6 * t) * (1 if q % 2 else -1) for t in np.linspace(0.12, 1, 14)]
                more = [p for p in W.resample(more, 38) if ok(p) and clear(p, 240)]
                if len(more) > 3:
                    T.stem(w, more, lambda t: 44 - 26 * t, 7, 38, subject, thick=8)
    for q in range(5):
        w.part = "great stalks"
        a = -math.pi / 2 + (q - 2) * 0.40
        o = P(math.cos(a), 0, math.sin(a))
        run = [o * (760 - 640 * t ** 2.6) + U * (-900 + 1830 * math.sin(math.pi / 2 * t) ** 1.05) for t in np.linspace(0, 1, 40)]
        run = [p for p in W.resample(run, 44) if ok(p)]
        T.stem(w, run, lambda t: 46 - 16 * t, 8, 46, second, thick=14)
        w.part = "great leaves"                                 # as big as a tea tray
        for z in range(6):
            p = run[int((0.12 + 0.13 * z) * len(run))]
            h = W.unit(np.cross(U, o) * (1 if z % 2 else -1) + o * 0.5 + U * 0.25)
            us, vs = np.linspace(-1, 1, 6), np.linspace(0, 1, 9)
            nn = W.unit(np.cross(h, np.cross(U, h))); c_ = np.cross(nn, h)
            g = lambda u, v: p + h * (50 + 330 * v) + c_ * u * 118 * math.sin(math.pi * (0.06 + 0.92 * v)) ** 0.8 + nn * (26 * abs(u) - 130 * v * v)
            T.sheet(w, g, us, vs, leaf_, thick=11, skip=lambda i, j: not ok(g(mid(us, i), mid(vs, j))))
    w.part = "great crown"                                      # where they all come out
    T.turned(w, P(0, 880, 0), U, lambda v: (170 * math.cos(math.pi / 2 * 0.95 * v), 130 * v), 13, 5, second, thick=13)
    w.part = "path"
    for i in range(9):
        for j in range(-2, 3):
            s, g_ = j * 128 + (64 if i % 2 else 0), -100 + 120 * i
            p = P(s, land(s, g_) + 34, g_)
            if ok(p) and clear(p, 200):
                w.plate(p, U, G, (116, 20, 106), second)
    w.part = "petals"
    for i in range(130):
        a, r = i * W.GOLDEN, 980 * math.sqrt((i + 0.5) / 130)
        s, g_ = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g_) + 66, g_)
        if ok(p) and clear(p, 220):
            w.plate(p, W.unit(U + 0.4 * T.round_about(U, 3 * i)), T.round_about(U, 2 * i), (26, 12, 30), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great crown", "great ropes")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 40, 1108).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(870, 90, 690).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-200, 740, 790).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-360, -430, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Shehasawarmheart", "membrane": "Theatre", "cytoplasm": ("Sweethearts", "twine"), "sky": "Pleats"}
FLORA = [
    {"species": "Foxglove", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Charge"), ("Butterfly", "Mass"), ("Beetle", "Time"), ("Wisp", "Space"), ("Siskin", "Charge"), ("Hare", "Mass"))]
HIVES = []
