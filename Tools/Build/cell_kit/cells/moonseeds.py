"""Five hundred tree seeds that went round the Moon in a pocket, and came home, and were planted, and nobody wrote down where. The core is the Moon. The little ship goes round it with the seeds coming out behind, and all along the same line they turn into trees.

One of them is behind a dentist.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "moonseeds"
SEED = 5237
NAME = "Nobody Wrote Down Where They Put Them"
DESCRIPTION = "He had been a smokejumper, before. So when they said that everybody could take a small bag of their own things, and all the others took flags and golf balls, he asked the forest people, and they gave him five hundred seeds. Fir, and pine, and sycamore, and sweet gum, and redwood. And they went all the way round, thirty-four times, in a metal tube in a pocket, and he waved at them. And then when they got home it had to go in a big jar to have the space taken off, and the jar burst, and there were seeds everywhere, and they thought, well, that is that. But they put them in some pots. And nearly all of them came up. So they gave them away! There was one for a school, one for a mayor, one for an emperor. And nobody wrote it down. They are huge now, they are just trees. There is one behind a dentist. There is one that a man has been mowing round for forty years, and nobody has said. Fly in with the little ship and follow it round. It is seeds, and then it is grass, and then it is up to your knee, and then you had better pull up."
ORIGIN = {
    "maker": "a pocket that has been to the Moon and back",
    "today": "a flora has been further than anybody else on this road",
    "needs": "a flora behind the dentist keeps meaning to mention it",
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
    X = -S; A = W.unit(U * 0.86 + G * 0.40 + X * 0.30); e1 = W.unit(X - A * (X @ A)); e2 = np.cross(A, e1); TURNS = 2.55
    def road(t):                                                # once round the Moon and three quarters round again
        a = math.tau * TURNS * t + 1.0; f = 1.12 - 2.24 * t; R = 590 + 40 * t; return A * R * math.sin(f) * 1.12 + (e1 * math.cos(a) + e2 * math.sin(a)) * R * max(0.36, math.cos(f))
    def frame(t):
        p = road(t); f = W.unit(road(t + 0.002) - road(t - 0.002)); n = W.unit(p - f * (p @ f)); return p, n, f, np.cross(n, f)
    for i in range(176):
        t = 0.17 + 0.83 * i / 175; p, n, f, sd = frame(t); wd = 0.5 + 0.5 * min(1, (t - 0.17) / 0.3)
        for j in range(5):
            w.part = "great ground"; w.plate(p + sd * (j - 2) * 43 * wd - n * 10, W.unit(n + 0.06 * math.sin(i * 3 + j) * f), f, (40 * wd, 12, 41), leaf_)
    for i in range(46):                                         # five hundred seeds
        t = 0.035 + 0.15 * i / 45; p, n, f, sd = frame(t); v = i * W.GOLDEN; q = 8 + 40 * i / 45
        w.part = "small seeds"; w.plate(p + sd * q * math.cos(v) + n * (30 + q * math.sin(v)), W.unit(n + sd * math.cos(v)), f, (19, 9, 27), leaf_)
    def tiers(p, n, x, H, R, k, dom, m0):                       # a fir, or a redwood
        z = np.cross(n, x)
        for m in range(m0):
            v0 = (m + 0.5) / m0; q = R * (1.04 - 0.90 * v0); c = p + n * H * (0.20 + 0.78 * v0); kk = max(4, min(8, int(math.tau * q / 52)))
            for a in range(kk):
                v = math.tau * (a + 0.5 * (m % 2)) / kk + k; o = x * math.cos(v) + z * math.sin(v); w.part = "great firs"; w.plate(c + o * q * 0.60, W.unit(n * 0.7 + o * 0.7), W.unit(o * 0.76 - n * 0.64), (math.tau * q / kk * 0.66, 10, q * 0.80), dom)
        w.plate(p + n * H * 1.0, x, n, (15, 15, H * 0.10), dom)
    N = 43; w.part = 'great trunks'
    for i in range(N):
        t = 0.215 + 0.775 * (i / (N - 1)) ** 0.92; g = (t - 0.2) / 0.8; p, n, f, sd = frame(t); H = 40 + 500 * g ** 0.9; H = min(H, 1085 - np.linalg.norm(p)); R = 26 + 104 * g ** 0.8; b = p + sd * (62 if i % 2 else -62); n2 = W.unit(b); round_ = i % 4 == 1 or i % 11 == 6
        T.stem(w, [b, b + n2 * H * 0.5, b + n2 * H * 0.9], lambda v: max(13, (9 + 28 * g) * (1 - 0.6 * v)), 6, 42, second, thick=13) if g > 0.16 else None
        if g <= 0.16:
            w.part = "small sprouts"
            for e in (-1, 1):
                w.plate(b + n2 * H * 0.6 + f * e * 15, W.unit(n2 - f * e * 0.8), W.unit(f * e + n2 * 0.8), (19, 9, 38), leaf_)
            w.plate(b + n2 * H * 0.3, f, n2, (10, 10, H * 0.5), leaf_)
        elif round_:                                            # a sycamore has never been any trouble
            for m, (a, h, q) in enumerate(((0, 0.90, 0.86), (0, 0.62, 0.70), (2.1, 0.62, 0.70), (4.2, 0.62, 0.70))):
                o = (f * math.cos(a) + sd * math.sin(a)) * (R * 0.72 if m else 0); solid(b + n2 * H * h + o, (f, n2, sd), (R * q, R * q * 0.8, R * q), 12 + int(36 * q * g), (24 + 26 * g, 11, 24 + 26 * g), second, "great sycamores")
        else:
            tiers(b, n2, f, H, R * 1.06, i, subject, 3 + int(7 * g))
        if g > 0.3 and i % 5 == 1:                                   # and a small sign, with nothing on it
            c = b - sd * (90 if i % 2 else -90) + f * 30; w.part = "small signs"; w.plate(c + n * 18, f, n, (9, 9, 34), subject); w.plate(c + n * 50, W.unit(f * 0.8 + n * 0.5), sd, (32, 9, 46), subject)
    p, n, f, sd = frame(0.012); f = -f; c = p + n * 60           # the little ship
    for i in range(6):
        r = (13, 34, 54, 62, 62, 62)[i]; h = (118, 84, 46, 2, -40, -82)[i]
        for m in range(8 if i else 3):
            v = math.tau * (m + 0.5 * (i % 2)) / (8 if i else 3); d = n * math.cos(v) + sd * math.sin(v); tl = 0.62 if 0 < i < 3 else 0.0; w.part = "small ship"; w.plate(c + f * h + d * r, W.unit(d + f * tl), W.unit(f - d * tl), (math.tau * r / (8 if i else 3) * 0.80, 11, 38), subject)
    for i in range(3):
        r = (24, 36, 48)[i]
        for m in range(6):
            v = math.tau * m / 6; d = n * math.cos(v) + sd * math.sin(v); w.part = "small ship"; w.plate(c - f * (122 + 26 * i) + d * r, d, f, (r * 0.86, 10, 24), leaf_)
    p, n, f, sd = frame(0.90); g = p - sd * 108 + n * 8           # a man has been mowing round it for forty years
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small ship", "small seeds", "small signs", "small sprouts")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(20, 520, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 360, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 1040, 360).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(120, -560, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Moonlander", "membrane": "Moonfisher", "cytoplasm": ("Overhead", "even"), "sky": "Goingover"}
FLORA = [
    {"species": "Conifer", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Clubmoss", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Space"), ("Owl", "Space"), ("Firefly", "Charge"), ("Squirrel", "Time"), ("Swift", "Space"), ("Hedgehog", "Mass"))]
HIVES = []
