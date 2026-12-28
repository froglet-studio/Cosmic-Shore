"""A castle on a hill, and a wood that is coming to get it. If you look underneath the wood it has got boots on. There is a king up on the top of the tower, and he has been told that he is quite all right until the trees start walking.

He has just looked out of the window.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "birnam"
SEED = 5511
NAME = "Do Not Look Now but the Wood Is Nearer"
DESCRIPTION = "Three old ladies had told him. He went specially. And they said, you are all right, my love, nobody can lay a finger on you, not until that wood there gets up and walks over here. And he said, that wood. And they said, that one. And he laughed all the way home. You would. It has been twelve miles away since for ever. So he did not mend the gate. And there was an army in the wood, and the man at the front said, everybody break off a branch, a big one, and hold it up in front of you. That is all he said. And they walked at night. And this lad who was on the wall came down in the morning and he said, sir, I do not know how to say this. It is nearer. It is by the duck pond. And the king said, it is a wood. And he had a look, and it stopped. He is sure that it stopped. It was all looking the other way. Fly in low with the wood, keep in step, once round the light, and stop dead whenever he turns round. Somebody at the back has got a cough."
ORIGIN = {
    "maker": "three old ladies, an army and everybody told to bring a branch",
    "today": "a flora has got boots on",
    "needs": "a flora was in the wood to begin with and has come along",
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
    land = lambda x, z: -620 + 300 * math.exp(-((x + 660) / 260) ** 2 - ((z + 40) / 420) ** 2) + 0.00012 * (x * x + z * z) * 0.5
    GL = lambda x, z: at(x, land(x, z), z); xs = np.linspace(-1000, 1000, 27); zs = np.linspace(-800, 800, 21)
    w.part = "great hill"; T.sheet(w, GL, xs, zs, lambda i, j: second, thick=4.5, skip=lambda i, j: not ok(GL((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2)) or math.hypot((xs[i] + xs[i + 1]) / 2 / 1000, (zs[j] + zs[j + 1]) / 2 / 800) > 1)
    def tower(x, z, R, y1, n):
        y0 = land(x, z) - 10; m = int((y1 - y0) / 46)
        for j in range(m):
            for i in range(n):
                a = math.tau * (i + 0.5 * (j % 2)) / n; o = ring(a); p = at(x, y0 + 46 * (j + 0.5), z) + o * R
                if j % 4 == 2 and i % 3 == 0: w.part = "small windows"; ok(p) and w.plate(p, o, U, (15, 16, 34), leaf_); continue
                w.part = "great castle"; ok(p) and w.plate(p, o, U, (math.tau * R / n * 0.9, 15, 42), subject)
        for i in range(n):
            o = ring(math.tau * i / n); p = at(x, y1 + 18, z) + o * (R + 14); w.part = "great castle tops"; ok(p) and w.plate(p, o, U, (math.tau * R / n * (0.95 if i % 2 else 0.6), 16, 34), subject); ok(p + U * 34) and i % 2 and w.plate(p + U * 34, o, U, (math.tau * R / n * 0.95, 16, 32), subject)
    tower(-660, -40, 118, 330, 16); tower(-800, 190, 66, 90, 10); tower(-520, 230, 66, 60, 10); tower(-830, -260, 66, 120, 10); tower(-560, -300, 60, 90, 10)
    for a, b in (((-800, 190), (-520, 230)), ((-830, -260), (-560, -300)), ((-800, 190), (-830, -260))):      # and the wall
        for i in range(5):
            u = (i + 0.9) / 5.8; x = a[0] + (b[0] - a[0]) * u; z = a[1] + (b[1] - a[1]) * u; d = W.unit(X * (b[0] - a[0]) + G * (b[1] - a[1])); L = math.dist(a, b) / 5.8; y0 = land(x, z)
            if a == (-800, 190) and b[0] > -600 and i == 2: continue
            for j in range(4 + (i % 2)): p = at(x, y0 + 20 + 44 * j, z); w.part = "great wall"; ok(p) and w.plate(p, np.cross(d, U), U, (L * 0.9, 15, 40), subject)
    k = at(-660, 340 + 150, -40); person(k, U, W.unit(X * 0.8 + G * 0.5), 1.1, (((-80, 170, 20), (-50, 250, 60)), ((80, 170, 20), (50, 250, 60))), (((-32, -70, 6), (-34, -146, 0)), ((32, -70, 6), (34, -146, 0))), second, 1, leaf_, second, second, "small king")
    for i in range(6): a = math.tau * i / 6; w.part = "small crown"; w.plate(k + U * 290 + ring(a) * 40, ring(a), U, (22, 12, 40), subject)
    i = 0                                                       # everybody break off a branch
    for row in range(11):
        for c in range(9):
            i += 1; x = 860 - 118 * row + 30 * math.sin(2.1 * i); z = -560 + 138 * c + 34 * math.sin(1.7 * i) + 40 * (row % 2); q = 1 + 0.26 * math.sin(3.3 * i)
            if x < -380 or (abs(x) < 330 and z > 500): continue
            b = GL(x, z); f = -X; H = 250 * q
            if not ok(b + U * 40) or np.linalg.norm(b + U * (H + 60)) < 455: continue
            for s in (-1, 1): h = b + U * 74 * q + G * s * 17; st = (1 if (i + (s > 0)) % 2 else -1); rod_([h, b + U * 38 * q + G * s * 17 + f * 16 * st, b + U * 9 + G * s * 17 + f * 24 * st], 17, 16, subject, "small boots", 28); w.part = "small boots"; w.plate(b + U * 7 + G * s * 17 + f * (36 * 1 + 24 * st - 16), U, f, (18, 14, 38), subject)
            pine(b + U * 62 * q, W.unit(U + f * 0.10 * math.sin(i)), G, H, 74 * q, i, leaf_, second)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small boots", "small windows", "small king", "small crown")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-600, 60, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 860, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -330, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Totempole", "membrane": "Justthelastbit", "cytoplasm": ("Heraldry", "streams"), "sky": "Castles"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Owl", "Space"), ("Duskbat", "Charge"), ("Hare", "Time"), ("Hedgehog", "Mass"), ("Swallow", "Space"), ("Beetle", "Mass"))]
HIVES = []
