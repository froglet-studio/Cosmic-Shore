"""A maple wood at the end of winter with a bucket on every tree, and in the middle of it the core on top of three pancakes with the syrup going over the edge.

This is what the forty buckets were for.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "sapbuckets"
SEED = 4127
NAME = "Forty Buckets"
DESCRIPTION = "It is only just stopped being winter. And you go round, and you knock in a little tap, and you say excuse me. And it goes, tick. And it goes, tick. And you wait. And you come back, and there is a bucket, and it is water. It looks like water. It tastes as if somebody had once told some water about a pudding. And you boil it, and you boil it, and you sit up all night with it, and you burn all of that wood, and there were forty buckets, and now there is that much. In a jug. And nobody says anything. And then somebody comes out with a plate. And there are three of them, and they are hot, and it goes over the top, and it goes slowly over the edge. And everybody looks at the trees, and says, thank you. And one of them goes, tick. Fly in under the drip, round the light, down along the fork, and in between the second one and the third. Tuck in your scarf."
ORIGIN = {
    "maker": "forty buckets, and somebody sitting up all night",
    "today": "a flora is tapped on the knee",
    "needs": "a flora that wakes up in March with a bucket on, and does not mind if you say please",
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
    def solid(at, frame, size, n, plate, dom, tag, keep=lambda e: True):
        """An egg of small tiles. `frame` is across, up, along."""
        w.part = tag; x, y, z = frame
        for i, e in enumerate(W.fibonacci(n)):
            e = np.asarray(e); o = W.unit(x * e[0] / size[0] + y * e[1] / size[1] + z * e[2] / size[2]); p = at + x * e[0] * size[0] + y * e[1] * size[1] + z * e[2] * size[2]
            if ok(p) and keep(e):
                w.plate(p, o, W.unit(z - o * (z @ o) + 0.01 * x), plate, dom(e) if callable(dom) else dom)
    def line(pts, step, wide, thick, dom, tag):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], step)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                w.plate(m, W.unit(m), W.unit(b - a), (wide, thick, np.linalg.norm(b - a) * 0.93), dom)
    def rod_(pts, wd, th, dom, tag, st=30):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], st)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                t = W.unit(b - a); nm = W.unit(m - t * (m @ t)); w.plate(m, nm, t, (wd, th, np.linalg.norm(b - a) * 0.93), dom)
    rl = lambda a, k: 600 + 16 * math.sin(3 * a + 2 * k) + 11 * math.sin(7 * a + k)
    for k, y in enumerate((-536, -490, -444)):                  # and there are three of them, and they are hot
        for q in range(12):
            r0 = 596 * (q + 0.5) / 12; n = max(5, int(math.tau * r0 / 54))
            for j in range(n):
                a = math.tau * (j + 0.5 * (q % 2)) / n; r = r0 * rl(a, k) / 600; p = P(math.cos(a) * r, y + (12 * (r0 / 600) ** 6 * -1) + 7 * math.sin(2 * a + k), math.sin(a) * r)
                if (k == 2 or q > 8) and np.linalg.norm(p) > 462:
                    w.part = "great pancakes"; w.plate(p, U, P(math.cos(a), 0, math.sin(a)), (math.tau * r0 / n * 0.92, 24, 45), subject if q < 11 else second)
    for i in range(9):                                          # and it goes slowly over the edge
        a = 0.35 + i * math.tau / 9 + 0.16 * math.sin(5 * i); e = P(math.cos(a), 0, math.sin(a)); L = (70, 150, 105)[i % 3]; r = 612; q = [e * 330 - U * 408, e * 470 - U * 404, e * 590 - U * 410, e * 645 - U * 440, e * 655 - U * (450 + L)]; pts = [p for p in W.resample(q, 34) if np.linalg.norm(p) > 470]
        for z, p in enumerate(pts):
            d = W.unit(pts[min(len(pts) - 1, z + 1)] - pts[max(0, z - 1)]); x = np.cross(U, e); nn = W.unit(np.cross(d, x)); nn = nn if nn @ (U + e) > 0 else -nn; w.part = "great syrup"; w.plate(p + nn * 12, nn, d, (78 - 4 * abs(z - 3), 17, 31), leaf_)
        solid(pts[-1] - U * 20 + e * 10, (x, U, e), (32, 30, 26), 12, (26, 16, 26), leaf_, "great syrup")
    for i in range(9):                                          # and you go round, and you knock in a little tap
        a = math.pi / 2 + math.tau * (i + 0.5) / 9; r = 865; b = P(math.cos(a) * r, 0, math.sin(a) * r); g0 = land(b @ S, b @ G); e = P(-math.cos(a), 0, -math.sin(a)); x = np.cross(U, e); tp = math.sqrt(1060 ** 2 - r * r); R = 70; pts = [b + U * v + x * 16 * math.sin(v / 150 + i) for v in np.arange(g0 + 22, tp, 47)]; pts = [p for p in pts if ok(p)]; n = len(pts); w.part = "great maples"
        T.stem(w, pts, lambda t: R * (1.3 - 0.75 * t), 11, 47, second, thick=15, furrow=0.1)
        for m in range(8):                                      # still only sticks
            z = min(n - 2, int(n * (0.56 + 0.055 * m))); v = 2.4 * m + i; o = P(math.cos(v), 0.75, math.sin(v)); q = [pts[z] + W.unit(o) * 40, pts[z] + W.unit(o) * 150, pts[z] + W.unit(o) * 235 + U * 40]; rod_(q, 20, 19, second, "great branches", 42)
            for s in (-1, 1):
                y = np.cross(U, W.unit(o)); rod_([q[1], q[1] + y * s * 62 + U * 60], 13, 13, second, "great branches", 36)
                for g_ in range(2):
                    p = q[1] + y * s * (76 + 16 * g_) + U * (78 + 24 * g_)
                    if ok(p) and np.linalg.norm(p) < 1090:
                        w.part = "red buds"; w.plate(p, y, U, (20, 20, 26), subject)
        for s in ((-1, 1) if i % 2 else (0,)):                  # and there is a bucket
            d = W.unit(e + x * 0.75 * s); y = np.cross(U, d); h = g0 + 330 - 50 * (s > 0); p0 = P(b @ S, h, b @ G) + d * 74; rod_([p0, p0 + d * 62 - U * 12], 20, 19, leaf_, "great taps", 32); c = p0 + d * 74 - U * 118
            for z in range(4):
                rr = 44 + 5 * z; m = 10
                for j in range(m):
                    v = math.tau * (j + 0.5 * (z % 2)) / m; o = d * math.cos(v) + y * math.sin(v); w.part = "great buckets"; w.plate(c + o * rr + U * (-50 + 32 * z), o, U, (math.tau * rr / m * 0.94, 14, 29), subject if z != 2 else leaf_)
            rod_([c + y * rr + U * 56, c + y * 30 + U * 92, c + U * 104, c - y * 30 + U * 92, c - y * rr + U * 56], 10, 10, leaf_, "great handles", 28)
            for z in range(3):                                  # tick
                w.part = "great drips"; w.plate(c + U * (84 - 34 * z) - d * 8, d, U, (16 + 2 * z, 16 + 2 * z, 23), leaf_)
    tip = P(-560, -396, 330); fd = W.unit(tip - P(120, 60, 1010)); h0 = P(120, 60, 1010); L = np.linalg.norm(tip - h0); x = W.unit(np.cross(fd, U)); nn = np.cross(x, fd)      # down along the fork
    rod_([h0, h0 + fd * L * 0.55], 46, 24, leaf_, "great fork", 46)
    for m in range(4):
        q = [h0 + fd * L * 0.55, h0 + fd * L * 0.66 + x * 34 * (m - 1.5) + nn * -12, h0 + fd * L * 0.98 + x * 38 * (m - 1.5)]; rod_(q, 21, 19, leaf_, "great fork", 42)
    solid(P(330, -330, 700), (S, U, G), (96, 110, 96), 92, (34, 15, 36), leaf_, "great jug", keep=lambda e: e[1] < 0.72); jc = P(330, -330, 700); rod_([jc + S * 92 + U * 46, jc + S * 168 + U * 40, jc + S * 176 - U * 30, jc + S * 92 - U * 56], 22, 20, second, "great jug", 36)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great fork", "great syrup", "great jug", "great taps", "great handles", "great drips", "great buckets", "great pancakes", "red buds")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-90, 210, 1070).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-830, 170, 680).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 700, 770).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(260, -290, 1015).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Sleigh", "membrane": "Fourseasons", "cytoplasm": ("Bailing", "pillars"), "sky": "Foothills"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Moth", "Time"))]
HIVES = []
