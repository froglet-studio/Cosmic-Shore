"""Ten dogs pulling a sled round and round the core through a snowy pine wood, two by two on one long line, and the sled about to catch up with the front pair.

Nobody has told them it is a circle.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "huskies"
SEED = 4297
NAME = "They Think It Is Just Ahead"
DESCRIPTION = "You do not have to say go. You have to say stop. You have to say it for about a quarter of a mile. They are called Biscuit, and Admiral, and the Other Admiral, and Socks, and Mrs Pike, and they have all got one ear that does what it likes. And they can smell something. It is just ahead. It is dogs. It is ten dogs, and they are going the same way, and they are going at exactly the same speed, and they have got a sled, and it smells of the same sandwiches. And Biscuit is at the front, and he thinks, if we just go a tiny bit faster. And they have been going a tiny bit faster since last night. And the man at the back can see them now. He can see somebody's back, up ahead, in a hat. It is a nice hat. He has got one like that. Fly in over the sled, round the light, along above all their backs, and out past Biscuit. Do not tell them."
ORIGIN = {
    "maker": "ten dogs, and a man who thought that he was driving",
    "today": "a flora watches the same dogs go by",
    "needs": "a flora that has started giving them marks out of ten",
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
    R = 812; Y = -190; ND = 5; F = -0.24; o_ = lambda a: S * math.cos(a) + G * math.sin(a); t_ = lambda a: -S * math.sin(a) + G * math.cos(a)
    up_ = lambda a: Y + 16 * math.sin(3 * a)
    w.part = "great trail"; T.sheet(w, lambda u, v: o_(u) * (R + v) + U * (up_(u) - 0.0016 * v * v - (abs(v) > 130) * (abs(v) - 130) * 0.9), np.linspace(0, math.tau, 98), np.linspace(-136, 136, 8), lambda i, j: second if j in (2, 4) else subject if j == 3 and i % 3 == 0 else leaf_, thick=5)
    def dog(a, x, k):
        t, o = t_(a), o_(a); tK, oK, UK = t * 1.36, o * 1.36, U * 1.36; b = o * (R + x) + U * (up_(a) + 142 + 9 * (k % 2)); c2 = subject; solid(b, (o, U, t), (45, 44, 109), 52, (38, 30, 38), lambda e: second if e[1] > 0.55 else c2, "dogs"); nk = b + tK * 82 + UK * 30; solid(nk, (o, U, W.unit(t + U)), (33, 29, 46), 16, (29, 24, 29), c2, "dogs")
        hd = b + tK * 116 + UK * 62; solid(hd, (o, U, t), (37, 30, 41), 24, (27, 23, 27), lambda e: second if e[1] > 0.4 else c2, "dogs"); w.part = "dog faces"; w.plate(hd + tK * 43 - UK * 6, U, t, (29, 23, 46), leaf_); w.plate(hd + tK * 64 - UK * 2, t, U, (18, 13, 16), second)
        for s in (-1, 1):
            w.part = "dog ears"; e = W.unit(U + oK * s * (0.25 if (k + s) % 4 else 1.3) - tK * 0.3); w.plate(hd + oK * s * 17 + e * 38 * 1.36, t, e, (24, 13, 49), second); w.part = "dog faces"; w.plate(hd + oK * s * 15 + tK * 30 + UK * 12, W.unit(t + 0.4 * s * o), U, (14, 11, 15), leaf_)
            r = 1 if (k + (s > 0)) % 2 else -1
            for z, base in ((58, 0), (-54, 1)):
                f = 0.95 * r * (1 if base else -1); p0 = b + tK * z + oK * s * 20 - UK * 26; d = W.unit(-U + tK * f); p1 = p0 + d * 46 * 1.36; d2 = W.unit(-U + tK * (f * 0.2 - 0.35)); w.part = "dog legs"; w.plate(p0 + d * 22 * 1.36, o, d, (25, 26, 60), c2); w.plate(p1 + d2 * 16 * 1.36, o, d2, (19, 16, 44), leaf_)
        for z in range(5):
            v = 0.4 + 0.62 * z; w.part = "dog tails"; w.plate(b - tK * (84 + 26 * math.sin(v)) + UK * (22 + 26 * (1 - math.cos(v)) + 6), o, W.unit(-tK * math.cos(v) + UK * math.sin(v)), (27, 20, 29), second if z < 3 else leaf_)
        if k % 3 == 0:
            w.part = "dog tongues"; w.plate(hd + tK * 48 - UK * 26 + oK * 7, t, W.unit(-U - 0.4 * t), (18, 11, 37), subject)
    for k in range(ND):
        a = F + 0.62 + 0.72 * (k + 1)
        for s in (-1, 1):
            dog(a, 80 * s, 2 * k + (s > 0))
        rod_([o_(a - 0.05) * (R + 52 * s) + U * (up_(a) + 150) for s in (-1, 0, 1)], 11, 10, second, "great line", 30)
    ae = F + 0.62 + 0.72 * ND; rod_([o_(a) * R + U * (up_(a) + 156 + 6 * math.sin(9 * a)) for a in np.linspace(F + 0.36, ae + 0.02, 110)], 14, 13, second, "great line", 42)
    t, o = t_(F), o_(F); b = o * R + U * (up_(F) + 26)          # and the sled
    for s in (-1, 1):
        rod_([o_(F + v) * (R + 54 * s) + U * (up_(F) + y) for v, y in ((-0.27, 22), (0, 18), (0.24, 22), (0.31, 60), (0.30, 104))], 20, 18, second, "great sled", 36); rod_([o_(F - 0.24) * (R + 54 * s) + U * (up_(F) + y) for y in (30, 130, 226)], 18, 16, second, "great sled", 36)
        for z in range(4):
            w.part = "great sled"; w.plate(b + t * (-130 + 92 * z) + o * s * 54 + U * 30, o, U, (15, 14, 34), second)
    rod_([o_(F - 0.24) * (R + v) + U * (up_(F) + 238) for v in (-62, 0, 62)], 20, 18, second, "great sled", 32)
    for i in range(7):
        w.part = "great sled"; w.plate(b + t * (-150 + 50 * i) + U * 58, U, o, (44, 13, 112), second)
    solid(b + t * 20 + U * 116, (o, U, t), (62, 46, 128), 66, (40, 36, 40), lambda e: leaf_ if abs(e[2]) % 0.4 < 0.1 else subject, "great load")
    Q = 0.92; h = o_(F - 0.31) * R + U * (up_(F) + 30 + 176 * Q); person(h, U, t, Q, (((-80, 90, 40), (-58, 50, 92)), ((80, 90, 40), (58, 50, 92))), (((-26, -88, 6), (-30, -172, 0)), ((26, -88, 6), (30, -172, 0))), leaf_, True, subject, second, second, "great musher")
    for i in range(23):                                         # through the pines
        a = i * W.GOLDEN; r = 470 + 90 * ((i * 0.7549) % 1) if i % 3 == 0 else 1000 + 30 * ((i * 0.7549) % 1); s, g = math.cos(a) * r, math.sin(a) * r
        if g > 200 and abs(s) < 420:
            continue
        pine(P(s, land(s, g) + 14, g), U, S, 300 if r > 900 else 200, 78, i, leaf_, second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great musher face", "great musher hat", "great musher hands", "great musher boots", "great musher arms", "great musher legs", "great musher body", "dog faces", "dog ears", "dog tails", "dog tongues", "dog legs", "dogs", "great line", "great load", "great sled", "great trail")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, -10, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(700, 60, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(240, 840, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-760, 60, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Bendyourknees", "membrane": "Sleddogs", "cytoplasm": ("Downhill", "streams"), "sky": "Snowfirs"}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Flittermouse", "Time"))]
HIVES = []
