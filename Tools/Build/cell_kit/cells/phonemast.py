"""A telephone mast that is pretending to be a pine. It is a hundred feet taller than anything else in the wood, it is perfectly straight, and its branches are plastic, and start halfway up. The core is in the middle of it where the ladder goes. The real pines are all standing round it, looking up.

A woodpecker has had one go at it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "phonemast"
SEED = 5539
NAME = "Nobody Will Notice"
DESCRIPTION = "There was a meeting about it, in the hall. They wanted to put up a mast. And everybody said no, you will be able to see it. And the man said, you will not, because it is going to be a tree. And he had a picture. And they put it up in one day, with a crane, and in the evening they all came out to have a look. And nobody said anything for a bit. It was a hundred feet taller than the wood. It hummed. It had got a door in it, with a padlock, and a sign that said danger of death. And Mr. Ellis said, well, I would not have known. And it does not move when there is a wind, all the others go one way and it stays there, like somebody at a concert who does not know the song. And a rook has built in it. It is warm. It can get all the football. Fly in over the real ones, up the ladder in the middle, past the drums, once round the light, and out through the plastic. You have got five bars. Nobody has ever had five bars here."
ORIGIN = {
    "maker": "a hall, a meeting and a man with a picture",
    "today": "a flora is standing next to it and saying nothing",
    "needs": "a flora thinks it is an uncle",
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
    legs = [ring(math.tau * i / 6 + 0.26) for i in range(6)]; WR = lambda y: 505 if abs(y) < 430 else 505 - 0.62 * (abs(y) - 430)
    for i, o in enumerate(legs):                                # it is perfectly straight
        run = W.resample([o * WR(y) + U * y for y in np.arange(-760, 1000, 40)], 52)
        for a_, b_ in zip(run, run[1:]): p = (a_ + b_) / 2; w.part = "great mast"; ok(p) and w.plate(p, o, W.unit(b_ - a_), (34, 14, 50), second)
        for k, y in enumerate(np.arange(-690, 900, 120)):
            q = legs[(i + 1) % 6]; a_ = o * WR(y) + U * y; b_ = q * WR(y + 120) + U * (y + 120); w.part = "small braces"
            for u in np.arange(0.12, 1, 0.128): p = a_ + (b_ - a_) * u; r_ = np.linalg.norm(p); p = p * (455 / r_) if r_ < 455 else p; ok(p) and not (p @ G > 380 and abs(y) < 260 and k % 2) and w.plate(p, W.unit(p * np.array([1, 0, 1])), W.unit(b_ - a_), (12, 8, 58), second)
    i = 0
    for y, L, n in ((250, 340, 11), (380, 330, 11), (510, 310, 10), (640, 270, 9), (770, 220, 8), (890, 150, 6), (60, 330, 10)):       # they are plastic
        for m in range(n):
            i += 1; a = math.tau * (m + 0.5 * (i % 2)) / n + 0.1 * math.sin(3 * i); o = ring(a); s_ = np.cross(U, o); b = o * (WR(y) + 30) + U * y; d = W.unit(o + U * 0.10)
            if y < 300 and o @ G > 0.62: continue
            for u in range(int(L / 46)):
                c = b + d * (24 + 46 * u); w.part = "great plastic branches"; ok(c) and w.plate(c, U, d, (13, 12, 44), second)
                if u % 1 == 0:
                    for q in (-1, 1): f = W.unit(d * 0.75 + s_ * q + U * 0.12); p = c + f * 52; ok(p) and w.plate(p, W.unit(np.cross(f, d) * q + 0.01 * U), f, (30, 6, 88 - 5 * u), leaf_)
            p = b + d * (L + 34); ok(p) and w.plate(p, U, d, (36, 8, 60), leaf_)
    for y in (450, 700):                                        # you were not meant to see these
        for m in range(6):
            o = ring(math.tau * m / 6 + 0.78); r_ = WR(y) + 60; w.part = "great panels"
            for q in (-1, 0, 1): p = o * r_ + U * (y + 58 * q); ok(p) and w.plate(p, o, U, (62, 20, 55), subject)
    for m, (v, y) in enumerate(((0.9, 180), (2.3, 150), (4.0, 205), (5.6, 160))):      # past the drums
        o = ring(v); c = o * 610 + U * y; s_ = np.cross(U, o); w.part = "great drums"
        for q in range(8): e = math.tau * q / 8; f = s_ * math.cos(e) + U * math.sin(e); w.plate(c + f * 66, f, o, (50, 12, 74), subject); w.plate(c + f * 34 + o * 30, o, f, (34, 8, 48), subject)
    for y in range(1010, 1080, 30): w.part = "small lamp"; w.plate(U * y, X, U, (22, 22, 28), subject)
    fir = ("....g....", "...ggg...", "...ggg...", "..ggggg..", "...ggg...", "..ggggg..", ".ggggggg.", "..ggggg..", ".ggggggg.", "ggggggggg", "....t....", "....t....", "....t....")
    put = []
    for i in range(300):                                        # looking up
        a = i * W.GOLDEN; r_ = 560 + 330 * math.sqrt((i * 0.7549) % 1); b = ring(a) * r_ - U * (720 - 0.0 * r_)
        if np.linalg.norm(b) > 1100 or b @ G > 420 and abs(b @ X) < 380 or put and min(np.linalg.norm(b - s) for s in put) < 142: continue
        put.append(b); H = 290 + 150 * ((i * 0.5698) % 1); n_ = W.unit(ring(a) + 0.5 * np.cross(U, ring(a)) * math.sin(5 * i)); cut(fir, b, np.cross(U, n_), U, H / 13, {"g": leaf_, "t": second}, "great firs", 11)
    van = ("bbbbbbb.....", "bbbbbbbww...", "bbbbbbbwww..", "bbbbbbbbbbbb", "bbbbbbbbbbbb", ".kk.....kk..")
    cut(van, at(250, -712, 760), X, U, 20, {"b": subject, "w": leaf_, "k": second}, "small van", 30)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small lamp", "great drums", "great panels", "small van")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-620, -60, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 900, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -440, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Television", "membrane": "Shipyard", "cytoplasm": ("Firwood", "even"), "sky": "Masthead"}
FLORA = [
    {"species": "Conifer", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Fiddlehead", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dryocopus", "Charge"), ("Owl", "Space"), ("Squirrel", "Time"), ("Duskbat", "Space"), ("Hedgehog", "Mass"), ("Beetle", "Mass"))]
HIVES = []
