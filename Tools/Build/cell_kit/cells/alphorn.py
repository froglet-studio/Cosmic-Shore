"""A wooden horn as long as a valley, wound once round behind the core with the core sitting in the bell of it, and one person at the other end getting ready.

The cows have come.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "alphorn"
SEED = 4243
NAME = "They Will Have Heard That in Austria"
DESCRIPTION = "It is one tree. It grew on the side of a very steep hill, so it had a bend at the bottom, and he said, I know what that is. And he hollowed it out with a spoon, and it took two winters. And there are no holes. There are no buttons. There is only you. And you have got to do your lips like a horse. And he has breathed in. He has been breathing in since the start of this sentence. And in a minute it will go all along, and round the back, and it takes a little while, you have got time to put your fingers in your ears, and it will come out here. And it will go over the first hill, and over the second hill, and a lady in Austria will say, that is Peter, he has got a new hat. And the cows know. They come down every time. Fly in at the big end, round the light, down the narrow part as far as you dare, and out with the note. It is a B flat. It is always a B flat."
ORIGIN = {
    "maker": "one bent tree, one spoon, and two winters",
    "today": "a flora is all one breath long",
    "needs": "a flora that comes when it is called, and brings its bell",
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
    X = -S; prof = [(560, 690), (520, 656), (440, 606), (330, 560), (200, 526), (60, 506), (-90, 494), (-230, 462), (-360, 398), (-470, 310), (-560, 224), (-640, 158), (-700, 124)]
    zs = np.array([p[0] for p in prof][::-1], float); rs = np.array([p[1] for p in prof][::-1], float); bell = lambda u, z: (X * math.cos(u) + U * math.sin(u)) * np.interp(z, zs, rs) + G * z
    w.part = "great bell"; T.sheet(w, bell, np.linspace(0, math.tau, 73), np.linspace(560, -700, 27), lambda i, j: second if j in (0, 9, 18, 25) else subject, thick=15)
    for i in range(72):                                         # the lip of it
        a = math.tau * (i + 0.5) / 72; o = X * math.cos(a) + U * math.sin(a); w.part = "great lip"; w.plate(o * 708 + G * 566, o, X * -math.sin(a) + U * math.cos(a), (40, 26, 61), second)
    for k in range(9):                                          # somebody has painted flowers on it
        a = math.tau * (k + 0.5) / 9; o = X * math.cos(a) + U * math.sin(a); t = X * -math.sin(a) + U * math.cos(a); c = bell(a, 440); n = W.unit(-o * 0.84 + G * 0.55); b = np.cross(n, t); c = c + n * 20
        for i in range(8):
            v = math.tau * i / 8; d = t * math.cos(v) + b * math.sin(v); w.part = "painted flowers"; w.plate(c + d * 45, n, d, (24, 12, 52), leaf_)
        [setattr(w, "part", "painted flowers") or w.plate(c + n * 12 + (t * math.cos(v) + b * math.sin(v)) * 11, n, t, (14, 12, 14), second) for v in (0.4, 2.5, 4.6)]
    q = [G * -700, G * -790 + X * 90 - U * 10, G * -800 + X * 320 - U * 40, G * -640 + X * 640 - U * 80, G * -300 + X * 860 - U * 120, G * 60 + X * 900 - U * 140, G * 380 + X * 790 - U * 130, G * 610 + X * 625 - U * 104]; run = W.resample(q, 46)          # all along, and round the back
    w.part = "great horn"; T.stem(w, run, lambda t: 112 - 78 * t ** 0.75, 10, 46, lambda i, j: second if i % 9 == 4 else subject, thick=15)
    m = run[-1]; d = W.unit(run[-1] - run[-3]); solid(m + d * 34, (T.round_about(d, 0), T.round_about(d, math.pi / 2), d), (34, 34, 22), 18, (24, 13, 24), second, "great mouthpiece")
    Q = 1.18; h = P(-500, -98 - 196 * Q, 770); f = W.unit(m - (h + U * 196 * Q)); f = W.unit(f - U * (f @ U)); person(h, U, f, Q, (((-92, 78, 46), (-54, 120, 128)), ((92, 78, 46), (54, 120, 128))), (((-30, -88, 6), (-36, -172, 0)), ((30, -88, 6), (36, -172, 0))), leaf_, True, leaf_, second, second, "great peter")
    for k, (s, g, tn) in enumerate(((560, 690, 0.4), (800, 330, 0.9), (700, 20, 1.3), (330, 905, 0.1))):          # and the cows know
        y = land(s, g) + 22; b = P(s, y + 150, g); t = W.unit(P(-math.cos(tn), 0, -math.sin(tn) * 0.6)); x = np.cross(U, t); solid(b, (x, U, t), (62, 66, 104), 58, (36, 14, 36), lambda e, k=k: second if math.sin(5 * e[2] + 4 * e[0] + 3 * e[1] + k) > 0.1 else leaf_, "cows")
        hd = b + t * 138 + U * 58; solid(hd, (x, U, W.unit(t - 0.4 * U)), (31, 31, 46), 24, (25, 13, 25), leaf_, "cows")
        for z in (-1, 1):
            w.part = "cow legs"; [w.plate(b + t * v + x * z * 34 - U * 96, x, U, (22, 20, 92), leaf_) for v in (-68, 62)]; w.part = "cow horns"; w.plate(hd + x * z * 36 + U * 26, t, W.unit(x * z + 0.3 * U), (12, 11, 32), second); w.plate(hd + x * z * 30 + U * 56, t, W.unit(U + 0.2 * x * z), (11, 11, 32), second)
        w.part = "cow bells"; bl = b + t * 112 - U * 44; [w.plate(bl + o * 19, o, U, (28, 11, 40), subject) for o in (t, -t, x, -x)]
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great peter face", "great peter hat", "great peter hands", "great peter boots", "great peter arms", "great peter legs", "great peter body", "great mouthpiece", "painted flowers", "great lip", "cow bells", "cow horns", "great bell", "great horn")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 30, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-720, 140, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-640, 640, -520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -300, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Band", "membrane": "Hehasgotoff", "cytoplasm": ("Fanfare", "streams"), "sky": "Ithastolookright"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Butterfly", "Mass"))]
HIVES = []
