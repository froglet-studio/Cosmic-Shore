"""An airship putting a rubber raft down on the very top of a rain forest, with people on it. The core hangs in the ropes between the airship and the trees.

The top of the forest had never been looked at before.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "canopyraft"
SEED = 5279
NAME = "They Have Put a Boat on the Trees"
DESCRIPTION = "They knew all about the bottom. Everybody had done the bottom, they had been doing it for two hundred years, it is dark, it is wet, there is a frog. And somebody said, but what about the top? And it is as high as a church, and it is where everything lives, it has got all the flowers and all the fruit and all the noise. And if you climb up you are in one tree, holding on. So they got an airship, and they got six big rubber tubes and a net, and they went up at five in the morning when the air is thick, and they put it down on the top. Like a hat. And it just sat there! It bends about four hundred branches and it does not break one. And they all got out, in their socks. There was a botanist and a man for beetles and a cook. The man for beetles has not come down to dinner. He has had eleven new ones since breakfast and he has run out of names. Fly in over the leaves, up a rope, right round under the airship, and drop through the hole in the net. Take your boots off."
ORIGIN = {
    "maker": "a man who had only ever seen the bottom",
    "today": "a flora has never had anybody come in at the top before",
    "needs": "a flora has had a beetle named after it and is not sure how to feel",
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
    lumps = []
    for i in range(46):                                         # nobody had ever done the top
        t = i * W.GOLDEN; R = 930 * math.sqrt((i + 0.5) / 46); r = 128 + 34 * math.sin(2.7 * i); y = -640 - 60 * math.sin(1.9 * i) + 120 * (R / 930) ** 2 - (50 if R < 300 else 0)
        c = at(R * math.cos(t), y, R * math.sin(t)); lumps.append((c, r))
        if i % 2 == 0:
            w.part = "great trunks"; T.stem(w, [c - U * r * 0.8, c - U * (r + 150) + ring(t) * 10, c - U * (r + 230)], lambda q: 30, 6, 46, second, thick=13)
    crown(lumps, 44, (50, 11, 58), leaf_, "great canopy")
    HX = [ring(math.tau * k / 6) for k in range(6)]
    def tube(a, b, r, dom, tag):
        t = W.unit(b - a); n = int(np.linalg.norm(b - a) / 46); s1 = W.unit(U - t * (U @ t)); s2 = np.cross(t, s1)
        for i in range(n):
            for m in range(8):
                v = math.tau * (m + 0.5 * (i % 2)) / 8; d = s1 * math.cos(v) + s2 * math.sin(v); p = a + (b - a) * (i + 0.5) / n + d * r
                if ok(p):
                    w.part = tag; w.plate(p, d, t, (math.tau * r / 8 * 0.86, 11, 43), dom)
    dk = -390
    for k in range(6):                                          # six big rubber tubes
        a, b = HX[k], HX[(k + 1) % 6]; tube(a * 800 + U * dk, b * 800 + U * dk, 44, subject, "great raft"); tube(a * 335 + U * dk, b * 335 + U * dk, 30, subject, "great raft"); tube(a * 372 + U * dk, a * 752 + U * dk, 36, subject, "great raft")
        for j in range(1, 7):                                   # and a net
            R = 335 + 66 * j; w.part = "great net"; run = W.resample([a * R + U * (dk - 6), b * R + U * (dk - 6)], 58)
            for p, q in zip(run[1:-1], run[2:-1]):
                w.plate((p + q) / 2, U, W.unit(q - p), (11, 9, 52), second)
        for j in range(1, 6):
            d = a * (1 - j / 6) + b * j / 6; rod_([d * 380 + U * (dk + 10), d * 750 + U * (dk + 10)], 11, 9, second, "great net", 50)
    C = at(0, 790, 0); LA, LB = 560, 176                         # when the air is thick
    for i in range(24):
        a = -1 + 2 * (i + 0.5) / 24; r = LB * max(0.02, 1 - abs(a) ** 2.4) ** 0.55; dr = -LB * 0.55 * 2.4 * np.sign(a) * abs(a) ** 1.4 * max(0.05, 1 - abs(a) ** 2.4) ** -0.45 / LA; M = max(5, int(math.tau * r / 56))
        for m in range(16):
            if M < 14 and m >= M:
                break
            mm = 16 if M >= 14 else M; v = math.tau * (m + 0.5) / mm; d = U * math.cos(v) + G * math.sin(v); p = C + X * a * LA + d * r
            w.part = "great airship"; w.plate(p, W.unit(d - X * dr), W.unit(X + d * dr), (math.tau * r / mm * 0.90, 13, 43), second if m % 4 == 0 else subject)
    for k in range(4):                                          # its tail
        v = math.tau * (k + 0.5) / 4; d = U * math.cos(v) + G * math.sin(v)
        for i in range(3):
            for j in range(3):
                w.part = "great fins"; w.plate(C - X * (400 + 54 * i) + d * (118 + 42 * j - 14 * (2 - i)), np.cross(X, d), X, (40, 13, 51), second)
    tube(C - U * 214 - X * 110, C - U * 214 + X * 110, 34, second, "small basket")
    for k in range(6):                                          # up a rope
        a = HX[k]; e = C + X * (a @ X) * 380 - U * 150 + G * (a @ G) * 60
        for s in (-1, 1):
            m = a * 790 + U * (dk + 52) + np.cross(U, a) * s * 60; rod_([m, (m + e) / 2 + W.unit(a) * 70, e], 13, 13, second, "great ropes", 52)
    for k, (v, R) in enumerate(((1.15, 640), (1.75, 600), (2.5, 640), (0.4, 620), (4.6, 640))):        # and they all got out, in their socks
        folk(ring(v) * R + U * (dk + 12), U, ring(v + 1.5 * k), k, (leaf_, second)[k % 2], (second, leaf_)[k % 2], 0.95)
    b = ring(1.45) * 690 + U * (dk + 26); solid(b + U * 34, (X, U, G), (56, 30, 40), 24, (25, 13, 25), leaf_, "small beetle")
    for s in (-1, 1):
        for j in range(3):
            rod_([b + X * (j - 1) * 30 + U * 26, b + X * (j - 1) * 46 + G * s * 60 + U * 40, b + X * (j - 1) * 56 + G * s * 86], 11, 11, second, "small beetle", 34)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small people", "small beetle", "small basket", "great ropes")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 160, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 60, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 1020, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(140, -250, 1060).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pleasedonotgetup", "membrane": "Eitherendofit", "cytoplasm": ("Overthehills", "even"), "sky": "Allintogether"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Space"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Beetle", "Charge"), ("TreeFrog", "Time"), ("Hylobates", "Time"))]
HIVES = []
