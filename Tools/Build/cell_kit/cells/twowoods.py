"""Two woods with the core between them, one growing up off the floor and one growing down off the ceiling, and their tops nearly touching.

Each of them thinks that the other one is upside down.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "twowoods"
SEED = 4049
NAME = "One of Us Is the Wrong Way Up"
DESCRIPTION = "This is the wood. It is a perfectly ordinary wood. It has a floor, and the trees come up out of it, and there is a man, and he has got a dog. And he looked up, one morning, and there was a man. And he had a dog. And they were on the ceiling. And they both said, are you all right up there? And they both said, I am not up here. And there is a cottage, and the smoke comes down out of it. And there is a very old lady with a swing, and it is hanging up. And they have had meetings. They have thrown a ball, to see what it would do, and it went half way, and it stopped, and it has got quite hot. That is it there. And you will have to choose, you know, when you come in, you will have to come in one way up or the other. And one of them is going to say, there you are, you see. Fly in along the middle, round the light, up among the tops of these ones, and then down among the tops of those. Nobody will mind. They will both think that you are showing off."
ORIGIN = {
    "maker": "one floor, one ceiling, and two dogs",
    "today": "a flora grows up",
    "needs": "a flora that grows up, whichever way that is",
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
    R0 = 1035                                                   # and there is a ceiling
    for i, e in enumerate(W.fibonacci(1300)):
        e = np.asarray(e)
        if e[1] > 0.40:
            p = (S * e[0] + U * e[1] + G * e[2]) * R0; w.part = "ceiling"; w.plate(p, W.unit(p), T.round_about(W.unit(p), i), (82, 11, 90), second)
    roof = lambda s_, g_: math.sqrt(max(1, R0 ** 2 - s_ ** 2 - g_ ** 2)); taken = []
    def tree(b, up, H, r, crown, trunk, kind, sd):
        x = T.round_about(up, sd); y = np.cross(up, x); lean = 0.05; pts = [b + up * 24 + (up + x * lean * math.sin(sd)) * v for v in np.arange(0, H * 0.66, 60)]; pts = [p for p in pts if 500 < np.linalg.norm(p) < 1085]
        if len(pts) < 3:
            return
        w.part = "great trunks"; T.stem(w, pts, lambda t: r * (1.35 - 0.7 * t), 8, 60, trunk, thick=8)
        if kind == 0:                                           # a round one
            n = 92; c = b + up * H * 0.80
            for k in range(n):
                a = k * W.GOLDEN; h = 1 - 1.75 * (k + 0.5) / n; q = math.sqrt(1 - h * h); d = x * q * math.cos(a) + y * q * math.sin(a) + up * h; p = c + d * H * 0.30 * (1 + 0.12 * math.sin(3 * a))
                if ok(p) and np.linalg.norm(p) < 1090:
                    w.part = "great crowns"; w.plate(p, W.unit(d), T.round_about(W.unit(d), k), (H * 0.098, 12, H * 0.115), crown)
        else:                                                   # and a pointed one
            for k in range(7):
                q = H * 0.30 * (1 - 0.125 * k); m = 10 - k; c = b + up * H * (0.30 + 0.10 * k)
                for j in range(m):
                    v = math.tau * (j + 0.5 * (k % 2)) / m; o = x * math.cos(v) + y * math.sin(v); p = c + o * q * 0.64
                    if ok(p) and np.linalg.norm(p) < 1090:
                        w.part = "great crowns"; w.plate(p, W.unit(up * 0.72 + o * 0.7), W.unit(o * 0.72 - up * 0.7), (math.tau * q / m * 0.58, 14, q * 0.9), crown)
    for i in range(38):
        a = i * W.GOLDEN; r = 330 + 540 * ((i * 0.7549) % 1); s_, g_ = math.cos(a) * r, math.sin(a) * r
        top = i % 2 == 0
        if top and r > 900 or (abs(s_) < 330 and g_ > 420):
            continue
        b = P(s_, roof(s_, g_) if top else land(s_, g_), g_); H = (560 + 200 * ((i * 0.5698) % 1)) if r > 520 else 340
        if any(np.linalg.norm(b - q) < 190 for q in taken):
            continue
        taken.append(b); tree(b, -U if top else U, H, 26 + 10 * (i % 3), subject if top else leaf_, second if top else leaf_, (i // 2) % 2, i)
    for up, s_, g_, tag in ((U, 190, 760, "great man"), (-U, -150, 610, "great other man")):         # are you all right up there
        y = land(s_, g_) if up is U else roof(s_, g_); Q = 1.35; col = leaf_ if up is U else subject; hip = P(s_, y, g_) + up * (24 + 176 * Q); f = W.unit(P(-0.25, 0, 0.9)); person(hip, W.unit(up + 0.10 * f), f, Q, (((-94, 160, 24), (-120, 246, 40)), ((92, 60, 20), (110, -10, 60))), (((-30, -88, 6), (-34, -172, 0)), ((30, -88, 6), (34, -172, 0))), second if up is U else leaf_, True, subject if up is U else second, subject, second, tag)
        x = np.cross(up, f); d = P(s_, y, g_) + x * 230 + up * 96; df = W.unit(f * 0.3 - x)
        solid(d, (np.cross(up, df), up, df), (36, 38, 72), 34, (30, 18, 31), subject, "great dogs"); h = d + df * 78 + up * 48; solid(h, (np.cross(up, df), up, df), (30, 30, 40), 24, (25, 16, 26), subject, "great dogs"); xx = np.cross(up, df)
        for sx in (-1, 1):
            [rod_([d + xx * sx * 24 + df * z - up * 30, d + xx * sx * 24 + df * z - up * 78], 18, 17, subject, "great dogs", 26) for z in (-44, 44)]; rod_([h + xx * sx * 26 + up * 22, h + xx * sx * 40 - up * 10], 20, 13, second, "great dogs", 30)
        rod_([d - df * 70 + up * 20, d - df * 110 + up * 74], 15, 14, subject, "great dogs", 30); rod_([hip + x * 110 * Q + up * -10 * Q + f * 60 * Q, (hip + x * 110 * Q + h) / 2 - up * 26, h - df * 20 + up * 30], 8, 8, leaf_, "great dogs", 40)
    for up, s_, g_ in ((-U, 330, 330), (U, -520, 560)):         # and the smoke comes down out of it
        y = land(s_, g_) if up is U else roof(s_, g_); c = P(s_, y, g_) + up * 28; w.part = "great cottages"; x = S; z = G; cl, rf = (leaf_, second) if up is U else (subject, leaf_)
        for i in range(4):
            for j in range(3):
                for s in (-1, 1):
                    if not (s > 0 and i in (1,) and j < 2):
                        w.plate(c + x * 46 * (i - 1.5) + up * (24 + 46 * j) + z * s * 78, z, up, (43, 18, 43), cl)
        for i in range(3):
            for j in range(4):
                for s in (-1, 1):
                    if j < 3 or i == 1:
                        w.plate(c + x * s * 100 + up * (24 + 46 * j) + z * 46 * (i - 1), x, up, (43, 18, 43), cl)
        for i in range(5):
            for s in (-1, 1):
                for m in range(3):
                    w.part = "great roofs"; w.plate(c + x * 50 * (i - 2) + up * (236 - 36 * m) + z * s * (18 + 36 * m), W.unit(up + s * z), W.unit(s * z - up), (47, 16, 46), rf)
        w.part = "great chimneys"; [w.plate(c + x * 70 + up * (236 + 34 * m), z, up, (34, 32, 32), cl) for m in range(2)]; q = c + x * 70 + up * 310; rod_([q, q + up * 60 + x * 20, q + up * 120 - x * 10, q + up * 190 + x * 26], 28, 13, second, "great smoke", 38)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great man face", "great man hat", "great man hands", "great man boots", "great man arms", "great man legs", "great man body", "great other man face", "great other man hat", "great other man hands", "great other man boots", "great other man arms", "great other man legs", "great other man body", "great dogs", "great smoke", "great chimneys", "great roofs", "great cottages")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-330, 40, 1045).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-960, -20, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 300, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -300, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Firs", "membrane": "Longships", "cytoplasm": ("Upsidedownday", "layers"), "sky": "Horizon"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Mass"), ("Moth", "Time"))]
HIVES = []
