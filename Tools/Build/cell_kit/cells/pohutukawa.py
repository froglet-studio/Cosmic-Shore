"""A pohutukawa on the edge of a cliff by the sea, in flower, and it is Christmas, and it is boiling hot. The tree is leaning right out over nothing and its boughs go round the core on both sides, all covered in flowers like shaving brushes. The roots come down the front of the cliff like ropes, and there are people climbing down them to the beach. There is a Father Christmas in shorts.

It always flowers in the right week. It has got it written down.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "pohutukawa"
SEED = 5839
NAME = "It Is Boiling Hot and It Is Christmas"
DESCRIPTION = "He has come straight from work. He has done the whole of the rest of the world, in the snow, in the big coat, with the boots, and this is the last one. And it is thirty one degrees. And there is a tree there, it is hanging off the cliff by its fingers, and it is bright red all over, it has been getting ready since October. And he takes off the coat. And he hangs it on the tree. And he takes off the boots. And there is a noise that a man makes when he takes off the boots. And there is a beach, and somebody is cooking something, and somebody has buried their uncle. And they say, do you want a sausage. And he has not got a chimney to go down, so he goes down the roots. And the reindeer have gone in up to the knees. And the tree drops a few on him. It goes tick, tick, tick, all over the sand, it is red as far as the water. And he says to it, how do you stay up there. And it says, I do not look down. And he falls asleep, and somebody draws round him with a stick. Fly in over the edge, out along the boughs with the red coming down, right round the light, and hang up your coat."
ORIGIN = {
    "maker": "the flora is hanging off the cliff by its fingers and it does not look down",
    "today": "he takes off the big coat and he hangs it on the flora",
    "needs": "it always flowers in the right week because it has got it written down",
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
    TA = F + 0.95; o0 = ring(TA); g0 = np.cross(U, o0); g0 = g0 if g0 @ X > 0 else -g0; Y0 = -70      # the cliff, and the top of it
    def cl(x, y): return ring(TA + x) * (820 + 26 * math.sin(9 * x + y / 70) + 34 * math.sin(4 * x) + (Y0 - y) * -0.10) + U * y
    for i in range(22):
        x = -0.52 + 1.04 * i / 21
        for j in range(9): y = Y0 - 34 - 62 * j; p = cl(x, y); w.part = "great cliff"; ok(p) and w.plate(p, W.unit(-ring(TA + x) + 0.35 * np.cross(U, ring(TA + x)) * math.sin(2.3 * i + j) + 0.2 * U * math.sin(3 * j + i)), U, (38, 9, 58), second if (i * 3 + j * 2) % 7 else leaf_)
        for j in range(3): p = ring(TA + x) * (846 + 74 * j) + U * (Y0 + 6 * math.sin(i)); w.part = "great top of the cliff"; ok(p) and w.plate(p, U, ring(TA + x), (39, 7, 68), leaf_)
    b = cl(0, Y0) + U * 6 + o0 * 30; w.part = "great leaning trunk"
    k0 = lift(b + U * 110 - o0 * 40, 560); T.stem(w, [b, b + U * 60 - o0 * 10, k0], lambda t: 62 - 10 * t, 11, 40, second, thick=8, furrow=0.2)
    BS = []; ends = []
    for k, (y1, sp, z, rr) in enumerate(((150, 2.7, 1, 700), (300, 2.3, 1, 640), (60, 2.0, 1, 800), (190, 2.5, -1, 710), (330, 2.0, -1, 630), (80, 2.1, -1, 800), (420, 1.2, 1, 560))):
        f = lambda t, y1=y1, sp=sp, z=z, rr=rr, k=k: (k0 + (ring(TA + z * 0.16) * rr + U * (y1 * 0.6 + 30) - k0) * min(1, t / 0.12)) if t < 0.12 else ring(TA + z * (0.16 + sp * (t - 0.12) / 0.88)) * (rr + 22 * math.sin(8 * t + k)) + U * (y1 * 0.6 + 30 + (y1 * 0.4 - 30) * math.sin(math.pi * min(1, t * 0.9)) - 90 * t * t)
        w.part = "great leaning trunk"; T.stem(w, [lift(f(t), 540) for t in np.linspace(0, 1, 22)], lambda t: 34 - 24 * t, 7, 46, second, thick=7, furrow=0.16); BS.append(f)
        for j in range(11):                                         # clumps of leaves, with shaving brushes all over them
            t = 0.20 + 0.80 * j / 10; p = lift(f(t), 540); o = W.unit(p); c = lift(p + U * 26 + o * 14 * math.sin(3 * j + k), 560); R_ = 62 + 12 * math.sin(2 * j + k); w.part = "great leaves"
            for e in W.fibonacci(16):
                e = np.asarray(e); q = c + (e * R_) * np.array([1, 1, 1]) * 0.9
                if e @ U > -0.35 and ok(q): w.plate(q, W.unit(e + 0.2 * U), T.round_about(e, j), (30, 6, 36), leaf_)
            for h in range(5):
                v = math.tau * h / 5 + j; e = W.unit(U * (0.9 if h % 2 else 0.35) + ring(v)); q = c + e * (R_ + 12); x = T.round_about(e, 0.4); x = W.unit(x - e * (x @ e)); y_ = np.cross(e, x); w.part = "great red flowers"
                [ok(q + W.unit(e + 0.75 * (x * math.cos(a) + y_ * math.sin(a))) * 27) and w.plate(q + W.unit(e + 0.75 * (x * math.cos(a) + y_ * math.sin(a))) * 27, x * -math.sin(a) + y_ * math.cos(a), W.unit(e + 0.75 * (x * math.cos(a) + y_ * math.sin(a))), (13, 9, 36), subject) for a in np.arange(7) * math.tau / 7]
    for i in range(9):                                              # roots, like ropes, down the front of the cliff
        x = -0.40 + 0.80 * i / 8; w.part = "great ropes of roots"; T.stem(w, [b - o0 * 20 + U * 24, cl(x * 0.4, Y0 + 26) - ring(TA + x * 0.4) * 20] + [cl(x * (0.6 + 0.4 * t) + 0.02 * math.sin(6 * t + i), Y0 - 60 - 430 * t) - ring(TA + x) * (30 + 7 * math.sin(5 * t + i)) for t in np.linspace(0, 1, 6)], lambda t: 14 - 6 * t, 5, 42, second, thick=8)
    CL = ["...hhh...","..hhhhh..","..hfff..f","...fff.ff","..aaaaaa.","faaaaaa..","ff.aaa...","..bbbb...","..bb.bb..",".ff..bbb.",".......ff"]
    for x, y, q in ((-0.22, -330, 13), (0.16, -230, 13), (-0.34, -470, 13)): o = ring(TA + x); cut(CL, cl(x, y) - o * 66, g0, U, q, dict(h=second, f=leaf_, a=subject, b=leaf_), "great people on the roots", 28)
    Yb = -560; w.part = "great beach"; [ok(ring(a) * r_ + U * (Yb + 5 * math.sin(4 * a))) and w.plate(ring(a) * r_ + U * (Yb + 5 * math.sin(4 * a)), U, ring(a), (r_ * 0.084, 4, 84), leaf_ if r_ > 420 else second) for r_ in (120, 210, 300, 390, 480, 570, 660, 750) for a in np.arange(0, math.tau - 0.05, math.tau / max(9, int(math.tau * r_ / 92)))]
    SX = ["......rr......",".....rrrr.....","....wwwwwww...","....fxffxf....","....ffnnff....","...wwwwwwww...","...wwwwwwww...","....wwwwww....","..ffwwwwwwff..",".fffffwwfffff.",".ff.ffffff.ff.",".ff.ffffff.ff.","....rrrrrr....","....rrrrrr....","....rr..rr....","....ff..ff....","....ff..ff....","...fff..fff..."]; cut(SX, ring(F - 0.10) * 640 + U * (Yb + 8), X, U, 17, dict(r=subject, w=leaf_, f=second, x=leaf_, n=subject), "great Father Christmas in shorts", 44)
    for i in range(44): v = 2.4 * i; r_ = 250 + 520 * ((i * 0.7549) % 1); p = ring(v) * r_ + U * (Yb + 14); w.part = "great red all over the sand"; ok(p) and w.plate(p, U, ring(3 * i), (10, 7, 28), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great Father Christmas in shorts", "great people on the roots", "great red flowers", "great ropes of roots", "great leaning trunk", "great leaves")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Otherwayround", "membrane": "Spillikins", "cytoplasm": ("Petal", "even"), "sky": "Trench"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Marram", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Space"), ("Bee", "Space"), ("Moth", "Charge"), ("Gecko", "Mass"), ("Kestrel", "Time"), ("Crab", "Mass"))]
HIVES = []
