"""A big wooden screw, for getting the inside of an apple to come and be on the outside. The core is a pip. It has slipped out sideways.\n\nThis is a pig, who does the leftovers. It has been at the leftovers.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "ciderpresswood"
SEED = 6503
NAME = "You Turn It Till the Apples Tell You Everything"
DESCRIPTION = "There was a barn and there was a press in it, and it was two oak trees and a screw. And there was a man and he had put down straw and he put down apple, and he put down straw. It was like a bed for a giant. And there were nine blankets of it. And he had got hold of the bar. And he had said, right then. And he turned it. And the apples had looked at each other. They had said that they would not say anything. And he had turned it. And there was a creak. And there was one at the bottom, he was only a little green one, and he had said, all right. And it had come out in a bead. It was about a wasp. And then they were all at it. And it was all of the summer. It was that wet week, and there was the boy who had been up the tree with a girl from the farm, and there was what the thrush had said. It was running down in the tub. And he had put his mug under. And he had stood there in the door with it. And he said, well, I never knew that. And they were as flat as a mat. And they did feel better for it. And there was the pig at the back of the barn and he had got the mat. And in the night he had sung. They had heard him right over in the next valley. It was about a wasp. Fly in under the screw, down past the blankets, round the core, and say when."
ORIGIN = {
    "maker": "It was about a wasp",
    "today": "And they did feel better for it",
    "needs": "And he had said, right then",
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
    for sg in (-1, 1):                                              # it was two oak trees and a screw
        for j in range(30): y = -840 + 57 * j; [pl(X * sg * (790 + 58 * z) + U * y - G * 40, G, U, (55, 120, 54), subject if j % 7 == 3 else (second if (z + j // 7) % 2 else leaf_), "great posts") for z in range(2)] if y < 760 else None
    for i in range(-15, 16):
        for j in range(3): pl(X * i * 57 + U * (690 + 57 * j) - G * 40, G, X, (54, 130, 54), leaf_ if (i + j) % 3 else second, "great beam") if abs(i) > 2 or j == 2 else None
    for e in range(46):                                              # and he had got hold of the bar
        t = e / 45; a = math.tau * 5.0 * t; o = X * math.cos(a) + G * math.sin(a); c = o * 104 + U * (565 + 400 * t); pl(c - G * 40, W.unit(o), W.unit(-X * math.sin(a) + G * math.cos(a) + U * 0.12), (34, 40, 70), subject, "great screw")
    for sg in (-1, 1): [pl(X * sg * (150 + 56 * z) + U * 610 + G * (-40 + 30 * z * sg), U, W.unit(X * sg * 56 + G * 30 * sg), (44, 44, 55), second if z % 3 else subject, "great bar") for z in range(9)]
    for i in range(-9, 10):                                          # the plate
        for k in range(-6, 7): x, g = i * 58, k * 58; math.hypot(x, g * 1.3) < 560 and pl(X * x + G * (g - 40) + U * 560 * 1.0 - U * 0, U, X, (55, 26, 55), second if (i + k) % 2 else leaf_, "great plate")
    for b_ in range(5):                                              # and there were blankets of it
        y = -480 - 62 * b_; R = 690 - 14 * (b_ % 2)
        m = 58
        for q in range(m): b = math.tau * q / m; sq = 1 / max(abs(math.cos(b)), abs(math.sin(b))) ** 0.55; o = X * math.cos(b) + G * math.sin(b); c = o * R * sq * 0.86 + U * (y + 12 * math.sin(q * 1.7 + b_)); pl(c, W.unit(o), W.unit(-X * math.sin(b) + G * math.cos(b)), (54, 34, 76), (leaf_, second)[b_ % 2], "great blankets"); (q * 3 + b_) % 5 == 0 and [pl(c + o * (44 + 34 * z) - U * 14 * z * z, W.unit(np.cross(o, U)), W.unit(o - U * 0.4 * z), (15, 15, 36), subject, "great straw") for z in range(2)]
    for i in range(-11, 12):
        for k in range(-11, 12):
            x, g = i * 57, k * 57; r = math.hypot(x, g)
            if r < 640: pl(X * x + G * g + U * -444, U, X, (54, 12, 54), subject if (i * 5 + k * 3) % 7 < 2 else leaf_, "great blankets")
    for i in range(16):                                              # and it had come out in a bead
        a = math.pi * (0.04 + 0.92 * i / 15); o = X * math.cos(a) + G * math.sin(a); r = 770; L = 2 + (i * 5) % 4; [pl(o * r + U * (-540 - 58 * z), o, U, (22 if z < L - 1 else 44, 22 if z < L - 1 else 40, 50), subject, "great juice") for z in range(L)]
    gr = (1 + 5 ** 0.5) / 2; D12 = [W.unit(X * a + U * b_ + G * c_) for (a, b_, c_) in ((0, 1, gr), (0, -1, gr), (0, 1, -gr), (0, -1, -gr), (1, gr, 0), (-1, gr, 0), (1, -gr, 0), (-1, -gr, 0), (gr, 0, 1), (-gr, 0, 1), (gr, 0, -1), (-gr, 0, -1))]
    for (k, (x, y, g)) in enumerate(((-600, 120, -330), (600, 60, -330), (-560, -330, 330), (570, -300, 300), (-620, 420, 60), (640, 380, 60))): c = X * x + U * y + G * g; [pl(c + d * 74, d, W.unit(U - d * (U @ d)) if abs(d @ U) < 0.9 else X, (68, 16, 68), second if k % 2 else leaf_, "great apples") for d in D12]; pl(c + U * 104, G, W.unit(U + X * 0.3), (15, 15, 42), subject, "great apples")
    PG = ["..p......p....", "..ppppppppp...", "..pppppppppp..", "..pxxppppxxp..", "..pppnnnnppp..", "..ppnxnnxnpp..", "..ppnnnnnnpp..", "...ppmmmmpp...", "..pppppppppp..", ".pppppppppppp.", ".pppssssssppp.", ".pppssssssppp.", ".pp.ssssss.pp.", "..kk......kk.."]
    cut(PG, P(-60, -790, 710), -X, W.unit(U - G * 0.05), 30, dict(p=second, x=leaf_, n=subject, m=leaf_, s=subject, k=leaf_), "great pig", 100)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great pig", "great juice", "great screw", "great bar", "great straw", "great apples", "great plate", "great blankets", "great beam", "great posts")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Auger", "membrane": "Drizzle", "cytoplasm": ("Drop", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Marram", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Charge"), ("Mouse", "Mass"), ("Swallow", "Space"), ("Beetle", "Charge"), ("Hedgehog", "Mass"), ("Butterfly", "Space"))]
HIVES = []
