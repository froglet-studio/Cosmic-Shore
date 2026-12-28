"""Two trees turning a long rope, one at each end, and the core is in the middle, skipping. It has got its good shoes on. There is a queue.

It has done four hundred and twelve without a mistake.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "skippingtrees"
SEED = 4813
NAME = "Salt, Vinegar, Mustard, Pepper"
DESCRIPTION = "They only come out for this. They have been across from each other for ninety years, and they used to wave, and then a boat came by and threw out some old rope. The one on the left does it properly. The one on the right does it fast, for a joke. And it has to be somebody in the middle, that is the whole of it, and they asked the core, and it had never been asked before, not to a game. It has got shoes. It is very good. It has not got any legs, and they did not like to bring that up. There are pines waiting to go in, and there is one who has been waiting to go in since about Tuesday, going now, no, now, no, now. You can only go in when the rope is at the top. Fly in under the rope, and go round with it, over the light and under the light and over, four times, and then out past the one on the right, who will do pepper if you look at it. Four hundred and thirteen."
ORIGIN = {
    "maker": "two trees with a rope and nobody for the middle",
    "today": "a flora is counting, and has gone wrong, and will not say",
    "needs": "a flora ran in at the wrong moment and is living on the rope",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; A = 800
    def arc(ph, R, v):                                              # the rope, v from hand to hand
        s_ = math.sin(math.pi * v) ** 0.62; o = U * math.cos(ph) + G * math.sin(ph); return X * (-A + 2 * A * v) + o * R * s_ + U * 40 * (1 - s_)
    PH = -0.62
    for q in range(5):                                              # where it is, and where it was just now
        ph = PH - 0.62 * q; R = 800; big = q == 0; pts = [arc(ph, R, v) for v in np.linspace(0.0, 1, 121)]
        if big:
            for k in range(3):
                pp = []
                for i, p in enumerate(pts):
                    d = W.unit(pts[min(120, i + 1)] - pts[max(0, i - 1)]); g = W.unit(np.cross(d, U * math.sin(ph) - G * math.cos(ph))); h = np.cross(d, g); b_ = 0.42 * i + math.tau * k / 3; pp.append(p + (g * math.cos(b_) + h * math.sin(b_)) * 32)
                rod_(pp, 40, 32, subject if k < 2 else leaf_, "great rope", 34)
        else:
            for i in range(4 + 2 * q, 116 - 2 * q, 3 + q):
                d = W.unit(pts[i + 1] - pts[i - 1]); w.part = "rope before"; w.plate(pts[i], W.unit(U * math.cos(ph) + G * math.sin(ph)), d, (30 - 4 * q, 12, 38 - 4 * q), subject)
    for e in (-1, 1):                                               # two trees
        lean = 0.10 * e; X0 = 900 * e; body = [at(X0 * 0.93, -600, -40), at(X0 * 0.98, -400, -60), at(X0, -160, -70), at(X0 * 0.99, 60, -60), at(X0 * 0.95, 230, -40)]
        w.part = "great trunk"; T.stem(w, W.resample(body, 30), lambda s: 112 - 34 * s, 14, 30, second, thick=9)
        for k in range(6):
            a = math.tau * k / 6 + 0.3; o = X * math.cos(a) + G * math.sin(a); q = [body[0] + U * 40 + o * 90, body[0] - U * 10 + o * 150, body[0] - U * 40 + o * 215, body[0] - U * 90 + o * 270]; q = [z for z in q if np.linalg.norm(z) < 1130]
            if len(q) > 2:
                rod_(q, 50, 40, second, "great roots", 38)
        HC = at(X0 * 0.92, 330, 10); fo = W.unit(-X * e * 0.42 + G * 0.9); fx = W.unit(np.cross(U, fo)); fu = U
        solid(HC, (fx, fu, fo), (142, 150, 126), 78, (46, 11, 48), lambda z: second, "great faces"); F = lambda x, y, z=0: HC + fx * x + fu * y + fo * (z + math.sqrt(max(0.02, 1 - (x / 142) ** 2 - (y / 150) ** 2)) * 126 + 14)
        for h_ in (-1, 1):
            w.part = "great eyes"; w.plate(F(h_ * 52, 30, 8), fo, fu, (54, 14, 64), leaf_); w.part = "great pupils"; w.plate(F(h_ * 50 - e * 8, 24, 28), fo, fu, (22, 14, 26), second)
            w.part = "great cheeks"; w.plate(F(h_ * 90, -30, 4), W.unit(fo + 0.7 * h_ * fx), fu, (42, 16, 36), subject)
            rod_([F(h_ * (24 + 60 * v), 82 + (14 if e < 0 else 26) * math.sin(math.pi * v), 8) for v in np.linspace(0, 1, 5)], 22, 18, leaf_, "great brows", 22)
        w.part = "great noses"; w.plate(F(0, -8, 26), fo, fu, (36, 44, 44), subject); rod_([F(x, -64 - 20 * math.cos(x / 40), 10) for x in np.linspace(-58, 58, 8)], 24, 18, subject, "great smiles", 22)
        q = [at(X0 * 0.97, 60, 40), at(X0 * 1.03, 0, 200), at(X0 * 0.99, 10, 330), at(X0 * 0.93, 60, 240), at(A * e, 40, 60)]; w.part = "great arms"; T.stem(w, W.resample(q, 26), lambda s: 48 - 20 * s, 9, 26, second, thick=10); solid(at((A + 8) * e, 40, 20), (X, U, G), (46, 46, 46), 26, (28, 12, 28), lambda z: second, "great hands")
        cc = HC + U * 215 - G * 50                                  # leaves
        ls = [cc + X * z[0] * 175 + U * z[1] * 95 + G * z[2] * 175 for z in map(np.asarray, W.fibonacci(12))]
        for m, l in enumerate(ls):
            for i in range(40):
                z = np.asarray(W.fibonacci(40)[i]); d = W.unit(X * z[0] + U * z[1] + G * z[2]); p = l + d * 92
                if d @ W.unit(l - cc) < -0.1 or np.linalg.norm(p) > 1140 or np.linalg.norm(p - HC) < 178 or min(np.linalg.norm(p - y) for j, y in enumerate(ls) if j != m) < 88:
                    continue
                y_ = W.unit(np.cross(d, G + 0.2 * U)); w.part = "great crowns"; w.plate(p, d, W.unit(y_ + 0.5 * math.sin(i) * np.cross(d, y_)), (40, 15, 50), leaf_)
    for e in (-1, 1):                                               # its good shoes
        c = at(e * 105, -540 - 26 * e, 70); toe = W.unit(G + 0.30 * e * X - 0.35 * U); up = W.unit(U - toe * (toe @ U)); s_ = np.cross(up, toe)
        solid(c + toe * 34, (s_, up, toe), (62, 48, 124), 62, (32, 13, 36), lambda z: subject, "great shoes", lambda z: z[1] < 0.72); w.part = "great soles"
        for j in range(6):
            w.plate(c + toe * (-62 + 40 * j) - up * 66, up, s_, (36, 15, 104 - 5 * abs(j - 3) ** 2), leaf_)
        rod_([c - toe * 40 + up * 66 + s_ * 50 * math.cos(a) + toe * 44 * math.sin(a) for a in np.linspace(0, math.tau, 13)], 24, 20, leaf_, "great socks", 26)
        for z in (-1, 1):
            rod_([c + toe * 44 + up * 58, c + toe * (44 + 26 * z) + up * 84 + s_ * 40, c + toe * (44 + 50 * z) + up * 66 + s_ * 74], 15, 15, leaf_, "great laces", 28)
    for i in range(7):                                              # there is a queue, and they are all bouncing
        x = -420 + 140 * i; y = -690 - 0.00022 * x * x + 60 * abs(math.sin(1.7 * i)); p = at(x, y, 560 - 0.0006 * x * x); h = 150 + 30 * math.sin(2.1 * i); g, k_ = X, G; rod_([p - U * 10, p + U * 34], 24, 24, second, "pine trunks", 44)
        if np.linalg.norm(p) > 1090:
            continue
        for t_ in range(3):
            r = (58 - 15 * t_) * h / 165; y_ = h * (0.22 + 0.25 * t_); w.part = "small pines"; T.sheet(w, lambda a, u: p + U * (y_ + u * h * 0.30) + (g * math.cos(a) + k_ * math.sin(a)) * r * (1 - 0.86 * u), np.linspace(0, math.tau, 9), np.linspace(0, 1, 3), leaf_, thick=11)
        for e in (-1, 1):
            w.part = "small shoes"; w.plate(p - U * 26 + X * e * 20 + G * 12, U, G, (24, 16, 44), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great eyes", "great pupils", "great noses", "great smiles", "great brows", "great shoes", "great laces", "great socks", "small shoes")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(20, 30, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-520, 300, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(260, 960, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -640, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Fairwheel", "membrane": "Windingthemoon", "cytoplasm": ("Star", "knot"), "sky": "Umbrellas"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hopper", "Time"), ("Jerboa", "Space"), ("Kangaroo", "Mass"), ("Ladybird", "Charge"), ("Grasshopper", "Space"), ("Swallow", "Time"))]
HIVES = []
