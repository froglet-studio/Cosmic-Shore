"""It is Halloween, and all of the trees have come to the door. Some of them have got a sheet over them with holes in it, and one has got a pointed hat. They have got buckets. There are pumpkins with a light in going right round the core and up the path. There is a lady at the front door with a bowl.

She has only got apples.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "trickwood"
SEED = 5787
NAME = "What Have You All Come As"
DESCRIPTION = "There is a knock. And it is not where the knocker is, it is about twelve foot up. And she says, just a minute. And she opens it, and there is the wood. The entire wood is there. It is all the way down the path and out of the gate and round by the bus stop. And they do not say anything, they just creak. And she says, oh, now then, are you not frightening. And they are so pleased. They have been working on it since August. There is a beech who has got a sheet on, and it is a very good sheet, and it says property of the hospital. There is an ash with a hat. And there are three little hollies who have come as each other. And she says, and what have you come as, dear. To the big one. It is an elm, it is all bare, it has got its arms right up, and it has got an owl. It has not got anything on. And nobody knows where to look. And it says, I have not come as anything. I just thought that I would see if anybody was in. And she says, well, you had better have two. And she looks in the bowl. And they all look in the bowl. It is apples. Fly up the path, right round the light, between the pumpkins, and say thank you anyway."
ORIGIN = {
    "maker": "a flora has not got anything on and nobody knows where to look",
    "today": "three little ones have come as each other",
    "needs": "she had better have two and they all look in the bowl",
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
    Y = -345; n = 78
    for z in range(5):                                          # the path
        r_ = 566 + 88 * z
        for i in range(n): a = math.tau * i / n; o = ring(a); w.part = "great path"; w.plate(o * r_ + U * Y, W.unit(U + 0.06 * o * math.sin(7 * i)), np.cross(U, o), (80, 3, math.tau * r_ / n * 0.90), second)
    def pumpkin(c, f, R, i):                                      # with a light in
        sd = np.cross(U, f); m = 12
        for k in range(m):
            v = math.tau * (k + 0.5) / m; d = f * math.cos(v) + sd * math.sin(v)
            for y, (h, rr) in enumerate(((-0.52, 0.80), (0.0, 1.0), (0.52, 0.80))):
                if math.cos(v) > 0.60 and y == 1 and abs(math.sin(v)) > 0.2: w.part = "great eyes with a light in"; w.plate(c + d * R * 0.98 + U * (h * R + R * 0.72), d, W.unit(U + 0.5 * sd * math.sin(v)), (R * 0.30, 9, R * 0.36), leaf_); continue
                w.part = "great pumpkins"; w.plate(c + d * R * rr + U * (h * R * 0.92 + R * 0.72), W.unit(d + U * h * 0.9), W.unit(U - d * h * 0.9), (math.tau * R * rr / m * 0.90, 8, R * 0.52), subject)
        w.part = "great grins"; [w.plate(c + f * R * 1.10 + sd * R * 0.20 * x + U * (R * (0.44 + 0.05 * x * x)), f, sd, (R * 0.13, 9, R * 0.17), leaf_) for x in (-2, -1, 0, 1, 2)]; w.part = "great stalks"; w.rod([c + U * R * 1.36, c + U * R * 1.72 + sd * R * 0.2], R * 0.2, R * 0.2, 24, second)
    for i in range(25):
        a = F + 0.24 + (math.tau - 0.48) * i / 24; o = ring(a); pumpkin(o * (636 if i % 2 else 610) + U * (Y + 4), o, 42 + 7 * math.sin(3 * i), i)
    pumpkin(ring(F - 0.26) * 770 + U * (Y + 4), W.unit(0.95 * G - 0.45 * X), 84, 0)
    def ghost(c, f, H, i):                                         # a sheet, with holes in it
        sd = np.cross(U, f); R = H * 0.23; N = 14
        for y in range(7):
            t = (y + 0.5) / 7; r_ = R * (1.12 - 0.42 * t) if t < 0.72 else R * (0.82 * math.sqrt(max(0.05, 1 - ((t - 0.70) / 0.34) ** 2)))
            for k in range(N):
                v = math.tau * k / N; d = f * math.cos(v) + sd * math.sin(v); fold = 1 + 0.10 * (k % 2) * (1 - t); w.part = "great sheets"
                if y == 5 and math.cos(v) > 0.7 and k in (1, 13): w.plate(c + d * r_ * 1.1 + U * H * t, d, U, (H * 0.075, 9, H * 0.12), second); continue
                w.plate(c + d * r_ * fold + U * H * t, W.unit(d + 0.25 * U * (1 if t < 0.7 else 2.4)), W.unit(U - 0.25 * d), (math.tau * r_ / N * 0.94, 6, H / 7 * 0.98), leaf_)
        for z in (-1, 1): p = c + sd * z * R * 1.15 + f * 14 + U * H * 0.52; w.part = "great buckets"; z > 0 and [w.plate(p + ring(m) * 17 + f * 24 - U * 24, W.unit(ring(m) - 0.2 * U), U, (16, 6, 34), subject) for m in [math.tau * j / 7 for j in range(7)]]
    st = (((-0.18, -1, 0), (0, -1, 0)), ((0.18, -1, 0), (0, -1, 0))); boo = (((-0.8, 0.4, 0.4), (-0.1, 0.9, 0.5)), ((0.8, 0.4, 0.4), (0.1, 0.9, 0.5))); hold = (((-0.35, -0.8, 0.4), (0.2, 0.1, 1)), ((0.35, -0.8, 0.4), (-0.2, 0.1, 1))); door = F - 0.62
    k = 0
    for row in range(2):                                          # the entire wood
        m = (15, 18)[row]
        for i in range(m):
            a = F + 0.92 + (math.tau - 2.10) * i / (m - 1); o = ring(a); r_ = 745 + 150 * row; c = o * r_ + U * (Y + 5); f = -np.cross(U, o); f = W.unit(f + 0.6 * o * (1 if row == 0 else -0.4)); k += 1
            if (i + row) % 3 == 0: ghost(c, f, 215 + 45 * math.sin(3 * i), i)
            else:
                q = 1.0 + 0.30 * ((i * 0.7549 + row * 0.3) % 1); t, s_ = tman(c, f, q, boo if i % 2 else hold, st, (0.03, 0.05 * math.sin(i)), subject if i % 2 else second, leaf_ if (i + row) % 3 == 1 else subject, (i + row) % 3, "great ones at the back", None)
                if i % 4 == 1:
                    w.part = "great pointed hats"; [w.plate(t + U * (44 * q + 34) + ring(m_) * 34, W.unit(U + 0.2 * ring(m_)), ring(m_), (24, 6, 34), second) for m_ in [math.tau * j / 9 for j in range(9)]]; [w.plate(t + U * (44 * q + 52 + 26 * y) + ring(m_) * (22 - 6 * y), W.unit(ring(m_) + 0.35 * U), U, (20 - 5 * y, 6, 27), second) for y in range(3) for m_ in [math.tau * j / 6 for j in range(6)]]
    ghost(ring(F + 0.36) * 790 + U * (Y + 5), W.unit(0.62 * X + 0.75 * G), 300, 1)
    c = ring(F + 0.68) * 790 + U * (Y + 5); f = W.unit(ring(F + 0.68) + 0.6 * X); t, s_ = tman(c, f, 1.95, (((-0.8, 0.7, 0.2), (-0.25, 1, 0.3)), ((0.8, 0.7, 0.2), (0.25, 1, 0.3))), st, (0, 0), subject, subject, 9, "great elm that has not come as anything", None); sd = np.cross(U, f)
    for j in range(9): v = -1.25 + 2.5 * j / 8; d = W.unit(sd * math.sin(v) + U * math.cos(v)); w.part = "great elm that has not come as anything"; b_ = s_ + U * 40; w.rod([b_, b_ + d * 84 + f * 10, b_ + d * 150 + U * 20], 12, 12, 40, subject); [w.rod([b_ + d * 92, b_ + d * 92 + W.unit(d + np.cross(f, d) * z * 0.9) * 58], 7, 7, 32, subject) for z in (-1, 1)]
    o = ring(door); f = W.unit(-X * (1 if (o @ X) > 0 else -1) * 0.8 + G * 0.6); sd = np.cross(U, f); c = o * 800 + U * (Y + 4)      # the front door
    for x in range(5):
        for y in range(9): 
            if x in (1, 2, 3) and y < 6: continue
            w.part = "great house"; w.plate(c + sd * (x - 2) * 48 + U * (22 + 42 * y), f, U, (45, 11, 39), leaf_ if (x + y) % 2 else second)
    for y in range(5): w.part = "great front door"; w.plate(c + sd * 78 + f * 62 + U * (28 + 48 * y), sd, U, (118, 10, 45), subject)
    ld = ["...hhhh...","..hhhhhh..","..hffffh..","..fxffxf..","...ffff...","...ffff...","..aaaaaa..",".aaaaaaaa.",".aabbbbaa.",".ffbbbbff.",".kkkkkkkk.","..kkkkkk..","...bbbb...","..aabbaa..","..aabbaa..","..aaaaaa..","...f..f...","..ss..ss.."]; cut(ld, c + f * 18 + U * 6, sd, U, 13, dict(h=leaf_, f=leaf_, x=second, a=subject, b=leaf_, k=second, s=second), "great lady with a bowl", 34)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great pumpkins", "great sheets", "great lady with a bowl", "great elm that has not come as anything")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Conjuror", "membrane": "Dollshouse", "cytoplasm": ("Hallowseve", "even"), "sky": "Presentforyou"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Ivy", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Duskbat", "Charge"), ("Owl", "Space"), ("Lycosa", "Mass"), ("Moth", "Time"), ("Mouse", "Mass"), ("Beetle", "Space"))]
HIVES = []
