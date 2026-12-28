"""A brass bed in the middle of a wood with a wolf sitting up in it in a nightcap, the covers pulled up to its chin, trying to look like somebody's grandmother.

The core is the lamp, and it is doing it no favours.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bigteeth"
SEED = 4013
NAME = "She Has Not Been Very Well"
DESCRIPTION = "Come in, dear, it is open. She has not been very well. She has got a bit of a throat. And she has got the nightcap on, with the frill, and she has got the covers right up. And you do say to yourself, that is a big nose. But then you do not like to say. It is the light, that is what it is, it is that lamp. And you say, what big ears you have got. And there is a sort of a pause. And she says, they run in the family. And you say, what big eyes. And she says, sit down, dear, sit a bit nearer, I can not see you all the way over there. And there is a tail. There is definitely a tail, it is hanging out at the bottom, and it is wagging. And you have got a cake, and some butter, and you are the only person in this wood who has not noticed. Fly in over the foot of the bed, round the light, under the covers, and out past the slippers. They are the wrong way round."
ORIGIN = {
    "maker": "one red hood, one short cut, and a nightcap that nearly fits",
    "today": "a flora has a path through it",
    "needs": "a flora that has a path through it, and did say to stay on that",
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
    by = -250    # the bed runs left to right behind and under the core
    def quilt(u, v):
        s_ = 330 - 1010 * u; b = 2 * v - 1; g_ = 60 + b * 330; y = by + 150 * math.exp(-((abs(b) * 1.9) ** 4)) + 60 * math.exp(-((u - 0.10) / 0.16) ** 2) + 26 * math.cos(9 * u) * (1 - b * b) - 250 * max(0, abs(b) - 0.72); d2 = 462 ** 2 - s_ ** 2 - g_ ** 2; return P(s_, min(y, -math.sqrt(d2)) if d2 > 0 else y, g_)
    w.part = "great covers"; T.sheet(w, quilt, np.linspace(0, 1, 20), np.linspace(0, 1, 18), lambda i, j: second if (i // 2 + j // 2) % 2 else leaf_, thick=12)
    for s_, H, tag in ((560, 640, "great bed head"), (-740, 210, "great bed foot")):
        for m in range(9):
            g_ = 60 + 90 * (m - 4); g0 = land(s_, g_) + 30; top = by + H * (0.62 + 0.38 * math.cos((m - 4) / 4 * 1.35)); q = [p for p in (P(s_, y, g_) for y in np.arange(g0, top, 44))]; q = [p for p in q if ok(p) and np.linalg.norm(p) < 1085]
            if len(q) > 1:
                rod_(q, 26 if m in (0, 8) else 17, 26 if m in (0, 8) else 17, second, tag, 44); w.part = tag; w.plate(q[-1] + U * 40, U, G, (42, 36, 42), subject)
        for y in (0, 1):
            q = [P(s_ + 26, by + (H * (0.62 + 0.38 * math.cos((m - 4) / 4 * 1.35)) - 30 if y else 20), 60 + 90 * (m - 4)) for m in range(9)]; q = [p for p in q if ok(p) and np.linalg.norm(p) < 1085]; rod_(q, 24, 20, second, tag, 44)
    for i in range(3):                                          # the pillows
        solid(P(455, by + 130 + 86 * i, 70 + 40 * (i - 1)), (G, U, S), (190 - 20 * i, 48, 90), 54, (54, 20, 46), leaf_, "great pillows")
    hd = P(330, 330, 390); hf = W.unit(P(-0.52, -0.06, 0.80)); hu = W.unit(U - hf * (U @ hf)); hx = np.cross(hu, hf); k = 1.3   # it is that lamp
    solid(hd, (hx, hu, hf), (122 * k, 118 * k, 116 * k), 104, (52, 28, 54), subject, "great wolf")
    nk = W.resample([hd - hu * 120, P(420, 120, 330), P(440, -60, 230)], 44); w.part = "great wolf"; T.stem(w, nk, lambda t: 110 + 50 * t, 13, 44, subject, thick=16)
    for i in range(8):                                          # that is a big nose
        v = i / 7; rr = (72 - 36 * v) * k; q = hd + hf * (100 + 190 * v) * k - hu * 26 * k; w.part = "great muzzle"
        for m in range(8):
            b = math.tau * m / 8; o = hx * math.cos(b) + hu * 0.8 * math.sin(b)
            if m not in (6,):
                w.plate(q + o * rr, W.unit(o + 0.2 * hf), hf, (rr * 0.72, 16, 32), subject)
    w.part = "great nose"; w.plate(hd + hf * 306 * k - hu * 14 * k, hf, hx, (50, 30, 66), leaf_)
    for s in (-1, 1):
        for i in range(6):                                      # it is trying to smile
            v = i / 5; w.part = "great teeth"; w.plate(hd + hf * (150 + 130 * v) * k + hx * s * (72 - 34 * v) * k - hu * (72 - 16 * v) * k, W.unit(hx * s + 0.4 * hf), hu, (19, 15, 38 if i % 2 else 26), leaf_)
        c = hd + hf * 112 * k + hx * s * 54 * k + hu * 52 * k; n = W.unit(hf + 0.3 * s * hx + 0.3 * hu); a1 = W.unit(np.cross(n, hu)); a2 = np.cross(n, a1)
        for m in range(9):                                      # what big eyes
            b = math.tau * m / 9; w.part = "great eyes"; w.plate(c + n * 16 + (a1 * math.cos(b) + a2 * math.sin(b)) * 40, n, W.unit(-a1 * math.sin(b) + a2 * math.cos(b)), (17, 20, 25), leaf_)
        w.plate(c + n * 24 - a1 * 8, n, hu, (26, 20, 40), second)
        for m in range(4):                                      # they run in the family
            w.part = "great ears"; w.plate(hd + hu * (118 + 46 * m) * k + hx * s * (84 + 14 * m) * k, hf, W.unit(hu + 0.2 * s * hx), ((74 - 19 * m) * k, 24, 42 * k), subject)
        pw = P(120 + 40 * s, by + 190, 330 + 26 * s) if s < 0 else P(290, by + 200, 440); solid(pw, (S, U, G), (58, 44, 60), 30, (36, 24, 38), subject, "great paws"); [rod_([pw + G * 56 + S * 24 * (m - 1) - U * 6, pw + G * 92 + S * 27 * (m - 1) - U * 34], 14, 14, leaf_, "great claws", 34) for m in range(3)]
    w.part = "great nightcap"                                   # with the frill
    for i in range(6):
        v = i / 5; rr = (112 - 60 * v) * k; c = hd + hu * (92 + 66 * v) * k - hf * (16 + 66 * v) * k; m = max(6, int(math.tau * rr / 50))
        for j in range(m):
            b = math.tau * (j + 0.5 * (i % 2)) / m; o = hx * math.cos(b) + hf * math.sin(b); w.plate(c + o * rr, W.unit(o + 0.5 * hu), W.unit(hu - 0.5 * o), (46, 15, 26 * k), second)
    for j in range(20):
        b = math.tau * j / 20; o = hx * math.cos(b) + hf * math.sin(b); w.part = "great frill"; w.plate(hd + hu * (70 + 7 * (-1) ** j) * k + o * 142 * k, W.unit(hu + 0.3 * o), o, (38, 15, 50), leaf_)
    c = hd + hu * 158 * k - hf * 82 * k; rod_([c, c + hu * 40 - hf * 110, c - hu * 60 - hf * 200, c - hu * 150 - hf * 220], 44, 36, second, "great nightcap", 34)
    tl = W.resample([P(-600, by + 60, 330), P(-660, by - 60, 440), P(-600, by - 130, 560), P(-520, by - 80, 660)], 38); w.part = "great tail"; T.stem(w, [p for p in tl if ok(p)], lambda t: 26 + 46 * math.sin(math.pi * min(1, 0.1 + 0.85 * t)), 9, 38, subject, thick=18)     # there is definitely a tail
    b = P(-380, 0, 840); b = b + U * (land(b @ S, b @ G) + 24 + 176 * 1.3); person(b, U, P(0.55, 0.12, -0.8), 1.3, (((-90, 70, 24), (-60, 30, 90)), ((92, 60, 10), (100, -20, 20))), (((-28, -88, 6), (-30, -172, 0)), ((28, -88, 6), (30, -172, 0))), leaf_, False, second, leaf_, leaf_, "great red hood")
    at_ = b - U * 90; [w.plate(at_ + np.cross(U, P(0.55, 0, -0.8)) * 130 + P(math.cos(v) * 44, -30, math.sin(v) * 44), P(math.cos(v), 0, math.sin(v)), U, (36, 15, 50), subject) for v in np.arange(0, 6.2, 0.78)]
    for s in (0, 1):                                            # they are the wrong way round
        p = P(-60 - 130 * s, 0, 640 + 26 * s); p = p + U * (land(p @ S, p @ G) + 42); solid(p, (S, U, G), (46, 28, 80), 26, (32, 20, 40), subject, "great slippers", keep=lambda e: e[1] < 0.5 or e[2] > 0)
    for i in range(13):                                         # a path through it
        b = math.pi * (1.0 + 1.0 * i / 12); r = 860 + 60 * (i % 2); p = P(math.cos(b) * r, 0, math.sin(b) * r); g0 = land(p @ S, p @ G); q = [p + U * y for y in np.arange(g0 + 24, 500, 60)]; q = [a for a in q if ok(a) and np.linalg.norm(a) < 1085]
        if len(q) > 3:
            w.part = "wood"; T.stem(w, q, lambda t: 46 - 14 * t, 6, 60, leaf_, thick=6); [rod_([q[-1] - U * 44 * m, q[-1] - U * 44 * m + W.unit(P(math.cos(v), 0.7, math.sin(v))) * 150], 20, 18, leaf_, "wood", 50) for m, v in enumerate((i, i + 2.2, i + 4.1))]
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great nose", "great teeth", "great eyes", "great claws", "great frill", "great ears", "great nightcap", "great muzzle", "great wolf", "great paws", "great tail", "great slippers", "great red hood face", "great red hood hat", "great covers", "great pillows")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-250, 180, 1050).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-820, 300, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-300, 930, 450).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(120, -280, 1040).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Tuba", "membrane": "Goodevening", "cytoplasm": ("Vespers", "even"), "sky": "Itisagoodslide"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Flittermouse", "Space"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("Moth", "Charge"), ("Midge", "Space"))]
HIVES = []
