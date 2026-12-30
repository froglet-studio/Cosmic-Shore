"""The tallest hedge in the world, going nearly all the way round the core. It is as high as a ten storey building, because the men who planted it went off one morning and never came back to cut it. There is a lift, and two men in it with clippers, and they have done about half.

It was beech, it was knee high, and it was a Tuesday.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "tallhedge"
SEED = 5443
NAME = "They Said That They Would Be Back to Cut It"
DESCRIPTION = "There were some men planting a hedge. It was going to be about up to here. It was a nice straight one, along by the road, and they had got to the end of it, more or less, and then somebody came by and said that there was going to be a battle. So they hid their tools underneath it, and they said, we will finish that when we get back. And nobody got back. Not one of them. And the lady at the big house said, then nobody is to touch it. And it went up. It went up for two hundred and eighty years. It is a hundred feet high, it is the tallest one there is, and people stop their cars. And they do trim it, now, once every ten years. It takes four men six weeks, in a lift. But they do not take it down. They have never found the tools. Fly in along the road, up the side that has been done, once round by the light, and over the top. If you find a spade, you leave it where it is."
ORIGIN = {
    "maker": "a spade, a Tuesday and nobody coming back",
    "today": "a flora has been told that nobody is to touch it",
    "needs": "a flora is on the side that has not been done",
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
    R = 740; A0, A1 = math.radians(118), math.radians(422); NN = 96; done = 0.56
    for i in range(NN):
        u = (i + 0.5) / NN; v = A0 + (A1 - A0) * u; o = ring(v); t = np.cross(U, o); top = 640 if u > done else 700; q = u > done
        for j in range(24):
            y = -430 + 50 * j + (25 if i % 2 else 0)
            if y > top + (60 * math.sin(i * 1.9) + 30 * math.sin(i * 5.1) if not q else 0): continue
            sh = 0 if q else 26 * math.sin(i * 2.3 + j * 1.7) + 20 * math.sin(j * 3.1 - i)
            for s in (-1, 1):                                   # the side that has been done, and the side that has not
                rr = R + s * (66 - 0.045 * (y + 430) * 0.6) + s * sh; p = o * rr + U * y
                if not ok(p): continue
                n = o * s if q else W.unit(o * s + 0.7 * U * math.sin(3 * i + j) + 0.7 * t * math.sin(2 * j - i)); al = W.unit(U - n * (U @ n)) if q else W.unit(U * 0.7 + t * math.sin(i + 2 * j)); al = W.unit(al - n * (al @ n))
                w.part = "great hedge" if q else "great wild hedge"; w.plate(p, n, al, (44, 11, 46) if q else (36, 10, 58), subject if q else leaf_)
        if q and i % 1 == 0:
            for s in (-0.5, 0.5):
                p = o * (R + 56 * s) + U * (top + 32)
                if ok(p): w.part = "great hedge"; w.plate(p, U, t, (50, 11, 34), subject)
        if i % 3 == 0:                                          # and it is all trees, underneath
            w.part = "great trunks"; b = o * R; T.stem(w, [b - U * 690, b - U * 560 + t * 10, b - U * 420], lambda t_: 27 - 6 * t_, 7, 44, second, thick=11)
            for s in (-1, 1): rod_([b - U * 500, b - U * 420 + o * s * 60], 13, 12, second, "small boughs", 34)
    for i in range(112):                                        # the road
        v = math.tau * (i + 0.5) / 112; o = ring(v)
        for k in range(3):
            r = R + 150 + 58 * k; p = o * r - U * (695 if k < 9 else 0)
            if np.linalg.norm(p) < 1115: w.part = "great road"; w.plate(p, U, np.cross(U, o), (52, 11, math.tau * r / 112 * 0.9), second)
        for k in range(4):
            r = 300 + 90 * k; p = o * r - U * 700
            if i % 2 == 0 and ok(p): w.part = "small lawn"; w.plate(p, U, np.cross(U, o), (62, 10, math.tau * r / 56 * 0.86), leaf_ if k % 2 else second)
    u = done - 0.012; v = A0 + (A1 - A0) * u; o = ring(v); t = np.cross(U, o)       # it takes four men six weeks, in a lift
    v2 = math.radians(80); lb = ring(v2) * 420 - U * 660; bk = o * 0 + at(-20, 300, 560); tr = [lb, at(330, -330, 640), at(-90, 60, 660), bk - U * 40]
    for a, b, wd in ((at(330, -640, 560), at(520, -200, 560), 46), (at(520, -200, 560), at(330, 230, 600), 38)):
        for s in (-1, 1): rod_([a + G * s * 20, b + G * s * 20], wd * 0.5, 22, second, "great lift", 42)
    for i in range(5):                                          # the lorry that it is on
        for j in range(3):
            for s in (-1, 1): w.part = "great lorry"; w.plate(at(180 + 62 * i, -610 + 36 * j, 560) + G * s * 62, G * s, X, (32, 11, 56), second)
        w.plate(at(180 + 62 * i, -520, 560), U, X, (118, 11, 56), second)
    for x in (200, 420):
        for s in (-1, 1):
            for m in range(8): a = math.tau * m / 8; d = X * math.cos(a) + U * math.sin(a); w.part = "small wheels"; w.plate(at(x, -644, 560) + G * s * 82 + d * 34, d, np.cross(G, d), (16, 11, 26), leaf_)
    bc = at(300, 270, 600)
    for m in range(4):
        a = math.tau * m / 4; d = X * math.cos(a) + G * math.sin(a); e = np.cross(U, d); ex = 92 if m % 2 == 0 else 58; ln = 58 if m % 2 == 0 else 92
        for h in (0, 1, 2): rod_([bc + d * ex + U * 40 * h + e * -ln, bc + d * ex + U * 40 * h + e * ln], 13, 12, second, "great lift", 40)
    for i in range(4): w.part = "great lift"; w.plate(bc + X * (-68 + 45 * i), U, G, (41, 11, 108), second)
    for s, k in ((-1, 0), (1, 1)):
        g = bc + X * s * 46 + U * 8; solid(g + U * 74, (X, U, G), (31, 60, 25), 28, (22, 12, 27), leaf_, "small men"); solid(g + U * 158, (X, U, G), (26, 27, 26), 18, (19, 11, 20), second, "small men"); solid(g + U * 172, (X, U, G), (31, 28, 31), 14, (21, 12, 20), subject, "small hats", keep=lambda e: e[1] > 0.2)
        tp = g + at(s * 190, 170 if k else 120, -90); rod_([g + U * 116 + X * s * 26, g + U * 112 + X * s * 100 - G * 40], 15, 14, leaf_, "small men", 34)
        for m in range(5): w.part = "small clippers"; w.plate(g + U * (112 + 9 * m) + X * s * (120 + 34 * m) - G * (44 + 8 * m), G, W.unit(X * s + U * 0.26), (22, 10, 30), leaf_)
    for i in range(120):                                        # bits
        a = i * W.GOLDEN; h = (i * 0.7549) % 1; p = at(300, 200, 500) + X * 260 * math.cos(a) * (0.3 + 0.7 * (1 - h)) + G * 150 * math.sin(a) - U * 780 * h
        if ok(p): w.part = "small clippings"; w.plate(p, W.unit(U + 0.8 * ring(a)), ring(2 * a), (17, 9, 30), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small men", "small hats", "small clippers", "small wheels")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 150, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, -120, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 1050, 380).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -560, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Abitofftheside", "membrane": "Stitches", "cytoplasm": ("Treetops", "layers"), "sky": "Giraffes"}
FLORA = [
    {"species": "OakSprig", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Space"), ("Mouse", "Time"), ("Hedgehog", "Mass"), ("Bee", "Charge"), ("Squirrel", "Time"), ("Owl", "Space"))]
HIVES = []
