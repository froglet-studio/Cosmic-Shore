"""A horn of plenty woven out of willow, curled right round the core, and a whole wood coming out of the end of it. Pines, apples, acorns, toadstools and a great many leaves, all at once.

Nobody knows how you turn it off.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "plentyhorn"
SEED = 4703
NAME = "There Is Far Too Much, Do Take Some"
DESCRIPTION = "It came in the post. It said on it, never empty, and she thought that would be handy. She thought it would be a few plums. So she put it on the table and tipped it up, and there was a plum. And there were eight plums, and then there were toadstools, and then the front end of a pine tree. There is not a table now. There are apples in the bath. She has been up and down the road with them and nobody will come to the door. She has read the paper that came with it, both sides, and it says how you start it. Do take some. Take a bag. Take a tree. There is an owl come out that was not even cross. Fly in round the light, along the inside of the curl where it is only the size of a drainpipe, over the back of the horn, and out through the front with everything else. Mind the pine. Have you got a wheelbarrow."
ORIGIN = {
    "maker": "a basket maker who did not read the paper that came with it",
    "today": "a flora came out of it behind the plums and is stopping",
    "needs": "a flora is still inside and says that there is a lot more",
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
    X = -S; f = W.unit(G + 0.12 * U - 0.16 * X); r_ = W.unit(np.cross(U, f)); r_ = r_ if r_ @ X > 0 else -r_; u_ = np.cross(f, r_); u_ = u_ if u_ @ U > 0 else -u_; ar = lambda q: r_ * math.cos(q) + u_ * math.sin(q)
    QA, QB = 1.75, 6.02; rd = lambda s: 24 + 236 * max(0.0, s) ** 1.25 + 34 * max(0, (s - 0.93) / 0.07) ** 2; qq = lambda s: QA + (QB - QA) * s; DD = lambda s: 612 + 0.50 * rd(s) + 60 * max(0, 0.2 - s) / 0.2
    CN = lambda s: ar(qq(s)) * DD(s) + f * (20 - 60 * s)
    def tube(a, s, k=0.0):
        c = CN(s); t = W.unit(CN(min(1, s + 0.005)) - CN(s - 0.005)); o = W.unit(ar(qq(s)) - t * (ar(qq(s)) @ t)); return c + (o * math.cos(a) + f * math.sin(a)) * (rd(s) + k)
    NA, NS = 29, 96; ss = np.linspace(0.0, 1.0, NS) ** 0.93; aa = np.linspace(0, math.tau, NA)
    w.part = "great wicker"; T.sheet(w, lambda a, s: tube(a, s, 7 * math.cos(math.pi * (round(a * (NA - 1) / math.tau) + round((s ** (1 / 0.93)) * (NS - 1))))), aa, ss, subject, thick=10)
    for k in range(11):                                         # hoops of thicker willow
        s = 0.08 + 0.083 * k; rod_([tube(a, s, 20) for a in np.linspace(0, math.tau, 13 + 3 * k)], 24, 20, second, "great hoops", 34)
    for z in range(2):                                          # a plait round the mouth
        rod_([tube(a, 0.995, 24 + 17 * math.cos(9 * a + math.pi * z)) + ar(qq(1) + math.pi / 2) * 16 * math.sin(9 * a + math.pi * z) for a in np.linspace(0, math.tau, 85)], 32, 28, second, "great plait", 34)
    c0 = CN(0); t0 = -W.unit(CN(0.01) - CN(0)); o0 = ar(QA)     # and a curl at the small end
    rod_([c0 + t0 * 12] + [c0 + t0 * 20 + o0 * 96 + (-o0 * math.cos(v) + t0 * math.sin(v)) * (96 - 13 * v) for v in np.linspace(0.05, 5.4, 26)], 40, 36, second, "great curl", 32)
    def way(L, ox, oy):                                         # everything goes the way the horn is pointing
        g = max(0.0, L) / 760; q = QB + L / 760; k = 1 + 0.62 * min(1.2, max(0, g)); return ar(q) * max(478, DD(1) + ox * k + 20 * g) + f * (-40 + oy * k)
    def pine(ox, oy, L0, H, z):
        cn = lambda v: way(L0 + H * v, ox, oy); w.part = "pine trunks"; T.stem(w, W.resample([cn(v) for v in np.linspace(-0.25, 0.5, 6)], 24), lambda s: 15, 5, 24, second, thick=11)
        for y, r in ((0.20, 0.31), (0.42, 0.25), (0.63, 0.19), (0.82, 0.125)):
            ax = W.unit(cn(y + 0.05) - cn(y)); g = W.unit(np.cross(ax, f)); y2 = np.cross(ax, g); w.part = "great pines"
            T.sheet(w, lambda b, v: cn(y + 0.24 - 0.27 * v) + (g * math.cos(b) + y2 * math.sin(b)) * H * r * (0.10 + 0.9 * v) * (1 + 0.09 * v * math.cos(7 * b)), np.linspace(0, math.tau, 15), np.linspace(0, 1, 5), leaf_, thick=9)
    for ox, oy, L0, H in ((40, -110, 60, 600), (-130, -60, 90, 470), (150, 10, 40, 520), (30, 90, 130, 520), (190, -130, 70, 400), (-60, 150, 90, 360), (190, 150, 60, 360)):
        pine(ox, oy, L0, H, 0)
    def ball(p, R, dom, tag, ax):                               # apples
        g = W.unit(np.cross(ax, f + 0.1 * r_)); solid(p, (g, np.cross(ax, g), ax), (R, R, R * 0.92), 34, (R * 0.44, 13, R * 0.44), lambda e: dom, tag); w.part = "great stalks"
        w.plate(p + ax * (R + 16), g, ax, (13, 13, 38), subject); w.plate(p + ax * (R + 16) + g * 32, W.unit(ax - 0.4 * g), g, (30, 10, 46), leaf_)
    for n, (ox, oy, L, R) in enumerate(((-150, 90, 60, 66), (110, 190, 40, 74), (-20, 210, 60, 62), (230, 60, 40, 60), (-190, -60, 40, 52), (30, 30, 60, 70), (300, 130, 210, 50), (-120, 210, 230, 46), (250, -40, 360, 44))):
        ball(way(L, ox, oy), R, second, "great apples", W.unit(U + 0.5 * math.sin(2 * n) * r_ + 0.5 * math.cos(3 * n) * f))
    for n, (ox, oy, L, R) in enumerate(((190, 130, 60, 50), (-90, 170, 90, 46), (90, 120, 110, 48), (-210, 40, 110, 42), (310, 20, 120, 44), (160, 230, 190, 42))):     # acorns
        p = way(L, ox, oy); ax = W.unit(math.sin(1.9 * n) * r_ + math.cos(1.3 * n) * U + 0.5 * f); g = W.unit(np.cross(ax, f + 0.13 * r_)); fr = (g, np.cross(ax, g), ax)
        solid(p + ax * 20, fr, (R * 0.72, R * 0.72, R * 1.12), 26, (R * 0.44, 12, R * 0.5), lambda e: second, "great acorns", lambda e: e[2] > -0.35); solid(p - ax * 14, fr, (R * 0.90, R * 0.90, R * 0.74), 26, (R * 0.44, 14, R * 0.44), lambda e: subject, "great cups", lambda e: e[2] < 0.1)
    for n, (ox, oy, L, R) in enumerate(((-190, 150, 10, 96), (230, 190, 30, 110), (-20, 250, 30, 90))):     # toadstools
        a = way(L - 60, ox * 0.8, oy * 0.8); b = way(L + 150, ox * 1.05, oy * 1.1); ax = W.unit(b - a); g = W.unit(np.cross(ax, f + 0.1 * r_)); y2 = np.cross(ax, g); w.part = "great stems"; T.stem(w, W.resample([a, (a + b) / 2, b], 26), lambda s: 24, 8, 26, leaf_, thick=11)
        w.part = "great caps"; T.sheet(w, lambda v, e: b + (g * math.cos(v) + y2 * math.sin(v)) * R * math.cos(e) + ax * R * 0.72 * math.sin(e), np.linspace(0, math.tau, 23), np.linspace(0.0, 1.45, 7), second, thick=12)
        for i in range(9):
            v = i * W.GOLDEN; e = 0.25 + 1.1 * ((i * 0.618) % 1); q = b + (g * math.cos(v) + y2 * math.sin(v)) * (R + 13) * math.cos(e) + ax * (R * 0.72 + 13) * math.sin(e); w.part = "great spots"; w.plate(q, W.unit(q - b), ax, (24, 11, 24), subject)
    for i in range(60):                                         # and a great many leaves, over the edge
        a = math.tau * i / 60 + 0.05 * math.sin(5 * i); s = 1.0; e0 = tube(a, 0.985, 60); t = ar(QB + math.pi / 2); o = W.unit(tube(a, 0.98, 60) - CN(0.98)); d = W.unit(o * (0.75 + 0.3 * math.sin(3 * i)) - t * (0.7 * math.sin(1.7 * i)) + 0.2 * f); n_ = W.unit(np.cross(d, np.cross(t, d)))
        for h in range(3):
            w.part = "great leaves"; w.plate(e0 + d * (22 + 38 * h) - n_ * 5 * h * h, n_, d, ((38, 62, 34)[h], 11, 38), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great spots", "great apples")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 200, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(700, -420, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Nobodyaskedforanother", "membrane": "Dresser", "cytoplasm": ("Latenightjazz", "clumps"), "sky": "Pantry"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rupicola", "Time"), ("Cacatua", "Space"), ("Dynastes", "Mass"),
    ("Wasp", "Charge"), ("Babirusa", "Space"), ("Butterfly", "Time"))]
HIVES = []
