"""The tallest tree in the forest, with nothing on it at all until you get to the top, and then there are huge honeycombs hanging down from under the boughs, as big as doors. It is the middle of the night. There is a man going up it on a ladder made of pegs, with a torch that he made out of a creeper. There are sparks falling all the way down past the core and the bees are following them.

He is singing to them. You have to.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "honeytree"
SEED = 5775
NAME = "You Must Not Say the Word for Bees"
DESCRIPTION = "You wait until there is not a moon. And you do not say what it is that you have come for. You say, I have come to see the ladies. And you do not say honey, you say, is there anything in the cupboard. And there is an old man at the bottom who is singing, and it is all manners, it is about how lovely the house is and how he is only passing. And his grandson has gone up. It is as high as a church. There is not a branch on it until you get there, so there are pegs, and he knocks each one in and then he stands on it and then he knocks in the one after that. He has not got any shoes. He has got a bundle on fire. And when he gets up there he does not hit anybody with it. He just gives the bough a tap, and all of the sparks come down, there are thousands, it goes down through the dark like a whole town. And the bees all go, oh, look at that. And off they go after it, every single one, right down to the bottom. And there he is. He has got a bucket and a knife that is made out of a bone, because they can not abide iron. He always leaves one. Fly down with the sparks, right round the light, and mind your language."
ORIGIN = {
    "maker": "a flora has not got a branch on it until you get there",
    "today": "you do not say honey you say is there anything in the cupboard",
    "needs": "all of the bees go after the sparks and he always leaves one",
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
    turf(-356, 616, 5, 66, second, "great floor", thick=3.0); Y = -352
    a0 = F + 0.56; o = ring(a0); f = np.cross(U, o); b = o * 790 + U * Y; H = 760
    P_ = [b, b + U * H * 0.4 + f * 16, b + U * H * 0.75 - f * 10, b + U * H]; w.part = "great bare trunk"; T.stem(w, P_, lambda t: 66 - 30 * t, 13, 46, second, furrow=0.12, thick=10)
    for k in range(9): v = math.tau * k / 9; d = o * math.cos(v) + f * math.sin(v); w.part = "great buttresses"; [w.plate(b + d * (60 + 30 * z) + U * (12 + (78 - 34 * z) / 2), np.cross(U, d), W.unit(U - d * 0.5), (34, 9, 84 - 32 * z), second) for z in range(2)]
    def comb(c, ax, q):                                           # a honeycomb, as big as a door
        nn = np.cross(ax, U)
        for y in range(5):
            wd = 150 * q * math.sqrt(max(0.05, 1 - ((y + 0.3) / 5) ** 2)); m = max(2, int(wd / (27 * q)))
            for x in range(m): w.part = "great honeycombs"; p = c + ax * wd * ((x + 0.5) / m - 0.5) - U * (y + 0.5) * 27 * q; ok(p) and w.plate(p, nn, U, (wd / m * 0.90, 19, 24.5 * q), subject)
        w.part = "great cells"; [w.plate(c + nn * z * 15 + ax * (x - 1.5) * 27 * q - U * (y * 27 + 27) * q, nn, U, (12 * q, 7, 12 * q), leaf_) for z in (-1, 1) for y in range(2) for x in range(4)]
    combs = 0
    for k in range(11):                                          # boughs at the top, level, over the light
        v = 2.4 * k; d = o * math.cos(v) + f * math.sin(v); s = b + U * H * (0.62 + 0.035 * k); L = 290 - 9 * k; e = s + d * L + U * 34
        if np.linalg.norm(e) < 560: e = e * 560 / np.linalg.norm(e)
        e = e * min(1, 1050 / np.linalg.norm(e)); m = (s + e) / 2 + U * 22; w.part = "great boughs"; T.stem(w, [s, m, e], lambda t: 21 - 12 * t, 6, 40, second, thick=8); x = W.unit((e - s) - U * ((e - s) @ U)); cp = s + (e - s) * 0.66 - U * 16; np.linalg.norm(cp - U * 70) > 505 and np.linalg.norm(cp) < 1010 and comb(cp, x, 0.86)
        for j in range(15): u = np.asarray(W.fibonacci(15)[j]); q = e + U * 44 + u * np.array([84, 26, 84]); w.part = "great leaves"; ok(q) and w.plate(q, W.unit(u + 0.9 * U), T.round_about(u, j), (31, 7, 42), leaf_)
    for i in range(12):                                          # the rest of the forest, that only comes up to its waist
        a = F + 1.25 + (math.tau - 2.35) * i / 11; r_ = 760 + 150 * ((i * 0.7549) % 1); h = 270 + 120 * ((i * 0.5698) % 1); b2 = ring(a) * r_ + U * Y; w.part = "great little trees"; T.stem(w, [b2, b2 + U * h * 0.5 + X * 12, b2 + U * h], lambda t: 21 - 9 * t, 6, 40, second, thick=8); crown([(b2 + U * (h + 10) + np.array([x, y, z]), 58) for x, y, z in ((0, 24, 0), (48, 0, 16), (-46, 4, -12), (6, 0, 48), (-8, 2, -46))], 40, (31, 7, 40), leaf_, "great little trees leaves")
    man = ["....hhh......","...hhhhh...t.","...hhfffx.ttt","....ffff..tt.","....fff..ff..","...bbbbbff...","..bbbbbbb....","..bbbb.......","..bbbb.......","..bbbbb......","..cccccc.....",".cccc.ccc....",".bb....bbb...",".bb.....bb...",".bb.....bb...",".ff.....ff..."]; gy = Y + H * 0.20; tg = W.unit(G * 1095 + X * 30 - b); tg = W.unit(tg - U * (tg @ U)); sd = np.cross(U, tg); c = b + U * gy - U * Y + tg * 88 + sd * 20 + f * 14; cut(man, c, -sd, U, 12.4, dict(h=leaf_, f=leaf_, x=second, t=subject, b=subject, c=leaf_), "great grandson", 34)
    for k in range(15): w.part = "great pegs"; p = P_[0] + U * (30 + 33 * k) + f * 14 * min(1, k / 10); p = p + tg * (92 - 1.3 * k); w.rod([p - sd * 36, p + sd * 36], 11, 11, 72, leaf_)
    for i in range(190):                                         # and the sparks, like a whole town
        t = (i + 0.5) / 190; v = 5.0 * t * 2.2 + 2.4 * i * 0.35; spread = 30 + 210 * t; c = ring(a0 - 0.32 - 2.9 * t) * (700 + 0.5 * spread * math.sin(2.1 * i)) + U * (150 - 440 * t + spread * 0.6 * math.cos(3.3 * i))
        if np.linalg.norm(c) < 500 or c @ U < Y + 14: continue
        w.part = "great sparks"; w.plate(c, T.round_about(W.unit(c), i), W.unit(U + 0.4 * ring(3 * i)), (8, 8, 21), subject)
        if i % 3 == 0: q = c + U * 34 + ring(i) * 14; w.part = "great bees after them"; ok(q) and (w.plate(q, U, ring(2 * i), (12, 11, 19), leaf_), w.plate(q + U * 10, U, ring(2 * i + 1.57), (9, 4, 32), leaf_))
    old = ["....ww....","...wwww...","...wfff...","..wwfxff..","...ffff...","...wwwo...","...bbbb...","..bbbbbb..",".bbbbbbbb.",".bb.bbbbff",".bb.bbbb..",".ff.bbbb..","...ccccc..","...ccccc..","...cc.cc..","...bb.bb..","...bb.bb..","...ff.ff.."]; cut(old, ring(F - 0.06) * 800 + U * (Y + 6), X, U, 12.6, dict(w=leaf_, f=leaf_, x=second, o=second, b=subject, c=leaf_), "great old man singing", 34)
    c = ring(F - 0.30) * 800 + U * (Y + 34); w.part = "great bucket"; [w.plate(c + (X * math.cos(v) + G * math.sin(v)) * 32, W.unit(X * math.cos(v) + G * math.sin(v) - 0.15 * U), U, (24, 8, 56), leaf_) for v in [math.tau * k / 8 for k in range(8)]]
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great honeycombs", "great sparks", "great grandson", "great bare trunk", "great old man singing")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Bumblebee", "membrane": "Chocolateworks", "cytoplasm": ("Rutting", "even"), "sky": "Halfwayisfar"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "LanternCap", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Charge"), ("Moth", "Space"), ("Beetle", "Mass"), ("Duskbat", "Time"), ("Gecko", "Mass"), ("Owl", "Space"))]
HIVES = []
