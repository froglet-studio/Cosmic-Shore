"""In the middle of a very dry place there is a bush. It is about as high as your knee. There is nothing else to see, unless you look underneath, where it has gone down, and round the core, and down, and it has not stopped until it found some water.

It does not mention it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "deeproot"
SEED = 4937
NAME = "You Should See the Rest of It"
DESCRIPTION = "People do walk past it. It is a bush. It is grey, and it has got eleven leaves, and a beetle. They say is that all there is. There is a well man, though, and he was digging a well once, and he had gone down past the sand, and the red stone, and the shells, and the other sand, and he was so far down that the sky was a sixpence. And there was a root there, going the other way. It said nothing. It was in a hurry. They had been at it a hundred years, those two, the one on the top and the one on the bottom, and the one on the bottom sends the water up, and the one on the top sends down what it is like out. Hot, mostly. It is the same bush. It is as tall as a cathedral and nearly all of that is manners. Fly down from the beetle, in between the big ones, once round the light where they part to let it by, and then follow the thin one, right down, to where it is dark, and there is a very small drip."
ORIGIN = {
    "maker": "a hundred years of going down",
    "today": "a flora is on the top, being looked at",
    "needs": "a flora is by the water, and has not told the others",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; ang = lambda a: X * math.cos(a) + G * math.sin(a)
    NR = 9; ends = []
    for k in range(NR):                                         # the big ones, which part to let the light by
        a0 = math.tau * k / NR + 0.35; q = []
        for s in np.linspace(0, 1, 46):
            R = 50 + (500 + 50 * math.sin(1.9 * k)) * max(0, math.sin(math.pi * s)) ** 0.62 + 16 * math.sin(11 * s + k); a = a0 + 1.5 * s + 0.12 * math.sin(7 * s + 2 * k); q.append(at(0, 770 - 1480 * s, 0) + ang(a) * R)
        w.part = "great roots"; T.stem(w, W.resample(q, 31), lambda s, k=k: (62 + 12 * math.sin(2.2 * k)) * (1 - 0.50 * s) + 5 * math.sin(20 * s), 9, 31, subject, thick=8)
        for m in range(6):                                      # and what they send out on the way
            i = 7 + 6 * m; p = q[i]; o = W.unit(p - U * (p @ U)); t = np.cross(U, o); e = 1 if (m + k) % 2 else -1; ln = 330 + 90 * math.sin(3 * m + k); z = [p + o * 26 + (o * (0.86 * v) + t * e * (0.5 * v + 0.12 * math.sin(6 * v)) - U * (0.55 * v * v + 0.1 * v)) * ln for v in np.linspace(0, 1, 13)]; z = [c for c in z if 440 < np.linalg.norm(c) < 1110]
            if len(z) > 4:
                w.part = "side roots"; T.stem(w, W.resample(z, 36), lambda s: 23 * (1 - 0.7 * s), 4, 36, leaf_, thick=14); c = z[len(z) // 2]
                rod_([c + (o * 0.3 * v - t * e * 0.55 * v - U * 0.6 * v) * 170 for v in np.linspace(0.12, 1, 7)], 14, 13, subject, "root hairs", 30)
        ends.append(q[-1])
    low = at(0, -700, 0)
    for k in range(5):                                          # the last ones, down into the water
        o = ang(math.tau * k / 5); q = [low + o * 60, low + o * 90 - U * 90, low + o * (150 + 40 * math.sin(k)) - U * 190, low + o * (150 + 70 * k) - U * 262]; w.part = "great roots"; T.stem(w, W.resample(q, 24), lambda s: 34 - 20 * s, 6, 24, subject, thick=11)
    for j in range(6):                                          # some water
        r = 110 + 88 * j; y = -985 + 0.0003 * r * r; rod_([at(r * math.cos(b), y + 6 * math.sin(5 * b + j), r * math.sin(b)) for b in np.linspace(0, math.tau * 0.985, 14 + 8 * j)], 58, 20, leaf_, "great water", 58)
    for q, (y, thick) in enumerate(((640, 22), (330, 16), (20, 26), (-290, 16), (-560, 24))):   # what it went through
        n = 46
        for i in range(n * 2):
            a = math.tau * (i // 2 + 0.5 * (i % 2)) / n + 0.03 * math.sin(i); r = 1000 - 74 * (i % 2); r = min(r, math.sqrt(1095 ** 2 - y * y) - 74 * (i % 2)); o = ang(a); cut_ = 0.50 + 0.22 * math.sin(3 * q + 1)
            if o @ G > cut_ or math.sin(5 * a + 2 * q) > 0.86:
                continue
            w.part = "great strata"; w.plate(o * r + U * (y + 26 * math.sin(3 * a + q)), W.unit(U + 0.2 * o * math.sin(4 * a)), np.cross(U, o), (70, thick, math.tau * r / n * 0.92), second)
    for i in range(170):                                        # the top, where there is nothing to see
        a = i * W.GOLDEN; r = 690 * math.sqrt((i + 0.8) / 170); p = ang(a) * r + U * (836 - 0.00022 * r * r + 10 * math.sin(r / 60 + 2 * a))
        if 120 < r and np.linalg.norm(p) < 1120:
            w.part = "great ground"; w.plate(p, W.unit(U + 0.0004 * p - 0.0004 * U * (p @ U)), W.unit(X + 0.5 * math.sin(i) * G), (88, 14, 88), second)
    b0 = at(0, 800, 0)                                          # the bush
    for k in range(11):
        o = ang(math.tau * k / 11 + 0.3 * math.sin(k)); h = 150 + 40 * math.sin(2 * k); q = [b0 + o * 20, b0 + o * 50 + U * h * 0.45, b0 + o * (80 + 14 * (k % 3)) + U * h]; rod_(W.resample(q, 24), 18, 18, leaf_, "small bush", 26)
        for m in range(4):
            c = q[-1] - (q[-1] - q[1]) * (0.25 * m) + np.cross(U, o) * (26 if m % 2 else -26); w.part = "small leaves"; w.plate(c, W.unit(o + 0.5 * U), W.unit(U + 0.3 * o), (34, 11, 46), leaf_)
    f = W.unit(X * 0.5 + G); bt = at(150, 872, 250); sd = np.cross(U, f); solid(bt, (sd, U, f), (40, 32, 54), 30, (24, 13, 24), lambda e: subject, "small beetle"); solid(bt + f * 66 - U * 4, (sd, U, f), (24, 21, 20), 10, (18, 11, 18), lambda e: leaf_, "small beetle head")
    for e in (-1, 1):
        for m in (-1, 0, 1):
            rod_([bt + sd * e * 40 + f * 30 * m - U * 10, bt + sd * e * 72 + f * 42 * m + U * 8, bt + sd * e * 86 + f * 50 * m - U * 34], 13, 13, leaf_, "small beetle legs", 26)
    for i, (a, y, r) in enumerate(((0.4, 200, 830), (2.7, -110, 850), (4.6, 460, 760), (5.6, -420, 830), (1.4, -430, 860), (3.6, 180, 850))):    # things that have been down there a while
        o = ang(a); c = o * r + U * y; t = np.cross(U, o)
        rod_([c + (t * math.cos(b) + U * math.sin(b)) * (92 - 11 * b) for b in np.linspace(0, 6.4, 22)], 34, 26, leaf_, "shells", 26)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small beetle", "small beetle head", "small beetle legs", "small leaves", "small bush", "root hairs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, -160, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 980, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -640, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Wishingwell", "membrane": "Itiscoming", "cytoplasm": ("Nohurry", "layers"), "sky": "Andthenthemouse"}
FLORA = [
    {"species": "Clubmoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dungbeetle", "Time"), ("Jerboa", "Space"), ("Pipa", "Mass"), ("AntLion", "Charge"), ("CaveFish", "Space"), ("Isopod", "Time"))]
HIVES = []
