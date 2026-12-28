"""A desert, and one tree. There is not another one for two hundred and fifty miles in any direction, and everybody who crosses the desert steers by it, and it is on the map. A lorry has just driven into it.

The core is up in the thorns, where it was minding its own business.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "onlytree"
SEED = 4909
NAME = "There Was Only One Tree"
DESCRIPTION = "You do have to ask. There is sand that way. There is sand that way. You could shut your eyes, and put your feet up on the dashboard, and drive until Friday, and there is nothing that you could hit. There is one tree. It has been there for three hundred years. Its feet go down as deep as a church, to get a drink. The camels know it. It is on the map, on its own, with its name next to it. And he looked down to do the wireless. He says that it came out of nowhere. He has said it a few times. He has walked all the way round it, and he has walked round the lorry. He has measured it with his arms. There is going to be a form to fill in, and there is a box on the form that says could you have gone round. Fly in under the thorns, round the light, down the trunk, over the bonnet, and off across the sand for a bit, there is lots, there is nothing, and turn round, and come back, and do try to miss it."
ORIGIN = {
    "maker": "a very long root, and a great deal of nothing",
    "today": "a flora is on the sand, a long way from the next one, and waves in case",
    "needs": "a flora is on the bonnet, which is still warm",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z
    H = lambda x, z: -790 + 0.00040 * (x * x + z * z) + 46 * math.sin((x * 0.8 + z * 0.6) / 118 + 0.8 * math.sin(z / 260)) + 18 * math.sin((x - z) / 90)
    st = 74                                                     # sand
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = st * (i + 0.5 * (j % 2)), st * j; p = at(x, H(x, z), z)
            if np.linalg.norm(p) > 1120 or math.hypot(x, z) > 1000:
                continue
            n_ = W.unit(U - X * (H(x + 9, z) - H(x - 9, z)) / 18 - G * (H(x, z + 9) - H(x, z - 9)) / 18); t = W.unit(G * 0.8 - X * 0.6); t = W.unit(t - n_ * (t @ n_)); w.part = "great dunes"; w.plate(p, n_, t, (72, 11, 70), second)
    for q in range(-7, 8):                                      # every dune has got an edge on it
        pts = []
        for u in np.linspace(-1000, 1000, 74):
            c = (math.tau * q + 1.57 - 0.8 * math.sin(0.0)) * 118; x, z = 0.8 * c - 0.6 * u, 0.6 * c + 0.8 * u; p = at(x, H(x, z) + 24, z)
            if np.linalg.norm(p) < 1105 and math.hypot(x, z) < 985:
                pts.append(p)
        if len(pts) > 4:
            rod_(pts, 22, 17, subject, "dune edges", 40)
    tr = [at(-350, -765, 0), at(-400, -620, 0), at(-500, -380, -20), at(-560, -100, -50), at(-520, 190, -70), at(-380, 430, -70), at(-190, 570, -60)]; w.part = "great trunk"; T.stem(w, W.resample(tr, 30), lambda s: 98 - 44 * s, 13, 30, subject, thick=13)     # the tree
    tips = []; f0 = tr[-1]
    for k in range(13):                                         # flat on the top, with thorns
        a = math.tau * k / 13 + 0.3; o = X * math.cos(a) + G * math.sin(a); R = 640 + 90 * math.sin(2.7 * k); c = at(0, 0, -60); q = [f0 - U * 10, f0 * 0.6 + (c + o * R * 0.5) * 0.4 + U * 270, at(0, 600, -60) + o * (R * 0.62), at(0, 660, -60) + o * R]
        q = W.resample([z if np.linalg.norm(z) > 500 else z * 500 / np.linalg.norm(z) for z in q], 26); w.part = "great boughs"; T.stem(w, q, lambda s: 42 - 26 * s, 8, 26, subject, thick=12); tips += [q[int(len(q) * s)] for s in (0.55, 0.75, 0.95)]
        for m in range(8, len(q) - 1, 3):
            t = T.round_about(W.unit(q[m + 1] - q[m]), 2.2 * m + k); rod_([q[m] + t * 34, q[m] + t * 62, q[m] + t * 86], 11, 11, subject, "thorns", 26)
    for i in range(270):
        a = i * W.GOLDEN; v = (i + 0.5) / 270; r = 800 * math.sqrt(v) * (1 + 0.09 * math.sin(5 * a + 1)); y = 690 + 58 * math.sin(3 * a + r / 120) - 0.00013 * r * r; p = at(r * math.cos(a), y, -40 + r * math.sin(a))
        if np.linalg.norm(p) > 1125 or r < 90:
            continue
        w.part = "great leaves"; w.plate(p, W.unit(U + 0.45 * math.sin(2.1 * i) * X + 0.45 * math.cos(1.7 * i) * G), W.unit(X + math.sin(i) * G), (74, 17, 78), leaf_)
    d = W.unit(X * -0.80 - G * 0.42 + U * 0.06); L = at(-95, -650, 130); sd = W.unit(np.cross(U, d)); up = np.cross(d, sd)       # the lorry
    BX = lambda f, s, h: L + d * f + sd * s + up * h
    def panel(f0_, f1, s0, s1, h0, h1, dom, part):              # one side of a box, in plates
        w.part = part; c = (np.array([f0_, s0, h0]) + np.array([f1, s1, h1])) / 2; e = np.abs(np.array([f1 - f0_, s1 - s0, h1 - h0])); k = int(np.argmin(e)); ax = (d, sd, up); a_, b_ = [q for q in range(3) if q != k]; na, nb = max(1, round(e[a_] / 62)), max(1, round(e[b_] / 62))
        for i in range(na):
            for j in range(nb):
                w.plate(BX(*c) + ax[a_] * e[a_] * ((i + 0.5) / na - 0.5) + ax[b_] * e[b_] * ((j + 0.5) / nb - 0.5), ax[k], ax[b_], (e[a_] / na * 0.95, 13, e[b_] / nb * 0.95), dom)
    for s in (-88, 88):
        panel(-420, -30, s, s, 10, 190, leaf_, "great lorry"); panel(0, 120, s, s, 0, 105, leaf_, "great cab"); panel(140, 210, s, s, 0, 84, leaf_, "great cab")
        for h in (118, 176):
            rod_([BX(6, s, h), BX(112, s, h)], 17, 17, leaf_, "great cab", 52)
        for f in (6, 112):
            rod_([BX(f, s, 118), BX(f, s, 176)], 17, 17, leaf_, "great cab", 40)
    panel(-420, -30, -74, 74, 202, 202, leaf_, "great lorry"); panel(-428, -428, -74, 74, 16, 190, leaf_, "great lorry"); panel(0, 120, -76, 76, 196, 196, leaf_, "great cab")
    for q in range(5):                                          # the bonnet, which has gone up
        w.part = "great bonnet"; w.plate(BX(128 + 16 * q, 0, 100 + 34 * q - 3 * q * q), W.unit(d * -0.75 + up * 0.5), sd, (32, 12, 150), leaf_)
    for f in (-330, -210, 90):
        for s in (-1, 1):
            c = BX(f, s * 112, -36); rod_([c + (d * math.cos(b) + up * math.sin(b)) * 50 for b in np.linspace(0, math.tau, 15)], 24, 34, second, "great wheels", 23); w.part = "great wheels"; w.plate(c, sd, up, (38, 14, 38), subject)
    for s in (-1, 1):
        w.part = "headlamps"; w.plate(BX(226, s * 62, 52), W.unit(d + 0.5 * s * sd), up, (36, 20, 36), subject)
    for i in range(16):                                         # steam
        v = i / 16; p = BX(190, 0, 170) + U * 250 * v + X * 50 * math.sin(4 * v + 1) * v + G * 60 * v; z = 24 + 40 * v; w.part = "steam"
        if np.linalg.norm(p) > 450:
            w.plate(p + (X * math.cos(2.4 * i) + G * math.sin(2.4 * i)) * 26 * v, W.unit(X * math.cos(2.4 * i) + G * math.sin(2.4 * i) + 0.4 * U), U, (z, 11, z), leaf_)
    mp = at(-420, H(-420, 420) + 92, 420); mf = W.unit(L - mp + 200 * d); mf = W.unit(mf - U * (mf @ U)); ms = np.cross(U, mf)     # he has measured it with his arms
    solid(mp, (ms, U, mf), (34, 46, 27), 26, (22, 12, 24), lambda e: second, "small driver"); solid(mp + U * 76, (ms, U, mf), (26, 28, 26), 14, (19, 11, 20), lambda e: leaf_, "small driver head")
    for e in (-1, 1):
        rod_([mp - U * 40 + ms * e * 15, mp - U * 78 + ms * e * 18], 20, 20, leaf_, "small legs", 30); rod_([mp + U * 30 + ms * e * 36, mp + U * 34 + ms * e * 72, mp + U * 38 + ms * e * 108], 16, 16, second, "small arms", 30)
    for i in range(24):                                         # where he came from, dead straight
        for s in (-1, 1):
            p = L - d * (470 + 26 * i) + sd * s * 100; x, z = p @ X, p @ G; p = at(x, H(x, z) + 22, z)
            if np.linalg.norm(p) < 1100:
                w.part = "tyre tracks"; w.plate(p, U, d, (32, 11, 17), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d_ = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d_ * 1130, d_, W.BED)
    first(w, "small driver", "small driver head", "small arms", "small legs", "headlamps", "great bonnet", "tyre tracks")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 60, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 940, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(520, -170, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Holdverystill", "membrane": "Caravan", "cytoplasm": ("Mirage", "even"), "sky": "Cameltrain"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Camel", "Time"), ("Vulture", "Space"), ("Gazelle", "Mass"), ("Scarab", "Charge"), ("Fennec", "Space"), ("DesertLocust", "Time"))]
HIVES = []
