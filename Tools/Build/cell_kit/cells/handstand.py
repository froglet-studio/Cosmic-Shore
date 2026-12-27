"""A big tree doing a handstand. Its boughs are flat on the ground and its leaves are hanging down over its face and its roots are waving about in the air at the top in trousers and boots. It has got the core in its tummy.

Everything has come out of its pockets.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "handstand"
SEED = 4789
NAME = "It Is Quite Different From Down Here"
DESCRIPTION = "He has stood the other way up for three hundred and six years. And he thought, well. It was a Tuesday. There was nobody about. And you put your hands down, like that, and you do not think about it, and you kick. And there he was. There is a lot of sky down there, he had not realised. The worms are on the ceiling. There is a lady with a dog going along by her feet. He can feel the air between his toes, and he has never had that, not once, he did not know that he had been missing it. All of his acorns have come out. There was some string, and there was a penknife that he had said he had not got. He is going to stay like it until somebody makes him stop. Fly up between his arms, and past his face, it is the right way up if you roll over, then in at his tummy and round the light, and out by the boots. Do not tickle him."
ORIGIN = {
    "maker": "an old tree on a Tuesday, with nobody looking",
    "today": "a flora was in one of the pockets and has come down with a bump",
    "needs": "a flora is on the sole of a boot, where the sun has never been",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z
    ys = np.array([-560, -470, -330, -160, 0, 160, 330, 470, 580], float); rs_ = np.array([190, 330, 470, 545, 560, 540, 460, 330, 220], float); R = lambda y: float(np.interp(y, ys, rs_))
    TR = lambda a, y, k=0.0: (X * math.cos(a) + G * math.sin(a)) * (R(y) + 13 * math.cos(11 * a + y / 130) + k) + U * y      # it has got the core in its tummy
    NA = 72; aa = np.linspace(0, math.tau, NA + 1); yy = np.linspace(-545, 565, 32)
    def hole(i, j):
        a = (aa[i] + aa[min(NA, i + 1)]) / 2; y = (yy[j] + yy[min(31, j + 1)]) / 2; o = G * math.sin(a) + X * math.cos(a)
        return any(((R(y) * (o @ (X if abs(c @ G) > 0.5 else G))) / wd) ** 2 + ((y - y0) / hh) ** 2 < 1 and o @ c > 0.2 for c, y0, wd, hh in ((G, 10, 400, 400), (-G, 30, 330, 330), (X, 60, 190, 250), (-X, -40, 180, 240)))
    w.part = "great trunk"; T.sheet(w, lambda a, y: TR(a, y), aa, yy, second, lambda i, j: yy[j] > 330 or hole(i, j), thick=8); w.part = "great trousers"; T.sheet(w, lambda a, y: TR(a, y, 14), aa, np.linspace(362, 570, 8), subject, lambda i, j: i % 24 == 6 and j < 2, thick=11)   # and trousers
    for c, s_, y0, wd, hh in ((G, X, 10, 410, 410), (-G, X, 30, 340, 340), (X, G, 60, 200, 260), (-X, G, -40, 190, 250)):      # bark, curled round the edges of the holes
        pts = []
        for v in np.linspace(0, math.tau, 61):
            y = y0 + hh * math.sin(v); x = wd * math.cos(v); r = R(y) + 20; pts.append(U * y + s_ * x + c * math.sqrt(max(100.0, r * r - x * x)))
        rod_(pts, 40, 34, second, "great bark", 40)
    fo = W.unit(G + 0.10 * X); fx = W.unit(np.cross(U, fo)); HC = at(0, -650, 40)       # its face, and that is the other way up
    solid(HC, (fx, U, fo), (185, 165, 165), 92, (52, 11, 54), lambda e: second, "great face")
    F = lambda x, y, z=0: HC + fx * x - U * y + fo * (z + math.sqrt(max(1.0, 1 - (x / 185) ** 2 - (y / 165) ** 2)) * 165 + 14)
    for e in (-1, 1):
        for i in range(-1, 2):
            for j in range(-1, 2):
                if abs(i) + abs(j) < 2:
                    w.part = "great eyes"; w.plate(F(e * 66 + 24 * i, 34 + 24 * j, 6), fo, U, (23, 13, 23), leaf_)
        w.part = "great pupils"; w.plate(F(e * 60, 46, 24), fo, U, (24, 13, 26), second); rod_([F(e * (30 + 76 * v), 96 + 18 * math.sin(math.pi * v), 8) for v in np.linspace(0, 1, 5)], 22, 18, subject, "great brows", 24)
        w.part = "great cheeks"; w.plate(F(e * 116, -22, 2), W.unit(fo + 0.7 * e * fx), U, (46, 13, 42), subject)
    w.part = "great nose"; w.plate(F(0, 4, 24), fo, U, (40, 46, 56), subject)
    rod_([F(x, -58 - 26 * math.cos(x / 62), 10) for x in np.linspace(-88, 88, 10)], 24, 18, subject, "great smile", 26)
    for i in range(150):                                        # its leaves are hanging down
        a = i * W.GOLDEN; v = (i * 0.7549) % 1; o = X * math.cos(a) + G * math.sin(a); front = max(0.0, o @ fo); r = 120 + 230 * math.sqrt(v)
        if front > 0.55 and r > 150:
            continue
        b = at(0, -765) + o * r + U * 60 * (r / 350); d = W.unit(-U + 0.55 * o + 0.35 * np.cross(o, U) * math.sin(2.2 * i)); L = 150 + 90 * math.sin(1.3 * i) ** 2
        for h in range(4):
            p = b + d * L * (0.12 + 0.26 * h) - U * 6 * h * h
            if np.linalg.norm(p) < 1140:
                w.part = "great hair"; w.plate(p, W.unit(np.cross(d, np.cross(o, d))), d, ((40, 56, 46, 26)[h], 13, L * 0.13), leaf_)
    for e in (-1, 1):                                           # its boughs are flat on the ground
        arm = [at(e * 400, -330, 60), at(e * 540, -450, 110), at(e * 610, -640, 130), at(e * 600, -800, 130), at(e * 590, -880, 150)]; w.part = "great arms"; T.stem(w, W.resample(arm, 28), lambda s: 84 - 40 * s, 12, 28, second, thick=9)
        for k in range(5):
            d = W.unit(G * math.cos(0.5 * (k - 2)) + X * math.sin(0.5 * (k - 2))); rod_([arm[-1] - U * 12 + d * v - U * 0.0006 * v * v for v in (30, 80, 130, 180)], 34, 26, second, "great fingers", 36)
        g0 = [at(e * 150, 575, 10), at(e * 230, 700, 40 * e), at(e * (330 if e > 0 else 250), 810, 110 * e), at(e * (400 if e > 0 else 380), 930, 60 * e)]      # its roots are waving about, with boots on
        w.part = "great legs"; T.stem(w, W.resample(g0, 28), lambda s: 100 - 36 * s, 13, 28, subject, thick=11)
        t = W.unit(g0[-1] - g0[-2])
        for k in range(4):                                      # and socks
            c = g0[-2] * (0.75 - 0.22 * k) + g0[-1] * (0.25 + 0.22 * k); g = W.unit(np.cross(t, G)); h = np.cross(t, g); rod_([c + (g * math.cos(a) + h * math.sin(a)) * (92 - 5 * k) for a in np.linspace(0, math.tau, 19)], 25, 20, leaf_ if k % 2 else second, "great socks", 28)
        b = g0[-1] + t * 40; toe = W.unit(X * e * 0.8 + G * 0.8 - t * 0.1); toe = W.unit(toe - t * (toe @ t)); sd = np.cross(t, toe)
        solid(b + toe * 46, (sd, t, toe), (74, 62, 132), 62, (36, 14, 40), lambda q: subject, "great boots"); w.part = "great soles"
        for j in range(6):
            w.plate(b + toe * (-66 + 44 * j) + t * 74, t, sd, (40, 15, 112 - 6 * abs(j - 3) ** 2), leaf_)
    for i in range(34):                                         # everything has come out of its pockets
        a = i * W.GOLDEN; o = X * math.cos(a) + G * math.sin(a); r = 610 + 200 * ((i * 0.7549) % 1); y = 260 - 1080 * ((i * 0.5698) % 1); p = o * r + U * y
        if not 470 < np.linalg.norm(p) < 1090 or min(np.linalg.norm(p - z) for z in (at(560, -600, 120), at(-560, -600, 120))) < 170:
            continue
        ax = W.unit(o * math.sin(2 * i) + U * math.cos(3 * i) + 0.3 * X); g = W.unit(np.cross(ax, U + 0.2 * G)); fr = (g, np.cross(ax, g), ax)
        solid(p + ax * 12, fr, (25, 25, 38), 12, (22, 11, 25), lambda e: subject, "acorns", lambda e: e[2] > -0.3); solid(p - ax * 10, fr, (33, 33, 24), 12, (24, 13, 22), lambda e: leaf_, "acorn cups", lambda e: e[2] < 0.1)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great eyes", "great pupils", "great smile", "great brows", "great nose", "great boots", "great soles")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, -200, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -560, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Tumblers", "membrane": "Mangrove", "cytoplasm": ("Oakfall", "even"), "sky": "Trench"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Time"), ("Swift", "Space"), ("Sloth", "Mass"), ("Ladybird", "Charge"), ("Moth", "Space"), ("Lemur", "Time"))]
HIVES = []
