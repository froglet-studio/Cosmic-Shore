"""A big happy tree is playing leapfrog, and it is over the core with its arms straight and its legs out at the sides. It has got a run up of about a mile. All the little pines are doing it as well, over each other, in a line underneath.

The core was only bending down to do its lace.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "leapfrogwood"
SEED = 4831
NAME = "I Was Only Doing My Lace"
DESCRIPTION = "You have to put your head in. That is what everybody tells you. You put your head in and you hold on to your knees and somebody shouts. And the light had not heard any of that, it was not playing. It had stopped by the side of the path. It was just doing its lace. And there was a sort of a thudding. And it got louder, and somebody went wheeee. And here he is. He has not done this since he was a sapling. He weighs eleven tons. He has gone very high, everybody says so, he has left a boot behind. He has not thought about the other side, and there is a pond. Fly in under his arms, over the light and between his hands, up past his chin, he would wave but look, and out over his back through all the leaves that have not caught up, and down and along with the little ones, up, and over, and up, and over. Do not stop to do anything."
ORIGIN = {
    "maker": "a tree of eleven tons and somebody who bent down",
    "today": "a flora was asleep in the top, and has never been this high",
    "needs": "a flora is on the grass, and has got one of the boots",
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
    body = [at(0, 640, -420), at(0, 720, -260), at(0, 735, -80), at(0, 715, 80), at(0, 690, 190)]        # coming over, head first
    w.part = "great trunk"; T.stem(w, W.resample(body, 30), lambda s: 150 - 26 * s, 17, 30, second, thick=9)
    HC = at(0, 640, 330); fo = W.unit(G - 0.10 * U); fx = X; fu = W.unit(U - fo * (U @ fo))
    solid(HC, (fx, fu, fo), (176, 158, 140), 100, (48, 11, 50), lambda z: second, "great face"); F = lambda x, y, z=0: HC + fx * x + fu * y + fo * (z + math.sqrt(max(0.02, 1 - (x / 176) ** 2 - (y / 158) ** 2)) * 140 + 14)
    for e in (-1, 1):
        w.part = "great eyes"
        for i in range(-1, 2):
            for j in range(-1, 2):
                if abs(i) + abs(j) < 2:
                    w.plate(F(e * 66 + 25 * i, 38 + 25 * j, 6), fo, fu, (24, 13, 24), leaf_)
        w.part = "great pupils"; w.plate(F(e * 60, 26, 25), fo, fu, (26, 13, 28), second); w.part = "great cheeks"; w.plate(F(e * 120, -24, 2), W.unit(fo + 0.7 * e * fx), fu, (46, 16, 42), subject)
        rod_([F(e * (28 + 84 * v), 100 + 26 * math.sin(math.pi * v), 8) for v in np.linspace(0, 1, 6)], 26, 20, leaf_, "great brows", 24)
    w.part = "great nose"; w.plate(F(0, 0, 26), fo, fu, (42, 48, 50), subject)
    rod_([F(74 * math.cos(v), -62 + 34 * math.sin(v), 10) for v in np.linspace(math.pi, math.tau, 11)] + [F(74 * math.cos(v), -62, 10) for v in np.linspace(0, math.pi, 7)], 23, 18, subject, "great grin", 24)     # wheeee
    for e in (-1, 1):
        q = [at(e * 130, 690, 110), at(e * 215, 600, 190), at(e * 215, 500, 230), at(e * 175, 424, 200)]; w.part = "great arms"; T.stem(w, W.resample(q, 26), lambda s: 58 - 16 * s, 10, 26, second, thick=10)
        for k in range(4):
            d = W.unit(G * math.cos(0.5 * (k - 1.5)) + X * (math.sin(0.5 * (k - 1.5)) - 0.4 * e)); rod_([q[-1] + U * 6 + d * v - U * 0.0011 * v * v for v in (24, 62, 100)], 25, 20, second, "great fingers", 30)
        q = [at(e * 70, 640, -380), at(e * 300, 640, -330), at(e * 560, 560, -230), at(e * 760, 400, -90), at(e * 860, 200, 60), at(e * 880, 30, 200)]; w.part = "great legs"; T.stem(w, W.resample(q, 28), lambda s: 104 - 44 * s, 13, 28, subject, thick=10)     # and out at the sides
        t = W.unit(q[-1] - q[-2]); toe = W.unit(X * e * 0.75 + G * 0.6); toe = W.unit(toe - t * (toe @ t)); sd = np.cross(t, toe)
        for k in range(3):
            c = q[-1] + t * (6 + 25 * k); rod_([c + (sd * math.cos(a) + toe * math.sin(a)) * 62 for a in np.linspace(0, math.tau, 15)], 23, 20, leaf_ if k % 2 == 0 else second, "great socks", 28)
        b = q[-1] + t * 92
        if e > 0:
            solid(b + toe * 40, (sd, t, toe), (58, 50, 112), 54, (32, 13, 36), lambda g: second, "great boots"); w.part = "great soles"
            for j in range(6):
                w.plate(b + toe * (-54 + 36 * j) + t * 60, t, sd, (32, 14, 96 - 5 * abs(j - 3) ** 2), leaf_)
        else:                                                   # he has left a boot behind
            for k in range(5):
                d = W.unit(toe + sd * 0.34 * (k - 2)); rod_([b - t * 10 + d * 30, b - t * 2 + d * 74, b + t * 2 + d * 108], 24, 22, second, "great toes", 32)
    bt = at(-520, -160, -780); bx = W.unit(X + 0.4 * G); solid(bt + bx * 40, (np.cross(bx, U), U, bx), (58, 50, 112), 50, (32, 13, 36), lambda g: second, "left boot"); w.part = "left boot"; T.stem(w, W.resample([bt - bx * 20 + U * 40, bt - bx * 24 + U * 130], 26), lambda s: 58, 11, 26, second, thick=11)
    cc = at(0, 870, 130)                                        # the leaves have not caught up
    ls = [cc + X * z[0] * 250 + U * z[1] * 100 + G * (z[2] * 190 - 60) for z in map(np.asarray, W.fibonacci(14))]
    for m, l in enumerate(ls):
        for i in range(42):
            z = np.asarray(W.fibonacci(42)[i]); d = W.unit(X * z[0] + U * z[1] + G * z[2]); p = l + d * 100
            if d @ W.unit(l - cc) < -0.1 or np.linalg.norm(p) > 1140 or np.linalg.norm(p - HC) < 215 or min(np.linalg.norm(p - y) for j, y in enumerate(ls) if j != m) < 96:
                continue
            y_ = W.unit(np.cross(d, G + 0.2 * U)); w.part = "great crown"; w.plate(p, d, W.unit(y_ + 0.5 * math.sin(i) * np.cross(d, y_)), (42, 15, 54), leaf_)
    for i in range(40):
        v = (i * 0.7549) % 1; h = (i * 0.5698) % 1; p = at(-260 + 520 * h, 860 - 200 * v + 60 * math.sin(i), -260 - 560 * v)
        if np.linalg.norm(p) < 1130:
            w.part = "loose leaves"; w.plate(p, W.unit(U + math.sin(2 * i) * X + 0.5 * G), W.unit(G + 0.6 * math.cos(3 * i) * X), (38, 13, 62), leaf_)
    for k in range(9):                                          # and all the little ones, over each other
        a = math.radians(-162 + 18 * k); o = X * math.cos(a) + U * math.sin(a); t = W.unit(-X * math.sin(a) + U * math.cos(a)); up_ = k % 2; R = 690 + (0 if up_ else 215); c = o * R + G * 130; h = 175; n_ = -o
        ti = 0.0 if up_ else 0.55; n_ = W.unit(-o * math.cos(ti) + t * math.sin(ti)); b = c + o * 40; g = W.unit(np.cross(n_, G)); k_ = np.cross(n_, g)
        if not up_:
            b = o * 1010 + G * 130
        else:
            b = o * 760 + G * 130
        rod_([b, b + n_ * 40], 24, 24, second, "pine trunks", 40)
        for j in range(3):
            r = (62 - 16 * j) * h / 165; y = h * (0.22 + 0.25 * j); w.part = "small pines"; T.sheet(w, lambda a_, u: b + n_ * (y + u * h * 0.30) + (g * math.cos(a_) + k_ * math.sin(a_)) * r * (1 - 0.86 * u), np.linspace(0, math.tau, 9), np.linspace(0, 1, 3), leaf_, thick=11)
        for e in (-1, 1):
            f_ = b + t * e * (26 if not up_ else 66) - n_ * (18 if not up_ else -8); w.part = "small boots"; w.plate(f_ + G * 8, n_, G, (26, 18, 48), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great eyes", "great pupils", "great nose", "great grin", "great brows", "great toes", "great boots", "small boots")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(20, 190, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 300, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itsaysitonthemenu", "membrane": "Racecourse", "cytoplasm": ("Leapyear", "even"), "sky": "Pencil"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Time"), ("FlyingFrog", "Space"), ("Jerboa", "Mass"), ("Ladybird", "Charge"), ("Grasshopper", "Space"), ("Tadpole", "Time"))]
HIVES = []
