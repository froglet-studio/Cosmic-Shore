"""A belt going round and round the core with Christmas trees standing up on it, fat ones going into a big funnel and thin ones in string bags coming out.

One of them has got a robin in it, and it is in there too.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "treeconveyor"
SEED = 4289
NAME = "Would You Like That Wrapped"
DESCRIPTION = "It is a very long way round for a tree. You stand still, and you are chosen. And it is lovely to be chosen, nobody had ever said, oh, that one, and clapped. And then there is a belt. And they are all on it, one behind the other, with their arms out. And in front there is a sort of a noise. It is a sort of a big trumpet, and the one in front goes into it, and it goes whoomph, and it comes out the other side with its arms down by its sides like somebody in a lift. And you can hear it saying, I am fine, I am fine. And there is one that did not want to, it has got its branches out and it is holding on to the edges. And there was a robin. And there is a man with a glove. Fly in behind the last one, round the light, along over all the pointed tops, and out through the trumpet. Breathe in. Everybody breathe in."
ORIGIN = {
    "maker": "one man, one machine, and nine days to do it in",
    "today": "a flora has got its arms by its sides",
    "needs": "a flora that would rather be carried just as it is, thank you",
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
    R = 800; Y = -386; o_ = lambda a: S * math.cos(a) + G * math.sin(a); t_ = lambda a: -S * math.sin(a) + G * math.cos(a); F = 0.36
    n_ = 104
    w.part = "great belt"; T.sheet(w, lambda u, v: o_(u) * (R + v) + U * (Y + 6 * math.sin(12 * u)), np.linspace(0, math.tau, n_ + 1), np.linspace(-116, 116, 6), lambda i, j: subject if i % 8 else second, thick=16)
    for i in range(26):                                         # rollers under it, and legs
        a = math.tau * i / 26; w.part = "great rollers"
        for k in range(6):
            v = math.tau * k / 6; w.plate(o_(a) * R + U * (Y - 44) + (U * math.cos(v) + t_(a) * math.sin(v)) * 21, U * math.cos(v) + t_(a) * math.sin(v), o_(a), (22, 11, 220), leaf_)
        if i % 2 == 0:
            for s in (-1, 1):
                b = o_(a) * (R + 128 * s); rod_([b + U * (Y + 26), b + U * (land(b @ S, b @ G) + 12)], 24, 20, second, "great legs", 44)
    for s in (-1, 1):
        rod_([o_(u) * (R + 138 * s) + U * (Y + 34) for u in np.linspace(F + 0.24, F + math.tau - 0.24, 130)], 32, 18, second, "great rail", 46)
    NT = 15
    for k in range(NT):
        a = F + 0.52 + (math.tau - 0.94) * k / (NT - 1); b = o_(a) * R + U * (Y + 20); wrapped = a - F > 3.35; o, t = o_(a), t_(a); x = 1 if k % 2 else -1; H = min(600, math.sqrt(1080 ** 2 - R * R) - Y - 20) * (0.94 - 0.08 * (k % 3))
        rod_([b, b + U * 60], 34, 32, second, "tree trunks", 30)
        if not wrapped:                                         # with their arms out
            for z in range(7):
                q = 150 * (1 - 0.125 * z); m = 11 - z; c = b + U * (74 + (H - 110) * z / 6.6)
                for j in range(m):
                    v = math.tau * (j + 0.5 * (z % 2)) / m; e = o * math.cos(v) + t * math.sin(v)
                    for r_, wd in ((0.36, 0.44), (0.80, 0.80)):
                        w.part = "fat trees"; w.plate(c + e * q * r_ - U * 28 * r_ ** 2, W.unit(U * 0.82 + e * 0.5), W.unit(e * 0.82 - U * 0.5), (math.tau * q / m * wd * 0.8, 11, q * 0.42), leaf_)
            rod_([b + U * (H - 40), b + U * H], 15, 14, leaf_, "fat trees", 30)
        else:                                                   # like somebody in a lift
            for z in range(13):
                v0 = z / 12; r = 62 * math.sin(math.pi * min(1, 0.16 + 0.80 * v0)) ** 0.7; c = b + U * (74 + (H - 90) * v0)
                for j in range(8):
                    v = math.tau * (j + 0.5 * (z % 2)) / 8; e = o * math.cos(v) + t * math.sin(v); w.part = "thin trees"; w.plate(c + e * r, e, W.unit(U + 0.10 * e), (math.tau * r / 8 * 0.9, 12, (H - 90) / 12 * 0.86), leaf_)
            for h in (-1, 1):                                   # in a string bag
                for s in range(3):
                    rod_([b + U * (80 + (H - 100) * v) + (o * math.cos(h * 7 * v + 2.1 * s) + t * math.sin(h * 7 * v + 2.1 * s)) * (62 * math.sin(math.pi * min(1, 0.16 + 0.80 * v)) ** 0.7 + 21) for v in np.linspace(0, 1, 26)], 13, 11, subject, "string bags", 34)
    c, t, o = o_(F) * R + U * (Y + 250), t_(F), o_(F)           # it is a sort of a big trumpet
    prof = lambda v: 118 + 176 * (max(0, v) / 230) ** 1.7
    w.part = "great funnel"; T.sheet(w, lambda u, v: c + t * v + (o * math.cos(u) + U * math.sin(u)) * prof(v), np.linspace(0, math.tau, 31), np.linspace(-190, 230, 11), lambda i, j: second if j in (0, 4, 9) else subject, skip=lambda i, j: math.sin(math.tau * (i + 0.5) / 30) * prof(-190 + 42 * j) < -246, thick=16)
    for s in (-1, 1):
        for g in (-120, 60):
            b = c + t * g + o * s * 150; rod_([b - U * 60, b + U * (land(b @ S, b @ G) + 14 - b @ U)], 34, 30, second, "great funnel legs", 44)
    Q = 1.0; a = F + 0.62; b = o_(a) * 985; b = b * 0.985; h = b + U * (land(b @ S, b @ G) + 16 + 176 * Q); person(h, U, W.unit(-o_(a) * 0.55 - t_(a)), Q, (((-92, 110, 60), (-60, 60, 130)), ((92, 110, 60), (60, 150, 130))), (((-28, -88, 6), (-34, -172, 0)), ((28, -88, 6), (34, -172, 0))), subject, True, leaf_, second, second, "great man") if np.linalg.norm(h + U * 260) < 1100 else None
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great man face", "great man hat", "great man hands", "great man boots", "great man arms", "great man legs", "great man body", "string bags", "great funnel", "great funnel legs", "thin trees", "fat trees", "tree trunks", "great rail", "great belt", "great rollers", "great legs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 80, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-860, 260, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(260, 900, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -300, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Nutcracker", "membrane": "Postroom", "cytoplasm": ("Yuletide", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Siskin", "Mass"))]
HIVES = []
