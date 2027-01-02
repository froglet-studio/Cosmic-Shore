"""Two people running as fast as they can on one floating log and getting nowhere, with the core going round underneath it like the sun in a puddle.

One of them has got wet socks already.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "logroll"
SEED = 4001
NAME = "You Must Never Look Up"
DESCRIPTION = "It is very simple. There is a log, and it is in the water, and there is one of you at that end and one of you at that end, and you both walk. And whoever is still there has won. And she has a beard, no, he has a beard, and she has won this for nine years, and she has not got her good boots on. And they started off ever so slowly, and they were quite polite. And he went a bit faster. So she went a bit faster. And the log does not mind. The log has gone round four hundred times, it has been out of the woods for a week and it thought it was having a rest. And now all of their legs have gone into a sort of a blur, and they are going at eleven miles an hour, and they have not moved. And he looks up. You must never look up. And she said, after you. Fly in under the log, round the light, up between the two of them, and out through the splash. He says that it was the sun in his eyes."
ORIGIN = {
    "maker": "a log, a lake, and nine years of the same lady winning",
    "today": "a flora stays where it grew",
    "needs": "a flora that has come out for the day, and is being run on",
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
    A, B = P(-820, 200, 560), P(820, 165, 560); ax = W.unit(B - A); run = [p for p in W.resample([A, (A + B) / 2 + G * 20, B], 44) if np.linalg.norm(p) < 1060]; R = 112
    w.part = "great log"; T.stem(w, run, lambda t: R + 5 * math.sin(17 * t), 17, 44, lambda a, i: subject if math.sin(3 * a + 0.35 * i) > 0.80 else second, thick=17)
    for s in (0, -1):                                           # it has been out of the woods for a week
        c = run[s] + W.unit(run[s] - run[1 if s == 0 else -2]) * 16; u = W.unit(np.cross(ax, G)); v = np.cross(ax, u); w.part = "great rings"
        for i, r in enumerate((26, 62, 98)):
            m = (4, 10, 15)[i]
            for j in range(m):
                b = math.tau * j / m; e = u * math.cos(b) + v * math.sin(b); w.plate(c + e * r, ax, np.cross(ax, e), (27, 13, math.tau * r / m * 0.88), leaf_ if i % 2 else subject)
    top = lambda s_: min(run, key=lambda p: abs(p @ S - s_)) + U * (R + 20)
    Q = 1.18
    for s, hat, body, tr, hk in ((-1, leaf_, subject, leaf_, 0), (1, leaf_, subject, leaf_, 1)):       # and you both walk
        t_ = top(330 * s); f = W.unit(P(-0.62 * s, 0, 0.8)) if s > 0 else W.unit(P(0.62, 0, 0.8)); up = W.unit(U + S * (0.20 if s > 0 else -0.05) - G * (0.16 if s > 0 else 0)); hip = t_ + U * (24 + 172 * Q)
        arms = (((-136, 150, -20), (-206, 210, 10)), ((140, 120, 20), (214, 160, 40))) if s > 0 else (((-96, 70, 40), (-70, 40, 110)), ((96, 70, -40), (100, 10, -90)))
        person(hip, up, f, Q, arms, (((-32, -64, 62), (-34, -120, 6)), ((32, -88, 8), (34, -168, -26))), hat, s > 0, body, subject, tr, "great runners", hk)
        for m in range(3):                                      # into a sort of a blur
            q = [hip + U * (-150 * Q + 62 * Q * math.sin(b)) + f * (30 + 84 * Q * math.cos(b)) + np.cross(U, f) * (m - 1) * 74 * Q for b in np.linspace(-0.6 + 0.5 * m, 1.7 + 0.5 * m, 5)]; rod_(q, 13, 13, second, "great blur", 34)
        if hk:                                                  # he has a beard
            hd = hip + (W.unit(up) * 198 + f * 8) * Q; ff = W.unit(f - up * (f @ up)); xx = np.cross(W.unit(up), ff); [rod_([hd + ff * 58 * Q + xx * a * 24 * Q - U * 44 * Q, hd + ff * 70 * Q + xx * a * 20 * Q - U * (100 - 12 * abs(a)) * Q], 30, 22, leaf_, "great beard", 40) for a in (-1, 0, 1)]
    for i in range(6):                                          # it has gone round four hundred times
        s_ = -640 + 256 * i; c = min(run, key=lambda p: abs(p @ S - s_))
        for m in range(1):
            q = [c + (G * math.cos(b) + U * math.sin(b)) * (R + 62) for b in np.linspace(-2.6, 0.5, 9)]; rod_(q, 16, 14, leaf_, "great spin", 44); e = q[-1]; rod_([e + G * 44 - U * 34, e + U * 8, e - G * 50 - U * 26], 16, 14, leaf_, "great spin", 40)
    for i in range(150):                                        # the splash
        a = i * W.GOLDEN; q = (i * 0.7549) % 1; s_ = -720 + 1440 * ((i * 0.5698) % 1); c = min(run, key=lambda p: abs(p @ S - s_)); b = -2.7 + 1.5 * q; p = c + (G * math.cos(b) + U * math.sin(b)) * (R + 90 + 170 * ((i * 0.3247) % 1)) + S * (s_ - c @ S)
        if ok(p) and np.linalg.norm(p) < 1085:
            w.part = "splash"; w.plate(p, W.unit(p - c), T.round_about(W.unit(p - c), a), (26, 22, 34), leaf_)
    for i in range(5):                                          # the rings go out
        r = 470 + 130 * i; m = int(math.tau * r / 86)
        for j in range(m):
            b = math.tau * (j + 0.5 * (i % 2)) / m; p = P(math.cos(b) * r, 0, math.sin(b) * r); p = p + U * (land(p @ S, p @ G) + 40)
            if ok(p):
                w.part = "ripples"; w.plate(p, U, P(-math.sin(b), 0, math.cos(b)), (30, 20, 74), second if i % 2 else subject)
    for i in range(9):                                          # out of the woods
        b = math.pi * (1.02 + 0.96 * i / 8); p = P(math.cos(b) * (800 + 60 * (i % 2)), 0, math.sin(b) * (800 + 60 * (i % 2))); g0 = land(p @ S, p @ G); H = 900 + 240 * ((i * 0.618) % 1)
        rod_([p + U * (g0 + 26), p + U * (g0 + H * 0.3)], 34, 34, second, "pines", 44)
        for k in range(7):
            q = H * 0.20 * (1 - 0.13 * k); m = max(4, 10 - k); c = p + U * (g0 + H * (0.24 + 0.115 * k))
            for j in range(m):
                v = math.tau * (j + 0.5 * (k % 2)) / m; o = P(math.cos(v), 0, math.sin(v)); e = c + o * q * 0.62
                if ok(e) and np.linalg.norm(e) < 1090:
                    w.part = "pines"; w.plate(e, W.unit(U * 0.75 + o * 0.66), W.unit(o * 0.75 - U * 0.66), (math.tau * q / m * 0.60, 14, q * 0.92), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great beard", "great runners face", "great runners hat", "great runners hands", "great runners boots", "great runners arms", "great runners legs", "great runners body", "great runners head", "great log", "great rings", "great blur", "great spin")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, -40, 1098).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-620, 520, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 940, 430).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(120, -330, 1030).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Logrollers", "membrane": "Highdive", "cytoplasm": ("Workbench", "streams"), "sky": "Itwasntverysteep"}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Midge", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Siskin", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
