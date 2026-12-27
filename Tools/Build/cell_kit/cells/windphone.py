"""A white telephone box on a hill, with pine trees round it, and the sea. There is a black telephone in it with a dial. There is a wire coming out of the back, and it goes up into the pines and right round the core, and then it stops. It is not joined on to anything. There is somebody in the box, and there is somebody waiting outside.

It is for ringing up people who have gone.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "windphone"
SEED = 5769
NAME = "It Is Not Joined On to Anything"
DESCRIPTION = "He put it in the garden. He got it second hand, and he painted it, and he put a telephone in it, and he did not have it connected. His cousin had died. He wanted to say something to him, and it was not the sort of a thing that you can say to a wall. So he picked it up and he dialled the old number. It goes round, it is one of those, it takes a long time to come back from a nine. And he said it. And the wind had it. And after that there was the wave, and then everybody in the town had somebody. And they came up the hill. There was not a notice. There is a path now. There is a boy who comes to tell his grandad what he got for maths. There is a lady, she never says anything, she just holds it. They wait outside for each other, and they look at the sea and do not listen. And nobody has ever said, but it is not plugged in. The pines have all got it, they do it all day long, that noise, you would think that there was somebody just about to pick up. Fly along the wire, right round the light, up the hill, and go in if you want to, you do not have to know what you are going to say."
ORIGIN = {
    "maker": "he did not have it connected and the wind had it",
    "today": "nobody has ever said but it is not plugged in",
    "needs": "the pines make a noise as if somebody was just about to pick up",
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
    hill = lambda a, r_: -372 + 120 * math.exp(-(((a - F - 0.42 + math.pi) % math.tau - math.pi) / 0.62) ** 2) * math.exp(-((r_ - 790) / 170) ** 2)
    n = 84
    for z in range(6):                                          # a hill, and then the sea
        r_ = 540 + 82 * z
        for i in range(n):
            a = math.tau * i / n; o = ring(a); sea = abs((a - F - 0.42 + math.pi) % math.tau - math.pi) > 1.35; y = hill(a, r_) + (8 * math.sin(5 * a + 1.4 * z) if sea else 0); s_ = (hill(a, r_ + 20) - hill(a, r_ - 20)) / 40; w.part = "great sea" if sea else "great hill"; p = o * r_ + U * y
            ok(p) and w.plate(p, W.unit(U - o * s_), np.cross(U, o), (76 if not sea else 60 if (i + z) % 3 else 30, 5, math.tau * r_ / n * 0.92), leaf_ if sea else second)
    a0 = F + 0.42; o = ring(a0); f = W.unit(o * 0.7 + X * 0.5 + G * 0.35); f = W.unit(f - U * (f @ U)); sd = np.cross(U, f); c = o * 780 + U * (hill(a0, 780) + 6); W_, H_ = 150, 372
    for x in (-1, 1):                                           # a white telephone box
        for z in (-1, 1): w.part = "great white box"; b = c + sd * x * W_ / 2 + f * z * W_ / 2; w.rod([b, b + U * H_], 19, 19, 46, leaf_)
    for y in range(0, 6):
        for q, e in ((f, sd), (-f, sd), (sd, f), (-sd, f)):
            if q is f and y < 5: continue
            p = c + q * W_ / 2 + U * (16 + (H_ - 34) * y / 5); w.part = "great white box"; w.plate(p, q, e, (13, 11, W_ - 30), leaf_)
            y < 5 and [w.plate(c + q * W_ / 2 + e * x * 26 + U * (16 + (H_ - 34) * (y + 0.5) / 5), q, U, (8, 8, (H_ - 34) / 5 - 18), leaf_) for x in (-1, 1)]
    for k in range(3): R_ = W_ / 2 + 22 - 26 * k; w.part = "great box roof"; [w.plate(c + U * (H_ + 14 + 18 * k) + sd * x * R_ * 0.5 + f * z * R_ * 0.5, U, f, (R_ * 0.92, 15, R_ * 0.92), subject if k != 1 else leaf_) for x in (-1, 1) for z in (-1, 1)]
    dr = c + f * W_ / 2 - sd * W_ / 2; dv = W.unit(f * 0.9 - sd * 0.35)                               # its door is open
    for y in range(6): w.part = "great box door"; w.plate(dr + dv * 72 + U * (16 + (H_ - 34) * y / 5), np.cross(U, dv), dv, (13, 10, 118), leaf_)
    for x in (12, 132): w.rod([dr + dv * x + U * 16, dr + dv * x + U * (H_ - 18)], 14, 12, 46, leaf_)
    sh = c - f * 46 + U * 150; w.part = "great shelf"; w.plate(sh, U, sd, (46, 9, 104), second)
    t0 = sh + U * 34 + sd * 26; w.part = "great black telephone"; w.plate(t0, U, sd, (38, 46, 52), subject)
    [w.plate(t0 + f * 25 + (sd * math.cos(v) + U * math.sin(v)) * 14, f, -sd * math.sin(v) + U * math.cos(v), (7, 8, 11), leaf_) for v in [math.tau * k / 8 for k in range(8)]]
    who = ["....hhhh....","...hhhhhh...","...hhffff...","...hffffxt..","....ffff.t..","....fff.tt..","...aaaaaaf..","..aaaaaaaa..","..aaaaaaa...","..aaaaaa....","..aaaaaa....","..aaaaaaa...","..aaaaaaaa..","...bb.bb....","...bb.bb....","...bb.bb....","...ss.sss..."]; cut(who, c + f * 6 - sd * 14 + U * 12, sd, U, 12.4, dict(h=second, f=leaf_, x=second, t=subject, a=subject, b=second, s=second), "great one in the box", 34)
    who2 = ["....hhhh....","...hhhhhh...","...hhhfff...","...hhfffx...","....ffff....","....aaaa....","...aaaaaa...","..aaaaaaaa..","..aaaaaaaa..","..aa.aaaaa..","..aaaaaaff..","..aaaaaa....","..aaaaaa....","..aaaaaa....","...b..b.....","...b..b.....","...ss.ss...."]; a = F - 0.02; cut(who2, ring(a) * 800 + U * (hill(a, 800) + 8), X, U, 12.4, dict(h=leaf_, f=leaf_, x=second, a=subject, b=leaf_, s=leaf_), "great one waiting", 34)
    w.part = "great bench"; b = ring(F - 0.24) * 820 + U * (hill(F - 0.24, 820) + 8); w.plate(b + U * 44, U, X, (44, 10, 150), subject); [w.plate(b + X * x * 54 + U * 20, X, U, (38, 12, 38), subject) for x in (-1, 1)]
    pines = [(F + 0.92, 790, 520, 27, 40), (F + 1.24, 860, 470, 24, -30), (F + 0.72, 960, 480, 22, 20), (F - 0.62, 850, 430, 23, -50), (F - 0.92, 790, 400, 21, 40), (F + 1.62, 800, 420, 21, 40)] + [(F + 2.1 + 2.9 * i / 8, 890 + 40 * (i % 2), 330 + 70 * ((i * 0.7549) % 1), 18, 60 * math.sin(2 * i)) for i in range(9)]; tops = []
    for i, (a, r_, H, R, l) in enumerate(pines):                # pines, that the wind has had
        o_ = ring(a); g = np.cross(U, o_); b = o_ * r_ + U * (hill(a, r_) + 2); tp = b + U * H + g * l; pth = [b, b + U * H * 0.35 - g * l * 0.4, b + U * H * 0.7 + g * l * 0.7, tp]; w.part = "great pine trunks"; T.stem(w, pth, lambda t: R * (1.1 - 0.5 * t), 7, 36, subject, thick=8); tops.append(b + U * H * 0.60 + g * l * 0.4 - o_ * 30)
        for k in range(7):
            v = 2.4 * k + i; d = X * math.cos(v) + G * math.sin(v); s = pth[2] + (tp - pth[2]) * (k / 6); e = lift(s + d * (120 - 8 * k) + U * 22, 600.0); w.part = "great pine boughs"
            if not ok(e): continue
            w.rod([s, e], 9, 9, 46, subject)
            for j in range(13): u = np.asarray(W.fibonacci(13)[j]); q = e + u * np.array([66, 21, 66]); w.part = "great pine cloud"; ok(q) and np.linalg.norm(q) > 500 and w.plate(q, W.unit(u * np.array([0.6, 1.4, 0.6])), T.round_about(u, j), (31, 7, 40), second)
    bk = c - f * W_ / 2 + U * (H_ - 30)                          # the wire, that is not joined on to anything
    def wire(t): a = a0 + 0.16 + math.tau * 1.30 * t; return ring(a) * (720 - 130 * t) + U * (40 + 150 * t - 34 * abs(math.sin(math.pi * 9 * t)) + 40 * math.sin(5 * t))
    st_ = wire(0); w.part = "great wire"; w.rod([bk, (bk + st_) / 2 - U * 16, st_], 10, 10, 52, leaf_); K = 104
    for i in range(K):
        t = (i + 0.5) / K; p = wire(t); d = W.unit(wire(min(1, t + 0.003)) - wire(max(0, t - 0.003))); w.plate(p, T.round_about(d, 0), d, (13, 13, math.tau * 1.30 * 655 / K * 0.92), leaf_)
    e = wire(1.0); d = W.unit(wire(1.0) - wire(0.99)); w.part = "great end of the wire"; [w.plate(e + d * 26 + T.round_about(d, 0) * 15 * math.cos(v) + np.cross(d, T.round_about(d, 0)) * 15 * math.sin(v), T.round_about(d, 0), W.unit(d + 0.5 * (T.round_about(d, 0) * math.cos(v) + np.cross(d, T.round_about(d, 0)) * math.sin(v))), (8, 8, 38), subject) for v in (0, 1.57, 3.14, 4.71)]
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great wire", "great black telephone", "great one in the box", "great one waiting")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Phonebox", "membrane": "Captainsbeard", "cytoplasm": ("Blurryphotograph", "even"), "sky": "Moosemorning"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "CottonGrass", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Charge"), ("Swallow", "Space"), ("Beetle", "Mass"), ("Moth", "Time"), ("Crab", "Mass"), ("Kestrel", "Space"))]
HIVES = []
