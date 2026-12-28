"""The very last trees before the bare mountain. The wind has only ever blown one way up here, and they have grown the way it told them to, flat out, with all their needles on the one side, like flags. The biggest goes right over the core.

There is a walker, who is holding on.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "treeline"
SEED = 4919
NAME = "It Has Dropped a Bit, If Anything"
DESCRIPTION = "Down in the valley a tree goes up. It is not something that they talk about. But there is a line, about as high as you could walk before lunch, and past it there is grass, and stones, and then nothing, and these are the ones that are standing on it. The wind comes over the top at a hundred miles an hour, and it has been coming since the ice went. It took the needles off the one side. It took the tops. And so they all set off that way, along the ground, on their elbows. They are four hundred years old and no taller than a coat stand. The one with the biggest elbow came first. She says that you do not get the view down there. There is a man on holiday who has got hold of a branch, and he is straight out behind it, both boots, and he is having a lovely time. Fly up the slope into the wind and you will hardly move, then turn, once round the light, under the big one, and go with it, out over the edge. Hold on to your hat. No, that is gone."
ORIGIN = {
    "maker": "a wind that has never once turned round",
    "today": "a flora is behind a stone, which is the only place",
    "needs": "a flora is past the line, on its own, showing off",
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
    H = lambda x, z: -650 + 0.17 * x - 0.00008 * (x * x + z * z) + 34 * math.sin(x / 150 + z / 210) + 22 * math.sin(z / 95 - x / 260)
    for i in range(420):                                        # stones
        a = i * W.GOLDEN; r = 930 * math.sqrt((i + 0.5) / 420); x, z = r * math.cos(a), r * math.sin(a); p = at(x, H(x, z), z)
        if 440 < np.linalg.norm(p) < 1120:
            n_ = W.unit(U - X * (H(x + 9, z) - H(x - 9, z)) / 18 - G * (H(x, z + 9) - H(x, z - 9)) / 18 + 0.16 * (X * math.sin(3 * i) + G * math.cos(5 * i))); z_ = 60 + 14 * math.sin(2.3 * i); w.part = "great slope"; w.plate(p, n_, W.unit(X + 0.6 * math.sin(i) * G), (z_, 22, z_ * 1.1), second)
    def flag(foot, high, run, thick, k, part):                  # a tree that has given in
        q = [foot - U * 16, foot + U * high * 0.45 - X * 8, foot + U * high * 0.85 + X * run * 0.08, foot + U * high + X * run * 0.36, foot + U * high * (1.00 + 0.03 * math.sin(k)) + X * run * 0.70, foot + U * high * 0.94 + X * run]
        q = W.resample(q, max(17, thick * 0.55)); w.part = part + " trunks"; T.stem(w, q, lambda s: thick * (1 - 0.72 * s), 9 if thick > 40 else 4, max(24, thick * 0.55), leaf_, thick=14)
        L = high + run; m = 0
        for j in range(int(len(q) * 0.36), len(q), max(1, int(len(q) / (24 if thick > 60 else 9)))):
            f = (j / len(q) - 0.36) / 0.64; sp = (0.42 - 0.20 * f) * run
            for e in (range(-3, 4) if thick > 60 else (-1.5, 0, 1.5)):                              # needles, on the one side
                b = 0.44 * e + 0.12 * math.sin(m); d = W.unit(X * (0.92 + 0.1 * math.cos(b)) + G * math.sin(b) * 0.75 + U * (0.30 * math.cos(1.9 * e + m) - 0.10)); a0 = q[j] + d * thick * 0.7; ln = sp * (0.8 + 0.2 * math.sin(2.3 * m + e)); n_ = max(2, int(ln / 46)); m += 1
                for g in range(n_):
                    c = a0 + d * ln * (g + 0.5) / n_ + U * 10 * math.sin(3 * g + e)
                    if 440 < np.linalg.norm(c) < 1130:
                        w.part = part + " needles"; w.plate(c, W.unit(U + 0.5 * math.sin(e + 0.7) * G - 0.2 * X), d, ((38 + thick * (0.22 if thick > 60 else 0.6)) * (1 - 0.45 * g / n_), 26, ln / n_ * 0.86), subject)
    flag(at(-600, H(-600, -90), -90), 1480, 1230, 128, 0.4, "great")                # the biggest, right over the core
    k = 0
    for x, z in ((-700, 420), (-600, -520), (-210, -640), (330, 420), (300, -420), (620, 60), (560, 640), (-520, 760), (700, -420)):
        k += 1; s_ = 1.0 + 0.25 * math.sin(2.7 * k); flag(at(x, H(x, z), z), 230 * s_, 430 * s_, 46, k, "small")
    for k in range(7):                                          # and the wind
        z = -720 + 240 * k; y = 330 - 190 * math.cos(2.1 * k); q = [at(x, y + 50 * math.sin(x / 200 + k), z) for x in np.linspace(-1000, -520, 16)] + [at(620, y + 40, z) + (X * math.cos(b) + U * math.sin(b)) * (150 * (1 - b / 9)) + X * 60 for b in np.linspace(-1.6, 4.6, 22)]
        for part in (q[:16], q[16:]):
            p_ = [p for p in part if 560 < np.linalg.norm(p) < 1110]
            if len(p_) > 5 and abs(z) > 300:
                rod_(p_, 17, 15, second, "wind", 50)
    px, pz = -190, 600; b = at(px, H(px, pz), pz); rod_([b + U * s for s in np.linspace(0, 330, 10)], 38, 38, leaf_, "holding post", 40)      # holding on
    h = b + U * 262 + X * 34; c = h + X * 150 + U * 14; solid(c, (W.unit(U - 0.1 * X), W.unit(X + 0.1 * U), G), (48, 86, 38), 44, (28, 15, 30), lambda e: subject, "small walker")
    solid(c - X * 96 + U * 22, (U, X, G), (42, 42, 42), 28, (26, 14, 27), lambda e: leaf_, "small walker head")
    for e in (-1, 1):
        rod_([c - X * 56 + U * e * 12 + G * 26, h + U * e * 24 + G * 18, h + U * e * 24 - X * 12], 18, 18, second, "small arms", 34); rod_([c + X * 66 + U * e * 14, c + X * 120 + U * e * 22, c + X * 178 + U * (e * 30 + 8)], 22, 22, leaf_, "small legs", 34); w.part = "small boots"; w.plate(c + X * 196 + U * (e * 32 + 20), X, U, (28, 24, 50), subject)
    hat = c + X * 90 + U * 190; w.part = "small hat"; w.plate(hat, W.unit(U + 0.6 * X), X, (76, 11, 76), subject); w.plate(hat + W.unit(U + 0.6 * X) * 25, W.unit(U + 0.6 * X), X, (42, 30, 42), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small walker", "small walker head", "small arms", "small legs", "small boots", "small hat", "holding post")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 160, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 940, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -160, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Weathervane", "membrane": "Windmill", "cytoplasm": ("Blowyday", "streams"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Time"), ("Swift", "Space"), ("Ram", "Mass"), ("Hare", "Charge"), ("Hobby", "Space"), ("Moth", "Time"))]
HIVES = []
