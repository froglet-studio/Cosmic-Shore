"""An old pine in a garden with a tall pole stood up in the middle of it, and ropes coming down from the top of the pole to the end of every branch, like a tent with no cloth on. It is so that the snow will not break it. The core is inside the ropes.

They do it on the first of November.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "snowropes"
SEED = 5347
NAME = "They Have Tied It Up for the Snow"
DESCRIPTION = "The snow is very wet here. It comes in off the sea and it is as heavy as somebody sitting on you. And there is a pine that is a hundred and ninety, that a man grew from a cone, and it has got its arms out a long way. So on the first of November five men come, in blue, with split toes in their shoes. And they stand up a pole, right through the middle of it. And one of them goes up to the top with all of the ropes over his shoulder, and he lets them go. One after another. And they come down all the way round, eight hundred of them, and the others catch them, and there is a knot, and every branch gets one. And then you stand back. And it is not a tree with ropes on. It is a mountain, it is just the lines of a mountain, and the tree is standing in it. It might not even snow. Some years it does not. They do it anyway, and people come just to look at the ropes. Fly in between two of them, any two, go round under the pole, and come up along a line to the very top. It hums."
ORIGIN = {
    "maker": "a man at the top of a pole with eight hundred ropes",
    "today": "a flora has never actually been snowed on and is a little disappointed",
    "needs": "a flora has got a rope of its very own",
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
    def crown(lumps, n, plate, dom, tag):                       # leaves on the outside only
        for i, (c, r) in enumerate(lumps):
            near = [q for k, q in enumerate(lumps) if k != i and np.linalg.norm(q[0] - c) < q[1] + r]
            for e in W.fibonacci(int(n * (r / 150) ** 2) + 6):
                e = np.asarray(e); p = c + e * r
                if ok(p) and all(np.linalg.norm(p - a) > b * 0.93 for a, b in near):
                    w.part = tag; w.plate(p, W.unit(e + 0.22 * np.array([math.sin(p[0]), math.sin(p[1]), math.sin(p[2])])), T.round_about(W.unit(e), p[0]), plate, dom)
    def folk(g, up, f, k, a, b, Q=1.0):                         # somebody, standing about
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); solid(g + up * 58 * Q, (sd, up, f), (27 * Q, 52 * Q, 22 * Q), 24, (19 * Q, 12, 23 * Q), a, "small people"); solid(g + up * 132 * Q, (sd, up, f), (22 * Q, 23 * Q, 22 * Q), 14, (16 * Q, 11, 17 * Q), b, "small people")
        for e in (-1, 1):
            h = (70, 128, 40)[(k + (e > 0)) % 3]; rod_([g + up * 88 * Q + sd * e * 26 * Q, g + up * (66 + h * 0.2) * Q + sd * e * 52 * Q + f * 16 * Q, g + up * h * Q + sd * e * 50 * Q + f * 44 * Q], 13, 12, a, "small people", 28)
    X = -S; at = lambda x, y, z: X * x + U * y + G * z; ring = lambda v: X * math.cos(v) + G * math.sin(v)
    TIP = U * 1085
    for i in range(12):                                         # they stand up a pole
        for m in range(6):
            v = math.tau * (m + 0.5 * (i % 2)) / 6; w.part = "great pole"; w.plate(U * (500 + 48 * i) + ring(v) * 25, ring(v), U, (25, 11, 44), second)
    w.part = "great trunk"; T.stem(w, [at(-250, -930, 90), at(-180, -800, 60), at(60, -690, -20), at(40, -580, -30)], lambda t: 96 - 22 * t, 11, 46, second, thick=15)
    PADS = []
    for i in range(17):                                         # it has got its arms out a long way
        v = math.tau * i / 17 + 0.18; o = ring(v); tier = i % 3; y = (-430, -170, 90)[tier] + 24 * math.sin(3 * i); R = (850, 770, 650)[tier]; e = o * R + U * y; sd = np.cross(U, o)
        w.part = "great boughs"; T.stem(w, [at(40, -590, -30) + o * 60, W.unit(o * 1.0 - U * (0.85 - 0.15 * tier)) * 560, o * 575 + U * (y - 90) + sd * 60 * math.sin(2 * i), e - U * 40], lambda t: 44 - 26 * t, 6, 46, second, thick=12); PADS.append((e, o, sd, 1 - 0.10 * tier))
    for c, o, sd, q in PADS:                                    # pads, like small clouds
        for k, (a, b, r) in enumerate(((0, 0, 1.0), (-0.95, -0.25, 0.72), (0.95, -0.3, 0.74), (0.1, -1.05, 0.66))):
            z = c + (sd * a + o * b) * 122 * q; rr = 118 * q * r
            for e in W.fibonacci(int(34 * r * r * q) + 8):
                e = np.asarray(e); p = z + sd * e[0] * rr + U * e[1] * rr * 0.46 + o * e[2] * rr
                if ok(p):
                    w.part = "great needles"; w.plate(p, W.unit(sd * e[0] + U * e[1] * 2.0 + o * e[2]), T.round_about(W.unit(sd * e[0] + U * e[1] * 2.0 + o * e[2]), k + e[0] * 9), (40, 11, 46), leaf_)
    M = 58                                                      # one after another, and they come down all the way round
    for m in range(M):
        v = math.tau * m / M; o = ring(v); b = max(((o @ c[1]), i) for i, c in enumerate(PADS))[1]; c = PADS[b]; y = c[0] @ U; R = c[0] @ c[1]; e = o * (R + 70) + U * (y + 10); a = TIP + o * 26 - U * 24; run = [a + (e - a) * t - U * 46 * math.sin(math.pi * t) * 0.3 for t in np.linspace(0, 1, 15)]
        rod_([p for p in run if np.linalg.norm(p) < 1108], 13, 13, subject, "great ropes", 66)
    for j in range(5):                                          # and there is a knot
        r = 44 - 5 * j
        for m in range(10):
            v = math.tau * (m + 0.5 * (j % 2)) / 10; w.part = "great knot"; w.plate(U * (1012 + 17 * j) + ring(v) * r, ring(v), np.cross(U, ring(v)), (15, 12, math.tau * r / 10 * 0.9), subject)
    for i in range(170):                                        # it might not even snow
        t = i * W.GOLDEN; R = 140 + 770 * math.sqrt((i + 0.5) / 170); p = ring(t) * R - U * (770 - 60 * math.exp(-(R / 260) ** 2))
        if np.linalg.norm(p) < 1100:
            w.part = "great garden"; w.plate(p, U, T.round_about(U, t), (56, 11, 60), leaf_ if R < 640 else second)
    for k, (v, R, Q) in enumerate(((1.0, 720, 1.05), (1.75, 740, 1.05), (2.45, 720, 1.0), (4.5, 720, 1.0))):         # five men, in blue
        folk(ring(v) * R - U * 756, U, -ring(v), 1 if k != 2 else 0, leaf_, second, Q)
    a = ring(1.38); q = a * 800; f = np.cross(U, a)             # and a ladder, with three legs
    for s in (-1, 1):
        rod_([q - U * 740 + f * s * 70, q - a * 90 - U * 330 + f * s * 26], 15, 14, second, "small ladder", 50)
    for i in range(6):
        t = (i + 0.5) / 6; w.part = "small ladder"; w.plate(q - a * 90 * t - U * (740 - 410 * t), a, f, (12, 13, 140 - 88 * t), second)
    solid(q - a * 60 - U * 270, (f, U, a), (27, 50, 23), 22, (19, 12, 23), leaf_, "small people"); solid(q - a * 60 - U * 196, (f, U, a), (22, 23, 22), 14, (16, 11, 17), second, "small people")
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small people", "small ladder", "great knot")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(20, 180, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 60, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 1000, 460).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(260, -380, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Tugboat", "membrane": "Straightenthestar", "cytoplasm": ("Firwood", "knot"), "sky": "Storyontopofstory"}
FLORA = [
    {"species": "Conifer", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Koi", "Mass"), ("Crane", "Space"), ("Swallow", "Space"), ("Fox", "Time"), ("Owl", "Time"), ("Firefly", "Charge"))]
HIVES = []
