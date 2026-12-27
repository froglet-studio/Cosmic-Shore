"""One girl living on a shelf at the very top of a redwood, so that nobody can cut it down. There is a sheet over her for a roof, and a bucket on a string, and a helicopter that is trying to make her leave. The core is beside her, and she has been reading by it.

It was only going to be for a week.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "treesit"
SEED = 5441
NAME = "It Was Only Going to Be a Week"
DESCRIPTION = "They needed somebody for a few days. That was how they put it. And she was twenty-three, and she had nothing on, and she went up. It is as high as an eighteen storey building, and there is a shelf up there, about the size of a door, and you can see the sea. And she took a book. And the men with the saws were underneath, and they shouted up, and she shouted down, and after a month she knew all of their names. She had a stove and a sleeping bag. She took her shoes off, because you can feel it better. There was a storm that went on for a fortnight, and she held on to the tree, and she says it told her something, and it was to bend. They sent a helicopter. People sent soup. And her birthday came round, and it came round again. She came down after seven hundred and thirty-eight days. They promised. It is still there. Fly in with the helicopter, but not so close, once round the light, along under the shelf, and down the trunk as far as you dare. Bring soup."
ORIGIN = {
    "maker": "a few days, and then a few more",
    "today": "a flora has learned to bend",
    "needs": "a flora sent soup",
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
    c0 = at(-600, 0, -60)
    tr = [at(-610, -790, -40), at(-610, -500, -60), at(-600, -60, -70), at(-590, 340, -60), at(-600, 700, -60), at(-590, 890, -60)]
    w.part = "great trunk"; T.stem(w, tr, lambda t: 150 - 128 * t ** 1.1, 15, 46, second, thick=9, furrow=0.10)
    tv = lambda y: 150 - 128 * max(0, min(1, (y + 870) / 1760)) ** 1.1
    for i in range(44):                                         # boughs, all the way up
        y = -640 + 1480 * i / 43; v = i * W.GOLDEN; o = ring(v); L = 330 * (1 - 0.72 * (i / 43)) + 30 * math.sin(3 * i); a = at(-600, y, -60) + o * tv(y); e = a + o * L - U * L * 0.22
        if -140 < y < 170 and o @ X > -0.2: continue
        if np.linalg.norm(e) < 480 or np.linalg.norm(a + o * L * 0.6) < 480 or np.linalg.norm(e) > 1070: L *= 0.45; e = a + o * L - U * L * 0.2
        if np.linalg.norm(e) < 480 or np.linalg.norm(e) > 1070: continue
        w.part = "great boughs"; T.stem(w, [a, (a + e) / 2 + U * 14, e], lambda t: 22 - 11 * t, 5, 45, second, thick=10); s_ = np.cross(U, o); n = max(2, int(L / 48))
        for j in range(n):
            u = (j + 0.9) / n
            for s in (-1, 1):
                p = a + (e - a) * u + s_ * s * 46 - U * 4
                if ok(p): w.part = "great needles"; w.plate(p, W.unit(U + 0.35 * s * s_), W.unit(s_ * s + o * 0.75 - U * 0.25), (40, 10, 82), leaf_)
        if ok(e + o * 40): w.plate(e + o * 44 - U * 14, U, o, (38, 10, 76), leaf_)
    for i in range(9):                                          # about the size of a door
        for j in range(4): p = at(-452 + 0 * j - 46 * i + 200, -232, 330 + 0 * i) + G * 52 * j; w.part = "great shelf"; w.plate(p, U, G, (41, 15, 48), subject)
    for x, z in ((-250, 320), (-250, 500), (-610, 500), (-430, 500)): rod_([at(x, -240, z), at(-600 + (x + 600) * 0.3, -420, 100)], 17, 16, second, "small props", 38)
    PQ = lambda u, v: at(-660 + 460 * u, 70 + 120 * math.sin(math.pi * v) - 60 * math.cos(math.pi * 2 * u) * 0.5, 300 + 230 * v)      # a sheet over her for a roof
    w.part = "great sheet"; T.sheet(w, PQ, np.linspace(0, 1, 12), np.linspace(0, 1, 8), lambda i, j: leaf_, thick=10)
    for u, v in ((0, 1), (1, 1), (1, 0)): p = PQ(u, v); rod_([p, p + U * 90 + (at(-600, 260, 0) - p) * 0.3, (at(-600, 420, 40))], 10, 10, second, "small ropes", 36)
    hip = at(-330, -196, 470); at_ = person(hip, U, W.unit(G * 0.8 + X * 0.6), 0.98, ((-76, 60, 40), (-26, 52, 92)), ((-34, 6, 88), (-40, -84, 100)), subject, 0, leaf_, second, subject, "small girl") if False else person(hip, U, W.unit(G * 0.8 + X * 0.6), 0.98, (((-84, 70, 34), (-24, 66, 92)), ((84, 70, 34), (24, 66, 92))), (((-34, 4, 90), (-40, -86, 104)), ((34, 4, 90), (44, -80, 116))), subject, 0, leaf_, second, subject, "small girl")
    for s in (-1, 1): w.part = "small book"; f = W.unit(G * 0.8 + X * 0.6); x_ = np.cross(U, f); w.plate(hip + f * 112 + U * 84 + x_ * s * 24, W.unit(U * 0.7 - f * 0.7 + x_ * -s * 0.3), W.unit(U * 0.7 + f * 0.7), (42, 10, 56), leaf_)
    rod_([at(-250, -236, 540), at(-246, -420, 550), at(-250, -610, 540)], 9, 9, leaf_, "small string", 36)
    for i in range(3):
        for m in range(8): a = math.tau * m / 8; w.part = "small bucket"; w.plate(at(-250, -700 + 30 * i, 540) + ring(a) * (32 + 5 * i), ring(a), U, (25 + 2 * i, 10, 27), subject)
    c = at(560, 330, 330); f = W.unit(-X * 0.85 - U * 0.16 + G * 0.35); sd = W.unit(np.cross(U, f)); up = np.cross(f, sd); q = 1.35      # they sent a helicopter
    solid(c, (sd, up, f), (62 * q, 66 * q, 104 * q), 110, (31 * q, 13, 33 * q), lambda e: leaf_ if e[2] > 0.45 and e[1] > -0.35 else subject, "great helicopter")
    rod_([c - f * 96 * q + up * 16 * q, c - f * 190 * q + up * 26 * q, c - f * 300 * q + up * 44 * q], 32, 32, subject, "great helicopter tail", 40)
    for m in range(5): a = math.tau * m / 5; o = f * math.cos(a) + up * math.sin(a); w.part = "small rotors"; w.plate(c - f * 306 * q + up * 46 * q + sd * 26 * q + o * 36 * q, sd, o, (15 * q, 9, 50 * q), leaf_)
    rod_([c + up * 66 * q, c + up * 104 * q], 24, 24, second, "small rotors", 30)
    for m in range(4):
        a = math.tau * m / 4 + 0.35; o = f * math.cos(a) + sd * math.sin(a)
        for k in range(6): p = c + up * 110 * q + o * (40 + 44 * k) * q; w.part = "small rotors"; ok(p) and w.plate(p, up, o, (24 * q, 10, 40 * q), leaf_)
    for s in (-1, 1): rod_([c - up * 104 * q + sd * s * 54 * q + f * 90 * q, c - up * 104 * q + sd * s * 54 * q - f * 90 * q], 14, 13, second, "small skids", 36); [rod_([c - up * 50 * q + sd * s * 40 * q + f * e * 44 * q, c - up * 98 * q + sd * s * 54 * q + f * e * 44 * q], 12, 12, second, "small skids", 28) for e in (-1, 1)]
    for i in range(150):                                        # and all the rest of the wood, a long way down
        v = i * W.GOLDEN; R = 700 * math.sqrt((i + 0.5) / 150); b = ring(v) * R - U * (1000 - 0.00036 * R * R)
        if np.linalg.norm(b) < 1070 and np.linalg.norm(b - at(-620, -900, -40)) > 230: w.part = "small tree tops"; h = 62; [w.plate(b + ring(a) * 20 + U * 24, W.unit(ring(a) + U * 0.5), W.unit(U - ring(a) * 0.5), (34, 10, h), leaf_) for a in (0.3 + i, 2.4 + i, 4.5 + i)]
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small book", "small girl", "small string")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, -440, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(260, 900, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(520, -240, 940).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Ropebridge", "membrane": "Newspaperoffice", "cytoplasm": ("Needles", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Charge"), ("Swallow", "Space"), ("Squirrel", "Time"), ("Bee", "Charge"), ("Owl", "Space"), ("Beetle", "Mass"))]
HIVES = []
