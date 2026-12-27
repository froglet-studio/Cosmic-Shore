"""A great wheel like a hamster has, with the core for the axle, and a tree is running in it. It has got a sweatband on. It has got nowhere yet, and it is very pleased with how it is going.

It has done eleven miles.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "treewheel"
SEED = 4801
NAME = "Eleven Miles and It Can Still See Its House"
DESCRIPTION = "It was the doctor who said. He said, do you get out at all. And it said, well, no. And he said, do you do any walking, and it said not as such. So they got it a wheel. It did not see the point of it for about a week. It stood in it. And then something dropped off it and rolled, and the floor went, and it put a root out, and then the other one. And it was off. It has got the band for its head and it has got the bottle. It has lost all of its leaves on one side. And it looks down and there is the clothes peg, and it goes on and on, for miles, and there is the clothes peg again. It thinks that there must be a lot of them. Fly in between the rungs, not on them, they are coming round, past its knees, right through the spokes and round the light, and get in behind it and see if you can keep up. Do not say anything about the clothes peg."
ORIGIN = {
    "maker": "a tree that was told to get out more",
    "today": "a flora is on the wheel and has been round four thousand times",
    "needs": "a flora is at the top and is thinking about when to let go",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; WR = 985; HW = 270
    ax = W.unit(G + 0.0 * X); ring = lambda a, r, z: at(math.cos(a) * r, math.sin(a) * r, z)
    for z in (-HW, HW):
        rod_([ring(a, WR, z) for a in np.linspace(0, math.tau, 145)], 48, 22, subject, "great wheel", 42)
        rod_([ring(a, 505, z * 0.9) for a in np.linspace(0, math.tau, 73)], 34, 20, subject, "great hub", 42)
        for k in range(9):
            a = math.tau * k / 9 + 0.35
            if z > 0 and -2.75 < ((a + math.pi) % math.tau) - math.pi < -0.4:
                continue
            rod_([ring(a + 0.10 * math.sin(math.pi * v), 530 + 420 * v, z * (0.9 + 0.1 * v)) for v in np.linspace(0, 1, 11)], 30, 24, subject, "great spokes", 44)
    for i in range(80):                                             # rungs
        a = math.tau * i / 80; o = X * math.cos(a) + U * math.sin(a)
        for m in range(4):
            w.part = "great rungs"; w.plate(o * WR + G * (-HW + HW * 2 * (m + 0.5) / 4), o, G, (26, 6, 96), subject)
    foot = lambda a, r=WR - 42, z=0: ring(a, r, z)                  # a tree is running in it, on the bottom, in front
    zt = 110; Q = lambda a, r_, z=0: ring(math.radians(a), r_, zt + z)
    body = [Q(-97, 800), Q(-88, 760), Q(-78, 715), Q(-68, 675)]; w.part = "great trunk"; T.stem(w, W.resample(body, 24), lambda s: 74 - 12 * s, 12, 24, second, thick=11)
    lgA = [body[0], Q(-86, 850, 50), Q(-75, 850, 60), Q(-72, 895, 60)]; lgB = [body[0], Q(-106, 860, -40), Q(-116, 850, -50), Q(-125, 800, -50)]
    for q in (lgA, lgB):
        w.part = "great legs"; T.stem(w, W.resample(q, 24), lambda s: 46 - 14 * s, 9, 24, second, thick=11); t = W.unit(q[-1] - q[-2]); fwd = W.unit(np.cross(t, G)); fwd = fwd if fwd @ X > 0 else -fwd; solid(q[-1] + t * 6 + fwd * 22, (np.cross(fwd, G), G, fwd), (30, 38, 66), 30, (24, 12, 28), lambda e: leaf_, "great shoes")
    HC = Q(-53, 640, 60); fo = W.unit(G + 0.35 * X + 0.05 * U); fu = W.unit(0.45 * X + 0.9 * U); fu = W.unit(fu - fo * (fu @ fo)); fx = np.cross(fu, fo)
    solid(HC, (fx, fu, fo), (122, 118, 106), 70, (42, 11, 44), lambda e: second, "great face"); F = lambda x, y, z=0: HC + fx * x + fu * y + fo * (z + math.sqrt(max(0.02, 1 - (x / 122) ** 2 - (y / 118) ** 2)) * 106 + 14)
    for e in (-1, 1):
        w.part = "great eyes"; w.plate(F(e * 44, 18, 8), fo, fu, (50, 14, 60), leaf_); w.part = "great pupils"; w.plate(F(e * 42 + 6, 16, 28), fo, fu, (22, 14, 26), second)
        w.part = "great cheeks"; w.plate(F(e * 78, -36, 4), W.unit(fo + 0.7 * e * fx), fu, (38, 16, 32), subject)
    w.part = "great nose"; w.plate(F(0, -10, 26), fo, fu, (32, 40, 38), subject); w.part = "great puffing"; w.plate(F(0, -62, 14), fo, fu, (44, 16, 30), leaf_)
    for m in range(2):                                              # a sweatband
        rod_([HC + fu * (62 + 25 * m) + (fx * math.cos(a) + fo * math.sin(a)) * (122 - 14 * m) for a in np.linspace(0, math.tau, 25)], 24, 18, subject, "great sweatband", 30)
    for q in ([Q(-71, 660, 70), Q(-66, 760, 130), Q(-56, 800, 170), Q(-51, 740, 190)], [Q(-71, 690, -60), Q(-84, 640, -90), Q(-92, 580, -80), Q(-86, 545, -60)]):
        w.part = "great arms"; T.stem(w, W.resample(q, 24), lambda s: 32 - 9 * s, 8, 24, second, thick=11); solid(q[-1], (X, U, G), (38, 38, 38), 24, (26, 12, 26), lambda z: second, "great fists")
    for i in range(74):                                             # leaves, streaming off behind
        v = (i * 0.7549) % 1; a = i * W.GOLDEN; o = fx * math.cos(a) + G * math.sin(a); vv = (i + 0.5) / 74; p = HC - fo * 95 + fu * (92 + 118 * vv) + o * (185 * math.sqrt(1 - vv * vv * 0.86)) + (-X * 0.9 + U * 0.25) * 60 * vv
        if np.linalg.norm(p) > 440:
            w.part = "great crown"; n2 = W.unit(o * (1.1 - vv) + fu * (0.2 + vv)); w.plate(p, n2, W.unit(np.cross(n2, fu + 0.2 * G)), (42, 24, 46), leaf_)
    for i in range(46):
        v = ((i * 0.7549) % 1); a = math.radians(-100 - 190 * v); r = 735 + 150 * math.sin(2.4 * i); z = 60 + 190 * math.cos(1.9 * i); p = ring(a, r, z); d = W.unit(-X * math.sin(a) + U * math.cos(a)); w.part = "flying leaves"; w.plate(p, W.unit(G + 0.8 * math.sin(3 * i) * X + 0.6 * math.cos(2 * i) * U), d, (50, 20, 84), leaf_)
    for z in (-HW - 120,):                                          # a stand
        for e in (-1, 1):
            rod_([at(e * (30 + 560 * v), -20 - 960 * v if False else -430 * 1.0 - 520 * v, z - 60) for v in np.linspace(0.08, 1, 14)], 54, 40, second, "great stand", 44)
    pg = ring(-1.95, WR - 62, 190); o = W.unit(-pg + G * 190)       # the clothes peg
    for e in (-1, 1):
        rod_([pg + o * 10 + G * e * 12 + X * 0, pg + o * 62 + G * e * 22, pg + o * 110 + G * e * 17], 17, 15, subject, "clothes peg", 40)
    bt = ring(2.55, 760, 420); rod_([bt - U * 60, bt, bt + U * 60], 58, 58, leaf_, "water bottle", 40); rod_([bt - U * 84, bt - U * 124 + X * 26], 20, 20, subject, "water bottle spout", 30)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great eyes", "great pupils", "great nose", "great puffing", "great sweatband", "great crown", "clothes peg", "water bottle")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-70, -400, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 260, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(620, -420, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Rollerskate", "membrane": "Contraption", "cytoplasm": ("Downhillfast", "clumps"), "sky": "Vigil"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squirrel", "Time"), ("Swift", "Space"), ("Hedgehog", "Mass"), ("Ladybird", "Charge"), ("Moth", "Space"), ("Lemur", "Time"))]
HIVES = []
