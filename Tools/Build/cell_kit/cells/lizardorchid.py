"""One lizard orchid, whose lip is a lizard, going once and a half round the core with a tail that will not stop, and forty more hanging off the spike behind.

It smells of goat.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "lizardorchid"
SEED = 3307
NAME = "It Smells of Goat"
DESCRIPTION = "It turned up on a golf course. It was by the fourteenth, in the rough, and nobody had planted it, and it was the rarest flower in the county. So they put a rope round it. And people came on a coach. And they got down on their hands and knees, with their glasses on, and what they saw was a stick with lizards on it. There were about forty. They were all head first in a little hood, with their arms out and their legs out, and a great long tail each, twisted like barley sugar, all hanging out over the side. It looked as if they had been trying to get in somewhere and the door had shut. And then the wind went round, and everybody found out about the goat. They were very brave. They all signed the book. Fly in along the big one, from the nose, round the light and round again the way the tail goes, and off at the end. You should be all right if you hold your breath."
ORIGIN = {
    "maker": "a golf course, a dry bank, and a wind that had been past a goat",
    "today": "a flora grows its petals flat, and stops",
    "needs": "a flora with one petal that goes on growing round and round its core for as long as it is left alone",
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
    leaf_, mark, skin = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    # the way it lies: down past us from the top left, under, up the far side, and round again
    def way(t):
        a = math.radians(118) + 1.62 * math.tau * t
        r = 640 + 190 * t - 40 * math.sin(math.pi * t)
        tilt = 0.66 - 0.30 * t
        return S * math.cos(a) * r + U * (math.sin(a) * r * math.cos(tilt)) + G * (math.sin(a) * r * math.sin(tilt) * 1.0 + 170 * math.cos(math.pi * t))
    N = 150
    C_ = [way(t) for t in np.linspace(0, 1, N)]
    T_ = [W.unit(C_[min(N - 1, i + 1)] - C_[max(0, i - 1)]) for i in range(N)]
    O_ = [W.unit(c - t * (c @ t)) for c, t in zip(C_, T_)]       # its back is to the outside
    B_ = [np.cross(t, o) for t, o in zip(T_, O_)]
    def size(t):                                                # a neck, a stomach, hips, and then nothing but tail
        if t < 0.05:
            return 84 + 500 * t
        if t < 0.36:
            return 96 + 62 * math.sin(math.pi * (t - 0.05) / 0.31) ** 0.9
        return 96 * (1 - (t - 0.36) / 0.64) ** 0.72 + 13
    I = lambda t: min(N - 1, max(0, int(round(t * (N - 1)))))
    def skin_at(t, a, m=0.0):
        i = I(t); r = size(t) + m
        return C_[i] + O_[i] * math.sin(a) * r * 0.86 + B_[i] * math.cos(a) * r
    w.part = "great body"
    tt = np.linspace(0.0, 0.37, 27); aa = np.linspace(0, math.tau, 15)
    T.sheet(w, lambda a, t: skin_at(t, a), aa, tt, skin, thick=13, skip=lambda i, j: not ok(skin_at(mid(tt, j), mid(aa, i))))
    w.part = "great tail"                                       # one flat ribbon, twisted like barley sugar
    ts = np.linspace(0.37, 1.0, 76)
    for q in range(len(ts) - 1):
        t = mid(ts, q); i = I(t); r = size(t) * 1.45
        tw = 15.5 * (t - 0.37)
        n_ = W.unit(O_[i] * math.cos(tw) + B_[i] * math.sin(tw))
        p = C_[i]
        L = np.linalg.norm(way(ts[q + 1]) - way(ts[q])) * 0.95
        sd = np.cross(T_[i], n_)
        if ok(p):
            w.plate(p, n_, T_[i], (r * 0.92, 20, L), skin if q % 6 < 4 else mark)
            if q % 2 == 0 and r > 34:
                for z in (-1, 1):
                    if ok(p + sd * z * r * 0.66):
                        w.plate(p + sd * z * (r * 0.46 + 16), n_, T_[i], (18, 26, L * 1.4), mark)
    w.part = "great spots"                                      # pink, all down its back, in twos
    for q in range(13):
        t = 0.045 + 0.024 * q
        for a in (math.pi / 2 - 0.50, math.pi / 2 + 0.50):
            i = I(t); p = skin_at(t, a, 26)
            n_ = W.unit(O_[i] * math.sin(a) + B_[i] * math.cos(a))
            if ok(p):
                w.plate(p, n_, T_[i], (46, 18, 30 + 12 * (q % 2)), mark)
    w.part = "great head"                                       # looking at you
    h0 = C_[0]; d = W.unit(-T_[0] + 0.55 * G); o = W.unit(O_[0] - d * (O_[0] @ d)); b = np.cross(d, o)
    us, vs = np.linspace(0, math.tau, 17), np.linspace(0, 1, 9)
    hd = lambda a, v: h0 + d * (20 + 300 * v) + (b * math.cos(a) * 1.0 + o * math.sin(a) * 0.66) * (100 + 78 * math.sin(math.pi * (0.10 + 0.72 * v)) - 150 * max(0, v - 0.6) ** 1.0)
    T.sheet(w, hd, us, vs, lambda i, j: skin, thick=13, skip=lambda i, j: not ok(hd(mid(us, i), mid(vs, j))) or (j > 5 and 9 < i < 15))
    w.part = "great eyes"
    for z in (-1, 1):
        a = math.pi / 2 - z * 0.86
        c = hd(a, 0.44)
        n_ = W.unit(b * z * 0.75 + o * 0.7 + d * 0.2)
        T.turned(w, c + n_ * 14, n_, lambda v: (44 * math.cos(math.pi / 2 * 0.9 * v), 46 * v), 9, 3, mark, thick=13)
    w.part = "great legs"
    for t, sw in ((0.085, -0.5), (0.315, 0.55)):
        i = I(t)
        for z in (-1, 1):
            b0 = skin_at(t, 0 if z > 0 else math.pi, 0)
            k1 = b0 + B_[i] * z * 130 + T_[i] * sw * 110 + O_[i] * 60
            k2 = k1 + B_[i] * z * 60 + T_[i] * sw * -30 * 1 - O_[i] * 40 + T_[i] * sw * 210
            run = [p for p in W.resample([b0, k1, k2], 29) if ok(p)]
            if len(run) > 3:
                T.stem(w, run, lambda v: 46 - 20 * v, 8, 28, skin, thick=12)
                for y in range(4):
                    e = W.unit(T_[i] * sw + B_[i] * z * (0.9 - 0.6 * y) + 0.05 * O_[i])
                    if ok(k2 + e * 110):
                        w.rod([k2 + e * 24, k2 + e * 112], 15, 14, 42, skin)
    # the spike behind, with everybody else on it
    w.part = "spike"
    spine = [P(330 + 40 * math.sin(3 * t), -880 + 1700 * t, -640 - 60 * math.sin(3 * t)) for t in np.linspace(0, 1, 30)]
    spine = [p * min(1, 1000 / np.linalg.norm(p)) for p in spine]
    spine = [p for p in W.resample(spine, 36) if ok(p)]
    T.stem(w, spine, lambda t: 44 - 26 * t, 8, 35, leaf_, thick=13)
    n = len(spine)
    for q in range(34):
        f_ = 0.30 + 0.68 * q / 34
        p = spine[min(n - 1, int(f_ * n))]
        a = q * W.GOLDEN
        o_ = W.unit(T.round_about(U, a)); k = 0.24 * (1.25 - 0.6 * f_)
        b0 = p + o_ * 66
        if np.linalg.norm(b0 + o_ * 150) > 1090 or not clear(b0, 300) or np.linalg.norm(b0) < 540:
            continue
        s_ = np.cross(U, o_)
        w.part = "hoods"
        for z in (-1, 0, 1):
            w.plate(b0 + (o_ * 90 + s_ * z * 130 + U * (150 - 40 * abs(z))) * k, W.unit(U + 0.8 * s_ * z), o_, (150 * k, 12, 330 * k), leaf_)
        w.part = "lizards"
        w.plate(b0 + (o_ * 330 - U * 20) * k, W.unit(U + 0.3 * o_), W.unit(o_ - 0.3 * U), (130 * k, 34 * k, 360 * k), skin)
        for z in (-1, 1):
            w.plate(b0 + (o_ * 250 + s_ * z * 170 - U * 20) * k, U, W.unit(s_ * z + 0.5 * o_), (50 * k, 26 * k, 190 * k), skin)
        run = [b0 + o_ * (520 + 200 * math.sin(2 * t)) * k + s_ * 60 * k * math.sin(11 * t) - U * (60 + 900 * t) * k for t in np.linspace(0, 1, 9)]
        run = [x for x in W.resample(run, 30) if ok(x)]
        for j, (x, y) in enumerate(zip(run, run[1:])):
            w.plate((x + y) / 2, W.unit(o_ * math.cos(1.1 * j) + s_ * math.sin(1.1 * j)), y - x, (19, 11, 27), skin if j % 4 < 3 else mark)
    w.part = "rope"                                             # so that nobody treads on it
    posts = []
    for q in range(15):
        a = math.tau * q / 15
        s, g = 730 * math.cos(a), 730 * math.sin(a)
        p = P(s, land(s, g) + 30, g)
        if clear(p, 260) and np.linalg.norm(p + U * 150) < 1104:
            w.rod([p, p + U * 150], 24, 24, 48, mark)
            posts.append((q, p + U * 130))
    for (q, a), (r_, b_) in zip(posts, posts[1:]):
        if r_ == q + 1:
            run = [a + (b_ - a) * t - U * 60 * math.sin(math.pi * t) for t in np.linspace(0.08, 0.92, 7)]
            w.rod(run, 13, 13, 42, mark)
    w.part = "grass"
    for i in range(150):
        a, r = i * W.GOLDEN, 1000 * math.sqrt((i + 0.5) / 150)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 34, g)
        if np.linalg.norm(p) < 1090 and clear(p, 270):
            for j in range(3):
                e = W.unit(U + 0.42 * T.round_about(U, math.tau * j / 3 + i))
                w.plate(p + e * 62 + T.round_about(U, math.tau * j / 3 + i) * 8, T.round_about(U, math.tau * j / 3 + i + 1.57), e, (12, 10, 118), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great eyes", "great spots", "great head")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-120, 160, 1100).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(-930, 160, 590).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(340, 880, 590).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(380, -460, 950).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hereisyourtrouble", "membrane": "Dragonhoard", "cytoplasm": ("Suntrap", "even"), "sky": "Wildflowers"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Cassida", "Space"), ("Wisp", "Charge"), ("Ant", "Mass"), ("ViolinBeetle", "Time"), ("Wisp", "Space"))]
HIVES = []
