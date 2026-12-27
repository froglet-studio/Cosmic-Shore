"""A tree that everybody thinks is on fire. It has not got a crown like other trees, it has got great puffs of smoke, pink ones, going round the core in both directions and drifting off at the ends. There is a fire engine, and there are three firemen with a hose, and they have got it very wet. There is a ladder up.

It has told them.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "smoketree"
SEED = 5817
NAME = "I Am Not, I Always Look Like This"
DESCRIPTION = "It is every June. It has not even got its slippers on, and there is a bell, and there they all are on the lawn. And there is one with an axe. And it says, I am not, you know. I am not on fire. I always look like this. And they say, that is what the last one said. And it gets it full in the face. And they are ever so nice about it afterwards, they always are. One of them says, my mum had one of those. They have a cup of tea. They let the little boy sit in the front. And then they have gone, and it is dripping, and it is so quiet, and the sun comes round the side of the house, right through it. And it is pink. And there is a kind of a gold bit round the edge. And you would swear. You would absolutely swear. And next door she gets up, and she draws the curtain, and she looks out. And she goes to the phone. Fly in through the smoke, right round the light, under the hose and up the ladder, and tell them it is all right."
ORIGIN = {
    "maker": "a flora says I am not on fire and they say that is what the last one said",
    "today": "every June there is a bell and there they all are on the lawn",
    "needs": "it gets it full in the face and they have a cup of tea",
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
    Y = -345; TA = F + 0.60; turf(Y, 560, 5, 88, second, "great lawn", n=72, thick=3); o = ring(TA); b = o * 785 + U * (Y + 4)
    for x in (-1, 0, 1): w.part = "great trunk"; g = np.cross(U, o); T.stem(w, [b + g * x * 26, b + g * x * 46 + U * 110, b + g * x * 34 + U * 230, b + g * x * 60 + U * 340], lambda t: 30 - 12 * t, 8, 42, second, thick=8, furrow=0.16)
    fs = boughs(TA, ((20, 640, 0.95, 1.9), (170, 640, 2.2, 1.55), (330, 600, 1.35, 2.35)), R=785, w0=27, dom=second, tag="great boughs", thick=8); k_ = 0
    for f, z, sp, k in fs:                                         # great puffs of smoke
        m = int(3 + sp * 3.4)
        for i in range(m):
            t = 0.10 + 0.90 * i / (m - 1); p = f(t); o_ = W.unit(p - U * (p @ U)); g = np.cross(U, o_); an = (math.atan2(p @ G, p @ X) - F + math.pi) % math.tau - math.pi
            if abs(an) < 0.27 and p @ U < 190: continue
            R_ = 62 - 16 * t; c = p + U * 62 + o_ * 26; dm = subject if (k_ % 3) else leaf_; k_ += 1; dr = np.cross(U, o_) * z
            for j in range(4):                                     # every one is a curl
                cc = c + (dr * 30 * j + U * (10 * j + 24 * math.sin(1.7 * j + i))) ; r2 = R_ * (1, 0.80, 0.60, 0.42)[j]; q = int(30 * (r2 / 60) ** 2) + 9; w.part = "great smoke"
                for e in W.fibonacci(q):
                    e = np.asarray(e); h = cc + e * r2; s_ = W.unit(np.cross(e, dr + 0.3 * U)); (j == 0 or np.linalg.norm(h - (c + (dr * 30 * (j - 1) + U * (10 * (j - 1) + 24 * math.sin(1.7 * (j - 1) + i))))) > R_ * (1, 0.80, 0.60, 0.42)[j - 1] * 0.95) and ok(h) and w.plate(h, W.unit(e + 0.4 * s_), s_, (25, 5, 34), dm)
            for j in range(3): w.part = "great wisps"; q0 = c + dr * (118 + 12 * j) + U * (40 + 22 * j); t > 0.6 and w.rod([q0, q0 + dr * 34 + U * 26, q0 + dr * 62 + U * 18, q0 + dr * 88 + U * 40], 9, 5, 32, dm)
    a1 = F - 0.62; e = ring(a1) * 830 + U * (Y + 6); f = np.cross(U, ring(a1)); f = f if f @ X < 0 else -f; f = W.unit(f * 0.9 + G * 0.35); sd = np.cross(U, f); E_ = lambda x, y, z: e + f * x + U * y + sd * z       # a fire engine
    w.part = "great fire engine"
    for x in range(7):
        for z in (-1, 1): w.plate(E_((x - 3) * 42, 52, z * 58), sd, f, (46, 10, 40), subject); w.plate(E_((x - 3) * 42, 88, z * 58), sd, f, (20, 12, 40), leaf_); (x < 5) and w.plate(E_((x - 3) * 42, 116, z * 58), sd, f, (30, 10, 40), subject)
        [w.plate(E_((x - 3) * 42, 134 if x < 5 else 176, (j - 1) * 38), U, f, (36, 8, 40), subject) for j in range(3)]
    for z in (-1, 1): [w.rod([E_(x, 104, z * 58), E_(x, 170, z * 58)], 11, 11, 34, subject) for x in (70, 144)]; w.plate(E_(107, 138, z * 58), sd, f, (58, 6, 58), leaf_)
    for j in range(3): w.plate(E_(151, 56, (j - 1) * 38), f, U, (36, 10, 52), subject); w.plate(E_(151, 98, (j - 1) * 38), f, U, (36, 10, 26), leaf_); w.plate(E_(151, 142, (j - 1) * 38), f, U, (36, 6, 54), second); w.plate(E_(-151, 82, (j - 1) * 38), f, U, (36, 10, 98), subject)
    w.part = "great bell"; [w.plate(E_(110, 200, 0) + ring(v) * 14, W.unit(ring(v) + 0.3 * U), U, (16, 7, 28), leaf_) for v in np.arange(6) * math.tau / 6]
    for x in (-96, 96):
        for z in (-1, 1): w.part = "great wheels"; [w.plate(E_(x, 24, z * 66) + (f * math.cos(v) + U * math.sin(v)) * 24, f * math.cos(v) + U * math.sin(v), sd, (17, 9, 20), leaf_) for v in np.arange(9) * math.tau / 9]
    l0 = E_(-60, 146, 0); l1 = lift(ring(F - 0.80) * 760 + U * 250); dl = W.unit(l1 - l0); sl = W.unit(np.cross(dl, G)); w.part = "great ladder"; LL = np.linalg.norm(l1 - l0); [w.rod([l0 + sl * z * 21, l1 + sl * z * 15], 9, 9, 50, leaf_) for z in (-1, 1)]; [w.rod([l0 + dl * (18 + 27 * j) - sl * 17, l0 + dl * (18 + 27 * j) + sl * 17], 7, 7, 40, leaf_) for j in range(int(LL / 27) - 1)]
    FM = ["..yyyy.....",".yyyyyyy...","..ffff.....","..fxfx.....","..ffff.....",".aaaaaa....",".ayaayaaaa.",".aaaaaaaaaf","..aaaa.....","..yyyy.....","..aaaa.....","..bbbb.....","..bb.bb....",".bb..bb....",".ss..sss..."]; H_ = []
    for j, (a, r_, c_) in enumerate(((F + 0.17, 850, 14), (F - 0.03, 865, 12.5), (F - 0.19, 855, 12))): p = ring(a) * r_ + U * (Y + 6); cut(FM, p, -X, U, c_, dict(y=leaf_, f=leaf_, x=second, a=subject, b=second, s=leaf_), "great firemen", 30); H_.append(p - X * c_ * 4.6 + U * c_ * 7.0 + G * 22)
    w.part = "great hose"; w.rod([H_[0] - X * 34 + U * 8, H_[0], H_[1], H_[2], H_[2] + X * 40 - U * 60, E_(-120, 20, 90)], 17, 17, 34, subject); s0 = H_[0] - X * 40 + U * 10; s1 = b + U * 330 - o * 50 + G * 60   # and it is on
    for j in range(5):
        pts = [s0 + (s1 - s0) * t + U * 120 * math.sin(math.pi * t) + (X * math.cos(j * 1.26) + U * math.sin(j * 1.26)) * (5 + 34 * t) for t in np.linspace(0.05, 1, 9)]; w.part = "great water"; w.rod(pts, 9, 7, 34, leaf_)
    for i in range(40): v = i * W.GOLDEN; p = b + ring(v) * (70 + 90 * math.sqrt((i + 0.5) / 40)) + U * 8; w.part = "great puddle"; w.plate(p, U, ring(v), (34, 4, 34), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great smoke", "great boughs", "great fire engine", "great firemen", "great water")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Campervan", "membrane": "Dragonsiege", "cytoplasm": ("Noongun", "even"), "sky": "Soot"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Rose", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Charge"), ("Swallow", "Space"), ("Beetle", "Mass"), ("Mouse", "Time"), ("Squirrel", "Mass"), ("Bee", "Space"))]
HIVES = []
