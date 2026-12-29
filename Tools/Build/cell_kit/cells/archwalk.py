"""A walk under the rhododendrons, that goes all the way round the core and comes back to where it began. Somebody planted it a hundred and fifty years ago, and nobody has cut it since. It is in flower. It has met at the top, and it has met at the sides.

There is a family in there, who were told that it takes ten minutes.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "archwalk"
SEED = 4951
NAME = "We Have Passed That Bench"
DESCRIPTION = "It is ten minutes, the lady said, and it brings you out by the tea room. So they went in. It is lovely, everybody said so. It is pink the whole way over, and the light is pink, and the floor is pink, where it has come down. The trunks are like a lot of elbows. There is a bench. It is dedicated to somebody. And a bit further on there is a bench, and that one is dedicated to somebody with the same name, and Dad said that it must have been a big family. That was at eleven. He has got the map out. He has turned it round. The little one has said that we have passed that bench, and has been told not to be silly. There is nothing wrong with the path. It is a very good path. It just does not go anywhere, and it does it so nicely that you would never like to say. The tea room shuts at five. Fly in at any of the gaps, and go round with the petals under you, as fast as you like, and round, and round, and then up through the roof, and there is the light, it was in the middle all the time."
ORIGIN = {
    "maker": "a hundred and fifty years, and no shears",
    "today": "a flora is in the hedge, and has let go of the path",
    "needs": "a flora is just past the bench",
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
    N = W.unit(U * 0.86 + G * 0.50); E2 = np.cross(X, N); E2 = E2 * (1 if E2 @ G > 0 else -1); R0 = 775; ra = lambda a: X * math.cos(a) + E2 * math.sin(a); tan = lambda a: -X * math.sin(a) + E2 * math.cos(a); tube = lambda a, b, r: ra(a) * (R0 + r * math.sin(b)) + N * (r * math.cos(b))
    NA = 26
    for k in range(NA):                                         # the elbows
        a = math.tau * k / NA
        for e in ((-1, 1) if ra(a) @ E2 < 0.80 else (-1,)):
            q = []
            for s in np.linspace(0, 1, 18):
                b = e * (2.36 - 2.75 * s); r = 206 + 22 * math.sin(8 * s + k * 1.7 + e); q.append(tube(a + e * 0.05 + 0.075 * math.sin(5 * s + 2.1 * k + e), b, r))
            w.part = "great elbows"; T.stem(w, W.resample(q, 26), lambda s: 25 - 11 * s, 5, 26, second, thick=11); m = 5 + (k + e) % 4; b = e * (2.36 - 2.75 * m / 17); c = q[m]; o = W.unit(tube(a, b, 1) - tube(a, b, 0)); rod_(W.resample([c + o * 12, c + o * 46 + tan(a) * 30 * e, c + o * 62 + tan(a) * 78 * e], 26), 16, 16, second, "side elbows", 28)
    n = 270
    for i in range(n):                                          # it is in flower
        a = i * W.GOLDEN; b = -1.95 + 3.9 * ((i * 0.7549) % 1); r = 262 + 26 * math.sin(3 * i); c = tube(a, b, r); o = W.unit(c - ra(a) * R0)
        if (ra(a) @ E2 > 0.80 and b > -0.9) or not 455 < np.linalg.norm(c) < 1105:
            continue
        s1 = T.round_about(o, 0.9 * i); z = 30 + 5 * math.sin(2 * i); w.part = "great flowers"; w.plate(c + o * 30, o, s1, (z * 1.2, 15, z * 1.2), subject)
        for m in range(6):
            t = T.round_about(o, 0.9 * i + math.tau * m / 6); w.plate(c + o * 8 + t * z * 1.35, W.unit(o * 0.72 + t * 0.70), np.cross(o, t), (z * 1.15, 13, z * 1.35), subject)
        for m in range(3):                                      # and the leaves, like a collar
            t = T.round_about(o, 0.9 * i + math.tau * (m + 0.5) / 3); w.part = "great leaves"; w.plate(c - o * 22 + t * z * 2.1, W.unit(o * 0.85 - t * 0.5), t, (24, 12, 58), leaf_)
    m = 78
    for i in range(m):                                          # the path, and what has come down on it
        a = math.tau * i / m
        for j in range(3):
            c = tube(a + (0.5 * math.tau / m) * (j % 2), math.pi, 178) + ra(a) * (j - 1) * 62
            if 440 < np.linalg.norm(c) < 1110:
                w.part = "great path"; w.plate(c, N, tan(a), (55, 14, 55), leaf_)
        if i % 2:
            w.part = "fallen petals"; c = tube(a, math.pi, 178) + ra(a) * 74 * math.sin(3.7 * i) + N * 21; w.plate(c, W.unit(N + 0.2 * ra(a)), T.round_about(N, i), (22, 9, 28), subject)
    for a in (1.95, 4.6):                                       # that bench, and that bench
        o, t = ra(a), tan(a); c = o * (R0 + 96) - N * 128
        for j in range(3):
            rod_([c + t * v - o * 21 * j + N * 0 for v in (-80, -40, 0, 40, 80)], 18, 13, second, "small bench", 40); rod_([c + t * v + o * 20 + N * (20 + 21 * j) for v in (-80, -40, 0, 40, 80)], 18, 13, second, "small bench", 40)
    for k, (da, h, dom) in enumerate(((0.0, 1.5, subject), (0.17, 1.4, leaf_), (0.33, 0.95, subject), (0.45, 0.75, leaf_))):      # ten minutes, the lady said
        a = 1.34 + da; f = -tan(a); sd = np.cross(N, f); g = ra(a) * (R0 + 18 * math.sin(3 * k)) - N * 158; c = g + N * 92 * h; solid(c, (sd, N, f), (30 * h, 44 * h, 24 * h), 22, (22 * h + 2, 12, 24 * h + 2), lambda e, dom=dom: dom, "small family"); solid(c + N * 72 * h, (sd, N, f), (25 * h, 27 * h, 25 * h), 14, (19 * h + 2, 11, 19 * h + 2), lambda e: leaf_ if dom != leaf_ else subject, "small heads")
        for e in (-1, 1):
            rod_([g + N * 50 * h + sd * e * 13 * h, g + N * 24 * h + sd * e * 14 * h + f * e * 15 * h, g + N * 4 + sd * e * 14 * h + f * e * 24 * h], 17, 17, dom, "small legs", 24)
        if k == 0:
            w.part = "small map"; w.plate(c + f * 84 + N * 44, W.unit(f - 0.8 * N), sd, (104, 11, 76), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small family", "small heads", "small map", "small bench", "small legs", "fallen petals")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 120, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 460, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 1010, 360).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -560, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Andbreathe", "membrane": "Cathedralworks", "cytoplasm": ("Petal", "rings"), "sky": "Heisverygoodreally"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Time"), ("Swallow", "Space"), ("Badger", "Mass"), ("Ladybird", "Charge"), ("Siskin", "Space"), ("Moth", "Time"))]
HIVES = []
