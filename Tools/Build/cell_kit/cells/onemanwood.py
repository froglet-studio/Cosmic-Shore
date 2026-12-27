"""An island in a river that was nothing but sand, with a wood on it that one man planted, a stick at a time. He is still doing it. He has got a stick in one hand and a bag in the other. There are elephants now, and a tiger, and a rhinoceros, and they have not got any idea.

He goes over every morning in a little boat.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "onemanwood"
SEED = 5515
NAME = "One More and Then I Will Have My Lunch"
DESCRIPTION = "He was sixteen. There had been a flood, and it left some snakes on the sand, and there was no shade, and in the morning they were all dead. And he sat down and he cried about it, and he went and asked the old men, and they said, well, you had better grow something. So he got a stick. You make a hole with it, and you put in another stick, and you go along a bit. That was all he had. And he did twenty, and then he had his lunch. And he went back the next day. He did that for about forty years. Nobody knew. He did not say. And then one summer a hundred elephants walked into a village, and the men from the forest went to find out where they had come from, and they said, there is no forest here. And there was. It was bigger than the one in New York. And there was a man in it with a stick, and he said, oh, hello. Fly in with the boat, along the new ones, up over the old ones, once round the light, and out behind the elephants. Do not hold him up. He has got to do another twenty."
ORIGIN = {
    "maker": "a stick, a hole and another stick",
    "today": "a flora was the very first one",
    "needs": "a flora is still in the bag",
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
    ele = ("......#######..........", "...###########..####...", "..#############.######.", ".######################", ".#################.####", "#.#################.###", "#.####################.", "#.####################.", "..################...##", "..################...##", "..#####..#..######...##", "..#####.....######...##", "..####......#####....##", "..####......#####....##", "..####......#####.#..##", "..####......#####.####.", "..#####.....######.##..")
    rhino = ("..................#.....", "..#######........##..#..", ".##########..######.##..", "#####################...", "######################..", "#####################...", "##################......", "################........", ".####.#######.###.......", ".###.........###........", ".###.........###........", ".####........####.......")
    tiger = ("#......................###.", "#......................####", "##......ffsffsffsffs..#####", ".#...fsffsffsffsffsffs.####", ".##ffsffsffsffsffsffsff.#..", "...ffsffsffsffsffsffs......", "...fff.........ffff........", "..ff.ff........ff.ff.......", "..ff..ff.......ff..ff......", "..fff.fff......fff.fff.....")
    isl = lambda x, z: math.hypot((x - 60) / 860, (z + 40) / 640); land = lambda x, z: -540 - 150 * min(1.2, isl(x, z)) ** 4 + 10 * math.sin(0.012 * x); GL = lambda x, z: at(x, land(x, z), z); xs = np.linspace(-920, 940, 25); zs = np.linspace(-760, 720, 20)
    w.part = "great sand"; T.sheet(w, GL, xs, zs, lambda i, j: second, thick=3.5, skip=lambda i, j: not ok(GL((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2)) or isl((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2) > 1.04)
    for k in range(3):                                          # and there is the river
        r_ = 905 + 48 * k; n = int(math.tau * r_ / 96)
        for i in range(n): v = math.tau * (i + 0.5 * k) / n; p = at(r_ * math.cos(v), -690 + 42 * k * 0 + 12 * math.sin(6 * v + k), r_ * 0.78 * math.sin(v)); w.part = "great river"; ok(p) and w.plate(p, U, W.unit(np.cross(U, ring(v))), (36, 4, 82), leaf_)
    size = lambda x, z: max(0.0, min(1.0, (x + 420) / 1000))    # the old ones are over there, and the new ones are here
    i = 0
    for i in range(150):
        x = -560 + 1440 * ((i * 0.7549) % 1); z = -620 + 1200 * ((i * 0.5698) % 1); b = GL(x, z); s = size(x, z)
        if not ok(b) or isl(x, z) > 0.94 or s < 0.02 or z > 210 or math.hypot(x, z) < 200: continue
        H = 60 + 640 * s ** 1.2
        top = b + U * H
        while H > 60 and not (470 < np.linalg.norm(b + U * H * 0.75) and np.linalg.norm(b + U * (H + 80)) < 1080): H -= 40
        if H < 190: pine(b, U, X, H + 50, 24 + 0.16 * H, i, leaf_, second); continue
        if i % 2: continue
        w.part = "great trunks"; T.stem(w, [b, b + U * H * 0.5 + X * 16 * math.sin(i), b + U * H], lambda t: 26 + 14 * s - 16 * t, 7, 48, second, thick=5)
        for m in range(26): e = np.asarray(W.fibonacci(26)[m]); p = b + U * (H + 34) + e * np.array([1, 1, 1]) * (60 + 56 * s) - U * 26 * abs(e @ U) * (e @ U); w.part = "great leaves"; ok(p) and w.plate(p, W.unit(e + U * 0.2), T.round_about(W.unit(e), m), (46 + 12 * s, 6, 58 + 14 * s), leaf_)
    for m in range(26):                                         # and he goes along a bit
        x = -640 + 62 * (m % 13); z = 330 + 84 * (m // 13) + 14 * math.sin(m); b = GL(x, z)
        if ok(b) and not (m // 13 == 0 and m % 13 > 8): w.part = "small sticks"; w.plate(b + U * (28 + 3 * (m % 13)), G, U, (9, 9, 52 + 6 * (m % 13)), leaf_); m % 13 > 2 and [w.plate(b + U * (50 + 6 * (m % 13)) + X * s * 17, W.unit(U + X * s * 0.4), W.unit(X * s + U * 0.5), (17, 8, 30), leaf_) for s in (-1, 1)]
    g = GL(-600, 470); hip = g + U * 200; person(hip, W.unit(U + X * 0.34), X, 1.5, (((-80, 90, 50), (-70, 30, 116)), ((86, 76, 0), (92, 6, 10))), (((-34, -66, 34), (-34, -138, -10)), ((34, -66, -10), (34, -136, -50))), subject, 1, leaf_, subject, second, "great man")
    rod_([hip + X * 200 + U * 190 + G * 90, hip + X * 206 - U * 196 + G * 90], 14, 14, leaf_, "small stick", 44); b = hip - G * 0 + X * 20 - U * 60 + (np.cross(U, X)) * 150; solid(b, (X, U, G), (44, 56, 44), 28, (28, 11, 30), leaf_, "small bag")
    cut(ele, GL(500, 360) + U * 26, X, U, 17, subject, "great elephant", 28); cut(ele, GL(170, 420) + U * 26, X, U, 8.5, subject, "small elephant", 22)
    cut(rhino, GL(560, -560) + U * 24, -X, U, 12, subject, "great rhino", 24); cut(tiger, GL(-140, 560) + U * 26, X, U, 9, {"f": subject, "s": second, "#": subject}, "great tiger", 20)
    c = at(-560, -672, 640)                                     # he goes over every morning
    for s in (-1, 1): [w.plate(c + G * s * 26 * math.cos(1.3 * k / 3) + X * k * 38 + U * 9 * abs(k), W.unit(G * s + U * 0.4), X, (28, 10, 36), subject) for k in range(-3, 4) if ok(c + X * k * 38)]
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great tiger", "small elephant", "great elephant", "small sticks", "small stick")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-600, -60, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -240, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Beaverlodge", "membrane": "Baobab", "cytoplasm": ("Sprig", "even"), "sky": "Afterglow"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Fiddlehead", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Space"), ("Heron", "Space"), ("Hare", "Time"), ("Bee", "Charge"), ("Gecko", "Time"), ("Beetle", "Mass"))]
HIVES = []
