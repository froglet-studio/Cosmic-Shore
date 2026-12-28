"""It is the hottest day of the year and it is snowing. It is a cottonwood tree, and it is letting go of all of its fluff at once. The tree goes all the way round the core with its arms out, and there is a white puff on the end of every twig, and there are drifts up against everything. There is a car that you can only see the top of. There is somebody in a sun hat with a snow shovel, and there is a snowman, and he is fine.

It will not melt.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "cottonwood"
SEED = 5819
NAME = "You Will Want a Shovel and a Sun Hat"
DESCRIPTION = "It is thirty eight degrees. The dog is lying on the kitchen floor like a rug. And mum looks out of the window and she says, oh. And it is snowing. It is coming down in great big flakes and it is not in a hurry, and some of it is going up. And there is a man in shorts looking for his car. And it is up over the step. And they have shut the school. They have, they had to, somebody opened a window and now it is up to the blackboard. And the little ones have all gone out in their bathing costumes and made a snowman, and he has got a carrot, and he is standing out there in the blazing sun with a big grin on. He can not believe it. He has been hearing about today his whole life. And he looks up at the sun, and he waits. And nothing happens. And he says to the tree, is this it. And the tree says, that is it. And he says, well, that is lovely, that is. Fly up in the fluff, right round the light, in and out of the branches, and do not breathe in."
ORIGIN = {
    "maker": "a snowman looks up at the sun and he waits and nothing happens",
    "today": "somebody opened a window and now it is up to the blackboard",
    "needs": "a flora lets go of all its fluff at once and some of it goes up",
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
    Y = -350; TA = F - 0.60; n = 72
    for z in range(5):                                          # baked ground
        r_ = 556 + 88 * z
        for i in range(n): a = math.tau * i / n; o = ring(a); h = 26 * math.sin(3 * a + 0.8 * z) + 13 * math.sin(7 * a - z); s_ = (26 * 3 * math.cos(3 * a + 0.8 * z) + 13 * 7 * math.cos(7 * a - z)) / r_; w.part = "great baked ground"; w.plate(o * r_ + U * (Y + h), W.unit(U - s_ * np.cross(U, o) * (1 if np.cross(U, o) @ (ring(a + 0.01) - o) > 0 else -1)), np.cross(U, o), (81, 6, math.tau * r_ / n * 0.93), subject)
    o = ring(TA); g = np.cross(U, o); b = o * 785 + U * (Y - 6); w.part = "great trunk"; T.stem(w, [b, b + U * 140 - g * 20, b + U * 300 + g * 16, b + U * 450], lambda t: 66 - 26 * t + 30 * max(0, 0.13 - t) / 0.13, 12, 44, second, thick=6, furrow=0.24)
    fs = boughs(TA, ((30, 650, 2.1, 1.3), (190, 660, 1.5, 2.6), (340, 610, 2.4, 1.7)), R=785, w0=36, dom=second, tag="great boughs", thick=5); kk = 0
    for f, z, sp, k in fs:
        m = int(sp * 8)
        for i in range(m):
            t = 0.13 + 0.87 * i / m; p = f(t); o_ = W.unit(p - U * (p @ U)); g_ = np.cross(U, o_); an = (math.atan2(p @ G, p @ X) - F + math.pi) % math.tau - math.pi
            for x in (-1, 1):
                d = W.unit(U * (0.55 * x + 0.35) + o_ * (0.55 * math.sin(2 * i + x)) + g_ * z * 0.5); e = p + d * 78
                if abs(an) < 0.24 and e @ U < 170: continue
                w.part = "great twigs"; w.rod([p, p + d * 40 + U * 6, e], 11, 11, 36, second); kk += 1; R = 25 + 7 * math.sin(2.7 * kk); w.part = "great puffs"
                for j, q in enumerate(W.fibonacci(15)): q = np.asarray(q); h = e + d * 16 + q * R; ok(h) and w.plate(h, W.unit(q + 0.6 * T.round_about(q, j)), q, (17, 4, 27), leaf_)
                for j in range(4): v = 1.6 * j + kk; h = p + d * 38 + (ring(v) + U * 0.4 * math.sin(v)) * 26; w.part = "great leaves"; ok(h) and w.plate(h, W.unit(ring(v) + U), ring(v), (27, 8, 34), subject)
    for i in range(230):                                         # and some of it is going up
        a = 2.39996 * i; r_ = 560 + 420 * ((i * 0.7549) % 1); y = -290 + 780 * ((i * 0.5698) % 1); p = ring(a) * r_ + U * y
        if not 540 < np.linalg.norm(p) < 1030 or np.linalg.norm(p - P(30, 20, 1095)) < 260: continue
        d = W.unit(np.array([math.sin(3 * i), math.sin(5 * i + 1), math.sin(7 * i + 2)])); s_ = T.round_about(d, i); w.part = "great fluff"; w.plate(p, d, s_, (8, 6, 32), leaf_); w.plate(p + d * 9, np.cross(d, s_), d, (8, 6, 13), leaf_)
    for i in range(12):                                          # drifts, up against everything
        a = F + (0.40, -0.60, 0.86, -0.16, 1.4, 1.9, 2.5, 3.0, 3.6, 4.2, 4.7, 0.13)[i]; q = 1.0 + 0.25 * math.sin(3 * i); c = ring(a) * (800 + 40 * math.sin(2 * i)) + U * (Y + 8)
        for j in range(34): v = j * W.GOLDEN; u_ = math.sqrt((j + 0.5) / 34); d = ring(v); h = 46 * q * (1 - u_ * u_) + 6; w.part = "great drifts"; w.plate(c + d * 150 * q * u_ + U * h, W.unit(U + d * 0.62 * u_), d, (44 * q, 5, 44 * q), leaf_)
    a1 = F + 0.86; c = ring(a1) * 830 + U * (Y + 26); f = W.unit(np.cross(U, ring(a1)) + 0.35 * G); sd = np.cross(U, f); w.part = "great car"      # you can only see the top of it
    for x in range(4): [w.plate(c + f * (x - 1.5) * 38 + sd * (z - 1) * 34 + U * (74 - 5 * abs(x - 1.5)), U, f, (32, 8, 36), leaf_) for z in range(3)]; [w.plate(c + f * (x - 1.5) * 40 + sd * z * 56 + U * 44, W.unit(sd * z + 0.25 * U), f, (44, 7, 36), second) for z in (-1, 1)]
    for x in range(8): [w.plate(c + f * (x - 3.5) * 40 + sd * z * 66 + U * 10, sd, f, (26, 9, 37), second) for z in (-1, 1)]
    s = ring(F + 0.40) * 800 + U * (Y + 2); fa = W.unit(P(30, 0, 1095) - s); fa = W.unit(fa - U * (fa @ U)); sd = np.cross(U, fa)              # he can not believe it
    for h, R in ((66, 78), (178, 56), (262, 40)):
        w.part = "great snowman"
        for j, q in enumerate(W.fibonacci(int(R * R / 95) + 8)): q = np.asarray(q); abs(q[1]) < 0.93 and w.plate(s + U * h + q * R, q, T.round_about(q, j), (27, 8, 29), leaf_)
    hd = s + U * 262; w.part = "great face"; w.rod([hd + fa * 50, hd + fa * 112 - U * 6], 15, 15, 32, subject); [w.plate(hd + W.unit(fa + sd * z * 0.42 + U * 0.36) * 54, W.unit(fa + sd * z * 0.42), U, (13, 11, 13), second) for z in (-1, 1)]; [w.plate(hd + W.unit(fa + sd * (x - 3) * 0.20 - U * (0.52 - 0.045 * (x - 3) ** 2)) * 54, fa, U, (9, 11, 10), second) for x in range(7)]; [w.plate(s + U * (150 + 26 * y) + fa * 68, fa, U, (15, 12, 15), second) for y in range(3)]
    w.part = "great sun hat"; [w.plate(hd + U * 38 + ring(v) * 52, U, ring(v), (28, 7, 36), subject) for v in np.arange(12) * math.tau / 12]; [w.plate(hd + U * 58 + ring(v) * 28, ring(v), U, (22, 7, 34), subject) for v in np.arange(8) * math.tau / 8]; w.part = "great snowman"; [w.rod([s + U * 190 + sd * z * 52, s + U * 214 + sd * z * 112, s + U * 258 + sd * z * 142], 10, 10, 36, second) for z in (-1, 1)]
    LD = ["...yyyy....",".yyyyyyyy..","...ffff....","...fxfx....","...ffff....","..aaaaaaf.k","..aaaaaaafk",".f.aaaa..kk",".f.aaaa..k.",".ffffffffk.","..aaaaa.k..","..ff.ff.k..","..ff.ff.kk.","..ff.ff.kkk","..ss.ss.kkk"]; cut(LD, ring(F + 0.10) * 850 + U * (Y + 12), -X, U, 13, dict(y=leaf_, f=leaf_, x=second, a=second, k=leaf_, s=second), "great somebody with a shovel", 30)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great puffs", "great fluff", "great boughs", "great snowman", "great somebody with a shovel")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Leaveitwithme", "membrane": "Airship", "cytoplasm": ("Blurryphotograph", "even"), "sky": "Ifyouwouldntmind"}
FLORA = [
    {"species": "CottonGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Space"), ("Moth", "Charge"), ("Beetle", "Mass"), ("Hummingbird", "Time"), ("Squirrel", "Mass"), ("Bee", "Space"))]
HIVES = []
