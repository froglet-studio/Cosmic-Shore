"""An apple tree after an ice storm, and one enormous apple made of ice with no apple in it. The core is where the apple was. The real one went soft, and slid out of the bottom, and left its shape behind.

The others have still got theirs in.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "iceapple"
SEED = 5413
NAME = "It Has Left Without Its Coat"
DESCRIPTION = "It rained, and it was too cold to rain. So it rained and it stuck. And it went on all night, and in the morning every apple that nobody had picked was in a glass one. And the man came round with his clippers. And here is what he found out. An apple goes soft before ice does. It gets to the middle of the day, and the sun comes out a bit, and inside there the apple is thinking that it does not feel very well. And he gave the branch a tap. And it slid out. The whole apple, out of the hole in the bottom, plop, like somebody getting out of a wet swimming costume. And there was the ice, still hanging there, with a stalk on, and a dent in the top, exactly the shape, with nobody in it at all. He took a picture. His wife said, that is not real. Fly in where the side has cracked, once round the light, and out through the hole in the bottom. Mind the apple. It is still on its way down."
ORIGIN = {
    "maker": "rain that was too cold to be rain",
    "today": "a flora has kept its coat on all winter",
    "needs": "a flora heard a plop",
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
    def crown(lumps, n, plate, dom, tag):                       # leaves on the outside only
        for i, (c, r) in enumerate(lumps):
            near = [q for k, q in enumerate(lumps) if k != i and np.linalg.norm(q[0] - c) < q[1] + r]
            for e in W.fibonacci(int(n * (r / 150) ** 2) + 6):
                e = np.asarray(e); p = c + e * r
                if ok(p) and all(np.linalg.norm(p - a) > b * 0.93 for a, b in near):
                    w.part = tag; w.plate(p, W.unit(e + 0.22 * np.array([math.sin(p[0]), math.sin(p[1]), math.sin(p[2])])), T.round_about(W.unit(e), p[0]), plate, dom)
    def folk(g, up, f, k, a, b, Q=1.0):                         # somebody, standing about
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); solid(g + up * 58 * Q, (sd, up, f), (27 * Q, 52 * Q, 22 * Q), 24, (19 * Q, 12, 23 * Q), a, "small people"); solid(g + up * 132 * Q, (sd, up, f), (22 * Q, 23 * Q, 22 * Q), 14, (16 * Q, 11, 17 * Q), b, "small people")
        for e in (-1, 1):
            h = (70, 128, 40)[(k + (e > 0)) % 3]; rod_([g + up * 88 * Q + sd * e * 26 * Q, g + up * (66 + h * 0.2) * Q + sd * e * 52 * Q + f * 16 * Q, g + up * h * Q + sd * e * 50 * Q + f * 44 * Q], 13, 12, a, "small people", 28)
    X = -S; at = lambda x, y, z: X * x + U * y + G * z; ring = lambda v: X * math.cos(v) + G * math.sin(v)
    def ice(c, R, open_, dom, tag, tile, M0, hole=2.62, up=U):
        sd = W.unit(np.cross(up, G)); fr = np.cross(sd, up); rho = lambda a: R * (1 - 0.24 * math.exp(-(a / 0.34) ** 2) + 0.05 * math.sin(a) - 0.06 * max(0, a - 1.9))
        pt = lambda a, v: c + (up * math.cos(a) + (sd * math.cos(v) + fr * math.sin(v)) * math.sin(a)) * rho(a) * (1 + 0.012 * math.sin(5 * v) * math.sin(a))
        K = int(math.pi * R / tile)
        for i in range(K):
            a = 0.10 + (hole - 0.10) * (i + 0.5) / K; M = max(5, int(math.tau * math.sin(a) * R / M0))
            for m in range(M):
                v = math.tau * (m + 0.5 * (i % 2)) / M; p = pt(a, v)
                if open_(p) or not ok(p): continue
                t = W.unit(pt(a + 0.02, v) - p); s = W.unit(pt(a, v + 0.02) - p); w.part = tag; w.plate(p, W.unit(np.cross(t, s)) , t, (math.tau * math.sin(a) * R / M * 0.90, 6, (hole - 0.1) * R / K * 0.90), dom)
        return pt
    fd = W.unit(G + 0.10 * X - 0.12 * U)
    def crack(p):
        e = W.unit(p); q = e - fd * (e @ fd); v = math.atan2(q @ U, q @ X); return e @ fd > 0 and math.acos(min(1, e @ fd)) < 0.80 + 0.14 * abs(math.sin(2.5 * v)) + 0.05 * math.sin(11 * v)
    pt = ice(U * 20, 690, crack, leaf_, "great ice", 50, 52)
    for i in range(120):                                        # where the side has cracked
        v = math.tau * i / 120; th = 0.80 + 0.14 * abs(math.sin(2.5 * v)) + 0.05 * math.sin(11 * v); o = X * math.cos(v) + U * math.sin(v); o = W.unit(o - fd * (o @ fd)); e = fd * math.cos(th) + o * math.sin(th); w.part = "small ice edge"; w.plate(e * 700, W.unit(np.cross(e, np.cross(fd, o))), e, (22, 10, 46), leaf_)
    for i in range(26):                                         # drips
        v = math.tau * i / 26; b = pt(2.62, v); L = 90 + 110 * ((i * 0.618) % 1)
        for k in range(4):
            p = b - U * (L * (k + 0.5) / 4 + 6); r = 24 * (1 - (k + 0.3) / 4.4)
            if ok(p): w.part = "small icicles"; w.plate(p, ring(v), U, (r, r, L / 4 * 0.92), leaf_)
    w.part = "great stalk"; T.stem(w, [at(0, 470, 0), at(20, 620, 0), at(60, 800, -40)], lambda t: 26 + 10 * t, 7, 40, second, thick=11)
    limb = [at(-900, 420, -160), at(-560, 700, -120), at(-120, 850, -60), at(320, 850, -80), at(820, 560, -160)]
    w.part = "great boughs"; T.stem(w, limb, lambda t: 58 - 26 * t, 9, 45, second, thick=13); run = W.resample(limb, 74)
    for i, p in enumerate(run):                                 # and there is ice on that as well
        if i % 2 == 0:
            for k in range(3):
                q = p - U * (72 + 44 * k) + G * 14 * math.sin(i)
                if ok(q) and np.linalg.norm(q) > 745: w.part = "small icicles"; w.plate(q, G, U, (20 - 5 * k, 20 - 5 * k, 40), leaf_)
    def apple(c, r, up, dom, tag, n):
        sd = W.unit(np.cross(up, G)); fr = np.cross(sd, up)
        for i, e in enumerate(W.fibonacci(n)):
            e = np.asarray(e); a = math.acos(e[1]); rr = r * (1 - 0.26 * math.exp(-(a / 0.4) ** 2) + 0.05 * math.sin(3 * a) - 0.05 * max(0, a - 1.9)); o = sd * e[0] + up * e[1] + fr * e[2]; p = c + o * rr
            if ok(p): w.part = tag; w.plate(p, o, W.unit(up - o * (up @ o) + 0.01 * sd), (r * 0.36, 24, r * 0.38), dom)
        w.part = "small stalks"; b = c + up * r * 0.74; w.plate(b + up * r * 0.26, sd, W.unit(up + 0.3 * sd), (15, 15, r * 0.52), second)
    for x, y, z, r, tw in ((-800, 60, 160, 150, (-830, 440, -80)), (850, 130, 60, 150, (800, 560, -140)), (-560, 420, -640, 140, (-560, 690, -140)), (640, 330, -620, 140, (520, 760, -110)), (-560, 640, 470, 122, (-470, 740, -90)), (600, 690, 330, 118, (560, 710, -110))):
        c = at(x, y, z); w.part = "great boughs"; T.stem(w, [at(*tw), (at(*tw) + c + U * r) / 2 + U * 60, c + U * (r + 44)], lambda t: 22 - 10 * t, 5, 42, second, thick=10); apple(c, r * 0.72, U, subject, "great apples", 46); ice(c, r * 1.14, lambda p: (p - c) @ W.unit(G + 0.3 * (c - U * (c @ U)) / 600) > r * 0.52, leaf_, "small ice", 46, 48, 2.7)
    c = at(70, -850, 110); up = W.unit(U * 0.8 + X * 0.5 + G * 0.3); apple(c, 176, up, subject, "great apple", 110)      # it is still on its way down
    for s in (-1, 1): w.part = "small faces"; w.plate(c + G * 178 + X * s * 52 + U * 40, G, U, (34, 14, 44), leaf_)
    w.part = "small faces"; w.plate(c + G * 184 - U * 34, G, U, (44, 14, 48), leaf_)
    for i in range(40):                                         # plop
        v = i * W.GOLDEN; y = -520 - 150 * ((i * 0.7549) % 1); p = ring(v) * (60 + 120 * ((i * 0.618) % 1)) + U * y + at(30, 0, 50)
        if ok(p): w.part = "small drips"; w.plate(p, ring(v), U, (17, 14, 44), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small faces", "small stalks", "small ice edge")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -20, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, -460, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 480).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(260, -930, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Fishofthedayagain", "cytoplasm": ("Thaw", "even"), "sky": "Umbrellas"}
FLORA = [
    {"species": "CottonGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Space"), ("Mouse", "Time"), ("Owl", "Space"), ("Bee", "Charge"), ("Hare", "Time"), ("Beetle", "Mass"))]
HIVES = []
