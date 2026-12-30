"""A dog with a branch in its mouth twice as wide as the gap between two trees, stuck there wagging in front of the core.

It has a very good idea, and the idea is to try it again.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "dogstick"
SEED = 3877
NAME = "It Went In All Right the Other Way"
DESCRIPTION = "There were sticks. There were hundreds of perfectly good sticks, there was a whole wood of them. And he went off, and there was a lot of noise, and he came back with that. It had still got leaves on. And he was so pleased, he had his head right up, he was prancing. And there are the two trees, where the path goes. And he went clonk. And he stood there, and he looked at me. And he backed up, and he thought about it, and you could see him thinking about it. And he had a run at it. And clonk. And I said, turn your head. I said, turn your head, you daft thing. And I showed him. I got a little stick and I showed him. And he watched me do it, he was very polite. And he backed right up, as far as the bend. Fly in between the trees, round the light, along the branch, and out past the tail. It would have been the best stick there has ever been."
ORIGIN = {
    "maker": "one wood, one path, two trees, and a very big idea",
    "today": "a flora drops a branch and that is the end of it",
    "needs": "a flora that has been chosen, out of the whole wood, and carried",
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
    for i, (s_, g_, r, top) in enumerate(((400, 440, 84, 780), (-400, 440, 78, 780), (640, -600, 64, 640), (-600, -620, 60, 650))):
        gy = land(s_, g_); lean = 0.05 * math.sin(3 * i + 1); pts = [P(s_ + lean * (y - gy), y, g_) for y in np.arange(gy + 20, top, 44)]; pts = [p for p in pts if ok(p) and np.linalg.norm(p) < 1088]; w.part = "great gateposts" if i < 2 else "trunks"
        if len(pts) > 3:                                        # where the path goes
            T.stem(w, pts, lambda t: r * (1.0 + 0.5 * max(0, 0.16 - t) / 0.16 - 0.2 * t), 11 if i < 2 else 8, 44, leaf_, thick=4)
        for k in range(30):
            a = k * W.GOLDEN + i; q = 50 + 190 * ((k * 0.7549) % 1); p = pts[-1] + P(math.cos(a) * q, 40 - 150 * ((k * 0.5698) % 1), math.sin(a) * q)
            if ok(p) and np.linalg.norm(p) < 1095 and p @ U > 420:
                w.part = "leaves"; w.plate(p, W.unit(U + 0.6 * T.round_about(U, k)), T.round_about(U, 2.1 * k), (48, 5, 72), leaf_)
    f = W.unit(P(0.10, 0, 1)); x = np.cross(U, f); y0 = -372; c = P(-10, y0, 400)      # he was so pleased
    ax = W.unit(f + 0.10 * U); fr = (x, W.unit(U - ax * (U @ ax)), ax)
    solid(c, fr, (112, 116, 200), 190, (43, 19, 44), subject, "great dog body")
    solid(c + ax * 130 + U * 14, fr, (120, 122, 94), 70, (48, 19, 48), second, "great dog chest", keep=lambda e: e[2] > 0.0)
    nk = [c + ax * 118 + U * 70, c + ax * 176 + U * 134, c + ax * 216 + U * 196]; w.part = "great dog neck"; T.stem(w, W.resample(nk, 30), lambda t: 78 - 14 * t, 10, 30, subject, thick=15)
    hc = c + ax * 250 + U * 236; tl = W.unit(U + 0.26 * x - 0.42 * f); hx = W.unit(np.cross(tl, f)); hf = W.unit(f + 0.42 * U)
    solid(hc, (hx, tl, hf), (112, 100, 104), 92, (50, 19, 50), subject, "great dog head"); mz = hc + hf * 122 - tl * 28
    solid(mz, (hx, tl, hf), (60, 46, 84), 48, (36, 17, 38), second, "great dog muzzle"); w.part = "great dog nose"; w.plate(mz + hf * 94 + tl * 22, hf, tl, (56, 28, 40), leaf_)
    for s in (-1, 1):
        w.part = "great dog eyes"; w.plate(hc + hf * 94 + hx * s * 48 + tl * 42, W.unit(hf + 0.35 * hx * s), tl, (32, 24, 40), leaf_); w.plate(hc + hf * 80 + hx * s * 50 + tl * 84, W.unit(hf + 0.5 * tl), hx, (18, 16, 44), second)
        er = [hc + hx * s * 94 + tl * 78, hc + hx * s * 158 + tl * (70 if s > 0 else 120), hc + hx * s * 188 + tl * (-40 if s > 0 else 176)]; w.part = "great dog ears"; r_ = W.resample(er, 42)
        for a, b in zip(r_, r_[1:]):
            w.plate((a + b) / 2, hf, W.unit(b - a), (80, 19, 40), second)
        for z, lift in ((120, 40 * (s > 0)), (-140, 0)):        # prancing
            hp = c + ax * z + x * s * 58 - U * 60; gy = land(hp @ S, hp @ G) + 24; k_ = hp - U * 70 + ax * (54 if lift else (10 if z > 0 else -34)); ft = P(k_ @ S, gy + (120 if lift else 6), k_ @ G) + ax * (34 if lift else 0)
            rod_([hp, k_, ft], 56, 50, subject, "great dog legs", 34); solid(ft + ax * 16, fr, (32, 22, 40), 18, (25, 13, 26), second, "great dog paws")
    tailb = c - ax * 180 + U * 56                               # and he wagged it
    for m, sw in enumerate((-0.9, 0.0, 0.9)):
        rod_([tailb, tailb + U * 80 - ax * 46 + x * sw * 40, tailb + U * 168 - ax * 40 + x * sw * 130], 30 if m == 1 else 18, 28 if m == 1 else 12, subject, "great dog tail" if m == 1 else "great wag", 32)
    mc = mz + hf * 40 - tl * 66; bx = W.unit(S + 0.10 * U)       # it had still got leaves on
    pth = [mc + bx * v + U * (26 * math.sin(v / 170) - v * v * 0.00006) + G * 16 * math.sin(v / 120 + 1) for v in np.arange(-640, 661, 34)]; pth = [p for p in pth if np.linalg.norm(p) < 1096]; w.part = "great stick"
    rod_(pth, 46, 42, second, "great stick", 40)
    for q, (v, dy, ln) in enumerate(((-500, 1, 170), (-330, -1, 120), (-210, 1, 100), (260, 1, 150), (380, -1, 130), (500, 1, 190), (560, -1, 120))):
        b0 = min(pth, key=lambda p: abs((p - mc) @ bx - v)); e = W.unit(U * dy * 0.8 + bx * (0.6 if v > 0 else -0.6) + 0.35 * G); r_ = [b0 + e * 34, b0 + e * ln * 0.6 + U * 8, b0 + e * ln]; rod_(r_, 21, 19, second, "great twigs", 28)
        for m in range(6):
            p = b0 + e * (ln * 0.55 + 17 * m) + T.round_about(e, 2.4 * m + q) * 36; w.part = "great twig leaves"
            if np.linalg.norm(p) < 1100:
                w.plate(p, T.round_about(e, 2.4 * m + q + 1.57), W.unit(p - b0), (32, 7, 54), leaf_)
    for s in (-1, 1):                                           # clonk
        k0 = P(400 * s, 0, 440) + U * (mc @ U) + G * 120
        for m in range(5):
            b = 2 * math.pi * m / 5 + 0.3; e = U * math.cos(b) + S * math.sin(b); w.part = "great clonk"; w.plate(k0 + e * 96 + G * 40, G, e, (17, 13, 56), subject)
    for i in range(60):
        g_ = -940 + 1900 * ((i * 0.7549) % 1); s_ = 150 * math.sin(2.1 * i) + 60 * math.sin(g_ / 260); p = P(s_, land(s_, g_) + 26, g_)
        if ok(p) and clear(p, 200):
            w.part = "path"; w.plate(p, U, T.round_about(U, i), (56, 9, 74), second)
    for i in range(26):                                         # hundreds of perfectly good sticks
        a, r = i * W.GOLDEN, 480 + 460 * ((i * 0.7549) % 1); s_, g_ = r * math.cos(a), r * math.sin(a); p = P(s_, land(s_, g_) + 40, g_); e = T.round_about(U, 3.3 * i)
        if abs(s_) > 230:
            rod_([p - e * 60, p + e * 60], 16, 14, second, "sticks", 40)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great dog nose", "great dog eyes", "great dog ears", "great dog muzzle", "great dog head", "great stick", "great dog chest", "great dog neck", "great dog body", "great dog paws", "great dog legs", "great dog tail", "great twigs", "great clonk")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-120, 150, 1085).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-740, 130, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(0, 930, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-240, -120, 1070).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Swamphouse", "cytoplasm": ("Bone", "even"), "sky": "Heisverygoodreally"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
