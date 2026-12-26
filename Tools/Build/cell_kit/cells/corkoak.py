"""A cork oak on the day that they take the cork off it. The bark is coming away in great curved slabs, all round, and underneath the tree is bare and red up to its middle. The core is inside.

It does not mind. It takes nine years to do up its trousers.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "corkoak"
SEED = 5303
NAME = "It Will Have Them Back in Nine Years"
DESCRIPTION = "You have to be able to hear it. You put the axe in, and you turn it, just a bit, and if it is ready it makes a noise like somebody sitting back in a leather chair. And then the whole side comes away. It is as thick as a mattress and it does not weigh anything. And underneath the tree is bright red, like it had just got out of a hot bath. And you do not go any higher than you can reach, so it is only ever from the waist down. It just stands there, with its top half all done up for the winter. And they paint a number on it. That is a six, that means twenty-six, so nobody will come back for nine years. Nobody hurries. There is one family that has done this tree since there was a king. The man doing it now has done it four times, and he will do it twice more, and then it is hers. She is holding the donkey. Fly in between the slabs while they are still leaning, round the red part, up into the leaves, and out by the donkey. Do not laugh at it. It is on the bottle."
ORIGIN = {
    "maker": "a tree that has been to this many times before",
    "today": "a flora was somebody else's lid until this morning",
    "needs": "a flora is a bit chilly round the knees",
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
    RR = lambda y: 505 + 70 * (max(0, -y - 160) / 420) ** 2 + 50 * (max(0, y - 180) / 380) ** 2
    ART = 6; gap = lambda v: abs((math.degrees(v) - 90 + 30) % 60 - 30) < 15            # open between the ribs, so you can go in
    for i in range(18):                                         # bright red, like it had just got out of a hot bath
        y = -560 + 48 * i
        for m in range(66):
            v = math.tau * m / 66; R = RR(y) + 13 * math.sin(6 * v + 0.004 * y); p = ring(v) * R + U * y
            if gap(v + 0.0004 * y) or not np.linalg.norm(p) < 1100:
                continue
            w.part = "great red trunk"; w.plate(p, ring(v), U, (math.tau * R / 66 * 0.90, 12, 44), subject)
    for i in range(7):                                          # with its top half all done up for the winter
        y = 322 + 50 * i
        for m in range(40):
            v = math.tau * (m + 0.5 * (i % 2)) / 40; R = RR(y) + 40 + 16 * math.sin(9 * v + i); p = ring(v) * R + U * y
            if abs((math.degrees(v) - 90 + 180) % 360 - 180) < 24 and i > 1 and i < 5 or not np.linalg.norm(p) < 1090:
                continue
            w.part = "great bark"; w.plate(p, W.unit(ring(v) + 0.22 * math.sin(5 * m + 3 * i) * U), U, (math.tau * R / 40 * 0.80, 30, 43), second)
    for k in range(6):                                          # then the whole side comes away
        v0 = math.radians(90 + 30 + 60 * k); tl = (0.62, 0.80, 0.55, 0.86, 0.70, 0.50)[k]; o = ring(v0); sd = np.cross(U, o); ax = W.unit(U + o * tl); nn = np.cross(ax, sd); nn = nn if nn @ o > 0 else -nn; hinge = o * 640 - U * 560
        for i in range(12):
            for j in range(-4, 5):
                b = j * 0.098; p = hinge + ax * (52 * i + 26) + sd * 560 * math.sin(b) - nn * 560 * (1 - math.cos(b)); q = W.unit(nn * math.cos(b) + sd * math.sin(b))
                if np.linalg.norm(p) < 1100 and np.linalg.norm(p) > 575 and not (i == 11 and (j + k) % 3 == 0) and not (abs(j) == 4 and (i + k) % 4 == 0):
                    w.part = "great slabs"; w.plate(p + q * 17, W.unit(q + 0.16 * math.sin(4 * i + j) * ax), ax, (50, 26, 47), second); w.part = "great slab linings"; w.plate(p - q * 12, -q, ax, (48, 11, 47), subject)
    for i in range(9):
        v = math.tau * (i + 0.5) / 9; o = ring(v); w.part = "great boughs"; T.stem(w, [o * 560 + U * 600, o * 640 + U * 720, o * (560 if i % 2 else 480) + U * 860], lambda t: 50 - 18 * t, 7, 46, second, thick=13)
        w.part = "great roots"; T.stem(w, [o * 560 - U * 570, o * 690 - U * 640, o * 850 - U * 660], lambda t: 46 - 28 * t, 7, 44, second, thick=13)
    lumps = []
    for i, e in enumerate(W.fibonacci(90)):
        e = np.asarray(e)
        if e[1] > 0.52:
            lumps.append((at(900 * e[0], 860 * e[1] + 30, 900 * e[2]), 118 + 22 * math.sin(2 * i)))
        elif 0.40 < e[1] and i % 2:
            lumps.append((at(960 * e[0], 860 * e[1] + 60, 960 * e[2]) * 0.96, 92))
    crown(lumps, 42, (46, 11, 54), leaf_, "great crown")
    six = [ring(math.radians(120) + a) * 560 + U * y for a, y in ((-0.05, 170), (0.03, 190), (0.10, 120), (0.11, 30), (0.04, -30), (-0.07, -20), (-0.10, 40), (-0.03, 80), (0.07, 60))]; rod_(six, 21, 13, leaf_, "small number", 24)      # that means twenty-six
    g = at(-420, -700, 660); folk(g, U, at(0.6, 0, -1), 1, leaf_, second, 1.25); rod_([g + at(70, 150, -40), g + at(130, 210, -90)], 12, 12, second, "small axe", 40); w.part = "small axe"; w.plate(g + at(134, 224, -92), G, X, (34, 10, 50), subject)
    d = at(330, -640, 700); f = X; solid(d, (G, U, f), (44, 46, 92), 40, (30, 13, 32), leaf_, "small donkey")          # she is holding the donkey
    for e in (-1, 1):
        for h in (-1, 1):
            rod_([d + G * e * 26 + f * h * 62 - U * 30, d + G * e * 26 + f * h * 66 - U * 124], 19, 17, leaf_, "small donkey", 34)
        rod_([d + f * 146 + G * e * 14 + U * 92, d + f * 128 + G * e * 26 + U * 160], 15, 12, leaf_, "small donkey", 34)
        for q in range(3):
            w.part = "small load"; w.plate(d + G * e * (72 + 24 * q) + U * (30 + 10 * q), W.unit(G * e + U * 0.4), f, (74, 17, 150 - 16 * q), second)
    rod_([d + f * 84 + U * 20, d + f * 138 + U * 74], 38, 34, leaf_, "small donkey", 32); solid(d + f * 172 + U * 66, (G, U, f), (22, 23, 42), 18, (19, 12, 22), leaf_, "small donkey")
    folk(d + f * 255 - U * 124, U, -f, 2, subject, second, 0.95)
    for i in range(110):
        t = i * W.GOLDEN; R = 620 + 300 * ((i * 0.7549) % 1); p = ring(t) * R - U * 770
        if np.linalg.norm(p) < 1098:
            w.part = "great ground"; w.plate(p, U, T.round_about(U, t), (54, 12, 60), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small number", "small axe", "small donkey", "small load")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(10, 60, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-620, -200, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(500, 760, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(60, -420, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Husk", "membrane": "Lace", "cytoplasm": ("Acorn", "even"), "sky": "Well"}
FLORA = [
    {"species": "Lavender", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Coneflower", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Charge"), ("Swallow", "Space"), ("Hedgehog", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"))]
HIVES = []
