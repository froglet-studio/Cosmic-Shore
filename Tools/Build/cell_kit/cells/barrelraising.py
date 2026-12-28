"""A barrel being put up round the core. Each of the staves is a plank that is still a tree at the top end, so they are bending outward with all of their leaves on, and there is a gap at the front where the last five have not gone in.

There is a hoop on its way down, and a man with a hammer.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "barrelraising"
SEED = 4723
NAME = "It Only Leaks Until It Is Wet"
DESCRIPTION = "It is not nails. People always say, where do the nails go. There is nothing holding it up at all, except that every one of them is leaning on the one next door, and wants to go home. So you stand the first one up, and somebody has to hold it. That is what the boy is for. And you go round. And they are very green, you can see that they are. They are still in leaf. One of them has got a nest on. And then you light a small fire in the middle and walk round it with a hammer, all afternoon, going tock, tock, tock, and it sulks, and it creaks, and then all at once it is a barrel. It will leak. It leaks until it is wet, and after that you could post it to Australia. Fly in at the front where the gap is, round the light, up and out with the leaves, and round under the big hoop before it drops. Hold that one. Do not let go of that one."
ORIGIN = {
    "maker": "a man with a hammer, and a boy who has to hold it",
    "today": "a flora is in the leaves on the ninth one and has felt it start to bend",
    "needs": "a flora was warm in the shavings and has been asked to move",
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
    X = -S; nn = W.unit(U + 0.20 * G); a_ = W.unit(X - nn * (X @ nn)); b_ = np.cross(nn, a_); b_ = b_ if b_ @ G > 0 else -b_; at = lambda a: a_ * math.cos(a) + b_ * math.sin(a); NN = 24
    rr = lambda y: 505 + 46 * math.sin(math.pi * (y + 640) / 900) if y < 60 else 505 + 46 * math.sin(math.pi * 700 / 900) + 0.00078 * (y - 60) ** 2
    pl = lambda a, y, k=0.0: nn * y + at(a) * (rr(y) + k)
    for n in range(NN):
        a0 = math.tau * n / NN; fr = abs((a0 - math.pi / 2 + math.pi) % math.tau - math.pi)
        if fr < 0.60:                                           # the last five have not gone in
            continue
        top = 560 + 50 * math.sin(2.3 * n); hw = math.pi / NN * 0.93
        w.part = "great staves"; T.sheet(w, lambda v, y: pl(a0 + v * hw * (rr(min(y, 60)) / rr(y)) ** 0.75, y), np.linspace(-1, 1, 4), np.linspace(-640, top, 27), subject, thick=9)
        o = at(a0); tt = W.unit(pl(a0, top + 10) - pl(a0, top - 10)); s_ = np.cross(nn, o); b = pl(a0, top)     # still a tree at the top end
        for k in range(5):
            d = W.unit(tt + s_ * (k - 2) * 0.42 + 0.18 * o * math.sin(3 * k + n)); L = (150, 205, 235, 200, 150)[k] * (0.92 + 0.12 * math.sin(5 * n + k)); pts = [b + s_ * (k - 2) * 22 + d * L * v - nn * 26 * v * v for v in np.linspace(0, 1, 5)]
            rod_(pts, 20, 17, second, "great boughs", 36)
            for j in range(7):
                v = 0.30 + 0.70 * j / 6; p = b + s_ * (k - 2) * 22 + d * L * v - nn * 26 * v * v; e = 1 if j % 2 else -1; g = W.unit(d * 0.7 + e * s_ * 0.8 + 0.5 * o * math.sin(2 * j + n)); m = W.unit(np.cross(g, np.cross(nn - 0.6 * o, g)))
                for h in range(2):
                    w.part = "great leaves"; w.plate(p + g * (26 + 38 * h), m, g, ((46, 32)[h], 11, 38), leaf_)
    for y, wd in ((-590, 64), (-440, 50), (-270, 50)):          # hoops that are on
        rod_([pl(a, y, 36) for a in np.linspace(0, math.tau, 99)], wd, 18, second, "great hoops", 44)
    tl = W.unit(nn + 0.24 * a_ - 0.10 * b_); g1 = W.unit(np.cross(tl, b_)); g2 = np.cross(tl, g1)                    # and one on its way down
    rod_([nn * 40 + (g1 * math.cos(a) + g2 * math.sin(a)) * 640 for a in np.linspace(0, math.tau, 101)], 62, 20, second, "great loose hoop", 44)
    w.part = "great head"                                       # the bottom of it
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, y = i * 52, j * 52
            if math.hypot(x, y) < 470 and math.hypot(math.hypot(x, y), 616) > 440:
                w.plate(nn * -628 + a_ * x + b_ * y, nn, b_, (48, 9, 50), subject)
    for i in range(90):                                         # shavings
        v = i * W.GOLDEN; r = 40 + 400 * math.sqrt((i * 0.7549) % 1); p = nn * (-590 + 30 * ((i * 0.5698) % 1)) + at(v) * r
        if np.linalg.norm(p) > 440:
            d = W.unit(at(v * 3) + 0.5 * nn * math.sin(i)); w.part = "great shavings"; w.plate(p, W.unit(np.cross(d, at(v * 3 + 1.2))), d, (26, 11, 60), leaf_)
    for k in range(9):                                          # long curls coming out of the gap
        q0 = math.pi / 2 + (k - 4) * 0.13; c = pl(q0, -620, 60 + 24 * (k % 3)); x = at(q0); R = 46 + 9 * (k % 4); rod_([c + x * (16 * v) + nn * (R * (1 - math.cos(v))) * (1 - 0.07 * v) + np.cross(nn, x) * R * math.sin(v) * (1 - 0.07 * v) for v in np.linspace(0, 8.5, 26)], 34, 12, leaf_, "great curls", 26)
    Q = 1.35; q = math.pi / 2 - 0.98; b = at(q) * 800 + nn * -300   # a man with a hammer
    person(b, U, W.unit(-at(q) - 0.7 * at(q + math.pi / 2)) , Q, (((-80, 118, 50), (-60, 90, 130)), ((84, 170, 20), (70, 262, 60))), (((-26, -88, 4), (-34, -165, 0)), ((26, -88, 20), (36, -165, 10))), second, True, leaf_, second, subject, "great man")
    ff = W.unit(-at(q) - 0.7 * at(q + math.pi / 2)); rs = W.unit(np.cross(U, ff)); hh = b + (U * 262 + ff * 74) * Q; hh = hh + rs * 70 * Q
    rod_([hh - U * 40, hh + U * 130], 24, 22, subject, "great hammer", 34); rod_([hh + U * 140 - ff * 66, hh + U * 140 + ff * 66], 62, 58, second, "great hammer head", 33)
    Q2 = 1.05; q2 = math.pi / 2 + 0.66; b2 = at(q2) * 790 + nn * -380; f2 = W.unit(-at(q2) + 0.9 * at(q2 - math.pi / 2)); person(b2, U, f2, Q2, (((-60, 140, 80), (-40, 190, 120)), ((60, 110, 80), (40, 130, 120))), (((-26, -88, 4), (-34, -165, 0)), ((26, -88, 10), (36, -165, 6))), leaf_, True, second, leaf_, second, "small boy")
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great man", "small boy", "great loose hoop")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 260, 1060).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-800, 120, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 1060, 300).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -460, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Husk", "membrane": "Blowintothisend", "cytoplasm": ("Joinery", "even"), "sky": "Justbehindtheears"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Longhorn", "Space"), ("Beaver", "Mass"), ("Wasp", "Charge"), ("Mouse", "Space"), ("Moth", "Time"))]
HIVES = []
