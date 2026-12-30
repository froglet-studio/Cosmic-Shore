"""A hairdresser, and it is all trees. They are sitting in a ring round the core in big chairs, and there is a dryer over the top of every one, like half an egg on a stick. Some of them have got rollers in. There are mirrors with bulbs round them. There is somebody on a stool with a very large pair of scissors.

There is a lot on the floor.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "permwood"
SEED = 5816
NAME = "Going Anywhere Nice for the Winter"
DESCRIPTION = "Just a trim, she said. And that was in the spring. And she is a weeping willow. And they have got her in the chair and they have put a thing round her neck and they have swept up nine times and you can not tell. And there is a hawthorn next to her having a perm. She has been under there for an hour, she can not hear a word, she shouts. And there is a yew, he comes in every Friday, he is having a peacock. It is always a peacock. And he says, going anywhere nice for the winter. And there is a sort of a silence. Because they are trees. And the swallow, she is doing the sweeping, she says, I am. And there is an old oak in the corner, they have taken his hat off, and there is nothing there. There are just four leaves and they have gone a bit brown. And he says, the usual. And they get the little mirror, and they hold it up at the back. And he looks at it for ages. And he says, lovely. Fly round behind the mirrors, right round the light, in under the dryers, and mind the wet bit."
ORIGIN = {
    "maker": "he says going anywhere nice for the winter and there is a sort of a silence",
    "today": "there are just four leaves and the flora says the usual",
    "needs": "a flora who is having a perm can not hear and it shouts",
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
    Y = -345; n = 56
    for z in range(5):                                          # a floor in squares
        r_ = 556 + 88 * z
        for i in range(n): a = math.tau * i / n; o = ring(a); w.part = "great floor"; w.plate(o * r_ + U * Y, U, np.cross(U, o), (82, 4, math.tau * r_ / n * 0.93), second)
    sit = (((-0.28, -0.05, 1), (0, -1, 0.1)), ((0.28, -0.05, 1), (0, -1, 0.1))); ar = (((-0.75, -0.7, 0.35), (0.1, -0.05, 1)), ((0.75, -0.7, 0.35), (-0.1, -0.05, 1)))
    def client(a, r_, q, i, f, dry=True, mirror=True):
        o = ring(a); f = W.unit(f - U * (f @ U)); sd = np.cross(U, f); c = o * r_ + U * (Y + 6); w.part = "great chairs"; at_ = lambda x, y, z: c + (sd * x + U * y + f * z) * q
        [w.plate(at_(x * 38, 55, 4), U, f, (36 * q, 22 * q, 84 * q), second) for x in (-0.5, 0.5)]; [w.plate(at_(x * 38, 108, -42), f, U, (36 * q, 16 * q, 92 * q), second) for x in (-0.5, 0.5)]; w.rod([at_(0, 2, 0), at_(0, 44, 0)], 24 * q, 24 * q, 24, leaf_); [w.plate(at_(0, 5, 0) + ring(v) * 34 * q, U, ring(v), (36 * q, 9 * q, 40 * q), leaf_) for v in np.arange(6) * math.tau / 6]
        for z in (-1, 1): w.rod([at_(z * 50, 92, -34), at_(z * 50, 92, 40), at_(z * 50, 56, 44)], 13 * q, 13 * q, 32, leaf_)
        t, s_ = tman(c + (U * 10 - f * 6) * q, f, q, ar, sit, (0, 0), subject, leaf_, 9, "great customers", None)
        w.part = "great capes"                                    # they have put a thing round her neck
        for y in range(4):
            r2 = (24, 40, 56, 68)[y] * q
            for k in range(10): v = math.tau * (k + 0.5 * (y % 2)) / 10; d = sd * math.cos(v) + f * 0.80 * math.sin(v); dd = W.unit(d); (f @ dd > -0.6 or y == 0) and w.plate(s_ + U * (6 - 23 * y) * q + d * r2, W.unit(dd + 0.55 * U), W.unit(U - 0.55 * dd), (math.tau * r2 * 0.9 / 10 * 0.92, 7, 27 * q), second)
        h = t + U * 38 * q; k_ = i % 3
        if k_ == 0:                                             # rollers
            for j, e in enumerate(W.fibonacci(24)):
                d = np.asarray(e)
                if d[1] < -0.72 or d @ f > 0.80: continue
                g = T.round_about(d, 1.0); w.part = "great rollers"; [w.plate(h + d * 47 * q + (d * math.cos(m) + np.cross(g, d) * math.sin(m)) * 10 * q, d * math.cos(m) + np.cross(g, d) * math.sin(m), g, (14 * q, 6, 27 * q), leaf_ if j % 2 else subject) for m in (0, 2.09, 4.19)]
        elif k_ == 1:                                           # a weeping one
            for j in range(16):
                v = math.tau * j / 16; d = sd * math.cos(v) + f * math.sin(v)
                if d @ f > 0.80: continue
                w.part = "great long hair"; w.rod([h + U * 40 * q + d * 12 * q, h + U * 34 * q + d * 46 * q, h - U * 14 * q + d * 62 * q, h - U * 66 * q + d * 66 * q, h - U * (110 + 22 * (j % 3)) * q + d * 62 * q], 19 * q, 7, 32 * q, leaf_)
        else: crown([(h, 44 * q), (h + (U * 36 + sd * 26) * q, 30 * q), (h + (U * 40 - sd * 24) * q, 32 * q), (h + (U * 8 + sd * 44) * q, 28 * q), (h + (U * 8 - sd * 44) * q, 28 * q)], 230, (24 * q, 6, 25 * q), leaf_, "great curls")
        w.part = "great eyes and mouths"; [w.plate(h + (f * 62 + sd * z * 19 + U * 7) * q, f, U, (12 * q, 11, 19 * q), second) for z in (-1, 1)]; w.plate(h + (f * 63 - U * 18) * q, f, sd, (10 * q, 11, 28 * q), subject); [w.plate(h + (f * 50 + sd * (x - 1) * 23 + U * (20 * y - 6)) * q, f, U, (19 * q, 7, 22 * q), leaf_) for x in range(3) for y in range(2)] if k_ else None
        if dry:                                                 # half an egg on a stick
            hd = h + (U * 26 - f * 6) * q; R = 88 * q; w.part = "great dryers"
            for y in range(4):
                th = (0.20, 0.60, 1.00, 1.38)[y]; m = (5, 10, 13, 15)[y]
                for k in range(m): v = math.tau * k / m + 0.2; d = (sd * math.cos(v) + f * math.sin(v)) * math.sin(th) + U * math.cos(th); w.plate(hd + d * R, d, W.unit(U - d * (U @ d) + 0.001 * sd), (math.tau * R * math.sin(th) / m * 0.94, 7, R * 0.37), subject)
            w.part = "great stands"; w.rod([hd - f * R * 1.02 - U * 6, c - f * 118 * q + U * 130 * q, c - f * 118 * q + U * 8], 14 * q, 14 * q, 50, leaf_)
        if mirror:
            m = c - f * 175 * q + U * 178 * q; w.part = "great mirrors"; m = o * min(960, np.linalg.norm(m - U * (m @ U))) + U * (m @ U) if (f @ o) < 0 else m; fr = [(x, y) for x in range(-2, 3) for y in range(-2, 3) if max(abs(x), abs(y)) == 2]
            [w.plate(m + (sd * x * 37 + U * y * 46) * q, f, U, (35 * q, 11, 44 * q), second) for x, y in fr]; w.part = "great bulbs"; [w.plate(m + (sd * x * 37 + U * y * 46) * q + f * 16 + (sd * math.cos(v) + U * math.sin(v)) * 7 * q, W.unit(f + 0.6 * (sd * math.cos(v) + U * math.sin(v))), U, (13 * q, 7, 13 * q), leaf_) for x, y in fr for v in (0.5, 2.6, 4.7)]
        return c, f, sd, h
    tc = lambda a, r_: P(30, 20, 1095) - ring(a) * r_
    c, f, sd, h = client(F + 0.50, 800, 1.40, 1, tc(F + 0.50, 800) - 150 * X, False, False); client(F - 0.46, 800, 1.14, 0, tc(F - 0.46, 800) + 200 * X, True, False)
    for i in range(8): a = F + 1.10 + (math.tau - 2.2) * i / 7; client(a, 700, 1.0, i, ring(a), True, False)
    for i in range(9):                                           # a mirror behind each of them
        a = F + 1.10 + (math.tau - 2.2) * (i - 0.5) / 7; o = ring(a); sd = np.cross(U, o); m = o * 575 + U * (Y + 190); fr = [(x, y) for x in range(-2, 3) for y in range(-2, 3) if max(abs(x), abs(y)) == 2]; w.part = "great mirrors"; [w.plate(m + sd * x * 32 + U * y * 42, o, U, (30, 11, 40), second) for x, y in fr]; w.part = "great bulbs"; [w.plate(m + sd * x * 32 + U * y * 42 + o * 16 + (sd * math.cos(v) + U * math.sin(v)) * 7, W.unit(o + 0.6 * (sd * math.cos(v) + U * math.sin(v))), U, (13, 7, 13), leaf_) for x, y in fr for v in (0.5, 2.6, 4.7)]
    MN = ["..hhhh......","..hhhhh.....","..hffff.....","...fxfx.....","...ffff.....","..aaaaaa....",".aaaaaaaaaff",".aaaaaa.....","..aaaaa.....","..aaaaa.....","..bbbbb.....","..bb.bb.....","..bb.bb.....","..ss.ss.....","..tttttt....","...t..t.....","...t..t.....","..tt..tt...."]; e = ring(F + 0.17) * 850 + U * (Y + 6); cut(MN, e, -X, U, 14.5, dict(h=second, f=leaf_, x=second, a=subject, b=second, s=leaf_, t=leaf_), "great man with the scissors", 32); g = e - X * 92 + U * 170
    w.part = "great scissors"; [w.rod([g + X * 10 + U * z * -26, g - X * 46 + U * z * 4, g - X * 128 + U * z * 34], 15, 9, 40, leaf_) for z in (-1, 1)]; [w.plate(g + X * 26 - U * z * 30 + (X * math.cos(v) + U * math.sin(v)) * 16, G, X * -math.sin(v) + U * math.cos(v), (9, 9, 18), subject) for z in (-1, 1) for v in np.arange(6) * math.tau / 6]
    for i in range(130): a = i * W.GOLDEN; r_ = 640 + 270 * math.sqrt((i * 0.7549) % 1); p = ring(a) * r_ + U * (Y + 14); w.part = "great lot on the floor"; w.plate(p, W.unit(U + 0.3 * ring(3 * i)), ring(1.7 * i), (12, 5, 40), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great eyes and mouths", "great customers", "great dryers", "great capes", "great mirrors")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Barberschair", "membrane": "Palazzo", "cytoplasm": ("Shaving", "even"), "sky": "Pencil"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Space"), ("Moth", "Charge"), ("Beetle", "Mass"), ("Mouse", "Time"), ("Hedgehog", "Mass"), ("Bee", "Space"))]
HIVES = []
