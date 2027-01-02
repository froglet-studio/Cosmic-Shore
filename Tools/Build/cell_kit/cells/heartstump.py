"""A stump. It was a very great cedar, and somebody cut it down four hundred years ago for a temple roof and left the bottom of it, and it is hollow, and as big as a house. If you go in, and stand in exactly the right place, and look up, the hole is a heart. The core is in it.

Everybody else is stood just slightly to the left.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "heartstump"
SEED = 5209
NAME = "You Have to Stand in Exactly the Right Place"
DESCRIPTION = "It was the biggest one on the mountain. They took it for a temple. They were not being unkind, they had been sent, and they left a bottle of something by it to say sorry, and they went down the hill with it in bits. And what was left was a stump with no middle. It rained in. A little stream came up through the floor. Some young trees got up on the edge and had a look down. And nobody saw it for three hundred years, until there was a man, and it was coming down in sheets, and he ran in there with his hat over his plants, and he waited. And he looked up to see if it was stopping. He never told anybody about that. He put down the size of it. But there is a mark on the floor now, where all the moss has gone, and there are people in there with their heads right back going, no. No. Is it that bit? And somebody takes them by the shoulders and moves them about a foot. Oh. Fly in through the split at the bottom, once round the light, and go straight up. You will know when you are in the right place. It does not last very long."
ORIGIN = {
    "maker": "a temple that wanted a roof, and a man who wanted to get out of the rain",
    "today": "a flora got up on the edge three hundred years ago for a look",
    "needs": "a flora is standing in the right place, and will not say where it is",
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
    X = -S; A = W.unit(U * 0.70 + G * 0.72); V = W.unit(U - A * (U @ A))
    def heart(t, grow=0):                                       # exactly the right place
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 4.2; p = np.array([x, y]) * 49; return p
    ts = np.linspace(0, math.tau, 721); pts = np.array([heart(t) for t in ts]); seg = np.hypot(*np.diff(pts, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)]); total = cum[-1]
    def at_(d):
        d = d % total; return np.array([np.interp(d, cum, pts[:, 0]), np.interp(d, cum, pts[:, 1])])
    def wall(d, h, off=0):                                      # h along the stump, -1 at its foot to 1 at its rim
        p, q = at_(d - 6), at_(d + 6); m = at_(d); tn = (q - p) / (np.linalg.norm(q - p) + 1e-6); n = np.array([tn[1], -tn[0]]); n = n if n @ m > 0 else -n; flare = 74 * max(0, -h) ** 1.8 * (1 + 0.5 * math.sin(d / 61)); m = m + n * (off + flare); return X * m[0] + V * m[1] + A * (h * 390), X * n[0] + V * n[1], X * tn[0] + V * tn[1]
    rim = lambda d: 0.70 + 0.16 * math.sin(d / 130) + 0.12 * math.sin(d / 47 + 1)
    door = lambda d, h: abs(d - total * 0.5) < 105 and h < 0.15 - 0.0 * d          # the split at the bottom
    n = int(total / 58); rows = 17
    for j in range(rows):
        h = -1 + 2.0 * (j + 0.5) / rows
        for i in range(n):
            d = total * (i + 0.5 * (j % 2)) / n
            if h > rim(d) or door(d, h):
                continue
            p, nn, tn = wall(d, h, -16)
            if 440 < np.linalg.norm(p) < 1112:
                w.part = "great inside"; w.plate(p, nn, A, (52, 11, 43), subject)
            p, nn, tn = wall(d + 9 * math.sin(5 * j + i), h, 44 + 15 * math.sin(2.7 * i))
            if np.linalg.norm(p) < 1112:
                w.part = "great bark"; w.plate(p, W.unit(nn + 0.35 * math.sin(2.7 * i) * tn), W.unit(A + 0.12 * math.sin(i) * tn), (40, 19, 47), second)
    for i in range(int(total / 40)):                            # the edge, where the axe was
        d = 40 * i; p, nn, tn = wall(d, rim(d) + 0.05, 14); w.part = "great edge"
        if np.linalg.norm(p) < 1115 and not door(d, rim(d)):
            w.plate(p, W.unit(A + 0.3 * math.sin(i) * nn), nn, (36, 16, 78), subject)
    for k in range(23):                                         # some young trees got up on the edge
        d = total * (k + 0.5) / 23; p, nn, tn = wall(d, rim(d) + 0.08, 24); H = 150 + 90 * math.sin(2.3 * k) ** 2; up = W.unit(A * 0.75 + U * 0.35 + nn * 0.28)
        if np.linalg.norm(p + up * H) > 1108:
            H = 110
        if np.linalg.norm(p + up * H) > 1112:
            continue
        rod_([p, p + up * H * 0.5 + tn * 6, p + up * H], 14, 14, second, "great saplings", 28)
        for m in range(3):
            c = p + up * H * (0.50 + 0.24 * m)
            for i in range(7 - m):
                b = math.tau * i / (7 - m) + m + k; e1 = tn * math.cos(b) + np.cross(up, tn) * math.sin(b); w.part = "great saplings"; w.plate(c + e1 * (44 - 10 * m), W.unit(up + e1 * 0.5), e1, (31, 11, 58 - 10 * m), leaf_)
    for k in range(12):                                         # roots
        d = total * (k + 0.5) / 12
        if door(d, -1):
            continue
        p, nn, tn = wall(d, -0.86, 40); s0 = [p, p + nn * 90 - A * 60, p + nn * 170 - A * 80 + tn * 40 * math.sin(3 * k), p + nn * 260 - A * 130 + tn * 90 * math.sin(3 * k)]; s0 = [q for q in s0 if np.linalg.norm(q) < 1105]
        if len(s0) > 2:
            w.part = "great roots"; T.stem(w, W.resample(s0, 29), lambda s: 52 - 34 * s, 7, 29, second, thick=12)
    for i in range(120):                                        # where all the moss is, and the mark on the floor
        t = i * W.GOLDEN; R = 960 * math.sqrt((i + 0.5) / 120); p = X * R * math.cos(t) + V * R * math.sin(t) - A * (470 + 16 * math.sin(3 * i))
        if 505 < np.linalg.norm(p) < 1112 and not R < 70:
            w.part = "great moss"; w.plate(p, W.unit(A + 0.08 * math.sin(i) * X), T.round_about(A, t), (80, 13, 80), leaf_)
    for j in range(3):                                          # a little stream
        q = [V * (-760 + 560 * v) + X * (24 * (j - 1) + 40 * math.sin(7 * v)) - A * 440 for v in np.linspace(0, 1, 22)]; q = [p for p in q if 470 < np.linalg.norm(p) < 1105]; rod_(q, 20, 11, subject, "small stream", 34)
    for k in range(3):                                          # everybody else is stood just slightly to the left
        g = X * (-190 + 118 * k) - V * (610 + 26 * k) - A * 395; f = W.unit(V * 0.4 + X * 0.3 * math.sin(k)); up = A; sd = np.cross(up, f); solid(g, (sd, up, f), (27, 44, 23), 22, (19, 12, 21), lambda e: (leaf_, subject, leaf_)[k], "small people"); hd = g + up * 70 - f * 14; solid(hd, (sd, up, f), (23, 23, 23), 14, (17, 11, 17), lambda e: (subject, leaf_, subject)[k], "small people")
        for e in (-1, 1):
            rod_([g + up * 24 + sd * e * 28, g + up * 6 + sd * e * 52 + f * 20, g + up * (62 if k == 1 else -16) + sd * e * 46 + f * 34], 13, 13, (leaf_, subject, leaf_)[k], "small people", 28)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small people", "small stream", "great edge")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(20, 760, 790).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-520, 640, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 1020, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(120, -60, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itwaspeckish", "membrane": "Chariots", "cytoplasm": ("Woodcutting", "even"), "sky": "Hollowtree"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Charge"), ("Stag", "Mass"), ("Owl", "Space"), ("TreeFrog", "Time"), ("Butterfly", "Space"), ("Squirrel", "Time"))]
HIVES = []
