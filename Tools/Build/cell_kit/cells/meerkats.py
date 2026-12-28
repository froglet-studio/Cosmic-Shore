"""Six meerkats up on their back legs round the core, each looking a different way.

They stand with their backs to it, because it is what they are guarding. One of them has seen you.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "meerkats"
SEED = 409
NAME = "Somebody's Coming"
DESCRIPTION = "Six meerkats stand round the core with their backs to it, and every one is watching a different piece of sky. Fly between them, up a striped back to the ears, and down through the burrows they came out of."
PARTS = {"nucleus": "Safarijeep", "membrane": "Astride", "cytoplasm": ("Tracks", "streams"), "sky": "Sentries"}
ORIGIN = {
    "maker": "a living family, taking turns, though nobody will admit whose turn it is",
    "today": "a creature learns that a hunter is near by being bitten",
    "needs": "a sentry: one of a group that stands up and watches while the rest feed, and whose alarm sends all of them down their holes at once",
}
Y = W.unit(np.array([0.04, 0.99, 0.03]))
Z = W.unit(np.array([-0.20, 0.0, 0.98]) - Y * (np.array([-0.20, 0.0, 0.98]) @ Y))      # toward the open side
X = np.cross(Y, Z)
COAT, MARK, SAND = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def sentry(w, a, k, gaze, tilt, seed):
    """At angle `a` round the core from the front, `k` tall, with its head turned by `gaze` from straight out and lifted by `tilt`."""
    out = X * math.sin(a) + Z * math.cos(a)
    side = np.cross(Y, out)
    foot = -math.sqrt(1095 ** 2 - 760 ** 2)
    p = lambda r, y, s=0.0: out * r + Y * (foot + y * k) + side * s * k
    fur = lambda part, body, rows, pane, dom, long=1.5, along=1, out_=0.13, sd=0: (setattr(w, "part", part), B.tufts(w, body, rows, max(24, pane * k), dom, along=along, out=out_, long=long, thick=11, seed=seed + sd))
    stripe = lambda s, f, i, q: MARK if abs(f) > 1.55 and i % 3 == 0 and s < 0.72 else W.BLUE if abs(f) < 0.75 and (i + q) % 5 == 0 else COAT      # bars across the back only
    trunk = B.Body(B.path(B.bezier([p(720, 170), p(690, 380), p(790, 640), p(745, 900)], 50)), [(0, 120 * k), (0.25, 158 * k), (0.6, 112 * k), (0.85, 116 * k), (1, 74 * k)], [(0, 110 * k), (0.25, 150 * k), (0.6, 104 * k), (0.85, 104 * k), (1, 74 * k)], back=out)
    look = W.unit(W.unit(out * math.cos(gaze) + side * math.sin(gaze)) * math.cos(tilt) + Y * math.sin(tilt))
    up = W.unit(Y - look * (Y @ look))
    s_ = np.cross(up, look)
    c = p(745, 990)
    skull = B.Body(B.path([c - look * 92 * k, c, c + look * 96 * k], 20), [(0, 76 * k), (0.45, 126 * k), (1, 72 * k)], [(0, 72 * k), (0.45, 110 * k), (1, 58 * k)], back=up)
    for m in (-1, 1):
        w.part = "eye"
        q = skull.at(0.76, m * 0.98, 7)
        o = W.unit(skull.out(0.76, m * 0.98) + look * 0.8)
        w.plate(q + o * 22 * k, o, up, (22 * k + 3, 11, 22 * k + 3), W.BLUE)
        w.ring(q + o * 11 * k, o, 24 * k + 3, 17, 13, 8, SAND, face="axis")
        for i, r in enumerate((45, 60)):                                     # the dark patch
            w.ring(q + o * (3 - 9 * i) * k, W.unit(o + look * 0.1), r * k, 18 * k + 2, 13, 11 + 4 * i, MARK, face="axis")
        w.part = "ear"
        q = skull.at(0.26, m * 1.22, 4)
        o = W.unit(s_ * m + up * 0.35)
        for i in range(2):
            for j in range(5):
                b = (j - 2) * 0.62
                d = o * math.cos(b) + up * math.sin(b)
                w.plate(q + o * 12 * k + d * (22 + 24 * i) * k, W.unit(look + d * 0.1), d, ((22 + 24 * i) * 0.58 * k, 13, 22 * k), MARK)
    w.part = "snout"
    tip = c + look * 92 * k - up * 14 * k
    for i in range(5):
        r = (62 - 9.5 * i) * k
        n = 8 if i < 3 else 6
        w.ring(tip + look * (8 + 17 * i) * k - up * 2.5 * i * k, look, r, 17 * k, 13, n, COAT)
    w.part = "nose"
    w.plate(tip + look * 100 * k - up * 4 * k, W.unit(look + up * 0.3), s_, (26 * k, 18, 36 * k), MARK)
    fur("head", skull, 8, 27, lambda s, f, i, q: COAT, long=1.35, along=-1, sd=3)
    for m in (-1, 1):
        arm = B.Body(B.path(B.bezier([p(790, 830, m * 92), p(850, 700, m * 150), p(880, 580, m * 120), p(910, 640, m * 44)], 30)), [(0, 58 * k), (0.5, 40 * k), (1, 30 * k)])
        w.part = "paw"
        e = arm.path(1.0)
        for j in range(4):
            r0 = e + side * (j - 1.5) * 17 * k
            w.rod([hold(r0 + out * 4 - Y * L * k + out * 0.10 * L, 474, 1100) for L in (4, 30, 56)], 15, 17, 25 * k, MARK, normal=out)
        fur("arm", arm, 11, 24, lambda s, f, i, q: COAT, sd=5 + m)
        thigh = B.Body(B.path(B.bezier([p(720, 330, m * 96), p(800, 300, m * 165), p(800, 150, m * 140), p(730, 60, m * 122)], 30)), [(0, 90 * k), (0.4, 98 * k), (1, 44 * k)])
        fur("leg", thigh, 9, 29, lambda s, f, i, q: COAT, sd=8 + m)
        w.part = "foot"
        for j in range(4):
            r0 = p(720, 22, m * 122 + (j - 1.5) * 24)
            w.rod([hold(r0 + out * L * k, 600, 1112) for L in np.linspace(0, 190, 6)], 21 * k, 26, 36 * k, W.BLUE if j in (1, 2) else COAT, normal=Y)
    fur("coat", trunk, 22, 31, stripe, sd=1)
    tail = B.Body(B.path(np.array([hold(q, 500, 1085) for q in B.bezier([p(630, 170), p(500, 60), p(430, 20, 130), p(430, 10, 330)], 40)])), [(0, 48 * k), (0.8, 24 * k), (1, 18 * k)])
    fur("tail", tail, 14, 24, lambda s, f, i, q: MARK if s > 0.78 else COAT, sd=12)
    w.sow(trunk.at(0.5, 0, 14), trunk.out(0.5, 0), W.CLIMB)


HOLES = [W.unit(at(0.10, -0.97, 0.05)), W.unit(at(-0.52, -0.66, 0.68)), W.unit(at(0.60, -0.66, 0.60)), W.unit(at(0.93, -0.50, -0.30)), W.unit(at(-0.90, -0.52, -0.22)), W.unit(at(0.06, -0.62, -0.88))]


def warren(w):
    """The mound: ripples of sand that rise into a lip round every hole, and what was kicked out lying in a fan."""
    rm = D.Room(w)
    for h, d in enumerate(HOLES):                                          # the holes, ribbed, going down and out
        u, v = W.tangent_pair(d)
        for i in range(5):
            r = 112 - 9 * i
            n = 13
            for k in range(n):
                a = 2 * math.pi * (k + 0.5 * (i % 2)) / n
                e = u * math.cos(a) + v * math.sin(a)
                q = d * (1018 + 30 * i) + e * r
                if rm.free(q, 18, 3) and np.linalg.norm(q) < 1150:
                    w.part = "hole"
                    w.plate(q, e, d, (2 * math.pi * r / n * 0.86, 42, 27), W.BLUE if i == 0 else MARK)
        w.sow(d * 990 + u * 150, -d, W.CLIMB)
    rm.see()
    w.part = "sand"
    n = 0
    for k, d in enumerate(W.fibonacci(5200)):
        if d @ Y > -0.26:
            continue
        x = [math.acos(max(-1, min(1, d @ h))) for h in HOLES]
        j = int(np.argmin(x))
        near = x[j]
        if near < 0.155:
            continue
        lift = 100 * math.exp(-((near - 0.17) / 0.11) ** 2) + 9 * math.sin(34 * near)
        p = d * (1132 - lift)
        if not rm.free(p, 24, 3):
            continue
        g = W.unit(HOLES[j] - d * (HOLES[j] @ d))
        s = np.cross(d, g)
        slope = 0.55 * math.exp(-((near - 0.25) / 0.11) ** 2) + 0.28 * math.cos(34 * near)
        w.plate(p, W.unit(-d - g * slope), s, (40, 19, 46), W.BLUE if math.sin(34 * near) > 0.90 else SAND)
        if n % 90 == 0:
            w.sow(p - d * 22, -d, W.CLIMB)
        n += 1


def build(w):
    for i, (a, k, gaze, tilt) in enumerate(((0.80, 1.00, -1.25, 0.05), (-0.74, 0.90, 0.75, 0.42), (1.75, 1.06, 0.15, 0.10), (-1.72, 1.02, -0.30, 0.20), (2.70, 0.92, 0.50, 0.0), (-2.72, 0.70, -0.2, 0.35))):
        sentry(w, a, k, gaze, tilt, 3 + 20 * i)
    warren(w)
    B.first(w, "eye", "nose", "snout", "paw", "ear", "head", "foot", "arm")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 5, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 330, 1050).tolist(), "target": at(0, -40, 0).tolist(), "fov": 108},
    "face": {"pos": at(200, 330, 1010).tolist(), "target": at(520, 200, 520).tolist(), "fov": 80},
    "back": {"pos": at(-120, 900, -330).tolist(), "target": at(330, -60, 330).tolist(), "fov": 100},
    "warren": {"pos": at(-60, -330, 1030).tolist(), "target": at(60, -460, 0).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Welwitschia", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Acacia", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TorchLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Deathstalker", "Time"), ("Jerboa", "Mass"), ("Vulture", "Charge"), ("Scarab", "Space"))]
HIVES = []
