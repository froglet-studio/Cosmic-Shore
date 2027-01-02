"""A great round tree that somebody is painting for the autumn by hand, one leaf at a time, and he has got exactly halfway round.

He has a pot, a plank, and until Thursday.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "autumnpaint"
SEED = 4159
NAME = "He Has Got As Far As the Elbow"
DESCRIPTION = "People think it just happens. People think that it gets a bit cold and they all go orange by themselves. It is a man. He is called round every year, about the end of September, and he does them all, by hand, he does both sides. And he has got a plank, and he has got two ladders, and he has got a big brush for the outsides and a little one for the oaks. And he has done from there, all the way round, to there. And that is where he had his sandwich. And they keep falling off, you see. He gets one done, and he does the edges, and it is lovely, and he leans back to have a look, and off it comes. And he has never said a word about it. And if you find one that is half and half, that is not the weather, that is when the telephone rang. Fly in on the green side, round the light, along the line where he has got to, and out through the wet ones. Do not touch. You will have it on your sleeve till spring."
ORIGIN = {
    "maker": "one man, one pot of orange, and every tree there is",
    "today": "a flora changes colour",
    "needs": "a flora that stands still for it, and tries not to laugh when he does the edges",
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
    line_ = lambda d: d @ S + 0.16 * math.sin(5 * (d @ U)) + 0.08 * math.sin(9 * (d @ G))         # that is where he had his sandwich
    N = 1150
    for i in range(N):                                          # one leaf at a time
        h = 1 - 1.72 * (i + 0.5) / N; a = i * W.GOLDEN; q = math.sqrt(1 - h * h); d = P(math.cos(a) * q, h, math.sin(a) * q)
        if d @ G > 0.86:
            continue
        lump = 0.10 * math.sin(4 * a + 3 * h) + 0.08 * math.sin(7 * h + 2 * a); r = 690 + 260 * lump + 24 * (i % 3); p = d * r; n = W.unit(d + 0.5 * T.round_about(W.unit(d), 2.4 * i)); al = T.round_about(n, 0.9 * i); col = subject if line_(d) < 0 else leaf_
        if p @ U < land(p @ S, p @ G) + 90:
            continue
        w.part = "great leaves"; w.plate(p, n, al, (58, 13, 40), col); w.plate(p + al * 37, n, al, (34, 12, 30), col); w.part = "great stalks"; w.plate(p - al * 33, n, al, (11, 11, 22), second)
    for m in range(5):                                          # a trunk each side of the light, and boughs
        v = math.tau * (m + 0.75) / 5; o = P(math.cos(v), 0, math.sin(v)); q = [o * 300 + U * (land(0, 0) + 40), o * 420 - U * 440, o * 560 - U * 260, o * 610 + U * 40, o * 520 + U * 330, o * 300 + U * 520]; run = [p for p in W.resample(q, 46) if ok(p)]; w.part = "great boughs"; T.stem(w, run, lambda t: 74 - 52 * t, 10, 46, second, thick=16, furrow=0.1)
    for i in range(170):                                        # and off it comes
        a = i * W.GOLDEN; r = 260 + 700 * math.sqrt((i * 0.7549) % 1); p = P(-abs(math.cos(a)) * r if i % 5 else math.cos(a) * r, 0, math.sin(a) * r); fall = 0 if i % 3 else 60 + 420 * ((i * 0.31) % 1); p = p + U * (land(p @ S, p @ G) + 32 + fall)
        if ok(p) and np.linalg.norm(p) < 1090 and (fall == 0 or np.linalg.norm(p) > 780):
            n = W.unit(U + (1.2 if fall else 0.2) * T.round_about(U, 3 * a)); w.part = "fallen leaves"; w.plate(p, n, T.round_about(n, a), (44, 11, 58), subject)
    PX = -400; y0 = -190                                 # he has got a plank, and he has got two ladders
    for s in (-1, 1):
        x0 = PX + s * 170; z1 = 740; g0 = land(x0, z1) + 22
        for k in (-1, 1):
            rod_([P(x0, g0, z1 + k * 70), P(x0, y0 + 40, z1 + k * 22)], 25, 22, leaf_, "great ladders", 46)
        for v in np.arange(0.10, 0.96, 0.105):
            q = P(x0, g0 + (y0 + 40 - g0) * v, z1 + 70 + (22 - 70) * v); rod_([q - S * 46, q + S * 46], 17, 16, leaf_, "great ladders", 46)
    for i in range(11):
        for j in range(2):
            w.part = "great plank"; w.plate(P(PX + 44 * (i - 5), y0 + 62 - 10 * math.cos((i - 5) / 5 * 1.3), 740 + 44 * (j - 0.5)), U, S, (42, 20, 42), second)
    Q = 1.0; h = P(PX - 60, y0 + 74 + 176 * Q, 742); f = W.unit(P(0.85, 0, 0.1)); person(h, U, f, Q, (((-92, 110, 60), (-60, 190, 130)), ((94, 30, 40), (100, -40, 70))), (((-30, -88, 6), (-38, -172, 0)), ((30, -88, 6), (38, -172, 0))), leaf_, True, leaf_, second, second, "great painter")
    x = np.cross(U, f); b0 = h + (x * -60 + U * 190 + f * 130) * Q; bd = W.unit(f * 0.8 + U * 0.45); rod_([b0 - bd * 90, b0 + bd * 90], 18, 18, second, "great brush", 44); by = np.cross(bd, x)
    for i in range(3):
        for j in range(3):
            w.part = "great brush"; w.plate(b0 + bd * (116 + 38 * i) + x * 26 * (j - 1), by, bd, (24, 40 - 6 * i, 36), leaf_ if i == 0 else subject)
    c = P(PX + 165, y0 + 128, 742)                              # one pot of orange
    for i in range(3):
        for j in range(11):
            v = math.tau * j / 11; o = S * math.cos(v) + G * math.sin(v); w.part = "great pot"; w.plate(c + o * 52 + U * 32 * (i - 1), o, U, (math.tau * 52 / 11 * 0.93, 16, 30), subject if i == 2 or (i == 1 and j % 3 == 0) else leaf_)
    [rod_([c + S * -52 + U * 44, c + U * 110, c + S * 52 + U * 44], 11, 11, second, "great pot", 32)]
    for k, (s_, L) in enumerate(((-290, 150), (-236, 230), (-190, 90))):
        for z in range(int(L / 34)):
            w.part = "drips"; w.plate(P(s_, y0 + 20 - 34 * z, 768), G, U, (15, 15, 30), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great painter face", "great painter hat", "great painter hands", "great painter boots", "great painter arms", "great painter legs", "great painter body", "great brush", "great pot", "great plank", "great ladders", "drips")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 80, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 60, 890).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 800, 720).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -330, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Thecoral", "membrane": "Fourseasons", "cytoplasm": ("Harvest", "layers"), "sky": "Nutgatherers"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Moth", "Time"))]
HIVES = []
