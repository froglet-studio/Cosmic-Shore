"""A birch wood after a night of freezing rain, every tree bent over into a hoop under the weight of the ice and all of them meeting above the core.

If you listen, it is ringing.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "icestorm"
SEED = 4027
NAME = "Do Not Even Sneeze"
DESCRIPTION = "It rained all night, and it was too cold to be rain, and it did not notice that until it had landed. And every single thing has got a coat on. Every twig. There is a coat on the gate, and there is a coat on the spider's web, and there is a coat on a coat. And the birches were ever so good about it. They stood there, and they stood there, and they got heavier, and about four in the morning one of them said, I will just have a sit down. And now they have all got their heads on the floor. And it is a lovely day. And there is no wind at all, not a breath. And everything is going, ting. And there is a robin on that branch there and he has just this minute breathed in, he has had a tickle all morning. And everything in the whole wood is looking at him. Fly in under the first hoop, round the light, along under all of them, and out through the fringe. Mind your elbows. Do not touch anything."
ORIGIN = {
    "maker": "one wet night, a quarter of a degree, and no wind",
    "today": "a flora stands up",
    "needs": "a flora that will stand up again in about a week, very slowly, and never talk about it",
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
    N = 15; hoops = []
    for i in range(N):                                          # about four in the morning
        a = math.pi * (i + 0.5) / N - math.pi / 2; side = 1 if i % 2 else -1; r0 = 700 + 60 * math.sin(2.3 * i); z = math.sin(a) * 860; rr = math.sqrt(max(0, 960 ** 2 - z ** 2)); s0 = side * min(rr * 0.92, 760); b = P(s0, 0, z); g0 = land(s0, z)
        if g0 < -900 or abs(s0) < 260:
            s0 = side * 330; b = P(s0, 0, z); g0 = land(s0, z)
        H = math.sqrt(max(480 ** 2, 930 ** 2 - z ** 2)) * (0.92 - 0.05 * (i % 3)); ctl = [b + U * (g0 + 22), b + U * (g0 + 0.55 * (H - g0)), P(s0 * 0.72, H * 0.93, z * 0.98), P(s0 * 0.05, H, z * 0.98), P(-s0 * 0.55, H * 0.72, z), P(-s0 * 0.86, H * 0.16, z)]
        c = np.array(ctl); t_ = np.linspace(0, 5, 60); pts = []
        for t in t_:                                            # one smooth bend
            k = min(4, int(t)); f_ = t - k; p0, p1, p2, p3 = c[max(0, k - 1)], c[k], c[k + 1], c[min(5, k + 2)]; pts.append(0.5 * (2 * p1 + (p2 - p0) * f_ + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f_ ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f_ ** 3))
        run = [p for p in W.resample(pts, 44) if 500 < np.linalg.norm(p) < 1070]
        if len(run) < 6:
            continue
        hoops.append(run); w.part = "great birches"; T.stem(w, run, lambda t: 44 - 30 * t, 7, 44, lambda a_, j: leaf_ if (j * 5 + int(3 * a_)) % 7 == 0 else second, thick=10); n = len(run)
        for j in range(2, n, 1):                                # there is a coat on a coat
            p = run[j]; t = j / n; r = 44 - 30 * t; dn = W.unit(-U + 0.25 * T.round_about(U, j + i))
            if t > 0.16:
                L = 26 + 96 * ((j * 0.7549 + i * 0.31) % 1) * (0.4 + t); q = p - U * (r + 10); m = max(1, int(L / 34))
                for v in range(m):
                    e = q - U * (17 + 34 * v)
                    if ok(e):
                        w.part = "great icicles"; w.plate(e, W.unit(P(e @ S, 0, e @ G) + S), U, (max(6, 20 - 13 * (v + 0.5) / m), max(6, 20 - 13 * (v + 0.5) / m), 32), subject)
            if t > 0.34 and j % 2 == 0:                         # every twig
                d = W.unit(run[min(n - 1, j + 1)] - run[j - 1]); x = np.cross(d, U); x = W.unit(x)
                for s in (-1, 1):
                    e = W.unit(d * 0.5 + x * s * 0.8 - U * 0.45); L = 170 * (1.15 - t); q = [p + e * (r + 12), p + e * L * 0.6, p + e * L - U * 60]; rod_(q, 15, 15, second, "great twigs", 38); tip = q[-1]
                    if ok(tip):
                        w.part = "great icicles"; [w.plate(tip - U * (22 + 34 * v), W.unit(P(tip @ S, 0, tip @ G) + S), U, (17 - 5 * v, 17 - 5 * v, 32), subject) for v in range(2)]
    for i in range(70):                                         # it did not notice that until it had landed
        a = i * W.GOLDEN; r = 380 + 590 * ((i * 0.7549) % 1); p = P(math.cos(a) * r, 0, math.sin(a) * r); g0 = land(p @ S, p @ G)
        for m in range(4):
            e = W.unit(U + 0.45 * T.round_about(U, a + 1.57 * m)); q = p + U * (g0 + 24) + e * 46
            if ok(q):
                w.part = "frozen grass"; w.plate(q, T.round_about(e, m), e, (14, 11, 80 + 24 * (m % 2)), leaf_ if m % 2 else subject)
    j_ = max(range(len(hoops)), key=lambda k: max(p @ G for p in hoops[k])); R_ = hoops[j_]; c = min(R_, key=lambda p: abs(p @ S - 120) + abs(p @ U - 420)) + U * 96; f = W.unit(P(-0.4, 0.45, 0.8)); up = W.unit(U - f * (U @ f)); x = np.cross(up, f); k = 1.6      # and he has just breathed in
    solid(c, (x, up, f), (52 * k, 54 * k, 54 * k), 54, (32, 20, 34), leaf_, "great robin", keep=lambda e: e[2] < 0.35); solid(c + f * 9, (x, up, f), (50 * k, 52 * k, 56 * k), 46, (32, 20, 34), subject, "great robin breast", keep=lambda e: e[2] > 0.42); rod_([c + f * 58 * k + up * 26, c + f * 88 * k + up * 32], 15, 14, second, "great beak", 30); rod_([c - f * 50 * k + up * 20, c - f * 120 * k + up * 60], 30, 13, leaf_, "great robin", 40)
    for s in (-1, 1):
        w.part = "great robin eyes"; w.plate(c + f * 52 * k + x * s * 30 * k + up * 30 * k, W.unit(f + s * 0.5 * x + 0.4 * up), up, (20, 16, 20), second); rod_([c - up * 52 * k + x * s * 18, c - up * 74 * k + x * s * 20], 10, 10, second, "great robin legs", 28)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great robin eyes", "great beak", "great robin breast", "great robin", "great icicles", "great twigs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, -60, 1098).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-880, 60, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 880, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(140, -330, 1030).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Walrus", "membrane": "Baretrees", "cytoplasm": ("Thunderstorm", "pillars"), "sky": "Sincethursday"}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Wisp", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Mass"), ("Moth", "Space"))]
HIVES = []
