"""A pear tree with the core in it, and a partridge on the top. It was a present. And there is a queue going round and round the outside, all the way down, of everything else that he has sent her, and it is only the sixth of January.

There are fifty people in it, and most of them are leaping.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "partridge"
SEED = 5627
NAME = "It Was Only Going to Be a Partridge"
DESCRIPTION = "It was very nice of him. She had said that she liked pears. And so on the first day there was a tree and there was a bird in it. She put it by the window. And the next day he sent two doves, and another partridge, and another tree. And she wrote back, thank you, that is plenty. He did not get the letter. By Friday it was rings, and that was all right, but it was also geese. They were laying. She had nowhere to put the swans, she ran a bath. And then it was all people. They have brought their own cows. She has got eleven men on the landing with pipes, and there are twelve who have only got drums, and nobody has said who is giving them all their lunch. If you add it up it is three hundred and sixty four things. That is one for every day of the year, and then a day off. Fly in and round the light and mind the pears, and then right down the queue. She is behind the door with the lights off."
ORIGIN = {
    "maker": "a thank you letter, and another one",
    "today": "a flora was a present",
    "needs": "a flora has got a partridge in it, and it is staying",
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
    pear = []
    w.part = "great trunk"; T.stem(w, [U * -900, U * -660 + X * 20, U * -470], lambda t: 62 - 10 * t, 11, 46, second, thick=9, furrow=0.12)
    for m in range(8):                                          # it was a present
        a = math.pi / 2 + math.tau * (m + 0.5) / 8; o = ring(a); s = ring(a + 1.571); q = math.sin(2.6 * m)
        pts = [o * 40 + U * -480, o * 460 + U * -270, o * 575 + U * (10 + 40 * q) + s * 30 * q, o * (480 + 20 * q) + U * 330, o * 250 + U * (520 + 20 * q)]; w.part = "great boughs"; T.stem(w, pts, lambda t: 31 - 17 * t, 8, 48, second, thick=8, furrow=0.1); pp = W.resample(pts, 58)
        for i, p in enumerate(pp[3:]):
            u_ = W.unit(p); d = W.unit(pp[min(len(pp) - 1, i + 4)] - pp[i + 2]); sd = W.unit(np.cross(u_, d))
            for z in (-1, 1): ax = W.unit(sd * z + d * 0.5 + u_ * 0.35); e = p + ax * 66 + u_ * 12; w.part = "great leaves"; ok(e) and np.linalg.norm(e) > 480 and w.plate(e, W.unit(u_ - ax * 0.3), ax, (38, 9, 66), leaf_)
            if i % 4 == (m % 4): pear.append(p + u_ * 62 - U * 34)
    for c in pear:
        for e in W.fibonacci(30): e = np.asarray(e); k = 1 - 0.30 * e[1] if e[1] > 0 else 1.0; p = c + np.array([e[0] * 40 * k, e[1] * (62 if e[1] > 0 else 40), e[2] * 40 * k]); w.part = "great pears"; ok(p) and np.linalg.norm(p) > 470 and w.plate(p, W.unit(e), W.unit(np.cross(e, X + 0.2 * G)), (24, 11, 24), subject)
    bird = ["..........nn....",".........nnnn...",".........nenrr..",".........nnn....","n.......nnnn....","nnn..nnnnnnn....","nnnnnnnnnnnnn...",".nnbbnbbnbnnn...","..nnbbnbbnnnn...","...nnnnnnnnn....",".....nnnnn......",".......l.l......","......ll.ll....."]
    cut(bird, U * 530 + G * 40, X, U, 21, dict(n=second, e=leaf_, r=subject, b=subject, l=subject), "great partridge", 60)
    dove = ["....nn..","....nnnn","nn.nnn..","nnnnnn..",".nnnnn..","...l...."]; hen = [".nn......","nnnn...n.",".nn...nn.",".nnnnnnn.",".nnnnnnn.","..nnnnn..","...l.l..."]; caller = dove; goose = [".nn.....","nnn.....","..n.....","..n...n.","..nnnnnn","..nnnnn.","...nnn..","...ooo.."]; swan = [".nn......","nnnn.....","n..n.....","...n.....","..nn..nn.",".nn.nnnnn",".nnnnnnn.","..nnnnn.."]; gold = [".nnnn.","nn..nn","n....n","n....n","nn..nn",".nnnn."]
    maid = ["..hh............","..ff.......c..c.","..bb.......cccc.","..bbb.cccccccc..","..bbbaccccccc...","..bbbbccccccc...","..sssscc...cc...","..s.sucu...cc..."]; lady = ["...hh...","...ff..a","a..bb.a.",".aabbb..","...bb...","..ssss..",".ssssss.","sssssss.","ssssssss","...l.l.."]; lord = ["....hh..a","....ff.a.","a..bbba..",".abbbb...","...bbb...","..bbbb...",".ll..lll.","ll.....ll","l........"]; piper = ["..hh.....","..ff.....","..bbppppp",".bbbaa...",".bbb.....",".bbb.....","..ll.....","..ll.....","..l.l...."]; drum = ["..hh.....","..hh.....","..ff.....",".bbbaa...",".bbb.dddd",".bbb.dwwd","..ll.dwwd","..ll.dddd","..ll.....","..l.l...."]
    G3 = [(dove, 2, 15), (hen, 3, 14), (caller, 4, 14), (gold, 5, 13), (goose, 6, 13), (swan, 7, 13), (maid, 6, 13), (lady, 7, 14), (lord, 7, 14), (piper, 7, 14), (drum, 8, 14)]; tot = sum(n * (max(map(len, p)) * c + 16) for p, n, c in G3) + 11 * 26; TW = 1.72; at_ = 0
    def pos(t): a = math.pi / 2 + 2.6 - math.tau * TW * t; return ring(a) * 850 + U * (470 - 900 * t)
    for k in range(200):                                        # the stairs that they are on
        t = (k + 0.5) / 200; p = pos(t); f = W.unit(pos(t + 0.002) - pos(t - 0.002)); o = W.unit(p - U * (p @ U)); w.part = "great stairs"; ok(p) and w.plate(p - U * 10, U, W.unit(f - U * (f @ U)), (96, 8, 42), second)
    for q, (pc, n, c) in enumerate(G3):
        A, B_ = (subject, leaf_) if q % 2 else (leaf_, subject); col = dict(n=A, b=A, s=A, c=A, h=B_, f=B_, a=A, l=B_, p=B_, d=B_, w=A, u=B_, o=B_)
        for m in range(n):
            wd = max(map(len, pc)) * c + 16; t = (at_ + wd / 2) / tot; at_ += wd; p = pos(t); f = pos(t + 0.002) - pos(t - 0.002); jump = 46 * abs(math.sin(1.9 * m)) if pc is lord else 0; cut(pc, p + U * (4 + jump), W.unit(f - U * (f @ U)), U, c, col, "great queue", 34)
        at_ += 26
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great queue", "great partridge", "great pears")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Lefthandsideup", "membrane": "Courthouse", "cytoplasm": ("Wonkywheel", "even"), "sky": "Frost"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Space"), ("Heron", "Mass"), ("Hummingbird", "Charge"), ("Mouse", "Time"), ("Squirrel", "Time"), ("Kestrel", "Charge"))]
HIVES = []
