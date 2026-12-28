"""The swing boats at the fair. There are six of them, and every one hangs in a big wooden frame, and they are all right round the core. There are two trees in each boat with a rope each. Some of the boats are flat and some of them have gone so far up that they are standing on their ends. There is a striped roof over every one.

There is a sign that says not to stand up.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "swingboats"
SEED = 5813
NAME = "No Standing Up in the Boats"
DESCRIPTION = "You pull and then he pulls. That is all it is. You pull and then he pulls and it goes a bit. And then it goes a bit more. And there is a sort of a creak. And then there is your tummy, it is up there, and you are down here, and it comes down and goes past you. And he is laughing. He has got no idea. He is a horse chestnut, he has got all of his conkers on, and every time that he goes up he stops, and they do not. And they have got a very good view of the church. And now they are looking at the underneath of the church. And the man says, steady. And she says, pull. She is four foot tall, she is a holly. She says pull, Kevin. And he says, I do not want to any more. And she says, pull. And everything goes quiet, and there is the sky, and it is in the wrong place, and there is not any weight in anything at all, not his leaves, not his conkers, not his toffee apple. It is just there, next to him. Fly up with the boat, wait at the top where nothing weighs anything, come down past the light, and pull."
ORIGIN = {
    "maker": "a flora goes up and it stops and its conkers do not",
    "today": "at the top there is not any weight in anything at all",
    "needs": "a holly says pull",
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
    Y = -365; turf(Y, 560, 5, 88, second, "great ground", n=64); sit = (((-0.30, -0.05, 1), (0, -0.6, 0.8)), ((0.30, -0.05, 1), (0, -0.6, 0.8)))
    def swing(a, r_, Q, ang, i, turn=0.0):                         # a boat in a big wooden frame
        o = ring(a); e = W.unit(np.cross(U, o) * math.cos(turn) + o * math.sin(turn)); n = np.cross(e, U); c = o * r_ + U * (Y + 4); H = 430 * Q; hub = c + U * H; w.part = "great frames"
        for z in (-1, 1):
            m = n * z * 88 * Q; [w.rod([c + m + e * x * 205 * Q, hub + m + e * x * 8], 20 * Q, 20 * Q, 56, second) for x in (-1, 1)]; w.rod([c + m + e * -118 * Q + U * H * 0.42, c + m + e * 118 * Q + U * H * 0.42], 13 * Q, 13 * Q, 50, second)
        w.rod([hub - n * 104 * Q, hub + n * 104 * Q], 20 * Q, 20 * Q, 50, second); w.part = "great striped roofs"
        for x in range(8): [w.plate(hub + e * (x - 3.5) * 40 * Q + n * z * 50 * Q + U * 62 * Q, W.unit(U + n * z * 0.75), W.unit(n * z - U * 0.75), (37 * Q, 7, 112 * Q), (leaf_, subject)[x % 2]) for z in (-1, 1)]
        d = -U * math.cos(ang) + e * math.sin(ang); u = -d; f = e * math.cos(ang) + U * math.sin(ang); b = hub + d * 285 * Q; w.part = "great ropes"
        for z in (-1, 1): [w.rod([hub + n * z * 40 * Q, b + n * z * 44 * Q + f * x * 112 * Q + u * 44 * Q], 7, 7, 56, subject) for x in (-1, 1)]
        for k in range(11):                                       # the boat
            t = (k - 5) / 5; hw = 50 * Q * math.sqrt(max(0.05, 1 - 0.86 * t * t)); rise = 58 * Q * abs(t) ** 2.4; p = b + f * t * 178 * Q + u * rise; ft = W.unit(f + u * 0.62 * math.copysign(abs(t) ** 1.4, t)); ut = np.cross(n, ft); ut = ut if ut @ u > 0 else -ut; w.part = "great boats"
            w.plate(p - ut * 22 * Q, ut, ft, (hw * 1.5, 7, 35 * Q), leaf_)
            for z in (-1, 1): w.plate(p + n * z * hw + ut * 1 * Q, W.unit(n * z - 0.35 * ut), ft, (36 * Q, 7, 35 * Q), (subject, leaf_)[k % 2]); w.plate(p + n * z * (hw + 9) + ut * 27 * Q, n, ft, (12, 11, 36 * Q), second)
        for z in (-1, 1):                                        # two in each
            q = 0.90 * Q; hp = b + f * z * 84 * Q + u * 22 * Q; F2 = -f * z; oldU = U
            sd = np.cross(u, F2); g = lambda v: sd * v[0] + u * v[1] + F2 * v[2]; w.part = "great ones in the boats"; up = W.unit(u - F2 * 0.16); t = hp + up * 88 * q; T.stem(w, [hp, hp + up * 44 * q, t], lambda s: (21 - 5 * s) * q, 7, 30 * q, subject, thick=8); s_ = hp + up * 62 * q
            for y in (-1, 1): w.rod([s_ + sd * y * 17 * q, s_ + g((y * 0.45, 0.1, 0.7)) * 42 * q, s_ + g((y * 0.05, 0.75, 1.5)) * 50 * q], 10 * q, 10 * q, 36, subject)
            w.rod([s_ + g((0, 0.75, 1.55)) * 50 * q - u * 20, s_ + g((0, 1.1, 1.65)) * 80 * q, hub - n * 0 + d * 40], 6, 6, 50, subject); w.part = "great crowns"; kd = (i + (z > 0)) % 3; dc = leaf_ if z > 0 else second
            for j, x in enumerate(W.fibonacci(26 if kd != 1 else 24)): dd = np.asarray(x); h = t + up * (38 if kd != 2 else 56) * q + (dd + up * (dd @ up) * (0 if kd == 0 else 0.7)) * (52 if kd == 0 else 42) * q; ok(h) and w.plate(h, dd, T.round_about(dd, j), (32 * q, 6, 36 * q), dc)
    swing(F + 0.55, 800, 1.18, 0.62, 0, 0.42); swing(F - 0.56, 800, 1.12, -1.12, 1, -0.42)
    for i, (a, g_) in enumerate(((1.62, -0.35), (2.55, 1.25), (3.55, 0.05), (4.60, 0.8))): swing(F + a, 760, 1.0, g_, i + 2)
    SG = ["ssssssssss","s.kk.k.k.s","sk.k.kk..s","s.k.k..k.s","ssssssssss","....pp....","....pp....","....pp...."]; cut([r.replace(".", "s") if i < 5 else r for i, r in enumerate(SG)], ring(F - 0.02) * 835 + U * (Y + 6), X, U, 13, dict(s=leaf_, k=second, p=subject), "great sign", 28)
    for i in range(24): a = 2.4 * i; p = ring(a) * (600 + 330 * ((i * 0.7549) % 1)) + U * (-200 + 500 * ((i * 0.5698) % 1)); d = W.unit(ring(5 * i) + 0.6 * U * math.sin(3 * i)); w.part = "great conkers and leaves"; abs((a - F + math.pi) % math.tau - math.pi) > 0.25 and w.plate(p, d, T.round_about(d, i), (23, 8 if i % 2 else 20, 25), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great frames", "great striped roofs", "great boats", "great ones in the boats", "great ropes")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Halfanhourround", "membrane": "Fishingvillage", "cytoplasm": ("Partytrick", "ladder"), "sky": "Merrygorounds"}
FLORA = [
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Charge"), ("Swallow", "Space"), ("Beetle", "Mass"), ("Gull", "Time"), ("Squirrel", "Mass"), ("Bee", "Space"))]
HIVES = []
