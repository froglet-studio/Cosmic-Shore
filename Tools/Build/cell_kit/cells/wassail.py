"""People singing to an apple tree in the middle of the night, in January, and banging saucepans. They have hung toast in it for the robins, and poured a drink on its feet, and there is a man with a very large bowl. The core is up in the branches where the apples are going to be.

The tree has not said anything.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "wassail"
SEED = 5532
NAME = "Somebody Has Put Toast in the Tree"
DESCRIPTION = "You go out after your tea, and it is black dark, and everybody has got a torch, and a saucepan. And you walk up through the mud to the orchard, and you find the oldest one, and you all stand round it. And Mrs. Pring says, evening, tree. And then you sing to it. It is about apples. It says how nice it was last year, and could it do that again, and it has got a chorus, hats full, caps full. And the smallest one gets lifted up, and has to put toast in it. It is for the robins. It has to be dipped first. And then somebody says, now, and you bang the saucepans as hard as you can and you shout, and a man lets off a gun, and it is to wake it up, and to frighten off whatever is in there, and there is always a pigeon. And then you all go quiet. And it drips. Fly in with the torches, round and round with everybody, up into the branches past the toast, once round the light, and shout. It had two hundredweight, the year after. The one next door that nobody sang to had a sort of a cough."
ORIGIN = {
    "maker": "a tree, a saucepan and a song about hats",
    "today": "a flora has been sung to since 1840",
    "needs": "a flora is next door and nobody has said good evening",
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
    PICS = {
        "stag": ("............#...#..#.", "..........#.#..#..#..", "...........###.#.##..", ".............####....", ".............####....", "............######...", "............########.", "...........#####.###.", "..........#####......", "#..............#.....", "##############.......", "###############......", "###############......", ".##############......", ".######..######......", ".###.......####......", ".##.#.......#.##.....", ".#..#.......#..#.....", ".#..##......#..#.....", ".#...#......#..#.....", ".##..##.....##.##...."),
        "doe": ("............##.......", "............###......", "............#####....", "............###.##...", "...........####......", "..........####.......", "#########.###........", "#############........", "#############........", ".############........", ".#####..#####........", ".##.......###........", ".#.#......#.#........", ".#.#......#.#........", ".#.##.....#.#........", ".##.##....##.##......"),
        "fox": ("....................#.#..", "....................###..", "....................#####", "###......................", "######...###########.####", ".#######.###############.", "...#####.##############..", ".........############....", ".........###....###......", ".........#.#....#.#......", ".........#.##...#.##....."),
        "badger": (".....########.......", "...############.....", "..##############.##.", ".####################", ".################.###", "..###############....", "..###.......###.....", "..##........##......"),
        "hedgehog": ("...######....", ".##########..", "############.", "#############", ".##########..", "..##...##...."),
    }
    def cut(pic, foot, along, up, c, dom, tag, thick=16):      # an animal cut out in one flat piece, seen from the side
        rows = PICS[pic] if isinstance(pic, str) else pic; up = W.unit(up); along = W.unit(along - up * (along @ up)); n = np.cross(along, up); wide = max(map(len, rows))
        used = set(); w.part = tag
        for i, r in enumerate(rows):
            j = 0
            while j < len(r):
                if r[j] == "." or (i, j) in used: j += 1; continue
                e = j
                while e < len(r) and r[e] == r[j] and (i, e) not in used and e - j < 4: e += 1
                h = 1
                while i + h < len(rows) and h < (5 if e - j == 1 else 2) and all(k < len(rows[i + h]) and rows[i + h][k] == r[j] and (i + h, k) not in used for k in range(j, e)): h += 1
                used |= {(i + a, k) for a in range(h) for k in range(j, e)}
                p = foot + along * ((j + e) / 2 - wide / 2) * c + up * (len(rows) - i - h / 2) * c
                if ok(p): w.plate(p, n, up, ((e - j) * c * 0.95, thick, h * c * 0.95), dom[r[j]] if isinstance(dom, dict) else dom)
                j = e
    land = lambda x, z: -700 + 40 * math.exp(-(x * x + z * z) / 200 ** 2) + 0.00010 * (x * x + z * z); GL = lambda r_, a: at(r_ * math.cos(a), land(r_, 0), r_ * math.sin(a))
    for k in range(8):                                          # up through the mud
        r_ = 150 + 80 * k; n = int(math.tau * r_ / 86)
        for i in range(n): a = math.tau * (i + 0.5 * (k % 2)) / n; p = GL(r_, a); w.part = "great orchard"; ok(p) and w.plate(p, U, np.cross(U, ring(a)), (74, 4, 80), leaf_ if k in (3, 4) else second)
    w.part = "great trunk"; T.stem(w, [at(20, -690, 0), at(-26, -620, 0), at(14, -540, 0), at(0, -500, 0)], lambda t: 104 - 22 * t + 50 * math.exp(-t * 9), 14, 40, second, thick=8, furrow=0.14)
    i = 0; ends = []
    for m in range(9):                                          # the oldest one
        v = math.tau * m / 9 + 0.18; o = ring(v); s_ = np.cross(U, o); pts = [at(0, -520, 0) + o * 40, o * 400 - U * 420 + s_ * 30, o * 590 - U * 180 - s_ * 50, o * 610 + U * 90 + s_ * 30, o * 560 + U * 360 - s_ * 60, o * 330 + U * 590 + s_ * 20]
        w.part = "great limbs"; T.stem(w, pts, lambda t: 44 - 29 * t, 7, 44, second, thick=4, furrow=0.10); run = W.resample(pts, 44); ends.append((run, o, s_))
        for k in range(7, len(run) - 1):
            i += 1; c = run[k]; t = W.unit(run[k + 1] - run[k - 1]); a = i * W.GOLDEN; ot = W.unit(W.unit(c) * (0.6 + 0.4 * math.cos(a)) + s_ * math.sin(a) + U * 0.2); L = 90 + 80 * ((i * 0.618) % 1); e = c + ot * L + s_ * 24 * math.sin(i)
            if np.linalg.norm(e) < 500: continue
            rod_([c + ot * 18, (c + e) / 2 + s_ * 12 * math.cos(i), e], 11, 6, second, "great twigs", 40)
            for q in (-1, 1): f = W.unit(ot * 0.7 + (s_ * math.cos(a) + U * 0.8) * q); b = c + (e - c) * 0.55; rod_([b + f * 12, b + f * 58], 9, 6, second, "great twigs", 40); w.part = "small buds"; w.plate(b + f * 72, W.unit(np.cross(f, t) + 0.01 * U), f, (24, 12, 34), leaf_)
    for j in range(18):                                         # it is for the robins
        run, o, s_ = ends[j % 9]; k = min(len(run) - 3, 9 + 6 * (j // 9) + j % 3); c = run[k]; oo = W.unit(c * np.array([1, 0.2, 1])); p = c + oo * 64 - U * 66; n = W.unit(oo + s_ * 0.3 * math.sin(j)); x_ = np.cross(U, n)
        if not ok(p): continue
        rod_([p + U * 38, p + U * 70 - oo * 20], 8, 8, leaf_, "small strings", 24); w.part = "great toast"; [w.plate(p + x_ * 33 * q + U * (0 if q else 6), n, U, (32, 16, 92 + 12 * (q != 0)), subject) for q in (-1, 0, 1)]
        if j % 3 == 0: b = p + U * 66 + oo * 26; solid(b, (x_, U, n), (21, 23, 26), 16, (17, 10, 18), lambda e: subject if e[2] > 0.1 else leaf_, "small robins")
    sing = ("...hhhh....", "..hhhhhh...", "...ffff....", "...foof....", "...ffff....", "..cccccc...", ".cccccccc..", "ccccccccccc", "cc.cccc..cc", "cc.cccc..cc", "...cccc....", "...cccc....", "..cccccc...", "...ll.ll...", "...ll.ll...", "...bb.bbb..")
    bang = ("...hhhh....", "..hhhhhh...", "...ffff....", "...foof....", "c..ffff..c.", "cc.cccc.cc.", ".cccccccc..", "..cccccc...", "...cccc....", "...cccc....", "...cccc....", "...cccc....", "..cccccc...", "...ll.ll...", "...ll.ll...", "...bb.bbb..")
    for m in range(14):                                         # and you all stand round it
        a = math.tau * (m + 0.5) / 14; g = GL(720 - 70 * (m % 2), a); f = -ring(a); x_ = np.cross(U, f); C = 19 - 4 * (m % 4 == 1); coat = leaf_ if m % 2 else subject
        cut(sing if m % 2 else bang, g + U * 6, x_, U, C, {"h": subject if m % 2 else leaf_, "f": second, "o": subject, "c": coat, "l": second, "b": leaf_}, "small singers", 26)
        top = g + U * (C * 16 + 44)
        if m % 2:                                               # everybody has got a torch
            h = g + x_ * C * 6.6; rod_([h + U * C * 5, h + U * (C * 15)], 14, 14, second, "great torches", 40); w.part = "great torches"; [w.plate(h + U * (C * 15 + 44) + ring(q * 2.1) * 13, ring(q * 2.1), W.unit(U + ring(q * 2.1) * 0.2), (30, 12, 84), subject) for q in range(3)]
        else: w.part = "small saucepans"; [w.plate(top + (x_ * math.cos(q) + U * math.sin(q)) * 34, x_ * math.cos(q) + U * math.sin(q), f, (32, 9, 40), leaf_) for q in np.arange(0, 6.2, 1.047)]
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great toast", "small robins", "great torches", "small saucepans")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, -140, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 860, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -300, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Tumblers", "membrane": "Spillikins", "cytoplasm": ("Spark", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Owl", "Space"), ("Duskbat", "Charge"), ("Mouse", "Time"), ("Hare", "Time"), ("Hedgehog", "Mass"), ("Beetle", "Mass"))]
HIVES = []
