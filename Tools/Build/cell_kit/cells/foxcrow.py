"""A crow up on a branch with the core in its beak for a cheese, and a fox sitting underneath looking up and saying something very nice.

The crow has been told not to talk with its mouth full.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "foxcrow"
SEED = 4003
NAME = "What a Lovely Singing Voice"
DESCRIPTION = "It is a good cheese. It came off a windowsill. And the crow has got it, all of it, and it is just going to sit up here where it is quiet. And there is a fox. And the fox says, good morning. And the crow does not say anything, because of the cheese. And the fox says, I was only passing, and I said to myself, who is that? With the shoulders? And the crow moves along a bit. And he says, and the feet. You do not often see feet like that. And he says, it does seem a shame about the voice. And there is a long pause. And the crow is thinking, what about the voice? And the fox says, nothing, nothing, it is only what people say. And you can see the crow's face, it has gone all sort of tight. And all round here everybody has stopped to look, there is a rabbit with its hands over its eyes. Do not do it. Do not do it. Fly in under the beak, round the light, along the branch behind the feet, and down past the fox. He has brought crackers."
ORIGIN = {
    "maker": "one stolen cheese, one crow, and a very polite fox",
    "today": "a flora gives a bird a branch",
    "needs": "a flora that gives a bird a branch, and has a very good view of what happens next",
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
    T_ = P(700, 0, -260); gy = land(T_ @ S, T_ @ G); w.part = "great trunk"; pts = [T_ + U * y + S * 40 * math.sin((y + 560) / 380) for y in np.arange(gy + 24, 760, 44)]; T.stem(w, [p for p in pts if ok(p) and np.linalg.norm(p) < 1075], lambda t: 150 - 60 * t + 70 * max(0, 0.16 - t) * 6, 15, 44, leaf_, thick=4)
    for m in range(6):
        b = math.tau * m / 6; e = P(math.cos(b), 0, math.sin(b)); q = T_ + U * gy; rod_([q + U * 120 + e * 110, q + U * 46 + e * 220, q + U * 28 + e * 310], 56, 36, leaf_, "great roots", 42)
    br = lambda t: P(660 - 1330 * t, 330 + 70 * math.sin(math.pi * t) + 40 * t, -250 - 330 * math.sin(math.pi * min(1, t * 1.05)) * 0.9 + 60 * t); w.part = "great branch"
    T.stem(w, [p for p in W.resample([br(t) for t in np.linspace(0.02, 1, 40)], 42) if ok(p) and np.linalg.norm(p) < 1085], lambda t: 66 - 40 * t, 10, 42, leaf_, thick=6)
    for i, (t, L) in enumerate(((0.35, 260), (0.62, 230), (0.78, 260), (0.90, 220), (0.99, 200))):
        a = br(t); e = W.unit(P(-0.5, 0.8 if i % 2 == 0 else -0.2, -0.45 + 0.3 * (i % 3))); rod_([a + e * 40, a + e * L], 22, 20, leaf_, "twigs", 40)
        for k in range(14):
            b = k * W.GOLDEN; p = a + e * L + T.round_about(e, b) * (40 + 90 * ((k * 0.7549) % 1)) + e * 60 * ((k * 0.5698) % 1)
            if ok(p) and np.linalg.norm(p) < 1098:
                w.part = "leaves"; w.plate(p, W.unit(T.round_about(e, b) + e), T.round_about(e, b + 1), (50, 12, 70), leaf_)
    # with the shoulders
    bc = P(150, 640, -330); f = W.unit(P(-0.28, -0.42, 0.86)); xx = W.unit(np.cross(U, f)); u = np.cross(f, xx); u = u if u @ U > 0 else -u; solid(bc, (xx, u, f), (175, 170, 250), 150, (52, 26, 58), second, "great crow")
    hd = P(110, 640, 60); hf = W.unit(P(-0.10, -0.80, 0.42)); hx = W.unit(np.cross(hf, U)); hx = hx if hx @ S > 0 else -hx; hu = W.unit(np.cross(hx, hf)); hu = hu if hu @ G > 0 else -hu
    solid(hd, (hx, hu, hf), (132, 128, 140), 90, (46, 24, 48), second, "great crow head")
    for s in (-1, 1):
        c = hd + hx * s * 126 + hu * 30 + hf * 30; n = W.unit(hx * s + 0.5 * G)
        for m in range(8):
            b = math.tau * m / 8; a1 = W.unit(np.cross(n, U)); a2 = np.cross(n, a1); w.part = "great crow eyes"; w.plate(c + n * 14 + (a1 * math.cos(b) + a2 * math.sin(b)) * 30, n, W.unit(-a1 * math.sin(b) + a2 * math.cos(b)), (15, 18, 21), subject)
        w.plate(c + n * 20 , n, U, (30, 18, 30), leaf_)
        for m in range(7):                                      # its own shoulders
            v = m / 6; a = bc + xx * s * 168 + u * (90 - 130 * v) - f * (20 + 40 * v); q = [a, a - f * 180 - u * 40 + xx * s * 20, a - f * (330 - 60 * v) - u * 70]; q = [p for p in W.resample(q, 60) if np.linalg.norm(p) < 1085]; rod_(q, 44, 18, second, "great wings", 60) if len(q) > 1 else None
        ft = br(0.40 + 0.09 * (s + 1)); rod_([bc - u * 160 + xx * s * 70, ft + U * 110, ft + U * 74 + G * 30], 28, 26, subject, "great crow legs", 40); [rod_([ft + U * 74 + G * 30, ft + U * 66 + G * 84 + S * 34 * m, ft + U * 14 + G * 90 + S * 40 * m], 20, 20, subject, "great crow legs", 34) for m in (-1, 0, 1)]
    for s in (1, -1):                                           # all of it: both halves of the beak go round the core
        pts = [hd + hf * 100 + G * 40 * s, P(80, 480, 200 if s > 0 else -110), P(40, 300, 420 if s > 0 else -380), P(0, 60, 490 if s > 0 else -470), P(-20, -90, 470 if s > 0 else -470)]; r_ = W.resample(pts, 44); w.part = "great beak"; n_ = len(r_) - 1
        for i in range(n_):
            v = (i + 0.5) / n_; m_ = (r_[i] + r_[i + 1]) / 2; d = W.unit(r_[i + 1] - r_[i]); o = W.unit(m_ - d * (m_ @ d)); sd = np.cross(o, d); ww = 210 * (1 - v ** 1.7) + 26
            for j in range(4):
                a = (j - 1.5) / 1.5; p = m_ + sd * ww * 0.40 * a - o * 26 * a * a
                if np.linalg.norm(p) > 440:
                    w.plate(p, W.unit(o + 0.25 * a * sd), d, (ww * 0.24, 24, 41), subject)
    for m in range(5):
        a = bc - f * 238 + xx * (m - 2) * 34; rod_([a, a - f * 150 + u * 20, a - f * 230 + xx * (m - 2) * 16], 34, 16, second, "great tail", 60)
    # and there is a fox
    fb = P(-520, land(-520, 560) + 170, 560); f = W.unit(P(0.62, 0, -0.55)); xx = np.cross(U, f); lean = W.unit(U + 0.42 * f); k = 1.5; solid(fb, (xx, lean, np.cross(xx, lean)), (84 * k, 118 * k, 84 * k), 92, (44, 24, 46), subject, "great fox")
    hh = W.unit(0.72 * f + 0.70 * U); hd = fb + lean * 170 * k + f * 10; hu = W.unit(U - hh * (U @ hh)); solid(hd, (xx, hu, hh), (72 * k, 62 * k, 66 * k), 58, (38, 22, 39), subject, "great fox")
    for i in range(5):
        v = i / 4; rr = (46 - 30 * v) * k; q = hd + hh * (66 + 74 * v) * k; w.part = "great muzzle"
        for m in range(6):
            b = math.tau * m / 6; o = xx * math.cos(b) + hu * math.sin(b); w.plate(q + o * rr * 0.8, W.unit(o + 0.3 * hh), hh, (rr * 0.86, 15, 25 * k), second if m in (4, 5) else subject)
    w.part = "great muzzle"; w.plate(hd + hh * 152 * k, hh, xx, (32, 26, 34), leaf_)
    for s in (-1, 1):
        w.part = "great fox eyes"; w.plate(hd + hh * 60 * k + xx * s * 36 * k + hu * 34 * k, W.unit(hh + 0.6 * hu + 0.4 * s * xx), xx, (17, 18, 40), leaf_)
        for m in range(3):
            w.part = "great fox ears"; w.plate(hd + hu * (66 + 30 * m) * k + xx * s * (46 + 5 * m) * k - hh * 14 * k, hh, hu, ((46 - 15 * m) * k, 20, 28 * k), subject if m < 2 else leaf_)
        rod_([fb + f * 66 * k + xx * s * 40 * k + U * 30, fb + f * 92 * k + xx * s * 40 * k - U * 60 * k, fb + f * 96 * k + xx * s * 40 * k - U * 104 * k], 36, 34, subject, "great fox legs", 42); w.part = "great fox legs"; w.plate(fb + f * 114 * k + xx * s * 40 * k - U * 106 * k, U, f, (40, 24, 58), leaf_)
    sg = 1 if np.linalg.norm(fb + xx * 300) < np.linalg.norm(fb - xx * 300) else -1; tl = [fb - f * 60 + xx * sg * 110 - U * 70, fb + xx * sg * 200 - U * 76, fb + xx * sg * 240 + f * 130 - U * 70, fb + xx * sg * 170 + f * 270 - U * 40]; r_ = [p for p in W.resample(tl, 40) if ok(p) and np.linalg.norm(p) < 1085 and p @ U > land(p @ S, p @ G) + 20]; w.part = "great brush"; T.stem(w, r_, lambda t: 24 + 42 * math.sin(math.pi * min(1, 0.12 + 0.82 * t)), 8, 40, lambda a, i: leaf_ if i > len(r_) - 4 else subject, thick=16)
    for i, (s_, g_, k) in enumerate(((330, 800, 1.5), (560, 640, 1.3))):       # everybody has stopped to look
        c = P(s_, land(s_, g_) + 78 * k, g_); f = W.unit(P(-s_, 0, -g_)); xx = np.cross(U, f); solid(c, (xx, U, f), (50 * k, 62 * k, 52 * k), 46, (30, 20, 32), second, "great rabbits"); h = c + U * 92 * k + f * 10; solid(h, (xx, U, f), (40 * k, 42 * k, 42 * k), 34, (27, 18, 28), second, "great rabbits")
        for s in (-1, 1):
            rod_([h + U * 42 * k + xx * s * 18 * k, h + U * 100 * k + xx * s * 24 * k, h + U * 150 * k + xx * s * 34 * k], 30, 18, second, "great rabbits", 34); rod_([c + U * 40 * k + xx * s * 52 * k, c + U * 66 * k + xx * s * 50 * k + f * 56 * k, h + xx * s * 18 * k + f * 62 * k + U * 8], 22, 22, second, "great rabbits", 32)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great crow eyes", "great crow legs", "great fox eyes", "great muzzle", "great fox ears", "great fox legs", "great brush", "great fox", "great beak", "great crow head", "great rabbits")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-660, 360, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-110, 60, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 860, 480).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -250, 1020).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Oneofthegirls", "membrane": "Onetallgentleman", "cytoplasm": ("Crumbs", "even"), "sky": "Hadathought"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
