"""An umbrella as big as a hill, that is a tree. The top is leaves, and the ribs are boughs, and the stick is three trunks wound round the core, with a proper bent handle at the bottom. It is a lovely day outside. All of the rain is on the inside.

There is a man sitting in the handle. He has brought his own.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "brollywood"
SEED = 4621
NAME = "It Is Only Raining Under Here"
DESCRIPTION = "He went under it to keep dry. Anybody would. It was the only cloud in the sky, and it was green, and it had a handle. And he got in under the edge, and he shook himself, and it started. It has been coming down ever since. He can see out. There are people out there having a cricket match. There is somebody with an ice cream. And he could go, he could just walk out, it is only over there, it is about as far as a bus. But he would get wet. So he is sitting in the bend of the handle with his own umbrella up, and it is going pat, pat, on that, and he has got a cheese sandwich, and it is quite nice, really. It is a different sort of dry. Fly in where the drips are, round the light, up the wound up trunks to where it all folds in, and out down one of the ribs to the point. It says on the handle, please return to."
ORIGIN = {
    "maker": "a tree that had only ever seen an umbrella from underneath",
    "today": "a flora likes the rain and has asked what the man is for",
    "needs": "a flora is on the tip of a rib and gets the last drip",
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
    def person(hip, up, f, Q, arms, legs, hat, mouth, body, skin, trous, tag, hatkind=0):
        """arms, legs: pairs of (across, up, along) from the hip, in the person's own frame, before Q."""
        up = W.unit(up); f = W.unit(f - up * (f @ up)); x = np.cross(up, f); at = lambda v: hip + (x * v[0] + up * v[1] + f * v[2]) * Q
        solid(at((0, 66, 0)), (x, up, f), (54 * Q, 86 * Q, 42 * Q), 44, (31 * Q, 26, 33 * Q), body, tag + " body")
        c = at((0, 198, 8)); solid(c, (x, up, f), (46 * Q, 50 * Q, 46 * Q), 44, (26 * Q, 15, 27 * Q), skin, tag + " head")
        w.part = tag + " hat"
        if hatkind == 0:
            solid(c + up * 14 * Q, (x, up, f), (57 * Q, 60 * Q, 57 * Q), 44, (33 * Q, 16, 33 * Q), hat, tag + " hat", keep=lambda e: e[1] > 0.32)
        else:
            for m in range(12):
                b = math.tau * m / 12; o = x * math.cos(b) + f * math.sin(b); w.part = tag + " hat"; w.plate(c + up * 40 * Q + o * 74 * Q, up, o, (34 * Q, 15, 50 * Q), hat); w.plate(c + up * 72 * Q + o * 42 * Q, o, up, (20 * Q, 15, 46 * Q), hat)
        w.part = tag + " face"
        for s in (-1, 1):
            w.plate(c + f * 54 * Q + x * s * 17 * Q + up * 6 * Q, f, up, (15 * Q, 14, 18 * Q), hat)
        w.plate(c + f * 54 * Q - up * 20 * Q, f, up, (24 * Q, 14, (24 if mouth else 9) * Q), hat)
        for s, (el, hd) in zip((-1, 1), arms):
            rod_([at((52 * s, 122, 0)), at(el), at(hd)], 27 * Q, 25 * Q, body, tag + " arms", 40); w.part = tag + " hands"; w.plate(at(hd) + W.unit(at(hd) - at(el)) * 22 * Q, f, up, (32 * Q, 30, 34 * Q), skin)
        for s, (kn, ft) in zip((-1, 1), legs):
            rod_([at((30 * s, -4, 0)), at(kn), at(ft)], 34 * Q, 31 * Q, trous, tag + " legs", 42); d = W.unit(at(ft) - at(kn)); w.part = tag + " boots"; w.plate(at(ft) + d * 16 + f * 22 * Q, d, f, (34 * Q, 30, 66 * Q), hat)
        return at
    def pine(b, n, x, H, Wd, k, dom, trunk):                    # one small pine, standing whichever way `n` is
        z = np.cross(n, x); w.part = "pine trunks"
        for i in range(2):
            w.plate(b + n * (H * 0.10 + H * 0.17 * i), x, n, (15, 15, H * 0.16), trunk)
        for i in range(3):
            c = b + n * H * (0.36 + 0.22 * i); q = Wd * (1 - 0.27 * i)
            for j in range(5):
                v = math.tau * (j + 0.5 * (i % 2)) / 5 + k; o = x * math.cos(v) + z * math.sin(v); w.part = "pines"; w.plate(c + o * q * 0.52, W.unit(n * 0.8 + o * 0.6), W.unit(o * 0.8 - n * 0.6), (math.tau * q / 5 * 0.62, 9, q * 0.86), dom)
        w.part = "pines"; w.plate(b + n * H * 0.97, x, n, (15, 15, H * 0.15), dom)
    def hut(b, n, x, L):                                        # and one cottage, with the lamp lit
        z = np.cross(n, x); w.part = "cottage"
        for s in (-1, 1):
            for i in range(2):
                w.plate(b + x * s * L * 0.42 + z * L * 0.36 * (i - 0.5) * 2 * 0.62 + n * L * 0.26, x, n, (L * 0.42, 11, L * 0.46), leaf_); w.plate(b + z * s * L * 0.46 + x * L * 0.40 * (i - 0.5) + n * L * 0.26, z, n, (L * 0.36, 11, L * 0.46), leaf_)
            w.part = "cottage roof"
            for i in range(3):
                w.plate(b + z * s * L * 0.30 + x * L * 0.36 * (i - 1) + n * L * 0.70, W.unit(z * s * 0.7 + n * 0.72), W.unit(n * 0.7 - z * s * 0.72), (L * 0.34, 12, L * 0.80), second)
            w.part = "cottage"
        w.part = "cottage roof"; w.plate(b + x * L * 0.3 + n * L * 1.10, x, n, (L * 0.16, L * 0.16, L * 0.4), second)
    X = -S; nn = W.unit(0.95 * U + 0.20 * X - 0.10 * G); a_ = W.unit(np.cross(nn, G)); a_ = a_ if a_ @ X > 0 else -a_; b_ = np.cross(a_, nn); b_ = b_ if b_ @ G > 0 else -b_; at = lambda a: a_ * math.cos(a) + b_ * math.sin(a); N = 8
    def can(q, s, k=0):                                         # the top is leaves
        c = abs(math.cos(N * q / 2)); th = 1.30 * s * (1 - 0.085 * s * (1 - c)); R = 985 - 60 * s * (1 - c) + k; return at(q) * R * math.sin(th) * 0.98 + nn * (R * math.cos(th) * 0.86 + 40)
    qs = np.linspace(0, math.tau, 8 * 13 + 1); ss = np.linspace(0.09, 1, 17); w.part = "great canopy"
    T.sheet(w, lambda q, s: can(q, s), qs, ss, leaf_, skip=lambda i, j: (i % 13 in (0, 12)) or (j > 2 and (j + (i % 13 > 6)) % 4 == 0 and i % 13 in (3, 4, 8, 9)), thick=9)
    for k in range(N):                                          # and the ribs are boughs
        q = math.tau * k / N; rod_([can(q, s, 6) for s in np.linspace(0.06, 1.05, 24)], 40, 30, second, "great ribs", 46); w.part = "great tips"; w.plate(can(q, 1.10, 0), at(q), W.unit(can(q, 1.12) - can(q, 1.05)), (24, 24, 62), subject)
        for j in range(5):
            for e in (-1, 1):
                s = 0.36 + 0.14 * j; p = can(q + e * 0.10, s, -26); rod_([can(q + e * 0.03, s - 0.03, -24), p, can(q + e * 0.22, s + 0.07, -24)], 14, 13, second, "great veins", 40)
        st = [can(q, 0.60, -30), at(q) * 480 + nn * 420, at(q) * 330 + nn * 470]; rod_(st, 20, 18, second, "great stretchers", 44)
    rod_([nn * y for y in range(890, 1130, 40)], 34, 34, subject, "great point", 40)
    for k in range(3):                                          # the stick is three trunks wound round the core
        def tr(s, k=k):
            y = 850 - 1400 * s; r = 40 + 455 * math.sin(math.pi * min(1, max(0, s))) ** 0.55; v = math.tau * k / 3 + 2.6 * s + 0.4; return at(v) * r + nn * y
        w.part = "great trunks"; T.stem(w, W.resample([tr(s) for s in np.linspace(0, 1, 40)], 34), lambda s: 44 + 10 * math.sin(5 * s), 9, 34, second, thick=10)
    hk = [nn * -560, nn * -700] + [nn * -770 + X * 190 * (1 - math.cos(v)) - nn * 200 * math.sin(v) for v in np.linspace(0, 3.35, 13)]     # a proper bent handle
    w.part = "great handle"; T.stem(w, W.resample(hk, 28), lambda s: 62 - 8 * s, 13, 28, subject, thick=15)
    w.part = "great band"; T.stem(w, W.resample([nn * -640, nn * -700], 26), lambda s: 78, 14, 26, leaf_, thick=13)
    for i in range(330):                                        # all of the rain is on the inside
        q = i * W.GOLDEN; r = 870 * math.sqrt((i * 0.7549) % 1); y = 640 - 1330 * ((i * 0.5698) % 1); p = at(q) * r + nn * 0 + U * y
        if np.linalg.norm(p) < 480 or y > 760 * math.cos(1.2 * r / 985) - 120 or r > 850 - 0.05 * abs(y):
            continue
        w.part = "rain"; w.plate(p, at(q), U, (13, 13, 74 if i % 3 else 46), subject)
    Q = 1.0; seat = nn * -905 + X * 190; person(seat + nn * 26 + U * 40, W.unit(U), G, Q, (((-74, 96, 40), (-56, 160, 80)), ((70, 60, 40), (44, 40, 90))), (((-30, -20, 88), (-34, -100, 100)), ((30, -20, 88), (36, -100, 104))), second, True, leaf_, subject, second, "great man")
    bt = seat + nn * 26 + U * 40 + U * 172 + G * 74 + X * -44; ux = X; uz = G                      # he has brought his own
    rod_([bt, bt + U * 60, bt + U * 120], 13, 13, second, "great brolly", 40); w.part = "great brolly"; T.sheet(w, lambda q, s: bt + U * (158 - 74 * s * s) + (ux * math.cos(q) + uz * math.sin(q)) * 150 * s, np.linspace(0, math.tau, 17), np.linspace(0.12, 1, 5), subject, thick=12)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1080, d, W.BED)
    first(w, "great brolly")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -120, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-860, 160, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -520, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itkeepstherainoff", "membrane": "Isthatyours", "cytoplasm": ("Rain", "arches"), "sky": "Justbehindtheears"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Horsetail", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("FlyingFrog", "Time"), ("Salamander", "Space"), ("Dragonfly", "Mass"),
    ("Caddis", "Charge"), ("Hopper", "Space"), ("Mayfly", "Time"))]
HIVES = []
