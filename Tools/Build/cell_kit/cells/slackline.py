"""A strap pulled tight between two trees, and somebody standing on one leg in the middle of it over the core with both arms going round.

It was going very well until you looked.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "slackline"
SEED = 3947
NAME = "Nobody Say Anything"
DESCRIPTION = "It is only a strap. It is as wide as your hand, and it goes from that tree to that tree. And he can do it. He has done it. He did the whole way on Tuesday and there was nobody there. And his friend has brought six people to watch. So he has got up on it, and he has got one foot in front of the other foot, and he is looking at the far tree, because that is what you do, you look at the far tree, and you breathe. And he is breathing. And it has started to go, from side to side, only a bit, and then it is a bit more, and it is not him that is doing it, it is the strap. And his arms are going round. And one of his legs has gone out to the side on its own. And nobody says anything. And a very small boy at the front says, is he meant to be doing that? Fly in along the strap, round the light, under the leg that is up, and out past the dog. He got nine steps. They all saw nine."
ORIGIN = {
    "maker": "two good trees, a ratchet, and nobody saying anything",
    "today": "a flora stands still",
    "needs": "a flora that stands still, because somebody has got to",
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
    line_ = lambda t: P(720 - 1440 * t, 60 - 250 * math.sin(math.pi * t) ** 1.0 + 10 * math.sin(9 * t), 40 + 640 * math.sin(math.pi * t))
    for i, s in enumerate((1, -1)):
        T_ = P(720 * s, 0, 10); gy = land(T_ @ S, T_ @ G); pts = [T_ + U * y + S * s * 60 * math.sin((y + 560) / 420) for y in np.arange(gy + 24, 700, 44)]; pts = [p for p in pts if ok(p) and np.linalg.norm(p) < 1075]; w.part = "great trunks"
        T.stem(w, pts, lambda t: 122 - 44 * t + 60 * max(0, 0.16 - t) * 6, 14, 44, leaf_, thick=3)
        for m in range(6):
            b = math.tau * m / 6 + 0.3 * s; e = P(math.cos(b), 0, math.sin(b)); q = T_ + U * gy; rod_([q + U * 110 + e * 96, q + U * 46 + e * 190, q + U * 28 + e * 280], 50, 34, leaf_, "great roots", 42)
        for m in range(5):
            b = math.tau * m / 5 + s; a = T_ + U * (420 + 56 * m); e = P(math.cos(b), 0.55, math.sin(b)); q = a + e * 300
            r_ = [p for p in W.resample([a + e * 70, a + e * 180 + U * 20, q + U * 60], 34) if ok(p) and np.linalg.norm(p) < 1080]
            if len(r_) > 2:
                w.part = "boughs"; T.stem(w, r_, lambda t: 34 - 16 * t, 7, 34, leaf_, thick=7)
        for k in range(110):
            a = k * W.GOLDEN; h = (k + 0.5) / 110; q = math.sqrt(1 - h * h); p = T_ * 0.94 + U * 560 + P(q * math.cos(a) * 340, h * 330 - 40, q * math.sin(a) * 340)
            if ok(p) and np.linalg.norm(p) < 1098:
                w.part = "leaves"; w.plate(p, W.unit(P(q * math.cos(a), h, q * math.sin(a))), T.round_about(U, 2.2 * k), (78, 14, 98), second)
        c = T_ + U * 40 + S * s * 10
        for y in (-24, 24):
            for m in range(16):
                b = math.tau * m / 16; e = P(math.cos(b), 0, math.sin(b)); w.part = "great straps"; w.plate(line_(0 if s > 0 else 1) + S * s * 20 + U * y + e * 158, e, np.cross(U, e), (30, 16, 56), second)
    run = W.resample([line_(t) for t in np.linspace(0.02, 0.98, 60)], 44); w.part = "great line"
    for a, b in zip(run, run[1:]):
        m = (a + b) / 2; d = W.unit(b - a)
        if ok(m):
            w.plate(m, W.unit(U - d * (U @ d) + 0.25 * np.cross(d, U) * math.sin(m @ S / 160)), d, (62, 15, np.linalg.norm(b - a) * 0.94), second)
    c = line_(0.5); f = W.unit(G + 0.22 * S); up = W.unit(U + 0.24 * S); Q = 1.62; x = np.cross(up, W.unit(f - up * (f @ up)))   # his arms are going round
    hip = c + U * (34 + 176 * Q) + S * 16
    at = person(hip, up, f, Q, (((-138, 172, 10), (-190, 262, 24)), ((142, 112, 8), (226, 60, 30))), (((-34, -86, 14), (-12, -176, 0)), ((122, -26, 18), (206, 18, 30))), leaf_, True, subject, subject, leaf_, "great man")
    for s, el, hd in ((-1, (-138, 172, 10), (-190, 262, 24)), (1, (142, 112, 8), (226, 60, 30))):       # the way it goes when it goes round
        for m in range(2):
            q = [at((s * (150 + 44 * m) + 66 * math.cos(b) * s, 150 + 96 * math.sin(b), 50 + 10 * m)) for b in np.linspace(-0.9 + 0.3 * m, 1.1, 6)]; rod_(q, 14, 14, second, "great whirl", 36)
    for i in range(5):                                          # and somebody has brought a mattress
        for j in range(4):
            for y in (0, 46):
                p = P(c @ S, 0, c @ G) + S * 58 * (i - 2) + G * 58 * (j - 1.5); p = p + U * (land(p @ S, p @ G) + 44 + y); w.part = "great mattress"; w.plate(p, U, G, (52, 36, 52), subject if y else second)
    crowd = ((-560, 640, 0.86, 2, 0), (-420, 800, 0.62, 1, 1), (-250, 860, 0.48, 0, 0), (330, 850, 0.80, 1, 0), (490, 730, 0.92, 2, 1), (620, 590, 0.84, 0, 0))
    for i, (s_, g_, q, j, hk) in enumerate(crowd):              # nobody says anything
        b = P(s_, land(s_, g_) + 24 + 176 * q, g_); f = W.unit(c - b); f = W.unit(P(f @ S, 0.45, f @ G)); f0 = W.unit(P(f @ S, 0, f @ G))
        arms = ((((-80, 96, 40), (-30, 176, 62)), ((80, 96, 40), (30, 176, 62))), (((-96, 60, 20), (-60, 10, 50)), ((96, 60, 20), (60, 10, 50))), (((-80, 70, 50), (20, 76, 76)), ((80, 90, 50), (-20, 96, 84))))[j]
        person(b, U, f0, q, arms, (((-32, -86, 4), (-34, -160, 0)), ((32, -86, 4), (34, -160, 0))), leaf_, i % 2 == 0, second if i % 2 else subject, subject, second, "crowd", hk)
    q = P(120, land(120, 900) + 90, 900); f = W.unit(P(-0.35, 0, -0.9)); x = np.cross(U, f); k = 1.2      # and the dog
    solid(q, (x, U, f), (34 * k, 36 * k, 66 * k), 40, (28 * k, 15, 29 * k), subject, "great dog"); solid(q + U * 56 * k + f * 62 * k, (x, U, f), (30 * k, 30 * k, 38 * k), 26, (24 * k, 14, 25 * k), subject, "great dog")
    for s in (-1, 1):
        rod_([q + U * 70 * k + f * 54 * k + x * s * 28 * k, q + U * 100 * k + f * 46 * k + x * s * 40 * k], 20 * k, 14, second, "great dog", 26); [rod_([q + x * s * 22 * k + f * z * k - U * 24 * k, q + x * s * 22 * k + f * z * k - U * 70 * k], 18 * k, 17 * k, subject, "great dog", 26) for z in (-40, 40)]
    rod_([q - f * 64 * k + U * 16 * k, q - f * 100 * k + U * 60 * k + x * 26, q - f * 96 * k + U * 100 * k + x * 50], 15 * k, 14 * k, subject, "great dog", 26)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great man face", "great man hat", "great man hands", "great man boots", "great man arms", "great man legs", "great man body", "great line", "great straps", "crowd face", "crowd hat", "crowd arms", "crowd legs", "great dog", "great whirl", "crowd hands", "great mattress")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 60, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-640, 300, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(380, 900, 480).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-160, -300, 1040).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Ballelephant", "membrane": "Funfair", "cytoplasm": ("Samara", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Siskin", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
