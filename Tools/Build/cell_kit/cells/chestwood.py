"""A chest of drawers that goes all the way round the core, and the wood that it is made of has started growing again. There are four rows of drawers and some of them have been pulled out, with folded things in. There are trees coming up out of the top, with tall spikes of flowers on like foxgloves standing up on their ends. There is a wedding dress hanging on a knob.

Somebody planted it when she was born.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "chestwood"
SEED = 5810
NAME = "It Was the Same Age as Her"
DESCRIPTION = "When you had a little girl you planted one. That was the custom. You put it by the gate, and it is the fastest tree that there is, it went up past her the first summer and she never caught it up. And they measured her on it. And she had her tea under it, and she fell off it, and she told it things. And it had purple flowers on before it had any leaves on. And then she was getting married. And her dad went out there with the saw. And he stood there a long time. That was the custom as well, you cut it down and you made it into a chest of drawers, for her to take with her. It is very light, it does not mind the damp, and it does not burn. There was a fire once, at the other house, and they went back in the morning and everything was gone, and there was that, black all over, and he pulled out a drawer. And her things were in it. And they were not even warm. She has got it in the bedroom. And she says that in April it creaks, and there is a smell. And this morning there was a leaf. Fly along the drawers, right round the light, up in between the flowers, and shut the third one down, it sticks."
ORIGIN = {
    "maker": "it went up past her the first summer and she never caught it up",
    "today": "a flora was made into a chest of drawers for her to take with her",
    "needs": "he pulled out a drawer and her things were not even warm",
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
    K = 12; R0 = 610; yb = -345; hh = 70; W0 = 2 * R0 * math.tan(math.pi / K); T0 = yb + 4 * hh + 14
    for k in range(K):
        a = F + math.pi / K + math.tau * k / K; o = ring(a); g = np.cross(U, o); near_ = abs((a - F + math.pi) % math.tau - math.pi)
        c = ring(a + math.pi / K) * (R0 / math.cos(math.pi / K) + 12); w.part = "great frame"; oc = ring(a + math.pi / K); [w.plate(c + U * (yb + 35 + hh * y), oc, U, (34, 20, hh * 0.92), subject) for y in range(4)]
        for x in range(6): w.part = "great top"; [w.plate(o * (R0 - 10 - 64 * z) + g * (x - 2.5) * W0 / 6.2 * (1 - 0.10 * z) + U * T0, U, g, (59, 12, W0 / 6.2 * 0.93 * (1 - 0.10 * z)), subject) for z in range(2)]; w.plate(o * (R0 + 24) + g * (x - 2.5) * W0 / 6.4 + U * (yb - 14), o, g, (20, 14, W0 / 6.4 * 0.93), subject)
        for y in range(4):                                          # four rows of drawers
            i = 4 * k + y; op = 0 if (i * 7 + 3 * k) % 5 not in (0, 2) else 60 + 46 * ((i * 0.618) % 1); wd = W0 - 48; r_ = R0 + 8 + op; yy = yb + 35 + hh * y; w.part = "great drawers"
            for x in range(4): w.plate(o * r_ + g * (x - 1.5) * wd / 4 + U * yy, o, g, (hh * 0.80, 9, wd / 4 * 0.94), second)
            for z in (-1, 1): w.part = "great knobs"; w.plate(o * (r_ + 17) + g * z * wd * 0.25 + U * yy, o, U, (22, 16, 22), leaf_)
            if op:
                w.part = "great drawers"; [w.plate(o * (r_ - op / 2 - 4) + g * z * (wd / 2 - 5) + U * yy, g, o, (hh * 0.66, 7, op * 0.86), second) for z in (-1, 1)]; [w.plate(o * (r_ - op / 2 - 4) + g * (x - 1.5) * wd / 4.4 + U * (yy - 26), U, o, (wd / 4.4 * 0.92, 6, op * 0.84), second) for x in range(4)]
                w.part = "great folded things"; [w.plate(o * (r_ - op / 2 - 4) + g * (x - 1) * wd / 3.5 + U * (yy - 11 + 13 * z), W.unit(U + 0.08 * g * math.sin(5 * x + z)), g, (op * 0.62, 9, wd / 3.5 * 0.78), (leaf_, subject, leaf_)[(x + z + i) % 3]) for x in range(3) for z in range(4 if y == 3 else 3)]
    def foxglove(b, H, rad, q, i):                                 # with tall spikes of flowers on
        ln = ring(2.4 * i); w.part = "great trunks"; pts = [b - U * 2, b + U * H * 0.5 + ln * 12 * q, b + U * H - ln * 4 * q]; T.stem(w, pts, lambda t: rad * (1 - 0.4 * t), 8, 36, subject, thick=9); n_b = 6
        for k in range(n_b):
            v = math.tau * k / n_b + i; d = ring(v); y0 = H * (0.62 + 0.36 * (k % 3) / 3); e = b + U * (y0 + 62 * q) + d * (86 + 14 * (k % 2)) * q; w.part = "great branches"; w.rod([b + U * y0 + d * rad * 0.8, b + U * (y0 + 16 * q) + d * 50 * q, e], 11 * q, 11 * q, 32, subject)
            for z in range(5): r2 = (24, 21, 17, 12, 7)[z] * q; m = (5, 5, 4, 4, 3)[z]; w.part = "great spikes of flowers"; [w.plate(e + U * (14 + 25 * z) * q + ring(math.tau * (j + 0.5 * z) / m) * r2, W.unit(ring(math.tau * (j + 0.5 * z) / m) - 0.5 * U), W.unit(U + 0.5 * ring(math.tau * (j + 0.5 * z) / m)), (20 * q, 6, 26 * q), leaf_) for j in range(m)]
            w.part = "great leaves"; p = b + U * (y0 - 8 * q) + ring(v + 0.5) * 66 * q; w.plate(p, W.unit(U + 0.5 * ring(v + 0.5)), ring(v + 0.5), (44 * q, 5, 52 * q), second)
        e = b + U * (H + 10 * q)
        for z in range(6): r2 = (27, 25, 21, 16, 11, 6)[z] * q; m = (6, 5, 5, 4, 4, 3)[z]; w.part = "great spikes of flowers"; [w.plate(e + U * (14 + 26 * z) * q + ring(math.tau * (j + 0.5 * z) / m) * r2, W.unit(ring(math.tau * (j + 0.5 * z) / m) - 0.5 * U), W.unit(U + 0.5 * ring(math.tau * (j + 0.5 * z) / m)), (21 * q, 6, 27 * q), leaf_) for j in range(m)]
    foxglove(ring(F + 0.62) * 590 + U * (T0 + 8), 235, 32, 1.45, 0); foxglove(ring(F - 0.60) * 585 + U * (T0 + 8), 120, 20, 1.0, 1)
    for i in range(11): a = F + 1.18 + (math.tau - 2.3) * i / 10; foxglove(ring(a) * 585 + U * (T0 + 8), 175 + 75 * math.sin(2.3 * i), 20, 0.98, i + 2)
    o = ring(F - 0.27); c = o * 790 + U * (yb + 250); f = W.unit(G * 0.9 - X * 0.2); sd = np.cross(U, f)      # a wedding dress
    w.part = "great wedding dress"
    for y in range(9):
        r2 = (24, 20, 17, 26, 40, 56, 72, 88, 100)[y]; m = max(7, int(r2 / 5.2)); dp = 0.62
        for j in range(m): v = math.tau * (j + 0.5 * (y % 2)) / m; d = f * math.cos(v) * dp + sd * math.sin(v); dd = W.unit(f * math.cos(v) + sd * math.sin(v) * dp); w.plate(c - U * 27 * y + d * r2, W.unit(dd + (0.45 * U if y > 2 else 0 * U)), W.unit(U - (0.45 * dd if y > 2 else 0 * U)), (math.tau * r2 * 0.82 / m * 0.92, 7, 26), leaf_)
    for z in (-1, 1): w.rod([c + sd * z * 22 + U * 8, c + sd * z * 54 - U * 22, c + sd * z * 62 - U * 66], 15, 13, 26, leaf_)
    w.part = "great hanger"; w.rod([c + U * 24 - sd * 34, c + U * 42, c + U * 24 + sd * 34], 7, 7, 30, subject); w.rod([c + U * 46, c + U * 74 - o * 40, c + U * 60 - o * 130], 6, 6, 30, subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great drawers", "great knobs", "great folded things", "great spikes of flowers", "great wedding dress")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Treasurechest", "membrane": "Stilldrawingit", "cytoplasm": ("Petal", "even"), "sky": "Listening"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Charge"), ("Swallow", "Space"), ("Beetle", "Mass"), ("Bee", "Time"), ("Mouse", "Mass"), ("Hummingbird", "Space"))]
HIVES = []
