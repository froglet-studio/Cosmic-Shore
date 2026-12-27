"""A magnifying glass as big as a bandstand, and behind it an eye, with the core for the middle of the eye and pine trees for the lashes. It is looking at a very small wood.

One of them is waving.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "lenswood"
SEED = 4639
NAME = "One of Them Is Waving"
DESCRIPTION = "He was looking for a sixpence. He had got the glass out, and he had got down on his knees, and there was a bit of moss. And it was not moss. It had got edges. It had got a path in it. He has moved the glass in and he has moved it out, and he has breathed on it, and wiped it on his tie. There are about forty trees. There is a house, it has got washing. And there is a person on the doorstep, about as big as a comma, looking straight up at him, at the eye, at all of it, with the lashes going up and down like a wood in the wind. And they are not running about. They are not a bit surprised. It comes most Sundays. Fly in under the lashes, round the light, up over the lid, and along the rim, and down the handle past the thumb, and land in the small wood. Then look up. Then you had better wave as well."
ORIGIN = {
    "maker": "a man who came down here for a sixpence",
    "today": "a flora lives in the small one and keeps the curtains drawn",
    "needs": "a flora is on an eyelash and is having the ride of its life",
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
    X = -S; f = W.unit(G - 0.16 * U + 0.10 * X); a_ = W.unit(np.cross(U, f)); a_ = a_ if a_ @ X > 0 else -a_; b_ = np.cross(f, a_); b_ = b_ if b_ @ U > 0 else -b_; ar = lambda q: a_ * math.cos(q) + b_ * math.sin(q); RR = 850
    lidr = lambda q: 1.0 / math.sqrt((math.cos(q) / 690) ** 2 + (math.sin(q) / (535 if math.sin(q) > 0 else 505)) ** 2)
    sk = lambda q, v: ar(q) * (lidr(q) + (RR - 52 - lidr(q)) * v) + f * (70 - 40 * v + 46 * math.sin(math.pi * v) + (12 * math.cos(9 * v) if math.sin(q) > 0.1 else 0))
    qs = np.linspace(0, math.tau, 105); w.part = "great lids"; T.sheet(w, sk, qs, np.linspace(0.05, 0.97, 8), subject, thick=12)
    rod_([ar(q) * (lidr(q) - 8) + f * 84 for q in np.linspace(0, math.tau, 105)], 30, 26, second, "great lid edge", 36)
    for k in range(72):                                         # the core for the middle of the eye
        q = math.tau * k / 72
        for j, r in enumerate((438, 482)):
            if r + 22 < lidr(q) - 14:
                w.part = "great iris"; w.plate(ar(q + 0.03 * j) * r + f * (30 - 12 * j), f, ar(q + 0.03 * j), (22 + 2 * j, 14, 38), leaf_ if (k + j) % 3 else second)
    for d, r, wd in ((-40, RR + 6, 40), (0, RR + 26, 40), (40, RR + 6, 40)):
        rod_([ar(q) * r + f * (30 + d) for q in np.linspace(0, math.tau, 118)], wd, 30, second, "great rim", 45)
    for k in range(25):                                         # pine trees for the lashes
        up_ = k < 16; q = (0.24 + (math.pi - 0.48) * k / 15) if up_ else (math.pi + 0.45 + (math.pi - 0.9) * (k - 16) / 8); L = (330 if up_ else 190) * (0.82 + 0.18 * math.sin(math.pi * (k if up_ else 2 * (k - 16)) / 15)); p = ar(q) * (lidr(q) + 14) + f * 112
        d0 = W.unit(0.42 * ar(q) + 0.95 * f + 0.28 * a_ * math.cos(q)); bend = ar(q) * (0.55 if up_ else 0.35); cn = lambda s: p + d0 * L * s + bend * L * s * s * 0.6
        w.part = "lash trunks"; T.stem(w, W.resample([cn(s) for s in np.linspace(0, 0.4, 5)], 22), lambda s: 14, 5, 22, second, thick=11)
        for y, z in ((0.24, 0.20), (0.48, 0.15), (0.72, 0.10)):
            ax = W.unit(cn(y + 0.06) - cn(y)); g = W.unit(np.cross(ax, a_ + 0.1 * b_)); y2 = np.cross(ax, g)
            w.part = "lash pines"; T.sheet(w, lambda b, v: cn(y + 0.30 - 0.32 * v) + (g * math.cos(b) + y2 * math.sin(b)) * L * z * (0.12 + 0.9 * v) * (1 + 0.09 * v * math.cos(7 * b)), np.linspace(0, math.tau, 12), np.linspace(0, 1, 4), leaf_, thick=9)
    hq = -0.72; hd = ar(hq); hb = lambda s: hd * (RR + 50 + 250 * s) + f * (30 + 40 * s)       # down the handle
    w.part = "great handle"; T.stem(w, W.resample([hb(s) for s in np.linspace(0, 1, 6)], 24), lambda s: 46 + 16 * math.sin(math.pi * s) , 12, 24, second, thick=14)
    hs = W.unit(np.cross(f, hd))
    for k in range(3):                                          # past the thumb
        c = hb(0.34 + 0.24 * k); rod_([c + (hs * math.cos(v) + f * math.sin(v)) * 96 for v in np.linspace(-0.5, math.pi + 0.7, 11)], 54, 42, subject, "great fingers", 34)
    isl = W.unit(-0.90 * U + 0.72 * G - 0.34 * X) * 905; up = W.unit(0.75 * U + 0.62 * G + 0.1 * X); g0 = W.unit(np.cross(up, X)); g1 = np.cross(up, g0); IS = lambda v, r: isl + (g0 * math.cos(v) + g1 * math.sin(v)) * r + up * (40 - 60 * (r / 230) ** 2)      # a very small wood
    w.part = "small ground"; T.sheet(w, lambda v, r: IS(v, r), np.linspace(0, math.tau, 31), np.linspace(20, 232, 8), second, thick=12)
    for i in range(70):
        v = i * W.GOLDEN; r = 40 + 180 * math.sqrt((i * 0.7549) % 1); p = IS(v, r)
        if r < 60 or (abs(math.cos((v - 3.4) / 2)) > 0.90 and r < 125) or (abs(math.cos((v - 0.4) / 2)) > 0.92 and r < 120) or np.linalg.norm(p) > 1120:
            continue
        HH = 62 + 26 * math.sin(2.1 * i); w.part = "small pines"
        for y, z in ((0.35, 0.50), (0.85, 0.30)):
            w.plate(p + up * HH * y, W.unit(g0 * math.cos(i) + g1 * math.sin(i)), up, (HH * z, HH * z, HH * 0.48), leaf_)
    hut(IS(0.4, 66), up, g0, 46)
    q0 = IS(3.4, 62); Q = 0.80; person(q0 + up * (4 + 172 * Q), up, W.unit(-isl + up * 200), Q, (((-70, 96, 10), (-96, 190, 10)), ((60, 50, 10), (66, -20, 20))), (((-26, -88, 4), (-30, -165, 0)), ((26, -88, 4), (32, -165, 6))), second, True, subject, leaf_, second, "small man")
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1120, d, W.BED)
    first(w, "great iris", "small man")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-860, -60, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -560, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Stargazers", "membrane": "Headoffice", "cytoplasm": ("Longstare", "even"), "sky": "Bears"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Panorpa", "Time"), ("Jerboa", "Space"), ("PeacockSpider", "Mass"),
    ("Midge", "Charge"), ("VelvetWorm", "Space"), ("Mantispa", "Time"))]
HIVES = []
