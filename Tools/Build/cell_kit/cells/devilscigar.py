"""One devil's cigar, a dark leather case that has split into a seven-pointed star with a hiss and let go its smoke, the core sitting in the star.

It does it in Texas, and in Japan, and nowhere in between.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "devilscigar"
SEED = 3347
NAME = "Only in Texas and Japan"
DESCRIPTION = "It is brown, it is about as long as your finger, it stands up out of a dead stump, and it is shut. It looks exactly like a cigar that somebody has put down. And if you happen to be there on the right afternoon it says ssss. And the top goes, and it splits, and it opens out flat into a star, and a puff of smoke comes out. That is all it does. There is no fire. It lives in Texas. It lives in a few counties in Texas, on one sort of elm, and then it does not live anywhere else in the world at all, until you get to Japan. They have the same one. Nobody can explain it. They have both been very polite about it. There is nineteen million years between them, and it still says ssss. Fly in with the smoke, down on to the star, round the light, and off by a point. If you hear it go, do not say anything. Somebody in Japan has just looked up."
ORIGIN = {
    "maker": "a dead cedar elm, a dry October, and a very long memory",
    "today": "a flora lets go of its seeds one at a time, and quietly",
    "needs": "a flora that opens all at once, with a noise, and sends out everything it has in one breath",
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
    ax = W.unit(U + 0.50 * G + 0.10 * S)
    x = W.unit(G - ax * (G @ ax)); y = np.cross(ax, x)
    n = 7
    for q in range(n):
        a0 = math.tau * (q + 0.5) / n
        o = x * math.cos(a0) + y * math.sin(a0); sd = np.cross(ax, o)
        L = 640 + 50 * math.sin(2.3 * q)
        us, vs = np.linspace(-1, 1, 10), np.linspace(0, 1, 17)
        def f(u, v, o=o, sd=sd, L=L):                           # out of the cup, over, and turned down at the point
            r = 440 + L * math.sin(1.32 * v) / math.sin(1.32)
            h = -250 + 330 * math.sin(2.5 * v) - 60 * v
            wd = 205 * (1 - v ** 2.1) ** 0.8 + 6
            return o * r + ax * (h + 40 * u * u * (1 - v)) + sd * u * wd
        w.part = "great star"
        T.sheet(w, f, us, vs, subject, thick=13, skip=lambda i, j, f=f: not ok(f(mid(us, i), mid(vs, j))) or not clear(f(mid(us, i), mid(vs, j)), 210))
        w.part = "great leather"                                # the outside of the case, dark, and cracked across
        g = lambda u, v, f=f: f(u, v) - ax * 54 + o * 8
        T.sheet(w, g, us, vs, lambda i, j: second, thick=13, skip=lambda i, j, g=g: not ok(g(mid(us, i), mid(vs, j))) or (j % 4 == 3 and i % 3 != 1))
        w.part = "great edges"
        for z in (-1, 1):
            run = [f(z, v) + ax * 26 + sd * z * 22 for v in np.linspace(0.12, 0.97, 24)]
            run = [p for p in W.resample(run, 40) if ok(p) and clear(p, 210)]
            if len(run) > 2:
                w.rod(run, 24, 24, 38, leaf_)
    w.part = "great case"                                       # what is still upright of it
    c0 = -ax * 940
    T.turned(w, c0, ax, lambda v: (150 + 330 * v ** 1.6, 620 * v), 26, 12, second, thick=13, skip=lambda i, j: j > 7 and i % 4 == 0)
    w.part = "great smoke"                                      # ssss
    for q in range(9):
        a0 = math.tau * q / 9
        run = []
        for t in np.linspace(0, 1, 40):
            r = 470 + 70 * math.sin(3 * t + q) + 170 * t ** 2
            a = a0 + 2.7 * t + 0.25 * math.sin(6 * t + q)
            p = (x * math.cos(a) + y * math.sin(a)) * r * math.cos(0.9 * t) + U * (60 + 860 * t ** 0.9)
            run.append(p)
        run = [p for p in W.resample(run, 40) if ok(p) and clear(p, 260)]
        for k, p in enumerate(run[1:-1], 1):                    # in puffs, getting bigger
            d = W.unit(run[k + 1] - run[k - 1]); t = k / len(run)
            nn = W.unit(p - d * (p @ d))
            if k % 5 != 4:
                w.plate(p, nn, d, (22 + 50 * t, 14, 34), second)
    w.part = "log"                                              # an elm that has finished
    lx = W.unit(S + 0.12 * G); c = P(0, -950, -120)
    aa, vv = np.linspace(0, math.tau, 19), np.linspace(-1, 1, 25)
    h = lambda a, v: c + lx * v * 760 + (U * math.sin(a) + np.cross(lx, U) * math.cos(a)) * (170 + 14 * math.sin(4 * a + 5 * v))
    T.sheet(w, h, aa, vv, second, thick=12, skip=lambda i, j: not ok(h(mid(aa, i), mid(vv, j))))
    for q, (s, g_, k, op) in enumerate(((-760, -260, 0.24, 1), (760, -250, 0.22, 0), (-820, 300, 0.2, 1), (840, 260, 0.2, 0), (-260, -860, 0.28, 0), (300, -850, 0.26, 1), (0, -930, 0.3, 0))):
        lo = land(s, g_); c = P(s, lo + 60, g_); e = W.unit(U - 0.12 * W.unit(P(s, 0, g_)))
        if not clear(c, 340):
            continue
        w.part = "cigars"                                       # any minute now
        T.turned(w, c, e, lambda v, k=k: ((190 + 210 * math.sin(math.pi * min(1, 0.05 + 0.9 * v))) * k * (1 if v < 0.95 else 0.6), 1500 * k * v), 10, 8, second, thick=11)
        tp = c + e * (1500 * k + 10)
        for j in range(6):
            o = T.round_about(e, math.tau * j / 6 + q)
            dr = W.unit(o + (0.1 if op else 1.6) * e)
            if ok(tp + o * 40 + dr * 480 * k):
                T.leaf(w, tp + o * 42, dr, e, 480 * k, 190 * k, subject, fold=0.15, thick=11)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great edges", "great star")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 460, 1015).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(880, 360, 570).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-480, 900, 400).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-380, -300, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Caps", "membrane": "Firestation", "cytoplasm": ("Cinders", "streams"), "sky": "Upwelling"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.45},
    {"species": "LanternCap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Charge"), ("Ant", "Time"), ("Wisp", "Space"), ("Echidna", "Space"), ("Wisp", "Mass"), ("Kabuto", "Time"))]
HIVES = []
