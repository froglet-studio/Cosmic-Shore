"""Two hands cupped round the core with the thumbs side by side in front and one blade of grass held tight between them, and the noise coming out at the back.

It takes about an hour to learn and you cannot stop.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "grasswhistle"
SEED = 3779
NAME = "No, Tighter Than That"
DESCRIPTION = "You want a flat one. Not that one, that is too thin. You put it along there, between your thumbs, and you hold it at the top and you hold it at the bottom so it is tight. No, tighter than that. And you leave a gap. And you put your mouth up against it and you blow. And you got air. That is all right, everybody gets air. Do it again. And that was spit. And you went on, and it was nothing, and it was nothing, and I had gone back to my book. And then there was the most terrible noise. It was like a goose finding out about something. And every dog in the valley stood up. And your face. And you looked at the grass, and you looked at me, and you had done that. A thing had been lying there being grass, and you had done that. And it has been three days now. Fly in between the fingers, round the light, up past the thumbs, and out with the noise. No. No more. All right. One more."
ORIGIN = {
    "maker": "a flat blade of grass, two thumbs, and an uncle who should have known better",
    "today": "a flora makes no noise at all",
    "needs": "a flora that was asked in the right way, and had been waiting to shout",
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
    def digit(pts, r, tag, nail=None, dm=second):
        run = [p for p in W.resample([np.asarray(p, float) for p in pts], 32) if ok(p)]; L = len(run)
        if L < 4:
            return run
        cr = {int(L * 0.36), int(L * 0.68)}; w.part = tag
        T.stem(w, run, lambda t: r * (1 - 0.24 * t) * (1 + 0.07 * math.cos(6.3 * t * 1.5)), 13, 32, lambda k, i: subject if k in cr else dm, thick=11)
        d = W.unit(run[-1] - run[-2]); u, v = W.tangent_pair(d); e = run[-1]
        for k, (s, f) in enumerate(((0.62, 18), (0.28, 30))):
            m = 9 if k == 0 else 4
            for i in range(m):
                h = u * math.cos(math.tau * i / m) + v * math.sin(math.tau * i / m); w.plate(e + h * r * 0.76 * s + d * f, W.unit(d + h * 0.8 * s), h, (r * 0.42, 14, r * 0.40), dm)
        if nail is not None:
            w.part = tag + " nails"; n_ = W.unit(nail - d * (nail @ d))
            for i in range(3):
                for s in (-1, 1):
                    x = np.cross(d, n_); w.plate(run[-2] + d * (30 * i - 26) + n_ * (r * 0.80 + 13) + x * s * r * 0.24, W.unit(n_ + 0.3 * x * s), d, (r * 0.44, 12, 28), subject)
        return run
    for z in (-1, 1):                                           # and leave a gap
        for q in range(4):                                      # fingers, going round the back of the other hand's
            la = 0.72 - 0.46 * q; R_ = 585 + (52 if z > 0 else 0) + 10 * math.sin(2 * q); pts = []
            for t in np.linspace(0, 1, 40):
                a = math.pi / 2 - z * (0.86 + (1.98 - 0.12 * abs(q - 1)) * t); b = la + 0.10 * math.sin(3 * t) - 0.16 * t
                pts.append(P(math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)) * R_)
            digit(pts, 86 - 7 * (q == 3), "great fingers", nail=W.unit(pts[-1]))
        w.part = "great palms"                                  # the heels of them, together at the bottom
        us, vs = np.linspace(0, 1, 11), np.linspace(-1.08, 0.86, 17)
        def f(u, v, z=z):
            a = math.pi / 2 - z * (0.30 + 0.66 * u + 0.12 * math.cos(2 * v)); return P(math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)) * (640 + 34 * math.sin(math.pi * u))
        T.sheet(w, f, us, vs, second, thick=16, skip=lambda i, j: not ok(f(mid(us, i), mid(vs, j))) or (mid(us, i) < 0.42 and mid(vs, j) > -0.42))
        th = [P(z * 370, -430, 560), P(z * 300, -270, 690), P(z * 232, -60, 765), P(z * 214, 140, 760), P(z * 196, 330, 700)]
        digit([np.array([np.interp(t, np.linspace(0, 1, 5), [p[k] for p in th]) for k in range(3)]) for t in np.linspace(0, 1, 40)], 82, "great thumbs", nail=G)
        w.part = "great sleeves"
        for k in range(5):
            y = -640 - 44 * k; r = 150 + 9 * k; c = P(z * (330 + 26 * k), y, 270 + 14 * k)
            for i in range(20):
                b = math.tau * i / 20; h = S * math.cos(b) + G * math.sin(b); p = c + h * r
                if ok(p) and np.linalg.norm(p) < 1090:
                    w.plate(p, h, U, (math.tau * r / 20 * 0.86, 17, 40), leaf_ if (k + i) % 4 else subject)
    w.part = "great grass"                                      # a flat one
    run = W.resample([P(9 * math.sin(4 * t), -520 + 1240 * t, 846 - 420 * (t - 0.42) ** 2 - 330 * max(0, t - 0.75) ** 1.2) for t in np.linspace(0, 1, 60)], 36)
    for i, (a, b) in enumerate(zip(run, run[1:])):
        p = (a + b) / 2; t = i / len(run)
        if ok(p):
            wd = 62 * math.sin(math.pi * min(0.97, 0.16 + 0.80 * t)) ** 0.7
            for s in (-1, 1):
                w.plate(p + G * s * wd * 0.0 + S * s * wd * 0.27, W.unit(G + 0.35 * S * s), W.unit(b - a), (wd * 0.5, 13, 34), leaf_)
    for q in range(7):                                          # like a goose finding out about something
        R_ = 640 + 62 * q; w.part = "great noise"; m = 34 + 3 * q
        for i in range(m):
            b = math.tau * i / m; j = 34 * (1 if i % 2 else -1) * (0.5 + 0.12 * q); r = 150 + 62 * q + j; p = P(math.cos(b) * r, 120 + math.sin(b) * r, -R_ + 0.20 * r)
            if ok(p) and np.linalg.norm(p) > 690:
                w.plate(p, G, W.unit(P(-math.sin(b), math.cos(b), 0) + (1 if i % 2 else -1) * 0.9 * P(math.cos(b), math.sin(b), 0)), (17, 17, 58), subject)
    w.part = "meadow"                                           # that is too thin
    for i in range(420):
        a, r = i * W.GOLDEN, 380 + 640 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); H = 110 + 190 * ((i * 0.5698) % 1); b = P(s, land(s, g_) + 24, g_); h = W.unit(U + 0.35 * T.round_about(U, 1.7 * i))
        if ok(b + h * H) and clear(b + h * H, 270):
            for m in range(2):
                w.plate(b + h * H * (0.25 + 0.5 * m) + T.round_about(U, 1.7 * i) * 10 * m, W.unit(np.cross(h, T.round_about(U, i))), W.unit(h + 0.12 * m * T.round_about(U, 1.7 * i)), (18 - 5 * m, 8, H * 0.48), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great grass", "great fingers nails", "great thumbs nails", "great thumbs", "great fingers", "great noise")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(130, 190, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 300, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -340, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Heisgoodatthis", "membrane": "Owls", "cytoplasm": ("Lawn", "swell"), "sky": "Longgrass"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Grasshopper", "Mass"), ("Bee", "Time"), ("Ladybird", "Charge"), ("Butterfly", "Space"), ("Wisp", "Charge"), ("Siskin", "Time"))]
HIVES = []
