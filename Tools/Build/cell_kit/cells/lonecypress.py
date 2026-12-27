"""One tree on a rock in the sea. The wind has only ever come from the one side, so all of it goes the other way, in long flat shelves, right over the top of the core. The waves go round and round underneath. There is a wire holding it on, and nobody is supposed to mention the wire.

Everybody has got a photograph of it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "lonecypress"
SEED = 5782
NAME = "He Does Have Somebody Who Comes in on Thursdays"
DESCRIPTION = "There is a car park. It has got a number on it, it is number sixteen, and you get out and you say, ah. And there it is. All by itself on a rock with the sea going off all round it, and you go very quiet, and you think, look at that. Nobody ever helped it. It has been out there for two hundred and fifty years on its own with not one thing to hold on to, and you think about when you were moaning about the boiler. And you go home, and you do that, you ring your sister. And there is a wire. It is on the back. They put it in in 1948, there is a wire there and a wire there, and there is a bit of a wall, and there is a man called Keith who comes on a Thursday with a bucket. And they do not put that on the postcard. They have asked it. It said that it did not mind if people knew. It said, how did you think that I was doing it. You are looking at it from the car park. It is only by itself from the front. Fly in low over the water, right round the light, under the shelves and round to the back, where the wire is, and say hello to Keith."
ORIGIN = {
    "maker": "you think about when you were moaning about the boiler",
    "today": "a flora is only by itself from the front",
    "needs": "how did you think that I was doing it",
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
    F = math.pi / 2; n_ = 0
    def lift(p, lo=505.0):
        q = np.linalg.norm(p); return p * (lo / q) if q < lo else (p * (1085 / q) if q > 1085 else p)
    def turf(Y, r0, rows, step, dom, tag, n=104, thick=4):      # the ground, in rings, not quite flat
        for k in range(n):
            a = math.tau * k / n; o = ring(a); w.part = tag
            for z in range(rows): r_ = r0 + step * z; p = o * r_ + U * (Y + 4 * math.sin(7 * a + z)); ok(p) and w.plate(p, U, o, (math.tau * r_ / n * 0.94, thick, step * 0.92), dom)
    def bole(a, R, Y, H, rad, dom, tag, bend=0.0, thick=4, n=9, furrow=0.16):    # one trunk, standing on the ground
        o = ring(a); f = np.cross(U, o); b = o * R + U * (Y - 8); pts = [lift(b + U * H * t + f * bend * math.sin(3 * t) + o * bend * 0.4 * math.sin(5 * t)) for t in (0, 0.33, 0.67, 1.0)]
        w.part = tag; T.stem(w, pts, lambda t: rad * (1 - 0.38 * t) + rad * 0.55 * max(0, 0.12 - t) / 0.12, n, 46, dom, thick=thick, furrow=furrow); return pts
    def boughs(TA, tiers, R=775, w0=38, dom=None, tag="great boughs", thick=5):  # level boughs, going round to one side and to the other
        out = []
        for k, (y, rr, left, right) in enumerate(tiers):
            for z, sp in ((-1, left), (1, right)):
                if sp <= 0: continue
                f = lambda t, z=z, sp=sp, rr=rr, y=y, k=k: ring(TA + z * (0.08 + sp * t)) * (rr + (R - rr) * max(0, 1 - 4 * t) + 18 * math.sin(7 * t + k)) + U * (y + 50 * math.sin(math.pi * min(1, 1.3 * t)) - 40 * t * t + 14 * math.sin(10 * t + k))
                w.part = tag; T.stem(w, [ring(TA) * (R + 3) + U * (y - 70)] + [f((i + 1) / 12) for i in range(12)], lambda t: w0 * (1 - 0.6 * t), 7, 46, dom, thick=thick, furrow=0.12); out.append((f, z, sp, k))
        return out
    a0 = F + 0.62; o = ring(a0); f = np.cross(U, o); Y = -330
    for z in range(6):                                          # the sea, going round and round
        r_ = 545 + 82 * z; n = 72
        for i in range(n):
            a = math.tau * i / n; o_ = ring(a); g = np.cross(U, o_); ph = 7 * a - 1.1 * z; h = 26 * max(0, math.sin(ph)) ** 2 + 9 * math.sin(3 * a + z); s_ = (26 * 2 * max(0, math.sin(ph)) * math.cos(ph) * 7) / r_; p = o_ * r_ + U * (Y - 40 + h); w.part = "great sea"
            ok(p) and w.plate(p, W.unit(U - g * s_), W.unit(g + U * s_), (76, 2.4, math.tau * r_ / n * 0.90), leaf_)
            if math.sin(ph) > 0.93: w.part = "great white horses"; [w.plate(p + U * (17 + 9 * k) + g * (16 * k - 8), W.unit(U + g * (0.8 + 0.5 * k)), o_, (12, 6, 34), leaf_) for k in range(2)]
    c = o * 800 + U * (Y - 60); R = 150                              # one rock
    for y in range(9):
        t = y / 8; q = R * (1.12 - 0.50 * t ** 1.4); m = max(8, int(math.tau * q / 48)); hh = 40
        for i in range(m): v = math.tau * (i + 0.5 * (y % 2)) / m; d = o * math.cos(v) + f * math.sin(v); u = 1 + 0.17 * math.sin(3 * v + 0.8 * y) + 0.08 * math.sin(7 * v); w.part = "great rock"; p = c + d * q * u + U * (20 + hh * y); ok(p) and w.plate(p, W.unit(d + 0.35 * U + 0.3 * f * math.sin(5 * v + y)), W.unit(U - 0.35 * d), (math.tau * q / m * 1.02, 8, hh * 1.05), second)
    tp = c + U * (20 + 9 * 40 - 6); [w.plate(tp + (o * math.cos(2.4 * k) + f * math.sin(2.4 * k)) * 88 * math.sqrt((k + 0.5) / 12), U, ring(k), (42, 9, 44), second) for w.part in ("great rock",) for k in range(12)]
    lee = W.unit(-X * (1 if (ring(F + 0.6) @ X) > 0 else -1) - G * 0.10)                                             # and all of it goes the other way
    b = tp + U * 6; pth = [b - lee * 8, b + U * 80 + lee * 16, b + U * 170 + lee * 74, b + U * 250 + lee * 180]; w.part = "great cypress"; T.stem(w, pth, lambda t: 46 - 20 * t, 10, 32, second, furrow=0.16, thick=9)
    for k in range(5): v = 2.2 * k; d = o * math.cos(v) + f * math.sin(v); w.part = "great roots"; T.stem(w, [b + U * 20 + d * 30, b + d * 92 - U * 4, b + d * 118 - U * 86], lambda t: 17 - 8 * t, 5, 32, second, thick=6)
    for k in range(9):                                          # long flat shelves
        s = pth[1] + (pth[3] - pth[1]) * (0.12 + 0.88 * k / 8) + (U * 14 if k % 2 else 0); L = 520 + 75 * math.sin(2.3 * k) - 14 * k; dz = W.unit(np.cross(U, lee)); e = s + lee * L + U * (6 + 7 * k) + dz * (150 * math.sin(2.4 * k)); m = (s + e) / 2 + U * 40
        for q in (0, 1):
            if np.linalg.norm((m, e)[q]) < 545:
                if q: e = e * 545 / np.linalg.norm(e)
                else: m = m * 545 / np.linalg.norm(m)
        e = e * min(1, 960 / np.linalg.norm(e)); w.part = "great cypress"; T.stem(w, [s, m, e], lambda t: 21 - 14 * t, 6, 36, second, thick=6)
        for j in range(34):
            t = 0.22 + 0.86 * ((j + 0.5) / 34); q = s + (e - s) * t + U * (40 * math.sin(math.pi * min(1, t)) + 26) + dz * 84 * math.sin(2.4 * j) * math.sin(math.pi * min(0.97, 0.15 + 0.8 * t)) + U * 10 * math.sin(5 * j); w.part = "great flat shelves"
            if ok(q) and np.linalg.norm(q) > 505: w.plate(q, W.unit(U + 0.25 * dz * math.sin(3 * j)), W.unit(lee + 0.3 * dz * math.sin(2.4 * j) + 0.2 * U), (27, 9, 52), subject if j % 4 else leaf_)
    for z in (-1, 1):                                            # nobody is supposed to mention the wire
        s = pth[2]; e = c - lee * 128 + o * 74 * z + U * 210; w.part = "great wire"; w.rod([s, e], 7, 7, 40, leaf_); w.plate(e, U, lee, (26, 20, 26), subject)
    kt = ["....hhhh....","...hhhhhhh..","...ffff.....","...fxff.....","...ffff.....","....ff......","...aaaaa....","..aaaaaaa...","..aa.aaaaff.","..aa.aaa..w.","..ff.aaa.www","....bbbb.www","....bbbb.www","....bb.bb...","....bb.bb...","....bb.bb...","...ss.ss...."]; k0 = ring(F + 0.20) * 800 + U * (Y - 12); cut(kt, k0 + U * 34, X, U, 12.4, dict(h=subject, f=leaf_, x=second, a=subject, b=second, w=leaf_, s=second), "great Keith", 34); w.part = "great Keith his boat"
    for x in range(7): q = (x - 3) * 34; w.plate(k0 + X * q + U * (16 + 0.010 * q * q), U, X, (66 - 0.0035 * q * q, 9, 33), subject); [w.plate(k0 + X * q + G * z * (38 - 0.0022 * q * q) + U * (34 + 0.010 * q * q), G, X, (30, 8, 33), subject) for z in (-1, 1)]
    a = F - 0.46; o_ = ring(a); g = np.cross(U, o_); b = o_ * 800 + U * (Y - 50)                                      # and the car park
    for x in range(5):
        for z in range(2): w.part = "great car park"; w.plate(b + X * (x - 2) * 72 + G * (z - 0.5) * 78 + U * 62, U, X, (74, 13, 68), second)
    for x in (-2, 0, 2): [w.rod([b + X * x * 66 + G * z * 60 + U * 4, b + X * x * 66 + G * z * 60 + U * 54], 15, 15, 30, second) for z in (-1, 1)]
    pp = ["..hhh...","..fff...","..fff...",".aaaaacc","aaaaaacc",".aaa....",".aaa....",".bbb....",".b.b....",".b.b....",".s.s...."]
    for i in range(4): cut(pp, b + X * (i - 1.5) * 92 + U * 72 + G * 14 * (i % 2), X * (1 if i % 3 else -1), U, 11.5, dict(h=second, f=leaf_, a=(subject, leaf_)[i % 2], c=second, b=(leaf_, subject)[i % 2], s=second), "great people with cameras", 30)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great flat shelves", "great cypress", "great rock", "great wire", "great Keith")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Winchman", "membrane": "Oceanliner", "cytoplasm": ("Stiffbreeze", "even"), "sky": "Threehumps"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Charge"), ("Swallow", "Space"), ("Crab", "Mass"), ("Turtle", "Time"), ("Gecko", "Mass"), ("Heron", "Space"))]
HIVES = []
