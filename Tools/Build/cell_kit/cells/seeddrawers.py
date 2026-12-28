"""A round cabinet with a drawer for every tree there is, built round the core, and some of them have been left open too long.

They were alphabetical once.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "seeddrawers"
SEED = 4177
NAME = "Whoever Had B Has Not Put It Back"
DESCRIPTION = "It is every tree there is. There is one of each. They are in little drawers, and every drawer has got a brass handle, and every drawer has got a label in very small brown writing, and it is kept nice and dry and it is kept nice and cold, so that nobody gets any ideas. And there is a lady, and she goes round with a cloth. And if there is ever a flood, or a fire, or somebody very silly with a saw, they will come here, and she will say, which one. And somebody has left some of them open. It was only for a minute. It was only to have a look. And O has gone right up. And W has got a bird in it. And there are two in the same drawer down there, look, that were never supposed to meet. And she has got her hands on her hips. Fly in by the empty one, round the light, up along the rows, and out over the top. And shut it. Shut it properly. Until it clicks."
ORIGIN = {
    "maker": "a very careful lady, and one of everything",
    "today": "a flora is put away for later",
    "needs": "a flora that has got its own drawer, and has heard what happened to O",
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
    R = 700; NC = 22; rows = [-430, -290, -150, -10, 130, 270, 410]; Hc = 124; Wc = math.tau * R / NC; opened = []
    for r, y in enumerate(rows):                                # every drawer has got a brass handle
        for c in range(NC):
            a = math.pi / 2 + math.tau * c / NC; e = P(math.cos(a), 0, math.sin(a)); x = np.cross(U, e)
            if c in (0, 1, NC - 1) and r in (2, 3, 4, 5):       # the way in
                continue
            z = (c * 7 + r * 11 + (c * r) % 5) % 9; out = 0 if z not in (2, 7) else (120 if z == 2 else 78)
            if c == 0 and r == 1:
                out = 120
            fr = e * (R + 26 + out) + U * y
            for i in range(4):
                for j in range(3):
                    w.part = "great drawers"; w.plate(fr + x * (Wc - 34) / 4 * (i - 1.5) + U * (Hc - 26) / 3 * (j - 1), e, U, ((Wc - 34) / 4 * 0.96, 16, (Hc - 26) / 3 * 0.96), subject)
            w.part = "great handles"; w.plate(fr + e * 26 - U * 6, e, x, (22, 24, 46), leaf_); w.part = "great labels"; w.plate(fr + e * 17 + U * 33, e, x, (16, 10, 62), second)
            if out:
                opened.append((e, x, y, out, c, r))
                for s in (-1, 1):
                    for i in range(max(1, int(out / 40))):
                        w.part = "great drawer sides"; w.plate(e * (R + 6 + 40 * i) + x * s * (Wc - 50) / 2 + U * (y - 12), x, e, (Hc - 50, 14, 38), subject)
                for i in range(max(1, int(out / 40))):
                    for j in range(3):
                        w.part = "great drawer sides"; w.plate(e * (R + 6 + 40 * i) + x * 40 * (j - 1) + U * (y - 46), U, e, (38, 14, 38), subject)
        n = 88
        for j in range(n):
            a = math.pi / 2 + math.tau * (j + 0.5) / n; e = P(math.cos(a), 0, math.sin(a))
            if r in (2, 3, 4, 5) and abs(math.atan2(math.cos(a), math.sin(a))) < 0.40 and r != 2:
                continue
            w.part = "great shelves"; w.plate(e * R + U * (y - 70), U, np.cross(U, e), (54, 18, math.tau * R / n * 0.94), second)
    for c in range(NC):
        a = math.pi / 2 + math.tau * (c + 0.5) / NC; e = P(math.cos(a), 0, math.sin(a))
        for v in np.arange(-480, 480, 46.67):
            if c in (0, NC - 1) and -210 < v < 330:
                continue
            w.part = "great posts"; w.plate(e * R + U * v, e, U, (24, 30, 36), second)
    for k in range(2):
        n = 92 + 4 * k
        for j in range(n):
            a = math.tau * j / n; e = P(math.cos(a), 0, math.sin(a)); w.part = "great cornice"; w.plate(e * (R + 6 + 26 * k) + U * (482 + 30 * k), e, np.cross(U, e), (30, 36, math.tau * (R + 6 + 26 * k) / n * 0.94), second)
    for i, (e, x, y, out, c, r) in enumerate(opened):           # and O has gone right up
        b = e * (R + 26 + out * 0.45) + U * (y - 30); H = 130 + 190 * ((i * 0.5698) % 1); H = min(H, 1070 - np.linalg.norm(b)) if np.linalg.norm(b + U * H) > 1060 else H; k = i % 4; up = W.unit(U + 0.5 * e + 0.25 * x * math.sin(3 * i)); top = b + up * H
        if H < 70:
            continue
        rod_([b, b + up * H * 0.5 + e * 14, top], 21, 20, second, "sprung trees", 38)
        if k == 0:
            for j in range(20):
                a = j * W.GOLDEN; h = 1 - 2 * (j + 0.5) / 20; q = math.sqrt(1 - h * h); d = P(math.cos(a) * q, h, math.sin(a) * q); p = top + d * 62; w.part = "sprung leaves"; w.plate(p, W.unit(d), T.round_about(W.unit(d), j), (38, 12, 42), leaf_)
        elif k == 1:
            for z in range(4):
                for j in range(6):
                    v = math.tau * (j + 0.5 * (z % 2)) / 6; o = T.round_about(up, v); p = b + up * (H * 0.35 + 34 * z) + o * (52 - 9 * z); w.part = "sprung leaves"; w.plate(p, W.unit(up * 0.8 + o * 0.6), W.unit(o * 0.8 - up * 0.6), (42 - 7 * z, 11, 58 - 9 * z), leaf_)
        elif k == 2:
            for j in range(9):
                o = T.round_about(up, math.tau * j / 9); [setattr(w, "part", "sprung leaves") or w.plate(top + o * (30 + 38 * z) + up * (22 - 20 * z * z), W.unit(up + o * 0.5 * z), o, (28 - 5 * z, 10, 36), leaf_) for z in range(3)]
        else:
            for j in range(12):
                s = 1 if j % 2 else -1; p = b + up * (H * (0.28 + 0.06 * j)); o = W.unit(x * s + 0.3 * e); w.part = "sprung leaves"; w.plate(p + o * 42, W.unit(up + 0.4 * o), o, (28, 11, 68 - 3 * j), leaf_)
    Q = 1.15; s_, g_ = 560, 730; y0 = -250; h = P(s_, y0 + 12 + 176 * Q, g_)
    for k in range(4):                                          # a set of steps, for the high ones
        yk = y0 - 80 * k; zk = g_ + 34 * k
        for i in range(4):
            w.part = "great steps"; w.plate(P(s_ + 46 * (i - 1.5), yk, zk), U, S, (62, 20, 44), leaf_)
    for sg in (-1, 1):
        rod_([P(s_ + sg * 104, y0 - 10, g_ - 24), P(s_ + sg * 104, land(s_, g_) + 24, g_ + 110)], 24, 22, subject, "great steps", 44)
    f = W.unit(P(-0.35, 0, 0.9)); person(h, U, f, Q, (((-120, 60, -10), (-66, -6, 40)), ((120, 60, -10), (66, -6, 40))), (((-26, -88, 6), (-28, -172, 0)), ((26, -88, 6), (28, -172, 0))), second, False, leaf_, second, subject, "great lady")     # and she has got her hands on her hips
    L0, L1 = P(-420, land(-420, 890) + 22, 890), P(-330, 400, 700); d = W.unit(L1 - L0); x = W.unit(np.cross(U, d)); LL = np.linalg.norm(L1 - L0)
    for s in (-1, 1):
        rod_([L0 + x * s * 52, L1 + x * s * 46], 23, 21, leaf_, "great ladder", 46)
    [rod_([L0 + d * v - x * 42, L0 + d * v + x * 42], 16, 15, leaf_, "great ladder", 42) for v in np.arange(50, LL - 10, 62)]
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great lady face", "great lady hat", "great lady hands", "great lady boots", "great lady arms", "great lady legs", "great lady body", "great handles", "great labels", "great drawers", "great drawer sides", "great ladder", "great posts", "great shelves")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 100, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-620, 130, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(280, 840, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -300, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Nestingdolls", "membrane": "Museum", "cytoplasm": ("Samara", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Space"), ("Siskin", "Mass"))]
HIVES = []
