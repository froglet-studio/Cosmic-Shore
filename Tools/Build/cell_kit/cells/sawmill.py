"""A water sawmill in a wood, with a tree on its way through a round saw as tall as a house, and the planks going off round the core in a road.

The tree is halfway to being a wardrobe.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "sawmill"
SEED = 4079
NAME = "Halfway to Being a Wardrobe"
DESCRIPTION = "It was a tree on Monday. It was a very good tree, it had an owl. And now it is lying down on a thing with wheels, and it is going, ever so slowly, towards that. And that is a saw. And it is as big as a house, and it is going round so fast that it looks as if it is standing still, and it is singing. It only knows the one note. And in goes a tree at this end and out comes a plank, and a plank, and a plank, and they are all still warm, and they smell like Christmas. And one of them is going to be a door, and one of them is going to be a boat, and one wants to go on the stage. And the river does all the pushing. And the man has got nine fingers, and he will tell you all about it, with the nine. And there is sawdust in his tea. Fly in over the log, round the light, through under the saw, and out along the planks. Keep your elbows in. Do not lean on anything."
ORIGIN = {
    "maker": "a river with a job, and a man with nine fingers",
    "today": "a flora lies down",
    "needs": "a flora that comes in one end as itself and goes out the other as furniture",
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
    C = P(530, -40, 480)                                       # and it is as big as a house
    ax, fw = W.unit(P(0.10, 0, 1)), W.unit(P(-1, 0, 0.10))
    for q, m in ((258, 36), (212, 30), (164, 24), (116, 17), (70, 11)):
        for j in range(m):
            b = math.tau * (j + 0.5 * (q % 4 > 1)) / m; o = fw * math.cos(b) + U * math.sin(b); p = C + o * q
            if ok(p):
                w.part = "great saw"; w.plate(p, ax, o, (math.tau * q / m * 0.93, 17, 45), subject if q != 164 else leaf_)
    for j in range(26):                                         # it only knows the one note
        b = math.tau * j / 26; o = fw * math.cos(b) + U * math.sin(b); tn = -fw * math.sin(b) + U * math.cos(b); p = C + o * 308 + tn * 10
        if ok(p):
            w.part = "great teeth"; w.plate(p, ax, W.unit(o + tn * 0.7), (34, 16, 62), second)
    rod_([C - ax * 130, C + ax * 130], 44, 42, second, "great axle", 44)
    LY = -150
    lg = [P((C + fw * v) @ S, LY, (C + fw * v) @ G) for v in np.arange(330, 1130, 44)]; lg = [p for p in lg if 470 < np.linalg.norm(p) < 1085]      # it was a tree on Monday
    w.part = "great log"; T.stem(w, lg, lambda t: 104 + 5 * math.sin(8 * t), 14, 44, lambda a, i: leaf_ if (5 * i + int(3 * a)) % 9 == 0 else subject, thick=20)
    for e, s in ((lg[0], -1), (lg[-1], 1)):
        for q, m in ((76, 13), (40, 7), (8, 1)):
            for j in range(m):
                b = math.tau * j / m; o = ax * math.cos(b) + U * math.sin(b); w.part = "great log ends"; w.plate(e + fw * s * 34 + o * q, fw, o, (math.tau * q / m * 0.86 if m > 1 else 30, 14, 30), second)
    for s in (-1, 1):                                           # a thing with wheels
        ln = [P((C + fw * v + ax * s * 92) @ S, LY - 138, (C + fw * v + ax * s * 92) @ G) for v in np.arange(-330, 960, 46)]; ln = [p for p in ln if 470 < np.linalg.norm(p) < 1090]
        w.part = "great bench"; [w.plate(p, U, fw, (30, 28, 43), second) for p in ln]
        for p in ln[1::4]:
            g0 = land(p @ S, p @ G)
            if p @ U - g0 > 60:
                rod_([p - U * 18, P(p @ S, g0 + 22, p @ G)], 30, 28, second, "great bench", 46)
    path = []                                                   # and out comes a plank, and a plank, and a plank
    a0 = math.atan2(C @ G, C @ S)
    for k in range(17):
        a = a0 - 0.62 - k * 0.262; r = 690 + 30 * math.sin(1.3 * k); y = -150 - 14 * k + 200 * max(0, k - 9) / 8; p = P(math.cos(a) * r, y, math.sin(a) * r); d = W.unit(P(-math.sin(a), 0, math.cos(a))); o = W.unit(P(math.cos(a), 0, math.sin(a))); up = W.unit(U + 0.35 * math.sin(1.7 * k) * o)
        for v in (-1.5, -0.5, 0.5, 1.5):
            for s in (-0.5, 0.5):
                e = p + d * 41 * v + np.cross(up, d) * s * 74
                if ok(e) and e @ U > land(e @ S, e @ G) + 24:
                    w.part = "great planks"; w.plate(e, up, d, (70, 20, 38), subject if k % 3 else leaf_)
    WC = P(-800, -90, 40)                                      # the river does all the pushing
    wa = W.unit(P(0.45, 0, 0.9)); wf = np.cross(U, wa); WR = 235
    for sd in (-1, 1):
        for j in range(26):
            b = math.tau * j / 26; o = wf * math.cos(b) + U * math.sin(b); p = WC + wa * sd * 70 + o * WR; w.part = "great wheel"; w.plate(p, wa, np.cross(wa, o), (34, 19, math.tau * WR / 26 * 0.92), second)
        for j in range(8):
            b = math.tau * j / 8; o = wf * math.cos(b) + U * math.sin(b); rod_([WC + wa * sd * 70 + o * 30, WC + wa * sd * 70 + o * (WR - 24)], 21, 18, second, "great wheel", 46)
    for j in range(16):
        b = math.tau * j / 16; o = wf * math.cos(b) + U * math.sin(b); w.part = "great paddles"; [w.plate(WC + wa * v + o * (WR + 8), np.cross(wa, o), wa, (74, 16, 40), leaf_) for v in (-44, 0, 44)]
    for i in range(20):
        for j in range(4):
            t = i / 19; p = WC + wf * (-470 + 500 * t) + U * (WR + 40 + 40 * math.sin(3 * t)) + wa * 36 * (j - 1.5) if t < 0.86 else WC + wf * (-40 + 260 * t) + U * (WR + 30 - 700 * (t - 0.86)) + wa * 36 * (j - 1.5)
            if ok(p) and np.linalg.norm(p) < 1085:
                w.part = "great river"; w.plate(p, U if t < 0.86 else W.unit(U + wf), wf if t < 0.86 else W.unit(wf - U), (28, 12, 44), leaf_ if (i + j) % 3 else subject)
    hp = P(60, land(60, 790) + 24, 790) + U * 176 * 1.25; f = W.unit(C - hp); f = W.unit(P(f @ S, 0, f @ G)); f = W.unit(f + 0.5 * G); person(hp, U, f, 1.25, (((-96, 150, 30), (-112, 236, 50)), ((92, 70, 40), (66, 70, 120))), (((-30, -88, 6), (-34, -172, 0)), ((30, -88, 6), (34, -172, 0))), leaf_, True, second, subject, second, "great man")
    for i in range(90):                                         # and there is sawdust in his tea
        a = i * W.GOLDEN; v = ((i * 0.7549) % 1); p = C - fw * (190 + 330 * v) + U * (250 - 460 * v + 90 * math.sin(a)) + ax * 130 * math.cos(a) * (0.3 + v)
        if ok(p) and np.linalg.norm(p) < 1085:
            w.part = "sawdust"; w.plate(p, W.unit(T.round_about(U, a) + U * math.sin(3 * a)), T.round_about(U, 2 * a), (17, 11, 19), subject)
    for i in range(40):                                         # still trees, at the moment
        a = i * W.GOLDEN; r = 560 + 390 * math.sqrt((i * 0.7549) % 1); b = P(math.cos(a) * r, 0, math.sin(a) * r); g0 = land(b @ S, b @ G); H = 560 + 220 * ((i * 0.5698) % 1)
        if b @ G > 60 or b @ S < -480 or any(np.linalg.norm(P(b @ S - q @ S, 0, b @ G - q @ G)) < 210 for q in path):
            continue
        path.append(b); trk = [b + U * v for v in np.arange(g0 + 24, g0 + H * 0.4, 46)]; w.part = "pine trunks"; T.stem(w, trk, lambda t: 30, 7, 46, second, thick=10)
        for k in range(7):
            q = H * 0.25 * (1 - 0.12 * k); m = 10 - k; c = b + U * (g0 + H * (0.34 + 0.10 * k))
            for j in range(m):
                v = math.tau * (j + 0.5 * (k % 2)) / m; o = P(math.cos(v), 0, math.sin(v)); e = c + o * q * 0.62
                if ok(e) and np.linalg.norm(e) < 1090:
                    w.part = "pines"; w.plate(e, W.unit(U * 0.75 + o * 0.66), W.unit(o * 0.75 - U * 0.66), (math.tau * q / m * 0.62, 11, q * 0.9), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great man face", "great man hat", "great man hands", "great man boots", "great man arms", "great man legs", "great man body", "great teeth", "great saw", "great log ends", "great log", "great axle", "great paddles", "great wheel")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-120, 150, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(780, 250, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(120, 760, 790).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -250, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Logrollers", "membrane": "Shipyard", "cytoplasm": ("Carpentry", "streams"), "sky": "Saplings"}
FLORA = [
    {"species": "Barley", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Beetle", "Time"), ("Moth", "Space"))]
HIVES = []
