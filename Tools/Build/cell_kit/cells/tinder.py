"""Two cupped hands holding a nest of dry grass with the core in it for an ember, smoke going up, and a mouth at the side blowing very gently.

It has just caught.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "tinder"
SEED = 3889
NAME = "Not Like a Birthday Cake"
DESCRIPTION = "We had been rubbing it for an hour. It has to be the right wood, he said, and it has to be the right string, and it has to be you that does it. And my arm had gone. And there was brown dust, and then there was black dust, and then there was a bit of smoke and I thought that is just me. And he said, stop. He said, look. And there was a tiny little orange thing in the dust, no bigger than a lentil. And he tipped it in the grass, and he folded the grass over it like a letter, and he gave it to me. To hold. In my hands. And he said, now blow on it. And I went to, and he said, no, not like a birthday cake. He said, like you are telling it something. And I did. And it got brighter. And I did it again and it got brighter, and it made a noise. Fly in over the thumbs, round the light, out through the straw, and up with the smoke. What did you tell it? I am not saying."
ORIGIN = {
    "maker": "one stick, another stick, a bootlace, an hour, and a grandfather who would not help",
    "today": "a flora is afraid of one thing",
    "needs": "a flora that is holding it very carefully, and blowing",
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
    for i in range(430):                                        # like a letter
        d = np.asarray(W.fibonacci(620)[i]); d = W.unit(np.array([d[0], d[1], d[2]])); y = -1 + 1.42 * i / 430; b = i * W.GOLDEN; h = math.sqrt(max(0, 1 - y * y)); d = P(h * math.cos(b), y, h * math.sin(b)); r = 520 + 78 * ((i * 0.7549) % 1) + 46 * max(0, y)
        t_ = W.unit(T.round_about(d, 2.7 * i) + 0.7 * np.cross(U, d)); t_ = W.unit(t_ - d * (t_ @ d)); L = 130 + 90 * ((i * 0.5698) % 1); w.part = "straw"
        run = [W.unit(d * r + t_ * v * L) * (r + 26 * abs(v) ** 2) for v in (-1, -0.33, 0.33, 1)]
        if all(ok(p) for p in run):
            w.rod(run, 15, 9, L * 0.6, leaf_ if i % 3 else second)
    for i in range(70):                                         # and the ends that stick out
        b = i * W.GOLDEN; y = 0.36 + 0.10 * math.sin(3 * i); h = math.sqrt(1 - y * y); d = P(h * math.cos(b), y, h * math.sin(b)); e = W.unit(d + 0.8 * U + 0.8 * T.round_about(d, i)); L = 110 + 100 * ((i * 0.7549) % 1)
        run = [d * 580 + e * L * v for v in (0, 0.33, 0.66, 1)]
        if clear(run[-1], 200):
            w.part = "straw ends"; w.rod(run, 13, 9, L * 0.32, leaf_)
    for s in (-1, 1):                                           # to hold, in my hands
        X = S * s; heel = P(170 * s, -640, 300)
        for m in range(4):
            g_ = 250 - 170 * m; r = 700 - 10 * abs(m - 1.2) ** 2; top = (0.30, 0.44, 0.40, 0.22)[m]; angs = np.linspace(-1.36, top, 14)
            pts = [P(s * r * math.cos(a), r * math.sin(a), g_ + 60 * math.cos(a) - 30 * max(0, a)) for a in angs]; pts = [p * min(1, 1085 / np.linalg.norm(p)) for p in pts]; run = W.resample(pts, 38); nn = len(run)
            cr = {int(nn * 0.50), int(nn * 0.74)}; w.part = "great fingers"
            T.stem(w, run, lambda t: 74 - 20 * t, 10, 38, lambda k, i: second if k in cr else subject, thick=13)
            e = W.unit(run[-1] - run[-2]); w.part = "great fingertips"; solid(run[-1] + e * 6, (np.cross(e, G), G, e), (50, 50, 38), 24, (32, 13, 32), subject, "great fingertips", keep=lambda q: q[2] > 0.1)
            o = W.unit(P(X @ S * 1.0, 0, 0) - e * ((X) @ e)); w.part = "great nails"; w.plate(run[-1] + o * 62 - e * 8, o, e, (48, 14, 58), second)
        pts = W.resample([P(330 * s, -560, 500), P(500 * s, -330, 590), P(520 * s, -90, 600), P(430 * s, 80, 610)], 36); w.part = "great thumbs"
        T.stem(w, pts, lambda t: 78 - 22 * t, 10, 36, lambda k, i: second if k == 9 else subject, thick=13); e = W.unit(pts[-1] - pts[-2]); solid(pts[-1], (np.cross(e, G), G, e), (52, 48, 40), 24, (32, 13, 32), subject, "great thumbs", keep=lambda q: q[2] > 0.1); o = W.unit(G - e * (G @ e)); w.part = "great nails"; w.plate(pts[-1] + o * 60 - e * 6, o, e, (52, 14, 60), second)
    for q in range(4):                                          # and it made a noise
        a0 = math.tau * q / 4 + 0.6
        def f(u, v):
            y = 470 + 560 * u; tw = a0 + 2.6 * u + 0.5 * math.sin(5 * u + q); r = 90 + 210 * u * (1 - 0.35 * u) + 30 * math.sin(8 * u + q); wd = 40 + 90 * u; c = P(r * math.cos(tw) - 60 * u, y, r * math.sin(tw) - 170 * u); return c + P(-math.sin(tw), 0, math.cos(tw)) * wd * (v - 0.5) * 2 + U * 18 * math.sin(9 * v + 6 * u)
        w.part = "great smoke"; T.sheet(w, f, np.linspace(0, 1, 15), np.linspace(0, 1, 5), second if q % 2 else leaf_, thick=9, skip=lambda i, j: np.linalg.norm(f((i + 0.5) / 14, (j + 0.5) / 4)) > 1090)
    c = P(-860, 210, 420); f = W.unit(-c + U * 120); x = W.unit(np.cross(U, f)); u = np.cross(f, x); w.part = "great lips"      # like you are telling it something
    for m in range(16):
        b = math.tau * m / 16; e = x * math.cos(b) + u * math.sin(b) * 0.86
        for r, h, dm in ((46, 22, subject), (82, 0, subject), (122, -34, second), (164, -58, second)):
            w.plate(c + e * r + f * h, W.unit(f + e * (0.2 if r < 60 else 0.6)), W.unit(np.cross(f, e)), (34, 16, math.tau * r / 16 * 0.92), dm)
    for m in range(9):
        b = m * W.GOLDEN; e = (x * math.cos(b) + u * math.sin(b)) * (16 + 9 * m); a_ = c + f * (70 + 22 * (m % 3)) + e * 0.6; rod_([a_, a_ + f * 110 + e * 0.8], 12, 11, leaf_, "great breath", 40)
    nz = c + u * 230 - f * 40; solid(nz, (x, u, f), (58, 74, 84), 46, (32, 15, 32), second, "great nose", keep=lambda q: q[2] > -0.5)
    for i in range(26):                                         # brown dust, and then black dust
        b = i * W.GOLDEN; p = P(math.cos(b) * (60 + 9 * i), 480 + 20 * i, math.sin(b) * (60 + 9 * i))
        if ok(p) and np.linalg.norm(p) < 1080:
            w.part = "sparks"; w.plate(p, G, W.unit(U + 0.6 * T.round_about(U, i)), (15, 15, 26), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "sparks", "great nails", "great lips", "great nose", "great fingertips", "great thumbs", "great fingers", "great breath", "great smoke")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(130, 230, 1075).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 420, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 880, 470).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(280, -180, 1040).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Campfires", "membrane": "Firestation", "cytoplasm": ("Highfive", "streams"), "sky": "Bambootime"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Moth", "Time"), ("Midge", "Charge"), ("Moth", "Space"), ("Beetle", "Mass"), ("Wisp", "Time"))]
HIVES = []
