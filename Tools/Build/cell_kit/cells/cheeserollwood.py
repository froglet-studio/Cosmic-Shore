"""The cheese rolling. Somebody lets a big round cheese go at the top of a very steep hill, and everybody runs down after it, and nobody has ever caught it. The hill here goes round and round the core, so it is a long one. There are nine trees after it, and only two of them are still on their feet.

The cheese is winning.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "cheeserollwood"
SEED = 5878
NAME = "You Can Get One of Those in a Shop"
DESCRIPTION = "Now, it is a hill. It is more of a wall. And there is a man at the top with a hat on, and he has got a cheese, and he says, three to be ready. And off it goes. And they all go. And you have got to understand that you can not run down it, nobody has ever run down it, you do one step and then it is up to the hill. And there is a birch going past on his ear. And there is a big old elm, he did it in the spring of fifty two, he said never again, and there he goes, there are his roots, there is his head, there are his roots. And the cheese is not even looking. It went over a wall one year and it got a policeman. And the first one down gets it. That is the prize, you get the cheese. And you say, but it has been down a hill. And they say, yes. And it is a double Gloucester. And they have got ambulances at the bottom with the doors open, all in a nice row. And there is a mouse, there is one mouse at the bottom, who has just sat down with a napkin, he had not thought about the speed. Fly in at the top and lean back, down and round the light, all the way round, and for goodness sake do not try and stop it."
ORIGIN = {
    "maker": "the flora does one step and after that it is up to the hill",
    "today": "there is one mouse at the bottom with a napkin and he had not thought about the speed",
    "needs": "there are his roots and there is his head and there are his roots",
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
    def tman(p, f, q, arms, legs, lean, dt, dc, kind, tag, feet=None):   # a tree that is standing about like a person
        f = W.unit(f - U * (f @ U)); sd = np.cross(U, f); g = lambda v: sd * v[0] + U * v[1] + f * v[2]; hip = p + U * 66 * q; up = W.unit(U + f * lean[0] + sd * lean[1]); w.part = tag
        for z, (k_, d_) in zip((-1, 1), legs):
            a_ = hip + sd * z * 15 * q; b_ = a_ + W.unit(g(k_)) * 34 * q; c_ = b_ + W.unit(g(d_)) * 34 * q; w.rod([a_, b_], 15 * q, 15 * q, 40 * q, dt); w.rod([b_, c_], 13 * q, 13 * q, 40 * q, dt); w.plate(c_ + f * 10 * q, U, f, (17 * q, 9 * q, 36 * q), feet if feet is not None else dt)
        t = hip + up * 86 * q; T.stem(w, [hip - up * 8 * q, hip + up * 40 * q, t], lambda u: (22 - 5 * u) * q, 7, 30 * q, dt, thick=8 * min(1, q))
        s_ = hip + up * 62 * q
        for z, (k_, d_) in zip((-1, 1), arms): a_ = s_ + sd * z * 17 * q; b_ = a_ + W.unit(g(k_)) * 44 * q; c_ = b_ + W.unit(g(d_)) * 44 * q; w.part = tag; w.rod([a_, b_], 11 * q, 11 * q, 50 * q, dt); w.rod([b_, c_], 10 * q, 10 * q, 50 * q, dt); [w.rod([c_, c_ + W.unit(g(d_) + sd * 0.5 * h) * 17 * q], 5 * q, 5 * q, 20 * q, dt) for h in (-1, 0, 1)]
        w.part = tag + " leaves"
        if kind == 0:
            for j, e in enumerate(W.fibonacci(26)): d = np.asarray(e); h = t + up * 38 * q + d * 54 * q; ok(h) and w.plate(h, d, T.round_about(d, j), (34 * q, 6, 38 * q), dc)
        elif kind == 1:
            for k in range(5):
                R_ = (62 - 11 * k) * q; h0 = t + up * (6 + 24 * k) * q
                for j in range(8): v = math.tau * (j + 0.5 * (k % 2)) / 8; d = sd * math.cos(v) + f * math.sin(v); h = h0 + d * R_ * 0.6; ok(h) and w.plate(h, W.unit(up + d * 0.6), W.unit(d - up * 0.6), (R_ * 0.52, 6, R_ * 0.85), dc)
        else:
            for j, e in enumerate(W.fibonacci(30)): d = np.asarray(e); h = t + up * 58 * q + (d + up * (d @ up) * 0.75) * 40 * q; ok(h) and w.plate(h, d, T.round_about(d, j), (26 * q, 6, 34 * q), dc)
        return t, s_
    TT = math.tau * 1.42; pa = lambda t: F - 0.98 + TT * t; hy = lambda t: 285 - 640 * t ** 0.92; R = 735      # the hill, and it goes round and down
    for k in range(112):
        t = (k + 0.5) / 112; a = pa(t); o = ring(a); g = np.cross(U, o); dy = (hy(t + 0.005) - hy(t - 0.005)) / (TT * 0.01 * R); d = W.unit(g + U * dy); w.part = "great hill"
        for z in range(-2, 3): p = o * (R + 62 * z) + U * (hy(t) - 10 + 9 * math.sin(k * 0.9 + 2 * z)); ok(p) and w.plate(p, W.unit(np.cross(d, o)) * (1 if np.cross(d, o) @ U > 0 else -1), d, (58, 5, TT * R / 112 * 0.92), second if (k + z) % 9 else leaf_)
        if k % 4 == 0:
            for z in (-1, 1): b = o * (R + 160 * z) + U * hy(t); w.part = "great fence"; ok(b) and w.rod([b - U * 10, b + U * 44], 9, 9, 40, leaf_)
        if k % 2: b = o * (R + 160) + U * (hy(t) + 36); w.part = "great fence"; ok(b) and w.plate(b, o, d, (8, 6, TT * (R + 160) / 112 * 1.7), leaf_)
    def frame(t): a = pa(t); o = ring(a); g = np.cross(U, o); dy = (hy(t + 0.005) - hy(t - 0.005)) / (TT * 0.01 * R); d = W.unit(g + U * dy); return o, d, W.unit(np.cross(o, d)) * (1 if np.cross(o, d) @ U > 0 else -1)
    o, d, n = frame(0.80); c = o * (R + 10) + U * (hy(0.80) + 142) ; Rc = 116                      # the cheese
    for k in range(26):
        v = math.tau * k / 26; h = d * math.cos(v) + n * math.sin(v); t_ = n * math.cos(v) - d * math.sin(v); w.part = "great cheese"; w.plate(c + h * Rc, h, t_, (76, 9, math.tau * Rc / 26 * 0.93), subject)
    for z in (-1, 1):
        for r_, m in ((94, 20), (62, 13), (30, 7)): [w.plate(c + o * z * 40 + (d * math.cos(v) + n * math.sin(v)) * r_, o * z, d * math.cos(v) + n * math.sin(v), (math.tau * r_ / m * 0.9, 8, 28), subject if (int(v * 9) + m) % 4 else leaf_) for v in np.arange(m) * math.tau / m]
    for k in range(9): p = c - d * (150 + 30 * k) + n * (30 * math.sin(2.2 * k)) + o * 30 * math.cos(3 * k); w.part = "great dust"; ok(p) and w.plate(p, o, d, (20 - k, 8, 24), leaf_)
    LG = (((-0.35, -0.7, 0.7), (0, -1, -0.5)), ((0.3, -0.8, -0.6), (0, -0.5, -1))); AR = (((-0.8, 0.6, 0.2), (-0.5, 0.9, 0.2)), ((0.8, 0.5, 0.2), (0.6, 0.9, 0)))
    def roller(t, z, q, turn, kind, i):                             # there are his roots, there is his head
        o, d, n = frame(t); s = o; ct, st = math.cos(turn), math.sin(turn); u_ = n * ct + d * st; f_ = d * ct - n * st; c = o * (R + z) + U * hy(t) + n * (112 * q if abs(turn) > 0.4 else 84 * q); w.part = "great trees going down"; T.stem(w, [c - u_ * 36 * q, c + u_ * 4 * q, c + u_ * 46 * q], lambda t: (23 - 4 * t) * q, 7, 34 * q, subject, thick=6)
        for y in (-1, 1): a0 = c - u_ * 34 * q + s * 14 * q * y; w.rod([a0, a0 - u_ * 34 * q + f_ * 26 * y * q + s * 9 * y * q, a0 - u_ * 58 * q + f_ * (14 * y - 22) * q + s * 14 * y * q], 14 * q, 14 * q, 44 * q, subject); b0 = c + u_ * 26 * q + s * 17 * q * y; w.rod([b0, b0 + s * 40 * y * q + u_ * 20 * q, b0 + s * 58 * y * q + u_ * 58 * q + f_ * 12 * q], 10 * q, 10 * q, 44 * q, subject)
        h_ = c + u_ * 98 * q; w.part = "great heads of the trees"; [w.plate(h_ + np.asarray(e) * 50 * q, np.asarray(e), T.round_about(np.asarray(e), 1), (33 * q, 6, 36 * q), leaf_ if i % 2 else second) for e in W.fibonacci(24) if ok(h_ + np.asarray(e) * 50 * q)]
    for i, (t, z, q, tn) in enumerate(((0.715, -40, 1.25, 0.25), (0.655, 50, 1.15, 2.2), (0.585, -30, 1.15, 3.3), (0.515, 60, 1.1, 1.2), (0.44, -40, 1.15, 4.4), (0.37, 40, 1.1, 2.8), (0.30, -30, 1.1, 5.2), (0.235, 40, 1.15, 0.3), (0.165, -20, 1.2, 1.8))): roller(t, z, q, tn, 0, i)
    MA = ["...hhhhh...","...hhhhh...",".hhhhhhhhh.","...fffff...","...fxfxf...","...fffff...","...fmmmf...","....fff....",".aaaaaaaaa.","aaaalllaaaa","aa.alllaaaa","aa.alllaaff","ff.alllaa..","...bbbbb...","...bbbbb...","...bb.bb...","...bb.bb...","...bb.bb...","..sss.sss.."]; o, d, n = frame(0.055); cut(MA, o * R + U * (hy(0.055) + 6), d - U * (d @ U), U, 12, dict(h=leaf_, f=second, x=leaf_, m=leaf_, a=subject, l=leaf_, b=second, s=leaf_), "great man at the top", 36)
    MO = ["..ee....ee.","..eee..eee.","..eekkkkee.","...kxkkxk..","...kkkkkk..","....knnk...","...wwwwww..","..kkwwwwkk.","..kkkwwkkk.","..kkkkkkkk.","...kkkkkk.t","..ff.kk.fft"]; o, d, n = frame(0.965); cut(MO, o * R + U * (hy(0.965) + 6), np.cross(U, o), U, 13, dict(e=subject, k=leaf_, x=second, n=second, w=second, f=subject, t=leaf_), "great mouse with a napkin", 36)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great cheese", "great man at the top", "great mouse with a napkin", "great trees going down", "great heads of the trees", "great hill", "great fence")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Andtheyreoff", "membrane": "Notsomuchmustard", "cytoplasm": ("Petal", "even"), "sky": "Allinone"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Marram", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Kestrel", "Space"), ("Hare", "Mass"), ("Moth", "Charge"), ("Beetle", "Mass"), ("Swallow", "Space"))]
HIVES = []
