"""A donkey with a dog on his back, and a cat on the dog, and a cockerel on the cat, outside a house in a wood in the middle of the night. They can see through the window. There are some robbers in there having their supper, and the core is the lamp, and the four of them are about to sing.

They have never sung together before.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bremenband"
SEED = 5505
NAME = "They Never Did Get to Bremen"
DESCRIPTION = "The donkey was too old to carry anything, and the dog was too old to run after anything, and the cat had got no teeth, and the cockerel was going to be soup. And the donkey said, I am going to Bremen, to be in a band. And they all said, so are we. It is a long way, Bremen. And it got dark, and there was a light in the wood, and it was a house, and there were robbers in it, and there was a pie. So they had a think. And the dog got on the donkey, and the cat got on the dog, and the cockerel went up and stood on the head of the cat, and somebody said, one, two, three. And it was the worst thing that anybody has ever heard. The robbers went out through the back, and they did not stop for their hats. And there was the pie. And there was a fire, and there was a mat, and there was a beam. They never got to Bremen. They have got a statue there. Fly in over the top of the cockerel, once round the light, in at the window, and out of the back with the rest of them. Leave the pie."
ORIGIN = {
    "maker": "a donkey, a dog, a cat and what was going to be soup",
    "today": "a flora can hear them from here",
    "needs": "a flora went out through the back",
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
    donkey = ("...................##.#...", "...................##.##..", "...................######.", "...................#######", "..................#######.", ".................######...", "................#####.....", "##.##################.....", "#####################.....", "#.###################.....", "#.###################.....", "#..##################.....", "...#####......#######.....", "...####.........####......", "...##.#.........#.##......", "...#..#.........#..#......", "...#..#.........#..#......", "...##.##........##.##.....")
    dog = ("..............##......", "..............#####...", "#............#######..", "##...........####.....", ".##.#############.....", "..###############.....", "..###############.....", "..####......#####.....", "..##.#.......#.##.....", "..##.##......#..##....")
    cat = ("#.........#.#...", "#.........####..", "#.........#####.", "##...########...", ".############...", "..###########...", "..###....####...", "..#.#....#.#....")
    cock = ("........##...", ".......####..", "##.....#####.", "####..####...", ".#########...", "..########...", "...######....", ".....##......", ".....###.....")
    G0 = -470; z = 300; c = 26
    land = lambda x, z: G0 - 60 + 0.00008 * (x * x + z * z)
    xs = np.linspace(-1000, 1000, 27); zs = np.linspace(-820, 820, 21); GL = lambda x, z: at(x, land(x, z) - 26, z)
    w.part = "great ground"; T.sheet(w, GL, xs, zs, lambda i, j: second, thick=5, skip=lambda i, j: not ok(GL((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2)) or math.hypot((xs[i] + xs[i + 1]) / 2 / 1000, (zs[j] + zs[j + 1]) / 2 / 640) > 1)
    x0 = -590; y = land(x0, z) - 22                               # one, two, three
    for m, (pic, dx, dy) in enumerate(((donkey, 0, 0), (dog, -40, 11), (cat, -40, 6.2), (cock, 70, 7.2))):
        y += dy * c + (4 if m else 0); cut(pic, at(x0 + dx, y, z + 34 * (m % 2)), X, U, c, subject if m % 2 == 0 else leaf_, "great " + ("donkey", "dog", "cat", "cockerel")[m], 30)
    hx, hz = 690, 60; hy = land(hx, hz) - 10; L, H, D = 190, 330, 250     # there was a light in the wood
    for i in range(8):
        for j in range(6):
            y_ = hy + 26 + 55 * j; q = -1 + (i + 0.5) / 4
            for face in range(4):
                n = (-X, G, X, -G)[face]; t = (G, X, G, X)[face]; p = at(hx, y_, hz) + n * (L if face % 2 == 0 else D) + t * q * (D if face % 2 == 0 else L) * 0.97
                if face in (0, 1) and 2 <= j <= 3 and 2 <= i <= 5: continue
                if face == 3 and j < 4 and 3 <= i <= 4: continue
                w.part = "great house"; ok(p) and w.plate(p, n, U, ((D if face % 2 == 0 else L) / 4 * 0.88, 14, 50), leaf_ if (j + i) % 2 else second)
    for face, n, t, hw in ((0, -X, G, D), (1, G, X, L)):            # the window
        c0 = at(hx, hy + 26 + 137, hz) + n * ((L if face == 0 else D) + 14)
        for s in (-1, 1): w.part = "small window"; w.plate(c0 + t * s * hw * 0.5, n, U, (16, 12, 122), subject); w.plate(c0 + U * s * 60, n, t, (16, 12, hw * 0.94), subject)
        w.plate(c0, n, U, (10, 10, 104), subject)
    for j in range(5):                                           # and a thatched roof
        for i in range(8):
            for s in (-1, 1):
                u = (j + 0.5) / 5; p = at(hx + s * (L + 50) * (1 - u), hy + H + 14 + 210 * u, hz + (D + 40) * (-1 + (i + 0.5) / 4)); w.part = "great roof"; ok(p) and w.plate(p, W.unit(X * s * 0.66 + U * 0.75), W.unit(U * 0.66 - X * s * 0.75), (66, 14, 58), subject)
    for k in range(4): p = at(hx + 60, hy + H + 200 + 34 * k, hz - 120); w.part = "small chimney"; [w.plate(p + v * 26, v, U, (50, 11, 30), second) for v in (X, -X, G, -G) if ok(p)]
    for m, (rx, rz) in enumerate(((560, -420), (330, -560), (120, -690))):      # they did not stop for their hats
        g = at(rx, land(rx, rz) - 10, rz); person(g + U * 150, W.unit(U - X * 0.25), W.unit(-X * 0.9 - G * 0.4), 0.95, (((-90, 170, 20), (-80, 260, 40)), ((90, 170, 20), (80, 260, 40))), (((-34, -46, 74), (-34, -130, 50)), ((34, -70, -30), (34, -96, -110))), leaf_, 0, leaf_, subject, second, "small robbers")
    for i in range(96):                                          # and all the rest is wood
        a = math.radians(-160 + 140 * 0) + math.tau * (i / 96) ; r_ = 600 + 330 * ((i * 0.618) % 1); x, zz = r_ * math.cos(a), r_ * math.sin(a) * 0.86
        if abs(x - hx) < 330 and abs(zz - hz) < 360 or x > 200 and zz > 200 or x < -160 and 60 < zz < 640 or zz > 560 and abs(x) < 420: continue
        b = at(x, land(x, zz) - 20, zz); ok(b) and pine(b, U, X, 300 + 250 * ((i * 0.381) % 1), 74, i, leaf_, second)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great donkey", "great dog", "great cat", "great cockerel", "small window")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(620, -60, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-120, 820, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-560, -240, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Nobodyaskedforanother", "membrane": "Blowintothisend", "cytoplasm": ("Walkies", "even"), "sky": "Catwatch"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Owl", "Space"), ("Duskbat", "Charge"), ("Hedgehog", "Mass"), ("Mouse", "Time"), ("Hare", "Time"), ("Beetle", "Mass"))]
HIVES = []
