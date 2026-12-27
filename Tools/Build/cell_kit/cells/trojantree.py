"""A very big wooden horse on wheels. It has been made in a hurry out of planks and it has stopped right in front of the gate. There is a little door open in its tummy with a rope ladder hanging down, and there are pine trees climbing out, very quietly. There is a wall all the way round the core with towers on it, and there is nobody on the wall, they are all at the party.

There is a label round its neck.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "trojantree"
SEED = 5808
NAME = "Ooh, Is That for Us"
DESCRIPTION = "There was a note on it. It said, sorry about the last ten years. And they all came out and they looked at it. And it was very big, and it had a nice face. And there was one woman who said, do not bring that in here. And they said, oh, here she goes. And she said, I am telling you, there is something in it, I can hear it. And there was. If you put your ear on the leg there was somebody inside saying, stop shoving. And they said, it is a horse. They said, somebody has gone to a lot of trouble. And they took down a bit of the wall to get it through. And there were forty pines in there. They had been in there since Tuesday. There was one with a cough. There was one who needed to go, he had needed to go since before the hill. And it is dark now, and you can hear the party. And there is a little door. And down they come, one, and then another one, and they all get to the bottom, and they stand there. And they are supposed to open the gate. And one of them says, it is nice here. Look, they have got a bit of grass. Fly along the wall, right round the light, under the horse, and say that you did not see anybody."
ORIGIN = {
    "maker": "there is something in it I can hear it",
    "today": "there were forty flora in there and one with a cough",
    "needs": "one of them says it is nice here they have got a bit of grass",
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
    Y = -350; n = 60
    for z in range(4):                                          # outside the gate
        r_ = 690 + 84 * z
        for i in range(n): a = math.tau * i / n; o = ring(a); w.part = "great ground"; w.plate(o * r_ + U * Y, U, np.cross(U, o), (78, 3, math.tau * r_ / n * 0.92), second)
    m = 52; RW = 600; T0 = 9
    for i in range(m):                                           # a wall, all the way round the core
        a = F + math.tau * (i + 0.5) / m; o = ring(a); g = np.cross(U, o); wd = math.tau * RW / m; gate = i in (0, m - 1, 1, m - 2)
        for y in range(4):
            if gate and y < 3: continue
            w.part = "great wall"; w.plate(o * RW + U * (Y + 24 + 43 * y), o, U, (wd * 0.93, 8, 40), leaf_)
        if i % 2: w.plate(o * RW + U * (Y + 196), o, U, (wd * 0.72, 8, 40), leaf_)
    for i in range(T0):                                          # with towers on it
        a = F + 0.32 + (math.tau - 0.64) * i / (T0 - 1); c = ring(a) * (RW + 8); w.part = "great towers"
        for y in range(7): [w.plate(c + ring(math.tau * (k + 0.5 * (y % 2)) / 10 + a) * 62 + U * (Y + 26 + 46 * y), ring(math.tau * (k + 0.5 * (y % 2)) / 10 + a), U, (36, 7, 43), leaf_) for k in range(10)]
        [w.plate(c + ring(math.tau * k / 6 + a) * 66 + U * (Y + 348), ring(math.tau * k / 6 + a), U, (38, 7, 36), leaf_) for k in range(6)]; w.part = "great flags"; w.rod([c + U * (Y + 340), c + U * (Y + 452)], 8, 8, 40, second); f_ = np.cross(U, ring(a)); [w.plate(c + f_ * (22 + 30 * x) + U * (Y + 436 - 5 * x), ring(a), U, (28, 7, 32 - 9 * x), subject) for x in range(3)]
    for z in (-1, 1): a = F + z * 0.21; w.part = "great gate"; g = np.cross(U, ring(a)); dr = W.unit(ring(F) * 0.8 + X * (0.6 if ring(a) @ X > 0 else -0.6)); [w.plate(ring(a) * RW + dr * (26 + 38 * x) + U * (Y + 34 + 58 * y), W.unit(np.cross(U, dr)), U, (35, 10, 55), second) for x in range(3) for y in range(3)]
    o = ring(F + 0.50); hc = o * 805; al = W.unit(-X * (1 if (o @ X) > 0 else -1) * 0.93 + G * 0.36); sd = np.cross(U, al); by = Y + 268; HL = 118; R_ = 84      # a very big wooden horse
    for x in range(7):
        for k in range(12):
            v = math.tau * (k + 0.5) / 12; d = sd * math.cos(v) * 0.86 + U * math.sin(v); s = (x - 3) * 40; bul = 1 - 0.05 * (x - 3) ** 2 * 0.5
            if d @ U < -0.8 and x in (3, 4): continue
            w.part = "great wooden horse"; w.plate(hc + al * s + U * by + d * R_ * bul, W.unit(d), al, (math.tau * R_ / 12 * 0.90, 17, 37), subject)
    for e in (-1, 1): w.part = "great wooden horse"; [w.plate(hc + al * e * 144 + U * by + (sd * math.cos(v) * 0.8 + U * math.sin(v)) * r1, al * e, U, (40, 11, 40), subject) for r1, v in [(0, 0)] + [(44, math.tau * k / 6) for k in range(6)]]
    nk = [hc + al * 112 + U * (by + 44), hc + al * 166 + U * (by + 126), hc + al * 196 + U * (by + 208)]; w.part = "great wooden horse"; T.stem(w, nk, lambda t: 50 - 13 * t, 9, 36, subject, thick=15)
    hd = hc + al * 216 + U * (by + 236); T.stem(w, [hd - al * 30 + U * 12, hd + al * 34 - U * 10, hd + al * 104 - U * 52], lambda t: 38 - 13 * t, 8, 34, subject, thick=11)
    for z in (-1, 1): w.part = "great ears"; w.plate(hd - al * 14 + sd * z * 20 + U * 64, al, U, (17, 10, 42), second); w.part = "great eyes"; w.plate(hd + al * 28 + sd * z * 44 + U * 6, sd * z, U, (21, 9, 21), leaf_)
    for k in range(8): t = k / 7; p = nk[0] + (nk[2] - nk[0]) * t; w.part = "great mane"; w.plate(p - al * (62 - 16 * t) + U * (34 + 8 * t), W.unit(-al + U * 0.4), W.unit(U + 0.6 * al), (14, 11, 30), leaf_)
    for k in range(4): w.part = "great tail"; w.rod([hc - al * 152 + U * (by + 34) + sd * (k - 1.5) * 9, hc - al * 206 + U * (by - 10) + sd * (k - 1.5) * 13, hc - al * 214 + U * (by - 130) + sd * (k - 1.5) * 17], 9, 9, 40, leaf_)
    for x in (-1, 1):
        for z in (-1, 1): L0 = hc + al * x * 106 + sd * z * 46; w.part = "great wooden legs"; w.rod([L0 + U * (by - 78), L0 + U * (Y + 74)], 34, 34, 44, subject); wc = hc + al * x * 112 + sd * z * 92 + U * (Y + 50); w.part = "great wheels"; [w.plate(wc + (al * math.cos(v) + U * math.sin(v)) * 34, sd * z, al * math.cos(v) + U * math.sin(v), (25, 14, 28), leaf_ if k % 2 else second) for k, v in enumerate([math.tau * j / 10 for j in range(10)])]
    w.part = "great cart"; [w.plate(hc + al * (x - 3) * 50 + U * (Y + 62), U, al, (130, 11, 47), second) for x in range(7)]
    lb = nk[1] + al * 48 - U * 66 + sd * 0; w.part = "great label"; [w.plate(nk[1] + (al * 0.8 + sd * e) * 62 - U * (30 + 30 * y), W.unit(al * 0.8 + sd * e), U, (40, 8, 28), leaf_) for e in (0.75, -0.75) for y in range(2)]
    dn = hc + al * 20 + sd * (-1 if sd @ G < 0 else 1) * 40; oz = W.unit(sd * (1 if sd @ G > 0 else -1)); w.part = "great rope ladder"      # out they come
    p0, p1 = hc + al * 20 + U * (by - 92) + oz * 26, hc + al * 20 + U * (Y + 18) + oz * 156; [w.rod([p0 + al * z * 24, p1 + al * z * 24], 7, 7, 40, leaf_) for z in (-1, 1)]; [w.rod([p0 + (p1 - p0) * t - al * 19, p0 + (p1 - p0) * t + al * 19], 8, 8, 36, leaf_) for t in (0.12, 0.31, 0.5, 0.69, 0.88)]
    st = (((-0.2, -1, 0), (0, -1, 0)), ((0.2, -1, 0), (0, -1, 0))); sh = (((-0.35, 0.2, 0.9), (0.45, 0.8, 0.3)), ((0.4, -0.8, 0.4), (0, -1, 0.2))); cr = (((-0.5, 0.2, 0.8), (0, 0.6, 0.9)), ((0.5, -0.6, 0.6), (0, -0.4, 1))); run = (((-0.2, -0.5, 0.9), (0, -1, -0.4)), ((0.2, -0.9, -0.5), (0, -0.7, -0.8)))
    for i, (a, r_, q) in enumerate(((F - 0.14, 830, 0.95), (F - 0.36, 790, 1.15), (F - 0.60, 760, 1.05), (F - 0.84, 740, 1.0), (F - 1.10, 760, 0.95), (F - 1.36, 760, 0.95), (F - 1.7, 780, 0.9), (F - 2.1, 780, 0.9), (F - 2.6, 780, 0.9), (F - 3.1, 780, 0.9), (F - 3.7, 780, 0.9), (F - 4.2, 780, 0.9))): o = ring(a); d = np.cross(U, o); d = d if (ring(a - 0.1) - o) @ d > 0 else -d; tman(o * r_ + U * (Y + 5), W.unit(d + 0.35 * o) if i else o, q, sh if i % 3 == 1 else cr, st if i % 2 else run, (0.20, 0), leaf_ if i % 2 else subject, leaf_, 1, "great pines climbing out", None)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great wooden horse", "great wall", "great towers", "great pines climbing out", "great wheels")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Shields", "membrane": "Tracery", "cytoplasm": ("Shaving", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Iris", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Owl", "Charge"), ("Moth", "Space"), ("Mouse", "Mass"), ("Beetle", "Time"), ("Hare", "Mass"), ("Duskbat", "Space"))]
HIVES = []
