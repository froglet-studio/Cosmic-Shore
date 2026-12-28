"""A man asleep under an apple tree with his hat over his eyes, and one apple that has just come off the branch above him.

It has about a second to go. It is a very important second.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "fallingapple"
SEED = 4019
NAME = "It Has Been Holding On Since May"
DESCRIPTION = "He is supposed to be thinking. He told everybody that he was going out here to have a think. And it is a warm afternoon, and he has had his lunch, and he has put his hat over his eyes so that he can think better. And you can hear him thinking, it is a sort of a snore. And up there, there is an apple. And it has been holding on since May. And it has just gone, tick. And it is on its way. And there is a worm in it, and he has come to the window, and he is looking down, and he has seen the hat. And all the other apples have seen it, and they are not saying a word. And in about a second there is going to be a bonk, and he is going to say ow, and then he is going to say, hang on. And everything will be different, there will be sums. But it has not got there yet. It is still only a nice afternoon. Fly in under the branches, round the light, down beside the apple, and out past his feet. He has got odd socks on."
ORIGIN = {
    "maker": "an apple tree, a big lunch, and a warm afternoon",
    "today": "a flora drops its fruit",
    "needs": "a flora that drops its fruit, once, at exactly the right moment",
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
    T_ = P(610, 0, -220); gy = land(T_ @ S, T_ @ G); w.part = "great trunk"; sp = W.resample([T_ + U * (gy + 24), P(640, -250, -180), P(560, 40, -170), P(520, 300, -140)], 42); T.stem(w, sp, lambda t: 142 - 46 * t + 70 * max(0, 0.18 - t) * 5, 15, 42, leaf_, thick=6)
    for m in range(6):
        b = math.tau * m / 6; e = P(math.cos(b), 0, math.sin(b)); q = T_ + U * gy; rod_([q + U * 120 + e * 110, q + U * 46 + e * 220, q + U * 28 + e * 300], 54, 34, leaf_, "great roots", 42)
    ends = (P(-560, 640, 420), P(-120, 780, 560), P(-700, 560, -260), P(-60, 860, -420), P(500, 820, 380), P(880, 480, -120), P(560, 740, -540)); tips = []
    for i, e in enumerate(ends):                                # one great roof of it over the core
        a = sp[-1] - U * 20 * i; md = (a + e) / 2 + U * 130 * (1 if abs(e @ S) < 800 else 0); r_ = [p for p in W.resample([a, md, e], 40) if ok(p) and np.linalg.norm(p) < 1080]; w.part = "great branches"; T.stem(w, r_, lambda t: 62 - 40 * t, 8, 40, leaf_, thick=6)
        for v in (0.55, 0.75, 0.97):
            tips.append(r_[int((len(r_) - 1) * v)])
    for i, p0 in enumerate(tips):
        for k in range(15):
            a = k * W.GOLDEN + i; h = 1 - 2 * ((k * 0.7549) % 1); q = math.sqrt(1 - h * h); d = P(q * math.cos(a), 0.6 * h, q * math.sin(a)); p = p0 + d * (100 + 70 * ((k * 0.5698) % 1))
            if ok(p) and np.linalg.norm(p) < 1096:
                w.part = "leaves"; w.plate(p, W.unit(d + 0.3 * U), T.round_about(W.unit(d), a), (50, 9, 74), leaf_)
        for k in range(2):
            c = p0 - U * (118 + 20 * k) + S * (90 * k - 50) + G * 40 * (k - 0.5) * (-1) ** i
            if ok(c) and np.linalg.norm(c) < 1040 and np.linalg.norm(c - P(-260, 0, 660)) > 190:
                solid(c, (S, U, G), (48, 44, 48), 24, (36, 22, 37), second, "great apples"); rod_([c + U * 50, c + U * 92], 13, 13, leaf_, "great apples", 30)
    # and it is on its way
    ap = P(-290, 110, 640); ax = W.unit(U + 0.42 * S); x = W.unit(np.cross(ax, G)); z = np.cross(x, ax); w.part = "great apple"
    for i in range(11):
        th = math.pi * (i + 0.5) / 11; rr = 176; m = max(6, int(math.tau * rr * math.sin(th) / 48))
        for j in range(m):
            b = math.tau * (j + 0.5 * (i % 2)) / m; o = (x * math.cos(b) + z * math.sin(b)) * math.sin(th) * (1.08 + 0.12 * math.cos(th)) + ax * (math.cos(th) * 0.94 - 0.42 * math.exp(-(th / 0.42) ** 2) + 0.26 * math.exp(-((math.pi - th) / 0.42) ** 2)); p = ap + o * rr; n = W.unit((x * math.cos(b) + z * math.sin(b)) * math.sin(th) + ax * math.cos(th)); d = W.unit(ax - n * (ax @ n))
            if ok(p) and not (n @ G > 0.80 and n @ S < -0.12 and n @ U > 0 and n @ U < 0.52):
                w.plate(p, n, d, (44, 20, 45), subject)
    rod_([ap + ax * 120, ap + ax * 200 + S * 10, ap + ax * 262 + S * 40], 30, 28, leaf_, "great stalk", 34)
    for m in range(5):                                          # it has just gone, tick
        q = ap + ax * (215 + 4 * m) + W.unit(S + 0.5 * U) * (40 + 46 * m); w.part = "great apple leaf"; w.plate(q, W.unit(U - 0.4 * S + 0.3 * G), W.unit(S + 0.5 * U), ((52, 86, 92, 70, 34)[m], 15, 43), second)
    for m in range(5):
        q = ap + W.unit(P(0, 1, 0)) * 60 + (S * math.cos(math.tau * m / 5) + G * math.sin(math.tau * m / 5)) * 150; rod_([q + U * 200, q + U * (330 + 60 * (m % 2))], 17, 17, second, "great falling", 44)
    wn = W.unit(P(-0.34, 0.26, 0.90)); wm = ap + wn * 150; q0 = [wm, wm + wn * 60, wm + wn * 104 + U * 34, wm + wn * 112 + U * 78]; w.part = "great worm"; T.stem(w, W.resample(q0, 26), lambda t: 27, 8, 26, second, thick=13); h = q0[-1] + U * 20; solid(h, (S, U, G), (34, 34, 34), 20, (27, 17, 27), second, "great worm")
    for s in (-1, 1):                                           # he has come to the window
        w.part = "great worm eyes"; w.plate(h + G * 40 + S * s * 15 + U * 8, G, U, (15, 14, 19), leaf_)
    # he is supposed to be thinking
    g1 = land(-120, 740); f = W.unit(P(-0.86, 0.16, 0.36)); up = W.unit(P(0.62, 0.72, -0.22)); Q = 1.5; hip = P(-60, g1 + 86, 770); up = W.unit(up - f * (up @ f)); xx = np.cross(up, f)
    at = person(hip, up, f, Q, (((-96, 70, 10), (-22, 34, 58)), ((96, 70, 10), (20, 30, 62))), (((-34, 22, 92), (-42, -52, 168)), ((34, 8, 96), (52, -40, 182))), second, False, subject, subject, leaf_, "great thinker", 1)
    w.part = "great hat"; c = at((0, 206, 62)); [w.plate(c + (xx * math.cos(v) + up * math.sin(v)) * 60 * Q, f, W.unit(xx * math.cos(v) + up * math.sin(v)), (52, 16, 60), second) for v in np.arange(0, 6.2, 0.571)]; w.plate(c + f * 26, f, up, (84, 40, 84), second)
    for m in range(3):                                          # it is a sort of a snore
        q = at((0, 250, 60)) + U * (60 + 84 * m) + S * (90 + 30 * m); z_ = 26 + 12 * m; pts = [q + S * z_ + U * z_, q - S * z_ + U * z_, q + S * z_ - U * z_, q - S * z_ - U * z_]
        for a_, b_ in zip(pts, pts[1:]):
            rod_([a_ + (b_ - a_) * 0.12, a_ + (b_ - a_) * 0.88], 13, 13, leaf_, "great snore", 60)
    for i in range(22):
        a = i * W.GOLDEN; r = 480 + 480 * ((i * 0.7549) % 1); p = P(math.cos(a) * r, 0, math.sin(a) * r); p = p + U * (land(p @ S, p @ G) + 66)
        if ok(p) and np.linalg.norm(p - hip) > 330:
            solid(p, (S, U, G), (44, 40, 44), 20, (36, 22, 37), subject if i % 3 else second, "windfalls")
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great worm eyes", "great worm", "great snore", "great hat", "great apple leaf", "great stalk", "great apple", "great falling", "great thinker boots", "great thinker hands", "great thinker arms", "great thinker legs", "great thinker body", "great apples")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 120, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-780, 280, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 560, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(200, -330, 1020).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itsaiddonotopen", "membrane": "Sunflowers", "cytoplasm": ("Windfalls", "streams"), "sky": "Highwheelers"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Siskin", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Grasshopper", "Mass"))]
HIVES = []
