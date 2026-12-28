"""Six maple trees hung up by their pots from a wire, upside down, in a yard. They have been there for years, and they have all noticed, and every one of them has bent its branches round to grow up. The core is in the middle, where they are all trying to get to.

They get watered by hose.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "upsidemaples"
SEED = 5437
NAME = "They Have All Noticed"
DESCRIPTION = "It was to see what they would do. That was all. There were six of them, and they were young, and somebody stood four poles in a yard and ran a cable across, and hung them up there by the pots, the wrong way up. And everybody came and had a look and said, poor things. And the trees thought about it. A tree has got little grains in it that fall to the bottom, that is how it knows. And it said, oh. That is not down. And it did not make a fuss. Every single new twig came out, and went along a bit, and turned round, and went up. So after a year they had all got hooks on. And after five years each of them was like a chandelier that somebody has told a joke. When they are too big they take them down and they plant them in a park the right way up, and they stay like that, all their lives, with their hair on end. You would not know why. Fly in under the pots, round between them, up through the hooks, and out over the wire. Which way are you holding this?"
ORIGIN = {
    "maker": "six young trees and somebody who wanted to see",
    "today": "a flora is the right way up and has started to wonder",
    "needs": "a flora has got little grains in it that fall to the bottom",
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
    N = 6
    for i in range(N):                                          # hung up by the pots, the wrong way up
        v = math.tau * i / N; o = ring(v); sd = np.cross(U, o); R = 700; y0 = 720 + 24 * math.sin(2 * i) ; c = o * R + U * y0
        for j in range(5):
            r = 74 + 11 * j
            for m in range(12):
                a = math.tau * (m + 0.5 * (j % 2)) / 12; d = o * math.cos(a) + sd * math.sin(a); p = c + d * r - U * 34 * (j - 4) - U * 40
                if ok(p): w.part = "great pots"; w.plate(p, W.unit(d + U * 0.3), W.unit(U - d * 0.3), (math.tau * r / 12 * 0.9, 13, 31), subject)
        for m in range(12):
            a = math.tau * m / 12; d = o * math.cos(a) + sd * math.sin(a); p = c + d * 128 - U * 62
            if ok(p): w.part = "great pots"; w.plate(p, U, np.cross(U, d), (22, 26, 62), subject)
        for m in range(9): a = m * W.GOLDEN; p = c - U * 56 + (o * math.cos(a) + sd * math.sin(a)) * 82 * math.sqrt(m / 9); w.part = "small earth"; w.plate(p, U, o, (36, 12, 36), second)
        tr = [c - U * 60, c - U * 230 + sd * 18 * math.sin(i), c - U * 420 - o * 10, c - U * 640 + o * 14, c - U * 800]; tr = [p for p in tr]
        w.part = "great trunks"; T.stem(w, tr, lambda t: 40 - 24 * t, 8, 44, second, thick=8)
        for k in range(11):                                     # and turned round, and went up
            u = 0.24 + 0.074 * k; b = c - U * (60 + 740 * u); a = k * W.GOLDEN + i; d = o * math.cos(a) + sd * math.sin(a); L = (150 + 34 * math.sin(3 * k + i)) * (1.05 - 0.35 * u)
            if d @ o < -0.35: d = W.unit(d + o * 0.9); L *= 0.8
            hk = [b, b + d * L * 0.55 - U * L * 0.42, b + d * L * 1.0 - U * L * 0.28, b + d * L * 1.22 + U * L * 0.22, b + d * L * 1.16 + U * L * 0.82]
            if min(np.linalg.norm(p) for p in hk) < 480 or max(np.linalg.norm(p) for p in hk) > 1070: continue
            w.part = "great hooks"; T.stem(w, hk, lambda t: 17 - 8 * t, 5, 42, second, thick=10)
            tip = hk[-1]; t0 = W.unit(hk[-1] - hk[-2])
            for m in range(9):                                  # maple leaves
                g = 0.45 + 0.13 * m; p0 = hk[2] + (hk[3] - hk[2]) * min(1, g) if g < 1 else hk[3] + (hk[4] - hk[3]) * min(1.25, (g - 1) * 2.2); s = -1 if m % 2 else 1; e = W.unit(np.cross(U, d) * s * 0.8 + U * 0.55 + d * 0.3 * math.sin(m)); q = p0 + e * 46; n = W.unit(np.cross(e, np.cross(d, e)) + 0.01 * U)
                for h, (an, ln) in enumerate(((-0.75, 34), (0.0, 50), (0.75, 34))):
                    x2 = np.cross(n, e); dd = W.unit(e * math.cos(an) + x2 * math.sin(an)); pp = q + dd * (ln * 0.5 + 4)
                    if ok(pp): w.part = "great leaves"; w.plate(pp, n, dd, (24, 9, ln), leaf_)
        rod_([c + U * 110, W.unit(c + U * 300) * 1090 if False else c + U * 200 - o * 20], 14, 14, second, "small wires", 34)
    cb = [ring(math.tau * (m + 0.5) / 48) * 680 + U * (900 - 70 * abs(math.sin(math.tau * 3 * (m + 0.5) / 48 + math.pi / 2 * 0)) - (90 if math.sin(math.tau * (m + 0.5) / 48) > 0.5 else 0) * 0) for m in range(49)]
    rod_([p * min(1, 1090 / np.linalg.norm(p)) for p in cb], 16, 16, second, "small wires", 44)
    for i in range(300):                                        # the yard
        v = i * W.GOLDEN; R = 740 * math.sqrt((i + 0.5) / 300); p = ring(v) * R - U * 780
        if ok(p): w.part = "small yard"; w.plate(p, U, ring(0.0), (62, 8, 62), subject if (int(R / 105)) % 3 == 1 else second)
    b = at(60, -766, 520); folk(b, U, W.unit(X * 0.7 + G * 0.3), 1, leaf_, second, 1.5); hs = [b + at(80, 190, 60), at(260, -500, 660), at(360, -300, 680), at(420, -200, 640)]; rod_([at(-200, -760, 640), at(-60, -752, 640), b + at(40, 90, 70), b + at(80, 190, 60)], 16, 16, subject, "small hose", 32); rod_(hs, 9, 9, leaf_, "small spray", 30)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small people", "small hose", "small spray")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, -40, 1100).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-820, 120, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(240, 1050, 300).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -560, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Bonsai", "membrane": "Departmentstore", "cytoplasm": ("Samara", "even"), "sky": "Swinging"}
FLORA = [
    {"species": "OakSprig", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Space"), ("Squirrel", "Time"), ("Bee", "Charge"), ("Mouse", "Time"), ("Beetle", "Mass"), ("Owl", "Space"))]
HIVES = []
