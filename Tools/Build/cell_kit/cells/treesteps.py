"""Five trees caught creeping up on the core, every one of them stopped with a root in the air and its boughs out and its eyes very wide, pretending to be a wood.

One of them is wobbling.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "treesteps"
SEED = 3923
NAME = "They Only Do It When You Blink"
DESCRIPTION = "There was one by the gate, and I thought, was that there before? And I looked at it, and it was a tree. It was being a tree as hard as it could. And I went back to what I was doing. And there was a sort of a creak. And I turned round, and there were three. And one of them had got its foot up. And it looked at me, and I looked at it, and a leaf came off. And I said, I saw that. And nobody said anything. And you know the way that you hold your breath, and it makes you want to laugh? One of them was doing that. You could see it going all the way up. And the fat one at the back has been in the same place since Thursday, he is no good at it at all, he only wants to know what is going on. And I turned round again, really slowly. And I counted three. And something put its twig on my shoulder. Fly in between the arms, round the light, under a foot, and out past the wobbly one. Your go."
ORIGIN = {
    "maker": "five bored oaks, a clearing, and somebody who kept turning round",
    "today": "a flora stays where it is",
    "needs": "a flora that stays where it is as long as you are looking",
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
    def tree(ang, r, k, step, arms, wob, open_):
        c0 = P(math.cos(ang) * r, 0, math.sin(ang) * r); gy = land(c0 @ S, c0 @ G) + 16; inw = W.unit(-c0); f = W.unit(0.35 * inw + 0.85 * G * (1 if math.sin(ang) < 0.75 else -0.3)); x = np.cross(U, f); up = W.unit(U + inw * 0.16 + x * wob)
        hip = c0 + U * (gy + 190 * k); top = hip + up * 330 * k; at = lambda a, b, c: hip + (x * a + up * b + f * c) * k
        w.part = "great trunks"; body = [hip - up * 26 * k, hip + up * 90 * k + x * 10 * k, hip + up * 210 * k, top]
        T.stem(w, W.resample(body, 34), lambda t: (92 - 26 * math.sin(math.pi * min(1, t * 1.1))) * k, 12, 34, second, thick=11)
        for s in (-1, 1):                                       # got its foot up
            lift = step if s > 0 else 0; d = inw * (1 if s > 0 else -0.7) + x * s * 0.35; kn = hip + x * s * 70 * k + d * 70 * k - U * (70 - 90 * lift) * k; ft = c0 + x * s * 84 * k + d * (170 if s > 0 else 120) * k + U * (gy + 26 + 150 * lift * k)
            run = W.resample([hip + x * s * 34 * k - up * 10 * k, kn, ft], 30); w.part = "great roots"; T.stem(w, run, lambda t: (56 - 22 * t) * k, 8, 30, second, thick=11)
            e0 = W.unit(d + U * 0.35 * lift)
            for m in (-1, 0, 1):
                e = W.unit(e0 + np.cross(U, e0) * m * 0.75 - U * (0.5 if lift else 0.12)); rod_([ft + e * 14 * k, ft + e * 74 * k, ft + e * 126 * k - U * 14 * k], 26 * k, 22 * k, leaf_, "great root toes", 28)
            a0 = at(62 * s, 236, 0); el, hd = (at(a, b, c) for a, b, c in arms[0 if s < 0 else 1]); run = W.resample([a0, el, hd], 30); w.part = "great boughs"
            T.stem(w, run, lambda t: (38 - 18 * t) * k, 7, 30, second, thick=11); dd = W.unit(hd - el)
            for m in range(4):                                  # and its twigs out
                e = W.unit(dd + T.round_about(dd, 1.57 * m + 0.4) * 0.75); rod_([hd + e * 8, hd + e * 60 * k, hd + W.unit(e + 0.35 * inw) * 108 * k], 15 * k + 2, 13 * k + 2, leaf_, "great twigs", 26)
        for s in (-1, 1):                                       # its eyes very wide
            c = at(34 * s, 236, 84); w.part = "great eyes"
            for m in range(9):
                b = math.tau * m / 9; e = x * math.cos(b) + up * math.sin(b) * 1.15; w.plate(c + e * 31 * k + f * 14, W.unit(f + 0.5 * e), np.cross(f, e), (18 * k, 18, 21 * k), subject)
            w.plate(c + f * 18 + x * 7 * k * (1 if wob else -s), f, up, (22 * k, 18, 26 * k), leaf_)
        w.part = "great mouths"; c = at(0, 168, 84)
        for m in range(7):
            b = math.tau * m / 7; e = x * math.cos(b) * (1 if open_ else 1.7) + up * math.sin(b) * (1.1 if open_ else 0.30); w.plate(c + e * 22 * k + f * 12, W.unit(f + 0.4 * W.unit(e)), W.unit(np.cross(f, e)), (14 * k, 16, 20 * k), subject)
        for i in range(int(52 * k)):                            # a leaf came off
            b = i * W.GOLDEN; h = -0.25 + 1.25 * ((i + 0.5) / (52 * k)); q = math.sqrt(max(0, 1 - min(1, h) ** 2)); d = W.unit(P(q * math.cos(b), min(1, h), q * math.sin(b))); p = top + up * 60 * k + P(d @ S * 168, d @ U * 128, d @ G * 168) * k * (1 + 0.12 * math.sin(3 * i))
            if ok(p) and np.linalg.norm(p) < 1098:
                w.part = "great leaves"; w.plate(p, W.unit(d + 0.35 * T.round_about(d, i)), T.round_about(d, 2.1 * i), (54 * k, 14, 66 * k), subject)
    up2 = ((-150, 330, 60), (-190, 440, 110)); fw = ((120, 210, 110), (90, 250, 220)); fw2 = ((-120, 190, 110), (-80, 260, 215)); sh = ((-140, 170, 40), (-60, 120, 104)); ot = ((160, 260, 0), (300, 330, 10)); ot2 = ((-160, 250, 0), (-290, 300, -10)); hh = ((130, 330, 30), (150, 450, 60))
    for a_, r, k, st, ar, wb, op_ in ((0.72, 725, 1.10, 1.0, (fw2, fw), 0, True), (2.22, 730, 1.04, 0.35, (sh, hh), 0, False), (3.22, 710, 1.12, 1.15, (ot2, ot), 0.22, True), (-0.50, 720, 1.05, 0.6, (fw2, hh), 0, True), (4.35, 740, 1.10, 0.0, (up2, fw), 0, False)):
        tree(a_, r + 10, k * 1.42, st, ar, wb, op_)
    for i in range(46):                                         # where it had been
        a = i * W.GOLDEN; r = 500 + 470 * ((i * 0.7549) % 1); p = P(math.cos(a) * r, 0, math.sin(a) * r); p = p + U * (land(p @ S, p @ G) + 32)
        if ok(p) and clear(p, 200):
            w.part = "fallen leaves"; w.plate(p, W.unit(U + 0.5 * T.round_about(U, i)), T.round_about(U, 2 * i), (36, 10, 50), subject if i % 2 else second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great eyes", "great mouths", "great twigs", "great root toes", "great boughs", "great roots", "great trunks")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 40, 1098).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 330, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(440, 760, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(260, -320, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Marchers", "membrane": "Oldmanofthewood", "cytoplasm": ("Longstare", "even"), "sky": "Redwoods"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Flittermouse", "Space"), ("Moth", "Space"), ("Midge", "Time"))]
HIVES = []
