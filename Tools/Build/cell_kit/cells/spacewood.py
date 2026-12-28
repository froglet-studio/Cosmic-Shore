"""A pine that has gone up in a rocket, and it has gone outside. It is floating along beside the core in a space suit on a very long hose, and the hose goes right round and round the core and back to the door. It has got a round glass helmet on with its needles all squashed up inside. There are bits of the space station with panels on. There is a spanner going off by itself.

There is nobody holding the other end.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "spacewood"
SEED = 5796
NAME = "It Did Not Know Which Way to Grow"
DESCRIPTION = "They took some seeds up. It was to see. Somebody had asked a question at a meeting, they had said, how does it know which way is up, and nobody knew, and there was a bit of room left next to the sandwiches. And so there it was. It came up out of the pot, and it stopped, and it had a look. And it went a bit to the left. And there was not any down. It had only ever had the one idea, it was the whole family, it was up, you went up, your roots went down and you went up and you kept on until somebody stopped you. And they found it on the Thursday, and it had gone right round the lamp four times and got its head in a drawer. And they were very kind. They gave it a suit. And it has gone out now, it is outside on the hose, and it has let go. It is just turning over, very slowly. And there is a lamp in the middle, and wherever it is that you look from, that is up. It is up in all directions. And it said on the radio, it said, I have worked it out. It is not a direction. It is just wherever the light is. Fly along the hose, right round the light, over and over, and catch the spanner."
ORIGIN = {
    "maker": "a flora had only ever had the one idea and it was up",
    "today": "it had gone right round the lamp four times and got its head in a drawer",
    "needs": "it is not a direction it is just wherever the light is",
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
    hs = lambda t: (lambda v, r_: ring(v) * r_ * math.cos(0.42 * math.sin(v * 0.75 + 0.6)) + U * r_ * math.sin(0.42 * math.sin(v * 0.75 + 0.6)))(F - 0.62 - t * math.tau * 2.33, 560 + 190 * t + 26 * math.sin(9 * t))
    P_ = W.resample([hs(i / 130) for i in range(131)], 47)                               # a very long hose
    for i in range(len(P_) - 1):
        a_, b_ = P_[i], P_[i + 1]; u = W.unit(b_ - a_); s = T.round_about(u, 0); g = np.cross(u, s); w.part = "great hose"
        for k in range(6): v = math.tau * k / 6 + 0.35 * i; d = s * math.cos(v) + g * math.sin(v); w.plate((a_ + b_) / 2 + d * 19, d, W.unit(u + 0.35 * np.cross(u, d)), (17, 7, 43), leaf_ if k % 3 else subject)
        if i % 5 == 0: w.part = "great rings on the hose"; [w.plate(a_ + (s * math.cos(v) + g * math.sin(v)) * 27, s * math.cos(v) + g * math.sin(v), u, (26, 8, 15), second) for v in [math.tau * k / 7 for k in range(7)]]
    c = ring(F - 0.36) * 800 + U * -60; q = 1.65; f = W.unit(P(30, 20, 1095) - c); up = W.unit(U * 0.93 + X * 0.36); up = W.unit(up - f * (up @ f)); sd = np.cross(up, f); at_ = lambda x, y, z: c + (sd * x + up * y + f * z) * q     # one pine, in a space suit
    def limb(pts, r_, tag="great space suit"):
        Q = W.resample([at_(*p) for p in pts], 27)
        for i in range(len(Q) - 1):
            u = W.unit(Q[i + 1] - Q[i]); s = T.round_about(u, 0); g = np.cross(u, s); w.part = tag
            for k in range(8): v = math.tau * (k + 0.5 * (i % 2)) / 8; d = s * math.cos(v) + g * math.sin(v); w.plate((Q[i] + Q[i + 1]) / 2 + d * r_ * q * (1 + 0.10 * (i % 2)), d, u, (math.tau * r_ * q / 8 * 0.92, 7, 25), subject)
    limb([(0, -42, 0), (0, 0, 2), (0, 34, 0)], 33); limb([(30, 24, 0), (66, 40, 14), (98, 74, 30)], 14); limb([(-30, 24, 0), (-70, 14, 12), (-104, 34, 34)], 14); limb([(15, -48, 0), (30, -86, 26), (24, -128, 6)], 17); limb([(-15, -48, 0), (-34, -84, 10), (-56, -122, -8)], 17)
    for x, y, z in ((105, 82, 34), (-112, 38, 38)): w.part = "great gloves"; [w.plate(at_(x, y, z) + np.asarray(d) * 15 * q, np.asarray(d), T.round_about(np.asarray(d), j), (16, 7, 18), second) for j, d in enumerate(W.fibonacci(12))]
    for x, y, z in ((24, -138, 14), (-60, -132, 0)): w.part = "great boots"; [w.plate(at_(x, y, z) + (sd * d[0] * 16 + up * d[1] * 13 + f * d[2] * 24) * q, W.unit(sd * d[0] + up * d[1] + f * d[2]), T.round_about(W.unit(sd * d[0] + up * d[1] + f * d[2]), j), (22, 7, 24), second) for j, d in enumerate(W.fibonacci(14))]
    w.part = "great box on its front"; [w.plate(at_(x * 13, 6, 42), f, up, (17, 10, 22), second if x else leaf_) for x in (-1, 0, 1)]; w.part = "great pack"; [w.plate(at_(x * 21, y * 22, -44), -f, up, (33, 9, 34), second) for x in (-1, 0, 1) for y in (-1, 0, 1)]
    H_ = at_(0, 78, 0)                                               # the round glass helmet, with its needles squashed up inside
    for v in range(4): e = sd * math.cos(math.pi * v / 4) + f * math.sin(math.pi * v / 4); w.part = "great glass helmet"; [w.plate(H_ + (up * math.sin(m) + e * math.cos(m)) * 45 * q, up * math.sin(m) + e * math.cos(m), up * math.cos(m) - e * math.sin(m), (7, 6, 26), leaf_) for m in [math.tau * k / 18 for k in range(18)] if math.sin(m) > -0.72]
    for k in range(14): v = math.tau * k / 14; w.part = "great collar"; w.plate(H_ + (sd * math.cos(v) + f * math.sin(v)) * 33 * q - up * 33 * q, W.unit(sd * math.cos(v) + f * math.sin(v)), up, (24, 9, 15), second)
    for y in range(4):
        r_ = (27, 21, 14, 6)[y]; m = (9, 7, 6, 3)[y]; w.part = "great needles squashed up"; [w.plate(H_ + ((sd * math.cos(v) + f * math.sin(v)) * r_ + up * (-14 + 13 * y)) * q, W.unit(up + 0.8 * (sd * math.cos(v) + f * math.sin(v))), W.unit(sd * math.cos(v) + f * math.sin(v) - 0.8 * up), (16 * q * 0.8, 6, 17 * q), leaf_) for v in [math.tau * (k + 0.5 * y) / m for k in range(m)]]
    w.part = "great hose"; e0 = at_(0, -10, -52); w.rod([e0, e0 - f * 30 - up * 20, P_[0]], 17, 17, 32, leaf_)
    a = F + 0.62; o = ring(a); g = np.cross(U, o); c = o * 850 + U * 60; ax = W.unit(X * 0.85 + U * 0.42 - G * 0.2); s = W.unit(np.cross(ax, o)); k_ = np.cross(ax, s)      # bits of the space station
    for i in range(7):
        for k in range(12): v = math.tau * k / 12; d = s * math.cos(v) + k_ * math.sin(v); r_ = 62 if 0 < i < 6 else 48; w.part = "great space station"; w.plate(c + ax * (i - 3) * 43 + d * r_, d, ax, (math.tau * r_ / 12 * 0.93, 8, 40), second if i % 3 else leaf_)
    for z in (-1, 1):
        w.part = "great struts"; w.rod([c + s * z * 66, c + s * z * 106], 16, 16, 36, second)
        for x in range(3):
            for y in range(4): p = c + s * z * (134 + 50 * x) + ax * (y - 1.5) * 46; w.part = "great panels"; ok(p) and w.plate(p, k_, ax, (46, 7, 42), subject if (x + y) % 2 else leaf_)
    for i in range(9):                                            # some more bits, going round
        a = F + 1.35 + (math.tau - 2.6) * i / 8; o = ring(a); g = np.cross(U, o); c = o * 890 + U * (170 * math.sin(2.6 * i) + 20); ax = W.unit(g + 0.5 * U * math.sin(4 * i)); s = W.unit(np.cross(ax, o))
        for k in range(8): v = math.tau * k / 8; d = s * math.cos(v) + o * math.sin(v); w.part = "great space station"; [w.plate(c + ax * (j - 1) * 44 + d * 36, d, ax, (27, 8, 41), second) for j in range(3)]
        for z in (-1, 1): w.part = "great panels"; [w.plate(c + s * z * (62 + 45 * x) + ax * (y - 0.5) * 46, o, ax, (42, 7, 43), subject if (x + y) % 2 else leaf_) for x in range(3) for y in range(2)]
    SP = ["aa....aa","aaa..aaa","aaaaaaaa",".aaaaaa.","..aaaa..","...aa...","...aa...","...aa...","...aa...","...aa...","..aaaa..","..a..a..","..aaaa.."]; c = ring(F + 0.05) * 700 + U * 250; e = W.unit(X * 0.7 + U * 0.7); cut(SP, c, e, W.unit(np.cross(G, e)) * 1.0, 13, dict(a=leaf_), "great spanner", 27)
    for i in range(40): d = np.asarray(W.fibonacci(40)[i]); p = d * (690 + 260 * ((i * 0.618) % 1)); n = T.round_about(d, 3 * i); w.part = "great pine cones floating"; abs((math.atan2(p @ G, p @ X) - F + math.pi) % math.tau - math.pi) > 0.9 and [w.plate(p + np.asarray(e) * 15, np.asarray(e), T.round_about(np.asarray(e), j), (15, 6, 17), second) for j, e in enumerate(W.fibonacci(9))]
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great hose", "great space suit", "great glass helmet", "great panels", "great spanner")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Moonlander", "membrane": "Airship", "cytoplasm": ("Personalbest", "even"), "sky": "Moonwalkers"}
FLORA = [
    {"species": "Conifer", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
    {"species": "Fiddlehead", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Charge"), ("Swallow", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Time"), ("Turtle", "Mass"), ("Bee", "Space"))]
HIVES = []
