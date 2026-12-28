"""A whole village up in the trees, with nobody on the ground at all. There are nine houses and a shop and a bell, and there are rope bridges between them, all the way round the core, and it is the evening, and the lamps are on.

Somebody has dropped a spoon. It is still going.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "treevillage"
SEED = 5011
NAME = "It Is a Long Way to Go for the Spoon"
DESCRIPTION = "They went up there because of the wet. That was somebody's great great grandfather, and it was only going to be for the winter. And then he put a door on. You are born up there, and you go to school, two bridges along, and the baker is over by the bell, and you can smell him from anywhere. The bridges move a bit. You get so as you do not notice. If somebody is cross you can feel them coming. Nobody has got a ball. Nobody has ever had a ball for very long. They have a rule about it, and the rule is, if you drop it, it was not yours. It is quite a kind rule, when you think about it. There is a very old lady in the round house who says that she went down once, for a bet. She says that it was hard, and it did not move, and she could not sleep. Fly in along a bridge with the lamps going by, hop over the baker, once round the light, down through the ropes, and have a look for the spoon. They would never ask."
ORIGIN = {
    "maker": "a wet winter, and a door",
    "today": "a flora has a flat over the shop",
    "needs": "a flora is on the ground, and has nine spoons",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; ang = lambda a: X * math.cos(a) + G * math.sin(a)
    NT = 9; hub = []
    for k in range(NT):                                         # the trees
        a = math.tau * k / NT + 0.53; o = ang(a); t = np.cross(U, o); r = 760 + 50 * math.sin(2.4 * k); y = -150 + 250 * math.sin(2.2 * k + 0.6); lim = math.sqrt(1100 ** 2 - r * r) - 20; q = [o * (r + 18 * math.sin(3 * v + k)) + t * 14 * math.sin(4 * v + 2 * k) + U * (-lim + 2 * lim * v) for v in np.linspace(0, 1, 12)]
        w.part = "great trunks"; T.stem(w, W.resample(q, 30), lambda s: 66 - 24 * s, 9, 30, second, thick=7); hub.append((o, t, r, y))
        for j in range(27):                                     # the roof of it all
            b = j * W.GOLDEN + k; c = q[-1] + (o * math.cos(b) + t * math.sin(b)) * (50 + 34 * math.sqrt(j)) - U * (6 + 5 * j); n_ = W.unit(U + 0.6 * (o * math.cos(b) + t * math.sin(b)))
            if np.linalg.norm(c) < 1115:
                w.part = "great leaves"; w.plate(c, n_, o * math.cos(b) + t * math.sin(b), (66, 15, 80), leaf_)
        D = 176                                                 # a platform
        for m in range(18):
            b = math.tau * (m + 0.5) / 18; d = o * math.cos(b) + t * math.sin(b)
            for u, v in ((104, 30), (156, 45)):
                p = o * r + U * y + d * u
                if np.linalg.norm(p) > 440:
                    w.part = "great decks"; w.plate(p, U, d, (v, 22, 48), leaf_)
        for m in range(6):                                      # and what it stands on
            b = math.tau * (m + 0.5) / 6; d = o * math.cos(b) + t * math.sin(b); rod_([o * r + d * 72 + U * (y - 150), o * r + d * 112 + U * (y - 84), o * r + d * 152 + U * (y - 22)], 18, 18, second, "great props", 44)
        big = k in (1, 4, 7); hh = 150 if big else 118; rr = 118 if big else 104         # a house
        nn = 14
        for m in range(nn):
            b = math.tau * (m + 0.5) / nn; d = o * math.cos(b) + t * math.sin(b); door = (d @ o) < -0.90; win = m % 4 == 1
            for l in range(3):
                if door and l < 2:
                    continue
                w.part = "great houses"; p = o * r + U * (y + 26 + hh * (l + 0.5) / 3) + d * rr
                if np.linalg.norm(p) > 440:
                    w.plate(p, d, U, (math.tau * rr / nn * 0.90, 13, hh / 3 * 0.88), subject if not (win and l == 1) else leaf_)
        for l in range(5):
            u = (rr + 44) * (1 - l / 5.2); n2 = max(6, int(u / 9))
            for m in range(n2):
                b = math.tau * (m + 0.5 * (l % 2)) / n2; d = o * math.cos(b) + t * math.sin(b); p = o * r + U * (y + 40 + hh + 27 * l) + d * u
                if 440 < np.linalg.norm(p) < 1115:
                    w.part = "great roofs"; w.plate(p, W.unit(U + 0.8 * d), W.unit(d - 0.8 * U), (math.tau * u / n2 * 0.92, 12, 42), subject)
    for k in range(NT):                                         # the bridges move a bit
        o0, t0, r0, y0 = hub[k]; o1, t1, r1, y1 = hub[(k + 1) % NT]; p0, p1 = o0 * r0 + U * y0, o1 * r1 + U * y1; d = W.unit(p1 - p0); p0, p1 = p0 + d * 186, p1 - d * 186; L = np.linalg.norm(p1 - p0); n = max(6, int(L / 27)); mid = W.unit((p0 + p1) / 2 - U * ((p0 + p1) / 2 @ U))
        path = [p0 + (p1 - p0) * v - U * 4 * 62 * v * (1 - v) + mid * 4 * 70 * v * (1 - v) for v in np.linspace(0, 1, n)]; side = W.unit(np.cross(U, d))
        for i, p in enumerate(path):
            if np.linalg.norm(p) > 455:
                w.part = "great bridges"; w.plate(p, U, d, (78, 11, 17), leaf_)
        for e in (-1, 1):
            rod_([p + side * e * 46 + U * 58 for p in path if np.linalg.norm(p) > 470], 10, 10, leaf_, "great ropes", 50)
            for i in range(2, n - 1, 4):
                rod_([path[i] + side * e * 45 + U * 10, path[i] + side * e * 46 + U * 48], 8, 8, leaf_, "great ropes", 40)
        for i in range(3, n - 1, 5):                            # and the lamps are on
            c = path[i] + side * 46 * (1 if i % 2 else -1) + U * 84
            if np.linalg.norm(c) > 470:
                solid(c, (side, U, d), (17, 21, 17), 8, (15, 9, 15), lambda e: subject, "small lamps")
        i = n // 2 + (k % 3) - 1                                # and somebody is on it
        if k % 2 == 0:
            f = d * (1 if k % 4 else -1); sd = np.cross(U, f); c = path[i] + U * 62; solid(c, (sd, U, f), (24, 34, 19), 18, (19, 10, 20), lambda e: second, "small people"); solid(c + U * 54, (sd, U, f), (20, 21, 20), 10, (17, 10, 17), lambda e: subject, "small heads")
            for e in (-1, 1):
                rod_([c - U * 28 + sd * e * 10, c - U * 52 + sd * e * 11 + f * 10 * e], 14, 14, second, "small legs", 24)
    o, t, r, y = hub[2]; b0 = o * (r - 40) + U * (y - 330)       # the bell
    if np.linalg.norm(b0) > 470:
        for l in range(5):
            for m in range(10):
                b = math.tau * (m + 0.5 * (l % 2)) / 10; d = o * math.cos(b) + t * math.sin(b); u = 26 + 6 * l + 2.2 * l * l; w.part = "small bell"; w.plate(b0 + d * u - U * 19 * l, W.unit(d + 0.4 * U), W.unit(U - 0.4 * d), (u * 0.58, 10, 18), subject)
    for m in range(7):                                          # a very long ladder, that nobody uses
        pass
    sp = at(-60, -640, 420); dn = W.unit(U * 0.8 + X * 0.5); solid(sp, (np.cross(dn, G), dn, G), (38, 52, 15), 14, (26, 11, 28), lambda e: subject, "the spoon"); rod_([sp + dn * v for v in (62, 100, 140, 180, 214)], 18, 13, subject, "the spoon", 36)
    for i in range(120):                                        # the ground
        a = i * W.GOLDEN; r = 560 * math.sqrt((i + 0.5) / 120); p = ang(a) * r + U * (-1010 + 0.0002 * r * r + 12 * math.sin(r / 60 + 2 * a))
        if np.linalg.norm(p) < 1130:
            w.part = "great ground"; w.plate(p, W.unit(U + 0.15 * math.sin(i) * X), W.unit(X + math.sin(i) * G), (76, 14, 76), second)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small people", "small heads", "small legs", "small lamps", "small bell", "the spoon", "great ropes")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -60, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 360, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 1000, 380).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(260, -620, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Finishedwithpeas", "membrane": "Shipyard", "cytoplasm": ("Chimneys", "clumps"), "sky": "Spooks"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "FallFern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Time"), ("Lemur", "Space"), ("Sloth", "Mass"), ("Firefly", "Charge"), ("Colugo", "Space"), ("Moth", "Time"))]
HIVES = []
