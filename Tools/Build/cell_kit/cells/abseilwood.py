"""The biggest tree there is, going straight up past the core, and there are nine people climbing it on ropes. There are little tents hanging off the side of it with people asleep in them. There are ledges of bracket fungus. At the top there is a flag, and there is a snail there already.

The snail does not know what all the fuss is about.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "abseilwood"
SEED = 5832
NAME = "There Was a Snail Up There Already"
DESCRIPTION = "They set off on the Monday. There are nine of them, and a cook. They had got ropes and they had got spikes and they had got forty tins of the same thing. And there was a man with ice in his beard and it was June. And they slept on the side of it, in little bags, with their boots on, and somebody always wanted to go in the night. And on the Wednesday there was some weather. And on the Friday one of them saw a goat, and it was a squirrel. And there was the bit with the overhang. And they said, leave me here. And nobody did, because he had got the tin opener. And on the Sunday, with the very last of the rope, they put a hand up over the edge, and they pulled, and there they were, there was only the sky. And they were all crying. And they got out the flag. And there was a snail. He was having a leaf. He said, morning. And they said, how long have you been up here. And he said, what day is it. And he said, I came up for some peace and quiet. Fly up along the ropes, in between the bark and the light, over the top past the flag, right round and down, and wipe your feet, he lives there."
ORIGIN = {
    "maker": "there was a snail up there already and it said morning",
    "today": "there are nine of them on the flora and a cook",
    "needs": "it came up the flora for some peace and quiet",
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
    TA = F + 0.62; o0 = ring(TA); g0 = np.cross(U, o0); R0 = 190; ax = lambda y: o0 * (735 + 14 * math.sin(y / 190)) + g0 * 10 * math.sin(y / 230) + U * y
    rad = lambda y: R0 - 0.055 * (y + 700) + 90 * max(0, (-420 - y) / 330) ** 1.6; m = 40
    for j in range(27):                                          # a very big trunk, all bark
        y = -690 + 45 * j
        for k in range(m):
            v = math.tau * k / m; rr = 15 * math.cos(math.tau * k / 4 + 0.5 * math.sin(y / 120)); dd = ring(v); p = ax(y) + dd * (rad(y) + rr); w.part = "great bark"; ok(p) and np.linalg.norm(p) > 470 and w.plate(p, W.unit(dd + 0.35 * np.cross(U, dd) * math.sin(math.tau * k / 4)), U, (math.tau * rad(y) / m * 0.86, 5, 43), subject if k % 4 < 3 else second)
    sf = lambda v, y, ex=22: ax(y) + ring(v) * (rad(y) + ex)
    TV = math.atan2(*( ( (P(30, 20, 1095) - ax(0)) @ G, (P(30, 20, 1095) - ax(0)) @ X )))    # the side that looks at the camera
    UPM = ["...hhh...","..hhhhh..","..hfff...","...fff..f","..aaaaaaa","faaaaaa..","f.bbbb...","..aaaa...","..aaaaa..","..aa.aaa.","..aa..ss.",".sss....."]; DNM = ["f..hhh...","ff.hhhh..",".a.fff...",".aaaaaaf.","..aaaaaaf","..bbbb...","..aaaa...","..aaaaa..","...aa.aa.","...ss..aa",".......ss"]
    CL = [(TV + 0.10, -250), (TV - 0.42, -140), (TV + 0.52, -60), (TV - 0.12, 60), (TV + 0.34, 175), (TV - 0.50, 260), (TV + 0.95, 90), (TV - 1.0, 20), (TV + 1.5, -120)]
    for i, (v, y) in enumerate(CL): d = ring(v); cut((UPM, DNM)[i % 2], sf(v, y, 40), np.cross(U, d) * (1, -1)[(i // 2) % 2], U, 13.5, dict(h=leaf_, f=leaf_, a=leaf_, b=second, s=second), "great climbers", 30)
    O_ = sorted(CL, key=lambda q: q[1]); w.part = "great ropes"
    for (v0, y0), (v1, y1) in zip(O_, O_[1:]): w.rod([sf(v0 + (v1 - v0) * t, y0 + 100 + (y1 - y0) * t, 58 + 16 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 6)], 8, 8, 44, leaf_)
    [w.rod([sf(TV + z, 430, 34), sf(TV + z * 1.1, 100, 46), sf(TV + z, -200, 40), sf(TV + z * 0.9, -500, 60)], 8, 8, 60, leaf_) for z in (-0.72, 0.74, 1.25)]
    for i, (v, y) in enumerate(((TV - 0.16, -400), (TV + 0.62, 290), (TV - 0.75, -290), (TV + 1.15, -300), (TV - 1.3, 170))):   # little tents that hang on the side
        d = ring(v); s = np.cross(U, d); c = sf(v, y, 62); w.part = "great little tents"; [w.plate(c + s * x * 42 + d * z * 22, U, s, (42, 8, 40), leaf_) for x in (-1, 0, 1) for z in (-0.5, 0.6)]
        for x in (-1, 0, 1): [w.plate(c + s * x * 42 + d * z * 21 + U * 38, W.unit(d * z + 0.55 * U), W.unit(U - 0.55 * d * z), (39, 7, 70), second) for z in (-1, 1)]
        w.rod([c + U * 78, sf(v, y + 130, 14)], 7, 7, 40, leaf_)
    for i in range(24):                                          # ledges of bracket fungus
        v = TV + 0.2 + 2.399 * i; y = -470 + 930 * ((i * 0.7549) % 1); d = ring(v)
        if math.cos(v - TV) > 0.55 or any(abs((v - v2 + math.pi) % math.tau - math.pi) < 0.34 and -20 < y - y2 < 190 for v2, y2 in CL): continue
        q = 0.8 + 0.5 * abs(math.sin(2 * i)); [(setattr(w, "part", "great ledges"), w.plate(sf(v, y, 34) + W.unit(d * math.cos(e) + np.cross(U, d) * math.sin(e)) * 48 * q, W.unit(U + 0.2 * d), W.unit(d * math.cos(e) + np.cross(U, d) * math.sin(e)), (27 * q, 13, 52 * q), leaf_)) for e in (-0.95, -0.32, 0.32, 0.95)]
    top = 500                                                    # a flag, and the snail
    for r_ in (40, 100): n_k = (6, 14)[r_ > 50]; w.part = "great top"; [ok(ax(top) + ring(v) * r_) and w.plate(ax(top) + ring(v) * r_, U, ring(v), (math.tau * r_ / n_k * 0.92, 8, 56), leaf_) for v in np.arange(n_k) * math.tau / n_k]
    d = ring(TV); s = np.cross(U, d); s = s if s @ X > 0 else -s; cc = ax(top) + d * 60; w.part = "great flag"; w.rod([cc - s * 72, cc - s * 72 + U * 215], 9, 9, 50, second); FL = ["fffffffff..","ffwwffffff.","ffwwfffffff","ffffffffff.","fffffffff.."]; cut(FL, cc - s * 6 + U * 146, s, U, 12.5, dict(f=leaf_, w=second), "great flag", 26)
    SN = ["....hhhh....e.e","..hhhhhhhh..k.k","..hhccchhh..k.k",".hhchhhchhh.kkk",".hhchcchchh.kkx",".hhchhhhchh.kkk","..hhcccchhkkkkk",".kkkkkkkkkkkkk.","kkkkkkkkkkkkk.."]; cut(SN, cc + s * 44 + U * 8 + d * 10, s, U, 12.5, dict(h=subject, c=second, k=leaf_, e=leaf_, x=second), "great snail", 32)
    for i in range(34):                                          # other trees, a long way down, only the tops of them
        a = F + 0.12 + math.tau * i / 34; r_ = 640 + 260 * ((i * 0.7549) % 1); c = ring(a) * r_ + U * (-560 + 90 * math.sin(3 * i))
        if np.linalg.norm((c - ax(-560)) * np.array([1, 1, 1]) - U * ((c - ax(-560)) @ U)) < 330: continue
        w.part = "great tops of the other trees"
        for k in range(4): R_ = 78 - 18 * k; h0 = c + U * 48 * k; [ok(h0 + ring(v) * R_ * 0.6) and w.plate(h0 + ring(v) * R_ * 0.6, W.unit(U + 0.6 * ring(v)), W.unit(ring(v) - 0.6 * U), (R_ * 0.62, 7, R_ * 0.85), second if i % 2 else leaf_) for v in (np.arange(7) + 0.5 * (k % 2)) * math.tau / 7]
    for i in range(16):                                          # a bit of weather
        a = TA + 0.75 + (math.tau - 1.5) * i / 15; c = ring(a) * (740 + 90 * math.sin(2 * i)) + U * (-230 + 34 * math.sin(3 * i)); w.part = "great cloud"; [w.plate(c + np.array(e) * np.array([1.0, 1.0, 1.0]) * 44, np.asarray(e), T.round_about(np.asarray(e), i), (44, 4, 44), leaf_) for e in W.fibonacci(12) if ok(c + np.array(e) * 44)]
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great climbers", "great snail", "great flag", "great little tents", "great ropes", "great ledges")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Notthroughthedoor", "membrane": "Thistimeanet", "cytoplasm": ("Snowflake", "shell"), "sky": "Fillherup"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squirrel", "Mass"), ("Kestrel", "Time"), ("Dryocopus", "Time"), ("Beetle", "Mass"), ("Moth", "Charge"), ("Swallow", "Space"))]
HIVES = []
