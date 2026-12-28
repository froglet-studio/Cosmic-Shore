"""A man went out to hug a tree, and the tree has hugged him back. It has got both its arms right round the core and its cheek down on the top of it, and its eyes shut, and all that you can see of the man is his legs.

It has been waiting for somebody to go first.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "hugback"
SEED = 4673
NAME = "It Is Not Letting Go Yet"
DESCRIPTION = "You are supposed to do it for a minute. It said so on the leaflet. You take your watch off, and you find one that you like the look of, and you put your arms round it, and you listen. So he did that. He felt a bit of a fool. He got to about forty. And there was a creak, and something came round the back of him, very slowly, the way that your auntie does it, and it had got twigs on. And that was at ten past two. It is very strong. It smells of rain. It is patting him. Nobody has ever done this one, it is a bit out of the way and it has got a face, and it is two hundred and thirty years old and it did not like to ask. He has stopped wriggling. It is quite nice, once you stop. Fly in under an elbow, round the light, up past the cheek and through its hair, and down round the fingers. Then hold on. It would like you to stay for the other half of it."
ORIGIN = {
    "maker": "a leaflet, and two hundred and thirty years of nobody",
    "today": "a flora got in on the end of it, you can always get one more in",
    "needs": "a flora is crying, but it is fine, it is a nice one",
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
    X = -S; tk = [(-1090, -330, -30), (-940, -400, -20), (-740, -520, 0), (-480, -590, 6), (-200, -625, 0), (80, -640, -10), (340, -600, -10), (560, -480, 0), (720, -310, 26), (800, -150, 50)]
    TK = W.resample([U * y + G * g + X * x for y, g, x in tk], 34); w.part = "great trunk"; T.stem(w, TK, lambda s: 150 - 26 * s + 60 * max(0, 0.2 - s) / 0.2, 19, 34, second, thick=9)
    for k in range(9):                                          # roots
        a = math.tau * k / 9 + 0.2; o = X * math.cos(a) + G * math.sin(a); b0 = TK[1]; rod_([b0 + o * r - U * (0.0006 * (r - 180) ** 2 - 20 * math.sin(r / 60 + k)) for r in (190, 250, 320, 390)], 46, 36, second, "great roots", 44)
    hc = U * 800 + G * -20 + X * 30; hu = W.unit(U + 0.55 * G); hf = W.unit(G - 0.62 * U); hx = X                # its cheek down on the top of it
    hc = U * 742 + G * 40 + X * 30; H = lambda x, y, z=0: hc + hx * x + hu * y + hf * z
    solid(hc, (hx, hu, hf), (190, 186, 176), 170, (44, 11, 46), lambda e: second, "great head")
    for s in (-1, 1):                                           # and its eyes shut
        rod_([H(s * 82 + x, 44 - 22 * math.cos(x / 52 * math.pi / 2) , 196 - 0.011 * (s * 82 + x) ** 2 * 0.5) for x in np.linspace(-52, 52, 7)], 24, 24, subject, "great eyes", 20)
        rod_([H(s * 82 + x, 96 + 12 * math.cos(x / 52 * math.pi / 2), 178 - 0.004 * (s * 82 + x) ** 2) for x in np.linspace(-56, 56, 6)], 24, 22, second, "great brows", 26)
        for m in range(7):
            v = math.tau * m / 7; w.part = "great cheeks"; w.plate(H(s * 118 + (24 * math.cos(v) if m else 0), -26 + (24 * math.sin(v) if m else 0), 168), W.unit(hf + 0.6 * s * hx), hu, (23, 13, 23), subject)
    rod_([H(x, -72 - 26 * math.cos(x / 78 * math.pi / 2), 194 - 0.006 * x * x) for x in np.linspace(-78, 78, 9)], 24, 24, subject, "great smile", 20)
    solid(H(0, 4, 206), (hx, hu, hf), (30, 26, 44), 18, (22, 13, 22), lambda e: second, "great nose")
    ends = []
    for s in (-1, 1):                                           # both its arms right round the core
        dy = 60 * s - 40; am = [TK[int(len(TK) * 0.70)] + X * s * 90, X * s * 380 - G * 520 + U * (250 + dy * 0.4), X * s * 590 - G * 200 + U * (90 + dy * 0.6), X * s * 610 + G * 140 + U * (-20 + dy * 0.8), X * s * 430 + G * 440 + U * (-80 + dy), X * s * 130 + G * 600 + U * (-120 + dy), X * s * -110 + G * 610 + U * (-130 + dy)]
        w.part = "great arms"; T.stem(w, W.resample(am, 30), lambda v: 84 - 38 * v, 11, 30, subject, thick=9); e_ = am[-1]
        for j in range(5):                                      # it had got twigs on
            yy = (j - 2) * 34; f0 = e_ - X * s * 30 + U * yy * 0.8; rod_([f0, f0 - X * s * 90 + U * yy * 0.5 - G * 10, f0 - X * s * 170 + U * yy * 0.7 - G * 60, f0 - X * s * 220 + U * yy * 0.8 - G * 110] if j else [f0 + U * 20, f0 - X * s * 50 - U * 60 + G * 10, f0 - X * s * 80 - U * 120], 32, 28, subject, "great fingers", 34)
        el = am[3]; 
        for j in range(26):                                     # leaves at the elbows
            v = (j * 0.7549) % 1; p = am[2] * (1 - v) + am[4] * v; o = W.unit(p - U * (p @ U)); a = 2.4 * j; d = W.unit(o * (0.6 + 0.4 * math.cos(a)) + U * math.sin(a) + G * 0.3); w.part = "great leaves"; b = p + d * 104
            for z in range(3):
                w.plate(b + d * 38 * (z + 0.3), W.unit(np.cross(d, np.cross(o + 0.1 * U, d))), d, ((36, 58, 30)[z], 14, 37), leaf_)
    for i in range(260):                                        # up through its hair
        d0 = np.asarray(W.fibonacci(260)[i]); d = W.unit(d0[0] * hx + d0[1] * hu + d0[2] * hf)
        if d @ hu < 0.16 and d @ hf > -0.35 or d @ hf > 0.62 or d @ hu < -0.5:
            continue
        p = hc + d * (214 + 26 * math.sin(2.7 * i)); g = W.unit(d + 0.5 * np.cross(d, hf) * math.sin(i) + 0.35 * hu); n = W.unit(np.cross(g, np.cross(d, g + 0.2 * hx)))
        for z in range(3):
            if np.linalg.norm(p + g * 38 * (z + 1)) < 1150:
                w.part = "great hair"; w.plate(p + g * 38 * (z + 0.4), n, g, ((38, 60, 32)[z], 14, 37), leaf_)
    for s in (-1, 1):                                           # all that you can see of the man is his legs
        a = 0.16 * s; hp = X * (s * 48 + 20) + G * 470 - U * 250; pts = [hp, hp - U * 130 + G * (60 if s > 0 else 20), hp - U * (270 if s > 0 else 290) + G * (10 if s > 0 else 60)]
        rod_(pts, 62, 56, leaf_, "great legs", 44); w.part = "great boots"; w.plate(pts[-1] - U * 34 + G * 34, U, G, (62, 40, 118), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great eyes", "great smile", "great cheeks", "great boots")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 160, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-860, 140, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -420, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Movealongplease", "membrane": "Pinwheels", "cytoplasm": ("Birdsong", "even"), "sky": "Sincethursday"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Koala", "Time"), ("Opisthocomus", "Space"), ("Alucita", "Mass"),
    ("Beetle", "Charge"), ("Lacewing", "Space"), ("Moth", "Time"))]
HIVES = []
