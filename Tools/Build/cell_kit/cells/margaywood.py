"""A margay. She is a small cat with very big eyes and she comes down a tree head first, with her back feet on backwards. Nobody else can do that. The core is what she has seen.\n\nThis is a tamarin, and that is who she is coming down for, and it is his birthday.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "margaywood"
SEED = 6875
NAME = "She Comes Down Head First With Her Back Feet on Backwards"
DESCRIPTION = "There was a cat lived up a tree and she had been up it since the March. She had got feet that went right round. And she did not come down for anybody. And she could do voices. She could do a baby monkey, it was ever so good, it was for her dinner. And she had been doing it on the Thursday, she had sat there on the bough and she had gone, oh, oh, I am lost, where is my mum. And there was somebody had come. He was about as big as a glove. He had got a white moustache. And he had come right along to the end where it was thin, and he had said, do not cry, where did you see her last. And she had looked at him. And she had got her mouth open. And he had said, you can have mine. And he had said, I have got a gran as well, she does a thing with figs. And she did not know what to do with her face. And he had held out his hand. It was a very small one. And she had put her claws in. And she has got a chair there now, it is a big one. And every year when it is his birthday she comes down the front of the tree head first, with a cake on her tail, and they all scream. Fly in past the tail, down the front of the tree, between the paws, round the core, and mind the candles."
ORIGIN = {
    "maker": "And she could do voices",
    "today": "it was ever so good, it was for her dinner",
    "needs": "she does a thing with figs",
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
    def skin(fn, nx, ny, dom, tag, thick=9, keep=1096, gap=0.95):    # one grid of plates over a patch, s across -1 to 1, t along 0 to 1
        for i in range(nx):
            for j in range(ny):
                s, t = 2 * (i + 0.5) / nx - 1, (j + 0.5) / ny; p = fn(s, t); a_, b_ = fn(s - 1.0 / nx, t), fn(s + 1.0 / nx, t); c_, d_ = fn(s, t - 0.5 / ny), fn(s, t + 0.5 / ny); wd, ln = np.linalg.norm(b_ - a_), np.linalg.norm(d_ - c_)
                if wd < 9 or ln < 9 or np.linalg.norm(p) > keep or not ok(p): continue
                w.part = tag; w.plate(p, W.unit(np.cross(b_ - a_, d_ - c_)), W.unit(d_ - c_), (wd * gap, thick, ln * gap), dom)
    cams = (P(200, 880, 600), P(-560, 120, 900), P(480, -420, 900)); near = lambda p, m=180: min(np.linalg.norm(p - q) for q in cams) < m
    O8 = [W.unit(np.array((a, b, c), float)) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    def ball(c, r, dom, tag, th=0.18):                               # a small round thing, eight plates
        if not 440 + r < np.linalg.norm(c) < 1100 - r: return
        for d in O8: s_ = W.unit(np.cross(d, (0.3, 1.0, 0.2))); w.part = tag; w.plate(c + d * r * 0.86, d, s_, (r * 0.98, r * th, r * 0.98), dom)
    def arm(pts, step, wd, th, dom, tag, up=None, hold=170):         # a flat band along a line, up is which way it faces
        pp = W.resample([np.asarray(p, float) for p in pts], step); n = len(pp)
        for i in range(n - 1):
            c = (pp[i] + pp[i + 1]) / 2; f = W.unit(pp[i + 1] - pp[i]); L = np.linalg.norm(pp[i + 1] - pp[i])
            if L < 8 or near(c, hold) or not 450 < np.linalg.norm(c) < 1092: continue
            o = up(c) if callable(up) else (W.unit(c) if up is None else up); o = W.unit(o - f * (o @ f)); k = wd((i + 0.5) / n) if callable(wd) else wd
            w.part = tag; w.plate(c, o, f, (k, th, L * 0.96), dom(i) if callable(dom) else dom)
    AV = W.unit(G * 0.90 + U * 0.42); v1 = X; v2 = -np.cross(AV, v1); v2 = v2 if v2 @ U > 0 else -v2     # what looks at you, with the core in the middle
    vd = lambda a: v1 * math.cos(a) + v2 * math.sin(a)
    def pl(p, n, f, s_, dm, tag): w.part = tag; near(p, 215) or not 550 < np.linalg.norm(p) < 1088 or w.plate(p, n, f, s_, dm)
    def tube(B, N, R, M, dm, tag, th=11):
        for i in range(N):
            t = (i + 0.5) / N; p = B(t); f = W.unit(B(t + 0.004) - B(t - 0.004)); u = W.unit(np.cross(f, X * 0.3 + G)); s_ = np.cross(f, u); r = R(t); L = np.linalg.norm(B(t + 0.5 / N) - B(t - 0.5 / N))
            for q in range(M): b = math.tau * q / M; o = u * math.cos(b) + s_ * math.sin(b); pl(p + o * r, o, f, (math.tau * r / M * 0.92, th, L * 0.93), dm(t, q, i) if callable(dm) else dm, tag)
    def brk(fn, s=57, th=26, z0=-30, bend=0.00026, tagless=""):     # one great flat picture facing the eye, laid in bricks, and it bows back at the sides
        k = int(1060 // s)
        for i in range(-k, k + 1):
            for j in range(-k, k + 1):
                x, y = i * s, j * s; r = math.hypot(x, y)
                if not 500 < r < 1050: continue
                a = fn(x, y)
                if a: pl(v1 * x + v2 * y + AV * (z0 + (a[2] if len(a) > 2 else 0) - bend * x * x), W.unit(AV + v1 * x * bend * 2), v2, (s * 0.95, th, s * 0.95), a[0], a[1])
    def disc(c, r, n, dom, tag, s=44, th=20):                        # a round spot
        e_ = W.unit(np.cross(n, U)); f_ = np.cross(e_, n); k = int(r // s) + 1
        for i in range(-k, k + 1):
            for j in range(-k, k + 1): math.hypot(i * s, j * s) <= r and pl(c + e_ * i * s + f_ * j * s, n, f_, (s * 0.95, th, s * 0.95), dom, tag)
    def pet(d, A, R, z, W_, nx, ny, dm, tag, cup=0.0, th=12):       # one petal or leaf, out along d, facing A, R z and W_ go from the root to the tip
        sd = W.unit(np.cross(A, d)); fn = lambda s, t: d * R(t) + sd * s * W_(t) + A * (z(t) + cup * s * s)
        for i in range(nx):
            for j in range(ny):
                s, t = 2 * (i + 0.5) / nx - 1, (j + 0.5) / ny; p = fn(s, t); a_, b_ = fn(s - 1.0 / nx, t), fn(s + 1.0 / nx, t); c_, d_ = fn(s, t - 0.5 / ny), fn(s, t + 0.5 / ny); wd, ln = np.linalg.norm(b_ - a_), np.linalg.norm(d_ - c_)
                if wd > 10 and ln > 10: pl(p, W.unit(np.cross(b_ - a_, d_ - c_)), W.unit(d_ - c_), (wd * 0.94, th, ln * 0.94), dm(s, t, i, j) if callable(dm) else dm, tag)
    TR = lambda t: v1 * (800 + 40 * math.sin(3 * t)) + v2 * (-1000 + 2000 * t) - AV * 120; tube(TR, 26, lambda t: 128 - 26 * t, 10, lambda t, q, i: leaf_ if (q + i // 4) % 5 == 0 else second, "great tree", 12)
    LB = lambda t: v1 * (590 + 100 * math.sin(math.pi * t)) + v2 * (-150 + 850 * t) + AV * (230 - 80 * t)
    tube(LB, 17, lambda t: 78 + 52 * math.sin(math.pi * min(1, 0.15 + 0.85 * t)), 9, lambda t, q, i: subject if (q * 2 + i * 3) % 7 == 0 else leaf_, "great cat", 14)
    H = v1 * 660 - v2 * 300 + AV * 360; fc = W.unit(W.unit(P(30, 20, 1095)) - v1 * 0.20); fu = W.unit(v2 - fc * (v2 @ fc)); fx = np.cross(fu, fc); fx = fx if fx @ v1 > 0 else -fx      # and she comes down it head first
    for j in range(9):                                                # she is a small cat with very big eyes
        for i in range(11):
            x = (i - 5) * 62; y = (j - 4) * 62; ri = math.hypot(x / 335, y / 270)
            if ri > 1.02: continue
            ey = min(math.hypot(x - 145, y - 30), math.hypot(x + 145, y - 30)); dm = subject if ey < 104 else (second if (abs(x) < 70 and -170 < y < -90) or (y > 130 and i % 2 == 0) or (abs(x) > 260 and j % 2) else leaf_); pl(H + fx * x + fu * y + fc * (60 - 80 * ri * ri + (30 if ey < 104 else 0)), W.unit(fc + fx * 0.4 * x / 335 + fu * 0.4 * y / 270), fu, (59, 24, 59), dm, "great face")
    for sg in (-1, 1):
        pl(H + fx * sg * 145 + fu * 30 + fc * 134, fc, fu, (52, 24, 136), second, "great pupils"); [pl(H + fx * sg * (235 + 12 * h) + fu * (262 + 54 * h) + fc * 20, W.unit(fc + fx * sg * 0.3), fu, (150 - 44 * h, 24, 52), second if h != 1 else subject, "great face") for h in range(3)]
        [pl(H + fx * sg * (230 + 84 * h) - fu * (110 + 34 * q) + fc * 84, fc, fx * sg, (13, 14, 80), subject, "great whiskers") for h in range(2) for q in range(3)]
        AM = lambda t, sg=sg: LB(0.14) + v1 * sg * (110 + 250 * t) * (1 if sg < 0 else 0.7) - v2 * (20 + 330 * t) + AV * (30 - 100 * t); tube(AM, 7, lambda t: 44 - 6 * t, 6, lambda t, q, i: subject if (q + i) % 5 == 0 else leaf_, "great paws", 14); [pl(AM(1.0) - v2 * 40 + v1 * 44 * z, W.unit(AV - v2 * 0.3), v2, (40, 26, 62), second, "great paws") for z in (-1, 0, 1)]
        HL = lambda t, sg=sg: LB(0.93) + v1 * (sg * 150 * math.sin(math.pi * t * 0.6) + 60 * t) + v2 * 250 * t + AV * (40 * (1 - t)); tube(HL, 6, lambda t: 58 - 18 * t, 6, lambda t, q, i: subject if (q + i) % 4 == 0 else leaf_, "great paws", 14); [pl(HL(1.0) + v2 * 40 + v1 * 40 * z + AV * 30, W.unit(AV + v2 * 0.3), v2, (38, 26, 60), second, "great paws") for z in (-1, 0, 1)]
    TL = lambda t: LB(1.0) + v2 * (240 * math.sin(math.pi * t) - 90 * t) - v1 * (30 + 900 * t) + AV * (-60 * t); tube(TL, 17, lambda t: 40, 7, lambda t, q, i: second if i % 4 == 3 else (subject if (q + i) % 5 == 0 else leaf_), "great tail", 14); c = TL(1.0)      # with a cake on her tail
    for h in range(3): R = (150, 112, 74)[h]; m = (12, 9, 6)[h]; [pl(c + v2 * (50 + 74 * h) + (v1 * math.cos(b) + AV * math.sin(b)) * R, v1 * math.cos(b) + AV * math.sin(b), v2, (math.tau * R / m * 0.95, 22, 68), subject if h % 2 == 0 else leaf_, "great cake") for b in [math.tau * q / m for q in range(m)]]
    for q in range(3): pl(c + v2 * 270 + v1 * (q - 1) * 40, AV, v2, (14, 14, 60), second, "great cake"); pl(c + v2 * 322 + v1 * (q - 1) * 40, AV, v2, (24, 22, 32), subject, "great cake")
    for k in range(15):                                               # and the leaves
        t = 0.12 + 0.86 * k / 15; p = TR(t); a = 2.4 * k; d = W.unit(v1 * (0.55 + 0.4 * math.cos(a)) + AV * math.sin(a) + v2 * 0.35)
        if near(p + d * 330, 400): continue
        for i in range(5): u = (i + 0.5) / 5; w_ = 92 * math.sin(math.pi * (0.12 + 0.82 * u)); [pl(p + d * (130 + 260 * u) - v2 * 70 * u * u + W.unit(np.cross(d, v2)) * sg * w_ * 0.5, W.unit(v2 + d * 0.3), d, (w_ * 0.94, 11, 50), second if k % 2 else leaf_, "great leaves") for sg in (-1, 1)]
    TM = ["...kkkkkk.....", "..kkkkkkkk....", "..kkwwwwkk....", "..kwxwwxwk....", "..kwwppwwk....", "wwwwwwwwwwww..", "w..wwwwww..w..", "w...kkkk...w..", "...kkkkkk.....", "..kkkkkkkk..k.", ".kk.kwwk.kk.k.", "kk..kwwk..kkk.", "s...kwwk...s.k", "....kkkk.....k", "...kkkkkk...kk", "...kk..kk..kk.", "...kk..kkkkk..", "..sss..sss...."]
    cut(TM, P(-60, -810, 710), -X, W.unit(U - G * 0.05), 30, dict(k=second, w=leaf_, x=subject, y=subject, s=subject, p=subject), "great tamarin", 100)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great tamarin", "great pupils", "great face", "great whiskers", "great cake", "great paws", "great cat", "great tail", "great leaves", "great tree")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Iris", "membrane": "Tendrils", "cytoplasm": ("Paw", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Daffodil", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "OakSprig", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cedar", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("OrchidMantis", "Time", 4), ("Ichneumon", "Time", 4), ("Wasp", "Charge", 4), ("Rootvole", "Time", 4), ("Colinus", "Mass", 4), ("Helix", "Space", 4))]
HIVES = []
