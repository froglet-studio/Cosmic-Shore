"""A wicker basket of mushrooms round the core, with a big hoop of a handle, penny buns and chanterelles heaped along the rim, and one very pretty red one with white spots.

Not that one.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "mushroombasket"
SEED = 3797
NAME = "She Is Not for Eating"
DESCRIPTION = "That one is a penny bun and you can have that. And those are chanterelles, smell it, it smells of apricots. And that one is all right but it is boring. And that one is all right if you cook it, and that one is all right if you cook it and you have not had a glass of wine, and that one goes blue when you touch it and it is only showing off. And you turn them over. You always turn them over, you look underneath, and you look at the bottom of the leg. And you never, ever, guess. And I had got a lovely one. It was red, and it was all over white spots, it was like out of a book, it looked like somebody lived in it. And I put it right on the top. And he did not shout. He picked it out, and he looked at it with me for a bit, and he said, no, she is not for eating. She is for being looked at. And he put it back where I got it and he patted the moss down. Fly in under the handle, round the light, out through the weave, and round the red one. Then go and wash your hands."
ORIGIN = {
    "maker": "a wet October, a knife with a curved blade, and a grandfather who has not been wrong yet",
    "today": "a flora comes up overnight and has gone by Sunday",
    "needs": "a flora that was picked, turned over, smelled, and talked about all the way home",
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
    R_ = 640; lo, hi = -1.02, 0.10; front = lambda a: abs((a - math.pi / 2 - 0.15 + math.pi) % math.tau - math.pi)
    at = lambda a, b, k=0.0: P(math.cos(a) * math.cos(b) * (R_ + 110 * max(0, b + 0.6) + k), math.sin(b) * (R_ * 0.98 + k), math.sin(a) * math.cos(b) * (R_ + 110 * max(0, b + 0.6) + k))
    n = 34; rows = 19
    for i in range(n):                                          # stakes
        a = math.tau * i / n; run = W.resample([at(a, b) for b in np.linspace(lo, hi, 30)], 36); w.part = "great stakes"
        for x, y in zip(run, run[1:]):
            if ok((x + y) / 2):
                w.plate((x + y) / 2, W.unit(x), W.unit(y - x), (22, 11, 34), leaf_)
    for j in range(rows):                                       # and in and out, and in and out
        b = lo + (hi - lo) * (j + 0.5) / rows
        if j % 6 == 5:
            continue
        for i in range(n * 2):
            a = math.tau * (i + 0.5) / (n * 2); k = 21 * (1 if ((i // 2 + (i % 2)) + j) % 2 else -1); p = at(a, b, k)
            if ok(p):
                w.part = "great weave"; w.plate(p, W.unit(p), W.unit(P(-math.sin(a), 0, math.cos(a)) + 0.10 * W.unit(p) * (1 if i % 2 else -1)), (30, 9, math.tau * np.linalg.norm(p - U * (p @ U)) / (n * 2) * 0.93), leaf_ if (j // 3) % 2 else second)
    for s in (0.0, math.pi):                                    # a plaited rim
        run = [at(a, hi + 0.045 + 0.026 * math.sin(26 * a + s), 26 * math.cos(26 * a + s)) for a in np.linspace(0, math.tau, 260)]; w.part = "great rim"
        for x, y in zip(run[::2], run[2::2]):
            if ok((x + y) / 2):
                w.plate((x + y) / 2, W.unit(x), W.unit(y - x), (28, 24, np.linalg.norm(y - x) * 0.92), second if s else leaf_)
    for s in (0.0, 2.1, 4.2):                                   # and the handle
        run = []
        for t in np.linspace(-0.06, 1.06, 90):
            b = math.pi * t; c = S * math.cos(b) * 742 + U * (70 + math.sin(b) * 850) + G * -20; e = W.unit(S * math.cos(b) + U * math.sin(b)); run.append(c + e * 24 * math.cos(9 * b + s) + G * 24 * math.sin(9 * b + s))
        w.part = "great handle"; run = W.resample(run, 36)
        for x, y in zip(run, run[1:]):
            if ok((x + y) / 2) and np.linalg.norm(y) < 1092:
                w.plate((x + y) / 2, W.unit(x), W.unit(y - x), (29, 17, 34), leaf_ if s else second)
    def shroom(p0, d, H, r, cap, kind, tag, k=0):
        """A leg, a cap, and you always look underneath."""
        d = W.unit(d); u, v = W.tangent_pair(d); run = [p0 + d * H * t for t in np.linspace(0, 1, max(4, int(H / 26)))]
        w.part = tag + " legs"; rl = r * (0.40 if kind == "bun" else 0.20); T.stem(w, run, lambda t: rl * (1.25 - 0.45 * t), 9, 26, second, thick=14)
        c = p0 + d * H
        if kind == "chant":                                     # it smells of apricots
            for j in range(4):
                t = j / 3; q = r * (0.34 + 0.66 * t ** 1.4); m = max(7, int(math.tau * q / 34))
                for i in range(m):
                    b = math.tau * (i + 0.5 * (j % 2)) / m; h = u * math.cos(b) + v * math.sin(b); w.part = tag + " caps"
                    p = c + d * (r * (0.55 * t - 0.25) + 10 * math.sin(4 * b) * t) + h * q
                    if ok(p):
                        w.plate(p, W.unit(h * 0.75 - d * 0.65), np.cross(d, h), (r * 0.36, 13, math.tau * q / m * 0.88), cap)
            return c
        for j in range(5):
            th = 0.16 + 0.31 * j; q = r * math.sin(th); m = max(5, int(math.tau * q / 36))
            for i in range(m):
                b = math.tau * (i + 0.5 * (j % 2)) / m; h = u * math.cos(b) + v * math.sin(b); n_ = W.unit(d * math.cos(th) + h * math.sin(th)); p = c + d * r * 0.72 * math.cos(th) - d * r * 0.10 + h * q
                w.part = tag + " caps"
                if ok(p):
                    w.plate(p, n_, np.cross(d, h), (r * 0.29, 15, math.tau * q / m * 0.88), cap)
                    if kind == "red" and (i * 3 + j * 5) % 7 < 2:
                        w.part = tag + " spots"; w.plate(p + n_ * 19, n_, T.round_about(n_, i), (r * 0.17, 13, r * 0.17), second)
        m = 15
        for i in range(m):
            b = math.tau * i / m; h = u * math.cos(b) + v * math.sin(b); p = c - d * r * 0.10 + h * r * 0.66; w.part = tag + " gills"
            if ok(p):
                w.plate(p, np.cross(d, h), h, (22, 7, r * 0.52), second)
        return c
    rim = lambda a, k=0.0, y=0.0: P(math.cos(a) * (668 + k), 96 + y, math.sin(a) * (668 + k))
    for q in range(17):
        a = math.pi / 2 + 0.55 + (math.tau - 0.95) * (q + 0.5) / 17; o = P(math.cos(a), 0, math.sin(a)); d = W.unit(U + o * (0.35 + 0.3 * math.sin(2.1 * q)) + np.cross(U, o) * 0.5 * math.sin(3.3 * q)); kd = "chant" if q % 3 == 1 else "bun"
        p0 = rim(a, -10 + 24 * math.sin(1.7 * q), 30 * math.sin(2.9 * q))
        if abs(math.sin(a)) < 0.22:
            continue
        shroom(p0, d, 78 + 34 * math.sin(1.3 * q) ** 2, 92 + 24 * math.sin(2.3 * q), subject, kd, "great " + ("chanterelles" if kd == "chant" else "buns"), q)
    shroom(P(-330, 78, 640), W.unit(P(-0.12, 1, 0.34)), 190, 162, subject, "red", "great red one")          # like out of a book
    for i in range(22):                                         # there are always more
        a, r = i * W.GOLDEN, 480 + 480 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); b = P(s, land(s, g_) + 24, g_)
        if ok(b) and clear(b + U * 110, 270):
            shroom(b, U + 0.25 * T.round_about(U, i), 62 + 40 * ((i * 0.5698) % 1), 52 + 22 * ((i * 0.31) % 1), subject, "bun" if i % 3 else "chant", "wild")
    w.part = "great knife"; c = P(520, land(520, 640) + 80, 640); d = W.unit(P(0.75, 0.2, 0.55)); x = np.cross(d, U); w.rod([c + d * t for t in np.linspace(-150, 0, 6)], 34, 28, 30, leaf_)
    for m in range(8):
        a = 0.17 * m; p = c + d * (22 + 150 * math.sin(a) / 1.1 ) + U * 120 * (1 - math.cos(a)); w.plate(p, x, W.unit(d * math.cos(a) + U * math.sin(a)), (40 - 3.4 * m, 11, 25), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great red one spots", "great red one caps", "great red one gills", "great red one legs", "great buns caps", "great chanterelles caps", "great knife", "great rim")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(80, 240, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-740, 340, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -340, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pizzatoss", "membrane": "Elevenofthem", "cytoplasm": ("Spice", "clumps"), "sky": "Slowlyatfirst"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.5},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Space"), ("Siskin", "Time"), ("Wisp", "Time"), ("Ladybird", "Charge"), ("Midge", "Charge"))]
HIVES = []
